#!/usr/bin/env python3
"""Build the VCS 120-minute mock exam bundle.

Generates realistic, deterministic artifacts for each exam:
  - a real libpcap capture (open it in Wireshark) + tshark-style summary
  - Apache/Nginx access.log and /var/log/auth.log
  - a large-ish log/NDJSON dataset for the scripting task + expected report.json
Outputs:
  js/vcs_exam_data.js     (window.VCS_EXAM_DATA, lazy-loaded by js/vcs_exam.js)
  data/vcs/<exam>/...     (same artifacts as plain files)

Usage: python3 tools/vcs/build_vcs_exam.py
"""
import base64
import datetime as dt
import hashlib
import json
import os
import random
import struct
import sys
from collections import Counter, defaultdict, deque

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import content  # noqa: E402

UTC = dt.timezone.utc

# ============================================================
# Packet crafting (Ethernet / IPv4 / TCP / UDP / DNS) + pcap
# ============================================================
FLAG_BITS = {'FIN': 1, 'SYN': 2, 'RST': 4, 'PSH': 8, 'ACK': 16, 'URG': 32}
FLAG_ORDER = ['FIN', 'SYN', 'RST', 'PSH', 'ACK', 'URG']
QTYPE = {'A': 1, 'NULL': 10, 'TXT': 16, 'AAAA': 28}


