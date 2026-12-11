# -*- coding: utf-8 -*-
"""Exam 03 (Network Security / Anti-DDoS / WAF) artifact builders."""
import datetime as dt
import random
import struct

from build_vcs_exam import (UTC, Capture, NORMAL_IPS, NORMAL_UAS, background, csum, hms, ip2b, mac_of,
                            nginx_line, analyze)

ATK_MAC = bytes.fromhex('000c296f1e99')
BCAST = b'\xff' * 6


def fmt_mac(b):
    return ':'.join('%02x' % x for x in b)


def arp(cap, ts, op, sha, spa, tha, tpa, eth_dst, info):
    body = struct.pack('!HHBBH6s4s6s4s', 1, 0x0800, 6, 4, op, sha, ip2b(spa), tha, ip2b(tpa))
    frame = (eth_dst + sha + b'\x08\x06' + body).ljust(60, b'\0')
    cap.pkts.append((ts, frame, fmt_mac(sha), 'Broadcast' if eth_dst == BCAST else fmt_mac(eth_dst), 'ARP', info))


def mitm_rewrite(cap, a, b, gw_mac, t0, t1):
    """Rewrite frames between host a (LAN) and b (beyond gateway) in [t0,t1] as an ARP-poisoned MITM path:
    every IP packet is seen twice: sender -> attacker MAC, then attacker -> real next hop (TTL-1)."""
    out = []
    for p in cap.pkts:
        ts, frame, src, dst, proto, info = p
        if {src, dst} == {a, b} and t0 <= ts <= t1 and frame[12:14] == b'\x08\x00':
            snd_mac = mac_of(a) if src == a else gw_mac
            nxt_mac = gw_mac if src == a else mac_of(a)
            ip = bytearray(frame[14:])
            out.append((ts, ATK_MAC + snd_mac + b'\x08\x00' + bytes(ip), src, dst, proto, info))
            ip[8] -= 1
            ip[10:12] = b'\0\0'
            ip[10:12] = struct.pack('!H', csum(bytes(ip[:20])))
            out.append((ts + 0.00021, nxt_mac + ATK_MAC + b'\x08\x00' + bytes(ip), src, dst, proto, info))
        else:
            out.append(p)
    cap.pkts = out


