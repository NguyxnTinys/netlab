#!/usr/bin/env python3
"""Đề VCS V2 – Network Security (trắc nghiệm), soạn lại từ Google Cybersecurity
Course 3 "Connect and Protect: Networks and Network Security".

Chọn lọc 20 câu/4 module (80 câu), cân bằng độ khó, chuyển sang khuôn `mcq`
của bộ Thi VCS (bỏ tiền tố "A."/"B."; map đáp án chữ -> index; giữ phần
giải thích đã có sẵn 'Vì sao đúng' + 'Phân tích các phương án còn lại').

build() trả về một dict exam để build_vcs_exam.py nhét vào bundle.
"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
SRC = os.path.join(ROOT, 'js', 'google_cybersecurity_data.js')

MODULES = [
    ('3.1', 'Phần 1 – Kiến trúc mạng (Network architecture)'),
    ('3.2', 'Phần 2 – Vận hành mạng (Network operations)'),
    ('3.3', 'Phần 3 – Chống xâm nhập mạng (Secure against network intrusions)'),
    ('3.4', 'Phần 4 – Gia cố an ninh (Security hardening)'),
]
# 12 câu/module (48 câu/60 phút), cân bằng độ khó
TARGET = [('Nhận biết', 4), ('Thông hiểu', 4), ('Vận dụng', 4)]
LEVEL_ORDER = {'Nhận biết': 0, 'Thông hiểu': 1, 'Vận dụng': 2}
LETTER = {'A': 0, 'B': 1, 'C': 2, 'D': 3}


def _load_course3():
    s = open(SRC, encoding='utf-8').read()
    i, j = s.find('['), s.rfind(']')
    data = json.loads(s[i:j + 1])
    return [d for d in data if d.get('courseId') == 3]


def _even(seq, n):
    """lấy n phần tử trải đều, tất định."""
    if len(seq) <= n:
        return list(seq)
    step = len(seq) / n
    return [seq[int(k * step)] for k in range(n)]


def _pick_module(items):
    by = {}
    for d in sorted(items, key=lambda x: x['id']):
        by.setdefault(d['level'], []).append(d)
    total = sum(n for _, n in TARGET)
    chosen = []
    for lv, n in TARGET:
        chosen += _even(by.get(lv, []), n)
    # bù nếu thiếu (hiếm) bằng câu còn lại theo id
    if len(chosen) < total:
        picked = {d['id'] for d in chosen}
        for d in sorted(items, key=lambda x: x['id']):
            if d['id'] not in picked:
                chosen.append(d)
                if len(chosen) >= total:
                    break
    chosen = chosen[:total]
    chosen.sort(key=lambda d: (LEVEL_ORDER.get(d['level'], 9), d['id']))
    return chosen


def _mcq(d, qid):
    opts = [re.sub(r'^[A-D]\.\s*', '', o).strip() for o in d['options']]
    ans = LETTER[d['correctAnswers'][0]]
    return {
        'type': 'mcq', 'id': qid, 'points': 1,
        'topic': d.get('topic', ''),
        'q': d['question'].strip(),
        'options': opts,
        'answer': ans,
        'explain': d['explanation'].strip(),
    }


def build():
    c3 = _load_course3()
    parts = []
    qn = 0
    for pi, (mod, ptitle) in enumerate(MODULES, start=1):
        items = [d for d in c3 if d.get('moduleId') == mod]
        picked = _pick_module(items)
        part_items = [{
            'type': 'section', 'id': 's%d' % pi,
            'title': '%s — %d câu (%d điểm)' % (ptitle, len(picked), len(picked)),
            'md': '', 'artifacts': [],
        }]
        for d in picked:
            qn += 1
            part_items.append(_mcq(d, 'q%d' % qn))
        parts.append({
            'id': 'p%d' % pi, 'title': ptitle, 'points': len(picked),
            'suggestMin': 15, 'goal': 'Trắc nghiệm có giải thích; chấm tự động.',
            'items': part_items,
        })

    intro = (
        'Bối cảnh: **Bộ đề V2 – Network Security** (trắc nghiệm), soạn lại và chọn lọc từ '
        'giáo trình *Google Cybersecurity – Course 3: Connect and Protect: Networks and Network Security*.\n\n'
        '- Gồm **%d câu trắc nghiệm** chia theo 4 module: kiến trúc mạng, vận hành mạng, '
        'chống xâm nhập, gia cố an ninh.\n'
        '- **Chấm tự động** ngay khi nộp; mỗi câu có **giải thích vì sao đúng và vì sao các phương án khác sai**.\n'
        '- Gợi ý: tự làm trước khi mở giải thích; chỗ nào phân vân hãy ghi **Ghi chú** rồi quay lại.'
    ) % qn

    return {
        'id': 'vcs04',
        'title': 'Đề 04 – Network Security V2 (Trắc nghiệm · Google Cyber C3)',
        'short': 'Đề 04',
        'durationMin': 60,
        'intro': intro,
        'parts': parts,
        'artifacts': {},
    }


if __name__ == '__main__':
    ex = build()
    n = sum(1 for p in ex['parts'] for it in p['items'] if it['type'] == 'mcq')
    print('vcs04:', ex['title'])
    print('parts:', len(ex['parts']), '| mcq:', n, '| points:', sum(p['points'] for p in ex['parts']))