def csum(b):
    if len(b) % 2:
        b += b'\0'
    s = sum(struct.unpack('!%dH' % (len(b) // 2), b))
    while s >> 16:
        s = (s & 0xffff) + (s >> 16)
    return (~s) & 0xffff


def ip2b(ip):
    return bytes(int(x) for x in ip.split('.'))


def mac_of(ip):
    return bytes([0x00, 0x16, 0x3e]) + hashlib.md5(ip.encode()).digest()[:3]


def dns_name(n):
    out = b''
    for label in n.split('.'):
        assert 0 < len(label) <= 63, label
        out += bytes([len(label)]) + label.encode()
    return out + b'\0'


def dns_query(qid, name, qt):
    return struct.pack('!HHHHHH', qid, 0x0100, 1, 0, 0, 0) + dns_name(name) + struct.pack('!HH', QTYPE[qt], 1)


def dns_response(qid, name, qt, rdatas, ttl=60):
    out = struct.pack('!HHHHHH', qid, 0x8180, 1, len(rdatas), 0, 0) + dns_name(name) + struct.pack('!HH', QTYPE[qt], 1)
    for rd in rdatas:
        out += b'\xc0\x0c' + struct.pack('!HHIH', QTYPE[qt], 1, ttl, len(rd)) + rd
    return out


class Capture:
    def __init__(self, seed):
        self.rng = random.Random(seed)
        self.pkts = []  # (ts, frame, src, dst, proto, info)
        self.isn = {}

    def _frame(self, src, dst, proto, l4, ttl):
        hdr = struct.pack('!BBHHHBBH4s4s', 0x45, 0, 20 + len(l4), self.rng.randint(0, 65535), 0x4000,
                          ttl, proto, 0, ip2b(src), ip2b(dst))
        hdr = hdr[:10] + struct.pack('!H', csum(hdr)) + hdr[12:]
        return mac_of(dst) + mac_of(src) + b'\x08\x00' + hdr + l4

    def tcp(self, ts, src, sport, dst, dport, flags, seq, ack, payload=b'', win=64240,
            proto='TCP', info=None, ttl=64):
        fl = sum(FLAG_BITS[f] for f in flags)
        h = struct.pack('!HHIIBBHHH', sport, dport, seq & 0xffffffff, ack & 0xffffffff, 5 << 4, fl, win, 0, 0)
        pseudo = ip2b(src) + ip2b(dst) + struct.pack('!BBH', 0, 6, len(h) + len(payload))
        h = h[:16] + struct.pack('!H', csum(pseudo + h + payload)) + h[18:]
        frame = self._frame(src, dst, 6, h + payload, ttl)
        key, rkey = (src, sport, dst, dport), (dst, dport, src, sport)
        if 'SYN' in flags:
            self.isn[key] = seq
        rs = (seq - self.isn.get(key, seq)) & 0xffffffff
        txt = '%d → %d [%s] Seq=%d' % (sport, dport, ', '.join(f for f in FLAG_ORDER if f in flags), rs)
        if 'ACK' in flags:
            ra = (ack - self.isn[rkey]) & 0xffffffff if rkey in self.isn else 1
            txt += ' Ack=%d' % ra
        txt += ' Win=%d Len=%d' % (win, len(payload))
        if not payload:
            proto = 'TCP'
        self.pkts.append((ts, frame, src, dst, proto, info or txt))

    def udp(self, ts, src, sport, dst, dport, payload, info, proto='DNS', ttl=64):
        h = struct.pack('!HHHH', sport, dport, 8 + len(payload), 0)
        pseudo = ip2b(src) + ip2b(dst) + struct.pack('!BBH', 0, 17, 8 + len(payload))
        c = csum(pseudo + h + payload) or 0xffff
        h = h[:6] + struct.pack('!H', c)
        self.pkts.append((ts, self._frame(src, dst, 17, h + payload, ttl), src, dst, proto, info))

    def dns(self, ts, cli, srv, name, qt, answers, rtt=0.02):
        qid = self.rng.randint(0, 65535)
        sport = self.rng.randint(49152, 65535)
        self.udp(ts, cli, sport, srv, 53, dns_query(qid, name, qt), 'Standard query 0x%04x %s %s' % (qid, qt, name))
        if qt == 'A':
            rds = [ip2b(a) for a in answers]
        else:
            rds = [bytes([len(a)]) + a.encode() for a in answers]
        self.udp(ts + rtt, srv, 53, cli, sport, dns_response(qid, name, qt, rds),
                 'Standard query response 0x%04x %s %s %s' % (qid, qt, name, ' '.join('%s %s' % (qt, a) for a in answers)))

    def session(self, t, cli, cport, srv, sport, msgs, rtt=0.0006, closer='c'):
        """Full TCP session. msgs: (who, delay, payload, proto, info)."""
        r = self.rng
        ci, si = r.randrange(2 ** 32), r.randrange(2 ** 32)
        self.tcp(t, cli, cport, srv, sport, ['SYN'], ci, 0)
        t += rtt
        self.tcp(t, srv, sport, cli, cport, ['SYN', 'ACK'], si, ci + 1, win=65160)
        t += rtt
        self.tcp(t, cli, cport, srv, sport, ['ACK'], ci + 1, si + 1, win=502)
        cs, ss = ci + 1, si + 1
        for who, delay, data, proto, info in msgs:
            t += delay
            if who == 'c':
                self.tcp(t, cli, cport, srv, sport, ['PSH', 'ACK'], cs, ss, data, win=502, proto=proto, info=info)
                cs += len(data)
                self.tcp(t + rtt, srv, sport, cli, cport, ['ACK'], ss, cs, win=509)
            else:
                self.tcp(t, srv, sport, cli, cport, ['PSH', 'ACK'], ss, cs, data, win=509, proto=proto, info=info)
                ss += len(data)
                self.tcp(t + rtt, cli, cport, srv, sport, ['ACK'], cs, ss, win=502)
            t += rtt
        t += 0.002
        if closer == 'c':
            self.tcp(t, cli, cport, srv, sport, ['FIN', 'ACK'], cs, ss, win=502)
            self.tcp(t + rtt, srv, sport, cli, cport, ['FIN', 'ACK'], ss, cs + 1, win=509)
            self.tcp(t + 2 * rtt, cli, cport, srv, sport, ['ACK'], cs + 1, ss + 1, win=502)
        else:
            self.tcp(t, srv, sport, cli, cport, ['FIN', 'ACK'], ss, cs, win=509)
            self.tcp(t + rtt, cli, cport, srv, sport, ['FIN', 'ACK'], cs, ss + 1, win=502)
            self.tcp(t + 2 * rtt, srv, sport, cli, cport, ['ACK'], ss + 1, cs + 1, win=509)
        return t + 2 * rtt

    def http(self, t, cli, cport, srv, path, host, size):
        req = ('GET %s HTTP/1.1\r\nHost: %s\r\nUser-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
               'AppleWebKit/537.36 Chrome/131.0 Safari/537.36\r\nAccept: */*\r\n\r\n' % (path, host)).encode()
        body = b'<html>' + b'x' * max(0, size - 13) + b'</html>'
        resp = ('HTTP/1.1 200 OK\r\nServer: nginx\r\nContent-Type: text/html\r\nContent-Length: %d\r\n\r\n'
                % len(body)).encode() + body
        return self.session(t, cli, cport, srv, 80, [
            ('c', 0.001, req, 'HTTP', 'GET %s HTTP/1.1' % path),
            ('s', 0.004, resp, 'HTTP', 'HTTP/1.1 200 OK  (text/html)'),
        ])

    def pcap_bytes(self):
        out = struct.pack('<IHHiIII', 0xa1b2c3d4, 2, 4, 0, 0, 65535, 1)
        for ts, frame, *_ in sorted(self.pkts, key=lambda p: p[0]):
            sec = int(ts)
            usec = min(999999, int(round((ts - sec) * 1e6)))
            out += struct.pack('<IIII', sec, usec, len(frame), len(frame)) + frame
        return out

    def summary(self):
        lines = ['%-6s %-15s  %-15s %-15s %-8s %-6s %s' % ('No.', 'Time (UTC)', 'Source', 'Destination', 'Proto', 'Len', 'Info')]
        for i, (ts, frame, src, dst, proto, info) in enumerate(sorted(self.pkts, key=lambda p: p[0]), 1):
            tstr = dt.datetime.fromtimestamp(ts, UTC).strftime('%H:%M:%S.%f')
            lines.append('%-6d %-15s  %-15s %-15s %-8s %-6d %s' % (i, tstr, src, dst, proto, len(frame), info))
        return '\n'.join(lines) + '\n'


def hms(ts):
    return dt.datetime.fromtimestamp(ts, UTC).strftime('%H:%M:%S')


def background(cap, rng, base, span, hosts, dns_srv, web_srv, domains, n_dns=40, n_http=10, host='intranet'):
    for _ in range(n_dns):
        cap.dns(base + rng.uniform(0, span), rng.choice(hosts), dns_srv, rng.choice(domains), 'A',
                ['%d.%d.%d.%d' % (rng.randint(20, 220), rng.randint(0, 255), rng.randint(0, 255), rng.randint(1, 254))])
    for _ in range(n_http):
        cap.http(base + rng.uniform(0, span), rng.choice(hosts), rng.randint(50000, 60999), web_srv,
                 rng.choice(['/', '/login', '/static/app.js', '/api/health', '/dashboard']), host, rng.randint(300, 1400))


def chunks(s, n):
    return [s[i:i + n] for i in range(0, len(s), n)]


# ---------------- Exam 01 capture: SYN scan + SSH brute force + base32 DNS tunnel ----------------
def build_pcap01():
    rng = random.Random(1101)
    cap = Capture(1102)
    base = dt.datetime(2026, 12, 8, 7, 5, 0, tzinfo=UTC).timestamp()
    srv, atk, dnsr, victim = '10.10.20.5', '10.10.20.66', '10.10.20.1', '10.10.20.23'
    background(cap, rng, base, 600, ['10.10.20.30', '10.10.20.31', '10.10.20.42', victim], dnsr, srv,
               ['www.google.com', 'update.microsoft.com', 'portal.shopx.vn', 'api.github.com', 'ntp.ubuntu.com',
                'mail.shopx.vn', 'cdn.jsdelivr.net', 'zalo.me', 'login.microsoftonline.com'], host='portal.shopx.vn')

    # SYN (half-open) scan
    open_ports = [22, 80, 3306, 8080]
    ports = sorted(set(rng.sample(range(1, 1025), 236)) | set(open_ports) | {21, 23, 25, 53, 110, 139, 443, 445})
    rng.shuffle(ports)
    t = base + 72.318
    scan_start = t
    for p in ports:
        isn = rng.randrange(2 ** 32)
        cap.tcp(t, atk, 41873, srv, p, ['SYN'], isn, 0, win=1024, ttl=45)
        if p in open_ports:
            sisn = rng.randrange(2 ** 32)
            cap.tcp(t + 0.0003, srv, p, atk, 41873, ['SYN', 'ACK'], sisn, isn + 1, win=64240)
            cap.tcp(t + 0.0006, atk, 41873, srv, p, ['RST'], isn + 1, 0, win=0, ttl=45)
        else:
            cap.tcp(t + 0.0003, srv, p, atk, 41873, ['RST', 'ACK'], 0, isn + 1, win=0)
        t += 0.0021
    scan_end = t

    # SSH brute force (hydra/libssh) - 30 attempts, last one succeeds and stays interactive
    t = base + 210.512
    cport = 50112
    srv_banner = b'SSH-2.0-OpenSSH_8.9p1 Ubuntu-3ubuntu0.10\r\n'
    cli_banner = b'SSH-2.0-libssh_0.10.6\r\n'
    succ = None
    for i in range(30):
        last = i == 29
        msgs = [('s', 0.002, srv_banner, 'SSH', 'Server: Protocol (SSH-2.0-OpenSSH_8.9p1 Ubuntu-3ubuntu0.10)'),
                ('c', 0.001, cli_banner, 'SSH', 'Client: Protocol (SSH-2.0-libssh_0.10.6)'),
                ('c', 0.001, rng.randbytes(1392), 'SSHv2', 'Client: Key Exchange Init'),
                ('s', 0.002, rng.randbytes(1080), 'SSHv2', 'Server: Key Exchange Init'),
                ('c', 0.003, rng.randbytes(48), 'SSHv2', 'Client: Elliptic Curve Diffie-Hellman Key Exchange Init'),
                ('s', 0.004, rng.randbytes(564), 'SSHv2', 'Server: Elliptic Curve Diffie-Hellman Key Exchange Reply, New Keys'),
                ('c', 0.002, rng.randbytes(16), 'SSHv2', 'Client: New Keys'),
                ('c', 0.05, rng.randbytes(100), 'SSHv2', 'Client: Encrypted packet (len=100)'),
                ('s', 0.6, rng.randbytes(52), 'SSHv2', 'Server: Encrypted packet (len=52)')]
        if last:
            succ_start = t
            for _ in range(70):
                msgs.append(('c', rng.uniform(0.4, 3.2), rng.randbytes(36), 'SSHv2', 'Client: Encrypted packet (len=36)'))
                msgs.append(('s', 0.02, rng.randbytes(rng.choice([36, 84, 244, 1412])), 'SSHv2', 'Server: Encrypted packet'))
            end = cap.session(t, atk, cport + i, srv, 22, msgs, closer='c')
            succ = {'cport': cport + i, 'start': succ_start, 'end': end}
        else:
            msgs.append(('c', 0.01, rng.randbytes(100), 'SSHv2', 'Client: Encrypted packet (len=100)'))
            msgs.append(('s', 1.7, rng.randbytes(52), 'SSHv2', 'Server: Encrypted packet (len=52)'))
            end = cap.session(t, atk, cport + i, srv, 22, msgs, closer='s')
        t = end + rng.uniform(0.05, 0.2)
    brute_start = base + 210.512

    # base32 DNS tunnel (TXT) from victim
    secret = ('VCS{dns_tunnel_b32_exfil_0812}|file=/home/ketoan/customers_2026.csv|rows=18240|'
              'id,name,phone\n1,Nguyen Van An,0903xxxx12\n2,Tran Thi Binh,0912xxxx88\n')
    enc = base64.b32encode(secret.encode()).decode().rstrip('=').lower()
    parts = chunks(enc, 52)
    t = base + 482.417
    tun_start = t
    for i, ch in enumerate(parts):
        cap.dns(t, victim, dnsr, '%s.%02d.s.cdn-telemetry.net' % (ch, i), 'TXT', ['ok%02d' % i], rtt=0.041)
        tun_end = t
        t += 2.5 + rng.uniform(-0.3, 0.3)

    facts = {
        'P_SRV': srv, 'P_ATK': atk, 'P_VICTIM': victim, 'P_DNS': dnsr,
        'P_SCAN_START': hms(scan_start), 'P_SCAN_END': hms(scan_end), 'P_SCAN_N': str(len(ports)),
        'P_OPEN': ', '.join(map(str, sorted(open_ports))),
        'P_BRUTE_START': hms(brute_start), 'P_SUCC_PORT': str(succ['cport']),
        'P_SUCC_START': hms(succ['start']), 'P_SUCC_END': hms(succ['end']),
        'P_TUN_DOMAIN': 'cdn-telemetry.net', 'P_TUN_START': hms(tun_start), 'P_TUN_END': hms(tun_end),
        'P_TUN_N': str(len(parts)), 'P_SECRET': secret.split('|')[0], 'P_SECRET_FULL': secret,
    }
    return cap, facts


# ---------------- Exam 02 capture: Connect scan + FTP brute force + hex DNS C2 beacon ----------------
def build_pcap02():
    rng = random.Random(2201)
    cap = Capture(2202)
    base = dt.datetime(2026, 12, 9, 2, 20, 0, tzinfo=UTC).timestamp()
    srv, atk, dnsr, victim = '172.16.5.10', '172.16.5.77', '172.16.5.1', '172.16.5.42'
    background(cap, rng, base, 660, ['172.16.5.21', '172.16.5.22', '172.16.5.35', victim], dnsr, srv,
               ['www.google.com', 'teams.microsoft.com', 'hr.company.local', 'pypi.org', 'ocsp.digicert.com',
                'fonts.gstatic.com', 'outlook.office365.com', 'vnexpress.net'], host='hr.company.local')

    # TCP connect() scan: full handshake on open ports, ephemeral source port per probe
    open_ports = [21, 22, 80, 445]
    ports = sorted(set(rng.sample(range(1, 1025), 180)) | set(open_ports) | {23, 25, 53, 110, 135, 139, 443, 3389})
    rng.shuffle(ports)
    t = base + 41.207
    scan_start = t
    sp = 38210
    for p in ports:
        isn = rng.randrange(2 ** 32)
        cap.tcp(t, atk, sp, srv, p, ['SYN'], isn, 0, win=64240)
        if p in open_ports:
            sisn = rng.randrange(2 ** 32)
            cap.tcp(t + 0.0003, srv, p, atk, sp, ['SYN', 'ACK'], sisn, isn + 1, win=65160)
            cap.tcp(t + 0.0005, atk, sp, srv, p, ['ACK'], isn + 1, sisn + 1, win=502)
            cap.tcp(t + 0.0008, atk, sp, srv, p, ['RST', 'ACK'], isn + 1, sisn + 1, win=502)
        else:
            cap.tcp(t + 0.0003, srv, p, atk, sp, ['RST', 'ACK'], 0, isn + 1, win=0)
        sp += rng.choice([1, 2])
        t += 0.0047
    scan_end = t

    # FTP brute force on admin (cleartext)
    pwds = ['123456', 'admin', 'password', 'admin123', 'P@ssw0rd', 'qwerty', 'Company@2025', 'letmein',
            'Welcome1', 'abc@123', 'Admin@123', 'Hr@2026', 'Summer2026!']
    t = base + 150.33
    brute_start = t
    for i, pw in enumerate(pwds):
        ok = i == len(pwds) - 1
        msgs = [('s', 0.003, b'220 (vsFTPd 3.0.5)\r\n', 'FTP', 'Response: 220 (vsFTPd 3.0.5)'),
                ('c', 0.002, b'USER ftpadmin\r\n', 'FTP', 'Request: USER ftpadmin'),
                ('s', 0.002, b'331 Please specify the password.\r\n', 'FTP', 'Response: 331 Please specify the password.'),
                ('c', 0.002, ('PASS %s\r\n' % pw).encode(), 'FTP', 'Request: PASS %s' % pw)]
        if ok:
            msgs += [('s', 0.03, b'230 Login successful.\r\n', 'FTP', 'Response: 230 Login successful.'),
                     ('c', 1.2, b'PWD\r\n', 'FTP', 'Request: PWD'),
                     ('s', 0.002, b'257 "/" is the current directory\r\n', 'FTP', 'Response: 257 "/" is the current directory'),
                     ('c', 2.4, b'CWD /backup\r\n', 'FTP', 'Request: CWD /backup'),
                     ('s', 0.002, b'250 Directory successfully changed.\r\n', 'FTP', 'Response: 250 Directory successfully changed.'),
                     ('c', 1.9, b'TYPE I\r\n', 'FTP', 'Request: TYPE I'),
                     ('s', 0.002, b'200 Switching to Binary mode.\r\n', 'FTP', 'Response: 200 Switching to Binary mode.'),
                     ('c', 0.8, b'PASV\r\n', 'FTP', 'Request: PASV'),
                     ('s', 0.002, b'227 Entering Passive Mode (172,16,5,10,195,81).\r\n', 'FTP', 'Response: 227 Entering Passive Mode (172,16,5,10,195,81).'),
                     ('c', 0.3, b'RETR hr_payroll_2026.sql.gz\r\n', 'FTP', 'Request: RETR hr_payroll_2026.sql.gz'),
                     ('s', 0.004, b'150 Opening BINARY mode data connection for hr_payroll_2026.sql.gz (48213977 bytes).\r\n', 'FTP',
                      'Response: 150 Opening BINARY mode data connection for hr_payroll_2026.sql.gz (48213977 bytes).'),
                     ('s', 9.8, b'226 Transfer complete.\r\n', 'FTP', 'Response: 226 Transfer complete.'),
                     ('c', 1.1, b'QUIT\r\n', 'FTP', 'Request: QUIT'),
                     ('s', 0.002, b'221 Goodbye.\r\n', 'FTP', 'Response: 221 Goodbye.')]
            succ_start = t
        else:
            msgs += [('s', 2.9, b'530 Login incorrect.\r\n', 'FTP', 'Response: 530 Login incorrect.')]
        t = cap.session(t, atk, 44300 + i * 3, srv, 21, msgs, closer='c' if ok else 's') + rng.uniform(0.1, 0.4)
        if ok:
            succ_end = t

    # hex-encoded DNS C2 beacon (A records) every ~5s
    secret = 'VCS{hex_dns_c2_beacon_0912}|host=HR-PC07|user=CORP\\nhung.tv|cmd=whoami;ipconfig /all'
    enc = secret.encode().hex()
    parts = chunks(enc, 40)
    t = base + 365.091
    tun_start = t
    for i, ch in enumerate(parts):
        cap.dns(t, victim, dnsr, '%s.%s.api.update-checker.io' % (ch, format(i, 'x')), 'A', ['10.%d.0.1' % (i % 3)], rtt=0.052)
        tun_end = t
        t += 5.0 + rng.uniform(-0.15, 0.15)
    # idle heartbeats after exfil
    for j in range(6):
        cap.dns(t, victim, dnsr, 'hb.%d.api.update-checker.io' % (len(parts) + j), 'A', ['10.0.0.0'], rtt=0.05)
        tun_end = t
        t += 5.0 + rng.uniform(-0.15, 0.15)

    facts = {
        'P_SRV': srv, 'P_ATK': atk, 'P_VICTIM': victim, 'P_DNS': dnsr,
        'P_SCAN_START': hms(scan_start), 'P_SCAN_END': hms(scan_end), 'P_SCAN_N': str(len(ports)),
        'P_OPEN': ', '.join(map(str, sorted(open_ports))),
        'P_BRUTE_START': hms(brute_start), 'P_FTP_PASS': pwds[-1], 'P_FTP_FILE': 'hr_payroll_2026.sql.gz',
        'P_SUCC_START': hms(succ_start), 'P_SUCC_END': hms(succ_end), 'P_FTP_TRIES': str(len(pwds)),
        'P_TUN_DOMAIN': 'update-checker.io', 'P_TUN_START': hms(tun_start), 'P_TUN_END': hms(tun_end),
        'P_TUN_N': str(len(parts)), 'P_SECRET': secret.split('|')[0], 'P_SECRET_FULL': secret,
    }
    return cap, facts


# ============================================================
# Web access logs + auth.log
# ============================================================
NORMAL_UAS = [
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',
    'Mozilla/5.0 (iPhone; CPU iPhone OS 18_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.1 Mobile/15E148 Safari/604.1',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Safari/605.1.15',
    'Mozilla/5.0 (Linux; Android 14; SM-A556E) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Mobile Safari/537.36',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:133.0) Gecko/20100101 Firefox/133.0',
]
NORMAL_IPS = ['113.161.44.%d' % i for i in (12, 87)] + ['14.232.198.40', '171.244.10.5', '27.72.105.33', '42.112.31.9',
              '115.79.22.140', '118.70.13.66', '183.81.98.21', '1.53.220.7', '58.187.4.119', '123.24.77.200']
DIR_WORDS = ['admin', 'backup', 'backups', '.git/HEAD', '.env', 'config', 'config.php.bak', 'uploads', 'phpmyadmin', 'server-status',
             'wp-admin', 'wp-login.php', 'login.php', 'api', 'test', 'old', 'dev', 'db', 'sql', 'dump.sql', 'install', 'setup.php',
             'cgi-bin/', 'console', 'debug', 'logs', 'tmp', 'private', 'secret', 'shell.php', 'cmd.php', 'info.php', 'phpinfo.php',
             'robots.txt', 'sitemap.xml', 'crossdomain.xml', '.htaccess', '.htpasswd', '.svn/entries', '.DS_Store', 'web.config',
             'admin.php', 'administrator', 'manager/html', 'jenkins', 'actuator/health', 'swagger-ui.html', 'v1', 'v2', 'graphql',
             'staging', 'archive.zip', 'site.tar.gz', 'www.zip', 'database.sql', 'users.csv', 'export', 'import', 'cron.php',
             'xmlrpc.php', 'readme.html', 'license.txt', 'composer.json', 'package.json', 'Dockerfile', 'docker-compose.yml',
             '.aws/credentials', 'id_rsa', 'error_log', 'access.log', 'stats', 'monitor', 'status', 'health', 'metrics',
             'portal', 'dashboard', 'panel', 'cpanel', 'webmail', 'mail', 'user', 'users', 'account', 'register', 'reset',
             'forgot', 'auth', 'oauth', 'sso', 'token', 'files', 'download', 'static', 'assets', 'images', 'js', 'css']


def apache_line(ts, ip, method, path, status, size, ua, us, ref='-'):
    return '%s - - [%s] "%s %s HTTP/1.1" %d %s "%s" "%s" %d' % (
        ip, ts.strftime('%d/%b/%Y:%H:%M:%S +0700'), method, path, status, size if size else '-', ref, ua, us)


def nginx_line(ts, ip, method, path, status, size, ua, rt, ref='-'):
    return '%s - - [%s] "%s %s HTTP/1.1" %d %d "%s" "%s" rt=%.3f' % (
        ip, ts.strftime('%d/%b/%Y:%H:%M:%S +0700'), method, path, status, size, ref, ua, rt)


def build_logs01():
    rng = random.Random(3101)
    TZ = dt.timezone(dt.timedelta(hours=7))
    d0 = dt.datetime(2026, 12, 8, 9, 0, 0, tzinfo=TZ)
    rows = []  # (ts, line)

    def add(ts, *a, **k):
        rows.append((ts, apache_line(ts, *a, **k)))

    # normal traffic
    for _ in range(255):
        ts = d0 + dt.timedelta(seconds=rng.uniform(0, 3540))
        ip, ua = rng.choice(NORMAL_IPS), rng.choice(NORMAL_UAS)
        k = rng.random()
        if k < 0.35:
            add(ts, ip, 'GET', '/product.php?id=%d' % rng.randint(1, 240), 200, rng.randint(5050, 5480), ua, rng.randint(9000, 61000))
        elif k < 0.5:
            add(ts, ip, 'GET', '/', 200, rng.randint(5090, 5120), ua, rng.randint(4000, 30000))
        elif k < 0.62:
            add(ts, ip, 'GET', '/category.php?cat=%d' % rng.randint(1, 12), 200, rng.randint(7400, 9100), ua, rng.randint(9000, 70000))
        elif k < 0.7:
            add(ts, ip, 'GET', '/search.php?q=%s' % rng.choice(['ao+thun', 'giay', 'tai+nghe', 'iphone+16', 'balo']), 200,
                rng.randint(6000, 8800), ua, rng.randint(20000, 90000))
        elif k < 0.9:
            add(ts, ip, 'GET', rng.choice(['/static/css/main.css', '/static/js/app.js', '/images/p%d.jpg' % rng.randint(1, 240)]),
                rng.choice([200, 200, 304]), rng.randint(900, 48000), ua, rng.randint(300, 2500))
        elif k < 0.96:
            add(ts, ip, 'POST', '/cart.php', 200, rng.randint(310, 420), ua, rng.randint(9000, 40000))
        else:
            add(ts, ip, 'GET', '/favicon.ico', 404, 196, ua, rng.randint(200, 600))
    for i in range(6):
        add(d0 + dt.timedelta(seconds=300 + i * 540), '66.249.66.%d' % (1 + i % 3), 'GET', '/product.php?id=%d' % (10 + i), 200,
            5210 + i, 'Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)', 21000)

    A = '45.137.21.9'
    # gobuster dir brute force 09:14:02
    t = d0 + dt.timedelta(minutes=14, seconds=2)
    special = {'admin': (301, 238), 'uploads': (301, 240), '.git/HEAD': (403, 199), '.env': (403, 199),
               'server-status': (403, 199), 'login.php': (200, 3120), 'robots.txt': (200, 68), 'static': (301, 239),
               'images': (301, 239), '.htaccess': (403, 199), '.htpasswd': (403, 199), 'js': (404, 196)}
    for w in DIR_WORDS:
        st, sz = special.get(w, (404, 196))
        add(t, A, 'GET', '/' + w, st, sz, 'gobuster/3.6', rng.randint(300, 1500))
        t += dt.timedelta(seconds=rng.choice([0, 0, 1]))
    gob_end = t
    # sqlmap on product.php
    t = d0 + dt.timedelta(minutes=18, seconds=10)
    sq = 'sqlmap/1.8.11#stable (https://sqlmap.org)'
    seq = [
        ('/product.php?id=1', 200, 5213, 18000), ('/product.php?id=1%27', 500, 612, 9000),
        ('/product.php?id=1%22', 200, 5213, 17000), ('/product.php?id=1%29%20AND%201%3D1--%20-', 500, 612, 9000),
        ('/product.php?id=1%20AND%201%3D1', 200, 5213, 17500), ('/product.php?id=1%20AND%201%3D2', 200, 1830, 8000),
        ('/product.php?id=1%20AND%204512%3D4512', 200, 5213, 17000), ('/product.php?id=1%20AND%204512%3D4513', 200, 1830, 8100),
        ('/product.php?id=1%20AND%20SLEEP%285%29', 200, 5213, 5017342), ('/product.php?id=1%20AND%20SLEEP%285%29', 200, 5213, 5009871),
        ('/product.php?id=1%20AND%20SLEEP%280%29', 200, 5213, 16800),
    ]
    for n in range(1, 9):
        seq.append(('/product.php?id=-1%20UNION%20ALL%20SELECT%20' + '%2C'.join(['NULL'] * n) + '--%20-',
                    500 if n != 4 else 200, 612 if n != 4 else 1902, 9000))
    seq += [
        ('/product.php?id=-1%20UNION%20ALL%20SELECT%20NULL%2Cversion%28%29%2CNULL%2CNULL--%20-', 200, 1925, 9500),
        ('/product.php?id=-1%20UNION%20ALL%20SELECT%20NULL%2Cdatabase%28%29%2CNULL%2CNULL--%20-', 200, 1911, 9400),
        ('/product.php?id=-1%20UNION%20ALL%20SELECT%20NULL%2Cgroup_concat%28table_name%29%2CNULL%2CNULL%20FROM%20information_schema.tables%20WHERE%20table_schema%3Ddatabase%28%29--%20-', 200, 2044, 12000),
        ('/product.php?id=-1%20UNION%20ALL%20SELECT%20NULL%2Cgroup_concat%28column_name%29%2CNULL%2CNULL%20FROM%20information_schema.columns%20WHERE%20table_name%3D0x7573657273--%20-', 200, 1987, 11000),
        ('/product.php?id=-1%20UNION%20ALL%20SELECT%20NULL%2Cgroup_concat%28username%2C0x3a%2Cpassword%29%2CNULL%2CNULL%20FROM%20users--%20-', 200, 48213, 210000),
    ]
    for q in ['ao%27%20OR%201%3D1--', 'ao%22', 'ao%20AND%20SLEEP%285%29']:
        seq.append(('/search.php?q=' + q, 200, 6122, 41000))
    for path, st, sz, us in seq:
        add(t, A, 'GET', path, st, sz, sq, us)
        t += dt.timedelta(seconds=rng.randint(2, 6) + (us // 1000000))
    union_ts = t - dt.timedelta(seconds=3)
    # manual LFI attempts (all fail -> default page size)
    ff = 'Mozilla/5.0 (X11; Linux x86_64; rv:128.0) Gecko/20100101 Firefox/128.0'
    t = d0 + dt.timedelta(minutes=23, seconds=31)
    for p, st, sz in [('/index.php?page=about', 200, 6390), ('/index.php?page=../../../../etc/passwd', 200, 5102),
                      ('/index.php?page=....//....//....//etc/passwd', 200, 5102),
                      ('/index.php?page=php://filter/convert.base64-encode/resource=config', 200, 5102),
                      ('/index.php?page=/etc/passwd%00', 400, 226)]:
        add(t, A, 'GET', p, st, sz, ff, rng.randint(6000, 15000))
        t += dt.timedelta(seconds=rng.randint(8, 20))
    # admin login with stolen creds + export
    t = d0 + dt.timedelta(minutes=26, seconds=11)
    for m, p, st, sz in [('GET', '/admin/', 302, 0), ('GET', '/admin/login.php', 200, 2210), ('POST', '/admin/login.php', 302, 0),
                         ('GET', '/admin/dashboard.php', 200, 15820), ('GET', '/admin/users.php', 200, 22140),
                         ('GET', '/admin/export.php?table=customers&format=csv', 200, 2381904)]:
        add(t, A, m, p, st, sz, ff, rng.randint(9000, 400000), ref='http://shopx.vn/admin/login.php' if p != '/admin/' else '-')
        t += dt.timedelta(seconds=rng.randint(4, 25))
    # zgrab noise
    t = d0 + dt.timedelta(minutes=40, seconds=5)
    for p in ['/wp-login.php', '/xmlrpc.php', '/.env', '/vendor/phpunit/phpunit/src/Util/PHP/eval-stdin.php', '/cgi-bin/luci']:
        add(t, '103.75.190.12', 'GET', p, 404 if p != '/.env' else 403, 196 if p != '/.env' else 199, 'Mozilla/5.0 zgrab/0.x', 400)
        t += dt.timedelta(seconds=1)
    rows.sort(key=lambda r: r[0])
    access = '\n'.join(r[1] for r in rows) + '\n'

    au = []
    host = 'shopx-web01'

    def a(ts, s):
        au.append((ts, '%s %s %s' % (ts.strftime('%b %e %H:%M:%S'), host, s)))
    for m in range(0, 60, 10):
        ts = d0 + dt.timedelta(minutes=m, seconds=1)
        pid = 2200 + m * 7
        a(ts, 'CRON[%d]: pam_unix(cron:session): session opened for user root(uid=0) by (uid=0)' % pid)
        a(ts + dt.timedelta(seconds=1), 'CRON[%d]: pam_unix(cron:session): session closed for user root' % pid)
    a(d0 + dt.timedelta(minutes=2, seconds=44), 'sshd[2301]: Accepted publickey for sysadmin from 10.0.5.20 port 50412 ssh2: ED25519 SHA256:q3Vt8m1kZxR0b5o9YxE1hYlq2c1h9xQ4pVbTn6c7JkA')
    a(d0 + dt.timedelta(minutes=2, seconds=44), 'sshd[2301]: pam_unix(sshd:session): session opened for user sysadmin(uid=1000) by (uid=0)')
    a(d0 + dt.timedelta(minutes=3, seconds=10), 'sudo: sysadmin : TTY=pts/0 ; PWD=/home/sysadmin ; USER=root ; COMMAND=/usr/bin/apt update')
    a(d0 + dt.timedelta(minutes=3, seconds=10), 'sudo: pam_unix(sudo:session): session opened for user root(uid=0) by sysadmin(uid=1000)')
    a(d0 + dt.timedelta(minutes=3, seconds=41), 'sudo: pam_unix(sudo:session): session closed for user root')
    t = d0 + dt.timedelta(minutes=5, seconds=3)
    for i, u in enumerate(['root', 'root', 'admin', 'ubuntu', 'root', 'test', 'oracle', 'root']):
        pid = 2400 + i
        if u in ('admin', 'ubuntu', 'test', 'oracle'):
            a(t, 'sshd[%d]: Invalid user %s from 103.75.190.12 port %d' % (pid, u, 40100 + i))
            a(t + dt.timedelta(seconds=2), 'sshd[%d]: Failed password for invalid user %s from 103.75.190.12 port %d ssh2' % (pid, u, 40100 + i))
        else:
            a(t + dt.timedelta(seconds=2), 'sshd[%d]: Failed password for %s from 103.75.190.12 port %d ssh2' % (pid, u, 40100 + i))
        t += dt.timedelta(seconds=7)
    a(d0 + dt.timedelta(minutes=48, seconds=2), 'sshd[2302]: pam_unix(sshd:session): session closed for user sysadmin')
    t = d0 + dt.timedelta(minutes=30, seconds=58)
    a(t, 'sshd[3120]: Invalid user admin from 45.137.21.9 port 51490')
    a(t + dt.timedelta(seconds=4), 'sshd[3120]: Failed password for invalid user admin from 45.137.21.9 port 51490 ssh2')
    a(t + dt.timedelta(seconds=22), 'sshd[3125]: Failed password for deploy from 45.137.21.9 port 51511 ssh2')
    acc = t + dt.timedelta(seconds=43)
    a(acc, 'sshd[3131]: Accepted password for deploy from 45.137.21.9 port 51522 ssh2')
    a(acc, 'sshd[3131]: pam_unix(sshd:session): session opened for user deploy(uid=1001) by (uid=0)')
    a(acc + dt.timedelta(seconds=1), 'systemd-logind[612]: New session 57 of user deploy.')
    a(acc + dt.timedelta(seconds=34), 'sudo: deploy : TTY=pts/1 ; PWD=/home/deploy ; USER=root ; COMMAND=list')
    pe = acc + dt.timedelta(seconds=59)
    a(pe, 'sudo: deploy : TTY=pts/1 ; PWD=/home/deploy ; USER=root ; COMMAND=/usr/bin/find /home/deploy -maxdepth 0 -exec /bin/sh -p ; -quit')
    a(pe, 'sudo: pam_unix(sudo:session): session opened for user root(uid=0) by deploy(uid=1001)')
    ua = pe + dt.timedelta(seconds=32)
    a(ua, 'groupadd[3187]: group added to /etc/group: name=sysupdate, GID=1005')
    a(ua, 'useradd[3188]: new user: name=sysupdate, UID=0, GID=1005, home=/home/sysupdate, shell=/bin/bash, from=/dev/pts/1')
    a(ua + dt.timedelta(seconds=8), 'passwd[3195]: pam_unix(passwd:chauthtok): password changed for sysupdate')
    a(ua + dt.timedelta(seconds=50), 'sshd[3131]: Received disconnect from 45.137.21.9 port 51522:11: disconnected by user')
    a(ua + dt.timedelta(seconds=50), 'sshd[3131]: pam_unix(sshd:session): session closed for user deploy')
    bd = d0 + dt.timedelta(minutes=47, seconds=55)
    a(bd, 'sshd[3402]: Accepted password for sysupdate from 45.137.21.9 port 52210 ssh2')
    a(bd, 'sshd[3402]: pam_unix(sshd:session): session opened for user sysupdate(uid=0) by (uid=0)')
    au.sort(key=lambda r: r[0])
    auth = '\n'.join(r[1] for r in au) + '\n'
    f = lambda x: x.strftime('%H:%M:%S')
    facts = {'L_ATK': A, 'L_GOB_START': '09:14:02', 'L_GOB_END': f(gob_end), 'L_UNION_TS': f(union_ts),
             'L_SSH_ACC': f(acc), 'L_PRIVESC': f(pe), 'L_USERADD': f(ua), 'L_BACKDOOR_LOGIN': f(bd),
             'L_ACCESS_LINES': str(len(rows)), 'L_AUTH_LINES': str(len(au))}
    return access, auth, facts


def build_logs02():
    rng = random.Random(3202)
    TZ = dt.timezone(dt.timedelta(hours=7))
    d0 = dt.datetime(2026, 12, 9, 10, 0, 0, tzinfo=TZ)
    rows = []

    def add(ts, *a, **k):
        rows.append((ts, nginx_line(ts, *a, **k)))
    for _ in range(240):
        ts = d0 + dt.timedelta(seconds=rng.uniform(0, 3500))
        ip, ua = rng.choice(NORMAL_IPS[:9] + ['10.20.1.%d' % i for i in (15, 16, 31, 44)]), rng.choice(NORMAL_UAS)
        k = rng.random()
        if k < 0.25:
            add(ts, ip, 'GET', '/api/employee?id=%d' % rng.randint(1000, 1400), 200, rng.randint(410, 690), ua, rng.uniform(0.008, 0.06))
        elif k < 0.4:
            add(ts, ip, 'GET', '/', 200, 4412, ua, rng.uniform(0.002, 0.01))
        elif k < 0.5:
            add(ts, ip, 'GET', '/download.php?file=%s' % rng.choice(['report_q3.pdf', 'leave_form.docx', 'policy_2026.pdf']), 200,
                rng.choice([184332, 52211, 310982]), ua, rng.uniform(0.02, 0.2))
        elif k < 0.75:
            add(ts, ip, 'GET', rng.choice(['/assets/app.css', '/assets/app.js', '/assets/logo.svg']), rng.choice([200, 304]),
                rng.randint(800, 90000), ua, rng.uniform(0.001, 0.004))
        elif k < 0.9:
            add(ts, ip, 'POST', '/api/login', rng.choice([200, 200, 200, 401]), rng.randint(90, 160), ua, rng.uniform(0.08, 0.2))
        else:
            add(ts, ip, 'GET', '/search?q=%s' % rng.choice(['nghi+phep', 'luong', 'bao+hiem', 'onboarding']), 200,
                rng.randint(2100, 5200), ua, rng.uniform(0.02, 0.09))
    A = '91.240.118.172'
    t = d0 + dt.timedelta(minutes=4, seconds=48)
    ffuf = 'Fuzz Faster U Fool v2.1.0-dev'
    special = {'download.php': (200, 312), 'admin': (403, 548), '.env': (403, 548), '.git/HEAD': (403, 548), 'api': (301, 169),
               'assets': (301, 169), 'robots.txt': (200, 42), 'status': (200, 18)}
    for w in DIR_WORDS + ['download.php']:
        st, sz = special.get(w, (404, 153))
        add(t, A, 'GET', '/' + w, st, sz, ffuf, rng.uniform(0.0005, 0.003))
        t += dt.timedelta(seconds=rng.choice([0, 0, 0, 1]))
    ffuf_end = t
    # SQLi/XSS blocked by WAF (403, 548 bytes = WAF block page)
    t = d0 + dt.timedelta(minutes=7, seconds=20)
    for p in ['/api/employee?id=1001%27', '/api/employee?id=1001%20OR%201%3D1', '/api/employee?id=1001%20UNION%20SELECT%201%2C2%2C3--',
              '/api/employee?id=1001%3BWAITFOR%20DELAY%20%2700%3A00%3A05%27--', '/search?q=%3Cscript%3Ealert(1)%3C%2Fscript%3E',
              '/search?q=%22%3E%3Cimg%20src%3Dx%20onerror%3Dalert(1)%3E', '/api/employee?id=1001%20AND%20SLEEP(5)']:
        add(t, A, 'GET', p, 403, 548, 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0 Safari/537.36',
            rng.uniform(0.001, 0.003))
        t += dt.timedelta(seconds=rng.randint(5, 14))
    # LFI on download.php
    t = d0 + dt.timedelta(minutes=9, seconds=2)
    cu = 'curl/8.5.0'
    lfi = [('/download.php', 200, 312), ('/download.php?file=report_q3.pdf', 200, 184332),
           ('/download.php?file=../report_q3.pdf', 200, 312), ('/download.php?file=../../../../etc/passwd', 200, 2847),
           ('/download.php?file=../../../../etc/shadow', 200, 312), ('/download.php?file=..%2F..%2F..%2F..%2Fproc%2Fself%2Fenviron', 200, 312),
           ('/download.php?file=../../../../var/www/hr-portal/.env', 200, 1093),
           ('/download.php?file=../../../../home/backup/.bash_history', 200, 731),
           ('/download.php?file=../../../../home/backup/.ssh/id_rsa', 200, 312)]
    for p, st, sz in lfi:
        add(t, A, 'GET', p, st, sz, cu, rng.uniform(0.002, 0.01))
        t += dt.timedelta(seconds=rng.randint(9, 30))
    env_ts = [r[0] for r in rows if '.env' in r[1] and 'download.php' in r[1]][0]
    # benign 404 burst from an internal monitoring tool (decoy)
    t = d0 + dt.timedelta(minutes=33, seconds=0)
    for i in range(12):
        add(t, '10.20.1.250', 'GET', '/api/healthz', 404, 153, 'kube-probe/1.30', 0.001)
        t += dt.timedelta(seconds=10)
    rows.sort(key=lambda r: r[0])
    access = '\n'.join(r[1] for r in rows) + '\n'

    au = []
    host = 'hr-portal'

    def a(ts, s):
        au.append((ts, '%s %s %s' % (ts.strftime('%b %e %H:%M:%S'), host, s)))
    for m in range(0, 60, 15):
        ts = d0 + dt.timedelta(minutes=m, seconds=1)
        a(ts, 'CRON[%d]: pam_unix(cron:session): session opened for user www-data(uid=33) by (uid=0)' % (5100 + m))
        a(ts + dt.timedelta(seconds=2), 'CRON[%d]: pam_unix(cron:session): session closed for user www-data' % (5100 + m))
    a(d0 + dt.timedelta(minutes=1, seconds=5), 'sshd[5011]: Accepted publickey for hrops from 10.20.1.15 port 61022 ssh2: RSA SHA256:Z0n1b8YQe2Zp4lLqk9U8y5r3tW6vC2xA1sD7fG4hJkM')
    a(d0 + dt.timedelta(minutes=1, seconds=5), 'sshd[5011]: pam_unix(sshd:session): session opened for user hrops(uid=1000) by (uid=0)')
    a(d0 + dt.timedelta(minutes=2, seconds=30), 'sudo: hrops : TTY=pts/0 ; PWD=/home/hrops ; USER=root ; COMMAND=/usr/bin/systemctl restart nginx')
    a(d0 + dt.timedelta(minutes=2, seconds=30), 'sudo: pam_unix(sudo:session): session opened for user root(uid=0) by hrops(uid=1000)')
    acc = d0 + dt.timedelta(minutes=14, seconds=8)
    a(acc - dt.timedelta(seconds=40), 'sshd[5230]: Failed password for root from 91.240.118.172 port 50214 ssh2')
    a(acc - dt.timedelta(seconds=21), 'sshd[5233]: Failed password for hrops from 91.240.118.172 port 50229 ssh2')
    a(acc, 'sshd[5240]: Accepted password for backup from 91.240.118.172 port 50241 ssh2')
    a(acc, 'sshd[5240]: pam_unix(sshd:session): session opened for user backup(uid=1002) by (uid=0)')
    a(acc + dt.timedelta(seconds=25), 'sudo: backup : TTY=pts/2 ; PWD=/home/backup ; USER=root ; COMMAND=list')
    pe = acc + dt.timedelta(seconds=51)
    a(pe, 'sudo: backup : TTY=pts/2 ; PWD=/home/backup ; USER=root ; COMMAND=/usr/bin/vim -c :!/bin/bash')
    a(pe, 'sudo: pam_unix(sudo:session): session opened for user root(uid=0) by backup(uid=1002)')
    ua = pe + dt.timedelta(seconds=44)
    a(ua, 'useradd[5301]: new group: name=svc-monitor, GID=1006')
    a(ua, 'useradd[5301]: new user: name=svc-monitor, UID=1006, GID=1006, home=/home/svc-monitor, shell=/bin/bash, from=/dev/pts/2')
    a(ua + dt.timedelta(seconds=9), 'usermod[5307]: add \'svc-monitor\' to group \'sudo\'')
    a(ua + dt.timedelta(seconds=9), 'usermod[5307]: add \'svc-monitor\' to shadow group \'sudo\'')
    a(ua + dt.timedelta(seconds=31), 'crontab[5320]: (root) REPLACE (root)')
    a(ua + dt.timedelta(seconds=70), 'sshd[5240]: pam_unix(sshd:session): session closed for user backup')
    bd = d0 + dt.timedelta(minutes=38, seconds=12)
    a(bd, 'sshd[5512]: Accepted publickey for svc-monitor from 91.240.118.172 port 50911 ssh2: ED25519 SHA256:hK2m9pQ1xV7cN3bR8tY5uW0eZ6aS4dF2gJ1kL9oP3iU')
    a(bd, 'sshd[5512]: pam_unix(sshd:session): session opened for user svc-monitor(uid=1006) by (uid=0)')
    au.sort(key=lambda r: r[0])
    auth = '\n'.join(r[1] for r in au) + '\n'
    f = lambda x: x.strftime('%H:%M:%S')
    facts = {'L_ATK': A, 'L_FFUF_START': '10:04:48', 'L_FFUF_END': f(ffuf_end), 'L_ENV_TS': f(env_ts),
             'L_SSH_ACC': f(acc), 'L_PRIVESC': f(pe), 'L_USERADD': f(ua), 'L_BACKDOOR_LOGIN': f(bd),
             'L_ACCESS_LINES': str(len(rows)), 'L_AUTH_LINES': str(len(au))}
    return access, auth, facts


# ============================================================
# Scripting datasets + reference answers
# ============================================================
ERR = {401, 403, 404, 500}
THRESH = 20
WINDOW = 60


def analyze(events, malformed, total, count_status=ERR, threshold=THRESH, ep_status=ERR, ep_min=10):
    """events: list of (epoch, ip, path, status) in file order (sorted by time).
    count_status=None counts every request (flood detection)."""
    THRESH_ = threshold
    dq = defaultdict(deque)
    best = {}
    total_err = Counter()
    ep = defaultdict(Counter)
    for ts, ip, path, st in events:
        if st in ep_status:
            ep[path][str(st)] += 1
        if count_status is not None and st not in count_status:
            continue
        total_err[ip] += 1
        q = dq[ip]
        q.append(ts)
        while ts - q[0] >= WINDOW:
            q.popleft()
        if len(q) > best.get(ip, (0, 0))[0]:
            best[ip] = (len(q), q[0])
    flagged = [{'ip': ip, 'max_errors_in_window': c,
                'window_start': dt.datetime.fromtimestamp(ws, UTC).strftime('%Y-%m-%dT%H:%M:%SZ'),
                'total_errors': total_err[ip]}
               for ip, (c, ws) in best.items() if c > THRESH_]
    flagged.sort(key=lambda x: (-x['max_errors_in_window'], x['ip']))
    eps = [{'path': p, 'errors': sum(c.values()), 'status_counts': dict(sorted(c.items()))}
           for p, c in ep.items() if sum(c.values()) >= ep_min]
    eps.sort(key=lambda x: (-x['errors'], x['path']))
    return {
        'summary': {'total_lines': total, 'parsed': total - malformed, 'malformed': malformed,
                    'threshold': THRESH_, 'window_seconds': WINDOW},
        'flagged_ips': flagged,
        'suspicious_endpoints': eps,
    }


def build_script01():
    """Apache combined log, 10:00-10:40 (+0700). Includes malformed lines and a sliding-vs-fixed edge case."""
    rng = random.Random(4101)
    TZ = dt.timezone(dt.timedelta(hours=7))
    d0 = dt.datetime(2026, 12, 8, 10, 0, 0, tzinfo=TZ)
    ev = []  # (dt, ip, method, path, status)
    for _ in range(2100):
        ts = d0 + dt.timedelta(seconds=rng.uniform(0, 2400))
        ip = rng.choice(NORMAL_IPS)
        p = rng.choice(['/', '/product.php?id=%d' % rng.randint(1, 240), '/cart.php', '/static/js/app.js', '/api/v1/items',
                        '/category.php?cat=3', '/search.php?q=giay'])
        st = rng.choices([200, 304, 404, 500, 401], [80, 12, 5, 1, 2])[0]
        ev.append((ts, ip, 'GET', p, st))
    # dir brute force burst: 198.51.100.23 -> 140 x 404 in ~70s
    t = d0 + dt.timedelta(minutes=6, seconds=10)
    for w in DIR_WORDS[:140]:
        ev.append((t, '198.51.100.23', 'GET', '/' + w, 404, ))
        t += dt.timedelta(seconds=rng.choice([0, 0, 1, 1]))
    # credential stuffing on /api/login: 203.0.113.50 -> 401 x 75 over 3 minutes
    t = d0 + dt.timedelta(minutes=12)
    for i in range(75):
        ev.append((t, '203.0.113.50', 'POST', '/api/login', 401 if i != 61 else 200))
        t += dt.timedelta(seconds=rng.choice([2, 2, 3]))
    # edge: 192.0.2.77 -> 26 errors straddling a minute boundary (13 in :50-:59, 13 in :00-:09) => fixed buckets miss it
    t = d0 + dt.timedelta(minutes=20, seconds=48)
    for i in range(26):
        ev.append((t, '192.0.2.77', 'GET', '/admin/export?id=%d' % i, 403))
        t += dt.timedelta(seconds=1)
    # edge: 192.0.2.88 -> exactly 20 errors in 60s (must NOT be flagged, rule is > N)
    t = d0 + dt.timedelta(minutes=27)
    for i in range(20):
        ev.append((t, '192.0.2.88', 'GET', '/wp-login.php', 404))
        t += dt.timedelta(seconds=2)
    # slow scanner: 18 errors/min for 5 minutes (not flagged)
    t = d0 + dt.timedelta(minutes=30)
    for i in range(90):
        ev.append((t, '100.64.7.9', 'GET', '/.env' if i % 2 else '/.git/config', 404 if i % 2 else 403))
        t += dt.timedelta(seconds=3.4)
    ev.sort(key=lambda e: e[0])
    lines, parsed = [], []
    for ts, ip, m, p, st in ev:
        sz = 196 if st == 404 else rng.randint(300, 9000)
        lines.append(apache_line(ts, ip, m, p, st, sz, rng.choice(NORMAL_UAS), rng.randint(500, 80000)))
        parsed.append((ts.timestamp(), ip, p.split('?')[0], st))
    # inject malformed lines (not counted as events)
    bad = ['', '-', 'GET /index.php HTTP/1.1', '\\x16\\x03\\x01\\x02\\x00\\x01\\x00\\x01\\xfc\\x03\\x03',
           '113.161.44.12 - - [08/Dec/2026:10:1', '<<<<<<< truncated by logrotate >>>>>>>',
           '14.232.198.40 - - [99/Foo/2026:25:61:00 +0700] "GET / HTTP/1.1" 200 5100 "-" "curl/8.0" 1200',
           '27.72.105.33 - - [08/Dec/2026:10:05:00 +0700] "GET /" 200',
           '999.1.1.1 - - [08/Dec/2026:10:05:00 +0700] "GET / HTTP/1.1" abc 12 "-" "x" 1']
    malformed = 0
    for i in range(37):
        pos = rng.randint(0, len(lines))
        lines.insert(pos, bad[i % len(bad)])
        malformed += 1
    # recompute event order is unchanged (malformed lines carry no event)
    rep = analyze(parsed, malformed, len(lines))
    return '\n'.join(lines) + '\n', rep


def build_script02():
    """NDJSON network events with noisy/malformed records."""
    rng = random.Random(4202)
    d0 = dt.datetime(2026, 12, 9, 3, 0, 0, tzinfo=UTC)
    ev = []
    for _ in range(2000):
        ts = d0 + dt.timedelta(seconds=rng.uniform(0, 2700))
        ev.append((ts, rng.choice(['10.20.1.%d' % i for i in range(10, 60)]), rng.choice(['/api/employee', '/', '/api/login',
                   '/assets/app.js', '/download.php', '/search']), rng.choices([200, 304, 404, 401, 403, 500], [85, 6, 4, 3, 1, 1])[0]))
    t = d0 + dt.timedelta(minutes=5)
    for i in range(160):  # API ID enumeration -> 403/404 storm
        ev.append((t, '91.240.118.172', '/api/employee', 403 if i % 3 else 404))
        t += dt.timedelta(seconds=rng.choice([0.3, 0.5, 0.7]))
    t = d0 + dt.timedelta(minutes=15)
    for i in range(45):  # password spraying
        ev.append((t, '185.191.171.4', '/api/login', 401))
        t += dt.timedelta(seconds=1.2)
    t = d0 + dt.timedelta(minutes=24, seconds=45)
    for i in range(30):  # 500 errors from a fuzzer, straddling minute boundary
        ev.append((t, '45.9.20.11', '/api/upload', 500))
        t += dt.timedelta(seconds=1)
    t = d0 + dt.timedelta(minutes=31)
    for i in range(20):  # exactly threshold -> not flagged
        ev.append((t, '10.20.1.250', '/api/healthz', 404))
        t += dt.timedelta(seconds=2.5)
    ev.sort(key=lambda e: e[0])
    lines, parsed = [], []
    for ts, ip, p, st in ev:
        rec = {'ts': ts.strftime('%Y-%m-%dT%H:%M:%S.') + '%03dZ' % (ts.microsecond // 1000), 'src_ip': ip,
               'dst_ip': '172.16.5.10', 'dst_port': 443, 'method': 'POST' if p == '/api/login' else 'GET',
               'path': p if p != '/api/employee' else '/api/employee?id=%d' % rng.randint(1000, 9999),
               'status': st, 'bytes': rng.randint(80, 9000)}
        if rng.random() < 0.08:
            rec['status'] = str(st)  # string status: still valid, must be coerced
        if rng.random() < 0.05:
            rec['tags'] = ['waf', 'edge']
        lines.append(json.dumps(rec, ensure_ascii=False))
        parsed.append((dt.datetime.strptime(rec['ts'], '%Y-%m-%dT%H:%M:%S.%fZ').replace(tzinfo=UTC).timestamp(), ip,
                       rec['path'].split('?')[0], st))
    bad = ['', '{"ts": "2026-12-09T03:10:00Z", "src_ip": "10.20.1.11", "status": 404',
           '{"ts": "2026-12-09T03:10:00Z", "path": "/", "status": 200}',
           '{"ts": "yesterday", "src_ip": "10.20.1.12", "path": "/", "status": 404}',
           '{"ts": "2026-12-09T03:12:00Z", "src_ip": "10.20.1.13", "path": "/", "status": "N/A"}',
           'null', '[1,2,3]', 'Traceback (most recent call last):', '﻿{"broken": tru}']
    malformed = 0
    for i in range(41):
        lines.insert(rng.randint(0, len(lines)), bad[i % len(bad)])
        malformed += 1
    rep = analyze(parsed, malformed, len(lines))
    return '\n'.join(lines) + '\n', rep


# ============================================================
# Assemble
# ============================================================
def fill(obj, facts):
    if isinstance(obj, str):
        for k, v in facts.items():
            obj = obj.replace('<<%s>>' % k, v)
        return obj
    if isinstance(obj, list):
        return [fill(x, facts) for x in obj]
    if isinstance(obj, dict):
        return {k: fill(v, facts) for k, v in obj.items()}
    return obj


def main():
    import gen03
    out_dir = os.path.join(ROOT, 'data', 'vcs')
    bundle = {'version': '2026-12-16.5', 'exams': []}
    builders = [
        ('vcs01', build_pcap01, build_logs01, build_script01, content.exam01, 'shopx', 'access.log'),
        ('vcs02', build_pcap02, build_logs02, build_script02, content.exam02, 'hrportal', 'events.ndjson'),
        ('vcs03', gen03.build_pcap03, gen03.build_logs03, gen03.build_script03, content.exam03, 'noc', 'flood_access.log'),
    ]
    titles = {'vcs03': ('Nginx access log (đang bị HTTP flood)', 'WAF log – ModSecurity + OWASP CRS', 'waf_%s.log')}
    for eid, bp, bl, bs, bc, tag, sname in builders:
        t_access, t_auth, auth_name = titles.get(eid, ('Web access log', '/var/log/auth.log', 'auth_%s.log'))
        cap, pf = bp()
        access, auth, lf = bl()
        sdata, srep = bs()
        facts = dict(pf, **lf)
        facts['S_FLAGGED'] = ', '.join('%s (%d)' % (x['ip'], x['max_errors_in_window']) for x in srep['flagged_ips'])
        facts['S_MALFORMED'] = str(srep['summary']['malformed'])
        facts['S_TOTAL'] = str(srep['summary']['total_lines'])
        pcap = cap.pcap_bytes()
        summ = cap.summary()
        d = os.path.join(out_dir, eid)
        os.makedirs(d, exist_ok=True)
        files = {
            'capture_%s.pcap' % tag: pcap,
            'capture_%s_summary.txt' % tag: summ.encode(),
            'access_%s.log' % tag: access.encode(),
            auth_name % tag: auth.encode(),
            'part4_%s' % sname: sdata.encode(),
            'part4_expected_report.json': json.dumps(srep, indent=2, ensure_ascii=False).encode(),
        }
        for n, b in files.items():
            with open(os.path.join(d, n), 'wb') as fh:
                fh.write(b)
        artifacts = {
            'pcap': {'filename': 'capture_%s.pcap' % tag, 'mime': 'application/vnd.tcpdump.pcap',
                     'b64': base64.b64encode(pcap).decode(), 'title': 'PCAP (mở bằng Wireshark)'},
            'pcap_summary': {'filename': 'capture_%s_summary.txt' % tag, 'mime': 'text/plain', 'text': summ,
                             'title': 'Bảng gói tin dạng tshark (xem nhanh trong trình duyệt)'},
            'access': {'filename': 'access_%s.log' % tag, 'mime': 'text/plain', 'text': access, 'title': t_access},
            'auth': {'filename': auth_name % tag, 'mime': 'text/plain', 'text': auth, 'title': t_auth},
            'part4': {'filename': 'part4_%s' % sname, 'mime': 'text/plain', 'text': sdata, 'title': 'Dữ liệu đầu vào Phần 4'},
        }
        exam = fill(bc(), facts)
        exam['artifacts'] = artifacts
        exam['expectedReport'] = srep
        bundle['exams'].append(exam)
        print('%s: pcap=%d pkts (%d KB), access=%s lines, auth=%s lines, part4=%s lines, flagged=%s' % (
            eid, len(cap.pkts), len(pcap) // 1024, lf['L_ACCESS_LINES'], lf['L_AUTH_LINES'], facts['S_TOTAL'],
            facts['S_FLAGGED']))
        left = [m for m in __import__('re').findall(r'<<[A-Z0-9_]+>>', json.dumps(exam))]
        if left:
            raise SystemExit('Unfilled placeholders in %s: %s' % (eid, sorted(set(left))))
    # Đề 04-07 "Chuẩn JD" (trắc nghiệm thuần, tự soạn bám Mô tả công việc)
    import content_jd04, content_jd05, content_jd06, content_jd07
    for mod in (content_jd04, content_jd05, content_jd06, content_jd07):
        ex = mod.build()
        bundle['exams'].append(ex)
        n = sum(1 for p in ex['parts'] for it in p['items'] if it['type'] == 'mcq')
        print('%s: %d mcq, %d điểm (JD)' % (ex['id'], n, sum(p['points'] for p in ex['parts'])))
    # Đề ôn theo 7 module khoá học (content_m1..m7.py) — module nào chưa có file thì bỏ qua
    import importlib
    import jd_lib
    mods = []
    for k in range(1, 8):
        try:
            mods.append(importlib.import_module('content_m%d' % k))
        except ModuleNotFoundError as e:
            if e.name != 'content_m%d' % k:
                raise
    seen = {t for _, t, _ in jd_lib.GLOSSARY}
    for mod in mods:   # gộp thuật ngữ riêng của các module vào bộ tra chung (không trùng tên)
        for entry in getattr(mod, 'GLOSSARY_EXTRA', []):
            if entry[1] not in seen:
                jd_lib.GLOSSARY.append(entry)
                seen.add(entry[1])
    for mod in mods:
        ex = mod.build()
        bundle['exams'].append(ex)
        n = sum(1 for p in ex['parts'] for it in p['items'] if it['type'] == 'mcq')
        print('%s: %d mcq, %d phần (Module)' % (ex['id'], n, len(ex['parts'])))
    js = ('/* AUTO-GENERATED by tools/vcs/build_vcs_exam.py - do not edit by hand */\n'
          'window.VCS_EXAM_DATA = ' + json.dumps(bundle, ensure_ascii=False, separators=(',', ':')) + ';\n')
    with open(os.path.join(ROOT, 'js', 'vcs_exam_data.js'), 'w', encoding='utf-8') as fh:
        fh.write(js)
    print('wrote js/vcs_exam_data.js (%d KB)' % (len(js.encode()) // 1024))
    import practice
    pj = '/* Sinh bởi tools/vcs/practice.py – KHÔNG sửa tay. */\nwindow.VCS_PRACTICE = ' + json.dumps(practice.build(), ensure_ascii=False) + ';\n'
    with open(os.path.join(ROOT, 'js', 'vcs_practice_data.js'), 'w', encoding='utf-8') as fh:
        fh.write(pj)
    print('wrote js/vcs_practice_data.js (%d KB)' % (len(pj.encode()) // 1024))


if __name__ == '__main__':
    main()
