# -*- coding: utf-8 -*-
"""Chặng 7 – Tự động hóa An ninh mạng Doanh nghiệp (SOAR, Conflict-Aware ACL & Closed-Loop Hardening).

Phục vụ trực tiếp 2 hướng nghiên cứu Network Security trên EVE-NG + Netmiko/Paramiko:
  - Hướng 1: Automated Incident Response (Mini-SOAR) + Conflict-Aware ACL Verification.
  - Hướng 2: Security Compliance Auditing (CIS Benchmarks) + Closed-Loop Hardening.

Mỗi module gồm:
  - Lý thuyết chuyên sâu + Nguồn tham khảo chuẩn (NIST, CIS, MITRE ATT&CK, BCP 38, 5 bài báo arXiv 2024–2026).
  - 10 câu NB/TH (lv='TH') đa dạng dạng bài (mcq, multi, inp).
  - 4–5 bài VD (lv='VD') gồm tình huống thực tế, codebug và bài tập Python chạy trực tiếp bằng Pyodide.
  - 2 bài VDC (lv='VDC') thiết kế kiến trúc, xử lý edge-case và liên hệ Lab Docker auto-01..04.
"""
from practice_lib import M, L, mcq, multi, inp, short, codebug, pycode, R, C, E, num

# ======================================================================
# PYODIDE STARTERS / TESTS / SOLUTIONS
# ======================================================================

EVE_STARTER = r'''
import json
from collections import Counter

def find_attackers(lines, min_severity=2, threshold=3):
    """lines: iterable các dòng JSON từ Suricata eve.json.
    Chỉ xét bản ghi có event_type == 'alert' và alert.severity <= min_severity
    (trong Suricata: severity 1 là nghiêm trọng nhất, 2 là trung bình, 3 là thấp).
    Trả về list các src_ip có số alert >= threshold, sắp xếp tăng dần theo chuỗi IP."""
    # TODO: parse JSON, lọc event_type & severity, đếm src_ip và trả về list đã sắp xếp
    return []
'''
EVE_SOLUTION = r'''
import json
from collections import Counter

def find_attackers(lines, min_severity=2, threshold=3):
    c = Counter()
    for line in lines:
        line = line.strip()
        if not line:
            continue
        try:
            rec = json.loads(line)
        except Exception:
            continue
        if rec.get("event_type") != "alert":
            continue
        sev = rec.get("alert", {}).get("severity", 99)
        ip = rec.get("src_ip")
        if ip and sev <= min_severity:
            c[ip] += 1
    return sorted(ip for ip, cnt in c.items() if cnt >= threshold)
'''
EVE_TESTS = r'''
LINES = [
    '{"event_type":"alert","src_ip":"10.0.0.5","alert":{"severity":1}}',
    '{"event_type":"alert","src_ip":"10.0.0.5","alert":{"severity":2}}',
    '{"event_type":"alert","src_ip":"10.0.0.5","alert":{"severity":1}}',
    '{"event_type":"alert","src_ip":"10.0.0.9","alert":{"severity":3}}',
    '{"event_type":"alert","src_ip":"10.0.0.9","alert":{"severity":3}}',
    '{"event_type":"alert","src_ip":"10.0.0.9","alert":{"severity":3}}',
    '{"event_type":"dns","src_ip":"10.0.0.5"}',
    'bad-json-line',
    '{"event_type":"alert","src_ip":"10.0.0.2","alert":{"severity":1}}',
    '{"event_type":"alert","src_ip":"10.0.0.2","alert":{"severity":1}}',
    '{"event_type":"alert","src_ip":"10.0.0.2","alert":{"severity":2}}',
]
check("Lọc đúng attacker severity<=2 và count>=3, sắp tăng dần", lambda: _eq(find_attackers(LINES, 2, 3), ["10.0.0.2", "10.0.0.5"]))
check("Bỏ qua dòng lỗi JSON và event không phải alert", lambda: _eq(find_attackers(["", "{broken}", '{"event_type":"flow","src_ip":"1.1.1.1"}'], 2, 1), []))
check("Ngưỡng cao hơn trả về rỗng", lambda: _eq(find_attackers(LINES, 1, 3), []))
'''

ACL_STARTER = r'''
import ipaddress

def check_acl_conflict(existing_rules, new_rule, mgmt_ip="10.99.0.10"):
    """existing_rules: list tuple (action, src_cidr), vd: [('permit', '10.0.0.0/24'), ('deny', '0.0.0.0/0')]
    new_rule: tuple (action, src_cidr) dự kiến chèn vào CUỐI danh sách (trước implicit deny).
    Trả về chuỗi trạng thái:
      - 'LOCKOUT'  nếu new_rule là 'deny' và khớp mgmt_ip (và chưa có rule trước đó permit mgmt_ip)
      - 'SHADOWED' nếu có rule đứng trước trong existing_rules đã bao trùm hoàn toàn src_cidr của new_rule
      - 'OK'       nếu an toàn để chèn."""
    # TODO: dùng ipaddress.ip_network và ipaddress.ip_address để kiểm tra
    return 'OK'
'''
ACL_SOLUTION = r'''
import ipaddress

def check_acl_conflict(existing_rules, new_rule, mgmt_ip="10.99.0.10"):
    new_act, new_cidr = new_rule
    new_net = ipaddress.ip_network(new_cidr, strict=False)
    mgmt = ipaddress.ip_address(mgmt_ip)

    mgmt_permitted = False
    for act, cidr in existing_rules:
        net = ipaddress.ip_network(cidr, strict=False)
        if mgmt in net and act == "permit":
            mgmt_permitted = True
        if new_net.subnet_of(net):
            return "SHADOWED"

    if new_act == "deny" and (mgmt in new_net) and not mgmt_permitted:
        return "LOCKOUT"
    return "OK"
'''
ACL_TESTS = r'''
check("Phát hiện SHADOWED khi rule trước rộng hơn", lambda: _eq(check_acl_conflict([("deny", "10.0.0.0/24")], ("permit", "10.0.0.5/32")), "SHADOWED"))
check("Phát hiện LOCKOUT khi deny trúng IP quản trị chưa được permit", lambda: _eq(check_acl_conflict([("permit", "192.168.1.0/24")], ("deny", "10.99.0.0/24"), "10.99.0.10"), "LOCKOUT"))
check("An toàn khi IP quản trị đã được permit phía trên", lambda: _eq(check_acl_conflict([("permit", "10.99.0.10/32")], ("deny", "10.99.0.0/24"), "10.99.0.10"), "OK"))
check("Rule mới không trùng dải nào -> OK", lambda: _eq(check_acl_conflict([("permit", "10.1.0.0/24")], ("deny", "172.16.5.5/32")), "OK"))
'''

CIS_STARTER = r'''
import re

def audit_cisco_cis(config_text):
    """Kiểm toán 4 tiêu chí CIS cơ bản trên running-config Cisco IOS:
    1. 'NO_TELNET': không có dòng 'transport input telnet' hoặc 'transport input all'
    2. 'SERVICE_PWD_ENC': có dòng 'service password-encryption'
    3. 'SSH_V2': có dòng 'ip ssh version 2'
    4. 'NO_HTTP': có dòng 'no ip http server'
    Trả về dict: {'score': int (0..100), 'failed': list các tên tiêu chí chưa đạt (sắp tăng dần)}."""
    # TODO: kiểm tra 4 tiêu chí và tính score = số tiêu chí đạt * 25
    return {'score': 0, 'failed': []}
'''
CIS_SOLUTION = r'''
import re

def audit_cisco_cis(config_text):
    failed = []
    if re.search(r"^\s*transport input\s+(telnet|all)\b", config_text, re.M):
        failed.append("NO_TELNET")
    if not re.search(r"^\s*service password-encryption\b", config_text, re.M):
        failed.append("SERVICE_PWD_ENC")
    if not re.search(r"^\s*ip ssh version 2\b", config_text, re.M):
        failed.append("SSH_V2")
    if not re.search(r"^\s*no ip http server\b", config_text, re.M):
        failed.append("NO_HTTP")
    failed.sort()
    score = (4 - len(failed)) * 25
    return {"score": score, "failed": failed}
'''
CIS_TESTS = r'''
GOOD = "service password-encryption\nip ssh version 2\nno ip http server\nline vty 0 4\n transport input ssh\n"
BAD = "line vty 0 4\n transport input telnet\n"
check("Cấu hình chuẩn đạt 100 điểm", lambda: _eq(audit_cisco_cis(GOOD), {"score": 100, "failed": []}))
check("Cấu hình thiếu cả 4 tiêu chí đạt 0 điểm", lambda: _eq(audit_cisco_cis(BAD), {"score": 0, "failed": ["NO_HTTP", "NO_TELNET", "SERVICE_PWD_ENC", "SSH_V2"]}))
check("Đạt 2/4 tiêu chí -> 50 điểm", lambda: _eq(audit_cisco_cis("ip ssh version 2\nno ip http server\n"), {"score": 50, "failed": ["NO_TELNET", "SERVICE_PWD_ENC"]}))
'''

REACH_STARTER = r'''
from collections import deque

def should_rollback(graph, blocked_edges, critical_pairs):
    """graph: dict {node: [neighbor, ...]} (đồ thị vô hướng)
    blocked_edges: set các tuple (u, v) bị ACL mới chặn (hai chiều).
    critical_pairs: list các tuple (src, dst) dịch vụ lõi bắt buộc phải thông suốt.
    Trả về True nếu có ít nhất một cặp critical_pairs mất kết nối (cần rollback), ngược lại False."""
    # TODO: BFS/DFS kiểm tra từng cặp (src, dst) khi bỏ qua các cạnh trong blocked_edges
    return False
'''
REACH_SOLUTION = r'''
from collections import deque

def should_rollback(graph, blocked_edges, critical_pairs):
    blocked = set()
    for u, v in blocked_edges:
        blocked.add((u, v))
        blocked.add((v, u))

    def reachable(s, t):
        if s == t:
            return True
        vis = {s}
        q = deque([s])
        while q:
            u = q.popleft()
            for v in graph.get(u, []):
                if (u, v) in blocked or v in vis:
                    continue
                if v == t:
                    return True
                vis.add(v)
                q.append(v)
        return False

    return any(not reachable(s, t) for s, t in critical_pairs)
'''
REACH_TESTS = r'''
G = {"DMZ": ["FW"], "FW": ["DMZ", "CORE"], "CORE": ["FW", "DB", "APP"], "DB": ["CORE"], "APP": ["CORE"]}
check("Chặn cạnh không ảnh hưởng cặp lõi -> không rollback", lambda: _eq(should_rollback(G, {("DMZ", "FW")}, [("APP", "DB")]), False))
check("Chặn cạnh làm đứt APP->DB -> cần rollback", lambda: _eq(should_rollback(G, {("CORE", "DB")}, [("APP", "DB")]), True))
check("Có đường dự phòng thì vẫn thông suốt -> không rollback", lambda: _eq(should_rollback({"A": ["B", "C"], "B": ["A", "D"], "C": ["A", "D"], "D": ["B", "C"]}, {("A", "B")}, [("A", "D")]), False))
'''

