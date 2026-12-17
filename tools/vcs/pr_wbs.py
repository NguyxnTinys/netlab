# -*- coding: utf-8 -*-
"""Chặng 6 – Khung Chương Trình Đào Tạo Network Security (WBS I & II).

Bám sát bảng WBS:
  I.1  Network nền tảng (OSI/TCP-IP, L2/L3, Static/OSPF, PCAP TCP/UDP/DNS)
  I.2  DDoS Layer 4, OWASP Top 10 (XSS, LFI, SQLi) & Checkpoint 1
  II.1 System nền tảng (Windows Server 2016, Ubuntu 20 / CentOS 8)
  II.2 Ứng dụng tầng Application (DNS, DHCP, HTTP, NTP)
  II.3 Automation (BashShell, PowerShell, Python phân tích cấu hình Switch) & Checkpoint 2
"""
from practice_lib import M, L, mcq, short

MODULES = [
    M('wbs1_net', 6, 'p1', '🌐',
      'WBS I.1 — Network nền tảng: OSI/TCP-IP, L2/L3, OSPF & PCAP', 45,
      ['Nắm chắc OSI/TCP-IP, kiến trúc Enterprise/ISP và ATTT mạng LAN',
       'Cấu hình & đọc bảng định tuyến Static Route, OSPF',
       'Đọc PCAP các giao thức TCP/UDP và DNS để sẵn sàng phỏng vấn Mentor'],
      [],
      [
          L('Mô hình OSI/TCP-IP, Kiến trúc Enterprise/ISP & ATTT LAN', '''
### 1. Đối chiếu OSI và TCP/IP
| Tầng OSI | Tầng TCP/IP | Đơn vị dữ liệu (PDU) | Giao thức / Thiết bị tiêu biểu |
|---|---|---|---|
| 7–5 Application / Presentation / Session | Application | Data | HTTP/HTTPS, DNS, DHCP, NTP, SSH, TLS |
| 4 Transport | Transport | Segment (TCP) / Datagram (UDP) | TCP, UDP (cổng nguồn/đích) |
| 3 Network | Internet | Packet | IPv4/IPv6, ICMP, OSPF, BGP, Router |
| 2 Data Link | Network Access | Frame | Ethernet, ARP, VLAN 802.1Q, STP, Switch |
| 1 Physical | Network Access | Bit | Cáp đồng, quang, sóng Wi-Fi |

### 2. Kiến trúc mạng phổ biến & Bảo mật LAN
- **Mô hình Enterprise 3 lớp:** Core (chuyển mạch tốc độ cao) → Distribution (routing, VLAN, ACL) → Access (kết nối người dùng, Port Security).
- **Mạng ISP:** Edge/PE Router kết nối khách hàng, Core/P Router chuyển tiếp MPLS/BGP, biên ngoài nối Internet qua BGP.
- **Rủi ro L2 trong LAN:** ARP Spoofing (MITM), MAC Flooding (tràn bảng CAM), Rogue DHCP Server.
- **Phòng chống L2:** **DHCP Snooping** (chỉ tin port trunk/uplink), **Dynamic ARP Inspection (DAI)** (đối chiếu bảng binding), **Port Security** (giới hạn số MAC/port).
''', [
              mcq('wbs_n1', 'TH', 'Tính năng nào trên Switch ngăn máy trạm giả mạo gói ARP Reply để làm MITM trong mạng LAN?',
                  ['Dynamic ARP Inspection (DAI)',
                   'Spanning Tree Protocol (STP)',
                   'Network Address Translation',
                   'Border Gateway Protocol (BGP)'],
                  'DAI kiểm tra từng gói ARP đi vào port untrusted dựa trên bảng DHCP Snooping Binding, chặn gói ARP giả mạo IP→MAC.'),
              mcq('wbs_n2', 'TH', 'Trong quá trình đóng gói (Encapsulation), đơn vị dữ liệu tại tầng 3 (Network) và tầng 2 (Data Link) lần lượt là gì?',
                  ['Packet ở tầng 3 và Frame ở tầng 2',
                   'Frame ở tầng 3 và Segment ở tầng 2',
                   'Segment ở tầng 3 và Packet ở tầng 2',
                   'Bit ở tầng 3 và Datagram ở tầng 2'],
                  'Thứ tự đóng gói từ trên xuống: Data (L7) → Segment/Datagram (L4) → Packet (L3) → Frame (L2) → Bit (L1).'),
          ]),
          L('Định tuyến Static Route, OSPF & Đọc bảng định tuyến', '''
### 1. Static Route vs OSPF
- **Static Route:** Quản trị viên khai báo tay (`ip route <mạng_đích> <mask> <next_hop>`). Nhẹ, dễ kiểm soát cho mạng nhỏ hoặc Default Route (`0.0.0.0/0`), nhưng không tự hội tụ khi đứt tuyến.
- **OSPF (Open Shortest Path First):** Giao thức định tuyến động dạng **Link-State** (chạy thuật toán Dijkstra SPF, metric = Cost theo băng thông, Administrative Distance = `110`).
  - Thiết lập quan hệ láng giềng qua gói **Hello** (cùng Area, Subnet, Hello/Dead timer).
  - Trao đổi **LSA** để đồng bộ **LSDB**, sau đó tính đường đi ngắn nhất đưa vào bảng định tuyến (`show ip route` ký hiệu `O`).

### 2. Nguyên tắc chọn tuyến trong bảng định tuyến
1. **Longest Prefix Match:** Ưu tiên tuyến có subnet mask dài nhất (ví dụ `/28` thắng `/24`).
2. **Administrative Distance (AD):** Nếu cùng prefix, chọn nguồn có AD nhỏ nhất (`Connected 0 < Static 1 < OSPF 110 < RIP 120`).
3. **Metric:** Nếu cùng giao thức định tuyến, chọn tuyến có metric thấp nhất.
''', [
              mcq('wbs_n3', 'VD', 'Router có 2 tuyến tới `10.10.20.5`: Static `10.10.0.0/16` (AD 1) và OSPF `10.10.20.0/24` (AD 110). Router chọn tuyến nào?',
                  ['Chọn tuyến OSPF 10.10.20.0/24 vì prefix dài hơn',
                   'Chọn tuyến Static 10.10.0.0/16 vì AD nhỏ hơn',
                   'Cân bằng tải đều trên cả hai tuyến định tuyến',
                   'Hủy gói tin vì hai giao thức xung đột nhau'],
                  'Longest Prefix Match luôn xét TRƯỚC Administrative Distance: `/24` cụ thể hơn `/16` nên tuyến OSPF được chọn.'),
              short('wbs_n4', 'VD', '[Phỏng vấn Mentor] Nêu lệnh cơ bản khai báo IP interface, Static Route và OSPF trên Router Cisco, cùng cách kiểm tra bảng định tuyến.',
                    '- Khai báo IP: `interface g0/0` → `ip address 10.0.0.1 255.255.255.0` → `no shutdown`\n- Static Route: `ip route 192.168.2.0 255.255.255.0 10.0.0.2`\n- OSPF: `router ospf 1` → `network 10.0.0.0 0.0.0.255 area 0`\n- Kiểm tra: `show ip interface brief`, `show ip route`, `show ip ospf neighbor`.',
                    'Khi phỏng vấn Mentor, luôn nêu đủ 3 bước: cấu hình interface (`no shut`), khai báo định tuyến, và lệnh `show` để xác minh.'),
          ]),
          L('Phân tích PCAP: TCP/UDP & DNS', '''
### 1. Đọc bắt tay 3 bước TCP & cờ quan trọng
- Thiết lập kết nối: Client gửi **`SYN`** → Server trả **`SYN, ACK`** → Client gửi **`ACK`** (thuần, `tcp.flags == 0x010`).
- Đóng kết nối: bình thường dùng **`FIN, ACK`**; đóng đột ngột hoặc cổng đóng trả **`RST, ACK`**.
- **UDP:** Không bắt tay, không đảm bảo thứ tự (DNS, NTP, DHCP, SNMP) — dễ bị lợi dụng làm phản xạ/khuếch đại (Amplification).

### 2. Lọc nhanh bằng Wireshark / `tshark`
- Xem bắt tay & reset: `tcp.flags.syn == 1 || tcp.flags.reset == 1`
- Xem truy vấn DNS & mã phản hồi: `dns.qry.name` và `dns.flags.rcode == 3` (`NXDOMAIN` — tên miền không tồn tại, dấu hiệu DGA/DNS tunnel).
''', [
              mcq('wbs_n5', 'VD', 'Trong Wireshark, gói trả lời DNS có `dns.flags.rcode == 3` (NXDOMAIN) xuất hiện dày đặc thường báo hiệu điều gì?',
                  ['Dò tên miền hoặc mã độc DGA / DNS tunneling',
                   'Máy chủ web đang quá tải kết nối đồng thời',
                   'Chứng chỉ TLS của máy chủ đã hết hạn sử dụng',
                   'Switch đang tính lại cây Spanning Tree mới'],
                  '`NXDOMAIN` nghĩa là tên miền không tồn tại; lưu lượng lớn tên miền ngẫu nhiên trả về `NXDOMAIN` là dấu hiệu điển hình của DGA hoặc DNS tunneling.'),
          ]),
      ],
      summary='- OSI/TCP-IP & L2 security (DAI, DHCP Snooping, Port Security).\n- Longest Prefix Match luôn ưu tiên trước AD khi tra bảng định tuyến.\n- Đọc PCAP TCP (`SYN`/`ACK`/`RST`) và DNS (`dns.qry.name`, `NXDOMAIN`).'),

    M('wbs1_ddos', 6, 'p2', '🛡️',
      'WBS I.2 — DDoS Layer 4, OWASP Top 10 & Checkpoint 1', 45,
      ['Phân biệt các dạng tấn công DDoS L3/L4: ICMP/UDP/SYN Flood và NTP/DNS Amplification',
       'Hiểu nguyên lý 3 lỗ hổng OWASP Top 10 tiêu biểu: SQLi, XSS, LFI',
       'Nhận diện tấn công trên Wireshark và trình bày phương án phòng chống (Checkpoint 1)'],
      ['wbs1_net'],
      [
          L('DDoS Layer 3/4 & Phân tích gói tin bằng Wireshark', '''
### 1. Các dạng tấn công DDoS L3/L4 phổ biến
| Dạng tấn công | Giao thức | Cơ chế gây nghẽn | Dấu hiệu Wireshark / Hệ thống |
|---|---|---|---|
| **ICMP Flood** | ICMP Echo | Bão gói `Echo Request` chiếm băng thông & CPU | Hàng loạt `icmp.type == 8` từ 1 hoặc nhiều IP |
| **UDP Flood** | UDP | Bão gói UDP tới cổng ngẫu nhiên → server trả `ICMP Port Unreachable` | `udp` dày đặc + `icmp.type == 3 && icmp.code == 3` |
| **SYN Flood** | TCP | Gửi `SYN` giả IP nguồn, không gửi `ACK` → đầy bảng `SYN backlog` | Hàng nghìn `SYN` không có `ACK` hoàn tất; `ss -tan state syn-recv` tăng vọt |
| **DNS / NTP Amplification** | UDP 53 / 123 | Giả mạo IP nguồn là **IP nạn nhân**, gửi truy vấn nhỏ (`ANY` / `monlist`) → phản hồi lớn gấp 20–500 lần dội vào nạn nhân | Gói phản hồi UDP kích thước lớn (`dns.flags.response == 1`) không có query tương ứng từ nạn nhân |

### 2. Phòng chống cơ bản
- **SYN Flood:** Bật `net.ipv4.tcp_syncookies = 1`, tăng `somaxconn`, rate-limit SYN ở biên.
- **Amplification:** Lọc IP giả mạo ở biên (**BCP38 / uRPF**), tắt `monlist` trên NTP, tắt Open Resolver trên DNS.
- **ICMP/UDP Flood:** Rate-limit tại Firewall/Router, dùng Anycast/Scrubbing Center khi vượt băng thông.
''', [
              mcq('wbs_d1', 'TH', 'Trong tấn công DNS/NTP Amplification, kẻ tấn công ghi địa chỉ IP của nạn nhân vào trường nào của gói tin yêu cầu?',
                  ['Địa chỉ IP nguồn (Source IP) của gói UDP',
                   'Địa chỉ IP đích (Destination IP) của gói UDP',
                   'Trường MAC nguồn ở tiêu đề khung Ethernet',
                   'Trường Sequence Number ở tiêu đề giao thức TCP'],
                  'Attacker giả mạo **Source IP = IP nạn nhân** gửi tới các máy chủ DNS/NTP mở để phản hồi kích thước lớn bị dội ngược về nạn nhân.'),
              mcq('wbs_d2', 'VD', 'Trên máy chủ Linux, lệnh `ss -tan state syn-recv | wc -l` tăng đột biến kèm `SYNs to LISTEN sockets dropped` là dấu hiệu của cuộc tấn công nào?',
                  ['SYN Flood làm đầy hàng đợi kết nối bán mở',
                   'ICMP Flood làm bão hòa băng thông đường truyền',
                   'SQL Injection khai thác cơ sở dữ liệu backend',
                   'ARP Spoofing chiếm quyền định tuyến trong LAN'],
                  'Trạng thái `SYN_RECV` là kết nối bán mở (half-open); tăng đột biến chứng tỏ server đang nhận bão `SYN` không có `ACK` hoàn tất.'),
          ]),
          L('Top 10 OWASP tiêu biểu: SQLi, XSS, LFI & Checkpoint 1', '''
### 1. Ba lỗ hổng Web kinh điển cần nắm cho Checkpoint 1
- **SQL Injection (SQLi):** Nối trực tiếp dữ liệu người dùng vào câu truy vấn SQL (ví dụ `' OR '1'='1' --`) → vượt đăng nhập, đọc/sửa/xóa DB. **Phòng chống:** Prepared Statements / Parameterized Queries.
- **Cross-Site Scripting (XSS):** Chèn mã JavaScript độc hại (`<script>...`) vào trang web để chạy trên trình duyệt nạn nhân → đánh cắp cookie/phiên. **Phòng chống:** Output Encoding, CSP, cookie `HttpOnly`.
- **Local File Inclusion (LFI):** Tham số đường dẫn tệp (ví dụ `?page=../../../../etc/passwd`) không kiểm soát cho phép đọc tệp cục bộ hoặc leo thang RCE. **Phòng chống:** Allowlist tên tệp, không truyền trực tiếp đường dẫn từ client.
''', [
              mcq('wbs_d3', 'TH', 'Biện pháp phòng chống triệt để nhất ở mức mã nguồn đối với lỗ hổng SQL Injection (SQLi) là gì?',
                  ['Sử dụng Prepared Statements (truy vấn tham số hóa)',
                   'Chặn từ khóa SELECT bằng biểu thức chính quy',
                   'Bật giao thức HTTPS với chứng chỉ TLS 1.3 mới',
                   'Giới hạn tốc độ gửi request tại Reverse Proxy'],
                  'Prepared Statements tách biệt hoàn toàn cấu trúc câu lệnh SQL với dữ liệu đầu vào nên payload không thể bị thực thi như mã SQL.'),
              short('wbs_d4', 'VDC', '[Checkpoint 1 — Phỏng vấn Mentor] Khi hệ thống web đột ngột chậm, bạn bắt gói Wireshark thấy rất nhiều gói TCP SYN từ nhiều IP khác nhau tới cổng 443 nhưng không có gói ACK. Hãy trình bày: (1) Tên tấn công, (2) Nguyên lý, (3) 2 biện pháp xử lý.',
                    '1. **Tên tấn công:** TCP SYN Flood (DDoS Layer 4).\n2. **Nguyên lý:** Attacker gửi ồ ạt gói SYN (thường giả IP nguồn), server cấp phát tài nguyên lưu trạng thái `SYN_RECV` và gửi `SYN/ACK` nhưng không bao giờ nhận lại `ACK` → cạn `SYN backlog`, người dùng thật không kết nối được.\n3. **Xử lý:** Bật `net.ipv4.tcp_syncookies = 1` để không giữ state trước khi có ACK hợp lệ; áp dụng SYN rate-limit / SYN proxy tại firewall/biên mạng.',
                    'Trả lời đúng cấu trúc 3 phần phỏng vấn: Kết luận → Nguyên lý/Bằng chứng → Biện pháp xử lý.'),
          ]),
      ],
      summary='- DDoS L3/L4: ICMP Flood, UDP Flood, SYN Flood (`SYN_RECV`), DNS/NTP Amplification (spoof Source IP).\n- OWASP tiêu biểu: SQLi (Prepared Statements), XSS (Encode + `HttpOnly` + CSP), LFI (Allowlist).\n- Thực hành kèm Lab Docker `net-01a` (phân tích DDoS L4 trong PCAP).'),

    M('wbs2_os', 6, 'p3', '🖥️',
      'WBS II.1 — System nền tảng: Windows Server 2016 & Ubuntu/CentOS', 35,
      ['Nắm cấu trúc quản trị cơ bản trên Linux (Ubuntu/CentOS) và Windows Server',
       'Quản lý User/Group, phân quyền tệp, dịch vụ và cấu hình mạng tĩnh',
       'Thực hiện hardening cơ bản cho máy chủ trước khi đưa vào vận hành'],
      ['wbs1_ddos'],
      [
          L('Quản trị & Hardening cơ bản Linux và Windows Server', '''
### 1. So sánh thao tác quản trị cốt lõi (LPI vs MCSA)
| Tác vụ | Ubuntu 20 / CentOS 8 (Linux) | Windows Server 2016 |
|---|---|---|
| Cấu hình IP tĩnh | Netplan (`/etc/netplan/*.yaml`) / `nmcli` | `ncpa.cpl` hoặc PowerShell `New-NetIPAddress` |
| Quản lý User/Group | `useradd`, `usermod -aG`, `/etc/passwd`, `/etc/sudoers` | Active Directory Users & Computers / `lusrmgr.msc` |
| Phân quyền tệp | `chmod`, `chown`, `rwx` (User/Group/Other) | NTFS Permissions & Share Permissions |
| Quản lý dịch vụ | `systemctl status/enable/restart <svc>` | `services.msc` / `Get-Service` |
| Xem cổng & kết nối | `ss -tulnp`, `lsof -i` | `netstat -ano`, `Get-NetTCPConnection` |
| Tường lửa host | `ufw`, `iptables` / `nftables`, `firewalld` | Windows Defender Firewall (`wf.msc`) |

### 2. Nguyên tắc Hardening máy chủ
- **Nguyên tắc đặc quyền tối thiểu:** Không đăng nhập vận hành hằng ngày bằng `root`/`Administrator`; tắt `PermitRootLogin` và `PasswordAuthentication` trên SSH.
- **Giảm bề mặt tấn công:** Tắt dịch vụ không cần thiết; các dịch vụ nội bộ (DB, Redis, Admin API) chỉ bind `127.0.0.1`.
''', [
              mcq('wbs_s1', 'TH', 'Trên Linux, lệnh nào kiểm tra nhanh tất cả cổng TCP/UDP đang lắng nghe (LISTEN) kèm tên tiến trình sở hữu?',
                  ['ss -tulnp (chạy với quyền phù hợp)',
                   'ping -c 4 127.0.0.1 trên terminal',
                   'df -h kiểm tra dung lượng phân vùng',
                   'chmod 600 thay đổi quyền truy cập tệp'],
                  '`ss -tulnp`: `-t` TCP, `-u` UDP, `-l` listening, `-n` hiện số cổng/IP không phân giải DNS, `-p` hiện PID/tên tiến trình.'),
          ]),
      ],
      summary='- Thành thạo quản trị mạng, user, phân quyền, dịch vụ và tường lửa host trên cả Linux và Windows Server.\n- Thực hành kèm Lab Docker `net-00a` (cổng mở 0.0.0.0) và `net-00d` (hardening `iptables`).'),

    M('wbs2_apps', 6, 'p3', '⚙️',
      'WBS II.2 — Ứng dụng tầng Application: DNS, DHCP, HTTP, NTP', 35,
      ['Hiểu định nghĩa và cơ chế hoạt động của DNS, DHCP, HTTP, NTP',
       'Biết cấu hình cơ bản và nhận diện lỗi phổ biến trên Linux/Windows'],
      ['wbs2_os'],
      [
          L('Cơ chế hoạt động của DHCP, DNS, HTTP và NTP', '''
### 1. Bốn dịch vụ nền tảng tầng Application
- **DHCP (UDP 67/68):** Cấp phát IP, Subnet Mask, Gateway, DNS tự động theo chu trình **DORA** (*Discover → Offer → Request → Acknowledge*).
- **DNS (UDP/TCP 53):** Phân giải tên miền ↔ IP. Máy trạm hỏi **Recursive Resolver** → tra từ Root (`.`) → TLD (`.com`) → **Authoritative Name Server**. Bản ghi quan trọng: `A`, `AAAA`, `CNAME`, `MX`, `TXT`, `PTR`.
- **HTTP / HTTPS (TCP 80/443):** Mô hình Request/Response phi trạng thái (stateless). Nginx/Apache/IIS đóng vai trò Web Server hoặc Reverse Proxy (chèn `X-Forwarded-For`, terminate TLS).
- **NTP (UDP 123):** Đồng bộ thời gian chuẩn giữa toàn bộ máy chủ, Firewall và SIEM. Nếu lệch giờ: **log điều tra sự cố không khớp timeline**, chứng chỉ TLS và Kerberos/AD bị lỗi xác thực.
''', [
              mcq('wbs_a1', 'TH', 'Thứ tự 4 gói tin trong quy trình cấp phát địa chỉ IP động của giao thức DHCP (DORA) là gì?',
                  ['Discover → Offer → Request → Acknowledge',
                   'Offer → Discover → Acknowledge → Request',
                   'Request → Offer → Discover → Acknowledge',
                   'Discover → Request → Offer → Acknowledge'],
                  'Client broadcast **Discover** → Server gửi **Offer** → Client broadcast **Request** chọn IP → Server xác nhận **Acknowledge**.'),
              mcq('wbs_a2', 'TH', 'Vì sao đồng bộ thời gian bằng NTP đặc biệt quan trọng trong vận hành An ninh mạng (SOC)?',
                  ['Giúp khớp mốc thời gian log giữa các hệ thống và xác thực TLS/Kerberos',
                   'Giúp tăng tốc độ truyền tải dữ liệu tối đa của card mạng Ethernet',
                   'Giúp tự động mã hóa toàn bộ gói tin HTTP thành lưu lượng HTTPS',
                   'Giúp ngăn chặn hoàn toàn các cuộc tấn công tràn bộ đệm trên máy chủ'],
                  'Lệch đồng hồ khiến timeline điều tra sự cố (correlation trên SIEM) sai lệch, đồng thời làm lỗi xác thực Kerberos (lệch > 5 phút) và kiểm tra hạn chứng chỉ TLS.'),
          ]),
      ],
      summary='- Nắm rõ luồng DORA (DHCP), phân giải DNS, Reverse Proxy HTTP và vai trò của NTP với log/SIEM/Kerberos.\n- Thực hành kèm Lab Docker `net-02a` (khắc phục lỗi cấu hình dịch vụ HTTP/Nginx).'),

    M('wbs2_auto', 6, 'p4', '🤖',
      'WBS II.3 — Automation: BashShell, PowerShell, Python & Checkpoint 2', 45,
      ['Viết script Bash/PowerShell thu thập thông tin cơ bản của hệ thống',
       'Viết script Python phân tích đoạn cấu hình Switch / phát hiện cấu hình mất an toàn',
       'Hoàn thiện báo cáo & phỏng vấn Checkpoint 2'],
      ['wbs2_apps'],
      [
          L('BashShell / PowerShell thu thập thông tin & Python phân tích Switch', '''
### 1. Script thu thập thông tin nhanh (System Triage)
- **Bash (Linux):**
  ```bash
  echo "Host: $(hostname) | OS: $(uname -r)"
  echo "Listening ports:"; ss -tulnp
  echo "Recent logins:"; last -n 5
  ```
- **PowerShell (Windows):**
  ```powershell
  Get-ComputerInfo | Select CsName, OsName
  Get-NetTCPConnection -State Listen | Select LocalAddress, LocalPort, OwningProcess
  Get-LocalUser | Where-Object {$_.Enabled -eq $true}
  ```

### 2. Dùng Python phân tích file cấu hình Switch
- Bài toán thực tế theo WBS: đọc file cấu hình Cisco/Switch (`.cfg`), duyệt từng block `interface ...` hoặc `line vty ...` bằng `re` (Regex) để phát hiện:
  - Cổng quản trị còn bật **Telnet** (`transport input telnet` hoặc `all`) thay vì chỉ `ssh`.
  - Cổng access chưa bật `switchport port-security` hoặc nằm ở VLAN mặc định `VLAN 1`.
  - Mật khẩu lưu dạng rõ (`enable password` thay vì `enable secret`).
''', [
              mcq('wbs_p1', 'VD', 'Trong file cấu hình Switch Cisco, dòng cấu hình nào dưới đây tiềm ẩn rủi ro lộ mật khẩu quản trị dạng rõ trên đường truyền?',
                  ['transport input telnet (cho phép đăng nhập không mã hóa)',
                   'transport input ssh (chỉ cho phép kết nối mã hóa SSH)',
                   'switchport port-security maximum 2 trên cổng người dùng',
                   'ip dhcp snooping vlan 10,20 kích hoạt bảo vệ DHCP'],
                  'Telnet truyền toàn bộ tài khoản và lệnh quản trị dưới dạng văn bản rõ (cleartext); cần đổi sang `transport input ssh`.'),
              short('wbs_p2', 'VDC', '[Checkpoint 2 — Phỏng vấn Mentor] Mô tả thuật toán Python ngắn để đọc file cấu hình Switch và in ra tên các `interface` đang bật `switchport mode access` nhưng chưa cấu hình `port-security`.',
                    '- Đọc từng dòng file `switch.cfg`, lưu biến `cur_if` mỗi khi gặp dòng bắt đầu bằng `interface `.\n- Gom các dòng cấu hình con (thụt lề) thuộc `cur_if` vào danh sách hoặc set.\n- Khi chuyển sang block mới (hoặc hết file): nếu `switchport mode access` có trong block nhưng không có dòng nào chứa `switchport port-security`, in tên `cur_if` vào danh sách vi phạm.',
                    'Tư duy xử lý cấu hình phân cấp (state machine theo từng block `interface`) là kỹ năng cốt lõi khi viết script audit hạ tầng mạng.'),
          ]),
      ],
      summary='- Bash/PowerShell giúp thu thập nhanh thông tin hệ thống (host, ports, users, services).\n- Python duyệt block cấu hình Switch giúp tự động kiểm tra tuân thủ bảo mật (Telnet, port-security, VLAN 1).\n- Thực hành kèm Lab Docker `net-02b` (viết script phân tích file `core-switch.cfg`).'),
]
