#!/usr/bin/env python3
"""Phát hiện IP gây HTTP flood (> N request trong cửa sổ trượt 60 giây) từ Nginx access log và xuất blocklist.

Cách chạy:
    python3 solve03_flood.py access.log -n 100 -o report.json --blocklist blocklist.txt
    BLOCK_API_TOKEN=xxx python3 solve03_flood.py access.log --push https://waf.local/api/v1/blocklist   # mặc định chỉ dry-run
"""
import argparse
import json
import os
import re
import sys
import urllib.request
from collections import Counter, defaultdict, deque
from datetime import datetime, timezone

LINE_RE = re.compile(
    r'^(?P<ip>\d{1,3}(?:\.\d{1,3}){3}) \S+ \S+ \[(?P<ts>[^\]]+)\] '
    r'"(?P<method>[A-Z]+) (?P<path>\S+) HTTP/[\d.]+" (?P<status>\d{3}) (?P<size>\d+) '
    r'"[^"]*" "[^"]*" rt=(?P<rt>[\d.]+)$'
)
OVERLOAD_STATUSES = {429, 500, 502, 503, 504}


def parse_line(line):
    m = LINE_RE.match(line)
    if not m:
        return None
    try:
        ts = datetime.strptime(m['ts'], '%d/%b/%Y:%H:%M:%S %z')
    except ValueError:
        return None
    return ts.timestamp(), m['ip'], m['path'].split('?', 1)[0], int(m['status'])


def iso(epoch):
    return datetime.fromtimestamp(epoch, timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def analyze(lines, threshold, window, min_endpoint_errors):
    windows = defaultdict(deque)
    peak, total_req = {}, Counter()
    endpoints = defaultdict(Counter)
    total = malformed = 0
    for line in lines:
        total += 1
        rec = parse_line(line.rstrip('\r\n'))
        if rec is None:
            malformed += 1
            continue
        ts, ip, path, status = rec
        if status in OVERLOAD_STATUSES:
            endpoints[path][str(status)] += 1
        total_req[ip] += 1
        q = windows[ip]
        q.append(ts)
        while ts - q[0] >= window:
            q.popleft()
        if len(q) > peak.get(ip, (0, 0))[0]:
            peak[ip] = (len(q), q[0])
    flagged = sorted(
        ({'ip': ip, 'max_errors_in_window': c, 'window_start': iso(ws), 'total_errors': total_req[ip]}
         for ip, (c, ws) in peak.items() if c > threshold),
        key=lambda x: (-x['max_errors_in_window'], x['ip']))
    suspicious = sorted(
        ({'path': p, 'errors': sum(c.values()), 'status_counts': dict(sorted(c.items()))}
         for p, c in endpoints.items() if sum(c.values()) >= min_endpoint_errors),
        key=lambda x: (-x['errors'], x['path']))
    return {
        'summary': {'total_lines': total, 'parsed': total - malformed, 'malformed': malformed,
                    'threshold': threshold, 'window_seconds': window},
        'flagged_ips': flagged,
        'suspicious_endpoints': suspicious,
        'blocklist': [x['ip'] for x in flagged],
    }


def push_blocklist(url, ips, ttl=3600):
    token = os.environ.get('BLOCK_API_TOKEN')
    if not token:
        raise RuntimeError('thiếu biến môi trường BLOCK_API_TOKEN')
    body = json.dumps({'action': 'block', 'ttl_seconds': ttl, 'ips': ips}).encode()
    req = urllib.request.Request(url, data=body, method='POST',
                                 headers={'Authorization': 'Bearer ' + token, 'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=10) as resp:
        return resp.status


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('logfile')
    ap.add_argument('-n', '--threshold', type=int, default=100)
    ap.add_argument('-w', '--window', type=int, default=60)
    ap.add_argument('--min-endpoint-errors', type=int, default=50)
    ap.add_argument('-o', '--output', default='report.json')
    ap.add_argument('--blocklist', default='blocklist.txt')
    ap.add_argument('--push', metavar='URL', help='gọi API chặn (cần BLOCK_API_TOKEN); không có thì chỉ dry-run')
    args = ap.parse_args(argv)
    try:
        with open(args.logfile, encoding='utf-8', errors='replace') as fh:
            report = analyze(fh, args.threshold, args.window, args.min_endpoint_errors)
    except OSError as e:
        print('Không đọc được file: %s' % e, file=sys.stderr)
        return 1
    with open(args.output, 'w', encoding='utf-8') as out:
        json.dump(report, out, indent=2, ensure_ascii=False)
    with open(args.blocklist, 'w') as out:
        out.write('\n'.join(report['blocklist']) + '\n')
    print('%d IP vượt ngưỡng -> %s' % (len(report['blocklist']), args.blocklist))
    if args.push:
        try:
            print('API trả về HTTP %d' % push_blocklist(args.push, report['blocklist']))
        except Exception as e:  # mạng lỗi không được làm mất report đã ghi
            print('Đẩy blocklist thất bại: %s' % e, file=sys.stderr)
            return 2
    else:
        print('[dry-run] sẽ chặn: %s' % ', '.join(report['blocklist']))
    return 0


if __name__ == '__main__':
    sys.exit(main())