def build_pcap03():
    rng = random.Random(5301)
    cap = Capture(5302)
    base = dt.datetime(2026, 12, 10, 3, 10, 0, tzinfo=UTC).timestamp()
    gw, srv, victim, atk, xatk, portal = '10.30.0.1', '10.30.0.80', '10.30.0.25', '10.30.0.99', '10.30.0.150', '198.51.100.20'
    gw_mac = mac_of(gw)
    background(cap, rng, base, 330, ['10.30.0.31', '10.30.0.32', '10.30.0.40', victim], gw, srv,
               ['www.google.com', 'portal.noc.lab', 'grafana.noc.lab', 'repo.ubuntu.com', 'time.cloudflare.com'],
               n_dns=30, n_http=8, host='portal.noc.lab')
    # legit ARP
    arp(cap, base + 1.2, 1, mac_of(victim), victim, b'\0' * 6, gw, BCAST, 'Who has %s? Tell %s' % (gw, victim))
    arp(cap, base + 1.2004, 2, gw_mac, gw, mac_of(victim), victim, mac_of(victim), '%s is at %s' % (gw, fmt_mac(gw_mac)))
    arp(cap, base + 3.9, 1, ATK_MAC, atk, b'\0' * 6, victim, BCAST, 'Who has %s? Tell %s' % (victim, atk))
    arp(cap, base + 3.9004, 2, mac_of(victim), victim, ATK_MAC, atk, ATK_MAC, '%s is at %s' % (victim, fmt_mac(mac_of(victim))))

    # Xmas scan
    open_ports = [22, 80, 443]
    ports = sorted(set(rng.sample(range(1, 1025), 97)) | set(open_ports))
    rng.shuffle(ports)
    t = base + 40.512
    xs = t
    for p in ports:
        cap.tcp(t, xatk, 61022, srv, p, ['FIN', 'PSH', 'URG'], rng.randrange(2 ** 32), 0, win=1024, ttl=52)
        if p not in open_ports:
            cap.tcp(t + 0.0004, srv, p, xatk, 61022, ['RST', 'ACK'], 0, 0, win=0)
        t += 0.0031
    xe = t

    # ARP poisoning: tell victim "gw is at ATK", tell gw "victim is at ATK", every 2 s
    t = base + 75.0 + 0.318
    spoof_start = t
    first = True
    while t < base + 255:
        arp(cap, t, 2, ATK_MAC, gw, mac_of(victim), victim, mac_of(victim),
            '%s is at %s%s' % (gw, fmt_mac(ATK_MAC), '' if first else ' (duplicate use of %s detected!)' % gw))
        arp(cap, t + 0.0002, 2, ATK_MAC, victim, gw_mac, gw, gw_mac,
            '%s is at %s (duplicate use of %s detected!)' % (victim, fmt_mac(ATK_MAC), victim))
        first = False
        t += 2.0
    spoof_end = t - 2.0
    # victim logs in to cleartext HTTP portal through the poisoned path
    body = b'username=noc.admin&password=Vcs%40Noc2026%21&remember=1'
    req = (b'POST /login HTTP/1.1\r\nHost: portal.partner.lab\r\nUser-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
           b'Chrome/131.0 Safari/537.36\r\nContent-Type: application/x-www-form-urlencoded\r\nContent-Length: %d\r\n\r\n' % len(body)) + body
    resp = b'HTTP/1.1 302 Found\r\nLocation: /dashboard\r\nSet-Cookie: sid=9f2c1e7ab04d; HttpOnly\r\nContent-Length: 0\r\n\r\n'
    login_t = base + 150.207
    cap.session(login_t, victim, 52311, portal, 80, [
        ('c', 0.002, req, 'HTTP', 'POST /login HTTP/1.1  (application/x-www-form-urlencoded)'),
        ('s', 0.031, resp, 'HTTP', 'HTTP/1.1 302 Found'),
    ])
    mitm_rewrite(cap, victim, portal, gw_mac, spoof_start, spoof_end + 1)

    # SYN flood with spoofed sources: backlog fills after 400 SYN/ACKs
    t = base + 305.044
    flood_start = t
    n = 1200
    for i in range(n):
        s = '%d.%d.%d.%d' % (rng.randint(1, 223), rng.randint(0, 255), rng.randint(0, 255), rng.randint(1, 254))
        sp = rng.randint(1024, 65535)
        isn = rng.randrange(2 ** 32)
        cap.tcp(t, s, sp, srv, 443, ['SYN'], isn, 0, win=rng.choice([512, 1024, 5840, 64240]), ttl=rng.randint(40, 120))
        if i < 400:
            cap.tcp(t + 0.0002, srv, 443, s, sp, ['SYN', 'ACK'], rng.randrange(2 ** 32), isn + 1, win=64240)
        t += 2.0 / n
    flood_end = t
    facts = {
        'P_SRV': srv, 'P_GW': gw, 'P_VICTIM': victim, 'P_ATK': atk, 'P_XATK': xatk, 'P_PORTAL': portal,
        'P_ATK_MAC': fmt_mac(ATK_MAC), 'P_GW_MAC': fmt_mac(gw_mac),
        'P_XS': hms(xs), 'P_XE': hms(xe), 'P_XN': str(len(ports)), 'P_OPEN': ', '.join(map(str, open_ports)),
        'P_SPOOF_START': hms(spoof_start), 'P_SPOOF_END': hms(spoof_end), 'P_LOGIN_T': hms(login_t),
        'P_FLOOD_START': hms(flood_start), 'P_FLOOD_END': hms(flood_end), 'P_FLOOD_N': str(n), 'P_FLOOD_PPS': str(int(n / 2.0)),
    }
    return cap, facts


BOT_UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
BOT_NETS = ['103.97.125.', '45.142.212.', '194.180.48.']


def rand_q(rng):
    return ''.join(rng.choice('abcdefghijklmnopqrstuvwxyz0123456789') for _ in range(8))


