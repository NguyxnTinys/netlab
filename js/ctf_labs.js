/* NETLAB – Docker Labs (lý thuyết -> khai thác thực tế)
 * Theory lives here; the exploit targets run locally via the lab agent (./lab agent).
 * No solution steps appear in the running lab – only in the "Phương pháp" checklist below.
 */
(function () {
  'use strict';
  var AGENT_URLS = ['http://127.0.0.1:7070', 'http://127.0.0.1:7000'];
  var AGENT = AGENT_URLS[0];
  var REPO = 'labs'; // thư mục chứa ./lab trong repo

  // ---- helpers -----------------------------------------------------------
  function h(tag, attrs, html) {
    var e = document.createElement(tag);
    if (attrs) for (var k in attrs) { if (k === 'class') e.className = attrs[k]; else e.setAttribute(k, attrs[k]); }
    if (html != null) e.innerHTML = html;
    return e;
  }
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function email() {
    try { var u = window.authManager && window.authManager.getCurrentUser && window.authManager.getCurrentUser(); return (u && u.email) || ''; }
    catch (e) { return ''; }
  }
  function j(method, path, body) {
    // gắn email đăng nhập để agent kiểm tra quyền
    if (method === 'POST') { body = body || {}; body.email = email(); }
    return fetch(AGENT + path, {
      method: method, headers: body ? { 'Content-Type': 'application/json' } : undefined,
      body: body ? JSON.stringify(body) : undefined,
    }).then(function (r) { return r.json().then(function (d) { d._status = r.status; return d; }); });
  }

  // ---- lab theory data ---------------------------------------------------
  // steps: plain (nói nôm na), why (vì sao có lỗ hổng), example (ví dụ hệ khác),
  // recognize/understand (câu hỏi), method (checklist = nơi DUY NHẤT có gợi ý), defense.
  var TRACKS = [
    { id: 'intro', title: 'Chặng 0 · Tư duy khai thác', icon: '🧭',
      desc: 'Làm quen cách một hệ thống lộ thông tin và cách đọc một máy chủ Linux.' },
    { id: 'net', title: 'Chặng Nền Tảng · Network Security (Fresher/Intern)', icon: '🛡️',
      desc: 'Bốn bài thực hành ngày đầu đi làm: rà soát cổng mở, đọc access.log, phân tích pcap bằng tshark và hardening iptables.' },
    { id: 'web', title: 'Chặng 1 · Web (OWASP Top 10)', icon: '🕸️',
      desc: 'Tám lỗ hổng web phổ biến nhất, mỗi bài một ứng dụng thật thu nhỏ.' },
    { id: 'auto', title: 'Chặng 2 · NetSec Automation (SOAR, Conflict-Aware ACL & CIS Hardening)', icon: '🤖',
      desc: 'Bốn bài lab Docker rèn tư duy tự động hóa an ninh mạng doanh nghiệp: Mini-SOAR, chống xung đột ACL, kiểm toán CIS và Auto-Rollback.' },
  ];

  var LABS = [
    { id: 'auto-01', track: 'auto', title: 'Mini-SOAR: Suricata eve.json → Auto-Block Webhook',
      std: 'NIST SP 800-61 · MITRE T1046/T1110', port: 8201,
      scenario: 'Cảm biến Suricata xuất log eve.json chứa cả cảnh báo tấn công thật lẫn IP giả mạo Gateway. Mục tiêu: viết script lọc đúng IP tấn công (severity <= 2, count >= 3), tránh Allowlist và gửi POST /mitigate để lấy flag.',
      plain: 'Giống hệ thống báo cháy tự động phun nước: phải phân biệt được cháy thật với khói bếp để không phun nhầm vào phòng máy chủ lõi.',
      why: 'Nếu SOAR chặn mù quáng mọi IP trong log mà không có Allowlist và ngưỡng lọc, kẻ tấn công chỉ cần spoof IP Gateway để gây Self-DoS.',
      example: 'Một script chặn tự động chặn nhầm IP của Load Balancer khiến toàn bộ website doanh nghiệp ngưng hoạt động.',
      recognize: [{ q: 'Trong Suricata eve.json, giá trị alert.severity nào nghiêm trọng nhất?', a: ['1 (High/Critical)', '3 (Low)'], correct: 0 }],
      understand: [{ q: 'Tại sao bắt buộc phải đối chiếu Allowlist trước khi gọi Netmiko chặn IP?', a: ['Tránh chặn nhầm Gateway/DNS/Mgmt gây Self-DoS', 'Để tăng kích thước file log'], correct: 0 }],
      method: ['Gọi GET http://127.0.0.1:8201/eve.json để đọc danh sách sự kiện và allowlist.',
        'Lọc các bản ghi có event_type=="alert", alert.severity <= 2, đếm số lần xuất hiện >= 3 và loại bỏ IP thuộc allowlist.',
        'Gửi POST http://127.0.0.1:8201/mitigate với body JSON {"block_ips": ["..."]} để nhận flag.'],
      defense: ['Luôn duy trì Protected Allowlist (Gateway, DNS, Management Subnet).', 'Kết hợp ngưỡng cửa sổ trượt và TTL tự gỡ rule.'] },

    { id: 'auto-02', track: 'auto', title: 'Conflict-Aware ACL Guard (Shadowing & Lockout)',
      std: 'Al-Shaer Policy Anomalies · BCP 38', port: 8202,
      scenario: 'Router đang có ACL gồm Management Permit (seq 10) và Staff VLAN Permit (seq 20). Mục tiêu: chọn đúng sequence number để chặn 10.0.0.55/32 mà không bị Shadowing cũng không gây Management Lockout.',
      plain: 'ACL duyệt từ trên xuống (First-match). Đặt luật chặn sau luật cho phép rộng hơn thì luật chặn vô tác dụng; đặt trước luật quản trị thì dễ tự khóa mình.',
      why: 'Đẩy lệnh deny không kèm sequence number khiến Cisco IOS nối vào cuối ACL, bị dòng permit phía trên che khuất hoàn toàn.',
      example: 'Chèn "deny ip host 10.0.0.55 any" vào cuối ACL đã có "100 permit ip any any" → tấn công vẫn đi qua bình thường.',
      recognize: [{ q: 'Luật permit 10.0.0.0/24 đứng trước luật deny 10.0.0.55/32 gây xung đột gì?', a: ['Shadowing (Che khuất)', 'Redundancy (Dư thừa)'], correct: 0 }],
      understand: [{ q: 'Khoảng sequence hợp lệ nằm giữa seq 10 (Mgmt) và seq 20 (Staff VLAN) là?', a: ['Từ 11 đến 19 (ví dụ 15)', 'Lớn hơn 100'], correct: 0 }],
      method: ['Gọi GET http://127.0.0.1:8202/acl để xem tập luật hiện tại và IP tấn công.',
        'Xác định vị trí seq_mgmt (10) và seq_shadow (20) để chọn new_seq nằm chính giữa.',
        'Gửi POST http://127.0.0.1:8202/apply với {"seq": 15, "action": "deny", "src": "10.0.0.55/32"} để lấy flag.'],
      defense: ['Chạy thuật toán Auto-Sequence Insertion + Conflict-Aware Pre-check trước khi đẩy Netmiko.', 'Luôn ghim rule Management Permit ở sequence thấp nhất.'] },

    { id: 'auto-03', track: 'auto', title: 'CIS Config Auditor & Auto-Hardening',
      std: 'CIS Cisco IOS Benchmark · Config Drift', port: 8203,
      scenario: 'Switch lõi đang chạy cấu hình thiếu an toàn (bật HTTP, bật Telnet, thiếu SSHv2 và password encryption). Mục tiêu: kiểm toán config và gửi tập lệnh hardening chuẩn CIS để đạt 100 điểm và nhận flag.',
      plain: 'Giống kiểm tra an toàn định kỳ theo checklist: khóa mọi cửa sổ không mã hóa (Telnet/HTTP) và bật ổ khóa chuẩn (SSHv2).',
      why: 'Configuration Drift do chỉnh sửa nóng thủ công thường để sót Telnet/HTTP mở toang cho nghe lén mật khẩu nội bộ.',
      example: 'Một kỹ sư bật tạm Telnet để debug rồi quên tắt, dẫn đến lộ mật khẩu admin toàn mạng.',
      recognize: [{ q: 'Lệnh nào tắt máy chủ HTTP quản trị không mã hóa trên Cisco IOS?', a: ['no ip http server', 'ip http enable'], correct: 0 }],
      understand: [{ q: 'Để đạt đủ 4 tiêu chí CIS cơ bản, cần kết hợp nhóm lệnh nào?', a: ['no ip http server, ip ssh version 2, service password-encryption, transport input ssh', 'Chỉ cần đổi hostname của thiết bị'], correct: 0 }],
      method: ['Gọi GET http://127.0.0.1:8203/config để đọc running-config hiện tại.',
        'Đối chiếu với 4 tiêu chí CIS: NO_HTTP, SSH_V2, SERVICE_PWD_ENC, SSH_ONLY.',
        'Gửi POST http://127.0.0.1:8203/harden với {"commands": [...]} chứa đủ 4 lệnh khắc phục để nhận flag.'],
      defense: ['Tự động kiểm toán định kỳ bằng Netmiko + Policy-as-Code.', 'Tạo khóa RSA và xác nhận SSH hoạt động trước khi tắt Telnet.'] },

    { id: 'auto-04', track: 'auto', title: 'Closed-Loop Verification & Auto-Rollback',
      std: 'Batfish Invariants · Zero-Regression', port: 8204,
      scenario: 'Một bản vá ACL vừa đẩy xuống vô tình làm đứt kết nối dịch vụ lõi APP → DB. Mục tiêu: kiểm tra endpoint /health phát hiện lỗi hồi quy và kích hoạt /rollback để khôi phục dịch vụ và lấy flag.',
      plain: 'Luôn kiểm tra sức khỏe dịch vụ lõi ngay sau khi đẩy cấu hình; thấy đứt kết nối là tự động bấm nút quay ngược (Rollback) ngay lập tức.',
      why: 'Thiếu Post-Deployment Check và Auto-Rollback khiến một lỗi nhỏ trong script tự động hóa trở thành sự cố sập toàn hệ thống.',
      example: 'Bản vá hardening chặn nhầm cổng 5432 giữa Web App và Database; cơ chế Closed-Loop phát hiện sau 2 giây và tự khôi phục.',
      recognize: [{ q: 'Hiện tượng bản vá bảo mật làm hỏng dịch vụ hợp lệ gọi là gì?', a: ['Configuration Regression (Lỗi hồi quy)', 'Port Mirroring'], correct: 0 }],
      understand: [{ q: 'Cơ chế nào của Cisco IOS tự quay về cấu hình cũ nếu mất kết nối quản trị?', a: ['configure terminal revert timer', 'write memory'], correct: 0 }],
      method: ['Gọi GET http://127.0.0.1:8204/health để phát hiện trạng thái DOWN của luồng APP → DB.',
        'Gửi POST http://127.0.0.1:8204/rollback với {"confirm": true} để kích hoạt khôi phục tự động và nhận flag.'],
      defense: ['Kiểm chứng tĩnh bằng Batfish/Reachability Graph trước khi đẩy.', 'Luôn bật revert timer và kiểm tra Positive + Negative Test sau khi đẩy.'] },

    { id: 'net-00a', track: 'net', title: 'Rà soát cổng mở & dịch vụ bind sai 0.0.0.0',
      std: 'CIS Control 12 · Attack Surface', port: 2210,
      scenario: 'Một máy chủ nội bộ vừa được triển khai. Mục tiêu: phát hiện dịch vụ đang mở nhầm ra mọi interface (0.0.0.0) và lấy flag từ endpoint nội bộ.',
      plain: 'Dịch vụ chỉ dùng nội bộ (như Redis, admin API) nếu bind 0.0.0.0 sẽ lộ ra toàn mạng thay vì chỉ nghe trên 127.0.0.1.',
      why: 'Nhiều framework mặc định lắng nghe 0.0.0.0 khi dev, nếu quên đổi cấu hình khi lên server sẽ mở toang bề mặt tấn công.',
      example: 'Giống như đặt két sắt ngay ngoài hành lang chung thay vì trong phòng riêng.',
      recognize: [{ q: 'Địa chỉ nào cho biết dịch vụ đang nghe trên mọi card mạng?', a: ['0.0.0.0', '127.0.0.1'], correct: 0 }],
      understand: [{ q: 'Lệnh nào liệt kê nhanh các cổng TCP/UDP đang LISTEN kèm tiến trình?', a: ['ss -tulnp', 'ping -c 4'], correct: 0 }],
      method: ['Đăng nhập SSH vào máy chủ để kiểm tra các socket mạng đang lắng nghe.',
        'Quan sát cột Local Address: phân biệt dịch vụ chỉ nghe trên loopback (127.0.0.1) với dịch vụ mở trên mọi interface (0.0.0.0).',
        'Kiểm tra tiến trình đang giữ cổng lộ ra ngoài và thử gửi yêu cầu HTTP tới các đường dẫn thông thường của dịch vụ đó để tìm flag.'],
      defense: ['Chỉ bind dịch vụ nội bộ vào 127.0.0.1 hoặc interface quản trị.', 'Đóng các cổng không dùng bằng firewall.'] },

    { id: 'net-00b', track: 'net', title: 'Đọc access.log tìm IP dò quét & lỗi 404/403',
      std: 'Log Analysis · NIST SP 800-61', port: 2211,
      scenario: 'Web server ghi nhận nhiều lỗi 404/403 bất thường. Mục tiêu: dùng công cụ dòng lệnh khoanh vùng IP dò quét trong /var/log/nginx/access.log.',
      plain: 'Công cụ quét thư mục (gobuster, dirb) tạo hàng trăm request 404/403 liên tục từ cùng một IP trong thời gian ngắn.',
      why: 'Phân tích log dòng lệnh giúp SOC phát hiện nhanh kẻ tấn công mà không cần chờ SIEM.',
      example: 'Như xem camera sảnh thấy một người gõ thử hàng trăm phòng liên tiếp.',
      recognize: [{ q: 'Status code nào thường tăng vọt khi bị dò đường dẫn ẩn?', a: ['404 / 403', '200'], correct: 0 }],
      understand: [{ q: 'Chuỗi lệnh nào đếm Top IP gửi nhiều request nhất?', a: ["awk '{print $1}' access.log | sort | uniq -c | sort -nr | head", 'cat access.log | wc -l'], correct: 0 }],
      method: ['Truy cập thư mục log web (/var/log/nginx/) và thống kê tần suất request theo từng IP nguồn.',
        'Lọc riêng các dòng log của IP có lưu lượng bất thường để xem nhóm mã trạng thái (404/403 vs 200) và đường dẫn nhạy cảm mà IP đó đã chạm tới.',
        'Khi đã khoanh vùng được IP tấn công, kiểm tra các công cụ hỗ trợ trong /usr/local/bin/ để đối chiếu và nhận flag.'],
      defense: ['Giới hạn tốc độ (rate limit) tại Nginx/WAF.', 'Tự động chặn IP quét 404/403 liên tục bằng Fail2ban.'] },

    { id: 'net-00c', track: 'net', title: 'Phân tích .pcap cơ bản bằng tshark',
      std: 'PCAP Analysis · SANS SEC503', port: 2212,
      scenario: 'Bạn nhận được file /opt/captures/office.pcap từ sensor mạng. Mục tiêu: tìm domain C2 lạ và trích xuất thông tin đăng nhập HTTP cleartext.',
      plain: 'Giao thức HTTP không mã hóa (cleartext) để lộ nguyên văn dữ liệu form POST trên đường truyền.',
      why: 'tshark cho phép lọc nhanh DNS và HTTP ngay trên terminal mà không cần mở giao diện Wireshark.',
      example: 'Như đọc bưu thiếp không bỏ phong bì — ai cầm qua tay cũng đọc được nội dung.',
      recognize: [{ q: 'Bộ lọc tshark nào hiển thị các gói truy vấn DNS?', a: ['-Y "dns.qry.name"', '-Y "arp"'], correct: 0 }],
      understand: [{ q: 'Vì sao dữ liệu đăng nhập HTTP POST đọc được trực tiếp trong PCAP?', a: ['Vì HTTP không mã hóa payload như HTTPS/TLS', 'Vì TCP tự giải mã mọi gói'], correct: 0 }],
      method: ['Tìm file bắt gói .pcap trong /opt/captures/ và dùng tshark kiểm tra tổng quan các giao thức có trong phiên.',
        'Tách riêng các truy vấn DNS để phát hiện tên miền bất thường (nghi ngờ C2/beaconing).',
        'Lọc các gói HTTP gửi dữ liệu (POST) dạng rõ để đọc nội dung form đăng nhập chứa flag.'],
      defense: ['Ép sử dụng HTTPS (TLS 1.2/1.3) cho toàn bộ dịch vụ nội bộ và bên ngoài.', 'Giám sát DNS query bất thường qua DNS Resolver nội bộ.'] },

    { id: 'net-00d', track: 'net', title: 'Hardening Firewall cơ bản với iptables',
      std: 'CIS Control 12 · Firewall Hardening', port: 2213,
      scenario: 'Máy chủ đang mở cổng thử nghiệm 8080 và chưa chặn IP tấn công 203.0.113.50. Mục tiêu: cấu hình iptables chặn đúng mục tiêu mà không tự khóa SSH.',
      plain: 'Firewall lọc lưu lượng vào/ra theo quy tắc (rule). Thứ tự rule rất quan trọng để không tự cắt kết nối quản trị của chính mình.',
      why: 'Hardening firewall là bước đầu tiên để giảm bề mặt tấn công trên mọi máy chủ Linux.',
      example: 'Như đặt bảo vệ ở cổng: chặn đúng người gây rối và khóa cửa phụ 8080, nhưng vẫn giữ lối vào chính.',
      recognize: [{ q: 'Lệnh nào xem toàn bộ rule iptables hiện tại dạng số?', a: ['sudo iptables -L -n -v', 'sudo iptables -F'], correct: 0 }],
      understand: [{ q: 'Hành động nào chặn gói tin đến từ 203.0.113.50?', a: ['sudo iptables -A INPUT -s 203.0.113.50 -j DROP', 'sudo iptables -A INPUT -s 203.0.113.50 -j ACCEPT'], correct: 0 }],
      method: ['Kiểm tra bảng rule tường lửa hiện tại trước khi thêm bất kỳ quy tắc mới nào để tránh tự ngắt kết nối SSH.',
        'Xác định cổng dịch vụ thử nghiệm cần chặn từ bên ngoài và IP nguồn đang tấn công từ đề bài.',
        'Thêm rule chặn phù hợp rồi chạy công cụ kiểm tra trong /usr/local/bin/ để xác nhận cấu hình đạt chuẩn và nhận flag.'],
      defense: ['Áp dụng nguyên tắc Default Deny, chỉ mở đúng cổng cần thiết.', 'Luôn giữ rule cho phép ESTABLISHED,RELATED và SSH trước khi chặn.'] },

    { id: 'net-01b', track: 'vcs_wbs', title: 'WBS I.1 – PCAP Forensics: Port Scan, DNS Tunneling & Internal Pivot',
      std: 'WBS I.1 · MITRE T1046 · T1071.004', port: 2217,
      scenario: 'Sensor VinaCloud ghi nhận hoạt động quét cổng và truy vấn DNS bất thường tại /opt/captures/corp-dns.pcap. Hãy đọc /var/mail/intern, phân biệt kỹ thuật quét cổng, ghép mảnh DNS Tunneling và truy vết dịch vụ nội bộ.',
      plain: 'Kẻ tấn công hay dùng TCP SYN Scan (Half-open: gửi RST ngay khi nhận SYN,ACK) để dò cổng mở và giấu dữ liệu vào subdomain dài của truy vấn DNS (DNS Tunneling).',
      why: 'Thành thạo tshark phân tích cờ TCP, nhận diện NXDOMAIN/entropy cao và viết script ghép mảnh giải mã (Hex/XOR/AES) là kỹ năng cốt lõi của WBS I.1.',
      example: 'Như kẻ trộm gõ nhẹ từng cửa để xem cửa nào mở rồi gửi mảnh giấy mã hóa qua đường bưu điện từng dòng nhỏ.',
      recognize: [{ q: 'Trong PCAP, dấu hiệu nào phân biệt TCP SYN Scan (-sS) với TCP Connect Scan (-sT)?', a: ['Nhận SYN,ACK xong lập tức gửi RST thay vì ACK', 'Hoàn tất đủ bắt tay 3 bước rồi gửi HTTP GET'], correct: 0 }],
      understand: [{ q: 'Dấu hiệu điển hình của DNS Tunneling trong Wireshark/tshark là gì?', a: ['Subdomain rất dài, entropy cao (hex/base32) gửi lặp về 1 tên miền lạ', 'Một truy vấn A bình thường tới google.com'], correct: 0 }],
      method: ['SSH vào máy chủ, đọc thư tại /var/mail/intern và kiểm tra /opt/captures/corp-dns.pcap (cùng /var/log/dns-resolver.log ở mức hard).',
        'Phân loại kỹ thuật quét cổng độc hại, xác định IP máy quét và cổng đích mở thật.',
        'Lọc và sắp xếp các mảnh subdomain DNS Tunneling, giải mã lấy thông tin xác thực gọi dịch vụ nội bộ (medium/hard) rồi nộp báo cáo qua dns-forensics.'],
      defense: ['Chặn máy trạm gửi UDP/TCP 53 trực tiếp ra Internet; ép đi qua DNS Resolver nội bộ kèm lọc RPZ.', 'Giám sát mật độ NXDOMAIN và tỷ lệ SYN không kèm ACK trên cảm biến IDS.'] },

    { id: 'net-01c', track: 'vcs_wbs', title: 'WBS I.1 – L2 LAN Security (ARP/DHCP MITM) & Routing LPM/OSPF',
      std: 'WBS I.1 · MITRE T1557.002 · OSPF/LPM', port: 2218,
      scenario: 'Mạng văn phòng AlphaNet bị chập chờn, nghi có MITM tầng 2 cùng sự cố định tuyến sang nhánh 10.30.20.0/24 và OSPF. Hãy đọc /var/mail/intern, phân tích PCAP LAN và dump Router/Switch.',
      plain: 'Tấn công ARP Spoofing làm 2 IP khác nhau (gồm cả Gateway) trỏ chung một MAC, còn Rogue DHCP phát Offer giả để chiếm quyền định tuyến. Ở tầng 3, Router luôn chọn Longest Prefix Match trước Administrative Distance.',
      why: 'Kết nối trọn vẹn lý thuyết L2 (ARP/DHCP Snooping/DAI) với L3 (LPM, AD, Floating Static, OSPF Neighbor) trong cùng một tình huống điều tra 2 pha có khóa.',
      example: 'Như hai người cùng mạo danh lễ tân chỉ đường sai cho khách trong khi bản đồ lối đi giữa các tầng cũng bị cắm nhầm biển.',
      recognize: [{ q: 'Trong mạng LAN, thấy IP Gateway và IP máy lạ có cùng địa chỉ MAC là dấu hiệu gì?', a: ['ARP Spoofing / Cache Poisoning (MITM)', 'TCP SYN Flood tầng 4'], correct: 0 }],
      understand: [{ q: 'Router có Static 10.30.0.0/16 (AD 1) và OSPF 10.30.20.0/24 (AD 110) tới 10.30.20.5. Tuyến nào được chọn?', a: ['OSPF 10.30.20.0/24 vì Longest Prefix Match xét trước AD', 'Static 10.30.0.0/16 vì AD nhỏ hơn'], correct: 0 }],
      method: ['SSH vào máy chủ, đọc /var/mail/intern, kiểm tra /opt/captures/lan-segment.pcap và /opt/netdumps/.',
        'Pha 1: Tìm attacker MAC, IP Gateway bị giả mạo, IP nạn nhân (và Rogue DHCP ở medium/hard), nộp qua lan-audit phase1 để nhận NET_TOKEN.',
        'Pha 2: Xác định tuyến LPM/AD, cổng DHCP Snooping trust (và giải mã ospf-debug.enc ở hard) rồi nộp lan-audit phase2 --token <NET_TOKEN>.'],
      defense: ['Bật DHCP Snooping (chỉ trust cổng uplink nối DHCP thật) kết hợp Dynamic ARP Inspection (DAI).', 'Đồng bộ Area ID, Subnet và Hello/Dead Timer hai đầu OSPF.'] },

    { id: 'net-01a', track: 'vcs_wbs', title: 'WBS I.2 – Điều tra sự cố DDoS Layer 4 & Smokescreen PCAP',
      std: 'WBS I.2 · MITRE T1498 · NIST SP 800-61', port: 2214,
      scenario: 'Hệ thống biên VietCart (10.10.20.10) bị nghẽn đột ngột lúc 02:14. Hãy đọc hộp thư ca trực (/var/mail/intern), phân tích PCAP và ghép chéo log web/IDS để nhận diện dạng DDoS L4 lẫn kẻ xâm nhập ẩn đằng sau.',
      plain: 'Ngoài đời thực, DDoS Layer 4 thường đi kèm chiến thuật bình phong (Smokescreen): tạo bão lưu lượng gây nhiễu cho SOC trong khi một IP khác âm thầm trích xuất dữ liệu.',
      why: 'Biết dùng tshark lọc bỏ luồng flood giúp bạn nhìn ra hành vi xâm nhập thật sự, đồng thời ghép chéo PCAP → access.log → Suricata eve.json → giải mã bằng chứng.',
      example: 'Giống như kẻ gian cho người bấm chuông báo cháy giả để thu hút bảo vệ ra cửa chính, còn đồng phạm lẻn vào phòng hồ sơ ở cửa sau.',
      recognize: [{ q: 'Tỷ lệ gói SYN cực cao nhưng không có ACK hoàn tất báo hiệu điều gì?', a: ['SYN Flood (DDoS Layer 4)', 'Truy vấn DNS bình thường'], correct: 0 }],
      understand: [{ q: 'Trong tshark, bộ lọc nào giúp loại bỏ lưu lượng từ một IP flood để tìm lưu lượng ẩn?', a: ['!(ip.src == <IP_flood>)', 'tcp.port == 22'], correct: 0 }],
      method: ['SSH vào máy chủ, đọc thư bàn giao tại /var/mail/intern và kiểm tra file PCAP trong /opt/captures/.',
        'Phân loại tấn công DDoS L4 theo bậc độ khó (SYN Flood / UDP Flood / DNS Amplification) và xác định IP nguồn flood cùng IP nạn nhân.',
        'Lọc bỏ lưu lượng DDoS để tìm kẻ xâm nhập âm thầm trong PCAP, đối chiếu /var/log/nginx/ và /var/log/suricata/, giải mã gói cách ly (nếu có) và nộp đủ bằng chứng qua soc-case.'],
      defense: ['Bật tcp_syncookies, rate-limit SYN ở biên và giám sát cả lưu lượng ngoài flood.', 'Áp dụng BCP38/uRPF, tắt Open Resolver và cô lập dịch vụ nội bộ.'] },

    { id: 'net-01d', track: 'vcs_wbs', title: 'WBS I.2 – Phòng thủ DDoS Layer 4 thực tế (sysctl & iptables Rate-Limit)',
      std: 'WBS I.2 · CIS Control 12 · BCP38', port: 2219,
      scenario: 'Máy chủ ShieldNet (:80) đang hứng lưu lượng DDoS L4 trộn lẫn khách hàng hợp lệ. Hãy phân tích PCAP khoanh vùng botnet, bật hardening kernel (sysctl) và viết rule iptables chống flood không gây lockout.',
      plain: 'Phòng thủ thực tế phải đạt cả hai vế: chặn đúng IP tấn công & giới hạn tốc độ SYN/ICMP (Negative Test), đồng thời không chặn nhầm khách hàng thật, DNS nội bộ hay tự khóa SSH (Positive & Anti-Lockout Test).',
      why: 'Thực hành trực tiếp trên iptables và /etc/sysctl.d/99-ddos.conf giúp hiểu sâu cơ chế tcp_syncookies, rp_filter (uRPF) và thứ tự luật tường lửa.',
      example: 'Như lắp cửa xoay giới hạn tốc độ khách vào siêu thị và chặn đúng nhóm gây rối, nhưng vẫn mở lối cho nhân viên và xe giao hàng hợp lệ.',
      recognize: [{ q: 'Tham số kernel Linux nào chống tràn hàng đợi SYN backlog?', a: ['net.ipv4.tcp_syncookies = 1', 'net.ipv4.ip_forward = 1'], correct: 0 }],
      understand: [{ q: 'Khi lọc PCAP tìm botnet SYN Flood, cách phân biệt IP khách hàng hợp lệ là gì?', a: ['IP hợp lệ hoàn tất bắt tay 3 bước (SYN → SYN,ACK → ACK), còn botnet chỉ gửi SYN', 'IP hợp lệ chỉ dùng cổng UDP ngẫu nhiên'], correct: 0 }],
      method: ['SSH vào máy chủ, đọc /var/mail/intern và phân tích /opt/captures/live-flood.pcap để tách IP tấn công khỏi IP đối tác hợp lệ.',
        'Pha 1: Nộp danh sách IP tấn công qua ddos-defend triage để nhận MITIGATION_TOKEN.',
        'Pha 2: Cấu hình /etc/sysctl.d/99-ddos.conf và luật iptables INPUT (giữ ESTABLISHED,RELATED + SSH 22, chặn botnet, thêm rate-limit) rồi chạy ddos-defend verify --token <TOKEN>.'],
      defense: ['Bật tcp_syncookies = 1, tăng tcp_max_syn_backlog và bật rp_filter = 1 (uRPF).', 'Luôn giữ rule ESTABLISHED,RELATED và SSH trước khi áp đặt chặn hay rate-limit.'] },

    { id: 'net-01e', track: 'vcs_wbs', title: 'WBS I.2 – Phân tích Log tấn công OWASP & Tuning WAF (Chống False Positive)',
      std: 'WBS I.2 · OWASP Top 10 · ModSecurity CRS', port: 2220,
      scenario: 'WAF của VietShop đang để DetectionOnly trước nhiều tấn công OWASP (SQLi, LFI, XSS, IDOR, SSRF) nhưng lại chặn nhầm bình luận hợp lệ của khách hàng. Hãy phân tích log và tuning /etc/waf/policy.json.',
      plain: 'Khi gặp False Positive ở WAF, kỹ sư AppSec không bao giờ tắt cả rule trên toàn website — phải viết exclusion hẹp nhất có thể theo đúng bộ ba (rule_id × URI × tham số).',
      why: 'Nắm cách nhận diện nhanh 5 nhóm OWASP trong log web/WAF (kể cả log xoay vòng .gz) và quy chuẩn vận hành tuning WAF an toàn.',
      example: 'Như chỉnh máy soi an ninh bớt nhạy riêng cho chai sữa trẻ em ở cổng gia đình, thay vì tắt máy soi ở toàn bộ sân bay.',
      recognize: [{ q: 'Khi rule WAF 942100 chặn nhầm tham số comment_body tại /api/comments, cách tuning đúng là gì?', a: ['Chỉ loại trừ đúng tham số comment_body tại /api/comments khỏi rule 942100', 'Tắt hoàn toàn rule 942100 trên toàn website'], correct: 0 }],
      understand: [{ q: 'Request GET /api/invoices/1001..1025 từ user_id=1042 đều trả 200 OK là dấu hiệu lỗ hổng nào?', a: ['IDOR / BOLA (thiếu kiểm tra quyền sở hữu đối tượng)', 'ARP Spoofing tầng 2'], correct: 0 }],
      method: ['SSH vào máy chủ, đọc /var/mail/intern và phân tích /var/log/waf/access.log cùng audit.jsonl (hoặc .jsonl.gz ở mức hard).',
        'Pha 1: Phân loại IP tấn công theo từng nhóm OWASP và xác định bộ ba (rule_id, URI, param) bị False Positive qua waf-ops triage để lấy TUNE_TOKEN.',
        'Pha 2: Chỉnh /etc/waf/policy.json (bật waf_mode: On, chặn IP tấn công, giữ nguyên toàn bộ enforced_rules, thêm exclusion hẹp) rồi chạy waf-ops verify --token <TOKEN>.'],
      defense: ['Luôn bật chế độ Blocking (On) cho các rule OWASP trọng yếu và kiểm soát False Positive bằng exclusion hẹp.', 'Không chặn nhầm IP người dùng thật bị dính False Positive.'] },

    { id: 'net-02c', track: 'vcs_wbs', title: 'WBS II.1 – Linux Server Hardening, Socket 0.0.0.0, SSH & SUID Audit',
      std: 'WBS II.1 · CIS Ubuntu Benchmark · Least Privilege', port: 2221,
      scenario: 'Máy chủ CloudPay-DB01 vừa bàn giao còn tồn tại dịch vụ nội bộ bind 0.0.0.0, cấu hình SSH lỏng, tệp khóa sai quyền và binary SUID bất thường. Hãy đọc /var/mail/intern, rà soát và hardening thực tế.',
      plain: 'Hardening máy chủ Linux bắt đầu từ 4 điểm cốt lõi: giới hạn dịch vụ nội bộ về 127.0.0.1, tắt PermitRootLogin/X11Forwarding trên SSH, đặt chmod 600 cho tệp bí mật/SSH key và rà soát bit SUID (find -perm -4000).',
      why: 'Hệ thống kiểm tra trực tiếp trạng thái socket sống bằng ss -tln, quyền tệp thực tế (stat), cú pháp sshd -t và bit SUID sau khi bạn reload dịch vụ.',
      example: 'Như kiểm tra toàn bộ cửa sổ, khóa phòng kỹ thuật và thu hồi thẻ ra vào cấp sai quyền trước khi đưa tòa nhà vào vận hành.',
      recognize: [{ q: 'Trên Linux, quyền tệp -rwsr-xr-x thuộc root mang ý nghĩa bảo mật gì?', a: ['Bật bit SUID: người thường chạy tệp kế thừa quyền root', 'Tệp chỉ đọc với mọi người kể cả root'], correct: 0 }],
      understand: [{ q: 'Lệnh nào tìm toàn bộ tệp có bật bit SUID trong thư mục /usr/local/bin?', a: ['find /usr/local/bin -perm -4000 2>/dev/null', 'ls -lh /etc/passwd'], correct: 0 }],
      method: ['SSH vào máy chủ, đọc /var/mail/intern và dùng ss -tulnp, find -perm -4000, ls -la để kiểm kê bề mặt tấn công.',
        'Pha 1: Nộp danh sách cổng nội bộ bind 0.0.0.0 (và binary SUID ở medium/hard) qua os-audit triage để nhận HARDEN_TOKEN.',
        'Pha 2: Sửa /etc/cloudpay/*.conf sang 127.0.0.1, chỉnh chmod 600, hardening /etc/ssh/sshd_config.d/99-hardening.conf, gỡ SUID, chạy cloudpay-reload và os-audit verify --token <TOKEN>.'],
      defense: ['Áp dụng nguyên tắc đặc quyền tối thiểu: không đăng nhập SSH bằng root, chỉ bind dịch vụ nội bộ ở 127.0.0.1.', 'Định kỳ quét tệp SUID lạ và giữ quyền 600 cho mọi private key/.env.'] },

    { id: 'net-02d', track: 'vcs_wbs', title: 'WBS II.1 – Điều tra Auth Log, SSH Brute-force & Gỡ Persistence',
      std: 'WBS II.1 · MITRE T1110 · T1053.003', port: 2222,
      scenario: 'Máy chủ VinaERP-App02 nghi bị brute-force SSH thành công lúc rạng sáng và cài cơ chế persistence (cron/script/listener). Hãy đọc /var/mail/intern, điều tra /var/log/auth.log* và dọn sạch dấu vết.',
      plain: 'Trong điều tra máy chủ Linux, cần phân biệt hàng trăm dòng Failed password nhiễu với dòng Accepted password thành công, rồi lần theo mốc giờ đó qua sudo log, /etc/cron.d/, tài khoản UID 0 và socket lạ.',
      why: 'Thành thạo điều tra log xác thực (kể cả tệp .gz sau logrotate với zgrep) và kiểm tra persistence là kỹ năng bắt buộc cho SOC/System Admin.',
      example: 'Như xem camera thấy hàng trăm người thử mở cửa bất thành, tìm đúng 1 người mở khóa lọt vào và kiểm tra xem họ đã gắn chốt cài bí mật ở đâu.',
      recognize: [{ q: 'Trên Ubuntu/Debian, nhật ký đăng nhập SSH (thành công/thất bại) được lưu ở đâu?', a: ['/var/log/auth.log (và các bản xoay vòng auth.log.*.gz)', '/etc/resolv.conf'], correct: 0 }],
      understand: [{ q: 'Trong tệp /etc/passwd, dấu hiệu nào cho thấy một tài khoản backdoor có quyền tương đương root?', a: ['Trường UID (cột thứ 3) bằng 0 nhưng tên không phải root', 'Shell đăng nhập là /usr/sbin/nologin'], correct: 0 }],
      method: ['SSH vào máy chủ, đọc /var/mail/intern và dùng grep/zgrep tìm sự kiện Accepted password trong /var/log/auth.log*.',
        'Pha 1: Truy vết cronjob trong /etc/cron.d/, giải mã chuỗi trong script persistence (và kiểm tra /opt/snapshots/passwd.audit + ss -tulnp ở hard) rồi nộp ir-host triage lấy IR_TOKEN.',
        'Pha 2: Gỡ sạch tệp cron và script persistence độc hại, sau đó chạy ir-host verify --token <IR_TOKEN>.'],
      defense: ['Tắt PasswordAuthentication trên SSH, dùng SSH Key + Fail2ban để chặn brute-force.', 'Giám sát tập trung /var/log/auth.log, /etc/cron.d và danh sách tài khoản UID 0 trên SIEM.'] },

    { id: 'net-02a', track: 'vcs_wbs', title: 'WBS II.2 – Hardening Reverse Proxy Nginx & Kiểm thử hành vi thực',
      std: 'WBS II.2 · CIS Nginx Benchmark', port: 2215,
      scenario: 'Cổng Reverse Proxy FinGate chuẩn bị Golive nhưng chưa đạt chuẩn bảo mật. Hãy đọc yêu cầu SecOps (/var/mail/intern), tự rà cấu hình Nginx & HTTP headers, hardening thực tế và vượt qua Live Probe.',
      plain: 'Cấu hình mặc định của Reverse Proxy thường lộ phiên bản máy chủ, mở công khai endpoint vận hành, thiếu Security Headers hoặc tin mù quáng X-Forwarded-For từ Internet.',
      why: 'Bài lab kiểm thử trực tiếp bằng lưu lượng HTTP thật từ cả loopback lẫn IP ngoài container, đảm bảo cấu hình bạn sửa thực sự có hiệu lực sau khi reload.',
      example: 'Như kiểm tra cửa ngân hàng bằng cách thật sự thử đẩy từ ngoài vào chứ không chỉ nhìn biển ghi "đã khóa".',
      recognize: [{ q: 'Chỉ thị Nginx nào ẩn số phiên bản phần mềm trong header Server?', a: ['server_tokens off;', 'keepalive_timeout 65;'], correct: 0 }],
      understand: [{ q: 'Vì sao phải ghi đè X-Forwarded-For bằng $remote_addr tại Reverse Proxy biên?', a: ['Ngăn client bên ngoài tự giả mạo IP nguồn để vượt allowlist hoặc né rate-limit', 'Để tăng tốc độ nén gzip'], correct: 0 }],
      method: ['SSH vào máy chủ, đọc yêu cầu tại /var/mail/intern và dùng curl -i kiểm tra phản hồi hiện tại của Nginx.',
        'Rà soát toàn bộ tệp cấu hình trong /etc/nginx/conf.d/ cùng nhật ký /var/log/nginx/access.log để không bỏ sót endpoint vận hành ẩn.',
        'Chỉnh sửa cấu hình, kiểm tra cú pháp (sudo nginx -t), reload dịch vụ, lấy X-Audit-Nonce từ /internal-status (127.0.0.1) rồi chạy audit-nginx --nonce <NONCE>.'],
      defense: ['Luôn bật server_tokens off, thêm X-Content-Type-Options & X-Frame-Options, giới hạn endpoint nội bộ về 127.0.0.1.', 'Ghi đè X-Forwarded-For ở biên và bật limit_req cho endpoint đăng nhập.'] },

    { id: 'net-02e', track: 'vcs_wbs', title: 'WBS II.2 – Xử lý sự cố Dịch vụ Lõi: DNS (dig), DHCP & NTP',
      std: 'WBS II.2 · RFC 1035 / 2131 / 5905', port: 2223,
      scenario: 'Hạ tầng dịch vụ lõi TechCorp gặp sự cố dây chuyền: DNS (:5353) trỏ sai bản ghi A/MX/PTR & mở Open Resolver, DHCP cấp sai Gateway, còn NTP lệch đồng hồ 340s làm lỗi Kerberos và mở monlist.',
      plain: 'Bốn dịch vụ nền tảng DNS, DHCP, HTTP, NTP liên kết chặt chẽ với nhau: sai bản ghi DNS làm hỏng phân giải, sai DHCP mất đường ra mạng, lệch NTP > 5 phút làm sập Kerberos và lệch timeline SIEM.',
      why: 'Thực hành chẩn đoán trực tiếp bằng lệnh dig @127.0.0.1 -p 5353 (A, MX, PTR, TXT) trên máy chủ DNS UDP chạy sống kết hợp hardening DHCP và NTP.',
      example: 'Như chỉnh lại đồng hồ trung tâm, danh bạ số phòng và biển chỉ dẫn lối ra để cả tòa nhà vận hành đồng bộ trở lại.',
      recognize: [{ q: 'Bản ghi DNS nào dùng để phân giải ngược từ địa chỉ IP sang tên miền?', a: ['Bản ghi PTR (Pointer Record)', 'Bản ghi MX (Mail Exchange)'], correct: 0 }],
      understand: [{ q: 'Vì sao phải tắt lệnh monlist (disable monitor) trên máy chủ NTP?', a: ['Ngăn kẻ tấn công lợi dụng NTP Amplification khuếch đại lưu lượng hàng trăm lần', 'Để giảm dung lượng ổ đĩa chứa log'], correct: 0 }],
      method: ['SSH vào máy chủ, đọc /var/mail/intern và dùng dig @127.0.0.1 -p 5353 kiểm tra các bản ghi A, MX, PTR, TXT cùng /var/log/kerberos-auth.log.',
        'Pha 1: Nộp các tham số lỗi phát hiện được qua svc-ops triage để nhận SVC_TOKEN.',
        'Pha 2: Sửa chuẩn /etc/corp-services/{dns.zone,dhcpd.conf,ntp.conf}, chạy svc-reload rồi chạy svc-ops verify --token <SVC_TOKEN>.'],
      defense: ['Tắt Open Resolver trên DNS nội bộ (chỉ cho phép recursion từ mạng LAN).', 'Tắt monlist (disable monitor) và đồng bộ NTP chuẩn để bảo vệ Kerberos/TLS/SIEM timeline.'] },

    { id: 'net-02b', track: 'vcs_wbs', title: 'WBS II.3 – Automation Audit & Remediation cấu hình Switch (CIS)',
      std: 'WBS II.3 · CIS Cisco IOS · Network Automation', port: 2216,
      scenario: 'Hệ thống CoreNet có 3 Switch (/opt/configs/*.cfg) cần kiểm toán theo chuẩn CIS (/opt/policy/cis-switch-baseline.md). Hãy viết script tự động Audit lấy CHANGE_TOKEN rồi sinh cấu hình Remediation an toàn.',
      plain: 'Rà soát thủ công hàng chục cổng dễ bỏ sót hoặc sửa nhầm cổng Trunk gây sập mạng. Quy trình NetOps chuẩn luôn tách 2 pha có khóa: Audit → CHANGE_TOKEN → Remediation có kiểm tra Anti-Lockout.',
      why: 'Luyện kỹ năng viết Python/Bash phân tích cấu hình phân cấp (hostname → block interface / line vty) và tự sinh bản vá an toàn không làm mất SSH hay cổng uplink.',
      example: 'Như kiểm toán toàn tòa nhà ra danh sách cửa thiếu khóa để xin phiếu duyệt sửa chữa, rồi thợ chỉ lắp khóa đúng danh sách mà không khóa nhầm cửa thoát hiểm.',
      recognize: [{ q: 'Cổng nào trên Switch KHÔNG được gắn switchport port-security?', a: ['Cổng Trunk uplink giữa các Switch/Router', 'Cổng Access nối máy trạm người dùng'], correct: 0 }],
      understand: [{ q: 'Khi viết script Python phân tích nhiều file .cfg, cách tiếp cận chuẩn là gì?', a: ['Phân tích theo state machine từng block hostname và interface/line vty', 'Chỉ dùng grep một dòng đơn lẻ không xét ngữ cảnh'], correct: 0 }],
      method: ['SSH vào máy chủ, đọc chuẩn kiểm toán tại /opt/policy/cis-switch-baseline.md và khảo sát 3 file tại /opt/configs/.',
        'Pha 1: Viết script Python/Bash xuất báo cáo JSON (/tmp/audit.json) và nộp qua netops-gate audit để xác minh độ chính xác và nhận CHANGE_TOKEN.',
        'Pha 2: Sinh cấu hình vá lỗi (/tmp/remediate.cfg) giữ nguyên SSH & không đụng cổng Trunk, rồi chạy netops-gate apply --token <CHANGE_TOKEN> /tmp/remediate.cfg.'],
      defense: ['Tự động hóa kiểm toán CIS Switch theo định kỳ và áp dụng cổng kiểm duyệt (Change Gate) trước khi đẩy cấu hình.', 'Luôn kiểm tra Anti-Lockout (giữ SSH, không shutdown/port-security trên Trunk).'] },

    { id: 'net-02f', track: 'vcs_wbs', title: 'WBS II.3 – Mini-SOAR Pipeline: Tự động phân tích Log & Chặn IP an toàn',
      std: 'WBS II.3 · NIST SP 800-61 · SOAR Safety-Guard', port: 2224,
      scenario: 'Đội SOC CyberGuard cần script Python/Bash đọc log theo luồng (streaming) từ access.log & Suricata eve.jsonl để đẩy IP tấn công lên Firewall API (:9500) nhưng bắt buộc giữ Whitelist, Dry-Run và TTL.',
      plain: 'Viết kịch bản tự động chặn IP không an toàn có thể tự đánh sập chính hệ thống (chặn nhầm Load Balancer/Healthcheck). Chuẩn SOAR luôn bắt buộc 3 lớp chốt chặn: Whitelist + Dry-Run Ticket + TTL tự gỡ.',
      why: 'Thực hành lập trình Python/Bash đọc log lớn bằng iterator (O(1) RAM), kết hợp dữ liệu nhiều nguồn log và gọi REST API có xác thực khóa từ tệp cấu hình ngoài mã nguồn.',
      example: 'Như lập trình hệ thống đóng van tự động: phải thử mô phỏng (dry-run), loại trừ đường ống cứu hỏa (whitelist) và đặt hẹn giờ mở lại (TTL) tránh sự cố khóa chết.',
      recognize: [{ q: 'Khi viết script Python xử lý file log 5 GB, vì sao nên dùng "for line in f:" thay vì f.readlines()?', a: ['Đọc streaming từng dòng tốn RAM O(1), tránh tràn bộ nhớ (OOM)', 'readlines() không đọc được file đuôi .log'], correct: 0 }],
      understand: [{ q: 'Ba biện pháp an toàn bắt buộc khi viết script tự động chặn IP trên Firewall là gì?', a: ['Whitelist (chống chặn nhầm hạ tầng), chế độ Dry-Run và TTL tự gỡ', 'Chặn cả dải /16, tắt ghi log và hardcode API key'], correct: 0 }],
      method: ['SSH vào máy chủ, đọc /var/mail/intern, /etc/soar/agent.conf và /etc/soar/whitelist.txt.',
        'Viết script Python/Bash lọc streaming /var/log/edge/access.log (và suricata-eve.jsonl ở hard), loại trừ tuyệt đối mọi IP trong whitelist.',
        'Gọi POST http://127.0.0.1:9500/api/fw/block với dry_run=true + ttl để lấy ticket, sau đó gọi dry_run=false kèm ticket để lấy commit_id và xác nhận bằng soar-check --commit <ID>.'],
      defense: ['Luôn tách API Key ra tệp cấu hình riêng (không hardcode), kiểm tra Whitelist trước mọi lệnh block.', 'Áp dụng luồng 2 bước Dry-Run → Commit và gắn TTL tự hết hạn cho mọi rule chặn động.'] },

    { id: 'intro-01', track: 'intro', title: 'Nimbus Notes – website lộ thông tin',
      std: 'WSTG-INFO · CWE-200', port: 8100,
      scenario: 'Một startup vừa đổi sang website mới. Mục tiêu: tìm thông tin mà lập trình viên vô tình để lại cho công chúng.',
      plain: 'Một trang web không chỉ có những gì bạn thấy. Mã nguồn trang, các tệp phụ, cookie và những đường dẫn cũ vẫn nằm đó. Người tìm lỗ hổng luôn mở "hậu trường" của trang ra xem trước khi làm gì khác.',
      why: 'Khi triển khai vội, người ta hay để lại trang thử nghiệm, tệp cấu hình, chú thích trong mã, hoặc endpoint nội bộ mà quên bảo vệ. Chúng không có liên kết trên giao diện nhưng vẫn truy cập được nếu biết đường.',
      example: 'Giống như một cửa hàng khoá cửa chính nhưng quên khoá cửa kho phía sau; không có biển chỉ dẫn, nhưng ai đi vòng ra sau vẫn mở được.',
      recognize: [{ q: 'Nơi nào KHÔNG nên chứa bí mật nhưng thường bị lộ?', a: ['Mã JavaScript tải về trình duyệt', 'Bộ nhớ RAM của máy chủ'], correct: 0 }],
      understand: [{ q: 'Vì sao một trang "không có liên kết" vẫn bị truy cập?', a: ['Vì URL vẫn hoạt động nếu đoán/được nhắc tới ở nơi khác', 'Vì trình duyệt tự quét toàn site'], correct: 0 }],
      method: ['Mở DevTools (F12) → tab Sources/Network xem các tệp JS, API được gọi.',
        'Đọc mã nguồn trang (View Source) tìm chú thích, đường dẫn, token.',
        'Xem /robots.txt – nó thường liệt kê các thư mục người ta muốn giấu.',
        'Thử các tệp hay bị quên: .env, .git/, backup, staging, sourcemap (.js.map).',
        'Để ý header phản hồi và cookie.'],
      defense: ['Không đưa tệp cấu hình/bí mật vào thư mục web.', 'Tắt source map và thông tin build ở bản production.', 'Rà soát robots.txt – đừng để nó trỏ tới nơi nhạy cảm.'] },

    { id: 'intro-02', track: 'intro', title: 'Máy chủ nội bộ – làm quen shell Linux', std: 'Linux cơ bản', port: 2200,
      scenario: 'Bạn được cấp tài khoản trên một máy chủ vận hành. Mục tiêu: làm quen cách di chuyển, tìm tệp và đọc log trên Linux.',
      plain: 'Hầu hết máy chủ chạy Linux và bạn điều khiển bằng dòng lệnh. Khai thác về sau đều cần kỹ năng này: đi tới thư mục, xem quyền tệp, tìm kiếm, đọc log.',
      why: 'Thông tin nhạy cảm thường nằm rải rác trong tệp cấu hình, lịch sử lệnh, log, hay tệp ghi chú của người dùng khác. Biết tìm đúng chỗ là nửa công việc.',
      example: 'Như làm quen một toà nhà mới: biết cầu thang ở đâu, phòng nào của ai, bảng tin dán gì.',
      recognize: [{ q: 'Lệnh nào liệt kê tệp kèm quyền và chủ sở hữu?', a: ['ls -la', 'cd ~'], correct: 0 }],
      understand: [{ q: 'Vì sao cần xem quyền (rwx) của tệp?', a: ['Để biết mình đọc/ghi/chạy được gì, và tệp nào của người khác', 'Để đổi màu thư mục'], correct: 0 }],
      method: ['Kết nối: ssh intern@127.0.0.1 -p 2200 (mật khẩu Welcome@2024).',
        'Dạo quanh: pwd, ls -la, cd, cat, less.', 'Xem mình là ai và thuộc nhóm nào: id, whoami.',
        'Tìm tệp: find / -name "*.conf" 2>/dev/null, find / -group <nhóm>.',
        'Đọc log: ls /var/log, dùng grep/zgrep để lọc dòng cần tìm.'],
      defense: ['Nguyên tắc tối thiểu quyền: tài khoản chỉ truy cập thứ cần thiết.', 'Không ghi bí mật vào log hay tệp dễ đọc.', 'Phân quyền tệp chặt (chmod/chown) đúng người đúng việc.'] },

    { id: 'web-01', track: 'web', title: 'ParcelPay – IDOR (Broken Access Control)', std: 'OWASP A01 · CWE-639', port: 8101,
      scenario: 'Cổng tra cứu hoá đơn doanh nghiệp. Bạn đăng nhập bằng tài khoản của mình. Mục tiêu: đọc được hoá đơn KHÔNG thuộc về bạn.',
      plain: 'Nhiều ứng dụng kiểm tra "bạn đã đăng nhập chưa" nhưng quên kiểm tra "dữ liệu này có phải của bạn không". Nếu mỗi hoá đơn có một mã, đổi mã là xem được của người khác.',
      why: 'Lỗi gọi là IDOR: định danh đối tượng (id) do người dùng gửi lên được dùng thẳng để lấy dữ liệu, mà server không kiểm tra quyền sở hữu.',
      example: 'Như gửi xe lấy số 15; nếu bảo vệ đưa xe chỉ theo số mà không xem vé, bạn đọc số 16 là lấy xe người khác.',
      recognize: [{ q: 'Dấu hiệu nghi ngờ IDOR?', a: ['URL/stham số chứa id tuần tự hay đoán được', 'Trang có nhiều màu sắc'], correct: 0 }],
      understand: [{ q: 'Server cần kiểm tra thêm điều gì?', a: ['Đối tượng được yêu cầu có thuộc về người đang đăng nhập không', 'Trình duyệt nào đang dùng'], correct: 0 }],
      method: ['Đăng nhập (an.nguyen@minhphat.vn / Parcel@2024), xem các request trong Network.',
        'Tìm tham số định danh hoá đơn (id, ref, số in...). Nó nằm ở URL, API hay cookie?',
        'Thử đổi giá trị đó sang giá trị khác và quan sát phản hồi.',
        'Nếu id khó đoán, tìm chỗ nào liệt kê id của người khác (danh sách, API phụ, bản in).'],
      defense: ['Kiểm tra quyền sở hữu phía server cho MỌI truy vấn theo id.', 'Ưu tiên tham chiếu gián tiếp theo phiên đăng nhập.', 'Không tin bất kỳ id nào do client gửi.'] },

    { id: 'web-02', track: 'web', title: 'ShopLite – SQL Injection', std: 'OWASP A03 · CWE-89', port: 8102,
      scenario: 'Trang tra cứu đơn hàng. Mục tiêu: lấy được dữ liệu từ bảng mà chức năng này lẽ ra không cho phép (ví dụ thông tin nhân viên).',
      plain: 'Khi ứng dụng ghép thẳng thứ bạn gõ vào câu lệnh hỏi cơ sở dữ liệu, bạn có thể "chèn" thêm lệnh của mình vào câu hỏi đó.',
      why: 'Dữ liệu và câu lệnh bị trộn làm một. Một dấu nháy, một AND/OR, một UNION đặt đúng chỗ sẽ đổi ý nghĩa truy vấn.',
      example: 'Như điền vào mẫu đơn: ô "tên" bạn viết thêm cả một câu mệnh lệnh, và thư ký cứ thế đọc làm theo.',
      recognize: [{ q: 'Nhập ký tự nào thường làm lộ lỗi SQL?', a: ["Dấu nháy đơn '", 'Dấu cách'], correct: 0 }],
      understand: [{ q: 'UNION dùng để làm gì trong SQLi?', a: ['Nối thêm kết quả từ bảng/cột khác vào kết quả trả về', 'Xoá cơ sở dữ liệu'], correct: 0 }],
      method: ['Thử một đầu vào "gãy" (ví dụ dấu nháy) và xem ứng dụng phản ứng ra sao.',
        'Nếu không thấy lỗi hiện ra, điểm tiêm có thể nằm ở cookie hay API chứ không ở ô tìm kiếm.',
        'Xác định đúng/sai bằng điều kiện luôn-đúng và luôn-sai.',
        'Khi đã kiểm soát truy vấn, dùng UNION để kéo dữ liệu bảng khác; đếm số cột trước.'],
      defense: ['Luôn dùng câu lệnh tham số hoá (prepared statement).', 'Không ghép chuỗi đầu vào vào SQL.', 'Tắt thông báo lỗi chi tiết ở production.'] },

    { id: 'web-03', track: 'web', title: 'NetBox Admin – Command Injection', std: 'OWASP A03 · CWE-78', port: 8103,
      scenario: 'Trang quản trị có tính năng "ping" thiết bị để kiểm tra kết nối. Mục tiêu: đọc một tệp bí mật trên máy chủ.',
      plain: 'Nếu ứng dụng lấy thứ bạn gõ rồi ghép vào một lệnh hệ thống (như ping), bạn có thể nối thêm lệnh của mình vào sau.',
      why: 'Giống SQLi nhưng với shell của hệ điều hành. Các ký tự như ; | && $(...) cho phép chạy thêm lệnh.',
      example: 'Như nhờ ai đó "gọi cho số X"; nếu họ đọc nguyên văn, bạn thêm "...rồi mở két" là họ làm luôn.',
      recognize: [{ q: 'Ký tự nào hay dùng để nối thêm lệnh shell?', a: ['; hoặc | hoặc &&', 'chữ cái thường'], correct: 0 }],
      understand: [{ q: 'Vì sao đầu vào dạng số (count) cũng nguy hiểm?', a: ['Vì nếu không kiểm tra, nó vẫn bị ghép vào lệnh', 'Vì số luôn an toàn'], correct: 0 }],
      method: ['Tìm mọi chỗ gửi dữ liệu lên: ô nhập, tham số phụ (số gói), header, API.',
        'Thử nối một lệnh vô hại và quan sát đầu ra có đổi không.',
        'Nếu đầu ra bị ẩn, suy luận qua trạng thái (thành công/thất bại) hoặc độ trễ.',
        'Nếu có bộ lọc ký tự, tìm cách thay thế (khoảng trắng, xuống dòng, biến môi trường).'],
      defense: ['Không gọi shell với dữ liệu người dùng; dùng API/thư viện trực tiếp.', 'Nếu buộc phải, truyền tham số dạng mảng, không ghép chuỗi.', 'Lọc theo danh sách cho phép (chỉ IP/hostname hợp lệ).'] },

    { id: 'web-04', track: 'web', title: 'HelpDesk – Stored XSS (admin bot)', std: 'OWASP A03 · CWE-79', port: 8104,
      scenario: 'Diễn đàn hỗ trợ. Một nhân viên hỗ trợ (bot) sẽ mở phiếu của bạn ít giây sau khi gửi. Mục tiêu: chiếm phiên của nhân viên đó.',
      plain: 'Nếu trang hiển thị lại nội dung bạn gửi mà không "khử" mã, bạn có thể nhúng JavaScript. Khi người khác mở trang, mã chạy trên trình duyệt của họ.',
      why: 'Trình duyệt không phân biệt được script của nhà phát triển với script lẫn trong nội dung. Nếu cookie phiên không đặt HttpOnly, script đọc được và gửi đi nơi khác.',
      example: 'Như dán một tờ giấy có ghi "hãy đọc to mật khẩu của bạn" lên bảng tin; ai đọc tới cũng làm theo.',
      recognize: [{ q: 'Nội dung nào có thể trở thành XSS?', a: ['Dữ liệu người dùng được in ra HTML mà không mã hoá', 'Ảnh nền của trang'], correct: 0 }],
      understand: [{ q: 'Vì sao HttpOnly quan trọng với cookie phiên?', a: ['Ngăn JavaScript đọc cookie, nên XSS khó đánh cắp phiên hơn', 'Làm trang tải nhanh hơn'], correct: 0 }],
      method: ['Gửi một phiếu có nội dung thử để xem nó được hiển thị lại thế nào (có bị mã hoá không).',
        'Nếu <script> bị lọc, thử các vector khác (thuộc tính sự kiện trên thẻ như svg/img).',
        'Nếu có bộ lọc/CSP, tìm chỗ hở (lọc không đệ quy, khoảng trắng quanh dấu =).',
        'Mục tiêu là khiến trình duyệt của nhân viên gửi cookie của họ tới một endpoint bạn quan sát được.'],
      defense: ['Mã hoá đầu ra theo ngữ cảnh (HTML, thuộc tính, JS).', 'Đặt cookie HttpOnly, SameSite.', 'Dùng CSP chặt để chặn script nội tuyến.'] },

    { id: 'web-05', track: 'web', title: 'FitTrack – JWT yếu (xác thực sai)', std: 'OWASP A02/A07 · CWE-347', port: 8105,
      scenario: 'API ứng dụng thể thao dùng token JWT. Mục tiêu: gọi được endpoint dành cho admin (/api/admin/report).',
      plain: 'JWT là một "vé" gồm 3 phần, trong đó có chữ ký để chứng minh vé thật. Nếu server kiểm tra chữ ký hời hợt, bạn có thể tự làm vé.',
      why: 'Các lỗi thường gặp: chấp nhận alg "none" (không chữ ký), dùng khoá bí mật quá yếu (đoán được), hoặc nhầm lẫn thuật toán (ký bằng khoá công khai RSA như thể là khoá HMAC).',
      example: 'Như vé xem phim có tem chống giả; nếu nhân viên không soi tem, bạn in vé "ghế VIP" tuỳ ý.',
      recognize: [{ q: 'Phần nào của JWT chứng minh tính xác thực?', a: ['Chữ ký (phần thứ ba)', 'Phần header'], correct: 0 }],
      understand: [{ q: 'alg:"none" nghĩa là gì?', a: ['Token không có chữ ký; server lẽ ra phải từ chối', 'Token mã hoá mạnh nhất'], correct: 0 }],
      method: ['Đăng nhập lấy token, giải mã phần payload (base64url) xem các claim (vd role).',
        'Thử sửa claim (role=admin) và tạo lại token theo điểm yếu của bản này.',
        'Kiểm tra server chấp nhận thuật toán nào; có công bố khoá công khai không.',
        'Gửi token đã sửa kèm header Authorization: Bearer ... tới endpoint admin.'],
      defense: ['Chốt cứng danh sách thuật toán khi verify.', 'Dùng khoá đủ mạnh, quản lý khoá tách biệt.', 'Không bao giờ dùng khoá công khai làm khoá HMAC.'] },

    { id: 'web-06', track: 'web', title: 'DocuVault – Path Traversal', std: 'OWASP A01 · CWE-22', port: 8106,
      scenario: 'Kho tài liệu cho tải tệp theo tên. Mục tiêu: đọc một tệp cấu hình nằm NGOÀI thư mục tài liệu.',
      plain: 'Nếu ứng dụng ghép tên tệp bạn gửi vào một đường dẫn rồi mở ra, bạn có thể dùng "../" để đi ngược lên và với tới tệp khác.',
      why: 'Đường dẫn do người dùng kiểm soát mà không được chuẩn hoá/giới hạn trong thư mục gốc.',
      example: 'Như phiếu mượn sách ghi kệ A; nếu ghi "kệ A rồi đi ngược ra kho", thủ thư cứ thế dẫn bạn ra kho.',
      recognize: [{ q: 'Chuỗi nào là dấu hiệu path traversal?', a: ['../ lặp lại trong tham số tên tệp', 'một địa chỉ email'], correct: 0 }],
      understand: [{ q: 'Vì sao lọc "../" một lần là chưa đủ?', a: ['Có thể viết ....// để sau khi lọc còn lại ../', 'Vì server luôn an toàn'], correct: 0 }],
      method: ['Xem request tải tệp dùng tham số gì cho tên tệp.',
        'Thử đi ngược thư mục bằng ../ tới một tệp bạn biết tồn tại.',
        'Nếu bị lọc, thử biến thể (….//, mã hoá URL, đường dẫn tuyệt đối).',
        'Nếu có kiểm tra "nằm trong thư mục gốc", để ý thư mục anh em có cùng tiền tố tên.'],
      defense: ['Chuẩn hoá đường dẫn rồi kiểm tra nằm trong thư mục gốc (so sánh có dấu /).', 'Chỉ cho phép tên tệp trong danh sách.', 'Lưu tệp ngoài web root, phục vụ qua id.'] },

    { id: 'web-07', track: 'web', title: 'LinkPeek – SSRF', std: 'OWASP A10 · CWE-918', port: 8107,
      scenario: 'Dịch vụ xem trước liên kết: bạn dán URL, server tải trang đó về. Mục tiêu: khiến server chạm tới một dịch vụ nội bộ chỉ mở trong mạng lab.',
      plain: 'Khi server tự đi tải một URL do bạn cung cấp, bạn có thể trỏ nó vào mạng nội bộ của chính nó — nơi bạn không trực tiếp vào được.',
      why: 'Server thường có đặc quyền mạng cao hơn bạn (thấy được dịch vụ nội bộ, metadata đám mây). Nếu không giới hạn đích đến, nó trở thành "người đưa thư" cho bạn.',
      example: 'Như nhờ lễ tân toà nhà đi lấy giúp phong bì ở "phòng 101"; lễ tân vào được khu nội bộ mà khách thì không.',
      recognize: [{ q: 'Tính năng nào dễ dính SSRF?', a: ['Chức năng để server tải/truy cập một URL người dùng nhập', 'Nút đổi giao diện sáng/tối'], correct: 0 }],
      understand: [{ q: 'Vì sao chặn theo tên "localhost/metadata" là chưa đủ?', a: ['Có thể dùng IP thô, hoặc chuyển hướng từ một miền được phép', 'Vì tên luôn bị chặn hết'], correct: 0 }],
      method: ['Xác nhận server thực sự tự đi tải URL (quan sát phản hồi/độ trễ).',
        'Thử trỏ tới dịch vụ nội bộ bằng tên; nếu bị chặn, thử bằng IP thô.',
        'Nếu chỉ cho phép một số miền (allowlist), tìm một endpoint của miền đó tự chuyển hướng vào trong.',
        'Đọc kỹ thông báo lỗi — chúng hé lộ bộ lọc đang chặn gì.'],
      defense: ['Dùng allowlist đích đến và KHÔNG đi theo chuyển hướng.', 'Chặn dải IP nội bộ sau khi phân giải DNS.', 'Tách mạng, cấp token ngắn hạn cho dịch vụ nội bộ.'] },

    { id: 'web-08', track: 'web', title: 'Vexa Agency – Security Misconfiguration', std: 'OWASP A05 · CWE-200', port: 8108,
      scenario: 'Website marketing triển khai vội. Mục tiêu: tìm thông tin bị lộ do cấu hình sai rồi dùng nó vào trang quản trị.',
      plain: 'Nhiều vụ lộ dữ liệu không do kỹ thuật cao siêu, mà vì bật nhầm chế độ debug, để lộ tệp .env, bật liệt kê thư mục, hoặc để bản sao lưu lộ thiên.',
      why: 'Cấu hình mặc định/tạm thời bị đẩy lên production. Những thứ tiện cho lập trình viên lại thành cửa cho kẻ tấn công.',
      example: 'Như chuyển nhà xong để nguyên thùng đồ có dán nhãn "giấy tờ quan trọng" ngoài vỉa hè.',
      recognize: [{ q: 'Tệp nào lộ ra là nguy hiểm?', a: ['.env, .git/, *.bak chứa cấu hình/bí mật', 'favicon.ico'], correct: 0 }],
      understand: [{ q: 'Chế độ debug bật ở production gây hại gì?', a: ['Trang lỗi có thể in ra biến, cấu hình, bí mật', 'Làm web đẹp hơn'], correct: 0 }],
      method: ['Dò các tệp/thư mục hay bị quên: /.env, /backup/, /.git/, *.bak.',
        'Xem robots.txt và thử liệt kê thư mục.',
        'Gửi đầu vào sai kiểu để kích hoạt trang lỗi; xem nó có lộ cấu hình không.',
        'Ghép thông tin lộ (token/mật khẩu) để vào khu quản trị.'],
      defense: ['Tắt debug, ẩn thông tin lỗi ở production.', 'Chặn phục vụ tệp ẩn và sao lưu.', 'Quy trình triển khai chuẩn, rà soát cấu hình.'] },
  ];

  // ---- state -------------------------------------------------------------
  var state = { agent: null, labs: {}, open: null, level: {}, authed: false, openMode: false };

  function labMeta(id) { for (var i = 0; i < LABS.length; i++) if (LABS[i].id === id) return LABS[i]; return null; }

  function probeAgent(urls, path) {
    var i = 0;
    function next() {
      if (i >= urls.length) return Promise.reject(new Error('no agent'));
      var u = urls[i++];
      return fetch(u + path).then(function (r) {
        if (!r.ok) throw new Error('status ' + r.status);
        return r.json();
      }).then(function (s) {
        if (!s || s.agent !== 1) throw new Error('not netlab-agent');
        AGENT = u;
        return s;
      }).catch(next);
    }
    return next();
  }

  function refreshStatus() {
    return probeAgent(AGENT_URLS, '/status?email=' + encodeURIComponent(email())).then(function (s) {
      state.agent = true; state.labs = {};
      state.openMode = !!s.open;
      state.authed = s.open || !!s.authorized;
      (s.labs || []).forEach(function (l) { state.labs[l.id] = l; });
    }).catch(function () { state.agent = false; });
  }

  function allowed() { return state.openMode || state.authed; }

  // ---- rendering ---------------------------------------------------------
  function view() { return document.getElementById('ctf-labs-view'); }

  function renderInto(v, tracks) {
    if (!v) return;
    v.innerHTML = '';
    v.appendChild(agentBar());
    // Khoá quyền: agent đang bật nhưng email chưa được cấp quyền
    if (state.agent && !allowed()) { v.appendChild(lockPanel()); return; }
    tracks.forEach(function (t) {
      v.appendChild(h('div', { class: 'ctflab-track-h' },
        '<span class="ctflab-track-ic">' + t.icon + '</span><div><div class="ctflab-track-t">' + esc(t.title) +
        '</div><div class="ctflab-track-d">' + esc(t.desc) + '</div></div>'));
      var grid = h('div', { class: 'ctflab-grid' });
      LABS.filter(function (l) { return l.track === t.id; }).forEach(function (l) { grid.appendChild(card(l)); });
      v.appendChild(grid);
    });
  }

  var VCS_WBS_TRACKS = [
    { id: 'vcs_wbs', title: 'Thực hành Lab Docker theo WBS (Network Security)', icon: '🐳',
      desc: 'Ba bài thực hành chạy trực tiếp bằng Docker: Phân tích DDoS L4 (WBS I.2), Hardening Nginx (WBS II.2) và Automation phân tích cấu hình Switch (WBS II.3).' }
  ];

  function vcsView() { return document.getElementById('vcs-wbs-labs-view'); }

  function render() {
    renderInto(view(), TRACKS);
    var vv = vcsView();
    if (vv && !vv.classList.contains('hidden')) renderInto(vv, VCS_WBS_TRACKS);
  }

  function agentBar() {
    var ok = state.agent;
    var bar = h('div', { class: 'ctflab-agent ' + (ok ? 'on' : 'off') });
    if (ok) {
      bar.innerHTML = '<span class="dot"></span> Lab agent đang chạy tại <code>' + AGENT + '</code>. ' +
        'Bấm <b>Khởi động</b> ở một bài để dựng lab trên máy bạn.';
    } else {
      bar.innerHTML = '<span class="dot"></span> <b>Chưa thấy lab agent.</b> Các lab chạy bằng Docker trên máy bạn. ' +
        'Mở terminal trong thư mục dự án và chạy:<br><code>cd ' + REPO + ' &amp;&amp; ./lab agent</code> ' +
        '<button id="ctflab-recheck" class="ctflab-btn sm">Kiểm tra lại</button>' +
        '<div class="ctflab-note">Cần Docker + Python 3. Lab chỉ mở ở 127.0.0.1, không ra Internet.</div>';
    }
    return bar;
  }

  function lockPanel() {
    var e = email();
    var who = e ? ('Email đang đăng nhập: <code>' + esc(e) + '</code>') : 'Bạn chưa đăng nhập.';
    return h('div', { class: 'ctflab-lock' },
      '<div class="ctflab-lock-ic">🔒</div>' +
      '<div class="ctflab-lock-t">Phần Lab Khai Thác bị giới hạn</div>' +
      '<p>Chỉ tài khoản có <b>email được cấp quyền</b> mới làm được lab Docker. ' + who + '</p>' +
      '<p class="ctflab-note">Nếu đây là máy của bạn: thêm email vào <code>labs/authorized_emails.local.txt</code> ' +
      '(mỗi dòng một email) rồi khởi động lại lab agent. Đăng nhập đúng email đó rồi bấm "Kiểm tra lại".</p>' +
      '<button id="ctflab-recheck" class="ctflab-btn sm">Kiểm tra lại</button>');
  }

  function card(l) {
    var st = state.labs[l.id] || {};
    var running = st.running;
    var solved = (st.solved || []).length;
    var total = st.flags || 0;
    var lv = state.level[l.id] || (st.level) || 'easy';
    var c = h('div', { class: 'ctflab-card' + (state.open === l.id ? ' open' : '') });
    var badge = running ? '<span class="ctflab-b run">● đang chạy</span>' :
      '<span class="ctflab-b idle">○ tắt</span>';
    var done = total && solved >= total ? '<span class="ctflab-b done">✔ đã giải</span>' : '';
    c.appendChild(h('div', { class: 'ctflab-card-h', 'data-id': l.id },
      '<div><div class="ctflab-card-t">' + esc(l.title) + '</div>' +
      '<div class="ctflab-card-s">' + esc(l.std) + '</div></div>' +
      '<div class="ctflab-badges">' + done + badge + '</div>'));
    if (state.open === l.id) c.appendChild(detail(l, st, lv, running));
    return c;
  }

  function quizBlock(title, items, key) {
    var wrap = h('div', { class: 'ctflab-quiz' }, '<div class="ctflab-sub">' + title + '</div>');
    items.forEach(function (it, idx) {
      var qd = h('div', { class: 'ctflab-q' });
      qd.appendChild(h('div', { class: 'ctflab-q-t' }, esc(it.q)));
      it.a.forEach(function (ans, ai) {
        var b = h('button', { class: 'ctflab-opt', 'data-k': key + idx, 'data-ai': ai, 'data-ok': it.correct === ai ? '1' : '0' }, esc(ans));
        qd.appendChild(b);
      });
      wrap.appendChild(qd);
    });
    return wrap;
  }

  function detail(l, st, lv, running) {
    var d = h('div', { class: 'ctflab-detail' });
    var steps = '';
    steps += sec('🎯 Bối cảnh', esc(l.scenario));
    steps += sec('💬 Nói nôm na', esc(l.plain));
    steps += sec('🔍 Vì sao có lỗ hổng', esc(l.why));
    steps += sec('🧩 Ví dụ dễ hình dung', esc(l.example));
    d.innerHTML = steps;
    d.appendChild(quizBlock('① Nhận biết', l.recognize, l.id + '-r'));
    d.appendChild(quizBlock('② Thông hiểu', l.understand, l.id + '-u'));
    // methodology (the only hints, unlocked after 3-minute countdown)
    d.appendChild(methodBox(l));
    // lab control
    d.appendChild(control(l, st, lv, running));
    // defense
    d.appendChild(h('div', { class: 'ctflab-defense' },
      '<div class="ctflab-sub">🛡️ Phòng thủ (bước ⑥)</div><ul>' +
      l.defense.map(function (m) { return '<li>' + esc(m) + '</li>'; }).join('') +
      '</ul><div class="ctflab-note">Xác nhận bản vá: khởi động lại ở chế độ "Đã vá" rồi thử lại đường khai thác — nó phải thất bại.</div>'));
    return d;
  }

  var HINT_KEY = 'netlab_hint_unlock_v1';
  var HINT_WAIT_MS = 180 * 1000; // 3 phút tự suy nghĩ trước khi mở gợi ý

  function getHintUnlockAt(id) {
    var map = {};
    try { map = JSON.parse(localStorage.getItem(HINT_KEY) || '{}'); } catch (e) {}
    if (!map[id]) {
      map[id] = Date.now() + HINT_WAIT_MS;
      try { localStorage.setItem(HINT_KEY, JSON.stringify(map)); } catch (e) {}
    }
    return map[id];
  }

  function methodBox(l) {
    var box = h('div', { class: 'ctflab-method' });
    var unlockAt = getHintUnlockAt(l.id);
    function draw() {
      var left = Math.ceil((unlockAt - Date.now()) / 1000);
      if (left <= 0) {
        box.innerHTML = '<div class="ctflab-sub">③ Phương pháp (gợi ý tư duy — không phải lời giải)</div><ul>' +
          l.method.map(function (m) { return '<li>' + esc(m) + '</li>'; }).join('') + '</ul>';
        return true;
      }
      var mm = String(Math.floor(left / 60)).padStart(2, '0');
      var ss = String(left % 60).padStart(2, '0');
      box.innerHTML = '<div class="ctflab-sub">③ Phương pháp (gợi ý tư duy)</div>' +
        '<div class="ctflab-note">🔒 Gợi ý đang tạm khoá để bạn tự thao tác và suy luận trước. Mở sau: <b>' + mm + ':' + ss + '</b></div>';
      return false;
    }
    if (!draw()) {
      var iv = setInterval(function () {
        if (!document.body.contains(box) || draw()) clearInterval(iv);
      }, 1000);
    }
    return box;
  }

  function sec(title, body) {
    return '<div class="ctflab-step"><div class="ctflab-sub">' + title + '</div><p>' + body + '</p></div>';
  }

  function control(l, st, lv, running) {
    var box = h('div', { class: 'ctflab-control' });
    var levels = ['easy', 'medium', 'hard'];
    var names = { easy: 'Dễ', medium: 'Vừa', hard: 'Khó' };
    var levelBtns = levels.map(function (x) {
      return '<button class="ctflab-lv' + (x === lv ? ' on' : '') + '" data-id="' + l.id + '" data-lv="' + x + '">' + names[x] + '</button>';
    }).join('');
    var entry = '';
    if (running) {
      var e = (st.entry || []);
      entry = '<div class="ctflab-entry">' + e.map(function (x) {
        return x.url ? '🔗 <a href="' + esc(x.url) + '" target="_blank" rel="noopener">' + esc(x.url) + '</a>'
          : '<span>' + esc(x.label + ': ' + (x.cmd || '')) + '</span>';
      }).join('<br>') + '</div>';
    }
    if (!state.agent) {
      box.innerHTML = '<div class="ctflab-sub">④ Thực hành</div><div class="ctflab-note">Khởi động lab agent (ở trên) để bật nút dựng lab.</div>';
      return box;
    }
    var sl = st.solved || [];
    var stepsHtml = '';
    if (st.steps && st.steps.length) {
      stepsHtml = '<div class="ctflab-steps"><div class="ctflab-sub">🪜 Chuỗi bổ đề (' + sl.length + '/' + st.steps.length + ')</div><ol>' +
        st.steps.map(function (sp) {
          var ok = sl.indexOf(sp.key) >= 0;
          return '<li class="ctflab-bode' + (ok ? ' done' : '') + '"><span class="ctflab-tick">' + (ok ? '✔' : '○') +
            '</span><span><b>' + esc(sp.bloom) + '</b> — ' + esc(sp.goal) + '</span></li>';
        }).join('') +
        '</ol><div class="ctflab-note">Mỗi bổ đề có một mã <code>NETLAB{…}</code> riêng, chỉ lộ ra khi bạn làm đúng bước đó. Tìm và nộp lần lượt — không có gợi ý cách làm ở đây.</div></div>';
    }
    box.innerHTML = '<div class="ctflab-sub">④ Thực hành</div>' +
      '<div class="ctflab-lvrow">Mức độ: ' + levelBtns + '</div>' +
      '<div class="ctflab-actions">' +
      '<button class="ctflab-btn start" data-id="' + l.id + '">' + (running ? '↻ Dựng lại' : '▶ Khởi động') + '</button>' +
      (running ? '<button class="ctflab-btn patched" data-id="' + l.id + '">🛡️ Chạy bản đã vá</button>' +
        '<button class="ctflab-btn stop" data-id="' + l.id + '">■ Dừng</button>' : '') +
      '</div>' + entry + stepsHtml +
      '<div class="ctflab-flag">' +
      '<input class="ctflab-flag-in" data-id="' + l.id + '" placeholder="Dán flag: NETLAB{...}">' +
      '<button class="ctflab-btn submit" data-id="' + l.id + '">Nộp flag</button>' +
      '<span class="ctflab-flag-msg" id="ctflab-msg-' + l.id + '"></span></div>';
    return box;
  }

  // ---- actions -----------------------------------------------------------
  function setBusy(id, txt) {
    var m = document.getElementById('ctflab-msg-' + id);
    if (m) { m.textContent = txt; m.className = 'ctflab-flag-msg busy'; }
  }

  function doStart(id, patched) {
    var lv = state.level[id] || (state.labs[id] && state.labs[id].level) || 'easy';
    var card = document.querySelector('.ctflab-card.open .ctflab-btn.start');
    if (card) card.textContent = '… đang dựng (có thể mất ~20s)';
    j('POST', '/start', { id: id, level: lv, patched: !!patched }).then(function (r) {
      if (r._status === 403) { alert(r.error || 'Email chưa được cấp quyền làm lab.'); return refreshStatus().then(render); }
      return refreshStatus().then(render);
    }).catch(function () {
      alert('Không dựng được lab. Kiểm tra Docker đang chạy và lab agent còn mở.');
    });
  }
  function doStop(id) { j('POST', '/stop', { id: id }).then(refreshStatus).then(render); }
  function doSubmit(id) {
    var inp = document.querySelector('.ctflab-flag-in[data-id="' + id + '"]');
    if (!inp || !inp.value.trim()) return;
    setBusy(id, 'Đang kiểm tra…');
    j('POST', '/submit', { id: id, flag: inp.value.trim() }).then(function (r) {
      var m = document.getElementById('ctflab-msg-' + id);
      if (r._status === 403) { m.textContent = '✘ ' + (r.error || 'Chưa được cấp quyền'); m.className = 'ctflab-flag-msg no'; return; }
      if (r.ok) {
        var sp = ((state.labs[id] && state.labs[id].steps) || []).filter(function (x) { return x.key === r.name; })[0];
        var lbl = sp ? ' — bổ đề "' + sp.bloom + '"' : '';
        m.textContent = '✔ Chính xác' + lbl + '! (' + r.solved.length + '/' + r.total + ')';
        m.className = 'ctflab-flag-msg ok'; if (inp) inp.value = ''; refreshStatus().then(render);
      }
      else { m.textContent = '✘ ' + (r.msg || 'Flag không đúng'); m.className = 'ctflab-flag-msg no'; }
    }).catch(function () { setBusy(id, 'Lỗi kết nối agent.'); });
  }

  // ---- events (delegated) ------------------------------------------------
  function onClick(ev) {
    var t = ev.target.closest ? ev.target.closest('[data-id],[data-k],#ctflab-recheck') : null;
    if (!t) return;
    if (t.id === 'ctflab-recheck') { refreshStatus().then(render); return; }
    if (t.classList.contains('ctflab-card-h')) { state.open = state.open === t.getAttribute('data-id') ? null : t.getAttribute('data-id'); render(); return; }
    if (t.classList.contains('ctflab-opt')) {
      var ok = t.getAttribute('data-ok') === '1';
      t.parentNode.querySelectorAll('.ctflab-opt').forEach(function (o) { o.classList.remove('ok', 'no'); });
      t.classList.add(ok ? 'ok' : 'no'); return;
    }
    if (t.classList.contains('ctflab-lv')) { state.level[t.getAttribute('data-id')] = t.getAttribute('data-lv'); render(); return; }
    if (t.classList.contains('start')) { doStart(t.getAttribute('data-id'), false); return; }
    if (t.classList.contains('patched')) { doStart(t.getAttribute('data-id'), true); return; }
    if (t.classList.contains('stop')) { doStop(t.getAttribute('data-id')); return; }
    if (t.classList.contains('submit')) { doSubmit(t.getAttribute('data-id')); return; }
  }

  // ---- view toggling (3rd mode alongside roadmap/arena) ------------------
  function showLabs() {
    var rv = document.getElementById('ctf-roadmap-view'), av = document.getElementById('ctf-arena-view'), lvv = view();
    var rb = document.getElementById('ctf-toggle-roadmap-btn'), ab = document.getElementById('ctf-toggle-arena-btn'), lb = document.getElementById('ctf-toggle-labs-btn');
    if (rv) rv.classList.add('hidden'); if (av) av.classList.add('hidden'); if (lvv) lvv.classList.remove('hidden');
    if (rb) rb.classList.remove('active'); if (ab) ab.classList.remove('active'); if (lb) lb.classList.add('active');
    refreshStatus().then(render);
  }
  function hideLabs() {
    var lvv = view(), lb = document.getElementById('ctf-toggle-labs-btn');
    if (lvv) lvv.classList.add('hidden'); if (lb) lb.classList.remove('active');
  }

  function init() {
    var lb = document.getElementById('ctf-toggle-labs-btn');
    if (!lb) return;
    lb.addEventListener('click', showLabs);
    var rb = document.getElementById('ctf-toggle-roadmap-btn'), ab = document.getElementById('ctf-toggle-arena-btn');
    if (rb) rb.addEventListener('click', hideLabs);
    if (ab) ab.addEventListener('click', hideLabs);
    var v = view(); if (v) v.addEventListener('click', onClick);
    window.CTFLabs = {
      showLabs: showLabs,
      openLab: function (labId) {
        state.open = labId;
        showLabs();
        setTimeout(function () {
          var el = document.querySelector('#ctf-labs-view .ctflab-card.open');
          if (el) el.scrollIntoView({ behavior: 'smooth', block: 'start' });
        }, 250);
      },
      refresh: function () { return refreshStatus().then(render); },
      mountVcsLabs: function (el) {
        if (!el) return;
        if (!el._bound) { el.addEventListener('click', onClick); el._bound = true; }
        refreshStatus().then(function () { renderInto(el, VCS_WBS_TRACKS); });
      }
    };
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
