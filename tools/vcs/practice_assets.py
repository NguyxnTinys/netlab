# -*- coding: utf-8 -*-
"""Dữ liệu mẫu & mã kiểm thử dùng chung cho bộ luyện tập (tách từ practice.py)."""
import base64

SCAN_TXT = """
No.    Time (UTC)       Source          Destination     Proto    Len    Info
1      09:00:01.000100  172.20.1.50     172.20.1.10     TCP      74     52144 → 21 [SYN] Seq=0 Win=64240 Len=0
2      09:00:01.000400  172.20.1.10     172.20.1.50     TCP      54     21 → 52144 [RST, ACK] Seq=0 Ack=1 Win=0 Len=0
3      09:00:01.004100  172.20.1.50     172.20.1.10     TCP      74     52146 → 22 [SYN] Seq=0 Win=64240 Len=0
4      09:00:01.004300  172.20.1.10     172.20.1.50     TCP      74     22 → 52146 [SYN, ACK] Seq=0 Ack=1 Win=65160 Len=0
5      09:00:01.004400  172.20.1.50     172.20.1.10     TCP      66     52146 → 22 [ACK] Seq=1 Ack=1 Win=502 Len=0
6      09:00:01.004600  172.20.1.50     172.20.1.10     TCP      66     52146 → 22 [RST, ACK] Seq=1 Ack=1 Win=502 Len=0
7      09:00:01.008200  172.20.1.50     172.20.1.10     TCP      74     52147 → 23 [SYN] Seq=0 Win=64240 Len=0
8      09:00:01.008500  172.20.1.10     172.20.1.50     TCP      54     23 → 52147 [RST, ACK] Seq=0 Ack=1 Win=0 Len=0
9      09:00:01.012300  172.20.1.50     172.20.1.10     TCP      74     52149 → 80 [SYN] Seq=0 Win=64240 Len=0
10     09:00:01.012500  172.20.1.10     172.20.1.50     TCP      74     80 → 52149 [SYN, ACK] Seq=0 Ack=1 Win=65160 Len=0
11     09:00:01.012600  172.20.1.50     172.20.1.10     TCP      66     52149 → 80 [ACK] Seq=1 Ack=1 Win=502 Len=0
12     09:00:01.012800  172.20.1.50     172.20.1.10     TCP      66     52149 → 80 [RST, ACK] Seq=1 Ack=1 Win=502 Len=0
13     09:00:01.016400  172.20.1.50     172.20.1.10     TCP      74     52150 → 443 [SYN] Seq=0 Win=64240 Len=0
14     09:00:01.016600  172.20.1.10     172.20.1.50     TCP      54     443 → 52150 [RST, ACK] Seq=0 Ack=1 Win=0 Len=0
15     09:00:01.020500  172.20.1.50     172.20.1.10     TCP      74     52152 → 3389 [SYN] Seq=0 Win=64240 Len=0
16     09:00:02.021000  172.20.1.50     172.20.1.10     TCP      74     52152 → 3389 [SYN] Seq=0 Win=64240 Len=0  [TCP Retransmission]
17     09:00:01.024700  172.20.1.50     172.20.1.10     TCP      74     52153 → 8080 [SYN] Seq=0 Win=64240 Len=0
18     09:00:01.024900  172.20.1.10     172.20.1.50     TCP      74     8080 → 52153 [SYN, ACK] Seq=0 Ack=1 Win=65160 Len=0
19     09:00:01.025000  172.20.1.50     172.20.1.10     TCP      66     52153 → 8080 [ACK] Seq=1 Ack=1 Win=502 Len=0
20     09:00:01.025200  172.20.1.50     172.20.1.10     TCP      66     52153 → 8080 [RST, ACK] Seq=1 Ack=1 Win=502 Len=0
"""

