#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Lý thuyết TỔNG HỢP cho bộ đề "Chuẩn JD" (Đề 04–07) — mỗi đề một tài liệu gọn,
KÈM ví dụ thật, sơ đồ trực quan (topo/seq/steps) và link giao diện demo để thao tác.

Tổng hợp & đối chiếu tài liệu chính thống: OWASP (Top 10, Core Rule Set),
Cloudflare Learning Center/Radar, NIST SP 800-61/800-94/800-190, Prometheus docs,
Google SRE Book, nginx & VMware vSphere docs, CIS Benchmarks, CSA.

Sơ đồ dùng bộ render có sẵn của app qua khối mã ```topo / ```seq / ```steps.
Link demo dùng cú pháp [nhãn](https://…) (inlineMd đã hỗ trợ mở tab mới).

jd_lib.assemble() gắn chuỗi này vào exam['theory']; vcs_exam.js hiển thị MỘT hộp
"📚 Lý thuyết tổng hợp cả đề" khi Luyện tự do / xem lại — ẨN khi Thi thử.
"""

# ---------- Terminal/log giả lập (khối ```term, bấm ▶ để gõ từng lệnh) ----------
# Cú pháp: title:, prompt:, "> lệnh", "~ dòng tô sáng", "!! chú thích 👉", "= rút ra". IP dùng dải tài liệu (RFC 5737).
TERM04 = '''
### 🖥️ Mô phỏng thao tác thực tế (bấm ▶ để gõ từng lệnh)
Tình huống: 02:14 sáng, cảnh báo "WAF block tăng đột biến" trên web01 (nginx + ModSecurity v3 + OWASP CRS). Bạn SSH vào để điều tra.

```term
title: admin@web01: ~ — ssh (điều tra WAF)
prompt: admin@web01:~$
> sudo tail -n 4 /var/log/nginx/access.log
198.51.100.23 - - [15/Dec/2026:02:13:58 +0700] "GET /products?id=12 HTTP/1.1" 200 5123 "-" "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
~ 203.0.113.9 - - [15/Dec/2026:02:14:01 +0700] "GET /products?id=12%27%20UNION%20SELECT%20username,password%20FROM%20users--%20 HTTP/1.1" 403 548 "-" "sqlmap/1.8.4#stable (https://sqlmap.org)"
~ 203.0.113.9 - - [15/Dec/2026:02:14:01 +0700] "GET /products?id=12%20AND%201=1 HTTP/1.1" 403 548 "-" "sqlmap/1.8.4#stable (https://sqlmap.org)"
198.51.100.40 - - [15/Dec/2026:02:14:03 +0700] "GET /cart HTTP/1.1" 200 2210 "-" "Mozilla/5.0 (iPhone; CPU iPhone OS 17_5)"
!! Đọc theo cột: **IP nguồn** · thời gian · **request** (`%27` = dấu `'`, `%20` = dấu cách) · **mã trạng thái** (403 = WAF chặn) · kích thước · **User-Agent**. Dấu hiệu tấn công: `UNION SELECT` + UA `sqlmap` (tool tự động).
> sudo grep 203.0.113.9 /var/log/nginx/error.log | tail -n 2
~ 2026/12/15 02:14:01 [error] 812#812: *4411 [client 203.0.113.9] ModSecurity: Access denied with code 403 (phase 2). Matched "Operator `DetectSQLi' with parameter `' against variable `ARGS:id' (Value: `12' UNION SELECT username,password FROM users-- ') [file "/etc/nginx/modsec/crs/rules/REQUEST-942-APPLICATION-ATTACK-SQLI.conf"] [id "942100"] [msg "SQL Injection Attack Detected via libinjection"] [severity "CRITICAL"] [tag "attack-sqli"] [tag "paranoia-level/1"]
2026/12/15 02:14:01 [error] 812#812: *4411 [client 203.0.113.9] ModSecurity: Access denied with code 403 (phase 2). [file "/etc/nginx/modsec/crs/rules/REQUEST-949-BLOCKING-EVALUATION.conf"] [id "949110"] [msg "Inbound Anomaly Score Exceeded (Total Score: 10)"] [severity "CRITICAL"]
!! 3 trường phải đọc được trong log ModSecurity: **`id`** (942100 = nhóm 942xxx là SQLi), **`msg`** (mô tả), **`ARGS:id`** (tham số bị tiêm). Dòng 949110 cho biết request bị chặn vì **tổng điểm bất thường ≥ ngưỡng** (mặc định 5) — CRS chấm điểm rồi mới chặn (anomaly scoring).
> sudo grep -c 203.0.113.9 /var/log/nginx/access.log
1874
!! 1 874 request từ một IP trong vài phút → quét tự động. WAF đã chặn từng request, nhưng nên **chặn hẳn IP ở tầng mạng** cho nhẹ máy chủ.
> sudo nft add element inet filter blocklist { 203.0.113.9 timeout 24h }
> sudo nft list set inet filter blocklist
table inet filter {
	set blocklist {
		type ipv4_addr
		flags timeout
~		elements = { 203.0.113.9 timeout 1d expires 23h59m56s }
	}
}
!! Set có `timeout` → tự gỡ sau 24h, tránh chặn vĩnh viễn nhầm IP động. Tiếp theo: kiểm tra mã nguồn `/products` có dùng **prepared statement** không (WAF chỉ là lớp chắn tạm — virtual patching).
= Quy trình đọc log WAF: access.log (ai, gì, mã 403?) → error.log/audit log (luật nào, tham số nào) → quyết định: chặn IP / sửa code / thêm ngoại lệ nếu là false positive.
```

Tình huống 2: bộ phận kiểm thử báo "trang thiếu header bảo mật, lộ phiên bản nginx". Bạn sửa cấu hình và kiểm tra lại.

```term
title: admin@web01: ~ — cứng hoá header nginx
prompt: admin@web01:~$
> curl -sI https://shop.example.com | head -n 4
HTTP/2 200
~server: nginx/1.24.0
content-type: text/html; charset=UTF-8
!! Trước khi sửa: lộ **phiên bản** nginx (giúp kẻ tấn công tra CVE) và **không có** header bảo mật nào.
> sudo nano /etc/nginx/snippets/security.conf
server_tokens off;
add_header X-Frame-Options "SAMEORIGIN" always;
add_header X-Content-Type-Options "nosniff" always;
add_header Content-Security-Policy "default-src 'self'; frame-ancestors 'self'" always;
add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;
add_header Referrer-Policy "strict-origin-when-cross-origin" always;
!! `always` = gửi header cả với trang lỗi 4xx/5xx. Nhớ `include snippets/security.conf;` trong khối `server {}`.
> sudo nginx -t
nginx: the configuration file /etc/nginx/nginx.conf syntax is ok
nginx: configuration file /etc/nginx/nginx.conf test is successful
!! **Luôn `nginx -t` trước khi reload** — cấu hình sai mà reload/restart có thể làm sập web.
> sudo systemctl reload nginx
> curl -sI https://shop.example.com | grep -iE "server|x-frame|nosniff|content-security|strict-transport"
~server: nginx
x-frame-options: SAMEORIGIN
x-content-type-options: nosniff
content-security-policy: default-src 'self'; frame-ancestors 'self'
strict-transport-security: max-age=31536000; includeSubDomains
!! `server: nginx` không còn số phiên bản = `server_tokens off` đã có hiệu lực. Muốn chấm điểm tổng thể: dùng Mozilla Observatory / securityheaders.com.
= Mẫu thao tác chuẩn khi đổi cấu hình: kiểm tra hiện trạng → sửa → test cú pháp → reload (không restart) → kiểm tra lại từ phía client.
```

'''

