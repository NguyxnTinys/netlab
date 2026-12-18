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
              mcq('wbs_n6', 'TH', 'Giao thức nào dùng để phân giải địa chỉ IPv4 sang địa chỉ MAC trong cùng mạng LAN?',
                  ['ARP (Address Resolution Protocol)',
                   'DNS (Domain Name System)',
                   'DHCP (Dynamic Host Config)',
                   'ICMP (Internet Control Msg)'],
                  'ARP gửi gói broadcast hỏi địa chỉ MAC tương ứng với một địa chỉ IPv4 trong cùng phân đoạn LAN.'),
              mcq('wbs_n7', 'TH', 'Chuẩn IEEE nào được dùng để gắn thẻ (tagging) VLAN trên đường Trunk giữa các Switch?',
                  ['IEEE 802.1Q (VLAN Tagging)',
                   'IEEE 802.11 (Wi-Fi chuẩn)',
                   'IEEE 802.3 (Ethernet cáp)',
                   'IEEE 802.1X (Xác thực cổng)'],
                  'Chuẩn IEEE 802.1Q chèn thêm 4 byte VLAN tag vào Ethernet frame khi truyền qua đường trunk.'),
              mcq('wbs_n10', 'TH', 'Thiết bị mạng nào hoạt động chủ yếu ở tầng 2 (Data Link) và ra quyết định chuyển tiếp dựa trên bảng MAC?',
                  ['Switch (chuyển mạch tầng 2)',
                   'Router (định tuyến tầng 3)',
                   'Hub (khuếch đại tín hiệu L1)',
                   'WAF (tường lửa ứng dụng L7)'],
                  'Switch học địa chỉ MAC nguồn vào bảng CAM và chuyển frame tới đúng cổng đích dựa trên MAC đích.'),
              mcq('wbs_n11', 'TH', 'Trong kiến trúc mạng Enterprise 3 lớp, lớp nào trực tiếp kết nối máy trạm người dùng và bật Port Security?',
                  ['Lớp Access (lớp truy nhập)',
                   'Lớp Core (lớp trục lõi mạng)',
                   'Lớp WAN (kết nối liên tỉnh)',
                   'Lớp DMZ (vùng máy chủ biên)'],
                  'Lớp Access là điểm đầu cuối kết nối PC/điện thoại IP, nơi áp dụng Port Security, VLAN access và DHCP Snooping untrusted.'),
              mcq('wbs_n12', 'TH', 'Tấn công MAC Flooding nhắm vào thành phần nào của Switch để ép Switch hoạt động như Hub?',
                  ['Bảng CAM (bảng địa chỉ MAC)',
                   'Bảng định tuyến (Routing Table)',
                   'Bộ nhớ lưu file cấu hình startup',
                   'Cơ chế đồng bộ thời gian NTP'],
                  'Khi bảng CAM bị làm tràn bởi hàng nghìn MAC giả, Switch không tìm thấy MAC đích nên flood frame ra mọi cổng (fail-open như Hub).'),
              mcq('wbs_n13', 'TH', 'Tính năng DHCP Snooping phân loại cổng Switch thành hai nhóm nào?',
                  ['Trusted (uplink) và Untrusted (user)',
                   'Active (chính) và Standby (dự phòng)',
                   'Public (ngoài) và Private (nội bộ)',
                   'Inbound (vào) và Outbound (đi ra)'],
                  'Cổng nối DHCP Server hợp lệ đặt là `trusted`; mọi cổng nối máy trạm mặc định là `untrusted` (chặn DHCP Offer/ACK giả).'),
              mcq('wbs_n14', 'VD', 'Một máy trạm trong VLAN 10 muốn gửi gói tin sang máy chủ ở VLAN 20. Thiết bị nào bắt buộc phải tham gia xử lý?',
                  ['Router hoặc Switch Layer 3 (Inter-VLAN)',
                   'Switch Layer 2 thuần túy dùng bảng MAC',
                   'Hub tầng 1 khuếch đại tín hiệu điện',
                   'Repeater nối dài khoảng cách cáp đồng'],
                  'Mỗi VLAN là một broadcast domain và subnet riêng nên bắt buộc cần định tuyến tầng 3 (Router-on-a-Stick hoặc L3 Switch SVI).'),
              mcq('wbs_n15', 'VD', 'Trên mạng LAN, bạn chạy `arp -a` thấy IP Gateway và một IP máy trạm lạ có **cùng địa chỉ MAC**. Đây là dấu hiệu của cuộc tấn công nào?',
                  ['ARP Spoofing / Cache Poisoning (MITM)',
                   'TCP SYN Flood làm đầy hàng đợi kết nối',
                   'DNS Amplification khuếch đại lưu lượng',
                   'SQL Injection khai thác cơ sở dữ liệu'],
                  'Khi 2 IP khác nhau (đặc biệt có Gateway) trỏ về cùng 1 MAC, kẻ tấn công đang gửi Gratuitous ARP giả mạo để chặn bắt lưu lượng (MITM).'),
              mcq('wbs_n16', 'VDC', 'Vì sao bật Dynamic ARP Inspection (DAI) mà **quên** bật DHCP Snooping trên Switch thường làm mất kết nối các máy dùng DHCP?',
                  ['DAI không có bảng binding nên chặn gói ARP',
                   'DAI tự động tắt toàn bộ các cổng Trunk',
                   'DAI đổi địa chỉ MAC của mọi cổng Switch',
                   'DAI ép Switch chuyển sang định tuyến OSPF'],
                  'DAI dựa vào bảng **DHCP Snooping Binding** để xác thực cặp IP–MAC. Nếu không có bảng này (và không khai báo static ARP ACL), DAI sẽ drop gói ARP hợp lệ.'),
              mcq('wbs_n17', 'VDC', 'Trong mạng ISP, giao thức định tuyến nào dùng để trao đổi tuyến giữa các Hệ tự trị (AS) khác nhau trên Internet?',
                  ['BGP (Border Gateway Protocol)',
                   'OSPF (Open Shortest Path First)',
                   'STP (Spanning Tree Protocol)',
                   'ARP (Address Resolution Protocol)'],
                  'BGP là giao thức EGP duy nhất dùng để định tuyến liên miền (inter-AS) trên Internet; OSPF là IGP chạy bên trong một tổ chức.'),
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
              mcq('wbs_n8', 'TH', 'Giá trị Administrative Distance (AD) mặc định của Static Route và OSPF trên Router Cisco lần lượt là bao nhiêu?',
                  ['Static là 1 và OSPF là 110',
                   'Static là 0 và OSPF là 120',
                   'Static là 110 và OSPF là 1',
                   'Static là 90 và OSPF là 20'],
                  'AD mặc định trên Cisco: Connected = 0, Static = 1, EIGRP = 90, OSPF = 110, RIP = 120.'),
              mcq('wbs_n18', 'TH', 'Tuyến mặc định (Default Route) trong định tuyến IPv4 được ký hiệu như thế nào?',
                  ['0.0.0.0/0 (khớp mọi đích chưa có tuyến)',
                   '127.0.0.1/8 (địa chỉ vòng lặp nội bộ)',
                   '255.255.255.255/32 (gửi quảng bá LAN)',
                   '169.254.0.0/16 (địa chỉ tự cấp APIPA)'],
                  '`0.0.0.0/0` là tuyến ngắn nhất (prefix length = 0), chỉ được dùng khi không có tuyến nào cụ thể hơn khớp với IP đích.'),
              mcq('wbs_n19', 'TH', 'OSPF thuộc nhóm giao thức định tuyến nào và sử dụng thuật toán gì để tính đường đi ngắn nhất?',
                  ['Link-State dùng thuật toán Dijkstra (SPF)',
                   'Distance-Vector dùng thuật toán Bellman-Ford',
                   'Path-Vector dùng chính sách thuộc tính AS',
                   'Static Routing dùng cấu hình tay cố định'],
                  'OSPF là giao thức Link-State; mọi router trong cùng Area chia sẻ LSA để dựng LSDB đồng nhất rồi chạy Dijkstra SPF.'),
              mcq('wbs_n20', 'TH', 'Metric (Cost) trong OSPF được tính dựa trên yếu tố nào của đường truyền?',
                  ['Băng thông (Bandwidth) của cổng kết nối',
                   'Số bước nhảy (Hop Count) qua các Router',
                   'Địa chỉ MAC nhỏ nhất của các thiết bị biên',
                   'Độ trễ thực tế đo bằng gói tin ICMP Ping'],
                  'OSPF tính `Cost = Reference Bandwidth / Interface Bandwidth` — băng thông càng lớn thì Cost càng nhỏ (càng được ưu tiên).'),
              mcq('wbs_n21', 'TH', 'Trong đầu ra lệnh `show ip route` trên Router Cisco, ký hiệu `C`, `S` và `O` lần lượt đại diện cho tuyến nào?',
                  ['Connected, Static và OSPF',
                   'Core, Switch và Outbound',
                   'Client, Server và OpenVPN',
                   'Cache, Subnet và Overlay'],
                  '`C` = trực tiếp kết nối (Connected), `S` = tuyến tĩnh (Static), `O` = học qua giao thức OSPF.'),
              mcq('wbs_n22', 'VD', 'Hai Router nối trực tiếp không thiết lập được quan hệ láng giềng OSPF (Neighbor). Nguyên nhân nào sau đây **trực tiếp** ngăn bắt tay OSPF?',
                  ['Khác Area ID hoặc khác Hello/Dead Timer',
                   'Khác tên hostname đặt trên hai Router',
                   'Khác phiên bản trình duyệt web quản trị',
                   'Chưa cấu hình máy chủ đồng bộ giờ NTP'],
                  'Để lên Neighbor OSPF, hai đầu phải khớp: Area ID, Subnet/Mask, Hello/Dead timer, loại Area (Stub) và xác thực (nếu bật).'),
              mcq('wbs_n23', 'VD', 'Mạng con `192.168.10.0/26` cung cấp tối đa bao nhiêu địa chỉ IP gán được cho host (usable hosts)?',
                  ['62 địa chỉ host khả dụng',
                   '64 địa chỉ host khả dụng',
                   '30 địa chỉ host khả dụng',
                   '126 địa chỉ host khả dụng'],
                  'Prefix `/26` còn `32 - 26 = 6` bit host → `2^6 - 2 = 62` địa chỉ khả dụng (trừ địa chỉ mạng `.0` và broadcast `.63`).'),
              mcq('wbs_n24', 'VD', 'Trong OSPF, gói tin nào được gửi định kỳ để khám phá và duy trì kết nối với các Router láng giềng?',
                  ['Gói OSPF Hello (giữ kết nối láng giềng)',
                   'Gói ICMP Redirect (chuyển hướng gói tin)',
                   'Gói ARP Request (hỏi địa chỉ tầng 2)',
                   'Gói DHCP Discover (xin cấp địa chỉ IP)'],
                  'OSPF gửi gói **Hello** định kỳ (mặc định 10s trên mạng Broadcast); nếu quá Dead interval (40s) không nhận được Hello, láng giềng bị coi là Down.'),
              mcq('wbs_n25', 'VDC', 'Router có 2 tuyến tới cùng mạng `10.20.0.0/24`: một tuyến Static (AD 1) và một tuyến Static dự phòng có `AD 200` (Floating Static) cùng một tuyến OSPF (AD 110). Khi tuyến Static chính đứt, tuyến nào được dùng?',
                  ['Tuyến OSPF (AD 110) thắng Floating Static',
                   'Tuyến Floating Static (AD 200) được ưu tiên',
                   'Router chia đôi lưu lượng ra cả hai tuyến',
                   'Router bỏ gói tin vì không còn tuyến AD 1'],
                  'Khi cùng prefix `/24`, Router so sánh AD nhỏ nhất: tuyến Static (AD 1) mất → OSPF (AD 110) nhỏ hơn Floating Static (AD 200) nên OSPF thắng.'),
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
              mcq('wbs_n9', 'TH', 'Điểm khác biệt cốt lõi giữa giao thức TCP và UDP ở tầng Transport là gì?',
                  ['TCP hướng kết nối có bắt tay, UDP phi kết nối',
                   'UDP hướng kết nối có bắt tay, TCP phi kết nối',
                   'TCP chỉ dùng cho DNS, UDP chỉ dùng cho HTTPS',
                   'TCP mã hóa toàn bộ gói, UDP gửi dạng nén'],
                  'TCP thiết lập kết nối bằng bắt tay 3 bước và đảm bảo truyền tin cậy; UDP gửi trực tiếp không bắt tay để giảm độ trễ.'),
              mcq('wbs_n26', 'TH', 'Thứ tự 3 gói tin trong quá trình bắt tay ba bước (Three-Way Handshake) của TCP là gì?',
                  ['SYN → SYN, ACK → ACK (client khởi tạo)',
                   'ACK → SYN → SYN, ACK (server khởi tạo)',
                   'SYN → FIN → RST (đóng kết nối nhanh)',
                   'SYN, ACK → SYN → ACK (kết nối song công)'],
                  'Client gửi `SYN`, Server phản hồi `SYN, ACK`, Client gửi lại `ACK` để chuyển sang trạng thái `ESTABLISHED`.'),
              mcq('wbs_n27', 'TH', 'Cờ TCP nào được dùng để đóng kết nối một cách đột ngột hoặc báo hiệu cổng đích đang đóng?',
                  ['Cờ RST (Reset kết nối đột ngột)',
                   'Cờ SYN (khởi tạo đồng bộ phiên)',
                   'Cờ PSH (đẩy dữ liệu lên ứng dụng)',
                   'Cờ URG (đánh dấu dữ liệu khẩn)'],
                  'Khi gửi `SYN` tới cổng đóng không có dịch vụ nghe, host trả `[RST, ACK]`; `RST` cũng dùng để ngắt phiên ngay lập tức.'),
              mcq('wbs_n28', 'TH', 'Trong Wireshark, bộ lọc hiển thị (Display Filter) nào chỉ hiện các gói tin có địa chỉ IP nguồn là `10.10.1.5`?',
                  ['ip.src == 10.10.1.5 (lọc IP nguồn)',
                   'ip.dst == 10.10.1.5 (lọc IP đích)',
                   'tcp.port == 10.10.1.5 (lọc số cổng)',
                   'eth.src == 10.10.1.5 (lọc địa chỉ MAC)'],
                  '`ip.src` lọc IP nguồn, `ip.dst` lọc IP đích, còn `ip.addr` khớp cả hai chiều.'),
              mcq('wbs_n29', 'TH', 'Giao thức DNS thường dùng UDP cổng 53, nhưng khi nào DNS chuyển sang dùng **TCP cổng 53**?',
                  ['Khi chuyển vùng (Zone Transfer) hoặc gói lớn',
                   'Khi người dùng mở trang web bằng trình duyệt',
                   'Khi máy trạm vừa xin cấp địa chỉ IP từ DHCP',
                   'Khi mạng nội bộ không có máy chủ định tuyến'],
                  'DNS dùng TCP 53 cho Zone Transfer (AXFR/IXFR) và khi phản hồi vượt giới hạn kích thước gói UDP (cờ `TC` truncated).'),
              mcq('wbs_n30', 'VD', 'Trong `tshark`, bộ lọc `tcp.flags == 0x010` khớp chính xác với loại gói TCP nào?',
                  ['Gói chỉ bật duy nhất cờ ACK (ACK thuần)',
                   'Gói chỉ bật duy nhất cờ SYN (bắt đầu)',
                   'Gói bật đồng thời cả cờ SYN và cờ ACK',
                   'Gói bật đồng thời cả cờ FIN và cờ RST'],
                  'Trong byte cờ TCP: `FIN=0x01`, `SYN=0x02`, `RST=0x04`, `PSH=0x08`, `ACK=0x10` (`0x010` = chỉ có duy nhất cờ ACK).'),
              mcq('wbs_n31', 'VD', 'Bạn thấy 1 IP gửi `SYN` tới 500 cổng khác nhau; ở các cổng mở nhận `SYN, ACK`, IP đó lập tức gửi `RST` thay vì `ACK`. Đây là kỹ thuật quét nào?',
                  ['TCP SYN Scan (Half-open scan: nmap -sS)',
                   'TCP Connect Scan (Full 3-way: nmap -sT)',
                   'UDP Scan (quét cổng UDP: nmap -sU)',
                   'ICMP Ping Sweep (dò host sống: -sn)'],
                  'SYN Scan (`-sS`) không hoàn tất bắt tay 3 bước — gửi `RST` ngay sau khi nhận `SYN, ACK` để nhanh hơn và ít để lại log tầng ứng dụng.'),
              mcq('wbs_n32', 'VD', 'Trong file PCAP, bạn thấy nhiều truy vấn DNS dạng `a9f4c2b81e7d...9a.evil.com` dài >60 ký tự lặp lại đều mỗi 5 giây. Khả năng cao nhất là gì?',
                  ['DNS Tunneling / C2 Beaconing tuồn dữ liệu',
                   'Truy vấn cập nhật Windows định kỳ hợp lệ',
                   'Quá trình đồng bộ đồng hồ qua giao thức NTP',
                   'Trình duyệt tải tệp ảnh từ máy chủ CDN'],
                  'Subdomain dài, entropy cao (mã hóa hex/base32) gửi đều đặn tới 1 domain lạ là dấu hiệu kinh điển của DNS Tunneling hoặc C2 Beaconing.'),
              mcq('wbs_n33', 'VDC', 'Phân biệt **Capture Filter (BPF)** và **Display Filter** trong Wireshark/tshark: câu nào đúng?',
                  ['BPF lọc trước khi ghi gói, Display lọc khi xem',
                   'Display lọc trước khi ghi gói, BPF lọc khi xem',
                   'Cả hai dùng chung cú pháp giống hệt nhau 100%',
                   'BPF chỉ chạy trên Windows, Display trên Linux'],
                  'Capture Filter (BPF, ví dụ `tcp port 53`) loại bỏ gói ngay lúc bắt để nhẹ file `.pcap`; Display Filter (`dns.qry.name`) lọc trên gói đã bắt để phân tích.'),
              mcq('wbs_n34', 'VDC', 'Trong PCAP, gói HTTP `GET /` có `TCP Retransmission` tăng vọt ngay sau khi gửi yêu cầu nhưng không thấy `RST`. Nguyên nhân hợp lý nhất là gì?',
                  ['Mất gói trên đường truyền hoặc firewall DROP',
                   'Cổng dịch vụ đích đang đóng và từ chối ngay',
                   'Trình duyệt người dùng bấm nút hủy tải trang',
                   'Chứng chỉ TLS của máy chủ bị sai tên miền'],
                  'Firewall hành động `DROP` (hoặc nghẽn/mất gói) không gửi phản hồi khiến bên gửi phải phát lại (`Retransmission`); còn cổng đóng hoặc `REJECT` trả về `RST` ngay.'),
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