# ======================================================================
# MODULE 7.1 – SOAR & PHÂN TÍCH SỰ CỐ MẠNG
# ======================================================================

M7_1 = M(
    'netauto-01', 7, 'p4', '🚨',
    'M7.1 – Nền tảng Mini-SOAR & Phân tích sự cố mạng tự động', 60,
    ['Nắm vững vòng đời ứng cứu sự cố NIST SP 800-61 và chỉ số MTTR/MTTD',
     'Hiểu cấu trúc log cảnh báo Suricata eve.json và cách lọc False Positive',
     'Xây dựng luồng Webhook → Netmiko/Paramiko cô lập thiết bị trong mạng doanh nghiệp'],
    ['p5-python'], [
    L('Vòng đời Incident Response, Mini-SOAR & Nguồn nghiên cứu', r"""
### 1. Bối cảnh nghiên cứu (Hướng 1: Automated Incident Response)
Trong mạng doanh nghiệp truyền thống, khi IDS phát hiện tấn công (Port Scan, Brute-force, Lateral Movement), kỹ sư SOC phải đọc cảnh báo, xác minh rồi mới SSH thủ công vào Router/Switch để chặn IP. Thời gian phản ứng (**MTTR – Mean Time to Respond**) thường kéo dài từ hàng chục phút đến vài giờ — đủ để mã độc lây lan toàn mạng.

Kiến trúc **Mini-SOAR** giải quyết bài toán này bằng 4 tầng khép kín:
1. **Detection (Phát hiện):** Suricata / Snort / Wazuh giám sát lưu lượng trên mirror port (SPAN) trong EVE-NG và xuất log có cấu trúc (`eve.json`).
2. **Orchestration (Điều phối):** Bộ thu nhận Webhook/Python đọc sự kiện, áp dụng ngưỡng cửa sổ trượt (sliding window) và đối chiếu danh sách trắng (Allowlist) để loại **False Positive**.
3. **Execution (Thực thi):** Thư viện **Netmiko / Paramiko** mở kết nối SSH đa hãng (Cisco IOS, Arista, Juniper, FRR) đẩy lệnh chặn (Extended ACL, Null-route, hoặc chuyển port sang Quarantine VLAN).
4. **Verification & Audit (Kiểm chứng & Lưu vết):** Xác nhận lệnh đã áp dụng thành công, ghi log kiểm toán và đo lường MTTR.

### 2. Nguồn tài liệu tham khảo chuẩn (để đào sâu viết báo)
- **NIST SP 800-61 Rev. 2/3:** *Computer Security Incident Handling Guide* (4 giai đoạn: Preparation → Detection & Analysis → Containment, Eradication & Recovery → Post-Incident Activity).
- **MITRE ATT&CK Enterprise:** Kỹ thuật `T1046` (Network Service Discovery), `T1110` (Brute Force), `T1021` (Remote Services – Lateral Movement).
- **Bài báo arXiv (đã tải trong `Net-auto/research_papers/`):**
  - *IRCopilot: Automated Incident Response with Large Language Models* (`arXiv:2505.20945`).
  - *In-Context Autonomous Network Incident Response* (`arXiv:2602.13156`).
""", [
        # --- 10 câu NB/TH ---
        mcq('na1-th1', 'TH', 'Trong vòng đời ứng cứu sự cố theo NIST SP 800-61, hành động tự động đẩy ACL chặn IP tấn công thuộc giai đoạn nào?',
            ['Containment (Cô lập và ngăn chặn lây lan)',
             'Preparation (Chuẩn bị công cụ và chính sách)',
             'Post-Incident Activity (Rút kinh nghiệm sau sự cố)',
             'Recovery (Khôi phục hệ thống về trạng thái sạch)'],
            'Đẩy ACL hoặc chuyển Quarantine VLAN nhằm cô lập nguồn tấn công ngay lập tức để ngăn thiệt hại lan rộng → thuộc giai đoạn Containment.', []),
        mcq('na1-th2', 'TH', 'Chỉ số **MTTR** (Mean Time to Respond) trong đánh giá hệ thống Mini-SOAR đo lường khoảng thời gian nào?',
            ['Từ lúc sự cố được phát hiện đến khi hoàn tất hành động ngăn chặn',
             'Từ lúc thiết bị mạng khởi động đến khi xảy ra lỗi phần cứng đầu tiên',
             'Từ lúc triển khai bản vá phần mềm đến lần kiểm toán định kỳ kế tiếp',
             'Từ lúc người dùng gửi yêu cầu SSH đến khi nhận được dấu nhắc lệnh'],
            'MTTR đo tốc độ phản ứng sự cố (Detection → Containment). Giảm MTTR từ hàng phút xuống vài giây là đóng góp định lượng quan trọng nhất của Mini-SOAR.', []),
        mcq('na1-th3', 'TH', 'Trong log `eve.json` của Suricata, giá trị `alert.severity` nào biểu thị mức độ nghiêm trọng **cao nhất**?',
            ['Số 1 (High / Critical severity trong Suricata)',
             'Số 3 (Low / Informational severity trong Suricata)',
             'Số 5 (Mức cảnh báo cao nhất theo thang 1 đến 5)',
             'Số 0 (Mặc định dùng cho lưu lượng bình thường)'],
            'Suricata quy ước `severity: 1` là nghiêm trọng nhất (High), `2` là Medium, `3` là Low. Nhầm chiều so sánh (`>=` thay vì `<=`) là lỗi logic rất hay gặp khi viết parser.', []),
        mcq('na1-th4', 'TH', 'Vì sao hệ thống Mini-SOAR bắt buộc phải có danh sách **Allowlist (Whitelist)** trước khi gọi Netmiko chặn IP?',
            ['Tránh chặn nhầm IP quản trị, DNS/Gateway lõi hoặc gây tự tấn công DoS',
             'Giúp giảm dung lượng lưu trữ của file log eve.json trên máy chủ IDS',
             'Vì thư viện Netmiko không hỗ trợ gửi lệnh cấu hình nếu thiếu danh sách IP',
             'Để mã hóa toàn bộ gói tin SSH giữa máy chủ điều phối và thiết bị mạng'],
            'Nếu kẻ tấn công giả mạo IP nguồn (IP Spoofing) là DNS server hoặc Gateway nội bộ, SOAR không có Allowlist sẽ tự tay chặn hạ tầng lõi (Self-DoS).', []),
        mcq('na1-th5', 'TH', 'Sự khác biệt thực tế lớn nhất giữa **Netmiko** và **Paramiko** khi tự động hóa thiết bị mạng đa hãng là gì?',
            ['Netmiko bọc trên Paramiko và xử lý sẵn dấu nhắc CLI, phân trang từng hãng',
             'Paramiko chỉ chạy trên hệ điều hành Linux còn Netmiko chỉ chạy trên Windows',
             'Netmiko dùng giao thức SNMPv3 còn Paramiko chỉ hỗ trợ giao thức Telnet',
             'Paramiko tự động kiểm tra xung đột ACL còn Netmiko không có tính năng này'],
            'Paramiko là thư viện SSHv2 mức thấp; Netmiko xây dựng trên Paramiko, bổ sung xử lý prompt, `terminal length 0`, `enable mode` và `save_config()` cho hàng chục hãng mạng.', []),
        multi('na1-th6', 'TH', 'Chọn **tất cả** các biện pháp cô lập (Containment) tầng mạng có thể thực thi tự động qua Netmiko trên Switch/Router doanh nghiệp:',
              ['Chèn luật deny IP nguồn vào Extended ACL trên cổng vào',
               'Chuyển cổng truy cập của máy nhiễm mã độc sang Quarantine VLAN',
               'Định tuyến lưu lượng tới IP độc hại vào giao diện Null0 (RTBH)'],
              ['Thay đổi thuật toán băm mật khẩu trên cơ sở dữ liệu ứng dụng web',
               'Biên dịch lại mã nguồn nhân hệ điều hành Linux trên máy chủ đích'],
              'ACL, Quarantine VLAN và Null-route (Remotely Triggered Black Hole) đều là biện pháp cô lập trực tiếp ở tầng L2/L3 qua CLI thiết bị mạng.', []),
        mcq('na1-th7', 'TH', 'Khi Suricata ghi nhận hàng loạt sự kiện `event_type: "flow"` xen lẫn `"alert"`, bộ điều phối SOAR nên xử lý thế nào?',
            ['Chỉ kích hoạt luồng phân tích sự cố với bản ghi có event_type là alert',
             'Chặn ngay mọi IP nguồn xuất hiện trong tất cả các bản ghi flow và dns',
             'Xóa toàn bộ file eve.json sau mỗi giây để tránh tràn bộ nhớ RAM',
             'Chuyển đổi mọi bản ghi flow thành cảnh báo mức 1 để không bỏ sót'],
            '`eve.json` chứa nhiều loại sự kiện (`flow`, `dns`, `http`, `tls`, `alert`). Chỉ `event_type == "alert"` mới là cảnh báo vi phạm luật IDS.', []),
        mcq('na1-th8', 'TH', 'Kỹ thuật **SPAN / Port Mirroring** trên Switch trong topology EVE-NG dùng để làm gì trong hệ thống Mini-SOAR?',
            ['Sao chép lưu lượng mạng gửi tới cảm biến IDS mà không làm gián đoạn đường chính',
             'Cân bằng tải gói tin SSH giữa nhiều máy chủ chạy script Netmiko cùng lúc',
             'Tự động mã hóa toàn bộ lưu lượng đi qua cổng trunk giữa các Switch nội bộ',
             'Thay thế hoàn toàn giao thức định tuyến động OSPF trong vùng mạng lõi'],
            'SPAN sao chép bản sao gói tin sang cổng gắn Suricata (out-of-band), giúp phát hiện tấn công mà không trở thành điểm nghẽn (single point of failure) trên đường truyền.', []),
        inp('na1-th9', 'TH', 'Trong cấu trúc cảnh báo Suricata `eve.json`, tên trường chứa địa chỉ IP nguồn gây ra cảnh báo là gì?',
            E('src_ip'), 'src_ip',
            'Suricata dùng `src_ip` cho IP nguồn và `dest_ip` cho IP đích.', ['Gồm 6 ký tự, có dấu gạch dưới'], placeholder='src_ip'),
        mcq('na1-th10', 'TH', 'Trong bài toán giảm cảnh báo giả (False Positive), kỹ thuật **cửa sổ trượt (Sliding Window)** giúp ích điều gì?',
            ['Chỉ chặn khi một IP vượt ngưỡng cảnh báo trong khoảng thời gian ngắn xác định',
             'Cho phép mở đồng thời hàng trăm phiên SSH tới cùng một thiết bị định tuyến',
             'Tự động nén các file cấu hình running-config cũ để tiết kiệm dung lượng đĩa',
             'Ẩn địa chỉ IP quản trị khỏi bảng định tuyến OSPF của các router lân cận'],
            'Một cảnh báo đơn lẻ dễ là nhiễu; yêu cầu >= N cảnh báo trong T giây (ví dụ 5 lần trong 60s) giúp lọc nhiễu hiệu quả trước khi kích hoạt chặn tự động.', []),

        # --- 4 bài VD ---
        pycode('na1-vd1', 'VD', 'Viết hàm `find_attackers(lines, min_severity=2, threshold=3)` đọc từng dòng `eve.json`, lọc `event_type == "alert"` với `severity <= min_severity` và trả về danh sách `src_ip` có số lần xuất hiện `>= threshold` (sắp tăng dần).',
               EVE_STARTER, EVE_TESTS, EVE_SOLUTION,
               'Dùng `json.loads` trong `try/except`, kiểm tra `rec.get("event_type") == "alert"` và `rec.get("alert", {}).get("severity", 99) <= min_severity`, đếm bằng `Counter` rồi sắp xếp.',
               ['Bỏ qua dòng rỗng hoặc JSON hỏng bằng try/except', 'Nhớ severity nhỏ hơn mới nghiêm trọng hơn (<= min_severity)']),
        codebug('na1-vd2', 'VD', 'Đoạn code SOAR dùng Netmiko dưới đây có 1 lỗi nghiêm trọng có thể gây treo hoặc chặn nhầm toàn bộ mạng. Hãy chỉ ra dòng lỗi và sửa lại.',
                'python',
                'def block_ip(conn, ip):\n    if ip in ALLOWLIST:\n        return False\n    cmds = [\n        "ip access-list extended SOAR-BLOCK",\n        f"deny ip any host {ip}",\n        "permit ip any any"\n    ]\n    conn.send_config_set(cmds)\n    return True',
                [6], [5, 7],
                'Dòng 6 viết `deny ip any host {ip}` (chặn lưu lượng ĐI TỚI ip) thay vì `deny ip host {ip} any` (chặn lưu lượng TỪ IP tấn công). Ngoài ra cần chèn sequence number nhỏ hơn dòng `permit ip any any` đã tồn tại, nếu không rule mới nối vào cuối sẽ bị vô hiệu hóa!',
                'Trong Cisco Extended ACL, cú pháp là `deny <proto> <src> <dst>`. Chặn nguồn tấn công phải đặt `host {ip}` ở vị trí `<src>` và đặt sequence number trước dòng `permit ip any any`.',
                ['Xem kỹ vị trí source và destination trong dòng lệnh deny']),
        mcq('na1-vd3', 'VD', 'Một hệ thống Mini-SOAR phát hiện tấn công Brute-force SSH lúc 10:00:00, webhook xử lý mất 0.4s, Netmiko kết nối và đẩy ACL xong lúc 10:00:03.2. Nếu xử lý thủ công mất trung bình 15 phút (900s), tỷ lệ giảm MTTR là bao nhiêu?',
            ['Giảm khoảng 99.6% thời gian phản ứng (từ 900s xuống 3.2s)',
             'Giảm khoảng 50.0% thời gian phản ứng (từ 900s xuống 450s)',
             'Giảm khoảng 85.2% thời gian phản ứng (từ 900s xuống 133s)',
             'Giảm khoảng 15.0% thời gian phản ứng (từ 900s xuống 765s)'],
            'MTTR tự động = 3.2s. Tỷ lệ giảm = (900 - 3.2) / 900 = 99.64%. Đây là cách tính số liệu so sánh trực tiếp đưa vào bảng kết quả bài báo.', []),
        mcq('na1-vd4', 'VD', 'Khi đẩy ACL chặn IP tấn công vào một Extended ACL đã có sẵn dòng `100 permit ip any any`, nếu Netmiko gửi lệnh `deny ip host 10.0.0.5 any` **không kèm số thứ tự (sequence)** thì chuyện gì xảy ra?',
            ['Rule mới được gán sequence 110 nằm sau dòng 100 nên không bao giờ có tác dụng',
             'Router tự động đẩy rule deny mới lên vị trí đầu tiên trước dòng 100',
             'Router báo lỗi cú pháp và tự động xóa bỏ dòng 100 permit ip any any',
             'Lưu lượng của toàn bộ mạng nội bộ bị ngắt kết nối ngay lập tức'],
            'Cisco IOS mặc định nối rule mới vào cuối với bước nhảy +10 (seq 110). Vì ACL khớp từ trên xuống (first-match), dòng 100 `permit ip any any` sẽ nuốt sạch gói tin trước khi tới dòng 110!', []),

        # --- 2 bài VDC ---
        short('na1-vdc1', 'VDC', 'Kẻ tấn công thực hiện IP Spoofing gửi gói tin độc hại giả mạo IP nguồn là `10.10.1.1` (Default Gateway của VLAN nhân viên) để kích hoạt Suricata. Hãy thiết kế 3 lớp phòng vệ trong bộ điều phối Mini-SOAR để chống bị lợi dụng gây Self-DoS.',
              '1) **Allowlist động/tĩnh (Protected Assets):** Tuyệt đối không chặn Gateway, DNS, DHCP, Management Subnet, IP của chính SOAR Server.\n2) **Xác thực ngữ cảnh (Stateful / Correlation):** Chỉ chặn tự động với kết nối đã hoàn tất 3-way handshake (TCP Established) hoặc kết hợp kiểm tra bảng ARP/MAC trên Switch Access.\n3) **Cơ chế TTL / Auto-Expire & Rate-Limit:** Gắn thời hạn tự gỡ rule (ví dụ 15 phút) và giới hạn tối đa số IP được chặn mỗi phút (Circuit Breaker) để tránh tràn TCAM.',
              'Đây là câu hỏi phản biện rất hay gặp khi bảo vệ bài báo về Automated Incident Response: "Hệ thống tự động của anh có bị kẻ tấn công lừa để tự chặn mạng mình không?"',
              ['Nghĩ đến Allowlist, xác thực kết nối thật và cơ chế Circuit Breaker']),
        short('na1-vdc2', 'VDC', 'Liên hệ Lab `auto-01`: Khi triển khai Mini-SOAR điều khiển đồng thời 20 thiết bị trong EVE-NG, việc dùng vòng lặp `for` tuần tự gọi Netmiko gây MTTR tăng vọt lên 40 giây. Bạn đề xuất tối ưu kiến trúc thực thi như thế nào?',
              '1) **Thực thi song song:** Dùng `concurrent.futures.ThreadPoolExecutor` (hoặc Nornir / asyncio + AsyncSSH) để mở phiên SSH song song tới 20 thiết bị, giảm tổng thời gian từ `O(N)` xuống gần `O(1)` (~2–3 giây).\n2) **Chặn đúng điểm (Targeted Containment):** Thay vì đẩy lên cả 20 thiết bị, truy vấn topology/bảng ARP để chỉ đẩy ACL lên Edge Router hoặc Access Switch gần nguồn tấn công nhất.\n3) **Connection Pooling / Keep-alive:** Giữ phiên SSH hoặc dùng NETCONF/RESTCONF cho thiết bị hỗ trợ để bỏ qua độ trễ bắt tay SSH lặp lại.',
              'Kết hợp song song hóa (ThreadPoolExecutor) + định vị đúng thiết bị biên là điểm nhấn kỹ thuật rất tốt cho phần tối ưu hiệu năng trong bài báo.', []),
    ]),
], summary='Chặng 7.1 trang bị tư duy Mini-SOAR: vòng đời NIST 800-61, parse `eve.json`, lọc nhiễu cửa sổ trượt, chống Self-DoS và tối ưu MTTR với Netmiko.')