TERM06 = '''
### 🖥️ Mô phỏng thao tác thực tế trên switch Cisco & Linux (bấm ▶ để gõ từng lệnh)
Tình huống: người dùng VLAN 10 báo "mạng chậm, thỉnh thoảng thấy lưu lượng lạ". Bạn console vào switch truy cập SW-ACC1 (Catalyst, IOS).

```term
title: SW-ACC1 — console (phát hiện MAC flooding)
prompt: SW-ACC1#
> show mac address-table count

Mac Entries for Vlan 10:
---------------------------
Dynamic Address Count  : 8189
Static  Address Count  : 0
~Total Mac Addresses    : 8189

~Total Mac Address Space Available: 0
!! Bảng CAM **đầy (Space Available: 0)** → switch không học thêm MAC được và phải **flood** khung ra mọi cổng như hub → kẻ tấn công nghe lén được. Đây là dấu hiệu MAC flooding (tool kiểu `macof`).
> show mac address-table interface GigabitEthernet0/5 | count dynamic
~Number of lines which match regexp = 8176
!! Gần như toàn bộ MAC đến từ **một cổng Gi0/5** — một máy tính bình thường chỉ có 1 MAC (thêm 1 nếu có IP phone). Thủ phạm nằm sau Gi0/5.
= Dấu hiệu MAC flooding: bảng CAM đầy + hàng nghìn MAC trên một cổng access.
```

```term
title: SW-ACC1 — console (bật Port Security)
prompt: SW-ACC1#
> configure terminal
Enter configuration commands, one per line.  End with CNTL/Z.
prompt: SW-ACC1(config)#
> interface GigabitEthernet0/5
prompt: SW-ACC1(config-if)#
> switchport mode access
> switchport port-security
> switchport port-security maximum 2
> switchport port-security violation restrict
> switchport port-security mac-address sticky
!! `maximum 2` = PC + IP phone. `restrict` = **bỏ khung lạ + ghi log + tăng bộ đếm**, cổng vẫn sống (`shutdown` mặc định sẽ err-disable cả cổng; `protect` bỏ khung nhưng **không** log). `sticky` = tự học MAC hợp lệ rồi ghi vào running-config.
prompt: SW-ACC1#
> end
> show port-security interface GigabitEthernet0/5
~Port Security              : Enabled
~Port Status                : Secure-up
~Violation Mode             : Restrict
Aging Time                 : 0 mins
Aging Type                 : Absolute
SecureStatic Address Aging : Disabled
Maximum MAC Addresses      : 2
Total MAC Addresses        : 2
Configured MAC Addresses   : 0
Sticky MAC Addresses       : 2
Last Source Address:Vlan   : 02a1.7c3e.91f0:10
~Security Violation Count   : 1342
!! **Violation Count tăng liên tục** = kẻ tấn công vẫn đang phát MAC giả nhưng đã bị chặn. `Last Source Address` cho biết MAC giả gần nhất.
> copy running-config startup-config
Destination filename [startup-config]?
Building configuration...
[OK]
!! Quên bước này thì **khởi động lại switch là mất cấu hình** (kể cả MAC sticky).
= Thứ tự: access mode → bật port-security → giới hạn số MAC → chọn chế độ vi phạm → kiểm tra bằng `show port-security` → lưu cấu hình.
```

```term
title: SW-ACC1 — console (đọc log vi phạm & cổng err-disabled)
prompt: SW-ACC1#
> show logging | include PSECURE|ERR_DISABLE|UPDOWN
~*Dec 15 02:31:07.114: %PORT_SECURITY-2-PSECURE_VIOLATION: Security violation occurred, caused by MAC address 3c52.82aa.0f11 on port GigabitEthernet0/9.
~*Dec 15 02:31:07.118: %PM-4-ERR_DISABLE: psecure-violation error detected on Gi0/9, putting Gi0/9 in err-disable state
*Dec 15 02:31:08.121: %LINEPROTO-5-UPDOWN: Line protocol on Interface GigabitEthernet0/9, changed state to down
*Dec 15 02:31:09.118: %LINK-3-UPDOWN: Interface GigabitEthernet0/9, changed state to down
!! Đọc thông điệp Cisco: `%FACILITY-SEVERITY-MNEMONIC`. Mức **0–7, số càng nhỏ càng nghiêm trọng** (2 = critical, 4 = warning, 5 = notification). Gi0/9 dùng chế độ mặc định `shutdown` nên bị **err-disable** khi có người cắm máy lạ.
> show interfaces status err-disabled

Port      Name               Status       Reason               Err-disabled Vlans
~Gi0/9     PHONG-KE-TOAN      err-disabled psecure-violation
> configure terminal
prompt: SW-ACC1(config)#
> errdisable recovery cause psecure-violation
> errdisable recovery interval 300
!! Tự mở lại cổng sau 300 giây. Cách thủ công (sau khi đã gỡ thiết bị lạ): `interface Gi0/9` → `shutdown` → `no shutdown`.
= Cổng "tự nhiên chết" sau khi ai đó cắm máy/switch lạ → nghĩ ngay tới err-disabled; xem `Reason` để biết tính năng nào đã tắt cổng (psecure-violation, bpduguard, arp-inspection…).
```

```term
title: SW-ACC1 — console (ARP spoofing bị DAI chặn)
prompt: SW-ACC1#
> show logging | include DAI
~*Dec 15 03:02:44.551: %SW_DAI-4-DHCP_SNOOPING_DENY: 1 Invalid ARPs (Res) on Gi0/7, vlan 10.([5c26.0a11.22bb/10.10.10.1/0011.2233.4455/10.10.10.25/03:02:44 UTC Tue Dec 15 2026])
!! Trong ngoặc: **MAC gửi / IP tự nhận / MAC đích / IP đích**. Máy ở Gi0/7 (MAC 5c26.0a11.22bb) **tự nhận là 10.10.10.1 — gateway** → ARP spoofing để làm man-in-the-middle. DAI so với bảng DHCP snooping, thấy không khớp nên drop.
> show ip dhcp snooping binding
MacAddress          IpAddress        Lease(sec)  Type           VLAN  Interface
------------------  ---------------  ----------  -------------  ----  --------------------
~5C:26:0A:11:22:BB   10.10.10.57      84211       dhcp-snooping   10    GigabitEthernet0/7
00:11:22:33:44:55   10.10.10.25      86012       dhcp-snooping   10    GigabitEthernet0/3
Total number of bindings: 2
!! Bảng binding nói MAC 5c26.… thực ra được cấp **10.10.10.57** → bằng chứng giả mạo. Vì vậy **DAI phụ thuộc DHCP snooping**: không có bảng binding thì DAI không có gì để đối chiếu.
> show ip arp inspection statistics vlan 10

 Vlan      Forwarded        Dropped     DHCP Drops      ACL Drops
 ----      ---------        -------     ----------      ---------
~   10          15230            412            412              0
= DAI log mức 4 (warning) không tự tắt cổng; nếu ARP tràn có thể giới hạn `ip arp inspection limit rate 15` trên cổng access.
```

Ở tầng máy chủ Linux, cùng tư duy "phát hiện trong log → chặn tự động":

```term
title: root@srv01: ~ — SSH brute-force & fail2ban
prompt: root@srv01:~#
> tail -n 4 /var/log/auth.log
~Dec 15 03:15:02 srv01 sshd[23110]: Failed password for invalid user admin from 192.0.2.77 port 51544 ssh2
~Dec 15 03:15:04 srv01 sshd[23112]: Failed password for invalid user oracle from 192.0.2.77 port 51602 ssh2
~Dec 15 03:15:06 srv01 sshd[23114]: Failed password for root from 192.0.2.77 port 51660 ssh2
Dec 15 03:15:06 srv01 sshd[23114]: Connection closed by authenticating user root 192.0.2.77 port 51660 [preauth]
!! Đoán mật khẩu với nhiều username phổ biến (admin, oracle, root), cách nhau ~2 giây → brute-force tự động.
> grep "Failed password" /var/log/auth.log | awk '{print $(NF-3)}' | sort | uniq -c | sort -rn | head -n 3
   2391 192.0.2.77
     41 198.51.100.200
      2 10.0.0.15
!! Đếm số lần đăng nhập sai theo IP. `$(NF-3)` = trường thứ 4 tính từ cuối dòng (chính là IP).
> fail2ban-client status sshd
Status for the jail: sshd
|- Filter
|  |- Currently failed:	3
|  |- Total failed:	2434
|  `- File list:	/var/log/auth.log
`- Actions
   |- Currently banned:	2
   |- Total banned:	17
~   `- Banned IP list:	192.0.2.77 198.51.100.200
!! fail2ban đọc log → IP sai quá `maxretry` lần trong `findtime` thì bị cấm `bantime` giây (thêm luật firewall). Gỡ nhầm: `fail2ban-client set sshd unbanip <IP>`.
= Chặn tận gốc: tắt đăng nhập bằng mật khẩu (`PasswordAuthentication no`), chỉ dùng SSH key, `PermitRootLogin no`; fail2ban chỉ là lớp bổ sung.
```

'''

