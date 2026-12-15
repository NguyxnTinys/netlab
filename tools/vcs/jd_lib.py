#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Helper dựng đề VCS "Chuẩn JD" (Vận hành Hạ tầng An ninh).

Mỗi đề tự soạn tay để bám sát Mô tả công việc (WAF, DDoS L3-L7, Linux/web,
ảo hóa VMware, giám sát Prometheus/Grafana/TICK, cloud/Docker, OWASP, SOC/SLA/IR).

Quy ước soạn câu:
  - 4 phương án ĐỘ DÀI TƯƠNG ĐƯƠNG (độ dài không phải manh mối).
  - Có yếu tố "lừa": phương án sai là near-miss (đúng thuật ngữ, sai vai trò/ngữ cảnh).
  - Mỗi câu có giải thích: vì sao đúng + vì sao các phương án khác sai.

assemble(eid, short, title, intro_tail, parts) -> dict exam cho build_vcs_exam.py.
  parts = [(tiêu đề phần, [(topic, q, [4 opt], answer_idx, explain), ...]), ...]

Các câu nguồn đều đặt đáp án đúng ở vị trí 0; assemble() XÁO TRỘN phương án
một cách tất định (seed = hash câu hỏi) để rải đáp án đúng ra 4 vị trí, tránh
lộ manh mối "luôn chọn A". Deterministic nên build tái lập được.
"""
import hashlib
import random
import re

from jd_glossary import GLOSSARY
from jd_theory import THEORY

_BOLD = re.compile(r'\*\*(.+?)\*\*')


def _shuffle(q, opts, ans):
    order = list(range(len(opts)))
    seed = int(hashlib.md5(q.encode('utf-8')).hexdigest(), 16)
    random.Random(seed).shuffle(order)
    return [opts[i] for i in order], order.index(ans)


def _gloss(q):
    """Dò thuật ngữ trong câu hỏi (ưu tiên cụm in đậm, sau đó cả câu), trả về
    danh sách định nghĩa khớp GLOSSARY (giữ thứ tự GLOSSARY, không trùng).
    Khớp theo ranh giới từ ASCII để acronym (HA, IPS, IDS…) không khớp nhầm."""
    hay = q.replace('*', '').lower()
    hits, seen = [], set()
    for aliases, term, desc in GLOSSARY:
        if term in seen:
            continue
        for a in aliases:
            if re.search(r'(?<![0-9a-zA-Z])' + re.escape(a.lower()) + r'(?![0-9a-zA-Z])', hay):
                hits.append((term, desc))
                seen.add(term)
                break
    return hits


def _with_gloss(q, explain):
    hits = _gloss(q)
    if not hits:
        return explain
    block = '\n\n📖 **Thuật ngữ:**' + ''.join(
        '\n- **%s** — %s' % (t, d) for t, d in hits)
    return explain + block


def assemble(eid, short, title, intro_tail, parts):
    out_parts = []
    qn = 0
    theory = THEORY.get(eid, [])
    for pi, (ptitle, items) in enumerate(parts, start=1):
        part_items = [{
            'type': 'section', 'id': 's%d' % pi,
            'title': '%s — %d câu (%d điểm)' % (ptitle, len(items), len(items)),
            'md': '', 'artifacts': [],
        }]
        for topic, q, opts, ans, explain in items:
            qn += 1
            assert len(opts) == 4 and ans in range(4), (eid, pi, q)
            sopts, sans = _shuffle(q, opts, ans)
            part_items.append({
                'type': 'mcq', 'id': 'q%d' % qn, 'points': 1, 'topic': topic,
                'q': q, 'options': sopts, 'answer': sans,
                'explain': _with_gloss(q, explain),
            })
        out_parts.append({
            'id': 'p%d' % pi, 'title': ptitle, 'points': len(items),
            'suggestMin': 15, 'goal': 'Trắc nghiệm có giải thích; chấm tự động.',
            'theory': theory[pi - 1] if pi - 1 < len(theory) else '',
            'items': part_items,
        })

    intro = (
        'Bối cảnh: **Đề chuẩn JD – Vận hành Hạ tầng An ninh (IS)** cho khách hàng doanh nghiệp vừa và nhỏ. '
        + intro_tail + '\n\n'
        '- **%d câu trắc nghiệm** chia %d phần, **chấm tự động**, mỗi câu kèm giải thích.\n'
        '- Các phương án được đặt **dài tương đương và có yếu tố gây nhiễu** (near-miss thuật ngữ) — '
        'đọc kỹ, đừng chọn theo cảm giác độ dài.\n'
        '- Bám sát mô tả công việc để **tự đánh giá mức sẵn sàng phỏng vấn vị trí hạ tầng IS**.'
    ) % (qn, len(parts))

    return {
        'id': eid, 'title': title, 'short': short, 'durationMin': 60,
        'intro': intro, 'parts': out_parts, 'artifacts': {},
    }