ARP_TXT = """
No.    Time (UTC)       Source            Destination       Proto  Len  Info
1      10:00:00.100000  aa:aa:aa:00:00:10 Broadcast         ARP    42   Who has 192.168.1.1? Tell 192.168.1.10
2      10:00:00.100300  00:1a:2b:3c:4d:01 aa:aa:aa:00:00:10 ARP    60   192.168.1.1 is at 00:1a:2b:3c:4d:01
3      10:00:05.000000  de:ad:be:ef:00:66 aa:aa:aa:00:00:10 ARP    60   192.168.1.1 is at de:ad:be:ef:00:66 (duplicate use of 192.168.1.1 detected!)
4      10:00:05.000200  de:ad:be:ef:00:66 00:1a:2b:3c:4d:01 ARP    60   192.168.1.10 is at de:ad:be:ef:00:66
5      10:00:07.000000  de:ad:be:ef:00:66 aa:aa:aa:00:00:10 ARP    60   192.168.1.1 is at de:ad:be:ef:00:66 (duplicate use of 192.168.1.1 detected!)
6      10:00:07.000200  de:ad:be:ef:00:66 00:1a:2b:3c:4d:01 ARP    60   192.168.1.10 is at de:ad:be:ef:00:66
7      10:00:08.312000  192.168.1.10      203.0.113.9       HTTP   412  POST /login HTTP/1.1
8      10:00:08.312210  192.168.1.10      203.0.113.9       HTTP   412  POST /login HTTP/1.1  [TCP Dup]  (eth.src de:ad:be:ef:00:66, ip.ttl 63)
"""

_B32 = base64.b32encode(b'user=svc_backup;pass=Bk@2026').decode().rstrip('=').lower()

DNS_TXT = """
No.  Time (UTC)       Source         Destination   Proto Len  Info
1    11:20:00.012000  10.8.0.23      10.8.0.1      DNS   78   Standard query 0x11a0 A www.google.com
2    11:20:00.403000  10.8.0.23      10.8.0.1      DNS   112  Standard query 0x5b21 TXT {a}.0.t.sync-cdn.net
3    11:20:05.391000  10.8.0.23      10.8.0.1      DNS   112  Standard query 0x7c02 TXT {b}.1.t.sync-cdn.net
4    11:20:06.800000  10.8.0.31      10.8.0.1      DNS   80   Standard query 0x0c33 A teams.microsoft.com
5    11:20:10.420000  10.8.0.23      10.8.0.1      DNS   96   Standard query 0x9d44 TXT hb.2.t.sync-cdn.net
6    11:20:15.388000  10.8.0.23      10.8.0.1      DNS   96   Standard query 0x2e55 TXT hb.3.t.sync-cdn.net
7    11:20:20.407000  10.8.0.23      10.8.0.1      DNS   96   Standard query 0x4f66 TXT hb.4.t.sync-cdn.net
""".format(a=_B32[:24], b=_B32[24:])

FLOOD_TXT = """
No.  Time (UTC)       Source           Destination     Proto Len   Info
1    14:00:00.000011  91.121.7.4       203.0.113.10    NTP   482   NTP Version 2, private (mode 7) response  sport 123
2    14:00:00.000015  185.62.188.20    203.0.113.10    NTP   482   NTP Version 2, private (mode 7) response  sport 123
3    14:00:00.000019  45.33.12.90      203.0.113.10    NTP   482   NTP Version 2, private (mode 7) response  sport 123
4    14:00:00.000023  103.25.61.7      203.0.113.10    IPv4  1514  Fragmented IP protocol (proto=UDP 17, off=1480)
5    14:00:00.000027  91.121.7.4       203.0.113.10    NTP   482   NTP Version 2, private (mode 7) response  sport 123
# Statistics → Capture File Properties: 4 800 000 gói trong 4,0 giây; Endpoints: 31 207 IP nguồn, tất cả sport 123
"""