THEORY = {
    # ===================== Đề 04 – WAF & An toàn Web =====================
    'vcs04': (
        '::note 🔑 Giải nghĩa nhanh (đọc 30 giây, không hàn lâm)\n'
        '- **WAF** = "bảo vệ cổng" đọc từng yêu cầu web; thấy dấu hiệu tấn công thì chặn lại.\n'
        '- **OWASP CRS** = bộ "luật mẫu" cài sẵn cho bảo vệ đó (biết mặt các chiêu tấn công phổ biến).\n'
        '- **Paranoia Level** = mức "đa nghi" của bảo vệ: càng cao càng soi gắt → bắt được nhiều hơn nhưng dễ **bắt nhầm người lành**.\n'
        '- **Dương tính giả** = chặn nhầm khách thật (phiền khách, hại uy tín).\n'
        '- **Prepared statement** = cách viết câu lệnh tách "dữ liệu" khỏi "lệnh" → hacker không chèn lệnh vào được.\n'
        '- **Header** = mấy dòng thông tin đi kèm mỗi phản hồi web; trình duyệt đọc để biết "quy tắc an toàn" của trang.\n'
        '- **CSP** = một header kiểu "chỉ cho phép chạy script từ nơi tôi tin" → chặn script lạ (XSS).\n'
        '::\n'
        '\n'
        '### 1) WAF là gì & đặt ở đâu\n'
        '- **WAF** (Web Application Firewall) lọc ở **tầng ứng dụng (L7)**: đọc nội dung HTTP để chặn '
        'SQLi, XSS, path traversal… — khác tường lửa L3/L4 chỉ lọc theo IP/cổng.\n'
        '- Thường triển khai kiểu **reverse proxy** và phải **terminate TLS** (giải mã HTTPS) tại/trước WAF '
        'mới đọc được dữ liệu tầng ứng dụng. WAF là **một lớp**, KHÔNG thay thế việc viết mã an toàn.\n'
        '\n'
        '```topo\n'
        '# Vị trí WAF: reverse proxy, phải giải mã TLS\n'
        '🌐 Client ; người dùng & kẻ tấn công\n'
        '-- HTTPS :443 | gửi request | TLS terminate\n'
        '🛡️ WAF+CRS ; đọc HTTP, chấm điểm anomaly\n'
        '-- HTTP nội bộ | đã giải mã | chuyển tiếp\n'
        '🖥️ Web app ; máy chủ ứng dụng\n'
        '```\n'
        '\n'
        '### 2) OWASP CRS, Paranoia Level & Anomaly Scoring\n'
        '- **OWASP CRS** (Core Rule Set): bộ luật WAF mã nguồn mở, chuẩn cho ModSecurity, chặn mẫu OWASP Top 10.\n'
        '- **Anomaly scoring** (mặc định): mỗi luật khớp **cộng điểm**; chặn khi **tổng điểm ≥ ngưỡng inbound** '
        '(khuyến nghị mặc định **5**). Khác *traditional* (chặn ngay luật đầu tiên khớp).\n'
        '- **Paranoia Level (PL1→PL4)** điều khiển **SỐ LƯỢNG luật bật**. Theo tài liệu CRS, **PL và ngưỡng ĐỘC LẬP**: '
        'PL quyết định bật bao nhiêu luật, ngưỡng quyết định cần bao nhiêu điểm để chặn. Tăng PL (giữ ngưỡng 5) → '
        'bắt nhiều biến thể hơn nhưng **gần như chắc chắn thêm dương tính giả**.\n'
        '\n'
        '```steps\n'
        '# Triển khai WAF an toàn (tránh chặn nhầm khách)\n'
        'Bật DetectionOnly: chỉ ghi log, chưa chặn\n'
        'Thu log traffic thật, lọc dương tính giả\n'
        'Thêm rule exclusion theo path/param/rule-id\n'
        'Chuyển sang chế độ chặn (blocking)\n'
        'Cập nhật CRS định kỳ + virtual patching khi có CVE\n'
        '```\n'
        '\n'
        '**Ví dụ – thử WAF thật trên CRS Sandbox** (gửi payload, xem luật nào khớp):\n'
        '```bash\n'
        'curl -s "https://sandbox.coreruleset.org/?q=1\' OR \'1\'=\'1" \\\n'
        '  -H "x-format-output: txt-matched-rules" \\\n'
        '  -H "x-crs-paranoia-level: 1"\n'
        '# → trả về rule ID đã khớp, vd 942100 (SQLi). Đổi paranoia-level 1→4 để thấy khác biệt.\n'
        '```\n'
        '\n'
        '### 3) OWASP Top 10 (bản 2021)\n'
        '- **A01 Broken Access Control** (gồm **IDOR**) · **A02 Cryptographic Failures** · '
        '**A03 Injection** (SQLi, command, XSS) → phòng bằng **tham số hoá** + **escape đầu ra**.\n'
        '- **A04 Insecure Design** · **A05 Security Misconfiguration** · **A06 Vulnerable & Outdated Components** (**CVE** chưa vá).\n'
        '- **A07 Auth Failures** · **A08 Integrity Failures** · **A09 Logging & Monitoring Failures** · **A10 SSRF**.\n'
        '- **XSS** chống bằng escape, **CSP**, cookie **HttpOnly**; **CSRF** chống bằng token/SameSite.\n'
        '\n'
        '### 4) Nhận diện tấn công qua access log\n'
        '**Ví dụ – chuỗi dò quét rồi khai thác SQLi** (đọc từ trên xuống):\n'
        '```bash\n'
        '203.0.113.9 - - [10/Oct/2025:14:03:01] "GET /product?id=10 AND 1=1 HTTP/1.1" 200\n'
        '203.0.113.9 - - [10/Oct/2025:14:03:05] "GET /product?id=-1 UNION SELECT user,pass FROM users-- " 200\n'
        '```\n'
        "- `' OR 1=1`, `UNION SELECT` → **SQL Injection** · `../../../../etc/passwd` → **Path Traversal** · "
        '`;cat`, `| whoami` → **OS Command Injection** · `<img onerror=…document.cookie>` → **XSS**.\n'
        '- Nhiều `POST /login` một dải IP, nhiều username → **brute-force / credential stuffing**.\n'
        '\n'
        '### 5) Vận hành & tinh chỉnh theo SLA\n'
        '- **Dương tính giả** = chặn nhầm khách (phá SLA khả dụng); **âm tính giả** = bỏ sót tấn công → tinh chỉnh là **cân bằng**.\n'
        '- Gặp FP → **rule exclusion có mục tiêu** (path/param/rule-id); KHÔNG tắt cả luật, KHÔNG hạ PL toàn hệ.\n'
        '- **Phối hợp WAF + chống DDoS + rate limit**; log đầy đủ để điều tra.\n'
        '\n'
        '### 6) 🛡️ Tấn công → Phòng thủ: tính năng & lệnh\n'
        'Nguyên tắc: **vá đúng gốc rễ ở ứng dụng**, WAF/header chỉ là lớp phòng thủ bổ sung (defense-in-depth). Lệnh minh hoạ nginx / ModSecurity / HTTP header.\n'
        '\n'
        '| Tấn công | Biện pháp gốc rễ | Lớp bổ sung | Lệnh/ví dụ |\n'
        '| --- | --- | --- | --- |\n'
        '| SQL Injection | **Prepared statement** (tham số hoá) | WAF CRS 942xxx | `SecRuleEngine On`; dùng truy vấn `?` thay vì nối chuỗi |\n'
        '| XSS | **Escape/encode đầu ra** | **CSP** + cookie **HttpOnly** | `add_header Content-Security-Policy "default-src \'self\'";` |\n'
        '| CSRF | **Anti-CSRF token** | cookie **SameSite** | `Set-Cookie: session=…; SameSite=Strict; HttpOnly` |\n'
        '| Path traversal | **Chuẩn hoá + allowlist đường dẫn** | WAF CRS 930xxx | không nối trực tiếp input vào `open()`; kiểm tra `realpath` |\n'
        '| Brute-force login | **Rate limit + lockout** | MFA/CAPTCHA | `limit_req_zone $binary_remote_addr zone=login:10m rate=10r/s;` |\n'
        '| Lộ banner/thông tin | **Ẩn phiên bản** | trang lỗi gọn | `server_tokens off;` |\n'
        '| Clickjacking | **Chặn nhúng iframe** | — | `add_header X-Frame-Options "SAMEORIGIN";` (hoặc CSP `frame-ancestors`) |\n'
        '\n'
        '**Thấy tận mắt — khi WAF chặn một SQLi, kẻ tấn công nhận trang:**\n'
        '```svg\n'
        '<svg viewBox="0 0 560 206" xmlns="http://www.w3.org/2000/svg" style="width:100%;max-width:560px">\n'
        '  <rect x="8" y="8" width="544" height="190" rx="10" fill="#f1f5f9" stroke="#334155"/>\n'
        '  <rect x="8" y="8" width="544" height="32" rx="10" fill="#e2e8f0"/>\n'
        '  <circle cx="28" cy="24" r="5" fill="#ef4444"/><circle cx="46" cy="24" r="5" fill="#f59e0b"/><circle cx="64" cy="24" r="5" fill="#22c55e"/>\n'
        '  <rect x="84" y="14" width="456" height="20" rx="10" fill="#f8fafc" stroke="#cbd5e1"/>\n'
        '  <text x="96" y="28" style="fill:#64748b;font:11px monospace">https://shop.example.com/item?id=1 OR 1=1</text>\n'
        '  <text x="280" y="92" text-anchor="middle" style="font:38px sans-serif">🛡️</text>\n'
        '  <text x="280" y="122" text-anchor="middle" style="fill:#b91c1c;font:700 20px sans-serif">403 Forbidden</text>\n'
        '  <text x="280" y="146" text-anchor="middle" style="fill:#334155;font:13px sans-serif">Yêu cầu bị Tường lửa Ứng dụng Web (WAF) chặn</text>\n'
        '  <text x="280" y="172" text-anchor="middle" style="fill:#64748b;font:11px monospace">Rule ID 942100 · SQL Injection · Mã sự cố 7F3A-9C21</text>\n'
        '</svg>\n'
        '```\n'
        '**Và cảnh báo lập trình viên thấy trong Console khi CSP chặn script lạ (một XSS bị ngăn):**\n'
        '```svg\n'
        '<svg viewBox="0 0 560 140" xmlns="http://www.w3.org/2000/svg" style="width:100%;max-width:560px">\n'
        '  <rect x="8" y="8" width="544" height="124" rx="8" fill="#0b1220" stroke="#334155"/>\n'
        '  <rect x="8" y="8" width="544" height="26" rx="8" fill="#111827"/>\n'
        '  <text x="22" y="26" style="fill:#93c5fd;font:600 12px sans-serif">DevTools — Console</text>\n'
        '  <text x="22" y="58" style="fill:#f87171;font:12px monospace">Refused to execute inline script because it</text>\n'
        '  <text x="22" y="76" style="fill:#f87171;font:12px monospace">violates the Content-Security-Policy directive:</text>\n'
        '  <text x="22" y="94" style="fill:#fca5a5;font:12px monospace">script-src self</text>\n'
        '  <text x="22" y="120" style="fill:#94a3b8;font:11px sans-serif">→ Trình duyệt vừa chặn một script lạ (XSS bị CSP ngăn).</text>\n'
        '</svg>\n'
        '```\n'
        '\n'
        '::note Mở rộng — nhóm header bảo mật & tính năng "họ hàng"\n'
        '- **Bộ header bảo mật** thường đi cùng nhau: `Content-Security-Policy` (chống XSS/nguồn lạ), `X-Content-Type-Options: nosniff` (chống MIME sniffing), `X-Frame-Options`/`frame-ancestors` (clickjacking), `Strict-Transport-Security` (HSTS — ép HTTPS).\n'
        '- **Cookie an toàn** cần cả ba thuộc tính: `HttpOnly` (JS không đọc được), `Secure` (chỉ gửi qua HTTPS), `SameSite` (giảm CSRF).\n'
        '- **ModSecurity SecRuleEngine** có 3 trạng thái: `On` (chặn), `DetectionOnly` (chỉ log — để tinh chỉnh), `Off`. Gặp dương tính giả → **rule exclusion có mục tiêu** (`SecRuleRemoveById`/`ctl:ruleRemoveTargetById`) chứ không tắt cả luật hay hạ Paranoia Level toàn hệ.\n'
        '- **WAF không thay thế secure coding**: dù có WAF, vẫn phải tham số hoá truy vấn và escape đầu ra — WAF chỉ mua thời gian (virtual patching).\n'
        '::\n'
        '\n' + TERM04 +
        '### 🖥️ Xem giao diện & thử thao tác\n'
        '- [OWASP CRS Sandbox](https://sandbox.coreruleset.org) — gửi payload thật, xem luật WAF khớp (đừng gửi dữ liệu nhạy cảm).\n'
        '- [OWASP Juice Shop (demo)](https://demo.owasp-juice.shop) — ứng dụng cố tình có lỗ hổng để thử khai thác an toàn.\n'
        '- [OWASP Top 10](https://owasp.org/Top10/) · [OWASP CRS Docs](https://coreruleset.org/docs/) — tài liệu gốc.\n'
        '\n'
        '> Nguồn: OWASP Top 10 (2021); OWASP Core Rule Set – Paranoia Levels & Anomaly Scoring; OWASP ModSecurity.'
    ),

    # ===================== Đề 05 – DDoS & Giảm thiểu =====================
    'vcs05': (
        '### 1) Phân loại DDoS (3 nhóm — theo Cloudflare)\n'
        '- **Volumetric (thể tích)** – ngập **băng thông**, đo bằng **bit/giây (bps)**; vd UDP flood, phần lớn dùng amplification.\n'
        '- **Protocol (L3/L4)** – cạn **tài nguyên** thiết bị (firewall/LB/bảng kết nối), đo bằng **gói/giây (pps)**; vd **SYN flood**.\n'
        '- **Application (L7)** – nhắm tầng sinh trang, đo bằng **request/giây (rps)**; vd **HTTP flood**. Thực tế hay gặp **đa hướng**.\n'
        '\n'
        '### 2) Kỹ thuật tiêu biểu\n'
        '```seq\n'
        '# Tấn công khuếch đại qua phản xạ (reflection)\n'
        'actors: K=Kẻ tấn công | S=Server UDP mở | V=Nạn nhân\n'
        'K -> S : truy vấn NHỎ, giả IP nguồn = V\n'
        'S --> V : phản hồi RẤT LỚN\n'
        'why: hệ số khuếch đại BAF = kích thước phản hồi / truy vấn\n'
        '```\n'
        '- **SYN flood**: gửi ồ ạt SYN bỏ dở bắt tay TCP → cạn bảng kết nối nửa mở; chống bằng **SYN cookies**.\n'
        '- **Slowloris (L7)**: mở nhiều kết nối, gửi nhỏ giọt giữ chúng mở → cạn worker, lưu lượng rất thấp.\n'
        '- **HTTP flood (L7)**: request trông hợp lệ, tần suất cao → **khó lọc** vì giống người dùng thật.\n'
        '- **DNS water-torture**: flood tên miền con ngẫu nhiên → resolver không cache được.\n'
        '\n'
        '### 3) Hạ tầng giảm thiểu\n'
        '```topo\n'
        '# Đường giảm thiểu: scrubbing + anycast\n'
        '🌊 Lưu lượng ; gồm cả tấn công\n'
        '-- chuyển hướng | qua BGP/DNS | \n'
        '🧽 Scrubbing ; lọc gói xấu, nhiều PoP anycast\n'
        '-- traffic sạch | | tới gốc\n'
        '🖥️ Dịch vụ gốc ; origin được bảo vệ\n'
        '```\n'
        '- **Anycast**: cùng IP từ nhiều PoP → phân tán & hấp thụ thể tích. **CDN**: cache biên, giảm tải gốc.\n'
        '- **Always-on** (luôn bật, tức thì) vs **On-demand** (bật khi bị tấn công, có độ trễ).\n'
        '- BGP: **RTBH** (blackhole — vứt bỏ mọi lưu lượng tới IP nạn nhân) · **BGP Flowspec** (lọc chọn lọc, mịn hơn).\n'
        '- Lớp L7: **rate limit theo đặc trưng request**, **JS challenge**, **GeoIP/IP reputation**; phân biệt **flash crowd** (đỉnh tải THẬT).\n'
        '\n'
        '### 4) Phân tích & ứng phó\n'
        '**Ví dụ – tìm IP bất thường (top-talker) trong access log:**\n'
        '```bash\n'
        "awk '{print $1}' access.log | sort | uniq -c | sort -rn | head\n"
        '#   12488 45.9.20.11      ← 1 IP chiếm áp đảo → nghi flood\n'
        '#     420 203.0.113.7\n'
        '```\n'
        '- **TTM** (time-to-mitigate) = thời gian tới khi biện pháp giảm thiểu có hiệu lực — chỉ số SLA quan trọng.\n'
        '- Vòng đời ứng phó (NIST): **Chuẩn bị → Phát hiện & Phân tích → Ngăn chặn/Diệt trừ/Khôi phục → Hậu sự cố**. '
        'Vượt dung lượng cục bộ → chuyển hướng qua scrubbing/upstream; báo cáo khách hàng; **diễn tập (drill)** định kỳ.\n'
        '\n'
        '### 🖥️ Xem giao diện & dữ liệu thực tế\n'
        '- [Cloudflare Radar](https://radar.cloudflare.com) — bảng theo dõi tấn công & lưu lượng Internet thời gian thực.\n'
        '- [Cloudflare – Chống DDoS](https://www.cloudflare.com/learning/ddos/how-to-prevent-ddos-attacks/) — tài liệu học.\n'
        '\n'
        '> Nguồn: Cloudflare Learning Center (volumetric/protocol/application · amplification factor); NIST SP 800-61.'
    ),

    # ============ Đề 06 – Linux, Web, Ảo hóa & Cloud ============
    'vcs06': (
        '### 1) Gia cố máy chủ Linux\n'
        '- Giảm bề mặt tấn công: **tắt dịch vụ không dùng**, **least privilege**, dùng **sudo** (có log) thay root, '
        '**quản lý bản vá (patching)** kịp thời.\n'
        '- SSH: **khoá public key**, tắt đăng nhập mật khẩu, **fail2ban**; log ở `/var/log/auth.log` hoặc `/var/log/secure`.\n'
        '- Chống SYN flood ở kernel: `net.ipv4.tcp_syncookies=1`.\n'
        '\n'
        '**Ví dụ – xem cổng đang lắng nghe + tiến trình:**\n'
        '```bash\n'
        '$ ss -tlnp\n'
        'State  Recv-Q  Local Address:Port   Process\n'
        'LISTEN 0       0.0.0.0:22           users:(("sshd",pid=712))\n'
        'LISTEN 0       0.0.0.0:443          users:(("nginx",pid=980))\n'
        '```\n'
        '\n'
        '### 2) Máy chủ web (nginx / apache)\n'
        '**Ví dụ – nginx: giới hạn tốc độ & kết nối, ẩn banner:**\n'
        '```nginx\n'
        'limit_req_zone $binary_remote_addr zone=api:10m rate=10r/s;\n'
        'server {\n'
        '  server_tokens off;                       # ẩn phiên bản\n'
        '  location /api/ {\n'
        '    limit_req  zone=api burst=20 nodelay;  # chặn flood L7\n'
        '    limit_conn addr 10;                    # tối đa 10 kết nối/IP\n'
        '  }\n'
        '}\n'
        '```\n'
        '- **TLS an toàn**: bật TLS 1.2/1.3, tắt SSLv3/TLS 1.0-1.1 và cipher yếu, ưu tiên forward secrecy.\n'
        '- Quyền **document root**: web không được ghi, không `777`; chạy bằng user riêng ít quyền.\n'
        '\n'
        '### 3) Ảo hóa VMware (vSphere)\n'
        '```topo\n'
        '# Cụm vSphere: vCenter quản trị, HA/DRS/vMotion\n'
        '🎛️ vCenter ; quản trị tập trung\n'
        '-- quản lý | | \n'
        '🖥️ ESXi-1 ; hypervisor chạy VM\n'
        '-- vMotion | VM chạy di chuyển | mạng riêng\n'
        '🖥️ ESXi-2 ; hypervisor chạy VM\n'
        '-- SAN/NFS | | datastore chung\n'
        '💾 Lưu trữ ; snapshot ≠ backup\n'
        '```\n'
        '- **ESXi**: hypervisor bare-metal; **vCenter**: quản trị tập trung. **vMotion**: di chuyển VM đang chạy không gián đoạn '
        '(tách mạng riêng). **HA**: khởi động lại VM khi host chết. **DRS**: cân bằng tải bằng vMotion.\n'
        '- **Snapshot** = ảnh trạng thái để quay lui, **KHÔNG phải backup** (để lâu phình đĩa). Cảnh giác **VM sprawl**.\n'
        '\n'
        '### 4) Cloud, Docker & Container\n'
        '**Ví dụ – chạy container ít quyền + giới hạn tài nguyên:**\n'
        '```bash\n'
        'docker run --read-only --cap-drop=ALL \\\n'
        '  --memory=512m --cpus=1 --pids-limit=100 myapp:1.2\n'
        '```\n'
        '- **Container** chia sẻ kernel host (nhẹ hơn VM), cô lập bằng **namespace & cgroups**; **không chạy privileged**.\n'
        '- **Secrets** (khoá/mật khẩu): không hard-code, không in log → dùng kho bí mật (Vault/Secrets Manager), xoay vòng.\n'
        '- **IaC** để tái lập & soát lỗi; **shared responsibility** (khách lo dữ liệu/cấu hình/truy cập). '
        'Rủi ro lộ dữ liệu phổ biến nhất = **cấu hình sai** (bucket công khai).\n'
        '\n'
        '### 5) 🛡️ Tấn công → Phòng thủ: tính năng & lệnh\n'
        'Nguyên tắc chọn biện pháp: **khớp đúng lớp và đúng gốc rễ** của tấn công. Dưới đây là ánh xạ cho hạ tầng mạng/máy chủ (lệnh minh hoạ Cisco IOS / Linux).\n'
        '\n'
        '**Lớp 2 – switch (gia cố cổng truy nhập):**\n'
        '| Tấn công | Nguyên lý | Biện pháp | Lệnh minh hoạ |\n'
        '| --- | --- | --- | --- |\n'
        '| MAC flooding | tràn bảng CAM → switch phát tràn, nghe lén | **Port Security** | `switchport port-security` · `… maximum 2` · `… violation restrict` · `… mac-address sticky` |\n'
        '| ARP spoofing | ARP giả → MITM | **Dynamic ARP Inspection** | `ip arp inspection vlan 10` (cần DHCP snooping) |\n'
        '| DHCP spoofing / starvation | DHCP server giả / vét IP | **DHCP Snooping** | `ip dhcp snooping` · `ip dhcp snooping vlan 10` · `ip dhcp snooping trust` (cổng uplink) |\n'
        '| STP attack (chiếm root) | gửi BPDU giả | **BPDU Guard + Root Guard** | `spanning-tree bpduguard enable` · `spanning-tree guard root` |\n'
        '| VLAN hopping | DTP / double-tagging | **tắt DTP, đổi native VLAN** | `switchport mode access` · `switchport nonegotiate` · `switchport trunk native vlan 999` |\n'
        '| Thiết bị trái phép | cắm vào cổng | **802.1X + IP Source Guard** | `dot1x port-control auto` · `ip verify source` |\n'
        '\n'
        '**Máy chủ / host:**\n'
        '| Tấn công | Biện pháp | Lệnh minh hoạ |\n'
        '| --- | --- | --- |\n'
        '| Brute-force SSH | khoá public key + **fail2ban** | `PasswordAuthentication no` (sshd_config) · bật jail `sshd` |\n'
        '| Cổng/dịch vụ thừa | **tường lửa host** | `ufw default deny incoming` · `nft add rule …` |\n'
        '| SYN flood | **SYN cookies** | `sysctl -w net.ipv4.tcp_syncookies=1` |\n'
        '| Thoát container | **giảm quyền** | `docker run --cap-drop=ALL --read-only --pids-limit=100` |\n'
        '\n'
        '::note Mở rộng — các tính năng "họ hàng" nên biết cùng lúc\n'
        '- **Bộ ba dựa trên DHCP Snooping**: DHCP Snooping dựng *bảng binding* → **DAI** (lọc ARP) và **IP Source Guard** (lọc IP nguồn) đều dùng chung bảng này. Bật DHCP Snooping trước là điều kiện tiên quyết.\n'
        '- **Port Security** có 3 chế độ vi phạm: `protect` (lặng lẽ bỏ gói), `restrict` (bỏ gói + log/counter), `shutdown` (err-disable cổng — mặc định). Và tuỳ chọn `sticky` để tự ghim MAC đã học.\n'
        '- **Bảo vệ STP** gồm nhiều lớp: `bpduguard` (cổng access), `guard root` (giữ root), `loopguard`, `bpdufilter` — chọn theo vai trò cổng.\n'
        '- **Chống giả mạo ở biên mạng**: `BCP38`/uRPF lọc địa chỉ nguồn giả (chống spoofing/DDoS khuếch đại) — bổ sung cho các biện pháp L2 ở trên.\n'
        '::\n'
        '\n' + TERM06 +
        '### 🖥️ Xem giao diện & thao tác\n'
        '- [VMware Hands-on Labs](https://labs.hol.vmware.com/HOL/catalog) — thao tác vCenter/ESXi thật, miễn phí (cần tài khoản free).\n'
        '- [Play with Docker](https://labs.play-with-docker.com) — chạy Docker ngay trên trình duyệt.\n'
        '\n'
        '> Nguồn: CIS Benchmarks (Linux/nginx); tài liệu nginx; VMware vSphere docs; NIST SP 800-190 (container); mô hình Shared Responsibility.'
    ),

    # ============ Đề 07 – Giám sát, SOC & Ứng phó ============
    'vcs07': (
        '### 1) Prometheus — thu thập & cảnh báo\n'
        '- Mô hình **pull**: Prometheus **scrape** số liệu qua HTTP từ các **exporter** (vd node_exporter); '
        '**service discovery** tự tìm target. Lưu cục bộ, **không** phải kho dài hạn.\n'
        '- **4 kiểu metric**: **counter** (chỉ tăng → dùng `rate()`), **gauge** (lên/xuống), '
        '**histogram** (phân phối theo bucket + tổng), **summary** (phân vị theo cửa sổ thời gian).\n'
        '- Target **ngừng phản hồi scrape** → `up == 0`. **Alertmanager** khử trùng lặp, gộp, định tuyến & gửi cảnh báo.\n'
        '\n'
        '**Ví dụ – luật cảnh báo PromQL (tỉ lệ 5xx > 5% trong 5 phút):**\n'
        '```yaml\n'
        '- alert: HighErrorRate\n'
        '  expr: sum(rate(http_requests_total{code=~"5.."}[5m]))\n'
        '      / sum(rate(http_requests_total[5m])) > 0.05\n'
        '  for: 5m        # giữ đủ 5\' mới báo → tránh nhiễu nhất thời\n'
        '  labels: { severity: critical }\n'
        '```\n'
        '\n'
        '### 2) Grafana, TICK & quan sát (observability)\n'
        '- **Grafana**: trực quan hoá dashboard, cắm nhiều nguồn — **không** tự thu thập. '
        '**TICK**: **T**elegraf–**I**nfluxDB–**C**hronograf–**K**apacitor.\n'
        '- **Observability** 3 trụ cột: **metrics** (nhẹ, hợp cảnh báo xu hướng), **logs** (chi tiết, giàu ngữ cảnh, nặng), **traces**.\n'
        '- **Dashboard tốt** ưu tiên **triệu chứng/SLI** người dùng cảm nhận (lỗi, độ trễ) trước. **Retention & downsampling** để tiết kiệm lưu trữ.\n'
        '\n'
        '### 3) Giám sát mối đe dọa ở cấp độ mạng\n'
        '- **IDS** phát hiện & cảnh báo (không chặn); **IPS** inline **tự chặn**. **SIEM** gom log nhiều nguồn, tương quan cho SOC.\n'
        '- **NetFlow/IPFIX**: thông tin **luồng** (ai–nói với–ai, bao nhiêu). Phát hiện theo **chữ ký (signature)** (bỏ sót biến thể mới) '
        'vs **bất thường (anomaly)** = lệch khỏi **baseline**. **IoC** = dấu hiệu bị xâm nhập (IP/hash/domain độc).\n'
        '- Vận hành: **triage** theo ưu tiên; chống **alert fatigue**; bảo vệ **quyền truy cập hệ giám sát**; đồng bộ **NTP** để log khớp thời gian.\n'
        '\n'
        '### 4) SLA & Ứng phó sự cố\n'
        '- **SLA**: khả dụng **99,9%/tháng ≈ ~43 phút** gián đoạn; **99,99% ≈ ~4,3 phút**. Chỉ số: **MTTD** · **MTTR** · **TTM**.\n'
        '```steps\n'
        '# Vòng đời ứng phó sự cố (NIST SP 800-61 Rev 2)\n'
        'Chuẩn bị: kế hoạch, công cụ, diễn tập\n'
        'Phát hiện & Phân tích: triage, xác định phạm vi\n'
        'Ngăn chặn → Diệt trừ → Khôi phục || giữ nguyên bằng chứng\n'
        'Hậu sự cố: rút kinh nghiệm, cập nhật quy trình\n'
        '```\n'
        '- Khi xử lý: **giữ nguyên bằng chứng (preserve evidence)** trước khi thao tác; làm tròn **truyền thông** với khách hàng. '
        '*(NIST Rev 3 — 2025 — tinh chỉnh theo CSF 2.0: Detect/Respond/Recover.)*\n'
        '\n'
        '### 🖥️ Xem giao diện & thao tác\n'
        '- [Grafana Play](https://play.grafana.org) — dashboard thật, không cần đăng nhập.\n'
        '- [Prometheus demo](https://demo.prometheus.io) — thử gõ **PromQL** trên giao diện thật.\n'
        '\n'
        '> Nguồn: Prometheus docs (metric types, scraping); Google SRE Book (triệu chứng/SLI); NIST SP 800-61; NIST SP 800-94 (IDS/IPS).'
    ),
}
