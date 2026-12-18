# -*- coding: utf-8 -*-
"""Bộ luyện tập theo lộ trình (CCNA → Network Security → phân tích → review → scripting).

Nội dung nằm ở pr_s1..pr_s5.py (helper: practice_lib.py, dữ liệu mẫu: practice_assets.py).
build() trả về dict cho js/vcs_practice_data.js (gọi từ build_vcs_exam.py) và kiểm tra:
  id duy nhất, cấp độ hợp lệ, tiên quyết tồn tại & đứng trước, độ dài phương án MCQ cân bằng.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import pr_s1, pr_s2, pr_s3, pr_s4, pr_s5, pr_wbs, pr_netauto  # noqa: E402
import practice_figs  # noqa: E402
import practice_plain  # noqa: E402

STAGES = {
    1: ('Chặng 1 – Nền tảng mạng chuẩn CCNA', 'OSI, switching/VLAN/STP, subnet/VLSM, định tuyến OSPF/BGP, TCP/UDP/ICMP, DHCP/DNS/NAT, ACL & bảo mật L2'),
    2: ('Chặng 2 – Lõi Network Security', 'Firewall/Netfilter, tấn công & DDoS, IDS/IPS & WAF, mật mã/TLS/VPN'),
    3: ('Chặng 3 – Phân tích PCAP & log (Phần 2)', 'Wireshark/BPF, nhận diện quét, MITM, DNS tunnel, DDoS, log web/auth/firewall, timeline'),
    4: ('Chặng 4 – Review & thiết kế (Phần 3)', 'Code review, cấu hình Nginx/HAProxy/Linux/ESXi/Docker, thiết kế phòng thủ nhiều lớp'),
    5: ('Chặng 5 – Scripting & giám sát (Phần 4)', 'Regex, datetime, collections, cửa sổ trượt, báo cáo JSON, chặn IP tự động, PromQL'),
    6: ('Chặng 6 – Khung Đào Tạo Network Security (WBS I & II)', 'Network nền tảng (OSI/OSPF/PCAP), DDoS L4 & OWASP (Checkpoint 1), System OS/Apps & Automation Switch (Checkpoint 2)'),
    7: ('Chặng 7 – Tự động hóa An ninh mạng Doanh nghiệp (SOAR & Hardening)', 'Mini-SOAR & Suricata eve.json, Conflict-Aware ACL, CIS Benchmarks & Config Drift, Closed-Loop Verification & Thiết kế thực nghiệm bài báo'),
}
PARTS = {'p1': 'Phần 1 – Nền tảng', 'p2': 'Phần 2 – PCAP & Log', 'p3': 'Phần 3 – Review & Thiết kế', 'p4': 'Phần 4 – Scripting'}
MAX_RATIO = 1.6


def build():
    modules = pr_s1.MODULES + pr_s2.MODULES + pr_s3.MODULES + pr_s4.MODULES + pr_s5.MODULES + pr_wbs.MODULES + pr_netauto.MODULES
    practice_figs.apply(modules)
    practice_plain.apply(modules)
    errs, seen_mod, seen_item = [], [], set()
    for m in modules:
        for p in m['prereq']:
            if p not in seen_mod:
                errs.append('%s: tiên quyết %s không tồn tại hoặc đứng sau' % (m['id'], p))
        seen_mod.append(m['id'])
        assert m['stage'] in STAGES and m['part'] in PARTS, m['id']
        for les in m['lessons']:
            for it in les['items']:
                if it['id'] in seen_item:
                    errs.append('trùng id ' + it['id'])
                seen_item.add(it['id'])
                if it['type'] in ('mcq', 'multi'):
                    ln = [len(o) for o in it['options']]
                    if max(ln) / min(ln) > MAX_RATIO:
                        errs.append('%s/%s lệch độ dài phương án %s' % (m['id'], it['id'], ln))
    if errs:
        raise SystemExit('practice: ' + '\n  '.join(errs))
    return {'version': '2026-12-12.1', 'stages': {str(k): {'title': v[0], 'desc': v[1]} for k, v in STAGES.items()},
            'parts': PARTS, 'levels': {'TH': 'Thông hiểu', 'VD': 'Vận dụng', 'VDC': 'Vận dụng cao'}, 'modules': modules}


if __name__ == '__main__':
    from collections import Counter
    b = build()
    items = [it for m in b['modules'] for les in m['lessons'] for it in les['items']]
    print(len(b['modules']), 'modules,', sum(len(m['lessons']) for m in b['modules']), 'lessons,', len(items), 'items',
          dict(Counter(it['lv'] for it in items)))
