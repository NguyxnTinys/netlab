#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Kiểm tra một đề ôn module: python3 check_module.py content_m3
Quy chuẩn: mỗi phần (mục nhỏ) 5–7 câu, ≥3 mức Bloom/phần, đáp án gốc ở vị trí 0,
lời giải dict {'ok','B','C','D'} không nhắc chữ cái, đáp án đúng không dài lộ liễu,
lý thuyết có đủ khối, phân bố vị trí đáp án sau xáo không lệch."""
import hashlib
import importlib
import random
import re
import sys

LEVELS = ('Nhận biết', 'Thông hiểu', 'Vận dụng', 'Phân tích')
LET = re.compile(r'(?<![0-9A-Za-zÀ-ỹ`_\-])[A-D](?![0-9A-Za-zÀ-ỹ`_\-])')


def pos(q):
    o = list(range(4))
    random.Random(int(hashlib.md5(q.encode('utf-8')).hexdigest(), 16)).shuffle(o)
    return o.index(0)


def main(name):
    sys.path.insert(0, '.')
    m = importlib.import_module(name)
    err, warn = [], []
    P = m.PARTS
    qs = set()
    dist = [0, 0, 0, 0]
    total = 0
    for ptitle, items in P:
        if not 5 <= len(items) <= 7:
            err.append('Phần "%s": %d câu (cần 5–7)' % (ptitle, len(items)))
        lv = set()
        for it in items:
            if len(it) != 5:
                err.append('Câu sai cấu trúc: %r' % (it,)[:80])
                continue
            topic, q, opts, ans, e = it
            total += 1
            tag = q[:50]
            l = topic.split('· ')[-1].strip()
            if l not in LEVELS:
                err.append('topic phải kết thúc "· <mức Bloom>": %s | %s' % (topic, tag))
            lv.add(l)
            if q in qs:
                err.append('Trùng câu hỏi: ' + tag)
            qs.add(q)
            if len(opts) != 4 or len(set(opts)) != 4:
                err.append('Cần 4 phương án khác nhau: ' + tag)
            if ans != 0:
                err.append('Đáp án gốc phải ở vị trí 0: ' + tag)
            if not (isinstance(e, dict) and set(e) == {'ok', 'B', 'C', 'D'}):
                err.append('explain phải là dict ok/B/C/D: ' + tag)
            else:
                for k, v in e.items():
                    if len(v) < 60:
                        warn.append('Lời giải %s ngắn (<60 ký tự): %s' % (k, tag))
                    if LET.search(v):
                        err.append('Lời giải %s nhắc chữ cái phương án: %s → %s' % (k, tag, LET.search(v).group(0)))
            if len(opts) == 4:
                others = sum(len(x) for x in opts[1:]) / 3
                if len(opts[0]) > others * 1.25 + 8:
                    warn.append('Đáp án đúng dài lộ (%d vs ~%d): %s' % (len(opts[0]), others, tag))
            dist[pos(q)] += 1
        if len(lv) < 3:
            err.append('Phần "%s" chỉ có mức %s (cần ≥3 mức Bloom)' % (ptitle, sorted(lv)))
    for k, c in enumerate(dist):
        if total and (c / total < 0.15 or c / total > 0.35):
            warn.append('Vị trí %s có %d/%d đáp án (nên 15–35%%) — sửa nhẹ câu chữ vài câu để xáo khác' % ('ABCD'[k], c, total))
    th = getattr(m, 'THEORY', '')
    if len(th) < 3000:
        err.append('THEORY quá ngắn (%d ký tự)' % len(th))
    if th.count('```') % 2:
        err.append('THEORY: số dấu ``` lẻ (khối mã chưa đóng)')
    if th.count('\n::') and len(re.findall(r'^::[a-z]+', th, re.M)) != len(re.findall(r'^::\s*$', th, re.M)):
        err.append('THEORY: khối ::note chưa đóng bằng dòng "::"')
    if '🔑' not in th:
        warn.append('THEORY nên mở đầu bằng hộp "::note 🔑 Giải nghĩa nhanh"')
    ex = m.build()
    print('%s: %d phần, %d câu, vị trí đáp án A/B/C/D = %s, theory %d ký tự, %d terminal' % (
        ex['id'], len(P), total, dist, len(th), th.count('```term')))
    for w in warn:
        print('  ⚠️ ', w)
    for x in err:
        print('  ❌', x)
    print('KẾT QUẢ:', 'ĐẠT' if not err else 'CHƯA ĐẠT (%d lỗi)' % len(err))
    return 1 if err else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1]))