# ======================================================================
# MODULE 7.2 – LOGIC ACL & CONFLICT-AWARE VERIFICATION
# ======================================================================

M7_2 = M(
    'netauto-02', 7, 'p4', '🛡️',
    'M7.2 – Logic ACL & Phát hiện Xung đột Chính sách (Conflict-Aware ACL)', 60,
    ['Phân biệt 4 loại xung đột ACL kinh điển (Shadowing, Redundancy, Generalization, Correlation)',
     'Áp dụng cơ chế bảo vệ Management Plane để không bao giờ tự khóa SSH khi đẩy ACL tự động',
     'Viết được bộ kiểm tra xung đột ACL bằng Python trước khi thực thi qua Netmiko'],
    ['netauto-01'], [
    L('4 loại xung đột ACL & Cơ chế Conflict-Aware Verification', r"""
### 1. Vì sao đẩy ACL tự động dễ gây sự cố nghiêm trọng?
Trong mạng doanh nghiệp, một thiết bị biên thường có hàng trăm dòng ACL tích tụ qua nhiều năm. Khi hệ thống tự động (SOAR hoặc LLM) chèn thêm rule mới mà không phân tích tập luật hiện có, sẽ xảy ra 2 thảm họa:
- **Rule vô hiệu (Shadowed):** Luật chặn mới bị một luật `permit` rộng hơn đứng phía trên che khuất → tấn công vẫn lọt qua.
- **Tự khóa quản trị (Management Lockout):** Luật `deny` mới vô tình bao trùm dải IP của máy chủ Netmiko/SOC → mất quyền điều khiển thiết bị vĩnh viễn cho đến khi phải cắm cáp console.

### 2. Phân loại 4 xung đột chính sách kinh điển (Al-Shaer & Hamed)
Xét hai luật $R_x$ đứng trước $R_y$ ($x < y$):
1. **Shadowing (Che khuất):** $R_x$ bao trùm hoàn toàn miền khớp của $R_y$ và có hành động **trái ngược** ($R_y$ không bao giờ được khớp).
2. **Redundancy (Dư thừa):** $R_x$ bao trùm miền khớp của $R_y$ và có hành động **giống nhau** ($R_y$ làm phình bảng TCAM vô ích).
3. **Generalization (Tổng quát hóa):** $R_y$ rộng hơn $R_x$ và có hành động trái ngược (hợp lệ nếu là ngoại lệ có chủ đích, nhưng cần cảnh báo khi tự động hóa).
4. **Correlation (Tương quan / Giao nhau):** Miền khớp của $R_x$ và $R_y$ giao nhau một phần với hành động trái ngược (kết quả phụ thuộc hoàn toàn vào thứ tự).

### 3. Nguồn tài liệu tham khảo chuẩn
- **Al-Shaer & Hamed (IEEE INFOCOM):** *Discovery of Policy Anomalies in Distributed Firewalls* (nền tảng toán học cho 4 loại xung đột ACL).
- **RFC 2827 / BCP 38:** *Network Ingress Filtering* (chống IP Spoofing tại biên mạng doanh nghiệp).
- **Bài báo arXiv (đã tải):** *AI-Driven Dynamic Firewall Optimization Using Reinforcement Learning* (`arXiv:2506.05356`).
""", [
        # --- 10 câu NB/TH ---
        mcq('na2-th1', 'TH', 'Nguyên tắc khớp luật của Access Control List (ACL) trên Router/Firewall truyền thống là gì?',
            ['First-match: duyệt tuần tự từ trên xuống và dừng ngay ở dòng khớp đầu tiên',
             'Best-match: chọn dòng có tiền tố mạng dài nhất bất kể vị trí trong danh sách',
             'Last-match: duyệt hết toàn bộ danh sách và áp dụng dòng khớp cuối cùng',
             'Deny-first: luôn ưu tiên thực thi mọi dòng deny trước mọi dòng permit'],
            'Khác với bảng định tuyến (Longest Prefix Match), ACL duyệt tuần tự từ trên xuống (First-match). Chỉ cần hiểu nhầm nguyên tắc này là viết sai toàn bộ logic tự động hóa ACL.', []),
        mcq('na2-th2', 'TH', 'Ở cuối mỗi ACL trên thiết bị Cisco IOS luôn tồn tại ngầm định quy tắc nào?',
            ['Implicit deny any any (chặn toàn bộ lưu lượng không khớp các dòng trên)',
             'Implicit permit any any (cho phép toàn bộ lưu lượng còn lại đi qua)',
             'Implicit log only (chỉ ghi nhật ký mà không chặn bất kỳ gói tin nào)',
             'Implicit allow ssh (luôn cho phép giao thức quản trị SSH đi qua)'],
            'Do có `implicit deny any any` ở cuối, nếu một ACL chỉ chứa toàn dòng `deny` mà quên dòng `permit` cho lưu lượng hợp lệ, toàn bộ mạng sẽ bị ngắt kết nối.', []),
        mcq('na2-th3', 'TH', 'Luật $R_1$: `permit ip 10.0.0.0/24 any` đứng trước luật $R_2$: `deny ip host 10.0.0.5 any`. Đây là loại xung đột nào?',
            ['Shadowing (Che khuất: R2 không bao giờ có tác dụng do R1 bao trùm)',
             'Redundancy (Dư thừa: cả hai luật có cùng hành động permit như nhau)',
             'Generalization (Tổng quát hóa: R2 có dải mạng rộng hơn so với R1)',
             'Correlation (Tương quan: hai dải mạng chỉ giao nhau một phần nhỏ)'],
            'Vì `10.0.0.5/32` là tập con của `10.0.0.0/24` và hành động trái ngược (`permit` vs `deny`), $R_1$ che khuất hoàn toàn $R_2$ (Shadowing).', []),
        mcq('na2-th4', 'TH', 'Luật $R_1$: `deny ip 192.168.1.0/24 any` đứng trước luật $R_2$: `deny ip host 192.168.1.50 any`. Đây là bất thường loại nào?',
            ['Redundancy (Dư thừa: R2 lặp lại hành động của R1 gây lãng phí TCAM)',
             'Shadowing (Che khuất: hai luật có hành động trái ngược hoàn toàn nhau)',
             'Lockout (Tự khóa quản trị: làm mất kết nối SSH của máy chủ điều phối)',
             'Spoofing (Giả mạo: cho phép gói tin giả mạo địa chỉ nguồn đi qua)'],
            'Cùng hành động `deny` và $R_2 \subset R_1$ → $R_2$ là luật dư thừa (Redundancy), nên loại bỏ để tối ưu bộ nhớ TCAM của thiết bị mạng.', []),
        mcq('na2-th5', 'TH', 'Khi hai luật có dải nguồn/đích giao nhau một phần (không tập nào chứa trọn tập kia) và hành động trái ngược nhau, ta gọi đó là xung đột gì?',
            ['Correlation (Tương quan: thứ tự đặt luật quyết định kết quả phần giao)',
             'Shadowing (Che khuất: luật đứng sau hoàn toàn không bao giờ được khớp)',
             'Redundancy (Dư thừa: có thể xóa một trong hai luật mà không đổi kết quả)',
             'Isolation (Cô lập: hai luật áp dụng trên hai giao diện vật lý khác nhau)'],
            'Ví dụ: $R_1$ `deny tcp 10.0.0.0/24 any eq 80` và $R_2$ `permit tcp host 10.0.0.5 any`. Phần giao là `(10.0.0.5, port 80)` → Correlation.', []),
        mcq('na2-th6', 'TH', 'Để phòng tránh **Management Lockout** khi đẩy ACL tự động qua Netmiko, nguyên tắc thiết kế bắt buộc là gì?',
            ['Luôn đặt luật permit cho IP/Subnet quản trị ở đầu ACL và kiểm tra trước khi đẩy',
             'Chỉ sử dụng giao thức Telnet thay vì SSH để kết nối tới thiết bị định tuyến',
             'Tắt hoàn toàn tường lửa và ACL trên giao diện quản trị trong suốt quá trình chạy',
             'Chỉ đẩy ACL vào ban đêm khi không có nhân viên nào truy cập hệ thống mạng'],
            'Đặt rule `permit` cho Management Plane ở sequence thấp nhất (ví dụ seq 5) và chạy hàm tiền kiểm (pre-check) trước khi đẩy qua Netmiko giúp đảm bảo không bao giờ tự khóa SSH.', []),
        multi('na2-th7', 'TH', 'Chọn **tất cả** các chuẩn/nguyên tắc nên áp dụng khi thiết kế bộ máy Conflict-Aware ACL cho mạng doanh nghiệp:',
              ['Kiểm tra quan hệ tập con giữa các tiền tố CIDR bằng thư viện ipaddress',
               'Kiểm tra xem rule deny mới có ảnh hưởng tới Management IP hay không',
               'Hỗ trợ chèn rule theo sequence number thay vì luôn nối vào cuối ACL'],
              ['Tự động xóa toàn bộ ACL cũ mỗi khi phát hiện một IP tấn công mới',
               'Chuyển đổi tất cả địa chỉ IPv4 thành chuỗi ký tự để so sánh bằng dấu =='],
              'So sánh chuỗi không hiểu subnet (`/24` chứa `/32`); phải dùng đối tượng mạng (`ipaddress.ip_network`) và kiểm tra Management IP + sequence number.', []),
        mcq('na2-th8', 'TH', 'Trong chuẩn **BCP 38 (RFC 2827)**, kỹ thuật Ingress Filtering tại biên mạng doanh nghiệp nhằm mục tiêu chính là gì?',
            ['Chặn các gói tin đi ra có IP nguồn không thuộc dải địa chỉ hợp lệ của mạng nội bộ',
             'Mã hóa toàn bộ gói tin đi qua đường hầm VPN giữa các chi nhánh doanh nghiệp',
             'Tự động cấp phát địa chỉ IP động cho các thiết bị mới kết nối vào VLAN',
             'Tăng băng thông tối đa cho các luồng truyền tải video hội nghị trực tuyến'],
            'BCP 38 ngăn chặn IP Spoofing ngay từ nguồn bằng cách chỉ cho phép gói tin có `src_ip` thuộc đúng subnet của interface đi vào.', []),
        inp('na2-th9', 'TH', 'Trong Python chuẩn, phương thức nào của `ipaddress.IPv4Network` dùng để kiểm tra mạng `net_a` có phải là tập con (nằm trọn trong) `net_b` hay không?',
            E('subnet_of'), 'subnet_of',
            '`net_a.subnet_of(net_b)` trả về `True` nếu mọi địa chỉ trong `net_a` đều thuộc `net_b`.', ['Tên phương thức gồm 9 ký tự, dạng xxx_of'], placeholder='subnet_of'),
        mcq('na2-th10', 'TH', 'Vì sao không nên để số lượng dòng ACL phình to vô hạn khi chạy hệ thống tự động chặn IP nhiều ngày liên tục?',
            ['Gây cạn kiệt bộ nhớ TCAM trên Switch/Router và tăng độ trễ xử lý gói tin',
             'Làm hỏng cáp quang kết nối giữa các thiết bị mạng trong trung tâm dữ liệu',
             'Khiến giao thức DHCP ngừng cấp phát địa chỉ IP cho các máy trạm nội bộ',
             'Làm thay đổi địa chỉ MAC vật lý trên cổng quản trị của thiết bị định tuyến'],
            'Phần cứng mạng lưu ACL trong TCAM (rất nhanh nhưng dung lượng giới hạn). Cần kết hợp dọn dẹp Redundancy và đặt TTL tự gỡ rule cũ.', []),

        # --- 4 bài VD ---
        pycode('na2-vd1', 'VD', 'Viết hàm `check_acl_conflict(existing_rules, new_rule, mgmt_ip="10.99.0.10")` trả về `"SHADOWED"`, `"LOCKOUT"` hoặc `"OK"` trước khi đẩy rule mới qua Netmiko.',
               ACL_STARTER, ACL_TESTS, ACL_SOLUTION,
               'Duyệt `existing_rules`: kiểm tra nếu `mgmt` đã được `permit` và kiểm tra `new_net.subnet_of(net)` → `"SHADOWED"`. Sau vòng lặp, nếu `new_act == "deny"` và `mgmt in new_net` mà chưa được permit → `"LOCKOUT"`, ngược lại `"OK"`.',
               ['Dùng ipaddress.ip_network(cidr, strict=False)', 'Nhớ kiểm tra SHADOWED trước hoặc xử lý rõ thứ tự ưu tiên với LOCKOUT']),
        mcq('na2-vd2', 'VD', 'Cho ACL: `10 permit ip 10.99.0.10/32 any`, `20 deny ip 10.0.0.0/8 any`, `30 permit ip any any`. Nếu SOAR chèn `15 deny ip host 10.0.5.12 any`, trạng thái phân tích xung đột là gì?',
            ['Redundancy (dư thừa vì dòng 20 phía sau đã chặn cả dải 10.0.0.0/8)',
             'Lockout (tự khóa SSH vì chặn mất IP quản trị 10.99.0.10 ở dòng 10)',
             'Shadowing (bị dòng 10 che khuất hoàn toàn nên không khớp được)',
             'Hợp lệ và bắt buộc phải có vì dòng 20 chỉ chặn lưu lượng chiều về'],
            'Dòng 10 chỉ khớp `10.99.0.10/32` nên không che dòng 15; nhưng dòng 20 đã `deny 10.0.0.0/8` (chứa `10.0.5.12`), nên chèn dòng 15 là dư thừa (Redundancy).', []),
        mcq('na2-vd3', 'VD', 'Với Cisco IOS, lệnh nào giúp kiểm tra xem một Extended ACL có đang được gắn vào interface nào hay không (để xác minh sau khi đẩy bằng Netmiko)?',
            ['show ip interface | include line protocol|access list',
             'show mac address-table dynamic | include access',
             'show spanning-tree summary totals | include acl',
             'show cdp neighbors detail | include interface'],
            '`show ip interface` hiển thị rõ `Inbound access list` và `Outbound access list` trên từng cổng — rất hữu ích cho bước Verification sau khi đẩy cấu hình.', []),
        codebug('na2-vd4', 'VD', 'Hàm kiểm tra xem IP quản trị có bị chặn bởi dải CIDR mới hay không viết như sau có 1 lỗi logic. Hãy tìm dòng lỗi.',
                'python',
                'def is_mgmt_blocked(action, cidr, mgmt_ip):\n    if action != "deny":\n        return False\n    prefix = cidr.split("/")[0]\n    return mgmt_ip.startswith(prefix[:7])',
                [5], [2, 3],
                'Dòng 5 cắt chuỗi `prefix[:7]` để so sánh thay vì dùng `ipaddress.ip_address(mgmt_ip) in ipaddress.ip_network(cidr, strict=False)`. Ví dụ `10.99.0.1` và `10.99.0.100` hoặc subnet `/22`, `/25` sẽ so sánh sai hoàn toàn.',
                'Không bao giờ so sánh địa chỉ IP/CIDR bằng cắt chuỗi (`startswith`). Luôn dùng module `ipaddress` chuẩn của Python.',
                ['Thử với cidr="10.99.0.0/25" và mgmt_ip="10.99.0.200"']),

        # --- 2 bài VDC ---
        short('na2-vdc1', 'VDC', 'Hãy mô tả thuật toán **Auto-Sequence Insertion** để chèn một luật `deny` mới vào giữa một Extended ACL đang chạy trên Cisco IOS sao cho không bị `permit ip any any` che khuất và không làm ghi đè sequence hiện có.',
              '1) Dùng Netmiko chạy `show access-lists <NAME>` và parse danh sách `(seq, action, src, dst)`.\n2) Tìm `seq_mgmt`: vị trí cuối cùng của các rule bảo vệ Management Plane (ví dụ `seq = 10`).\n3) Tìm `seq_shadow`: vị trí đầu tiên của rule `permit` rộng hơn gây shadow rule mới (ví dụ `seq = 100`).\n4) Chọn `new_seq = (seq_mgmt + seq_shadow) // 2` (nếu hết khe trống thì chạy `ip access-list resequence <NAME> 10 10` trước).\n5) Chạy pre-check Conflict-Aware rồi đẩy `<new_seq> deny ...` qua Netmiko.',
              'Thuật toán này là cốt lõi của phần đề xuất (Proposed Method) cho bài báo Hướng 1: đảm bảo rule mới luôn có hiệu lực và không phá vỡ Management Plane.', []),
        short('na2-vdc2', 'VDC', 'Liên hệ Lab `auto-02`: Khi mở rộng Conflict-Aware ACL từ 1 chiều (`src_ip`) sang đầy đủ 5-tuple `(protocol, src_ip, src_port, dst_ip, dst_port)`, bạn cần biểu diễn mỗi rule như thế nào để kiểm tra quan hệ tập con chính xác?',
              'Biểu diễn mỗi rule là một hình hộp 5 chiều (5D hyper-rectangle): `(proto_set, src_net, src_port_range, dst_net, dst_port_range)`.\n- Rule $R_2$ là tập con của $R_1$ khi và chỉ khi **cả 5 chiều** của $R_2$ đều là tập con của chiều tương ứng trong $R_1$ (ví dụ `proto="tcp"` $\\subset$ `"ip"`, `port 443` $\\subset$ `0..65535`).\n- Hai rule giao nhau (Correlation) khi cả 5 chiều đều có phần giao khác rỗng.',
              'Mô hình hóa 5-tuple thành 5 chiều tập hợp giúp bạn viết phần cơ sở toán học (Formal Model) trong bài báo cực kỳ chặt chẽ và học thuật.', []),
    ]),
], summary='Chặng 7.2 rèn tư duy toán học & lập trình cho Conflict-Aware ACL: 4 loại xung đột, chống Management Lockout và thuật toán chèn sequence an toàn.')