ACC_TXT = """
203.0.113.7 - - [10/Dec/2026:09:00:01 +0700] "GET /item.php?id=5 HTTP/1.1" 200 4821 "-" "Mozilla/5.0 Chrome/131" rt=0.031
203.0.113.7 - - [10/Dec/2026:09:00:09 +0700] "GET /item.php?id=5%27 HTTP/1.1" 500 612 "-" "Mozilla/5.0 Chrome/131" rt=0.012
203.0.113.7 - - [10/Dec/2026:09:00:15 +0700] "GET /item.php?id=5%20AND%201%3D1 HTTP/1.1" 200 4821 "-" "Mozilla/5.0 Chrome/131" rt=0.030
203.0.113.7 - - [10/Dec/2026:09:00:22 +0700] "GET /item.php?id=5%20AND%201%3D2 HTTP/1.1" 200 1290 "-" "Mozilla/5.0 Chrome/131" rt=0.011
203.0.113.7 - - [10/Dec/2026:09:00:30 +0700] "GET /page.php?f=../../../../etc/passwd HTTP/1.1" 200 3310 "-" "Mozilla/5.0 Chrome/131" rt=0.009
203.0.113.7 - - [10/Dec/2026:09:00:37 +0700] "GET /page.php?f=about HTTP/1.1" 200 3310 "-" "Mozilla/5.0 Chrome/131" rt=0.008
203.0.113.7 - - [10/Dec/2026:09:00:44 +0700] "GET /search?q=%27%20OR%20SLEEP(5)--%20 HTTP/1.1" 200 2210 "-" "Mozilla/5.0 Chrome/131" rt=0.020
203.0.113.7 - - [10/Dec/2026:09:00:51 +0700] "GET /admin/backup.zip HTTP/1.1" 403 199 "-" "Mozilla/5.0 Chrome/131" rt=0.001
203.0.113.7 - - [10/Dec/2026:09:00:58 +0700] "GET /item.php?id=-5%20UNION%20SELECT%201,group_concat(email,0x3a,pass),3%20FROM%20users HTTP/1.1" 200 38114 "-" "Mozilla/5.0 Chrome/131" rt=0.140
"""

AUTH_TXT = """
Dec 10 09:05:12 web01 sshd[2210]: Failed password for root from 203.0.113.7 port 50122 ssh2
Dec 10 09:05:31 web01 sshd[2214]: Accepted password for webadmin from 203.0.113.7 port 50131 ssh2
Dec 10 09:06:02 web01 sudo: webadmin : TTY=pts/0 ; PWD=/home/webadmin ; USER=root ; COMMAND=/usr/bin/less /var/log/syslog
Dec 10 09:06:40 web01 useradd[2290]: new user: name=nginx-cache, UID=0, GID=0, home=/var/cache/nginx, shell=/bin/sh
Dec 10 09:07:15 web01 sshd[2301]: Accepted publickey for nginx-cache from 203.0.113.7 port 50160 ssh2
"""

IPT_RULES = """
# iptables -L INPUT -n --line-numbers   (policy DROP)
1  ACCEPT  all  --  0.0.0.0/0      0.0.0.0/0     ctstate RELATED,ESTABLISHED
2  ACCEPT  tcp  --  10.0.0.0/8     0.0.0.0/0     tcp dpt:22
3  DROP    tcp  --  0.0.0.0/0      0.0.0.0/0     tcp dpt:22
4  ACCEPT  tcp  --  0.0.0.0/0      0.0.0.0/0     multiport dports 80,443
5  DROP    all  --  198.51.100.0/24 0.0.0.0/0
"""