def build_logs03():
    rng = random.Random(5401)
    TZ = dt.timezone(dt.timedelta(hours=7))
    d0 = dt.datetime(2026, 12, 10, 14, 0, 0, tzinfo=TZ)
    rows = []

    def add(ts, *a, **k):
        rows.append((ts, nginx_line(ts, *a, **k)))
    # real users: page + assets + referer
    for _ in range(110):
        ts = d0 + dt.timedelta(seconds=rng.uniform(0, 1780))
        ip, ua = rng.choice(NORMAL_IPS), rng.choice(NORMAL_UAS)
        flood = dt.datetime(2026, 12, 10, 14, 12, 20, tzinfo=TZ) <= ts <= dt.datetime(2026, 12, 10, 14, 13, 0, tzinfo=TZ)
        page = rng.choice(['/', '/tin-tuc/an-ninh-mang', '/search?q=%s' % rng.choice(['ddos', 'waf', 'ransomware']), '/san-pham/anti-ddos'])
        st, rt = (rng.choice([502, 504]), rng.choice([0.004, 30.0])) if flood else (200, rng.uniform(0.02, 0.3))
        add(ts, ip, 'GET', page, st, 8123 if st == 200 else 157, ua, rt, ref='https://www.google.com/')
        for a in ['/static/css/main.css', '/static/js/app.js', '/static/img/logo.svg']:
            add(ts + dt.timedelta(milliseconds=rng.randint(80, 400)), ip, 'GET', a, 200, rng.randint(900, 60000), ua,
                rng.uniform(0.001, 0.005), ref='https://portal.lab%s' % page.split('?')[0])
    # bots: HTTP GET flood on /search with random q (cache busting)
    bots = sorted({rng.choice(BOT_NETS) + str(rng.randint(2, 250)) for _ in range(120)})[:64]
    t0 = dt.datetime(2026, 12, 10, 14, 12, 0, tzinfo=TZ)
    per_sec = Counter_()
    for s in range(90):
        sec = t0 + dt.timedelta(seconds=s)
        n = 8 + min(s, 30) // 2 + rng.randint(0, 4)
        if s == 41:
            n += 30
        for _ in range(n):
            ts = sec + dt.timedelta(milliseconds=rng.randint(0, 999))
            if s < 20:
                st, sz, rt = 200, 8123, min(6.0, 0.6 + s * 0.27 + rng.uniform(0, 0.4))
            elif s < 60:
                st, sz, rt = rng.choice([(502, 157, 0.003), (504, 167, 30.0), (502, 157, 0.002)])
            else:
                st, sz, rt = (429, 169, 0.000) if rng.random() < 0.93 else (200, 8123, 0.4)
            add(ts, rng.choice(bots), 'GET', '/search?q=' + rand_q(rng), st, sz, BOT_UA, rt)
            per_sec[ts.replace(microsecond=0)] += 1
    # FN: time-based SQLi passing through a WAF exclusion
    ts = d0 + dt.timedelta(minutes=20, seconds=13)
    for i, (p, rt) in enumerate([('/api/product?id=12', 0.041), ('/api/product?id=12%20AND%201%3D1', 0.039),
                                 ('/api/product?id=12%20AND%20SLEEP(5)', 5.043), ('/api/product?id=12%20AND%20SLEEP(0)', 0.040),
                                 ('/api/product?id=12%20AND%20IF(SUBSTRING(version(),1,1)%3D%278%27,SLEEP(5),0)', 5.038)]):
        add(ts + dt.timedelta(seconds=i * 7), '45.95.147.10', 'GET', p, 200, 912, 'python-requests/2.32.3', rt)
    # blocked attacks (match WAF log)
    waf_events = [
        (d0 + dt.timedelta(minutes=18, seconds=2), '45.95.147.10', 'GET', '/search?q=1%27%20UNION%20SELECT%20username,password%20FROM%20users--',
         [('942100', 'SQL Injection Attack Detected via libinjection', 'ARGS:q', "s&sos")], 'python-requests/2.32.3'),
        (d0 + dt.timedelta(minutes=18, seconds=40), '45.95.147.10', 'GET', '/tools/ping?host=8.8.8.8%3Bcat%20/etc/passwd',
         [('932100', 'Remote Command Execution: Unix Command Injection', 'ARGS:host', ';cat /etc/passwd'),
          ('930120', 'OS File Access Attempt', 'ARGS:host', 'etc/passwd')], 'python-requests/2.32.3'),
        (d0 + dt.timedelta(minutes=19, seconds=5), '45.95.147.10', 'GET', '/download?file=../../../../etc/shadow',
         [('930100', 'Path Traversal Attack (/../) or (/.../)', 'ARGS:file', '../../../../etc/shadow'),
          ('930120', 'OS File Access Attempt', 'ARGS:file', 'etc/shadow')], 'python-requests/2.32.3'),
        (d0 + dt.timedelta(minutes=9, seconds=31), '113.161.44.87', 'POST', '/blog/comment',
         [('942100', 'SQL Injection Attack Detected via libinjection', 'ARGS:content', "1&1")], NORMAL_UAS[0]),
        (d0 + dt.timedelta(minutes=9, seconds=58), '113.161.44.87', 'POST', '/blog/comment',
         [('942100', 'SQL Injection Attack Detected via libinjection', 'ARGS:content', "s&1")], NORMAL_UAS[0]),
        (d0 + dt.timedelta(minutes=25, seconds=44), '185.243.115.9', 'GET', '/',
         [('913100', 'Found User-Agent associated with security scanner', 'REQUEST_HEADERS:User-Agent', 'nikto')],
         'Mozilla/5.00 (Nikto/2.5.0) (Evasions:None) (Test:000562)'),
    ]
    waf = []
    rid = 88100
    for ts, ip, m, uri, hits, ua in waf_events:
        add(ts, ip, m, uri, 403, 548, ua, 0.002, ref='https://portal.lab/blog/bai-viet-12' if m == 'POST' else '-')
        score = 0
        for rule, msg, var, data in hits:
            score += 5
            waf.append((ts, '%s [warn] 2231#2231: *%d [client %s] ModSecurity: Warning. Matched "%s" [id "%s"] [msg "%s"] '
                        '[data "Matched Data: %s found within %s"] [severity "CRITICAL"] [ver "OWASP_CRS/4.8.0"] [uri "%s"] [unique_id "17338%07d"]'
                        % (ts.strftime('%Y/%m/%d %H:%M:%S'), rid, ip, msg, rule, msg, data, var, uri.split('?')[0], rid)))
        waf.append((ts, '%s [error] 2231#2231: *%d [client %s] ModSecurity: Access denied with code 403 (phase 2). Matched "Operator `Ge\' with '
                    'parameter `5\' against variable `TX:BLOCKING_INBOUND_ANOMALY_SCORE\' (Value: `%d\' ) [id "949110"] '
                    '[msg "Inbound Anomaly Score Exceeded (Total Score: %d)"] [ver "OWASP_CRS/4.8.0"] [uri "%s"] [unique_id "17338%07d"], '
                    'request: "%s %s HTTP/1.1"' % (ts.strftime('%Y/%m/%d %H:%M:%S'), rid, ip, score, score, uri.split('?')[0], rid, m, uri)))
        rid += 37
    comment = ('%s [info] 2231#2231: *%d [client 113.161.44.87] ModSecurity: Audit body ARGS:content = "Bài viết rất hay! '
               'Mình thường select from danh sách 1 or 2 công cụ miễn phí để -- thử nghiệm, cảm ơn tác giả ;)"' %
               ((d0 + dt.timedelta(minutes=9, seconds=58)).strftime('%Y/%m/%d %H:%M:%S'), 88137))
    waf.append((d0 + dt.timedelta(minutes=9, seconds=58), comment))
    waf.sort(key=lambda r: r[0])
    rows.sort(key=lambda r: r[0])
    peak_ts, peak_n = max(per_sec.items(), key=lambda kv: kv[1])
    header = ('# ModSecurity v3 + OWASP CRS 4.8 (Paranoia Level 1, anomaly threshold 5) - nginx error.log\n'
              '# Ghi chú vận hành 03/12: thêm exclusion để xử lý false positive cho app mobile:\n'
              '#   SecRule REQUEST_URI "@beginsWith /api/product" "id:1000,phase:1,pass,nolog,ctl:ruleEngine=Off"\n')
    f = lambda x: x.strftime('%H:%M:%S')
    facts = {'L_BOT_N': str(len(bots)), 'L_PEAK_TS': f(peak_ts), 'L_PEAK_N': str(peak_n),
             'L_FLOOD_START': '14:12:00', 'L_FLOOD_END': '14:13:29',
             'L_ACCESS_LINES': str(len(rows)), 'L_AUTH_LINES': str(len(waf))}
    return ('\n'.join(r[1] for r in rows) + '\n', header + '\n'.join(r[1] for r in waf) + '\n', facts)