# ======================================================================
# MODULE 7.3 – CIS BENCHMARKS & CONFIG DRIFT AUDITING
# ======================================================================

M7_3 = M(
    'netauto-03', 7, 'p4', '📋',
    'M7.3 – Kiểm toán Tuân thủ Bảo mật (CIS Benchmarks & Config Drift)', 60,
    ['Hiểu rõ các lỗ hổng cấu hình phổ biến trên thiết bị mạng theo CIS Cisco IOS Benchmark',
     'Phân biệt Configuration Drift và Compliance Violation trong vận hành mạng doanh nghiệp',
     'Tự viết trình kiểm toán (Compliance Auditor) bằng Python/Regex và tính Compliance Score'],
    ['netauto-02'], [
    L('CIS Benchmarks, Config Drift & Nguồn nghiên cứu (Hướng 2)', r"""
### 1. Bối cảnh nghiên cứu (Hướng 2: Security Compliance & Auto-Hardening)
Theo các báo cáo an ninh mạng doanh nghiệp, phần lớn sự cố lộ lọt dữ liệu bắt nguồn từ **cấu hình sai (misconfiguration)** và **trôi cấu hình (configuration drift)** — tức cấu hình thực tế trên thiết bị dần lệch khỏi cấu hình chuẩn (Golden Config) sau các lần xử lý sự cố vội vàng.

### 2. Các nhóm tiêu chí cốt lõi trong CIS Cisco IOS Benchmark
1. **Management Plane (Mặt phẳng quản trị):**
   - Tắt dịch vụ không mã hóa: `no ip http server`, `transport input ssh` (cấm `telnet` / `all`), `ip ssh version 2`.
   - Bảo vệ mật khẩu: `service password-encryption`, dùng `enable secret` (SHA-256/scrypt) thay vì `enable password` (type 7 dễ giải mã).
   - Giới hạn truy cập VTY bằng `access-class`, tắt `cdp run` trên cổng hướng ra ngoài.
2. **Control Plane (Mặt phẳng điều khiển):**
   - Xác thực định tuyến động (OSPF MD5/SHA authentication), `passive-interface default` cho OSPF.
   - Bảo vệ NTP bằng khóa xác thực, ghi log tập trung về Syslog server (`logging host`).
3. **Data Plane (Mặt phẳng dữ liệu – Layer 2/3):**
   - Chống giả mạo L2: **DHCP Snooping**, **Dynamic ARP Inspection (DAI)**, **Port Security**, **BPDU Guard**.
   - Chống giả mạo L3: **uRPF** (Unicast Reverse Path Forwarding) và Ingress ACL (BCP 38).

### 3. Nguồn tài liệu tham khảo chuẩn
- **CIS Cisco IOS 15 / IOS XE Benchmark:** Bộ tiêu chuẩn hardening thiết bị mạng doanh nghiệp được công nhận toàn cầu.
- **Bài báo arXiv (đã tải):** *Large Language Models for Zero Touch Network Configuration Management — LLM-NetCFG* (`arXiv:2408.13298`).
""", [
        # --- 10 câu NB/TH ---
        mcq('na3-th1', 'TH', 'Hiện tượng **Configuration Drift (Trôi cấu hình)** trong mạng doanh nghiệp là gì?',
            ['Cấu hình đang chạy trên thiết bị dần lệch khỏi cấu hình chuẩn do chỉnh sửa thủ công',
             'Tốc độ truyền gói tin trên đường trục giảm dần do suy hao tín hiệu cáp quang',
             'Bảng định tuyến OSPF tự động hội tụ lại sau khi một đường truyền dự phòng bị đứt',
             'Thiết bị chuyển mạch tự động xóa bảng địa chỉ MAC sau mỗi 300 giây không hoạt động'],
            'Configuration Drift xảy ra khi kỹ sư sửa nóng cấu hình (ad-hoc changes) mà không cập nhật về nguồn chuẩn (Single Source of Truth), tạo ra các lỗ hổng ẩn.', []),
        mcq('na3-th2', 'TH', 'Theo CIS Cisco IOS Benchmark, vì sao bắt buộc phải cấu hình `transport input ssh` thay vì `transport input telnet` trên `line vty`?',
            ['Telnet truyền toàn bộ thông tin đăng nhập và lệnh ở dạng văn bản rõ dễ bị nghe lén',
             'Telnet chỉ hỗ trợ kết nối từ địa chỉ IPv6 và không chạy được trên mạng IPv4',
             'Telnet tiêu tốn gấp mười lần bộ nhớ RAM của thiết bị định tuyến so với SSH',
             'Telnet không cho phép kỹ sư lưu cấu hình running-config sang startup-config'],
            'Bất kỳ ai bắt gói tin (sniffing/MITM) trong mạng nội bộ đều đọc được mật khẩu admin nếu bật Telnet.', []),
        mcq('na3-th3', 'TH', 'Sự khác biệt bảo mật quan trọng giữa `enable secret` và `enable password` (kể cả khi bật `service password-encryption`) là gì?',
            ['enable secret dùng hàm băm một chiều mạnh còn type 7 chỉ là mã hóa Vigenere dễ giải ngược',
             'enable password mã hóa bằng AES-256 còn enable secret lưu mật khẩu dạng văn bản rõ',
             'enable secret chỉ dùng cho cổng console vật lý còn enable password dùng cho SSH',
             'Hai lệnh hoàn toàn giống nhau về thuật toán mã hóa và chỉ khác tên gọi phiên bản'],
            'Mật khẩu Cisco Type 7 (`service password-encryption`) có thể giải mã tức thì bằng một hàm Python 5 dòng. Luôn phải dùng `enable secret` (Type 5/8/9).', []),
        mcq('na3-th4', 'TH', 'Tính năng Layer 2 nào giúp ngăn chặn tấn công **Rogue DHCP Server** (máy chủ DHCP giả mạo) trong mạng doanh nghiệp?',
            ['DHCP Snooping (chỉ cho phép gói DHCP Offer/Ack từ các cổng được đánh dấu trusted)',
             'PortFast (chuyển cổng truy cập sang trạng thái chuyển tiếp ngay lập tức không chờ STP)',
             'EtherChannel (gộp nhiều đường liên kết vật lý thành một đường logic tăng băng thông)',
             'VTP Transparent (chuyển tiếp thông điệp VLAN mà không đồng bộ cơ sở dữ liệu nội bộ)'],
            'DHCP Snooping chặn gói `DHCP Offer`/`Ack` từ các cổng `untrusted` (cổng người dùng) và xây dựng bảng binding làm nền tảng cho DAI.', []),
        mcq('na3-th5', 'TH', 'Tính năng **Dynamic ARP Inspection (DAI)** dựa vào cơ sở dữ liệu nào để phát hiện và chặn gói tin ARP giả mạo (ARP Spoofing)?',
            ['Bảng DHCP Snooping Binding (ánh xạ hợp lệ giữa IP, MAC và cổng truy cập)',
             'Bảng định tuyến tĩnh (Static Routing Table) được cấu hình trên Router biên',
             'Danh sách các địa chỉ IP nằm trong Extended ACL gắn trên cổng hướng ra Internet',
             'Nhật ký đăng nhập Syslog được gửi về từ máy chủ xác thực tập trung RADIUS'],
            'DAI kiểm tra mỗi gói ARP đến trên cổng untrusted xem cặp `(IP, MAC)` có khớp với bảng DHCP Snooping Binding (hoặc ARP ACL tĩnh) hay không.', []),
        multi('na3-th6', 'TH', 'Chọn **tất cả** các cấu hình thuộc nhóm **Management Plane Hardening** theo chuẩn CIS Cisco IOS Benchmark:',
              ['Tắt máy chủ web quản trị không mã hóa bằng lệnh no ip http server',
               'Ép sử dụng phiên bản SSH an toàn bằng lệnh ip ssh version 2',
               'Áp dụng access-class trên line vty để chỉ cho phép subnet quản trị SSH vào'],
              ['Cấu hình băng thông tối đa trên giao diện nối ra nhà cung cấp dịch vụ ISP',
               'Bật tính năng nén dữ liệu định tuyến trên toàn bộ các cổng kết nối nội bộ'],
              'Tắt HTTP, ép SSHv2 và giới hạn VTY bằng `access-class` là 3 yêu cầu kinh điển của Management Plane Hardening.', []),
        mcq('na3-th7', 'TH', 'Vì sao trong cấu hình OSPF doanh nghiệp, CIS khuyến nghị bật `passive-interface default` rồi chỉ `no passive-interface` cho các cổng nối tới Router khác?',
            ['Ngăn kẻ tấn công cắm vào cổng Access thiết lập quan hệ láng giềng OSPF giả mạo',
             'Giúp tăng gấp đôi tốc độ tính toán thuật toán đường đi ngắn nhất Dijkstra',
             'Cho phép các máy trạm người dùng tự động nhận bảng định tuyến toàn mạng',
             'Tự động mã hóa toàn bộ gói tin người dùng đi qua vùng mạng xương sống'],
            'Nếu cổng nối người dùng vẫn gửi/nhận OSPF Hello, kẻ tấn công có thể tiêm tuyến giả (Route Injection) để chuyển hướng toàn bộ lưu lượng qua máy mình (MITM).', []),
        mcq('na3-th8', 'TH', 'Trong quy trình kiểm toán tự động bằng Netmiko, lệnh nào lấy toàn bộ cấu hình đang chạy của Router Cisco để đưa vào bộ phân tích?',
            ['show running-config (thu thập qua hàm send_command của Netmiko)',
             'show version (chỉ hiển thị thông tin hệ điều hành và thời gian hoạt động)',
             'show ip route (chỉ hiển thị bảng định tuyến hiện hành trên thiết bị)',
             'show processes cpu (chỉ hiển thị mức độ sử dụng bộ xử lý theo thời gian)'],
            'Thu thập `show running-config` qua `send_command()` là bước đầu tiên của mọi hệ thống Compliance Auditing và Config Drift Detection.', []),
        inp('na3-th9', 'TH', 'Trong Cisco IOS, từ khóa lệnh nào dùng để tắt máy chủ HTTP quản trị không mã hóa (viết đủ 4 từ)?',
            E('no ip http server'), 'no ip http server',
            'Lệnh chuẩn là `no ip http server` (và thường đi kèm `no ip http secure-server` nếu không dùng Web UI).', ['Bắt đầu bằng no ip ...'], placeholder='no ip http server'),
        mcq('na3-th10', 'TH', 'Một hệ thống kiểm toán chấm điểm tuân thủ (Compliance Score) cho 10 tiêu chí CIS. Nếu thiết bị đạt 7/10 tiêu chí nhưng 1 tiêu chí trượt là `NO_TELNET` (mức Critical), cách đánh giá nào phù hợp nhất cho bài báo?',
            ['Dùng điểm có trọng số theo mức độ nghiêm trọng (Critical/High/Medium) kèm danh sách lỗi',
             'Chỉ in ra tổng số dòng của file running-config để đánh giá mức độ an toàn',
             'Bỏ qua các tiêu chí mức Critical nếu tổng số tiêu chí đạt vượt quá 50%',
             'Tự động khởi động lại thiết bị định tuyến mỗi khi có bất kỳ tiêu chí nào trượt'],
            'Chấm điểm có trọng số (Weighted Compliance Score) phản ánh đúng rủi ro thực tế hơn trung bình cộng đơn thuần — rất thuyết phục khi trình bày trong bài báo.', []),

        # --- 4 bài VD ---
        pycode('na3-vd1', 'VD', 'Viết hàm `audit_cisco_cis(config_text)` kiểm toán 4 tiêu chí CIS (`NO_TELNET`, `SERVICE_PWD_ENC`, `SSH_V2`, `NO_HTTP`) và trả về `{"score": 0..100, "failed": [...]}`.',
               CIS_STARTER, CIS_TESTS, CIS_SOLUTION,
               'Dùng `re.search(..., config_text, re.M)` cho từng tiêu chí, thêm tên tiêu chí chưa đạt vào `failed`, sắp xếp `failed.sort()` và tính `score = (4 - len(failed)) * 25`.',
               ['Dùng cờ re.M (multiline) để ^ khớp đầu từng dòng', 'NO_TELNET trượt khi tìm thấy transport input telnet hoặc all']),
        mcq('na3-vd2', 'VD', 'Khi so sánh `running-config` hiện tại với `golden-config` bằng công cụ diff thuần túy (`difflib`), tình huống nào sau đây dễ gây **báo động giả Config Drift**?',
            ['Thay đổi dòng comment timestamp như "! Last configuration change at..." hoặc thứ tự khóa crypto',
             'Có thêm một tài khoản người dùng mới với quyền privilege 15 không rõ nguồn gốc',
             'Dòng lệnh "no ip http server" bị xóa khỏi cấu hình đang chạy của thiết bị',
             'Giao diện kết nối người dùng bị tắt tính năng ip dhcp snooping limit rate'],
            'Các dòng metadata động (`! Last configuration change`, `ntp clock-period`) thay đổi tự nhiên; bộ phát hiện Drift phải lọc nhiễu (normalize) trước khi so sánh.', []),
        codebug('na3-vd3', 'VD', 'Đoạn Regex kiểm tra xem thiết bị có bật SNMPv2c với chuỗi community mặc định `public` hay không có 1 lỗi logic. Hãy tìm dòng lỗi.',
                'python',
                'import re\ndef has_weak_snmp(cfg):\n    # Tìm dòng snmp-server community public\n    if re.search(r"snmp-server community public", cfg):\n        return True\n    return False',
                [4], [2],
                'Dòng 4 không neo đầu dòng và không loại trừ trường hợp dòng bị phủ định (`no snmp-server community public`) hoặc nằm trong comment (`! ...`). Nên dùng `r"^snmp-server community public\b"` với cờ `re.M`.',
                'Kiểm toán config bằng Regex luôn phải neo đầu dòng (`^`) với cờ `re.M` để tránh khớp nhầm lệnh `no ...` hoặc dòng chú thích `!`.',
                ['Nếu config có dòng "no snmp-server community public" thì hàm trên trả về gì?']),
        mcq('na3-vd4', 'VD', 'Trong dự án Auto-Hardening, sau khi phát hiện Switch thiếu `ip ssh version 2` và đang bật `transport input telnet`, thứ tự đẩy lệnh nào an toàn để không tự ngắt kết nối?',
            ['Tạo khóa RSA + bật ip ssh version 2 + kiểm tra đăng nhập SSH thành công rồi mới tắt Telnet',
             'Tắt ngay lập tức cả Telnet và SSH trên line vty rồi mới bắt đầu sinh khóa RSA',
             'Xóa toàn bộ cấu hình trên Switch rồi khởi động lại để nhận cấu hình mặc định',
             'Tắt cổng quản trị VLAN Management trước rồi gửi lệnh bật SSH qua cổng đó'],
            'Nếu chưa có khóa RSA (`crypto key generate rsa`) mà đã chạy `transport input ssh`, thiết bị sẽ từ chối cả Telnet lẫn SSH → mất kết nối hoàn toàn!', []),

        # --- 2 bài VDC ---
        short('na3-vdc1', 'VDC', 'Thiết kế cấu trúc JSON biểu diễn **Compliance Policy-as-Code** cho phép kiểm toán đa hãng (Cisco IOS và Arista EOS) từ cùng một tiêu chí CIS mà không cần viết lại logic Python cho từng hãng.',
              'Mỗi tiêu chí CIS định nghĩa một đối tượng JSON gồm: `id`, `severity`, `weight`, `description`, và trường `vendors` ánh xạ từng hãng sang biểu thức kiểm tra + lệnh vá (remediation):\n```json\n{\n  "id": "CIS-SSH-V2",\n  "severity": "HIGH",\n  "weight": 20,\n  "vendors": {\n    "cisco_ios": {"must_match": "^ip ssh version 2$", "fix": ["ip ssh version 2"]},\n    "arista_eos": {"must_match": "^management ssh$", "fix": ["management ssh"]}\n  }\n}\n```\nNhờ tách dữ liệu chính sách (YAML/JSON) khỏi engine Python, hệ thống mở rộng đa hãng rất dễ dàng.',
              'Tách Policy-as-Code ra khỏi code kiểm toán là kiến trúc chuẩn công nghiệp và rất dễ mở rộng khi viết phần Design của bài báo Hướng 2.', []),
        short('na3-vdc2', 'VDC', 'Liên hệ Lab `auto-03`: Vì sao việc tự động đẩy bản vá Hardening (Auto-Hardening) trực tiếp lên mạng doanh nghiệp sản xuất (production) tiềm ẩn rủi ro cao nếu thiếu bước kiểm chứng trước triển khai?',
              'Nhiều lệnh hardening tác động trực tiếp đến lưu lượng đang chạy: bật `access-class` sai subnet có thể khóa hệ thống giám sát NMS/SNMP; bật `DAI` khi chưa có bảng DHCP Snooping đầy đủ sẽ drop toàn bộ gói ARP của máy tĩnh; bật `passive-interface default` mà quên mở lại cổng uplink sẽ làm sập OSPF. Vì vậy cần **Closed-Loop Verification** (Module 7.4) trước khi đẩy thật.',
              'Câu trả lời này tạo cầu nối trực tiếp sang Module 7.4: lý do tồn tại của Closed-Loop Hardening.', []),
    ]),
], summary='Chặng 7.3 trang bị kiến thức CIS Benchmarks, Config Drift, kỹ thuật kiểm toán Regex chuẩn xác và kiến trúc Policy-as-Code đa hãng.')