PARSE_TESTS = r'''
from datetime import datetime, timezone
OK = '1.2.3.4 - - [08/Dec/2026:10:00:01 +0700] "GET /a/b?x=1 HTTP/1.1" 404 196 "-" "curl/8.0" 1200'
def t_ok():
    r = parse_line(OK)
    assert r is not None, "dòng hợp lệ lại trả về None"
    assert len(r) == 4, "phải trả về tuple 4 phần tử (epoch, ip, path, status)"
    ep, ip, path, st = r
    assert ip == "1.2.3.4", f"ip sai: {ip!r}"
    assert path == "/a/b", f"path phải bỏ query string: {path!r}"
    assert st == 404 and isinstance(st, int), f"status phải là int 404: {st!r}"
    exp = datetime(2026, 12, 8, 3, 0, 1, tzinfo=timezone.utc).timestamp()
    assert abs(ep - exp) < 1e-6, f"epoch sai (nhớ múi giờ +0700): {ep} != {exp}"
check("Parse dòng hợp lệ (ip, path bỏ query, status int, epoch UTC)", t_ok)
def t_bad():
    for bad in ["", "-", 'GET / HTTP/1.1', '1.2.3.4 - - [08/Dec/2026:10:0', '1.2.3.4 - - [99/Foo/2026:25:61:00 +0700] "GET / HTTP/1.1" 200 1 "-" "x" 1',
                '1.2.3.4 - - [08/Dec/2026:10:00:01 +0700] "GET / HTTP/1.1" 2OO 1 "-" "x" 1', '\x16\x03\x01\x00']:
        assert parse_line(bad) is None, f"dòng hỏng phải trả None: {bad!r}"
check("Dòng hỏng / ngày sai / status sai → None (không ném exception)", t_bad)
def t_post():
    r = parse_line('10.0.0.9 - admin [08/Dec/2026:23:59:59 +0700] "POST /api/login HTTP/2.0" 401 98 "https://x/" "Mozilla/5.0 (X11)" 5321')
    assert r and r[2] == "/api/login" and r[3] == 401 and r[1] == "10.0.0.9", f"kết quả: {r!r}"
check("Có user, HTTP/2.0, UA có dấu cách", t_post)
'''

PARSE_STARTER = r'''
import re
from datetime import datetime

LINE_RE = re.compile(r"")   # TODO: viết regex cho combined log

def parse_line(line):
    """Trả về (epoch: float, ip: str, path: str, status: int) hoặc None nếu dòng hỏng."""
    # TODO
    return None
'''

PARSE_SOLUTION = r'''
import re
from datetime import datetime

LINE_RE = re.compile(
    r'^(?P<ip>\d{1,3}(?:\.\d{1,3}){3}) \S+ \S+ \[(?P<ts>[^\]]+)\] '
    r'"(?P<method>[A-Z]+) (?P<path>\S+) HTTP/[\d.]+" (?P<status>\d{3}) (?P<size>\d+|-)')

def parse_line(line):
    m = LINE_RE.match(line)
    if not m:
        return None
    try:
        ts = datetime.strptime(m["ts"], "%d/%b/%Y:%H:%M:%S %z")
    except ValueError:
        return None
    return ts.timestamp(), m["ip"], m["path"].split("?", 1)[0], int(m["status"])
'''

WIN_STARTER = r'''
from collections import deque

def max_in_window(timestamps, window=60):
    """timestamps đã sắp tăng dần (giây). Trả về số sự kiện lớn nhất nằm trong
    một cửa sổ nửa mở dài `window` giây (hai mốc cách nhau >= window thì KHÔNG cùng cửa sổ)."""
    # TODO: dùng deque, mỗi phần tử vào/ra đúng 1 lần -> O(n)
    return 0
'''

WIN_SOLUTION = r'''
from collections import deque

def max_in_window(timestamps, window=60):
    q, best = deque(), 0
    for t in timestamps:
        q.append(t)
        while t - q[0] >= window:
            q.popleft()
        best = max(best, len(q))
    return best
'''

WIN_TESTS = r'''
check("Danh sách rỗng → 0", lambda: _eq(max_in_window([]), 0))
check("26 sự kiện cách nhau 1 s → 26", lambda: _eq(max_in_window(list(range(26))), 26))
check("Hai mốc cách đúng 60 s không cùng cửa sổ (nửa mở) → 1", lambda: _eq(max_in_window([0, 60]), 1))
check("Cách 59.9 s vẫn cùng cửa sổ → 2", lambda: _eq(max_in_window([0, 59.9]), 2))
check("Burst vắt qua ranh giới phút (12 + 14) → 26", lambda: _eq(max_in_window([48 + i for i in range(26)]), 26))
check("Quét chậm 1 sự kiện / 3.4 s → 18", lambda: _eq(max_in_window([i * 3.4 for i in range(90)]), 18))
def t_perf():
    import time
    ts = [i // 100 for i in range(200_000)]   # 100 sự kiện mỗi giây
    t0 = time.time(); r = max_in_window(ts); dt = time.time() - t0
    _eq(r, 6000); assert dt < 3, f"quá chậm ({dt:.1f}s) – có đang lặp lồng nhau O(n²)?"
check("200 000 sự kiện chạy nhanh (O(n))", t_perf)
'''