def Counter_():
    from collections import Counter
    return Counter()


FLOOD_STATUS = {429, 500, 502, 503, 504}


def build_script03():
    """Nginx access log under HTTP flood. Count ALL requests per IP; flag > 100 in any 60 s window."""
    rng = random.Random(5501)
    TZ = dt.timezone(dt.timedelta(hours=7))
    d0 = dt.datetime(2026, 12, 10, 15, 0, 0, tzinfo=TZ)
    ev = []
    users = ['14.%d.%d.%d' % (rng.randint(160, 250), rng.randint(0, 255), rng.randint(1, 254)) for _ in range(40)]
    for _ in range(1500):
        ts = d0 + dt.timedelta(seconds=rng.uniform(0, 1800))
        ev.append((ts, rng.choice(users), rng.choice(['/', '/search?q=waf', '/tin-tuc/1', '/static/js/app.js', '/static/css/main.css',
                                                      '/api/news?page=2']), rng.choices([200, 304, 404], [90, 8, 2])[0], rng.choice(NORMAL_UAS)))
    # office behind NAT: 220 requests over 4 minutes (~55/min) -> not flagged
    t = d0 + dt.timedelta(minutes=3)
    for i in range(220):
        ev.append((t, '113.190.232.10', rng.choice(['/', '/static/js/app.js', '/static/css/main.css', '/tin-tuc/%d' % i]), 200, rng.choice(NORMAL_UAS)))
        t += dt.timedelta(seconds=1.1)
    # 10 flood bots: 130-160 requests each in ~60 s
    bots = ['103.97.125.%d' % i for i in (11, 23, 37, 48, 59)] + ['45.142.212.%d' % i for i in (6, 17, 88, 101, 140)]
    t0 = d0 + dt.timedelta(minutes=10)
    for b in bots:
        k = rng.randint(130, 160)
        for j in range(k):
            ts = t0 + dt.timedelta(seconds=rng.uniform(0, 58))
            st = 200 if ts < t0 + dt.timedelta(seconds=20) else rng.choice([502, 504, 429, 429])
            ev.append((ts, b, '/search?q=' + rand_q(rng), st, BOT_UA))
    # edge: exactly 100 in 60 s -> not flagged
    t = d0 + dt.timedelta(minutes=20)
    for i in range(100):
        ev.append((t, '171.244.50.5', '/api/news?page=%d' % i, 200, 'okhttp/4.12.0'))
        t += dt.timedelta(seconds=0.59)
    # edge: 110 requests straddling a minute boundary (55 + 55) -> flagged by sliding window only
    t = d0 + dt.timedelta(minutes=24, seconds=32)
    for i in range(110):
        ev.append((t, '194.180.48.77', '/login', 429 if i > 30 else 401, 'Go-http-client/1.1'))
        t += dt.timedelta(seconds=0.5)
    ev.sort(key=lambda e: e[0])
    lines, parsed = [], []
    for ts, ip, p, st, ua in ev:
        rt = 30.0 if st == 504 else rng.uniform(0.001, 0.4)
        sz = {200: 8123, 304: 0, 404: 153, 401: 98, 429: 169, 502: 157, 504: 167}[st]
        lines.append(nginx_line(ts, ip, 'GET', p, st, sz, ua, rt))
        parsed.append((ts.timestamp(), ip, p.split('?')[0], st))
    bad = ['', 'upstream timed out (110: Connection timed out) while reading response header from upstream',
           '14.161.2.3 - - [10/Dec/2026:15:07:13 +0700] "\\x16\\x03\\x01\\x00\\xa5\\x01\\x00" 400 157 "-" "-" rt=0.000',
           '14.161.2.4 - - [10/Dec/2026:15:07:1', '- - - [-] "-" - - "-" "-"',
           '14.161.2.5 - - [10/Dec/2026:15:08:00 +0700] "GET / HTTP/1.1" 2OO 8123 "-" "curl" rt=0.01']
    malformed = 0
    for i in range(33):
        lines.insert(rng.randint(0, len(lines)), bad[i % len(bad)])
        malformed += 1
    rep = analyze(parsed, malformed, len(lines), count_status=None, threshold=100, ep_status=FLOOD_STATUS, ep_min=50)
    rep['blocklist'] = [x['ip'] for x in rep['flagged_ips']]
    return '\n'.join(lines) + '\n', rep
