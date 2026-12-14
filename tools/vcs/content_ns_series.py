#!/usr/bin/env python3
"""Chuỗi 3 đề VCS Network Security theo bậc khó tăng dần (cơ bản → nâng cao),
soạn từ Google Cybersecurity Course 3. Mỗi đề 80 câu MCQ (20/4 module), tách
theo level nên 3 đề KHÔNG trùng câu nhau.

  vcs05 – Cơ bản     (Nhận biết)
  vcs06 – Trung bình (Thông hiểu)
  vcs07 – Nâng cao   (Vận dụng)

Dùng chung helper với content_ns_v2 (load/even/mcq).
"""
import content_ns_v2 as base

MODULES = base.MODULES  # [(moduleId, tiêu đề phần), ...]

# (eid, short, title, level, adj, goal, số câu/module) — cân cho 60 phút theo độ khó
SERIES = [
    ('vcs05', 'Đề 05', 'Đề 05 – Network Security · Cơ bản (Nhận biết)', 'Nhận biết', 'cơ bản',
     'nắm vững khái niệm, thành phần và thuật ngữ mạng', 15),
    ('vcs06', 'Đề 06', 'Đề 06 – Network Security · Trung bình (Thông hiểu)', 'Thông hiểu', 'trung bình',
     'hiểu cách hoạt động của giao thức, thiết bị và cơ chế bảo vệ', 12),
    ('vcs07', 'Đề 07', 'Đề 07 – Network Security · Nâng cao (Vận dụng)', 'Vận dụng', 'nâng cao',
     'vận dụng vào tình huống thực tế: phân tích, chọn biện pháp, xử lý sự cố', 10),
]


def _pick_level(items, level, n=20):
    pool = [d for d in sorted(items, key=lambda x: x['id']) if d['level'] == level]
    return base._even(pool, n)


def build_one(eid, short, title, level, adj, goal, nper):
    c3 = base._load_course3()
    parts = []
    qn = 0
    for pi, (mod, ptitle) in enumerate(MODULES, start=1):
        items = [d for d in c3 if d.get('moduleId') == mod]
        picked = _pick_level(items, level, nper)
        part_items = [{
            'type': 'section', 'id': 's%d' % pi,
            'title': '%s — %d câu (%d điểm)' % (ptitle, len(picked), len(picked)),
            'md': '', 'artifacts': [],
        }]
        for d in picked:
            qn += 1
            part_items.append(base._mcq(d, 'q%d' % qn))
        parts.append({
            'id': 'p%d' % pi, 'title': ptitle, 'points': len(picked),
            'suggestMin': 15, 'goal': 'Trắc nghiệm có giải thích; chấm tự động.',
            'items': part_items,
        })

    intro = (
        'Bối cảnh: **Network Security – mức %s**, đề %d trong chuỗi 3 đề tăng dần độ khó, '
        'soạn từ *Google Cybersecurity – Course 3: Connect and Protect: Networks and Network Security*.\n\n'
        '- Gồm **%d câu trắc nghiệm** toàn bộ ở mức **%s**, mục tiêu: %s.\n'
        '- Chia theo 4 module: kiến trúc mạng, vận hành mạng, chống xâm nhập, gia cố an ninh.\n'
        '- **Chấm tự động**; mỗi câu có **giải thích vì sao đúng và vì sao các phương án khác sai**.\n'
        '- Gợi ý lộ trình: làm Đề 05 → 06 → 07 để lên dần từ cơ bản tới vận dụng.'
    ) % (adj, int(eid[-2:]) - 4, qn, level, goal)

    return {
        'id': eid, 'title': title, 'short': short, 'durationMin': 60,
        'intro': intro, 'parts': parts, 'artifacts': {},
    }


def build_all():
    return [build_one(*x) for x in SERIES]


if __name__ == '__main__':
    for ex in build_all():
        n = sum(1 for p in ex['parts'] for it in p['items'] if it['type'] == 'mcq')
        print(ex['id'], ex['title'], '| mcq:', n, '| điểm:', sum(p['points'] for p in ex['parts']))