# ======================================================================
# MODULE 7.4 – CLOSED-LOOP VERIFICATION & THIẾT KẾ THỰC NGHIỆM BÀI BÁO
# ======================================================================

M7_4 = M(
    'netauto-04', 7, 'p4', '🔬',
    'M7.4 – Closed-Loop Verification & Tư duy Thiết kế Thực nghiệm Bài báo', 60,
    ['Hiểu kiến trúc vòng lặp khép kín (Detect → Generate → Verify → Deploy → Rollback)',
     'Nắm nguyên lý kiểm chứng tĩnh (Batfish / Reachability Graph) chống lỗi hồi quy (regression)',
     'Biết cách thiết kế kịch bản thực nghiệm trên EVE-NG và bộ chỉ số đánh giá chuẩn bài báo khoa học'],
    ['netauto-03'], [
    L('Closed-Loop Verification, Batfish & Thiết kế Thực nghiệm Bài báo', r"""
### 1. Bài toán cốt lõi: Tự động hóa nhanh nhưng phải AN TOÀN (Zero-Regression)
Nghiên cứu *Cornetto (ETH Zürich, 2026)* chỉ ra rằng dù dùng script hay LLM để sửa cấu hình mạng, tỷ lệ gây ra **lỗi hồi quy (regression)** — tức vá được lỗ hổng bảo mật nhưng vô tình làm đứt dịch vụ quan trọng — là rất cao nếu thiếu lớp kiểm chứng.

Kiến trúc **Closed-Loop Verification** giải quyết bằng 5 bước:
1. **Snapshot / Detect:** Thu thập cấu hình hiện tại qua Netmiko.
2. **Generate Patch:** Sinh tập lệnh vá (ACL chặn tấn công hoặc lệnh CIS Hardening).
3. **Pre-Deployment Verification (Kiểm chứng trước triển khai):** Chạy mô hình đồ thị kết nối (Reachability Graph) hoặc công cụ phân tích tĩnh **Batfish** trên bản cấu hình dự kiến để kiểm tra các bất biến (Invariants): *Management Plane còn thông không? Dịch vụ lõi APP → DB còn thông không? Attacker đã bị chặn chưa?*
4. **Atomic Deploy:** Đẩy cấu hình qua Netmiko kèm cơ chế hẹn giờ an toàn (`configure replace ... revert trigger timer` hoặc backup checkpoint).
5. **Post-Check & Auto-Rollback:** Kiểm tra lại kết nối thực tế; nếu bất kỳ dịch vụ lõi nào mất kết nối → tự động rollback về trạng thái sạch.

### 2. Thiết kế thực nghiệm chuẩn bài báo khoa học trên EVE-NG
Một bài báo tốt về Network Security Automation cần 4 thành phần thực nghiệm rõ ràng:
- **Testbed:** Topology mạng doanh nghiệp trên EVE-NG (Core – Distribution – Access, DMZ, Firewall, Suricata, Attacker Kali, Controller chạy Python/Netmiko).
- **Baseline so sánh:** So sánh phương pháp đề xuất với (a) Cấu hình thủ công, (b) Script tự động không có Verification.
- **Bộ chỉ số (Metrics):** MTTR (giây), Compliance Score (%), tỷ lệ chặn thành công (TPR), tỷ lệ lỗi hồi quy (Regression Rate = 0%), Overhead CPU/RAM.

### 3. Nguồn tài liệu tham khảo chuẩn
- **Bài báo arXiv (đã tải):** *Cornetto: Benchmarking LLM-Driven Network Configuration Repair* (`arXiv:2604.22513`).
- **Batfish (NSDI / Open Source):** *A General Approach to Network Configuration Analysis* — công cụ chuẩn mực để kiểm chứng cấu hình đa hãng trước khi triển khai.
""", [
        # --- 10 câu NB/TH ---
        mcq('na4-th1', 'TH', 'Trong bối cảnh tự động hóa cấu hình mạng, **lỗi hồi quy (Configuration Regression)** có nghĩa là gì?',
            ['Bản vá sửa được lỗi bảo mật nhưng vô tình làm hỏng một dịch vụ hợp lệ đang chạy',
             'Thiết bị mạng tự động nâng cấp lên phiên bản hệ điều hành mới nhất của hãng',
             'Thời gian truyền gói tin ping giảm xuống thấp hơn mức trung bình ban đầu',
             'Bản sao lưu cấu hình trên máy chủ Git bị trùng lặp tên với bản sao lưu cũ'],
            'Regression là lý do lớn nhất khiến doanh nghiệp ngại bật tự động hóa hoàn toàn. Giảm Regression Rate về 0% là đóng góp rất mạnh cho bài báo.', []),
        mcq('na4-th2', 'TH', 'Vai trò chính của công cụ **Batfish** trong kiến trúc Closed-Loop Hardening là gì?',
            ['Phân tích tĩnh cấu hình thiết bị mạng để kiểm chứng kết nối và chính sách trước khi đẩy',
             'Thay thế hoàn toàn thư viện Netmiko để mở phiên SSH đẩy lệnh xuống thiết bị thật',
             'Tấn công dò quét lỗ hổng ứng dụng web trên máy chủ đặt trong vùng mạng DMZ',
             'Giả lập phần cứng thiết bị mạng thay thế cho nền tảng ảo hóa EVE-NG'],
            'Batfish dựng mô hình mặt phẳng điều khiển và dữ liệu từ file config tĩnh, cho phép hỏi các câu như "APP có còn tới được DB không?" trước khi chạm vào thiết bị thật.', []),
        mcq('na4-th3', 'TH', 'Khái niệm **Network Invariant (Bất biến mạng)** trong bước Verification dùng để chỉ điều gì?',
            ['Các điều kiện kết nối hoặc bảo mật bắt buộc luôn phải đúng sau mọi thay đổi cấu hình',
             'Các địa chỉ IP công cộng không bao giờ thay đổi do nhà mạng cấp phát cố định',
             'Các cổng vật lý trên thiết bị chuyển mạch không hỗ trợ thay đổi tốc độ truyền',
             'Các dòng chú thích mặc định không thể xóa trong file startup-config của hãng'],
            'Ví dụ Invariant: (1) SOC luôn SSH được tới mọi Router; (2) APP luôn tới được DB trên cổng 5432; (3) DMZ không bao giờ đi thẳng được tới DB.', []),
        mcq('na4-th4', 'TH', 'Trên Cisco IOS, cơ chế nào cho phép thiết bị **tự động khôi phục (Auto-Rollback)** cấu hình cũ nếu kết nối quản trị bị mất sau khi đẩy lệnh mới?',
            ['Configuration Archive kèm lệnh configure terminal revert timer <phút>',
             'Lệnh write memory thực thi ngay lập tức sau mỗi dòng lệnh cấu hình',
             'Lệnh reload in 0 để khởi động lại thiết bị ngay khi vừa gửi lệnh mới',
             'Tắt hoàn toàn cổng quản trị rồi nhờ hệ thống giám sát ping kiểm tra'],
            '`configure terminal revert timer` là "phao cứu sinh" cực kỳ hữu ích: nếu bản vá làm mất SSH khiến script không gửi được lệnh `configure confirm`, Router sẽ tự quay về cấu hình cũ.', []),
        mcq('na4-th5', 'TH', 'Trong bài báo khoa học về mạng doanh nghiệp, **Baseline (Mốc so sánh)** dùng để làm gì?',
            ['Làm chuẩn đối chiếu để chứng minh giải pháp đề xuất tốt hơn cách làm hiện tại',
             'Lưu trữ danh sách mật khẩu mặc định của tất cả các thiết bị mạng trong phòng lab',
             'Định nghĩa băng thông tối thiểu của đường truyền Internet nối vào máy chủ EVE-NG',
             'Đặt tên cho nhánh chính trong kho mã nguồn Git chứa các script tự động hóa'],
            'Không có Baseline (ví dụ: so sánh Thủ công vs. Tự động không kiểm chứng vs. Tự động có Closed-Loop Verification) thì bài báo chỉ giống báo cáo đồ án, rất khó được chấp nhận đăng.', []),
        multi('na4-th6', 'TH', 'Chọn **tất cả** các chỉ số định lượng (Metrics) thuyết phục nên đo trên EVE-NG để đưa vào bảng kết quả bài báo:',
              ['MTTR (thời gian từ lúc phát hiện đến khi cô lập/vá lỗi xong)',
               'Compliance Score trước và sau khi chạy quy trình Auto-Hardening',
               'Tỷ lệ lỗi hồi quy (Regression Rate) trên các dịch vụ lõi doanh nghiệp'],
              ['Số lượng màu sắc sử dụng trên giao diện đồ họa của trình duyệt web',
               'Kích thước ảnh nền của máy tính cá nhân dùng để truy cập vào EVE-NG'],
              'MTTR, Compliance Score và Regression Rate đo trực tiếp 3 trục cốt lõi: Tốc độ – Mức độ an toàn – Độ tin cậy.', []),
        mcq('na4-th7', 'TH', 'Trong đồ thị kết nối mạng (Reachability Graph), khi một ACL mới chặn hoàn toàn lưu lượng giữa nút A và nút B, điều đó tương đương với thao tác nào trên đồ thị?',
            ['Loại bỏ cạnh (A, B) khỏi đồ thị rồi kiểm tra lại đường đi giữa các cặp nút lõi',
             'Thêm một nút mới có bậc bằng 0 vào giữa tập đỉnh của đồ thị hiện tại',
             'Tăng gấp đôi trọng số của tất cả các cạnh không liên quan tới nút A và nút B',
             'Đảo ngược toàn bộ hướng mũi tên trên các cạnh xuất phát từ nút đích B'],
            'Mô hình hóa liên kết bị chặn thành việc xóa cạnh trên đồ thị giúp áp dụng BFS/DFS kiểm tra tức thì xem các cặp dịch vụ lõi có còn đường đi (path) hay không.', []),
        mcq('na4-th8', 'TH', 'Khi thực hiện **Post-Deployment Check** (kiểm tra sau triển khai), vì sao cần kiểm tra cả **Positive Test** và **Negative Test**?',
            ['Positive xác nhận dịch vụ hợp lệ vẫn chạy, Negative xác nhận kẻ tấn công đã bị chặn',
             'Positive kiểm tra vào ban ngày còn Negative chỉ chạy kiểm tra vào ban đêm',
             'Positive dùng cho thiết bị Cisco còn Negative dùng riêng cho thiết bị Juniper',
             'Positive đo tốc độ CPU còn Negative đo dung lượng ổ cứng trống của máy chủ'],
            'Chỉ kiểm tra Positive thì không biết đã chặn được attacker chưa; chỉ kiểm tra Negative thì không biết có lỡ chặn nhầm người dùng thật không.', []),
        inp('na4-th9', 'TH', 'Thuật toán duyệt đồ thị theo chiều rộng (viết tắt 3 chữ cái in hoa) thường dùng để kiểm tra đường đi ngắn nhất / tính thông suốt trên đồ thị không trọng số là gì?',
            E('BFS'), 'BFS',
            'BFS (Breadth-First Search) dùng hàng đợi `deque` kiểm tra tính liên thông (reachability) trong thời gian $O(V + E)$.', ['3 chữ cái viết tắt của Breadth-First Search'], placeholder='BFS'),
        mcq('na4-th10', 'TH', 'Kết luận quan trọng nhất từ bài báo *Cornetto (arXiv:2604.22513)* khi ứng dụng tự động hóa/LLM vào sửa lỗi cấu hình mạng là gì?',
            ['Cần kết hợp vòng lặp kiểm chứng hình thức/tĩnh khép kín để ngăn lỗi hồi quy ở quy mô lớn',
             'Chỉ cần dùng mô hình ngôn ngữ lớn là đủ thay thế hoàn toàn mọi công cụ kiểm thử mạng',
             'Không nên sử dụng môi trường mô phỏng vì không phản ánh được lỗi cấu hình định tuyến',
             'Mọi lỗi cấu hình mạng doanh nghiệp đều có thể sửa bằng một biểu thức chính quy đơn giản'],
            'Cornetto chứng minh rằng tự động sinh cấu hình không có vòng lặp xác minh sẽ tạo ra nhiều lỗi hồi quy — đây là cơ sở trích dẫn rất đắt giá cho phần Related Work của bạn.', []),

        # --- 4 bài VD ---
        pycode('na4-vd1', 'VD', 'Viết hàm `should_rollback(graph, blocked_edges, critical_pairs)` kiểm tra bằng BFS: trả về `True` nếu bản vá (`blocked_edges`) làm mất kết nối của bất kỳ cặp dịch vụ lõi nào trong `critical_pairs`, ngược lại `False`.',
               REACH_STARTER, REACH_TESTS, REACH_SOLUTION,
               'Tạo tập `blocked` chứa cả `(u, v)` và `(v, u)`, viết hàm `reachable(s, t)` bằng BFS bỏ qua các cạnh trong `blocked`, rồi trả về `any(not reachable(s, t) for s, t in critical_pairs)`.',
               ['Đồ thị vô hướng nên cần chặn cả hai chiều (u, v) và (v, u)', 'Dùng collections.deque cho BFS']),
        mcq('na4-vd2', 'VD', 'Trong kịch bản thực nghiệm trên EVE-NG, bạn muốn chứng minh hệ thống Auto-Rollback hoạt động tin cậy. Cách tạo **Fault Injection (tiêm lỗi)** nào hợp lý nhất?',
            ['Cố tình đưa vào một bản vá chứa luật deny chặn cổng DB 5432 và đo thời gian tự khôi phục',
             'Rút dây nguồn vật lý của máy chủ chạy phần mềm ảo hóa EVE-NG trong lúc đang chạy',
             'Xóa toàn bộ mã nguồn Python của bộ điều phối rồi kiểm tra xem hệ thống có tự viết lại không',
             'Chỉ chạy các bản vá hoàn hảo 100% và giả định rằng cơ chế rollback sẽ hoạt động tốt'],
            'Fault Injection có kiểm soát (tiêm bản vá lỗi vào môi trường lab) cho phép đo chính xác thời gian phát hiện lỗi + thời gian rollback thành công.', []),
        mcq('na4-vd3', 'VD', 'Một nhóm nghiên cứu báo cáo hệ thống Mini-SOAR của họ có MTTR = 2.5 giây nhưng **không báo cáo** tỷ lệ False Positive và Regression Rate. Điểm yếu lớn nhất khi gửi bài báo là gì?',
            ['Phản biện sẽ chất vấn độ an toàn: chặn nhanh nhưng có chặn nhầm dịch vụ hợp lệ hay không',
             'Thời gian 2.5 giây là quá chậm so với tốc độ gõ lệnh thủ công của kỹ sư mạng',
             'Bài báo bắt buộc phải sử dụng phần cứng thật trị giá hàng tỷ đồng thay vì EVE-NG',
             'Không thể tính được MTTR nếu hệ thống sử dụng ngôn ngữ lập trình Python'],
            'Trong an ninh mạng doanh nghiệp, tốc độ (MTTR) luôn phải đi kèm độ chính xác (Precision/FPR) và tính sẵn sàng (Zero-Regression).', []),
        codebug('na4-vd4', 'VD', 'Đoạn code đẩy cấu hình kèm rollback có 1 lỗi logic nghiêm trọng khiến rollback không bao giờ chạy khi Netmiko gặp lỗi kết nối. Hãy chỉ ra dòng lỗi.',
                'python',
                'def safe_deploy(conn, cmds, backup_cmd):\n    conn.send_config_set(cmds)\n    if not verify_core_services():\n        conn.send_config_set([backup_cmd])\n        return False\n    return True',
                [2], [3, 4],
                'Dòng 2 không bọc trong `try/except` và không kích hoạt `revert timer` trên thiết bị trước khi đẩy `cmds`. Nếu `cmds` làm đứt SSH ngay lập tức, hàm sẽ ném exception ở dòng 2 hoặc không thể gửi `backup_cmd` ở dòng 4!',
                'Luôn kích hoạt cơ chế rollback phía thiết bị (ví dụ `configure terminal revert timer 1`) trước khi đẩy lệnh, rồi chỉ `configure confirm` sau khi `verify_core_services()` trả về True.',
                ['Nếu cmds làm mất kết nối SSH ngay lập tức thì dòng 4 có gửi được không?']),

        # --- 2 bài VDC ---
        short('na4-vdc1', 'VDC', 'Hãy phác thảo cấu trúc **Bảng kết quả thực nghiệm (Evaluation Table)** cho bài báo của bạn khi so sánh 3 phương pháp: (1) Thủ công, (2) Netmiko Script thuần, và (3) Hệ thống đề xuất (SOAR/Hardening + Conflict-Aware Verification).',
              'Bảng gồm 3 hàng (3 phương pháp) và 5 cột chỉ số đo trên cùng topology EVE-NG (ví dụ 15 thiết bị, 5 kịch bản tấn công/lỗi cấu hình):\n- **Cột 1 – MTTR (giây):** Thủ công (~600s) vs. Netmiko thuần (~3.0s) vs. Đề xuất (~3.4s — đánh đổi +0.4s để đổi lấy an toàn).\n- **Cột 2 – Compliance Score (%):** Trước (~45%) → Sau (100%).\n- **Cột 3 – Conflict/Lockout Detected (%):** Netmiko thuần (0%) vs. Đề xuất (100%).\n- **Cột 4 – Service Regression Rate (%):** Netmiko thuần (20–40% khi tiêm lỗi) vs. Đề xuất (0%).\n- **Cột 5 – Auto-Rollback Time (giây):** Đề xuất (< 5s).',
              'Nhìn vào bảng này, người đọc và phản biện thấy ngay giá trị khoa học: chỉ tốn thêm ~0.4 giây overhead kiểm chứng nhưng giảm tỷ lệ sự cố hồi quy về 0%.', []),
        short('na4-vdc2', 'VDC', 'Liên hệ Lab `auto-04` và dự án `Net-auto`: Hãy đề xuất lộ trình tích hợp 4 module Python bạn vừa rèn luyện (M7.1 → M7.4) vào dự án EVE-NG cũ để hoàn thiện bản demo cho giảng viên.',
              '1) **Tầng thu thập (M7.1):** Gắn container Suricata vào cổng SPAN trên EVE-NG, chạy script parse `eve.json` + sliding window.\n2) **Tầng kiểm toán (M7.3):** Chạy định kỳ `audit_cisco_cis()` thu thập `running-config` từ các Router/Switch trong EVE-NG và xuất báo cáo điểm tuân thủ.\n3) **Tầng kiểm chứng (M7.2 + M7.4):** Trước khi đẩy ACL chặn hoặc bản vá CIS, chạy `check_acl_conflict()` và `should_rollback()` (hoặc Batfish).\n4) **Tầng thực thi:** Dùng `ThreadPoolExecutor` + Netmiko đẩy lệnh kèm `revert timer`, xác minh Post-Check và ghi log MTTR.',
              'Hoàn thành 4 bước này là bạn đã có trọn vẹn một hệ thống nghiên cứu hoàn chỉnh, có mã nguồn, có testbed EVE-NG và có số liệu thực nghiệm để viết bài báo.', []),
    ]),
], summary='Chặng 7.4 hoàn thiện tư duy nghiên cứu: Closed-Loop Verification, Batfish/BFS, Auto-Rollback và thiết kế bảng đánh giá thực nghiệm chuẩn bài báo khoa học.')

MODULES = [M7_1, M7_2, M7_3, M7_4]
