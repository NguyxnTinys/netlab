# -*- coding: utf-8 -*-
"""Helper dựng dữ liệu cho bộ luyện tập theo lộ trình (module → bài học → bài tập).

Cấp độ bài tập (theo thang Bloom rút gọn dùng ở VN):
  TH  – Thông hiểu: hiểu đúng khái niệm, giải thích được.
  VD  – Vận dụng: áp dụng trực tiếp lý thuyết vừa học vào tình huống/số liệu cụ thể.
  VDC – Vận dụng cao: tình huống nhiều bước, có bẫy, kết hợp nhiều mảng kiến thức.
Mọi phương án MCQ đúng đặt ở index 0 (multi: các phương án đầu) – giao diện tự xáo.
"""

LEVELS = ('TH', 'VD', 'VDC')


def M(mid, stage, part, icon, title, minutes, goals, prereq, lessons, summary=''):
    return {'id': mid, 'stage': stage, 'part': part, 'icon': icon, 'title': title, 'minutes': minutes,
            'goals': list(goals), 'prereq': list(prereq), 'lessons': list(lessons), 'summary': summary.strip('\n')}


def L(title, body, items=(), example=None):
    return {'title': title, 'body': body.strip('\n'), 'example': example.strip('\n') if example else None,
            'items': list(items)}


def _it(t, iid, lv, q, think, hints, data, **kw):
    assert lv in LEVELS, (iid, lv)
    d = {'type': t, 'id': iid, 'lv': lv, 'q': q.strip('\n'), 'think': think.strip('\n'), 'hints': list(hints), 'data': data}
    d.update(kw)
    return d


def mcq(iid, lv, q, options, think, hints=(), data=None):
    return _it('mcq', iid, lv, q, think, hints, data, options=list(options), answer=0)


def multi(iid, lv, q, correct, wrong, think, hints=(), data=None):
    return _it('multi', iid, lv, q, think, hints, data, options=list(correct) + list(wrong),
               answers=list(range(len(correct))))


def inp(iid, lv, q, accept, answer, think, hints=(), data=None, placeholder=''):
    return _it('input', iid, lv, q, think, hints, data, accept=accept, answerText=answer, placeholder=placeholder)


def short(iid, lv, q, model, think, hints=(), data=None):
    return _it('short', iid, lv, q, think, hints, data, model=model.strip('\n'))


def codebug(iid, lv, q, lang, code, bug, ok, model, think, hints=()):
    return _it('codebug', iid, lv, q, think, hints, None, lang=lang, code=code.strip('\n'), bugLines=bug, okLines=ok,
               model=model.strip('\n'))


def pycode(iid, lv, q, starter, tests, solution, think, hints=()):
    return _it('pycode', iid, lv, q, think, hints, None, starter=starter.strip('\n') + '\n', tests=tests.strip('\n'),
               solution=solution.strip('\n'))


def data(title, filename, text):
    return {'title': title, 'filename': filename, 'mime': 'text/plain', 'text': text.strip('\n') + '\n'}


R = lambda *v: [{'t': 'regex', 'v': x} for x in v]
C = lambda *v: [{'t': 'contains', 'v': x} for x in v]
E = lambda *v: [{'t': 'exact', 'v': x} for x in v]
S = lambda v: [{'t': 'set', 'v': v}]


def num(n):
    """Chấp nhận đúng số n (cho phép chữ/đơn vị xung quanh, không chấp nhận số khác)."""
    return R(r'^\D*%s\D*$' % n)
