#!/usr/bin/env python3
"""Phát hiện IP có > N request lỗi trong cửa sổ trượt 60 giây (Apache/Nginx combined log).

Cách chạy:
    python3 solve01_access_log.py access.log -n 20 -w 60 -o report.json
Đặc điểm:
    - Đọc streaming từng dòng (file hàng trăm MB vẫn ổn, bộ nhớ ~ O(số IP x cửa sổ)).
    - Dòng sai định dạng được đếm vào 'malformed', không làm script dừng.
"""
import argparse
import json
import re
import sys
from collections import Counter, defaultdict, deque
from datetime import datetime, timezone

LINE_RE = re.compile(
    r'^(?P<ip>\d{1,3}(?:\.\d{1,3}){3}) \S+ \S+ \[(?P<ts>[^\]]+)\] '
    r'"(?P<method>[A-Z]+) (?P<path>\S+) HTTP/[\d.]+" (?P<status>\d{3}) (?P<size>\d+|-)'
)
ERROR_STATUSES = {401, 403, 404, 500}


def parse_line(line):
    """Trả về (epoch, ip, path, status) hoặc None nếu dòng sai định dạng."""
    m = LINE_RE.match(line)
    if not m:
        return None
    ip = m['ip']
    if any(int(octet) > 255 for octet in ip.split('.')):
        return None
    try:
        ts = datetime.strptime(m['ts'], '%d/%b/%Y:%H:%M:%S %z')
    except ValueError:
        return None
    return ts.timestamp(), ip, m['path'].split('?', 1)[0], int(m['status'])


def iso(epoch):
    return datetime.fromtimestamp(epoch, timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def analyze(lines, threshold, window, min_endpoint_errors):
    windows = defaultdict(deque)        # ip -> timestamps lỗi trong cửa sổ hiện tại
    peak = {}                           # ip -> (max_count, window_start)
    total_errors = Counter()
    endpoints = defaultdict(Counter)    # path -> Counter(status)
    total = malformed = 0

    for line in lines:
        total += 1
        rec = parse_line(line.rstrip('\r\n'))
        if rec is None:
            malformed += 1
            continue
        ts, ip, path, status = rec
        if status not in ERROR_STATUSES:
            continue
        total_errors[ip] += 1
        endpoints[path][str(status)] += 1
        q = windows[ip]
        q.append(ts)
        while ts - q[0] >= window:      # cửa sổ [t-window, t] nửa mở
            q.popleft()
        if len(q) > peak.get(ip, (0, 0))[0]:
            peak[ip] = (len(q), q[0])

    flagged = sorted(
        ({'ip': ip, 'max_errors_in_window': c, 'window_start': iso(ws), 'total_errors': total_errors[ip]}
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
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('logfile')
    ap.add_argument('-n', '--threshold', type=int, default=20, help='gắn cờ khi số lỗi trong cửa sổ > N')
    ap.add_argument('-w', '--window', type=int, default=60, help='độ dài cửa sổ trượt (giây)')
    ap.add_argument('--min-endpoint-errors', type=int, default=10)
    ap.add_argument('-o', '--output', default='report.json')
    args = ap.parse_args(argv)
    try:
        with open(args.logfile, encoding='utf-8', errors='replace') as fh:
            report = analyze(fh, args.threshold, args.window, args.min_endpoint_errors)
    except OSError as e:
        print('Không đọc được file: %s' % e, file=sys.stderr)
        return 1
    with open(args.output, 'w', encoding='utf-8') as out:
        json.dump(report, out, indent=2, ensure_ascii=False)
    print('Đã ghi %s: %d IP bị gắn cờ, %d dòng lỗi định dạng'
          % (args.output, len(report['flagged_ips']), report['summary']['malformed']))
    return 0


if __name__ == '__main__':
    sys.exit(main())