ANALYZE_SAMPLE = [
    '9.9.9.9 - - [08/Dec/2026:10:00:00 +0700] "GET / HTTP/1.1" 200 5100 "-" "ua" 100',
] + ['5.5.5.5 - - [08/Dec/2026:10:00:%02d +0700] "GET /wp-login.php?x=%d HTTP/1.1" 404 196 "-" "scan" 100' % (i, i) for i in range(0, 8)] + [
    'garbage line',
    '6.6.6.6 - - [08/Dec/2026:10:00:10 +0700] "POST /api/login HTTP/1.1" 401 98 "-" "ua" 100',
    '6.6.6.6 - - [08/Dec/2026:10:01:20 +0700] "POST /api/login HTTP/1.1" 401 98 "-" "ua" 100',
    '6.6.6.6 - - [08/Dec/2026:10:02:30 +0700] "POST /api/login HTTP/1.1" 401 98 "-" "ua" 100',
    '7.7.7.7 - - [08/Dec/2026:10:00:58 +0700] "GET /admin HTTP/1.1" 403 199 "-" "ua" 100',
    '7.7.7.7 - - [08/Dec/2026:10:00:59 +0700] "GET /admin HTTP/1.1" 403 199 "-" "ua" 100',
    '7.7.7.7 - - [08/Dec/2026:10:01:00 +0700] "GET /admin HTTP/1.1" 403 199 "-" "ua" 100',
    '7.7.7.7 - - [08/Dec/2026:10:01:01 +0700] "GET /admin HTTP/1.1" 500 199 "-" "ua" 100',
    '',
]

ANALYZE_STARTER = r'''
import re, json
from collections import Counter, defaultdict, deque
from datetime import datetime, timezone

ERR = {401, 403, 404, 500}
LINE_RE = re.compile(
    r'^(?P<ip>\d{1,3}(?:\.\d{1,3}){3}) \S+ \S+ \[(?P<ts>[^\]]+)\] '
    r'"(?P<method>[A-Z]+) (?P<path>\S+) HTTP/[\d.]+" (?P<status>\d{3}) (?P<size>\d+|-)')

def analyze(lines, threshold=3, window=60, min_endpoint_errors=3):
    """Trả về dict: summary{total_lines, parsed, malformed, threshold, window_seconds},
    flagged_ips[{ip, max_errors_in_window, window_start, total_errors}] (lỗi > threshold),
    suspicious_endpoints[{path, errors, status_counts}] (errors >= min_endpoint_errors)."""
    # TODO: một vòng lặp duy nhất qua `lines` (có thể là file object rất lớn)
    return {}
'''

ANALYZE_TESTS = r'''
SAMPLE = __SAMPLE__
EXPECTED = __EXPECTED__
R = analyze(iter(SAMPLE))
check("summary đúng (total/parsed/malformed)", lambda: _eq({k: R.get("summary", {}).get(k) for k in ("total_lines", "parsed", "malformed")},
      {k: EXPECTED["summary"][k] for k in ("total_lines", "parsed", "malformed")}))
check("Tập IP bị gắn cờ đúng (> threshold, cửa sổ trượt)", lambda: _eq(sorted(x["ip"] for x in R.get("flagged_ips", [])), sorted(x["ip"] for x in EXPECTED["flagged_ips"])))
check("max_errors_in_window & window_start đúng", lambda: _eq({x["ip"]: (x["max_errors_in_window"], x["window_start"]) for x in R.get("flagged_ips", [])},
      {x["ip"]: (x["max_errors_in_window"], x["window_start"]) for x in EXPECTED["flagged_ips"]}))
check("suspicious_endpoints đúng (path bỏ query, status_counts)", lambda: _eq({x["path"]: x["status_counts"] for x in R.get("suspicious_endpoints", [])},
      {x["path"]: x["status_counts"] for x in EXPECTED["suspicious_endpoints"]}))
def t_stream():
    def gen():
        yield from SAMPLE
    analyze(gen())
check("Chạy được với generator (không dùng len()/index – sẵn sàng cho file lớn)", t_stream)
'''

