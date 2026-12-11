#!/usr/bin/env python3
"""Phát hiện IP có > N sự kiện lỗi trong cửa sổ trượt 60 giây (file NDJSON sự kiện mạng).

Cách chạy:
    python3 solve02_ndjson.py events.ndjson -n 20 -w 60 -o report.json
Bản ghi hợp lệ: JSON object có ts (ISO-8601), src_ip, path, status (int hoặc chuỗi số).
"""
import argparse
import ipaddress
import json
import sys
from collections import Counter, defaultdict, deque
from datetime import datetime, timezone

ERROR_STATUSES = {401, 403, 404, 500}


def parse_record(line):
    """Trả về (epoch, ip, path, status) hoặc None nếu bản ghi không hợp lệ."""
    line = line.strip().lstrip('﻿')
    if not line:
        return None
    try:
        rec = json.loads(line)
    except json.JSONDecodeError:
        return None
    if not isinstance(rec, dict):
        return None
    try:
        ts = datetime.fromisoformat(str(rec['ts']).replace('Z', '+00:00'))
        if ts.tzinfo is None:
            ts = ts.replace(tzinfo=timezone.utc)
        ip = str(ipaddress.ip_address(rec['src_ip']))
        path = str(rec['path']).split('?', 1)[0]
        status = rec['status']
        if isinstance(status, str):
            status = int(status) if status.strip().isdigit() else None
        if not isinstance(status, int) or isinstance(status, bool):
            return None
    except (KeyError, ValueError, TypeError):
        return None
    return ts.timestamp(), ip, path, status


def iso(epoch):
    return datetime.fromtimestamp(epoch, timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def analyze(lines, threshold, window, min_endpoint_errors):
    windows = defaultdict(deque)
    peak = {}
    total_errors = Counter()
    endpoints = defaultdict(Counter)
    total = malformed = 0
    for line in lines:
        total += 1
        rec = parse_record(line)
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
        while ts - q[0] >= window:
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
    ap.add_argument('eventfile')
    ap.add_argument('-n', '--threshold', type=int, default=20)
    ap.add_argument('-w', '--window', type=int, default=60)
    ap.add_argument('--min-endpoint-errors', type=int, default=10)
    ap.add_argument('-o', '--output', default='report.json')
    args = ap.parse_args(argv)
    try:
        with open(args.eventfile, encoding='utf-8', errors='replace') as fh:
            report = analyze(fh, args.threshold, args.window, args.min_endpoint_errors)
    except OSError as e:
        print('Không đọc được file: %s' % e, file=sys.stderr)
        return 1
    with open(args.output, 'w', encoding='utf-8') as out:
        json.dump(report, out, indent=2, ensure_ascii=False)
    print('Đã ghi %s: %d IP bị gắn cờ, %d bản ghi lỗi' % (
        args.output, len(report['flagged_ips']), report['summary']['malformed']))
    return 0


if __name__ == '__main__':
    sys.exit(main())