### 3. Mẫu PCAP (Wireshark / tshark) & System Logs thực tế
```text
# [1] ICMP Flood (tshark -Y "icmp.type == 8")
  142 0.000412 198.51.100.14 -> 10.10.20.10 ICMP 1514 Echo (ping) request  id=0x4a21, seq=1/256, ttl=54
  143 0.000598 198.51.100.77 -> 10.10.20.10 ICMP 1514 Echo (ping) request  id=0x4a22, seq=1/256, ttl=51
  144 0.000781 203.0.113.91  -> 10.10.20.10 ICMP 1514 Echo (ping) request  id=0x4a23, seq=1/256, ttl=49

# [2] UDP Flood (tshark -Y "udp || (icmp.type==3 && icmp.code==3)")
  301 0.001020 198.51.100.44 -> 10.10.20.10 UDP  1472 54120 -> 49152 Len=1430
  302 0.001185 10.10.20.10   -> 198.51.100.44 ICMP 590 Destination unreachable (Port unreachable)
  303 0.001290 198.51.100.44 -> 10.10.20.10 UDP  1472 54121 -> 51822 Len=1430

# [3] TCP SYN Flood (tshark + Linux ss / dmesg)
  511 0.002011 192.0.2.101   -> 10.10.20.10 TCP    60 44812 -> 80 [SYN] Seq=0 Win=1024 Len=0
  512 0.002104 10.10.20.10   -> 192.0.2.101 TCP    60 80 -> 44812 [SYN, ACK] Seq=0 Ack=1 Win=64240
  513 0.002195 192.0.2.102   -> 10.10.20.10 TCP    60 44813 -> 80 [SYN] Seq=0 Win=1024 Len=0
$ ss -tan state syn-recv | wc -l
4096
$ dmesg | tail -n 1
[84211.904] TCP: request_sock_TCP: Possible SYN flooding on port 80. Sending cookies.

# [4] DNS Amplification (tshark -Y "dns.flags.response == 1 && frame.len > 512")
  801 0.003010 10.10.20.10   -> 203.0.113.53 DNS   84 Standard query 0x7b1f ANY isc.org OPT (SPOOFED SRC!)
  802 0.003890 203.0.113.53  -> 10.10.20.10  DNS 3842 Standard query response 0x7b1f ANY isc.org (45.7x amp!)
```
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
              mcq('wbs_d5', 'TH', 'Cổng mặc định của các giao thức HTTP, HTTPS và NTP lần lượt là bao nhiêu?',
                  ['TCP 80, TCP 443 và UDP 123',
                   'TCP 21, TCP 22 và UDP 53',
                   'TCP 8080, TCP 8443 và UDP 67',
                   'TCP 25, TCP 110 và UDP 161'],
                  'HTTP chạy trên TCP 80, HTTPS trên TCP 443, và NTP đồng bộ thời gian trên UDP 123.'),
              mcq('wbs_d6', 'TH', 'Tham số kernel nào trên Linux giúp giảm thiểu tấn công TCP SYN Flood bằng cách không cấp phát bộ nhớ trước khi có ACK?',
                  ['net.ipv4.tcp_syncookies = 1',
                   'net.ipv4.ip_forward = 1',
                   'net.ipv4.icmp_echo_ignore = 0',
                   'net.ipv4.tcp_timestamps = 0'],
                  'Bật `tcp_syncookies = 1` giúp kernel mã hóa trạng thái vào số thứ tự SYN/ACK thay vì lưu hàng đợi `SYN backlog`.'),
              mcq('wbs_d9', 'TH', 'Tấn công ICMP Flood (Ping Flood) lợi dụng loại gói tin ICMP nào để làm quá tải mục tiêu?',
                  ['ICMP Echo Request (Type 8)',
                   'ICMP Time Exceeded (Type 11)',
                   'ICMP Redirect (Type 5)',
                   'ICMP Router Advert (Type 9)'],
                  'Attacker gửi hàng loạt `ICMP Echo Request` (Type 8) khiến băng thông và CPU mục tiêu bị tiêu hao để xử lý và trả lời `Echo Reply` (Type 0).'),
              mcq('wbs_d10', 'TH', 'Khi máy chủ bị UDP Flood vào các cổng ngẫu nhiên không có dịch vụ nghe, máy chủ thường sinh ra loại gói phản hồi nào?',
                  ['ICMP Port Unreachable (Type 3, Code 3)',
                   'TCP SYN, ACK (mở kết nối mới)',
                   'HTTP 502 Bad Gateway (lỗi proxy)',
                   'DNS NXDOMAIN (không thấy tên miền)'],
                  'Theo chuẩn RFC, nhận gói UDP vào cổng đóng khiến hệ điều hành gửi ngược `ICMP Type 3 Code 3`, càng làm tốn thêm tài nguyên của nạn nhân.'),
              mcq('wbs_d11', 'TH', 'Lệnh cũ nào trên máy chủ NTP thường bị lợi dụng trong tấn công NTP Amplification (khuếch đại hàng trăm lần)?',
                  ['Lệnh monlist (trả về tới 600 IP gần nhất)',
                   'Lệnh ping (kiểm tra kết nối cơ bản)',
                   'Lệnh whois (tra cứu chủ sở hữu miền)',
                   'Lệnh traceroute (dò đường đi gói tin)'],
                  'Truy vấn `monlist` kích thước rất nhỏ nhưng trả về danh sách tới 600 client gần nhất, tạo hệ số khuếch đại cực lớn nếu không tắt.'),
              mcq('wbs_d12', 'TH', 'Khác biệt cơ bản giữa DoS và DDoS là gì?',
                  ['DDoS phát động từ nhiều nguồn phân tán (botnet)',
                   'DoS phát động từ nhiều nguồn phân tán (botnet)',
                   'DDoS chỉ đánh tầng 7, DoS chỉ đánh tầng 3',
                   'DDoS không gây gián đoạn dịch vụ như DoS'],
                  'DoS đến từ một nguồn duy nhất (dễ chặn theo 1 IP), còn DDoS đến từ hàng nghìn/triệu thiết bị phân tán (botnet) gây khó khăn cho việc lọc tĩnh.'),
              mcq('wbs_d13', 'VD', 'Cơ chế **BCP38 / uRPF** triển khai tại Router biên (ISP/Enterprise) giúp ngăn chặn nhóm tấn công nào hiệu quả nhất?',
                  ['Giả mạo địa chỉ IP nguồn (IP Spoofing)',
                   'Lỗ hổng SQL Injection ở ứng dụng web',
                   'Tấn công bẻ khóa mật khẩu SSH nội bộ',
                   'Lộ tệp cấu hình .env trên máy chủ web'],
                  'uRPF/BCP38 kiểm tra xem IP nguồn của gói đi ra có thuộc dải mạng hợp lệ của interface đó không, chặn ngay IP Spoofing dùng trong Amplification/SYN Flood.'),
              mcq('wbs_d14', 'VD', 'Trong tấn công DDoS L7 (HTTP Flood), vì sao kẻ tấn công hay thêm chuỗi ngẫu nhiên `?q=x8k2p9...` vào URL?',
                  ['Để gây Cache Miss, đẩy toàn bộ tải xuống Backend',
                   'Để mã hóa đường truyền thay thế cho TLS/HTTPS',
                   'Để ép Router đổi đường định tuyến OSPF mới',
                   'Để làm đầy bảng địa chỉ MAC của Switch nội bộ'],
                  'Mỗi chuỗi `q` khác nhau tạo một cache key mới → CDN/Reverse Proxy bị cache miss và chuyển thẳng xuống backend/DB gây quá tải `502`/`504`.'),
              mcq('wbs_d15', 'VDC', 'Khi đường truyền Internet 1 Gbps của công ty bị tràn ngập bởi 15 Gbps UDP Amplification, đặt thêm Firewall nội bộ có xử lý triệt để được không?',
                  ['Không, vì đường truyền đã nghẽn trước khi tới Firewall',
                   'Có, vì Firewall nội bộ tự tăng băng thông lên 20 Gbps',
                   'Có, chỉ cần bật tcp_syncookies trên máy chủ web',
                   'Không, vì Firewall nội bộ không hỗ trợ giao thức UDP'],
                  'Tấn công Volumetric vượt băng thông đường truyền phải được lọc ở thượng nguồn (ISP / Anycast / Scrubbing Center) trước khi tới link 1 Gbps của công ty.'),
              mcq('wbs_d16', 'VDC', 'Trong Nginx, khi gặp HTTP Flood từ botnet, tại sao phản hồi `429 Too Many Requests` thường có `request_time ≈ 0`?',
                  ['Vì Nginx limit_req chặn ngay ở biên, không gọi Backend',
                   'Vì máy chủ cơ sở dữ liệu đã tự động tắt hoàn toàn',
                   'Vì gói tin bị Switch tầng 2 hủy trước khi tới Nginx',
                   'Vì trình duyệt người dùng tự tạo mã lỗi 429 cục bộ'],
                  '`limit_req` xử lý trực tiếp tại Nginx trong bộ nhớ nên trả `429` tức thì (`rt≈0`), bảo vệ hoàn toàn backend phía sau.'),
          ]),
          L('Top 10 OWASP & Các tấn công Web/API/AI trọng điểm (2022–2026)', '''
### 1. Tổng hợp 8 nhóm lỗ hổng OWASP thực chiến (2022–2026)
| Lỗ hổng | Nhóm OWASP | Dấu hiệu nhận biết (Pentester) | Phòng chống chuẩn |
|---|---|---|---|
| **SQL Injection (SQLi)** | A03 Injection | Dấu `'` gây HTTP 500 lộ lỗi SQL, hoặc `SLEEP(5)` làm trễ 5s | Prepared Statements / Parameterized Queries |
| **XSS (Cross-Site Scripting)** | A03 Injection | Chèn `<b>test</b>` bị render in đậm thật → `<img onerror=...>` chạy JS | Output Encoding + Cookie `HttpOnly` + CSP |
| **LFI / Path Traversal** | A01 Access Control | Tham số `?file=`, tên file rác lộ `/var/www/...` → `../../../../etc/passwd` | Allowlist cố định + `basename()` |
| **IDOR / BOLA** | A01 & API1 (2023–2026) | Đổi ID trên URL `/api/invoices/1042` → `1001` xem được dữ liệu người khác | Kiểm tra quyền sở hữu ở server (`ownerId === user.id`) |
| **SSRF (Cloud IMDS)** | A10 SSRF | Truyền URL nội bộ `127.0.0.1` hoặc `169.254.169.254` lấy AWS IAM Key | Chặn dải IP Private/Link-Local + bật **IMDSv2** |
| **JWT Auth Bypass** | A07 Broken Auth | Token JWT để `alg: none` hoặc khóa yếu → sửa `role: admin` vượt quyền | Khóa cứng thuật toán (`RS256`), từ chối `none`, secret mạnh |
| **OS Command Injection** | A03 (CVE Firewall/VPN 2022–2026) | Nối `; id`, `&& whoami` vào công cụ ping/diag → thực thi lệnh OS (RCE) | Validate regex chặt + dùng `execFile` (không gọi shell) |
| **Prompt Injection** | LLM01 (2025–2026) | Ép AI chatbot bỏ qua System Prompt để lộ bí mật hoặc gọi tool trái phép | Tách biệt Instruction/Data + phân quyền tối thiểu cho Tool |
''', [
              mcq('wbs_d3', 'TH', 'Biện pháp phòng chống triệt để nhất ở mức mã nguồn đối với lỗ hổng SQL Injection (SQLi) là gì?',
                  ['Sử dụng Prepared Statements (truy vấn tham số hóa)',
                   'Chặn từ khóa SELECT bằng biểu thức chính quy',
                   'Bật giao thức HTTPS với chứng chỉ TLS 1.3 mới',
                   'Giới hạn tốc độ gửi request tại Reverse Proxy'],
                  'Prepared Statements tách biệt hoàn toàn cấu trúc câu lệnh SQL với dữ liệu đầu vào nên payload không thể bị thực thi như mã SQL.'),
              mcq('wbs_d7', 'TH', 'Thuộc tính cookie nào giúp ngăn mã JavaScript (từ lỗi XSS) đọc trộm session cookie qua `document.cookie`?',
                  ['Cờ HttpOnly gắn trên Set-Cookie',
                   'Cờ Max-Age gắn trên Set-Cookie',
                   'Cờ Path=/ gắn trên Set-Cookie',
                   'Cờ Domain gắn trên Set-Cookie'],
                  'Cờ `HttpOnly` chặn JavaScript truy cập cookie, giảm thiểu thiệt hại đánh cắp phiên khi trang bị XSS.'),
              mcq('wbs_d8', 'TH', 'Chuỗi ký tự `../../../../etc/passwd` trong tham số URL là dấu hiệu đặc trưng của lỗ hổng nào?',
                  ['LFI / Path Traversal đọc tệp cục bộ',
                   'SYN Flood làm nghẽn kết nối tầng 4',
                   'ARP Spoofing giả mạo địa chỉ MAC',
                   'DNS Amplification khuếch đại lưu lượng'],
                  'Ký tự `../` dùng để thoát thư mục gốc (directory traversal) nhằm đọc tệp nhạy cảm trên máy chủ (LFI).'),
              mcq('wbs_d17', 'TH', 'Điểm khác nhau giữa **Stored XSS** và **Reflected XSS** là gì?',
                  ['Stored XSS lưu mã độc trong DB, Reflected qua URL',
                   'Reflected XSS lưu mã độc trong DB, Stored qua URL',
                   'Stored XSS chỉ chạy trên server, Reflected trên client',
                   'Stored XSS tấn công DNS, Reflected tấn công DHCP'],
                  'Stored XSS nguy hiểm hơn vì payload được lưu bền vững (ví dụ bình luận, hồ sơ) và tự chạy mỗi khi bất kỳ người dùng nào mở trang.'),
              mcq('wbs_d18', 'TH', 'Trong tấn công SQL Injection, ký tự `-- ` hoặc `#` ở cuối payload thường dùng để làm gì?',
                  ['Biến phần còn lại của câu SQL gốc thành chú thích',
                   'Mã hóa toàn bộ mật khẩu trong bảng người dùng',
                   'Tăng tốc độ truy vấn chỉ mục trên cơ sở dữ liệu',
                   'Chuyển kết nối HTTP sang giao thức bảo mật HTTPS'],
                  'Ký tự comment (`-- `, `#`) loại bỏ điều kiện kiểm tra phía sau (như `AND password=...`) giúp kẻ tấn công vượt qua bước xác thực.'),
              mcq('wbs_d19', 'TH', 'Header HTTP nào giúp trình duyệt giới hạn nguồn tải script, giảm thiểu mạnh tác động của lỗi XSS?',
                  ['Content-Security-Policy (CSP)',
                   'X-Powered-By (tên framework)',
                   'Accept-Language (ngôn ngữ web)',
                   'Content-Encoding (chuẩn nén)'],
                  'CSP quy định rõ trình duyệt chỉ được thực thi JavaScript từ các nguồn tin cậy (hoặc kèm nonce/hash), chặn script chèn trái phép.'),
              mcq('wbs_d20', 'VD', 'Trên log truy cập web, bạn thấy request `GET /item?id=1 UNION SELECT username,password FROM users--` trả mã 200. Đây là dạng khai thác nào?',
                  ['UNION-based SQL Injection trích xuất dữ liệu',
                   'DOM-based XSS đánh cắp cookie trên trình duyệt',
                   'Local File Inclusion đọc tệp cấu hình máy chủ',
                   'CSRF giả mạo yêu cầu đổi mật khẩu người dùng'],
                  'Mệnh đề `UNION SELECT` ghép kết quả từ bảng khác (`users`) vào kết quả trả về của truy vấn gốc.'),
              mcq('wbs_d21', 'VD', 'Khi WAF (ModSecurity CRS) chặn nhầm bình luận hợp lệ của người dùng thật (False Positive) ở rule `942100`, cách xử lý (tuning) đúng chuẩn là gì?',
                  ['Chỉ loại trừ đúng biến ở đúng URL khỏi rule 942100',
                   'Tắt hoàn toàn rule 942100 trên toàn bộ website',
                   'Chuyển toàn bộ WAF sang chế độ chỉ ghi log',
                   'Gỡ bỏ WAF để không ảnh hưởng trải nghiệm khách'],
                  'Nguyên tắc tuning WAF là exclusion **hẹp nhất có thể** (`rule × biến × URL`) để vừa hết false positive vừa không mở lỗ hổng cho phần còn lại.'),
              mcq('wbs_d22', 'VD', 'Ứng dụng PHP có đoạn `include($_GET["page"] . ".php");`. Cách sửa an toàn nhất chống LFI là gì?',
                  ['Dùng danh sách trắng (allowlist) ánh xạ tên trang',
                   'Chỉ xóa chuỗi "../" một lần bằng str_replace',
                   'Đổi phương thức gửi tham số từ GET sang POST',
                   'Ẩn tham số page khỏi thanh địa chỉ trình duyệt'],
                  'Dùng allowlist (ví dụ `switch` hoặc mảng key hợp lệ) đảm bảo không bao giờ nạp tệp ngoài danh sách cho phép; `str_replace` một lần dễ bị bypass bằng `....//`.'),
              mcq('wbs_d23', 'VDC', 'Tại sao bật **HTTPS (TLS 1.3)** không ngăn được các lỗ hổng như SQLi, XSS hay LFI?',
                  ['Vì TLS chỉ mã hóa đường truyền, không kiểm tra logic app',
                   'Vì TLS 1.3 không hỗ trợ mã hóa phần thân gói POST',
                   'Vì trình duyệt tự tắt TLS khi thấy ký tự SQL',
                   'Vì TLS chỉ bảo vệ giao thức UDP chứ không bảo vệ TCP'],
                  'HTTPS bảo vệ tính bí mật và toàn vẹn trên đường truyền (chống nghe lén/MITM), còn payload độc hại sau khi giải mã ở server vẫn đi vào mã nguồn ứng dụng.'),
              mcq('wbs_d24', 'VDC', 'WAF truyền thống không giải mã được HTTPS nếu đặt ở đâu?',
                  ['Đặt giữa đường truyền mà không có khóa TLS / SSL inspection',
                   'Đặt tại Reverse Proxy nơi kết thúc (terminate) TLS',
                   'Đặt tích hợp ngay trong Nginx có chứng chỉ của trang web',
                   'Đặt sau Load Balancer đã giải mã lưu lượng về HTTP nội bộ'],
                  'WAF cần nhìn thấy nội dung HTTP rõ để kiểm tra payload SQLi/XSS, do đó phải đứng tại điểm kết thúc TLS hoặc thực hiện SSL inspection.'),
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
              mcq('wbs_s2', 'TH', 'Trên hệ điều hành Linux, danh sách tài khoản người dùng cục bộ được lưu tại tệp nào?',
                  ['/etc/passwd (thông tin tài khoản)',
                   '/etc/hosts (ánh xạ tên miền tĩnh)',
                   '/etc/fstab (cấu hình gắn ổ đĩa)',
                   '/etc/resolv.conf (máy chủ DNS)'],
                  '`/etc/passwd` lưu tên user, UID, GID, thư mục home và shell; mật khẩu băm được tách sang `/etc/shadow`.'),
              mcq('wbs_s3', 'TH', 'Lệnh nào dùng để kiểm tra trạng thái hoặc khởi động lại một dịch vụ trên Ubuntu 20 / CentOS 8?',
                  ['systemctl status / restart <dịch_vụ>',
                   'mkdir -p / rm -rf <dịch_vụ>',
                   'tar -czf / unzip <dịch_vụ>',
                   'grep -rn / awk <dịch_vụ>'],
                  'Các bản phân phối Linux hiện đại dùng `systemd`, thao tác quản lý dịch vụ thông qua lệnh `systemctl`.'),
              mcq('wbs_s4', 'TH', 'Trên Windows Server, lệnh CMD nào liệt kê các kết nối mạng và cổng đang mở kèm mã tiến trình (PID)?',
                  ['netstat -ano (hiện cổng và PID)',
                   'ipconfig /all (xem cấu hình IP)',
                   'tracert 8.8.8.8 (dò tuyến mạng)',
                   'whoami /priv (xem quyền tài khoản)'],
                  '`netstat -ano`: `-a` mọi kết nối/cổng nghe, `-n` dạng số, `-o` hiển thị cột PID của tiến trình.'),
              mcq('wbs_s5', 'TH', 'Cấu hình nào trong `/etc/ssh/sshd_config` giúp chặn đăng nhập SSH trực tiếp bằng tài khoản quản trị cao nhất?',
                  ['PermitRootLogin no (tắt login root)',
                   'PasswordAuthentication yes (mật khẩu)',
                   'Port 22 (giữ cổng SSH mặc định)',
                   'X11Forwarding yes (chuyển tiếp GUI)'],
                  'Đặt `PermitRootLogin no` buộc quản trị viên đăng nhập bằng user thường rồi mới nâng quyền qua `sudo`.'),
              mcq('wbs_s6', 'TH', 'Quyền tệp `chmod 600 ~/.ssh/id_rsa` trên Linux có ý nghĩa gì?',
                  ['Chỉ chủ sở hữu được đọc và ghi tệp khóa',
                   'Mọi người dùng trên máy đều được đọc và ghi',
                   'Chỉ nhóm sở hữu được chạy tệp khóa như lệnh',
                   'Không ai trên hệ thống được quyền đọc tệp này'],
                  '`6` = `rw-` (4+2) cho owner, `0` cho group, `0` cho others — yêu cầu bắt buộc của OpenSSH với khóa bí mật.'),
              mcq('wbs_s7', 'TH', 'Trên Ubuntu 20, cấu hình địa chỉ IP tĩnh mặc định thường được khai báo qua công cụ/tệp nào?',
                  ['Netplan (/etc/netplan/*.yaml)',
                   'Crontab (/etc/crontab)',
                   'Sudoers (/etc/sudoers)',
                   'Syslog (/etc/rsyslog.conf)'],
                  'Ubuntu từ 18.04/20.04 dùng **Netplan** đọc tệp YAML trong `/etc/netplan/` và áp dụng bằng `sudo netplan apply`.'),
              mcq('wbs_s8', 'TH', 'Trên Windows Server, dịch vụ trung tâm quản lý tập trung tài khoản người dùng, máy tính và Group Policy (GPO) là gì?',
                  ['Active Directory Domain Services (AD DS)',
                   'Internet Information Services (IIS Web)',
                   'Windows Update Delivery Optimization',
                   'Dynamic Host Configuration Protocol'],
                  'AD DS quản lý danh tính, xác thực Kerberos/LDAP và áp đặt chính sách bảo mật (GPO) đồng loạt cho toàn miền Windows.'),
              mcq('wbs_s9', 'VD', 'Trên Linux, nhật ký đăng nhập SSH (thành công và thất bại) thường nằm ở tệp nào trên Ubuntu và CentOS?',
                  ['/var/log/auth.log (Ubuntu) và /var/log/secure (CentOS)',
                   '/var/log/dmesg (Ubuntu) và /var/log/boot.log (CentOS)',
                   '/etc/shadow (Ubuntu) và /etc/passwd (CentOS)',
                   '/tmp/ssh.log (Ubuntu) và /home/root.log (CentOS)'],
                  'Debian/Ubuntu ghi log xác thực vào `/var/log/auth.log`, còn RHEL/CentOS ghi vào `/var/log/secure`.'),
              mcq('wbs_s10', 'VD', 'Chạy `ss -tulnp` thấy dịch vụ Redis đang lắng nghe ở `0.0.0.0:6379`. Rủi ro lớn nhất và cách khắc phục chuẩn là gì?',
                  ['Lộ Redis ra mạng ngoài; đổi cấu hình bind 127.0.0.1',
                   'Redis chạy quá chậm; cần tăng dung lượng RAM lên gấp đôi',
                   'Redis không nhận kết nối nội bộ; cần mở cổng 6379 trên FW',
                   'Redis bị trùng cổng SSH; cần đổi cổng SSH sang 6379'],
                  'Bind `0.0.0.0:6379` khiến bất kỳ máy nào trong mạng (hoặc Internet nếu không có firewall) truy cập thẳng Redis không mật khẩu.'),
              mcq('wbs_s11', 'VDC', 'Khi thêm rule `iptables` trên máy chủ từ xa qua SSH, vì sao phải có rule `ESTABLISHED,RELATED` và cho phép cổng 22 **trước** khi đặt chính sách mặc định `DROP`?',
                  ['Để không tự cắt phiên SSH hiện tại và tự khóa mình',
                   'Để tăng tốc độ băng thông tối đa của card mạng Linux',
                   'Để iptables tự động sao lưu cấu hình lên máy chủ DNS',
                   'Để cho phép mọi cổng UDP đi qua tường lửa không kiểm tra'],
                  'Nếu đặt `iptables -P INPUT DROP` khi chưa có rule `ACCEPT` cho phiên đang mở (`ESTABLISHED,RELATED`) và cổng SSH, bạn sẽ bị ngắt kết nối ngay lập tức.'),
              mcq('wbs_s12', 'VDC', 'Trên Linux, một tệp có quyền `-rwsr-xr-x` (chữ `s` ở vị trí owner execute) thuộc về `root` có ý nghĩa bảo mật gì?',
                  ['Bật bit SUID: người thường chạy tệp với quyền root',
                   'Tệp bị khóa chỉ đọc, ngay cả root cũng không sửa được',
                   'Tệp được tự động mã hóa bằng thuật toán AES-256',
                   'Tệp chỉ chạy được khi máy chủ ngắt kết nối Internet'],
                  'Bit **SUID** khiến tiến trình kế thừa quyền hiệu lực của chủ sở hữu (`root`); các binary SUID cấu hình sai là vector phổ biến để Leo thang đặc quyền cục bộ (LPE).'),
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
              mcq('wbs_a3', 'TH', 'Trong hệ thống DNS, bản ghi loại `A` và loại `MX` lần lượt dùng để làm gì?',
                  ['A trỏ tên miền về IPv4, MX chỉ định máy chủ thư',
                   'A chỉ định máy chủ thư, MX trỏ tên miền về IPv4',
                   'A lưu khóa công khai TLS, MX lưu địa chỉ MAC',
                   'A cấp phát IP động, MX đồng bộ thời gian mạng'],
                  'Bản ghi `A` ánh xạ tên miền sang IPv4 (`AAAA` sang IPv6), còn `MX` (Mail Exchange) chỉ định mail server nhận email.'),
              mcq('wbs_a4', 'TH', 'Giao thức DHCP sử dụng cặp cổng UDP nào cho Server và Client?',
                  ['UDP 67 (Server) và UDP 68 (Client)',
                   'UDP 53 (Server) và UDP 54 (Client)',
                   'UDP 80 (Server) và UDP 443 (Client)',
                   'UDP 123 (Server) và UDP 161 (Client)'],
                  'DHCP Server lắng nghe trên UDP 67 và DHCP Client nhận phản hồi trên UDP 68.'),
              mcq('wbs_a5', 'TH', 'Khi web server đứng sau Reverse Proxy, header HTTP nào thường được proxy chèn thêm để chuyển tiếp địa chỉ IP gốc của client?',
                  ['X-Forwarded-For (chứa IP client gốc)',
                   'Content-Length (độ dài thân gói HTTP)',
                   'User-Agent (thông tin trình duyệt)',
                   'Cache-Control (chính sách lưu đệm)'],
                  'Reverse Proxy terminate kết nối nên backend thấy IP của proxy; proxy chèn `X-Forwarded-For` để backend ghi nhận IP thật (chỉ tin từ proxy nội bộ).'),
              mcq('wbs_a6', 'TH', 'Bản ghi DNS loại `PTR` (Pointer Record) dùng cho mục đích nào?',
                  ['Phân giải ngược từ địa chỉ IP sang tên miền',
                   'Phân giải xuôi từ tên miền sang địa chỉ IPv6',
                   'Tạo tên bí danh (alias) trỏ sang tên miền khác',
                   'Lưu chuỗi văn bản xác thực SPF/DKIM cho email'],
                  'Bản ghi `PTR` dùng cho Reverse DNS (IP → hostname), thường dùng để kiểm tra độ uy tín mail server và tra cứu log.'),
              mcq('wbs_a7', 'TH', 'Trong giao thức HTTP, các nhóm mã trạng thái `2xx`, `4xx` và `5xx` lần lượt biểu thị điều gì?',
                  ['2xx thành công, 4xx lỗi phía client, 5xx lỗi server',
                   '2xx lỗi server, 4xx thành công, 5xx chuyển hướng',
                   '2xx chuyển hướng, 4xx lỗi mạng, 5xx lỗi trình duyệt',
                   '2xx cần xác thực, 4xx hết hạn, 5xx từ chối DNS'],
                  'Nhớ nhanh 5 nhóm HTTP status: `1xx` thông tin, `2xx` thành công, `3xx` chuyển hướng, `4xx` lỗi client (`401`/`403`/`404`/`429`), `5xx` lỗi server (`500`/`502`/`504`).'),
              mcq('wbs_a8', 'TH', 'Trong DHCP, vì sao gói `DHCP Discover` đầu tiên của máy trạm phải gửi ở dạng **Broadcast** (`255.255.255.255`)?',
                  ['Vì máy trạm chưa có IP và chưa biết IP của DHCP Server',
                   'Vì giao thức DHCP không hỗ trợ truyền gói tin Unicast',
                   'Để mã hóa địa chỉ IP mới cấp bằng khóa công khai',
                   'Để buộc Router định tuyến gói DHCP đi ra Internet'],
                  'Máy trạm mới khởi động chưa có địa chỉ IP (`0.0.0.0`) và chưa biết địa chỉ DHCP Server nên phải broadcast trong cùng mạng LAN.'),
              mcq('wbs_a9', 'VD', 'Trên máy chủ Nginx, chỉ thị `server_tokens off;` có tác dụng bảo mật gì?',
                  ['Ẩn số phiên bản Nginx trong header Server và trang lỗi',
                   'Tắt hoàn toàn giao thức HTTP, chỉ cho phép kết nối SSH',
                   'Chặn tất cả yêu cầu gửi từ trình duyệt không có cookie',
                   'Tự động gia hạn chứng chỉ TLS từ tổ chức Let’s Encrypt'],
                  'Ẩn phiên bản Nginx giúp hạn chế lộ thông tin (Information Disclosure), tránh để attacker tra nhanh CVE theo đúng version.'),
              mcq('wbs_a10', 'VD', 'Sự khác nhau giữa **Forward Proxy** và **Reverse Proxy** là gì?',
                  ['Forward đại diện client ra ngoài, Reverse bảo vệ server',
                   'Reverse đại diện client ra ngoài, Forward bảo vệ server',
                   'Forward chỉ hoạt động ở tầng 3, Reverse ở tầng 2',
                   'Cả hai chỉ dùng để cấp phát địa chỉ IP động trong LAN'],
                  'Forward Proxy (như Squid) đứng trước người dùng nội bộ để lọc URL/cache ra Internet; Reverse Proxy (như Nginx) đứng trước web server để cân bằng tải, terminate TLS và che backend.'),
              mcq('wbs_a11', 'VDC', 'Nếu ứng dụng web tin tưởng tuyệt đối header `X-Forwarded-For` gửi trực tiếp từ Internet mà không giới hạn `set_real_ip_from`, kẻ tấn công có thể làm gì?',
                  ['Giả mạo IP nguồn để vượt IP allowlist hoặc né rate-limit',
                   'Chiếm quyền thực thi mã lệnh root trực tiếp trên kernel',
                   'Thay đổi bảng định tuyến OSPF trên Router lõi công ty',
                   'Giải mã toàn bộ lưu lượng HTTPS của người dùng khác'],
                  'Client có thể tự chèn `X-Forwarded-For: 127.0.0.1` hoặc đổi IP ngẫu nhiên mỗi request để vượt giới hạn IP/rate-limit nếu backend không chỉ tin header từ Reverse Proxy tin cậy.'),
              mcq('wbs_a12', 'VDC', 'Khi phân tích sự cố trên DNS Resolver nội bộ, vì sao nên chặn máy trạm gửi truy vấn UDP/TCP 53 trực tiếp ra Internet?',
                  ['Ép mọi DNS qua Resolver nội bộ để ghi log và chặn RPZ',
                   'Vì cổng 53 chỉ được phép dùng cho giao thức đồng bộ NTP',
                   'Để tăng băng thông tải video cho người dùng trong mạng',
                   'Vì máy chủ DNS bên ngoài không hỗ trợ bản ghi địa chỉ A'],
                  'Chặn Egress DNS trực tiếp ngăn mã độc tự hỏi DNS server của kẻ tấn công (DNS Tunneling/C2) và tập trung toàn bộ log + lọc DNS RPZ tại Resolver nội bộ.'),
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
              mcq('wbs_p3', 'TH', 'Dòng đầu tiên (shebang) chuẩn để chỉ định hệ thống chạy tệp script bằng Bash trên Linux là gì?',
                  ['#!/bin/bash (chỉ định trình Bash)',
                   '//include bash (khai báo thư viện)',
                   'import bash (nạp mô-đun ngôn ngữ)',
                   '<!-- bash --> (thẻ chú thích tệp)'],
                  'Shebang `#!/bin/bash` ở dòng 1 báo cho kernel dùng `/bin/bash` để thông dịch script khi chạy trực tiếp.'),
              mcq('wbs_p4', 'TH', 'Trong Python, mô-đun chuẩn nào dùng để tìm kiếm và trích xuất chuỗi theo biểu thức chính quy (Regex)?',
                  ['Mô-đun re (Regular Expressions)',
                   'Mô-đun math (Toán học cơ bản)',
                   'Mô-đun random (Sinh số ngẫu nhiên)',
                   'Mô-đun time (Đo thời gian thực)'],
                  'Thư viện tích hợp sẵn `re` (`re.search`, `re.findall`) dùng để khớp mẫu IP, cổng, tên interface trong log hoặc file cấu hình.'),
              mcq('wbs_p5', 'TH', 'Trong PowerShell trên Windows, cmdlet nào dùng để liệt kê danh sách các dịch vụ hệ thống và trạng thái của chúng?',
                  ['Get-Service (liệt kê dịch vụ)',
                   'Set-Date (đổi ngày giờ máy)',
                   'New-Item (tạo tệp tin mới)',
                   'Clear-Host (xóa màn hình lệnh)'],
                  '`Get-Service` trả về toàn bộ dịch vụ Windows cùng trạng thái (`Running`/`Stopped`), rất hữu ích khi viết script thu thập thông tin.'),
              mcq('wbs_p6', 'TH', 'Trong Bash, lệnh nào cấp quyền thực thi (execute) cho tệp script `audit.sh` trước khi chạy `./audit.sh`?',
                  ['chmod +x audit.sh (cấp quyền chạy)',
                   'chown root audit.sh (đổi chủ tệp)',
                   'cat -n audit.sh (xem nội dung tệp)',
                   'rm -f audit.sh (xóa tệp khỏi đĩa)'],
                  '`chmod +x audit.sh` thêm bit `x` cho tệp để shell có thể thực thi trực tiếp bằng `./audit.sh`.'),
              mcq('wbs_p7', 'TH', 'Trong Bash, ký tự `|` (pipe) giữa hai lệnh như `awk ... | sort | uniq -c` có tác dụng gì?',
                  ['Chuyển đầu ra chuẩn lệnh trước thành đầu vào lệnh sau',
                   'Chạy song song hai lệnh độc lập rồi lưu vào RAM',
                   'Chỉ chạy lệnh thứ hai khi lệnh thứ nhất bị lỗi',
                   'Ghi đè toàn bộ nội dung tệp cấu hình hệ thống'],
                  'Pipe (`|`) nối `stdout` của lệnh bên trái sang `stdin` của lệnh bên phải, giúp ghép chuỗi xử lý log cực nhanh.'),
              mcq('wbs_p8', 'TH', 'Trong Python, cấu trúc `with open("switch.cfg") as f:` có ưu điểm gì khi đọc tệp cấu hình?',
                  ['Tự động đóng tệp an toàn ngay cả khi phát sinh lỗi',
                   'Tự động mã hóa nội dung tệp bằng thuật toán SHA-256',
                   'Tự động chạy tệp cấu hình trực tiếp lên Router Cisco',
                   'Tự động xóa các dòng trùng lặp trong tệp văn bản'],
                  'Context manager (`with`) đảm bảo giải phóng file descriptor ngay khi thoát khối lệnh, tránh rò rỉ tài nguyên.'),
              mcq('wbs_p9', 'VD', 'Trong Bash, chuỗi lệnh `awk \'{print $1}\' access.log | sort | uniq -c | sort -nr | head -5` trả về kết quả gì?',
                  ['Top 5 địa chỉ IP gửi nhiều request nhất trong log',
                   '5 dòng cuối cùng mới nhất vừa được ghi vào tệp log',
                   'Tổng dung lượng tính bằng megabyte của tệp log web',
                   'Danh sách 5 cổng TCP đang mở trên máy chủ Linux'],
                  '`awk` lấy cột 1 (IP), `sort` gom nhóm, `uniq -c` đếm số lần xuất hiện, `sort -nr` sắp giảm dần theo số, `head -5` lấy 5 IP đầu.'),
              mcq('wbs_p10', 'VD', 'Trong PowerShell, cmdlet `Get-NetTCPConnection -State Listen` tương đương với lệnh nào trên Linux?',
                  ['ss -tln (liệt kê các cổng TCP đang lắng nghe)',
                   'uptime (xem thời gian máy chủ đã hoạt động)',
                   'ls -la (liệt kê tệp và thư mục hiện tại)',
                   'free -m (kiểm tra dung lượng RAM còn trống)'],
                  'Cả hai đều liệt kê các socket TCP ở trạng thái `LISTEN` để kiểm tra nhanh các cổng dịch vụ đang mở trên host.'),
              mcq('wbs_p11', 'VDC', 'Khi viết script Python phân tích tệp log web dung lượng **5 GB**, vì sao nên duyệt `for line in f:` thay vì gọi `f.readlines()`?',
                  ['Duyệt từng dòng tốn ít RAM, readlines nạp cả 5 GB',
                   'readlines không đọc được các tệp có phần mở rộng .log',
                   'for line in f tự động bỏ qua tất cả các dòng mã lỗi 404',
                   'readlines chỉ hoạt động trên hệ điều hành Windows Server'],
                  'Đọc theo iterator (`for line in f:`) xử lý luồng (streaming) với bộ nhớ O(1), tránh tràn RAM (OOM) khi log lớn hàng GB.'),
              mcq('wbs_p12', 'VDC', 'Khi viết script Python tự động chặn IP tấn công vào Firewall, biện pháp an toàn nào bắt buộc phải có để tránh tự làm sập hệ thống?',
                  ['Danh sách trắng (whitelist), chế độ dry-run và TTL tự gỡ',
                   'Chặn luôn cả dải mạng /16 để bắt hết mọi IP cùng ISP',
                   'Tắt ghi log để vòng lặp chặn chạy nhanh nhất có thể',
                   'Lưu khóa API Firewall trực tiếp trong mã nguồn công khai'],
                  'Whitelist ngăn chặn nhầm IP nội bộ/Load Balancer/Gateway; dry-run giúp kiểm thử trước; TTL giúp tự mở lại tránh khóa vĩnh viễn do false positive.'),
              short('wbs_p2', 'VDC', '[Checkpoint 2 — Phỏng vấn Mentor] Mô tả thuật toán Python ngắn để đọc file cấu hình Switch và in ra tên các `interface` đang bật `switchport mode access` nhưng chưa cấu hình `port-security`.',
                    '- Đọc từng dòng file `switch.cfg`, lưu biến `cur_if` mỗi khi gặp dòng bắt đầu bằng `interface `.\n- Gom các dòng cấu hình con (thụt lề) thuộc `cur_if` vào danh sách hoặc set.\n- Khi chuyển sang block mới (hoặc hết file): nếu `switchport mode access` có trong block nhưng không có dòng nào chứa `switchport port-security`, in tên `cur_if` vào danh sách vi phạm.',
                    'Tư duy xử lý cấu hình phân cấp (state machine theo từng block `interface`) là kỹ năng cốt lõi khi viết script audit hạ tầng mạng.'),
          ]),
      ],
      summary='- Bash/PowerShell giúp thu thập nhanh thông tin hệ thống (host, ports, users, services).\n- Python duyệt block cấu hình Switch giúp tự động kiểm tra tuân thủ bảo mật (Telnet, port-security, VLAN 1).\n- Thực hành kèm Lab Docker `net-02b` (viết script phân tích file `core-switch.cfg`).'),
]