BL_STARTER = r'''
import ipaddress, json

def build_blocklist(flagged, whitelist_cidrs, already_blocked):
    """flagged: list IP (có thể trùng, có thể có chuỗi rác).
    Trả về list IP hợp lệ, KHÔNG thuộc whitelist, CHƯA bị chặn, không trùng, sắp xếp theo giá trị IP."""
    # TODO
    return []

def make_payload(ips, ttl_seconds=3600):
    """Trả về chuỗi JSON: {"action": "block", "ttl_seconds": ..., "ips": [...]}"""
    # TODO
    return ""
'''

BL_SOLUTION = r'''
import ipaddress, json

def build_blocklist(flagged, whitelist_cidrs, already_blocked):
    nets = [ipaddress.ip_network(c, strict=False) for c in whitelist_cidrs]
    done = {ipaddress.ip_address(x) for x in already_blocked}
    out = set()
    for raw in flagged:
        try:
            ip = ipaddress.ip_address(str(raw).strip())
        except ValueError:
            continue
        if ip in done or any(ip in n for n in nets):
            continue
        out.add(ip)
    return [str(x) for x in sorted(out, key=lambda a: (a.version, a))]   # IPv4 trước IPv6

def make_payload(ips, ttl_seconds=3600):
    return json.dumps({"action": "block", "ttl_seconds": int(ttl_seconds), "ips": list(ips)})
'''

BL_TESTS = r'''
import json
F = ["45.142.212.17", "10.0.5.20", "45.142.212.17", "103.97.125.11", "not-an-ip", "1.1.1.1", "203.0.113.9 ", "2001:db8::1"]
WL = ["10.0.0.0/8", "1.1.1.0/24"]
DONE = ["103.97.125.11"]
check("Lọc whitelist, đã chặn, trùng, rác; sắp theo IP", lambda: _eq(build_blocklist(F, WL, DONE), ["45.142.212.17", "203.0.113.9", "2001:db8::1"]))
check("Danh sách rỗng → []", lambda: _eq(build_blocklist([], WL, DONE), []))
def t_payload():
    p = json.loads(make_payload(["1.2.3.4"], 600))
    _eq(p, {"action": "block", "ttl_seconds": 600, "ips": ["1.2.3.4"]})
check("make_payload đúng JSON", t_payload)
'''

ANALYZE_SOLUTION = PARSE_SOLUTION.strip() + '\n\n' + r'''
from collections import Counter, defaultdict, deque
from datetime import timezone
ERR = {401, 403, 404, 500}

def iso(e):
    return datetime.fromtimestamp(e, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

def analyze(lines, threshold=3, window=60, min_endpoint_errors=3):
    win, peak, tot = defaultdict(deque), {}, Counter()
    eps = defaultdict(Counter)
    total = bad = 0
    for line in lines:
        total += 1
        r = parse_line(line.rstrip("\r\n"))
        if r is None:
            bad += 1
            continue
        ts, ip, path, st = r
        if st not in ERR:
            continue
        tot[ip] += 1
        eps[path][str(st)] += 1
        q = win[ip]; q.append(ts)
        while ts - q[0] >= window:
            q.popleft()
        if len(q) > peak.get(ip, (0, 0))[0]:
            peak[ip] = (len(q), q[0])
    flagged = sorted(({"ip": ip, "max_errors_in_window": c, "window_start": iso(w), "total_errors": tot[ip]}
                      for ip, (c, w) in peak.items() if c > threshold), key=lambda x: (-x["max_errors_in_window"], x["ip"]))
    endpoints = sorted(({"path": p, "errors": sum(c.values()), "status_counts": dict(sorted(c.items()))}
                        for p, c in eps.items() if sum(c.values()) >= min_endpoint_errors), key=lambda x: (-x["errors"], x["path"]))
    return {"summary": {"total_lines": total, "parsed": total - bad, "malformed": bad, "threshold": threshold, "window_seconds": window},
            "flagged_ips": flagged, "suspicious_endpoints": endpoints}
'''
