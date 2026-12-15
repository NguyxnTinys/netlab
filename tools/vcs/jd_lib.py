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


_L = 'ABCD'
_LET = re.compile(r'(?<![0-9A-Za-zÀ-ỹ`_\-])([A-D])(?![0-9A-Za-zÀ-ỹ`_\-])')
_HEAD = re.compile(r'^((?:[A-D])(?:\s*(?:,|/|và|&)\s*[A-D])*)\s*(?:[:\-–—]\s*)?(?=\S)(.*)$', re.S)


def _clauses(e):
    """Tách câu theo ';' / '. ' / ', X là' — bỏ qua phần trong `code`."""
    out, cur, code, i = [], '', False, 0
    while i < len(e):
        ch = e[i]
        if ch == '`':
            code = not code
        if not code and (ch == ';' or (ch == '.' and (i + 1 == len(e) or e[i + 1] == ' '))
                         or (ch == ',' and re.match(r',\s+[A-D]\s+(là|=|:)', e[i:]))):
            out.append(cur.strip())
            cur = ''
            i += 1
            continue
        cur += ch
        i += 1
    if cur.strip():
        out.append(cur.strip())
    return [c for c in out if c]


def _parse_explain(e):
    """Lời giải dạng chuỗi cũ: 'lý do đúng. B là …; C …; D …' (chữ cái theo thứ tự GỐC).
    Trả (core, {chữ gốc: lý do})."""
    core, per = [], {}
    for c in _clauses(e):
        m = _HEAD.match(c)
        if m and not re.match(r'^[A-D][a-zà-ỹ]', c):
            ls = re.findall('[A-D]', m.group(1))
            for l in ls:
                per.setdefault(l, []).append(m.group(2) if len(ls) == 1 else c)
        else:
            core.append(c)
    return '. '.join(core), {k: '; '.join(v) for k, v in per.items()}


def _format_explain(opts, ans, order, explain):
    """Chuẩn hoá lời giải. App XÁO LẠI phương án mỗi lượt làm, nên KHÔNG ghi chữ cái cố định:
    trả (core, why) — why[k] = lý do sai của phương án thứ k trong bundle ('' với đáp án đúng);
    chữ cái nhắc tới trong văn bản đổi thành token [[k]] để giao diện thay bằng chữ đang hiển thị.
    explain: dict {'ok': …, 'B': …, 'C': …, 'D': …} (khoá = vị trí GỐC) hoặc chuỗi cũ."""
    tok_of = {_L[o]: '[[%d]]' % i for i, o in enumerate(order)}   # chữ gốc -> token vị trí bundle
    remap = lambda s: _LET.sub(lambda m: tok_of.get(m.group(1), m.group(1)), s)
    if isinstance(explain, dict):
        core, per = explain.get('ok', ''), {k: v for k, v in explain.items() if k in _L}
    else:
        core, per = _parse_explain(explain)
    cap = lambda s: (s[:1].upper() + s[1:]).rstrip(' .') + '.' if s else s
    why = [('' if o == ans else cap(remap(per.get(_L[o], '')))) for o in order]
    return cap(remap(core)), why


def _with_gloss(q, explain):
    hits = _gloss(q)
    if not hits:
        return explain
    block = '\n\n📖 **Thuật ngữ:**' + ''.join(
        '\n- **%s** — %s' % (t, d) for t, d in hits)
    return explain + block


def assemble(eid, short, title, intro_tail, parts, theory=None, intro_head=None, duration=60):
    out_parts = []
    qn = 0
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
            order = [opts.index(o) for o in sopts]
            core, why = _format_explain(opts, ans, order, explain)
            part_items.append({
                'type': 'mcq', 'id': 'q%d' % qn, 'points': 1, 'topic': topic,
                'q': q, 'options': sopts, 'answer': sans,
                'explain': _with_gloss(q, core), 'why': why,
            })
        out_parts.append({
            'id': 'p%d' % pi, 'title': ptitle, 'points': len(items),
            'suggestMin': 15, 'goal': 'Trắc nghiệm có giải thích; chấm tự động.',
            'items': part_items,
        })

    intro = (
        (intro_head or 'Bối cảnh: **Đề chuẩn JD – Vận hành Hạ tầng An ninh (IS)** cho khách hàng doanh nghiệp vừa và nhỏ. ')
        + intro_tail + '\n\n'
        '- **%d câu trắc nghiệm** chia %d phần, **chấm tự động**, mỗi câu kèm giải thích.\n'
        '- Các phương án được đặt **dài tương đương và có yếu tố gây nhiễu** (near-miss thuật ngữ) — '
        'đọc kỹ, đừng chọn theo cảm giác độ dài.\n'
        + ('- Mỗi phần là **một mục nhỏ của module** (5–7 câu, từ Nhận biết → Phân tích) — làm hết để ôn trọn module.'
           if intro_head else
           '- Bám sát mô tả công việc để **tự đánh giá mức sẵn sàng phỏng vấn vị trí hạ tầng IS**.')
    ) % (qn, len(parts))

    return {
        'id': eid, 'title': title, 'short': short, 'durationMin': duration,
        'intro': intro, 'theory': theory if theory is not None else THEORY.get(eid, ''),
        'parts': out_parts, 'artifacts': {},
    }
