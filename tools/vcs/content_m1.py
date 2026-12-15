#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Ôn Module 1 – Network For Cyber Security (Nền tảng Mạng & Giám sát lưu lượng).
Nguồn: RFC 793/9293 (TCP), RFC 791 (IPv4), RFC 1918, RFC 4632 (CIDR), RFC 4291 (IPv6), Wireshark User's Guide,
Cisco IOS configuration guides (OSPF, NAT, ACL), IEEE 802.1Q, RFC 3411–3418 (SNMP), RFC 5424 (Syslog), RFC 5905 (NTP),
NIST SP 800-41 Rev.1, CIS Cisco IOS Benchmark."""
import jd_lib

GLOSSARY_EXTRA = [
    (('three-way handshake', 'bắt tay 3 bước'), 'Bắt tay 3 bước (three-way handshake)', 'TCP mở kết nối bằng SYN, SYN-ACK, ACK để hai bên thống nhất số thứ tự và xác nhận cả hai chiều đều thông.'),
    (('display filter',), 'Display filter', 'Bộ lọc Wireshark áp lên gói ĐÃ bắt để chỉ hiển thị phần cần xem (cú pháp như `tcp.port == 80`); không làm mất gói.'),
    (('capture filter', 'bpf'), 'Capture filter (BPF)', 'Bộ lọc áp ngay lúc bắt gói theo cú pháp BPF (như `host 192.0.2.1`); gói không khớp bị bỏ luôn, không lấy lại được.'),
    (('vlsm',), 'VLSM', 'Chia mạng con với độ dài mặt nạ khác nhau để cấp đúng cỡ cho từng phân đoạn, đỡ phí địa chỉ.'),
    (('native vlan',), 'Native VLAN', 'VLAN mà khung đi qua trunk 802.1Q KHÔNG gắn thẻ; hai đầu trunk phải khớp native VLAN.'),
    (('longest prefix',), 'Longest prefix match', 'Router chọn tuyến có độ dài tiền tố dài nhất khớp với đích, bất kể AD hay metric.'),
    (('wildcard',), 'Wildcard mask', 'Mặt nạ đảo của subnet mask dùng trong ACL/OSPF: bit 0 = phải khớp, bit 1 = bỏ qua.'),
    (('implicit deny',), 'Implicit deny', 'Dòng deny ẩn ở cuối mọi ACL: gói không khớp dòng nào bị chặn.'),
    (('authpriv',), 'authPriv (SNMPv3)', 'Mức bảo mật SNMPv3 có cả xác thực và mã hoá nội dung bản tin.'),
    (('netflow',), 'NetFlow', 'Cơ chế xuất bản ghi luồng (nguồn, đích, cổng, giao thức, số byte) để giám sát lưu lượng mà không cần lưu toàn bộ gói.'),
    (('tacacs',), 'TACACS+', 'Giao thức AAA của Cisco dùng TCP/49, mã hoá toàn bộ thân gói, tách biệt xác thực/uỷ quyền/kế toán.'),
    (('mss',), 'MSS', 'Maximum Segment Size: kích thước dữ liệu TCP tối đa mỗi segment, thường = MTU - 40 (IPv4, không option).'),
]

THEORY = r'''::note 🔑 Giải nghĩa nhanh (đọc 30 giây, không hàn lâm)
- **Gói tin (packet)** = lá thư có phong bì; mỗi tầng mạng thêm một lớp phong bì (đóng gói).
- **Bắt tay 3 bước** = "Alô?" - "Alô, nghe rõ, bạn nghe tôi không?" - "Nghe rõ" rồi mới nói chuyện.
- **Subnet mask / CIDR** = vạch kẻ chia địa chỉ thành phần "tên khu phố" (network) và "số nhà" (host).
- **VLAN** = vách ngăn ảo: cùng một switch nhưng chia thành nhiều mạng riêng.
- **OSPF** = các router "chia sẻ bản đồ đường" cho nhau rồi mỗi nơi tự tính đường ngắn nhất.
- **NAT** = tổng đài nội bộ: nhiều máy dùng chung một số điện thoại ra ngoài.
- **ACL** = danh sách bảo vệ cổng, duyệt từ trên xuống, dòng đầu khớp là xong, cuối cùng ngầm "từ chối hết".
- **Syslog / SNMP / NetFlow** = nhật ký, hỏi thăm sức khoẻ thiết bị, và sổ ghi "ai nói chuyện với ai".
- **Hardening** = khoá cửa, bỏ cửa phụ không dùng của thiết bị mạng.
::

### Mục 1 – OSI/TCP-IP, TCP, UDP, ICMP, ARP
Dữ liệu đi xuống qua các tầng, mỗi tầng thêm tiêu đề (**đóng gói**), bên nhận bóc ngược lại.

| Tầng TCP/IP | Tầng OSI | Đơn vị dữ liệu | Ví dụ |
|---|---|---|---|
| Ứng dụng | 5-7 | Data/Message | HTTP, DNS, SSH |
| Giao vận | 4 | Segment (TCP) / Datagram (UDP) | TCP 443, UDP 53 |
| Internet | 3 | Packet | IPv4, IPv6, ICMP |
| Liên kết | 1-2 | Frame / bit | Ethernet, ARP, 802.1Q |

| Giao thức | Tin cậy? | Đặc điểm | Dùng cho |
|---|---|---|---|
| TCP | Có (ACK, đánh số, truyền lại) | Hướng kết nối, điều khiển luồng bằng cửa sổ | Web, SSH, SMTP |
| UDP | Không | Nhẹ, không kết nối | DNS, DHCP, VoIP, syslog |
| ICMP | Không phải giao vận | Báo lỗi/chẩn đoán (echo, unreachable, TTL exceeded) | ping, traceroute |
| ARP | - | Hỏi "IP này MAC nào?" bằng broadcast trong cùng mạng L2 | Mạng LAN IPv4 |

```seq
# Bắt tay 3 bước và đóng kết nối TCP
actors: C=Client 192.0.2.10 | S=Server 198.51.100.20:443
C -> S : SYN, seq=x
S --> C : SYN+ACK, seq=y, ack=x+1
C -> S : ACK, ack=y+1 (ESTABLISHED)
C -> S : FIN+ACK (đóng chủ động)
S --> C : ACK rồi FIN+ACK
C -> S : ACK cuối (TIME_WAIT)
S -x C : RST = ngắt đột ngột, cổng đóng hoặc bị firewall từ chối
why: Cờ SYN chỉ có ở bước đầu; SYN không nhận SYN-ACK thường là cổng lọc (không trả lời), RST là cổng đóng (có trả lời).
```

- **Cửa sổ (window)**: bên nhận báo số byte còn nhận được; window = 0 nghĩa là "đầy, dừng gửi" (zero window).
- **Họ hàng cần phân biệt**: ARP (L2-L3, IPv4) ≠ NDP (ICMPv6, IPv6); ICMP ≠ TCP/UDP (không có cổng); FIN (đóng êm) ≠ RST (huỷ ngay).

### Mục 2 – Wireshark/tshark
| | Capture filter | Display filter |
|---|---|---|
| Khi nào áp | Lúc bắt gói | Sau khi đã bắt |
| Cú pháp | BPF: `host 192.0.2.1 and port 80` | Wireshark: `ip.addr == 192.0.2.1 && tcp.port == 80` |
| Gói không khớp | Bị bỏ, mất vĩnh viễn | Chỉ ẩn |

- **Follow TCP Stream**: ghép lại cả hội thoại của một kết nối để đọc nội dung (HTTP, FTP, Telnet là thấy rõ chữ).
- **Statistics**: *Conversations* (ai nói chuyện với ai, bao nhiêu byte), *Protocol Hierarchy* (tỷ lệ giao thức, phát hiện giao thức lạ), *Expert Info* (cảnh báo: retransmission, RST, zero window...).
- Dấu hiệu quét cổng SYN: một nguồn gửi nhiều SYN tới rất nhiều cổng, nhận RST/ACK (cổng đóng) hoặc SYN-ACK (cổng mở) mà không hoàn tất bắt tay.
- Bộ lọc hay dùng: `tcp.flags.syn==1 && tcp.flags.ack==0`, `tcp.analysis.retransmission`, `tcp.flags.reset==1`, `dns`, `http.request`.

```term
title: analyst — tshark (đọc file pcap)
prompt: $
> tshark -r scan.pcap -Y 'tcp.flags.syn==1 && tcp.flags.ack==0' -T fields -e ip.src -e tcp.dstport | head -4
203.0.113.50	21
203.0.113.50	22
203.0.113.50	23
203.0.113.50	25
!! Cùng một nguồn **203.0.113.50** gửi SYN lần lượt tới 21, 22, 23, 25... → dấu hiệu **quét cổng**.
> tshark -r scan.pcap -q -z conv,tcp | head -6
================================================================================
TCP Conversations
Filter:<No Filter>
                                               |       <-      | |       ->      | |     Total     |
~203.0.113.50:50012 <-> 192.0.2.10:22              1 60         1 60       2 120
!! Mỗi hội thoại chỉ 1-2 gói, vài chục byte: không có dữ liệu ứng dụng, chỉ thăm dò.
> tshark -r scan.pcap -Y 'tcp.flags.reset==1' | wc -l
312
!! Nhiều RST từ mục tiêu = nhiều cổng **đóng**; cổng trả SYN-ACK là cổng **mở**.
= Rút ra: lọc SYN không ACK theo nguồn, xem Conversations, đếm RST để nhận diện quét cổng.
```

### Mục 3 – Subnetting, CIDR, VLSM, IPv6
Quy tắc: **số host = 2^h - 2** (h = số bit host); **block size** = 256 - octet cuối của mask.

| CIDR | Mask | Block | Host hợp lệ | Ví dụ mạng 192.168.10.0 |
|---|---|---|---|---|
| /24 | 255.255.255.0 | 256 | 254 | 192.168.10.0 - .255 |
| /26 | 255.255.255.192 | 64 | 62 | .0 / .64 / .128 / .192 |
| /27 | 255.255.255.224 | 32 | 30 | .0 / .32 / .64 ... |
| /28 | 255.255.255.240 | 16 | 14 | .0 / .16 / .32 ... |
| /30 | 255.255.255.252 | 4 | 2 | Liên kết điểm-điểm |

- Ví dụ: `192.168.10.77/26` → network `192.168.10.64`, broadcast `192.168.10.127`, host `.65 - .126`.
- **VLSM**: cấp mạng lớn nhất trước (vd 100 host → /25), rồi nhỏ dần; liên kết router-router dùng /30 (hoặc /31 theo RFC 3021).
- **Gộp tuyến**: `10.1.0.0/24 ... 10.1.3.0/24` gộp được thành `10.1.0.0/22` (4 mạng liên tiếp, đầu khối chia hết cho 4).
- Dải private (RFC 1918): `10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16`; `169.254.0.0/16` là APIPA (không có DHCP).
- **IPv6**: địa chỉ 128 bit, thường /64 cho mạng LAN; `fe80::/10` link-local (tự cấu hình, chỉ trong liên kết), `2001:db8::/32` dải tài liệu, `::1` loopback, `fc00::/7` unique local.

### Mục 4 – VLAN, trunk, inter-VLAN, STP
- **Access port** thuộc một VLAN, khung không gắn thẻ; **trunk 802.1Q** mang nhiều VLAN bằng thẻ 4 byte (VLAN ID 12 bit, 1-4094).
- **Native VLAN**: khung không thẻ trên trunk; lệch native VLAN hai đầu gây rò VLAN và cảnh báo CDP; nên đổi khỏi VLAN 1 và không dùng cho người dùng.

```topo
# Router-on-a-stick và SVI
🖥️ R1 ; Gi0/0.10 = 192.168.10.1, Gi0/0.20 = 192.168.20.1
🖥️ SW1 ; trunk lên R1, access VLAN 10/20
🖥️ PC-A ; VLAN 10, 192.168.10.11
🖥️ PC-B ; VLAN 20, 192.168.20.11
-- trunk 802.1Q | R1 | SW1
-- access VLAN 10 | SW1 | PC-A
-- access VLAN 20 | SW1 | PC-B
= Router-on-a-stick: 1 cổng vật lý chia thành subinterface (encapsulation dot1Q). SVI: switch L3 tạo interface vlan 10/20 và bật ip routing.
```

| | Router-on-a-stick | SVI (switch L3) |
|---|---|---|
| Định tuyến bởi | Router qua 1 trunk | Switch L3 bằng phần cứng |
| Nghẽn | Link trunk là nút thắt | Tốc độ chuyển mạch |
| Lệnh chính | `encapsulation dot1Q 10` | `interface vlan 10` + `ip routing` |

- **STP (802.1D)**: bầu **root bridge** (Bridge ID thấp nhất = priority + MAC), mỗi switch chọn root port, mỗi segment một designated port, còn lại **blocking** để chống loop. **PortFast** cho cổng người dùng, **BPDU Guard** tắt cổng nếu nhận BPDU. RSTP (802.1w) hội tụ nhanh hơn.

### Mục 5 – Định tuyến tĩnh & OSPF
| Nguồn tuyến | AD mặc định |
|---|---|
| Connected | 0 |
| Static | 1 |
| EIGRP | 90 |
| OSPF | 110 |
| RIP | 120 |

- **Thứ tự chọn**: (1) longest prefix match, (2) AD thấp hơn giữa các giao thức, (3) metric thấp hơn trong cùng giao thức.
- **OSPF**: link-state, metric = **cost** (băng thông tham chiếu mặc định 100 Mbps / băng thông cổng), area 0 là backbone, **ABR** nối area với area 0.
- Trạng thái neighbor: Down → Init → 2-Way → ExStart → Exchange → Loading → Full. **DR/BDR** được bầu trên mạng broadcast (priority cao nhất, rồi router-id cao nhất); neighbor chỉ 2-Way với router DROTHER là bình thường.
- Kẹt **ExStart/Exchange** thường do **MTU lệch** hai đầu; kẹt **Init** thường do một chiều (ACL/lệch cấu hình); không lên neighbor còn do hello/dead timer, area ID, subnet, xác thực lệch.
- Xác thực: `ip ospf authentication message-digest` + `ip ospf message-digest-key 1 md5 ...` (hoặc SHA qua key chain).

```term
title: R1 — Cisco IOS (OSPF neighbor kẹt ExStart do MTU)
prompt: R1#
> show ip ospf neighbor
Neighbor ID     Pri   State           Dead Time   Address         Interface
10.0.0.2          1   EXSTART/DR      00:00:33    10.1.12.2       GigabitEthernet0/1
!! Neighbor **kẹt EXSTART** (đáng lẽ lên FULL) và chu kỳ lặp EXSTART ↔ DOWN: hello thông nhưng trao đổi DBD thất bại.
> debug ip ospf adj
OSPF-1 ADJ   Gi0/1: Nbr 10.0.0.2 has smaller interface MTU
~OSPF-1 ADJ   Gi0/1: Rcv DBD from 10.0.0.2 seq 0x1A3 opt 0x52 flag 0x7 len 32  mtu 1400 state EXSTART
!! MTU phía kia **1400** khác phía ta **1500** → DBD bị từ chối. Sửa MTU cho khớp (hoặc `ip ospf mtu-ignore` tạm thời).
prompt: R1(config-if)#
> ip mtu 1400
prompt: R1#
> show ip ospf neighbor
10.0.0.2          1   FULL/DR         00:00:36    10.1.12.2       GigabitEthernet0/1
> show ip route ospf
O     10.2.0.0/24 [110/20] via 10.1.12.2, 00:00:41, GigabitEthernet0/1
!! `O` = tuyến OSPF, **[110/20]** = AD 110 / cost 20.
= Rút ra: neighbor kẹt ExStart → so sánh MTU hai đầu → sửa MTU → Full → tuyến OSPF xuất hiện.
```

### Mục 6 – NAT/PAT và ACL
| Loại NAT | Ánh xạ | Dùng khi |
|---|---|---|
| Static | 1-1 cố định | Đưa server nội bộ ra ngoài |
| Dynamic | 1-1 từ pool | Ít dùng, tốn IP public |
| PAT/overload | N-1 theo cổng | Người dùng nội bộ ra Internet bằng 1 IP |
| Port forwarding | IP:cổng public → IP:cổng nội bộ | Mở dịch vụ cụ thể |

```term
title: R1 — NAT overload (PAT)
prompt: R1(config)#
> interface GigabitEthernet0/0
prompt: R1(config-if)#
> ip nat inside
> interface GigabitEthernet0/1
> ip nat outside
prompt: R1(config)#
> access-list 10 permit 192.168.10.0 0.0.0.255
> ip nat inside source list 10 interface GigabitEthernet0/1 overload
prompt: R1#
> show ip nat translations
Pro Inside global      Inside local       Outside local      Outside global
tcp 203.0.113.2:1025   192.168.10.11:51000 198.51.100.80:443  198.51.100.80:443
~tcp 203.0.113.2:1026   192.168.10.12:51002 198.51.100.80:443  198.51.100.80:443
!! Hai máy nội bộ khác nhau cùng ra **một IP public 203.0.113.2** nhưng khác **cổng nguồn** → đó là PAT.
= Rút ra: xác định inside/outside, ACL chọn lưu lượng được dịch, rồi `overload`.
```

- **ACL standard** (1-99): chỉ lọc theo IP nguồn → đặt **gần đích**. **Extended** (100-199): nguồn, đích, giao thức, cổng → đặt **gần nguồn**.
- **Wildcard** = 255.255.255.255 - mask: `/24` → `0.0.0.255`; một host: `host 192.0.2.5` (= `0.0.0.0`).
- ACL duyệt từ trên xuống, dòng đầu khớp thắng; cuối có **implicit deny**. Dòng cụ thể đặt trước dòng chung.
- Áp ACL theo hướng `in`/`out` của interface; ACL trên VTY dùng `access-class`.

### Mục 7 – Syslog, SNMP, NTP, NetFlow
| Thành phần | Cổng | Vai trò | Lưu ý |
|---|---|---|---|
| Syslog | UDP 514 (TCP/TLS 6514) | Gom log, mức severity 0 (Emergency) - 7 (Debug) | UDP có thể mất gói |
| SNMP | UDP 161 (trap: 162) | Giám sát/quản lý thiết bị | Dùng v3 |
| NTP | UDP 123 | Đồng bộ giờ | Log lệch giờ thì không đối chiếu được |
| NetFlow/IPFIX | thường UDP 2055 / 4739 | Bản ghi luồng | Phát hiện bất thường, đo băng thông |

- **SNMPv1/v2c**: xác thực bằng **community string** gửi rõ (gần như mật khẩu plaintext). **SNMPv3**: người dùng, `authNoPriv` (xác thực), `authPriv` (xác thực + mã hoá); nên chọn authPriv.
- **Trap/Inform**: thiết bị chủ động báo; polling: NMS hỏi định kỳ (GET).
- NetFlow cho biết *ai-với-ai, bao nhiêu*, không chứa nội dung gói như pcap.

### Mục 8 – Network Hardening thiết bị
| Việc cần làm | Lệnh/biện pháp | Vì sao |
|---|---|---|
| SSH thay Telnet | `transport input ssh`, `ip ssh version 2` | Telnet gửi rõ mật khẩu |
| AAA | `aaa new-model`, TACACS+/RADIUS | Tập trung xác thực, phân quyền, kế toán |
| Mật khẩu | `enable secret`, `service password-encryption` | secret băm mạnh hơn `enable password` |
| Tắt dịch vụ thừa | `no ip http server`, `no cdp run` (cổng ngoài), `no ip source-route` | Giảm bề mặt tấn công |
| Banner | `banner login` cảnh báo pháp lý | Căn cứ pháp lý, không để lộ thông tin |
| Mặt phẳng quản trị | `access-class` trên VTY, VRF mgmt, mạng OOB | Chỉ admin mới vào được |
| Port security | `switchport port-security maximum 2` | Chặn MAC flooding/thiết bị lạ |

- **TACACS+** (TCP/49, mã hoá toàn thân gói, tách AAA) ≠ **RADIUS** (UDP 1812/1813, chỉ mã hoá mật khẩu, hay dùng cho truy cập mạng/802.1X).
- Tham chiếu: CIS Cisco IOS Benchmark, NIST SP 800-41 (firewall) và SP 800-53.

### Mục 9 – Xử lý sự cố kết nối
| Cách tiếp cận | Mô tả |
|---|---|
| Từ dưới lên | L1 cáp/đèn → L2 VLAN/ARP → L3 IP/route → L4 cổng → L7 |
| Từ trên xuống | Bắt đầu từ ứng dụng khi nghi lỗi cấu hình app |
| Chia đôi | Thử điểm giữa đường để loại một nửa |

```steps
# Quy trình khi "không vào được web"
ip a / ipconfig có IP hợp lệ? || Không: kiểm DHCP, cáp, VLAN
ping gateway được? || Không: lỗi L2/VLAN/ARP
ping 8.8.8.8 hay IP ngoài được? || Không: kiểm route/NAT/firewall
nslookup example.com ra IP? || Không: lỗi DNS
curl -v tới cổng dịch vụ ok? || Không: ACL/firewall/dịch vụ chưa nghe cổng
```

```term
title: host — Linux (khoanh vùng lỗi)
prompt: $
> ip -4 addr show eth0 | grep inet
    inet 192.168.10.11/24 brd 192.168.10.255 scope global eth0
> ip route
default via 192.168.10.1 dev eth0
192.168.10.0/24 dev eth0 proto kernel scope link src 192.168.10.11
> ping -c 2 192.168.10.1
2 packets transmitted, 2 received, 0% packet loss
!! Gateway thông → L1/L2/L3 nội bộ ổn.
> ping -c 2 198.51.100.80
~2 packets transmitted, 0 received, 100% packet loss
> traceroute -n 198.51.100.80
 1  192.168.10.1  0.4 ms
 2  10.255.0.1  1.2 ms
~ 3  * * *
!! Đi được 2 hop rồi mất: lỗi nằm **sau hop 2** (route/ACL/firewall). `* * *` chưa chắc là hỏng, có thể thiết bị không trả ICMP.
> nslookup example.com
Address: 198.51.100.80
> ss -tn state established '( dport = :443 )' | wc -l
0
!! DNS ổn nhưng không có kết nối 443 → lỗi nằm ở đường đi/lọc, không phải DNS.
= Rút ra: IP → gateway → ngoài → DNS → cổng dịch vụ; chỗ đầu tiên hỏng là vùng nghi vấn.
```

- **MTU/MSS**: MTU Ethernet 1500, MSS TCP thường 1460. Tunnel/VPN giảm MTU; nếu ICMP "fragmentation needed" bị chặn → "black hole": ping nhỏ được, tải lớn treo. Giải pháp: giảm MTU/clamp MSS (`ip tcp adjust-mss 1360`).
- `ping -M do -s 1472 host` kiểm tra đường đi không phân mảnh (1472 + 28 = 1500).
- `arp -a`/`ip neigh` xem ánh xạ IP-MAC; `dig +short example.com`, `nslookup` kiểm DNS.

### 🖥️ Xem giao diện & thực hành
- [Wireshark User's Guide](https://www.wireshark.org/docs/wsug_html_chunked/) và [mẫu pcap Wireshark](https://wiki.wireshark.org/SampleCaptures)
- [Cisco Packet Tracer (NetAcad, miễn phí)](https://www.netacad.com/courses/packet-tracer)
- [GNS3](https://www.gns3.com/) / [EVE-NG Community](https://www.eve-ng.net/) để thực hành OSPF, NAT, ACL.

> Nguồn: RFC 9293 (TCP), RFC 791, RFC 1918, RFC 4632, RFC 4291, RFC 3411–3418, RFC 5424, IEEE 802.1Q, Cisco IOS configuration guides, Wireshark User's Guide, NIST SP 800-41 Rev.1, CIS Cisco IOS Benchmark.
'''

PARTS = [
    ('Mục 1 – OSI/TCP-IP, TCP, UDP, ICMP, ARP', [
        ('M1 · Đóng gói · Nhận biết',
         'Trong quá trình **đóng gói (encapsulation)** theo TCP/IP, đơn vị dữ liệu ở tầng Giao vận khi dùng TCP gọi là gì?',
         ['**Segment**, gồm tiêu đề TCP cộng dữ liệu ứng dụng',
          '**Frame**, gồm tiêu đề và đuôi kiểm tra lỗi của liên kết',
          '**Packet**, gồm tiêu đề IP với địa chỉ nguồn và đích',
          '**Datagram**, gồm tiêu đề UDP không có kiểm soát luồng'],
         0,
         {'ok': 'Ở tầng Giao vận, dữ liệu ứng dụng được thêm tiêu đề TCP (cổng nguồn/đích, seq, ack, cờ) tạo thành segment. Sau đó tầng Internet bọc thêm tiêu đề IP thành packet và tầng liên kết bọc thành frame.',
          'B': 'Frame là đơn vị của tầng liên kết dữ liệu (Ethernet) với địa chỉ MAC và trường FCS. Nó bọc bên ngoài packet IP, không phải đơn vị của tầng Giao vận.',
          'C': 'Packet là đơn vị của tầng Internet/Mạng, mang địa chỉ IP nguồn và đích. Nó chứa segment bên trong chứ không phải tên gọi ở tầng Giao vận.',
          'D': 'Datagram là cách gọi đơn vị dữ liệu của UDP, giao thức không kết nối. Câu hỏi nói rõ giao thức là TCP nên tên gọi đúng là segment.'}),
        ('M1 · Bắt tay 3 bước · Nhận biết',
         'Thứ tự các cờ trong **bắt tay 3 bước** để thiết lập một kết nối TCP bình thường là gì?',
         ['SYN, rồi SYN+ACK, rồi ACK để hai bên xác nhận số thứ tự',
          'SYN, rồi ACK, rồi FIN để hai bên xác nhận số thứ tự',
          'SYN, rồi SYN, rồi ACK để hai bên cùng khởi tạo số thứ tự',
          'ACK, rồi SYN+ACK, rồi SYN để máy chủ chủ động mở kết nối'],
         0,
         {'ok': 'Client gửi SYN (seq=x), server trả SYN+ACK (seq=y, ack=x+1), client gửi ACK (ack=y+1). Sau bước cuối kết nối ở trạng thái ESTABLISHED và hai chiều đều đã xác nhận.',
          'B': 'Chuỗi này thiếu SYN+ACK của máy chủ và kết thúc bằng FIN, vốn là cờ dùng để đóng kết nối chứ không phải mở. Bắt tay không có bước FIN.',
          'C': 'Hai bên cùng gửi SYN gần như đồng thời chỉ xảy ra ở trường hợp mở đồng thời (simultaneous open) hiếm gặp. Luồng chuẩn là SYN rồi SYN+ACK.',
          'D': 'Kết nối luôn bắt đầu bằng SYN từ phía chủ động; gói ACK không thể đi trước vì chưa có gì để xác nhận. Thứ tự này đảo ngược hoàn toàn quy trình.'}),
        ('M1 · TCP vs UDP · Thông hiểu',
         'Vì sao truy vấn **DNS** thông thường chọn **UDP** thay vì TCP làm giao thức giao vận mặc định?',
         ['Một cặp hỏi-đáp nhỏ, không cần tốn thêm 3 gói bắt tay; ứng dụng tự gửi lại khi mất gói',
          'UDP mã hoá nội dung truy vấn nên DNS không bị nghe lén trên đường truyền',
          'UDP đảm bảo thứ tự và truyền lại gói mất nên kết quả luôn chính xác tuyệt đối',
          'UDP dùng cổng 443 nên đi qua firewall dễ hơn so với TCP/53'],
         0,
         {'ok': 'DNS điển hình chỉ là một truy vấn nhỏ và một phản hồi nhỏ, nên UDP tiết kiệm độ trễ bằng cách bỏ bắt tay. Nếu mất gói, resolver tự gửi lại; khi phản hồi quá lớn hoặc chuyển vùng thì chuyển sang TCP/53.',
          'B': 'UDP không mã hoá gì cả; truy vấn DNS thường đi rõ. Muốn bảo mật phải dùng DNS over TLS hoặc HTTPS, là cơ chế riêng.',
          'C': 'Đảm bảo thứ tự và truyền lại là tính năng của TCP, không phải UDP. UDP không có số thứ tự hay xác nhận ở tầng giao vận.',
          'D': 'DNS dùng cổng 53, không phải 443. Việc chọn UDP không liên quan tới độ dễ đi qua firewall.'}),
        ('M1 · ICMP và ARP · Thông hiểu',
         'Khác biệt cốt lõi giữa **ARP** và **ICMP** trong mạng IPv4 là gì?',
         ['ARP phân giải IP thành MAC trong cùng mạng L2; ICMP mang bản tin báo lỗi và chẩn đoán trên lớp IP',
          'ARP mang bản tin báo lỗi định tuyến; ICMP phân giải IP thành MAC bằng broadcast',
          'Cả hai đều chạy trên TCP nên đảm bảo tin cậy và có số cổng riêng',
          'ARP chạy trên UDP/67 còn ICMP chạy trên UDP/68 để cấp địa chỉ cho máy trạm'],
         0,
         {'ok': 'ARP hỏi bằng broadcast "IP này có MAC nào?" trong cùng mạng L2 và lưu vào bảng ARP. ICMP nằm trên IP, dùng cho echo (ping), destination unreachable, time exceeded (traceroute)... và không có khái niệm cổng.',
          'B': 'Hai vai trò bị đảo: ICMP mới là giao thức báo lỗi/chẩn đoán, còn ARP là giao thức phân giải địa chỉ. ICMP không phân giải MAC.',
          'C': 'ARP không dùng IP hay giao vận, nó đóng gói trực tiếp trong khung Ethernet; ICMP nằm trên IP chứ không dùng TCP. Cả hai đều không có số cổng.',
          'D': 'UDP 67/68 là cổng của DHCP, một giao thức cấp phát địa chỉ khác. ARP và ICMP đều không dùng UDP.'}),
        ('M1 · Đóng kết nối · Vận dụng',
         'Một server gửi gói có cờ **RST** ngay sau khi nhận SYN tới cổng 8443. Kết luận hợp lý nhất?',
         ['Không có tiến trình nghe ở cổng 8443 (cổng đóng) nên host từ chối kết nối',
          'Cổng 8443 mở bình thường và đang chờ ACK cuối của bắt tay',
          'Firewall bỏ gói im lặng (drop) nên client không nhận được phản hồi nào',
          'Server đang đóng kết nối êm đẹp sau khi hoàn tất truyền dữ liệu'],
         0,
         {'ok': 'Khi cổng không có dịch vụ nghe, hệ điều hành trả RST (thường kèm ACK) để từ chối ngay. Đây là cách phân biệt cổng đóng (RST) với cổng mở (SYN-ACK) và cổng bị lọc (không trả lời).',
          'B': 'Cổng mở sẽ trả SYN+ACK chứ không phải RST. RST nghĩa là kết nối bị từ chối hoặc huỷ ngay.',
          'C': 'Firewall dạng drop không trả lời, client chỉ thấy timeout. Ở đây có phản hồi RST nên đó không phải kiểu drop im lặng.',
          'D': 'Đóng êm dùng FIN, và chỉ xảy ra sau khi đã có kết nối. Đây mới là gói SYN đầu tiên nên RST là từ chối.'}),
        ('M1 · Cửa sổ TCP · Phân tích',
         'Bắt gói thấy server liên tục báo `Win=0` trong khi client gửi **TCP Zero Window Probe**. Điều này nói lên điều gì?',
         ['Bộ đệm nhận của server đầy, ứng dụng đọc chậm nên bên gửi phải ngừng gửi và chờ',
          'Đường truyền mất gói nghiêm trọng nên client phải truyền lại toàn bộ dữ liệu',
          'Kết nối đang bị quét cổng SYN vì client không hoàn tất bắt tay',
          'MTU trên đường đi quá nhỏ làm gói bị phân mảnh và bị loại bỏ liên tục'],
         0,
         {'ok': 'Giá trị window trong tiêu đề TCP là lượng dữ liệu bên nhận còn nhận được. `Win=0` nghĩa là đệm đầy, bên gửi phải dừng và thỉnh thoảng gửi probe; nguyên nhân thường là ứng dụng phía server xử lý/đọc chậm chứ không phải lỗi mạng.',
          'B': 'Mất gói biểu hiện bằng retransmission và duplicate ACK trong Expert Info, không phải cửa sổ bằng 0. Zero window là cơ chế điều khiển luồng.',
          'C': 'Quét cổng SYN thể hiện bằng nhiều SYN tới nhiều cổng và không có dữ liệu. Ở đây kết nối đã thiết lập và có luồng dữ liệu với window.',
          'D': 'Sự cố MTU gây treo khi gói lớn không qua được, thường kèm ICMP fragmentation needed hoặc gói lớn bị mất. Nó không làm window về 0.'}),
    ]),
    ('Mục 2 – Phân tích gói tin với Wireshark/tshark', [
        ('M1 · Bộ lọc · Nhận biết',
         'Điểm khác biệt chính giữa **capture filter** và **display filter** trong Wireshark là gì?',
         ['Capture filter loại gói ngay lúc bắt, mất luôn; display filter chỉ ẩn gói đã bắt',
          'Capture filter chỉ ẩn gói trên màn hình; display filter loại gói ngay khi bắt',
          'Cả hai dùng cùng một cú pháp và chỉ khác nhau về màu hiển thị',
          'Capture filter chỉ dùng cho file pcap cũ; display filter chỉ dùng khi bắt trực tiếp'],
         0,
         {'ok': 'Capture filter dùng cú pháp BPF (`host 192.0.2.1 and port 80`) và áp lúc bắt, nên gói không khớp biến mất vĩnh viễn. Display filter dùng cú pháp Wireshark (`ip.addr == 192.0.2.1 && tcp.port == 80`), chỉ ẩn/hiện nên đổi bộ lọc vẫn xem lại được toàn bộ.',
          'B': 'Hai vai trò bị đảo ngược. Chính display filter mới chỉ ẩn gói trên màn hình, còn capture filter quyết định gói nào được ghi lại.',
          'C': 'Cú pháp khác hẳn nhau: BPF dùng `host`, `port`, `and`; display filter dùng tên trường như `tcp.port`, `ip.addr` và `&&`. Khác biệt không chỉ là màu sắc.',
          'D': 'Capture filter chính là bộ lọc áp lúc bắt trực tiếp, còn display filter dùng được cả khi mở file pcap. Phát biểu này đảo sai phạm vi sử dụng.'}),
        ('M1 · Follow Stream · Nhận biết',
         'Chức năng **Follow TCP Stream** của Wireshark dùng để làm gì?',
         ['Ghép các segment của một kết nối thành hội thoại liền mạch để đọc nội dung ứng dụng',
          'Thống kê tỷ lệ các giao thức xuất hiện trong toàn bộ file bắt',
          'Liệt kê cảnh báo bất thường như retransmission, out-of-order của cả phiên',
          'Đo tốc độ truyền theo thời gian giữa hai địa chỉ IP qua biểu đồ'],
         0,
         {'ok': 'Follow TCP Stream lọc đúng một kết nối (theo `tcp.stream`) và ghép dữ liệu hai chiều thành văn bản, rất tiện xem HTTP/Telnet/FTP không mã hoá hoặc payload của một phiên đáng ngờ. Với TLS bạn chỉ thấy dữ liệu đã mã hoá.',
          'B': 'Tỷ lệ giao thức là việc của Statistics - Protocol Hierarchy, hiển thị phần trăm gói và byte theo từng giao thức. Nó không ghép nội dung một kết nối.',
          'C': 'Cảnh báo bất thường nằm ở Expert Information, gom các lỗi/chú ý theo mức độ. Follow Stream không phải bảng cảnh báo.',
          'D': 'Biểu đồ tốc độ theo thời gian là của I/O Graph hoặc Conversations, không phải chức năng ghép luồng nội dung.'}),
        ('M1 · Thống kê · Thông hiểu',
         'Muốn nhanh chóng biết **cặp host nào trao đổi nhiều byte nhất** trong một file pcap lớn, nên dùng mục nào?',
         ['Statistics, mục Conversations, sắp xếp theo số byte',
          'Statistics, mục Protocol Hierarchy, để xem phần trăm từng giao thức',
          'Analyze, mục Expert Information, lọc theo mức Warning',
          'Edit, mục Mark All Displayed, rồi xuất các gói đã đánh dấu'],
         0,
         {'ok': 'Conversations liệt kê từng cặp địa chỉ (Ethernet, IPv4, TCP, UDP) với số gói và byte hai chiều, sắp xếp được để thấy cặp nói nhiều nhất. Đây là cách phát hiện nhanh luồng rò rỉ dữ liệu hoặc máy nói chuyện bất thường.',
          'B': 'Protocol Hierarchy cho biết tỷ lệ giao thức (ví dụ nhiều DNS hơn bình thường) nhưng không chỉ ra cặp host nào chiếm nhiều byte nhất.',
          'C': 'Expert Information gom cảnh báo kỹ thuật như retransmission hay RST, không xếp hạng theo lượng dữ liệu giữa các cặp host.',
          'D': 'Đánh dấu gói chỉ là thao tác chọn thủ công để xuất hoặc ghi chú, không tính toán thống kê lưu lượng.'}),
        ('M1 · Retransmission · Thông hiểu',
         'Trong Expert Info xuất hiện hàng loạt `TCP Retransmission` giữa một client và server. Ý nghĩa đúng là gì?',
         ['Bên gửi chưa nhận ACK nên gửi lại segment, gợi ý mất gói hoặc nghẽn',
          'Server đang quét cổng của client bằng cách gửi lại gói SYN nhiều lần',
          'Kết nối đang bị tấn công DNS amplification làm dội phản hồi lớn',
          'Hai bên đang đàm phán lại khoá mã hoá TLS theo định kỳ'],
         0,
         {'ok': 'Retransmission xảy ra khi hết thời gian chờ ACK (RTO) hoặc nhận nhiều duplicate ACK, nên segment được gửi lại. Số lượng lớn cho thấy mất gói, nghẽn, hoặc phía nhận quá tải; cần xem tiếp RTT và đường đi.',
          'B': 'Quét cổng là một nguồn gửi SYN tới nhiều cổng khác nhau, không phải gửi lại cùng một segment trong một kết nối. Retransmission là cơ chế tin cậy của TCP.',
          'C': 'Khuếch đại DNS dùng UDP với phản hồi lớn tới nạn nhân giả mạo; không liên quan tới TCP retransmission.',
          'D': 'Đàm phán lại khoá TLS là bản tin ở tầng ứng dụng, không sinh ra cảnh báo retransmission của tầng TCP.'}),
        ('M1 · Lọc quét cổng · Vận dụng',
         'Cần liệt kê trong Wireshark các gói **SYN đầu tiên** (không phải SYN-ACK) để phát hiện quét cổng. Display filter đúng là?',
         ['`tcp.flags.syn == 1 && tcp.flags.ack == 0`',
          '`tcp.flags.syn == 1 && tcp.flags.ack == 1`',
          '`tcp.flags.reset == 1 && tcp.flags.syn == 0`',
          '`tcp.analysis.retransmission && tcp.flags.fin == 1`'],
         0,
         {'ok': 'Gói SYN khởi tạo có cờ SYN bật và ACK tắt. Nhóm theo `ip.src` sẽ thấy một nguồn gửi SYN tới rất nhiều cổng đích, đặc trưng của quét cổng SYN.',
          'B': 'SYN bật cùng ACK bật là gói SYN-ACK, phản hồi của cổng mở từ server. Lọc này cho kết quả là các phản hồi, không phải các gói thăm dò.',
          'C': 'Lọc gói RST cho thấy các cổng đóng từ phía mục tiêu, là bằng chứng gián tiếp về quét cổng, nhưng không liệt kê các SYN thăm dò ban đầu.',
          'D': 'Retransmission kèm FIN là sự kiện đóng kết nối được gửi lại, không liên quan tới việc dò cổng bằng SYN.'}),
        ('M1 · Đọc kết quả tshark · Phân tích',
         'Output `tshark -z conv,tcp` cho thấy `203.0.113.50 <-> 192.0.2.10` có **hơn 2000 hội thoại**, mỗi hội thoại chỉ 2 gói tổng cộng 120 byte, cổng đích tăng dần. Kết luận?',
         ['Máy 203.0.113.50 đang quét cổng máy 192.0.2.10 và cần xem xét chặn nguồn này',
          'Đây là lưu lượng web bình thường vì mỗi trang tải bằng nhiều kết nối ngắn',
          'Máy 192.0.2.10 đang sao lưu dữ liệu lớn sang 203.0.113.50 theo từng đợt',
          'Có tấn công ARP spoofing vì số hội thoại rất lớn giữa hai địa chỉ'],
         0,
         {'ok': 'Hàng nghìn hội thoại cực ngắn, 1-2 gói, 120 byte, cổng đích tăng dần là dấu vân tay quét cổng: SYN nhận RST hoặc SYN-ACK rồi dừng, không có dữ liệu ứng dụng. Nên khoanh vùng nguồn và chặn/cảnh báo ở firewall.',
          'B': 'Duyệt web tạo kết nối tới cổng cố định 80/443 với lượng dữ liệu đáng kể, không phải hàng nghìn cổng đích khác nhau mỗi kết nối 120 byte.',
          'C': 'Sao lưu tạo ít kết nối nhưng lưu lượng rất lớn (megabyte). Dữ liệu ở đây gần như bằng không nên không phải truyền dữ liệu.',
          'D': 'ARP spoofing xảy ra ở tầng 2 bằng bản tin ARP, không tạo ra các hội thoại TCP theo cổng. Cổng đích tăng dần cho thấy quét tầng 4.'}),
    ]),
    ('Mục 3 – Subnetting, CIDR, VLSM, IPv6', [
        ('M1 · Số host · Nhận biết',
         'Mạng `192.0.2.0/27` có bao nhiêu **địa chỉ host hợp lệ**?',
         ['30 host, vì còn 5 bit host và 2^5 - 2 = 30',
          '32 host, vì còn 5 bit host và 2^5 = 32',
          '62 host, vì còn 6 bit host và 2^6 - 2 = 62',
          '14 host, vì còn 4 bit host và 2^4 - 2 = 14'],
         0,
         {'ok': '/27 để lại 32 - 27 = 5 bit host nên có 2^5 = 32 địa chỉ, trừ địa chỉ mạng và broadcast còn 30 host hợp lệ (mask 255.255.255.224).',
          'B': 'Con số 32 là tổng địa chỉ của khối /27 nhưng chưa trừ địa chỉ mạng và địa chỉ broadcast, vốn không gán cho máy.',
          'C': 'Giá trị 62 ứng với /26 (6 bit host). Mạng /27 chỉ còn 5 bit host.',
          'D': 'Giá trị 14 ứng với /28 (4 bit host). /27 có nhiều hơn một bit host nên gấp đôi khối đó.'}),
        ('M1 · Dải private · Nhận biết',
         'Địa chỉ nào sau đây thuộc dải **private theo RFC 1918**?',
         ['`172.20.5.9`, nằm trong khối `172.16.0.0/12`',
          '`172.32.5.9`, ngay sau khối 172.16 mở rộng',
          '`169.254.10.20`, địa chỉ tự cấu hình khi thiếu DHCP',
          '`192.0.2.15`, địa chỉ dành riêng cho tài liệu'],
         0,
         {'ok': 'RFC 1918 gồm `10.0.0.0/8`, `172.16.0.0/12` (172.16.0.0 - 172.31.255.255) và `192.168.0.0/16`. Địa chỉ 172.20.5.9 nằm trong khoảng 172.16 - 172.31 nên là private.',
          'B': '172.32.x.x nằm ngoài /12 (kết thúc ở 172.31.255.255) nên là địa chỉ public thông thường, một lỗi phổ biến khi nhớ nhầm cả 172.0.0.0/8.',
          'C': '169.254.0.0/16 là link-local APIPA tự gán khi không có DHCP, không thuộc RFC 1918 và không định tuyến được ra ngoài.',
          'D': '192.0.2.0/24 là dải TEST-NET-1 dành cho tài liệu (RFC 5737), không phải dải private của RFC 1918.'}),
        ('M1 · Gộp tuyến · Thông hiểu',
         'Vì sao bốn mạng `10.1.0.0/24` đến `10.1.3.0/24` có thể **gộp (summarize)** thành `10.1.0.0/22`?',
         ['Bốn khối liên tiếp, đầu khối chia hết cho 4, 22 bit đầu giống nhau',
          'Vì cả bốn mạng đều thuộc dải private nên luôn gộp được',
          'Vì mỗi mạng /24 có 254 host nên tổng bốn mạng vừa một khối /22',
          'Vì VLSM bắt buộc mọi mạng con phải gộp được sau khi chia'],
         0,
         {'ok': 'Gộp được khi các khối liên tiếp, số lượng là luỹ thừa của 2 và địa chỉ đầu căn theo ranh giới của khối. 10.1.0.0 đến 10.1.3.255 có 22 bit đầu giống nhau, nên một tuyến /22 thay thế bốn tuyến /24.',
          'B': 'Là dải private không đủ điều kiện gộp: ví dụ 10.1.0.0/24 và 10.9.0.0/24 đều private nhưng không gộp được thành khối hẹp.',
          'C': 'Số host mỗi mạng không quyết định việc gộp. Điều kiện là tính liên tiếp và căn lề ranh giới nhị phân của địa chỉ mạng.',
          'D': 'VLSM chỉ cho phép dùng mask khác nhau, không bảo đảm các mạng con gộp được; gộp phụ thuộc cách cấp phát địa chỉ liên tiếp.'}),
        ('M1 · IPv6 · Thông hiểu',
         'Địa chỉ IPv6 bắt đầu bằng `fe80::` có đặc điểm nào đúng?',
         ['Link-local, tự cấu hình và chỉ có hiệu lực trong liên kết cục bộ',
          'Địa chỉ unicast toàn cầu được ISP cấp để định tuyến ra Internet',
          'Địa chỉ multicast dùng để gửi tới mọi nút trong tổ chức',
          'Địa chỉ loopback dùng để máy tự trỏ về chính nó'],
         0,
         {'ok': '`fe80::/10` là link-local: mỗi interface IPv6 tự có địa chỉ này, dùng cho NDP, láng giềng và next-hop của định tuyến, và router không chuyển tiếp nó ra khỏi liên kết.',
          'B': 'Địa chỉ unicast toàn cầu nằm trong `2000::/3` (ví dụ tiền tố 2001:db8 để tài liệu), không bắt đầu bằng fe80.',
          'C': 'Multicast bắt đầu bằng `ff00::/8` (ví dụ ff02::1 là mọi nút trong liên kết). fe80 không phải multicast.',
          'D': 'Loopback IPv6 là `::1`, tương đương 127.0.0.1 của IPv4. fe80 không phải loopback.'}),
        ('M1 · Tính subnet · Vận dụng',
         'Máy có địa chỉ `192.168.10.77/26`. Địa chỉ **mạng** và **broadcast** của subnet là gì?',
         ['Mạng `192.168.10.64`, broadcast `192.168.10.127`',
          'Mạng `192.168.10.0`, broadcast `192.168.10.63`',
          'Mạng `192.168.10.64`, broadcast `192.168.10.128`',
          'Mạng `192.168.10.76`, broadcast `192.168.10.255`'],
         0,
         {'ok': '/26 có block size 256 - 192 = 64, các mạng bắt đầu ở 0, 64, 128, 192. Địa chỉ .77 thuộc khối 64 đến 127, nên mạng là .64 và broadcast là .127; host hợp lệ .65 đến .126.',
          'B': 'Khối 0 đến 63 là subnet đầu tiên. Địa chỉ .77 lớn hơn 63 nên thuộc khối kế tiếp, không phải khối này.',
          'C': 'Mạng .64 đúng nhưng broadcast là địa chỉ cuối khối (.127). Địa chỉ .128 đã là địa chỉ mạng của khối kế tiếp.',
          'D': 'Địa chỉ mạng phải là bội số của 64 trong octet cuối, không phải .76; broadcast .255 là của khối cuối cùng chứ không phải khối này.'}),
        ('M1 · Chia VLSM · Phân tích',
         'Cần chia `198.51.100.0/24` cho ba phân đoạn: **100 host**, **50 host**, và một liên kết **point-to-point**. Phương án VLSM nào hợp lý, không chồng lấn?',
         ['`198.51.100.0/25` (126 host), `198.51.100.128/26` (62 host), `198.51.100.192/30` (2 host)',
          '`198.51.100.0/26` (62 host), `198.51.100.64/26` (62 host), `198.51.100.128/30` (2 host)',
          '`198.51.100.0/25` (126 host), `198.51.100.64/26` (62 host), `198.51.100.192/30` (2 host)',
          '`198.51.100.0/24` cho mọi phân đoạn và dùng VLAN để phân biệt'],
         0,
         {'ok': 'VLSM cấp khối lớn nhất trước: 100 host cần /25 (126 host, .0 đến .127), 50 host cần /26 (62 host, .128 đến .191), liên kết P2P dùng /30 (.192 đến .195). Không chồng lấn và còn dư chỗ phía sau.',
          'B': 'Khối /26 chỉ chứa 62 host nên không đủ cho phân đoạn 100 host, dù tổng không gian còn lại vẫn dư.',
          'C': 'Khối `.64/26` nằm trong dải .0 đến .127 của /25 đã cấp nên bị chồng lấn, không thể là subnet khác.',
          'D': 'VLAN tách miền quảng bá nhưng mỗi VLAN vẫn cần mạng con IP riêng; cùng một /24 cho nhiều VLAN không định tuyến được giữa chúng.'}),
    ]),
    ('Mục 4 – VLAN, trunk 802.1Q, inter-VLAN, STP', [
        ('M1 · VLAN · Nhận biết',
         'Mục đích chính của **VLAN** trên switch là gì?',
         ['Chia một switch vật lý thành nhiều miền quảng bá L2 độc lập về mặt logic',
          'Tăng băng thông của cổng bằng cách gộp nhiều cổng vật lý thành một',
          'Dịch địa chỉ IP nội bộ sang địa chỉ công cộng khi ra Internet',
          'Mã hoá toàn bộ lưu lượng giữa hai switch trên đường trunk'],
         0,
         {'ok': 'VLAN tách mạng thành các miền quảng bá riêng trên cùng hạ tầng: quảng bá của VLAN 10 không sang VLAN 20 nếu chưa định tuyến. Nhờ vậy giảm broadcast và phân vùng an ninh.',
          'B': 'Gộp nhiều cổng thành một đường logic là EtherChannel (LACP/PAgP), không phải VLAN.',
          'C': 'Dịch địa chỉ là NAT/PAT ở tầng 3. VLAN không thay đổi địa chỉ IP.',
          'D': '802.1Q chỉ gắn thẻ VLAN, không mã hoá. Muốn mã hoá liên kết cần MACsec hoặc VPN.'}),
        ('M1 · Trunk · Nhận biết',
         '**Trunk 802.1Q** phân biệt khung thuộc VLAN nào bằng cách nào?',
         ['Chèn thẻ 4 byte mang VLAN ID 12 bit, trừ native VLAN không thẻ',
          'Dùng địa chỉ IP nguồn của gói để tra bảng VLAN trong switch nhận',
          'Gửi mỗi VLAN trên một cặp dây riêng biệt giữa hai switch',
          'Thêm cổng TCP đặc biệt vào tiêu đề để switch nhận biết VLAN'],
         0,
         {'ok': '802.1Q thêm 4 byte (TPID 0x8100 và VLAN ID 12 bit, tức 1 đến 4094) vào khung. Chỉ khung của native VLAN đi không thẻ, nên hai đầu trunk phải thống nhất native VLAN.',
          'B': 'Switch L2 phân VLAN theo thẻ hoặc cổng access, không đọc địa chỉ IP. Đọc IP là việc của thiết bị tầng 3.',
          'C': 'Trunk chính là cách dùng một liên kết cho nhiều VLAN, nên không cần tách dây theo VLAN.',
          'D': 'VLAN ở tầng 2, thẻ nằm trong khung Ethernet; số cổng TCP ở tầng 4 không liên quan.'}),
        ('M1 · Native VLAN · Thông hiểu',
         'Vì sao nên đổi **native VLAN** khỏi VLAN 1 và không dùng nó cho người dùng?',
         ['Giảm nguy cơ VLAN hopping và rò khung không thẻ giữa các VLAN',
          'Vì native VLAN bị mã hoá nên thiết bị không đọc được gói của người dùng',
          'Vì VLAN 1 không thể dùng cho STP hay CDP trong mọi thiết bị',
          'Vì native VLAN làm tăng số VLAN tối đa trên mỗi switch lên hơn 4094'],
         0,
         {'ok': 'Khung không thẻ trên trunk bị gán vào native VLAN; nếu hai đầu lệch hoặc kẻ tấn công dùng double-tagging, khung có thể lọt sang VLAN khác. Dùng native VLAN riêng, không có host, và gắn thẻ rõ ràng giúp giảm rủi ro.',
          'B': 'Native VLAN không được mã hoá; nó chỉ là VLAN của khung không thẻ trên trunk.',
          'C': 'VLAN 1 vẫn mang STP và CDP bình thường; khuyến nghị đổi chỉ vì lý do an ninh, không phải do nó không hỗ trợ giao thức.',
          'D': 'Dải VLAN ID 12 bit giới hạn ở 4094 bất kể cấu hình native VLAN.'}),
        ('M1 · Inter-VLAN · Thông hiểu',
         'So với **router-on-a-stick**, ưu điểm chính của **SVI trên switch L3** là gì?',
         ['Định tuyến VLAN bằng phần cứng, không nghẽn ở một trunk duy nhất',
          'Không cần tạo VLAN hay đặt địa chỉ IP cho mỗi VLAN trên thiết bị',
          'Chỉ cần một subinterface vật lý và không cần bật `ip routing`',
          'Tự mã hoá lưu lượng giữa các VLAN nên an toàn hơn hẳn'],
         0,
         {'ok': 'SVI (`interface vlan 10` cùng `ip routing`) cho switch L3 chuyển gói giữa VLAN bằng ASIC ở tốc độ dây. Router-on-a-stick đưa mọi lưu lượng liên VLAN qua một trunk lên router nên dễ nghẽn.',
          'B': 'SVI vẫn cần VLAN tồn tại và mỗi SVI có địa chỉ IP làm gateway cho VLAN đó.',
          'C': 'Mô tả này gần với router-on-a-stick (subinterface). Switch L3 phải bật `ip routing` thì SVI mới định tuyến được.',
          'D': 'Cả hai cách đều không mã hoá lưu lượng; an toàn giữa VLAN do ACL/firewall quyết định.'}),
        ('M1 · Router-on-a-stick · Vận dụng',
         'Cấu hình subinterface cho **VLAN 20** trên router trong mô hình router-on-a-stick. Cặp lệnh nào đúng?',
         ['`interface Gi0/0.20` rồi `encapsulation dot1Q 20` và `ip address 192.168.20.1 255.255.255.0`',
          '`interface Gi0/0.20` rồi `switchport access vlan 20` và `ip address 192.168.20.1 255.255.255.0`',
          '`interface vlan 20` rồi `encapsulation dot1Q 20` và `ip address 192.168.20.1 255.255.255.0`',
          '`interface Gi0/0` rồi `switchport mode trunk` và `ip address 192.168.20.1 255.255.255.0`'],
         0,
         {'ok': 'Subinterface (`Gi0/0.20`) dùng `encapsulation dot1Q 20` để nhận khung thẻ VLAN 20 và gán IP làm gateway. Cổng switch phía kia phải là trunk cho phép VLAN 20.',
          'B': '`switchport access vlan` là lệnh cổng switch, không có trên subinterface của router.',
          'C': '`interface vlan 20` là SVI trên switch L3; router-on-a-stick dùng subinterface, không tạo interface vlan.',
          'D': '`switchport mode trunk` cấu hình cổng switch. Cổng router vật lý cần subinterface với encapsulation, và không đặt IP vào cổng chính trong mô hình này.'}),
        ('M1 · STP · Phân tích',
         'Log cho thấy `%SPANTREE-2-BLOCK_BPDUGUARD: Received BPDU on port Fa0/7 with BPDU Guard enabled. Disabling port.` Điều này nghĩa là gì và nên làm gì?',
         ['Thiết bị lạ phát BPDU vào cổng PortFast; cổng err-disable, cần tìm thiết bị',
          'Cổng bị lỗi cáp vật lý nên switch tự tắt; chỉ cần thay cáp là xong',
          'Switch chuyển cổng sang trunk và đang đàm phán native VLAN',
          'Cổng vi phạm port security vì học quá nhiều địa chỉ MAC'],
         0,
         {'ok': 'BPDU Guard tắt (err-disable) cổng truy nhập khi nhận BPDU, vì máy người dùng không được phép phát BPDU. Cần kiểm tra switch/hub lạ hoặc tấn công thao túng STP, sau đó `shutdown` rồi `no shutdown` hoặc để errdisable recovery.',
          'B': 'Lỗi cáp báo link down/CRC chứ không phải thông điệp BPDU Guard. Thay cáp sẽ không gỡ nguyên nhân.',
          'C': 'Đàm phán trunk thuộc DTP và không sinh ra log BPDU Guard. Cổng bị tắt chứ không chuyển chế độ.',
          'D': 'Vi phạm port security có log `PM-4-ERR_DISABLE: psecure-violation`, khác với log BPDU Guard ở trên.'}),
    ]),
    ('Mục 5 – Định tuyến tĩnh & OSPF', [
        ('M1 · Chọn tuyến · Nhận biết',
         'Router có tuyến `10.0.0.0/8` và `10.1.1.0/24`, gói đến đích `10.1.1.50`. Router chọn tuyến nào?',
         ['Tuyến `10.1.1.0/24` vì khớp tiền tố dài nhất',
          'Tuyến `10.0.0.0/8` vì có AD thấp hơn tuyến còn lại',
          'Tuyến nào được học trước vì router giữ tuyến cũ nhất',
          'Cả hai tuyến, chia tải đều theo số gói gửi đi hằng giây'],
         0,
         {'ok': 'Bước đầu luôn là longest prefix match: /24 cụ thể hơn /8 nên được chọn, bất kể AD hay metric. AD và metric chỉ so sánh giữa các tuyến cùng tiền tố.',
          'B': 'AD dùng để chọn giữa nhiều nguồn cho cùng một tiền tố, không so giữa hai tiền tố khác độ dài. Ở đây AD không quyết định.',
          'C': 'Thời điểm học tuyến không phải tiêu chí chọn đường; router tra bảng theo độ dài tiền tố trước.',
          'D': 'Chia tải (ECMP) chỉ áp dụng cho các tuyến cùng tiền tố và cùng chi phí, không phải hai tiền tố khác nhau.'}),
        ('M1 · AD · Nhận biết',
         'Một router học cùng tiền tố `172.16.5.0/24` từ **OSPF** (AD 110) và từ **route tĩnh mặc định** (AD 1). Tuyến nào vào bảng định tuyến?',
         ['Tuyến tĩnh vì AD 1 thấp hơn AD 110 của OSPF',
          'Tuyến OSPF vì giao thức động luôn ưu tiên hơn tuyến tĩnh',
          'Cả hai cùng vào bảng và cùng được đánh dấu mặc định',
          'Không tuyến nào vào bảng vì hai nguồn xung đột nhau'],
         0,
         {'ok': 'Khi cùng tiền tố từ nhiều nguồn, router chọn AD thấp nhất: static 1 thắng OSPF 110. Dùng floating static (ví dụ AD 200) nếu muốn tuyến tĩnh chỉ là dự phòng.',
          'B': 'Không có quy tắc giao thức động luôn thắng; tiêu chí là giá trị AD. Static có AD 1 nên mặc định ưu tiên hơn OSPF.',
          'C': 'Chỉ tuyến có AD tốt nhất được cài vào bảng cho một tiền tố, trừ trường hợp cùng AD và cùng metric mới chia tải.',
          'D': 'Không xung đột: AD sinh ra để phân xử. Bảng định tuyến chứa tuyến thắng cuộc.'}),
        ('M1 · Trạng thái OSPF · Thông hiểu',
         'Hai router OSPF trên cùng một mạng Ethernet đều là **DROTHER** và hiển thị nhau ở trạng thái **2-Way**. Có lỗi không?',
         ['Không, DROTHER giữ 2-Way với nhau là bình thường; chỉ DR/BDR lên Full',
          'Có, mọi neighbor OSPF đều phải đạt Full thì mới đúng cấu hình',
          'Có, 2-Way nghĩa là hai router dùng sai area ID với nhau',
          'Có, 2-Way nghĩa là hai bên dùng sai khoá xác thực OSPF'],
         0,
         {'ok': 'Trên mạng broadcast/multi-access, chỉ DR/BDR hình thành adjacency Full với các router khác để giảm lưu lượng LSA. Hai DROTHER chỉ cần 2-Way và vẫn nhận bản đồ qua DR.',
          'B': 'Full chỉ bắt buộc với DR/BDR (hoặc mạng point-to-point). Yêu cầu Full cho mọi cặp sẽ làm nổ số adjacency.',
          'C': 'Lệch area ID làm neighbor không lên được quá trạng thái Init/Down, không đạt 2-Way.',
          'D': 'Lệch xác thực làm gói hello bị loại nên neighbor không hình thành; không thể đạt 2-Way.'}),
        ('M1 · Cost OSPF · Thông hiểu',
         'Với băng thông tham chiếu mặc định 100 Mbps, cổng **FastEthernet (100 Mbps)** có cost OSPF bằng bao nhiêu và vấn đề phát sinh với mạng Gigabit là gì?',
         ['Cost 1; cổng 1 Gbps cũng ra cost 1 nên nên tăng `auto-cost reference-bandwidth`',
          'Cost 10; cổng 1 Gbps ra cost 100 nên không cần điều chỉnh thêm',
          'Cost 100; cổng 1 Gbps ra cost 10 nên nên giảm băng thông tham chiếu',
          'Cost 1000; cổng 1 Gbps ra cost 1 nên OSPF bị lặp vòng định tuyến'],
         0,
         {'ok': 'Cost = băng thông tham chiếu / băng thông cổng = 100/100 = 1. Cổng 1 Gbps hay 10 Gbps cũng bị làm tròn xuống 1, nên OSPF không phân biệt đường nhanh/chậm; chỉnh `auto-cost reference-bandwidth 10000` đồng nhất trên mọi router.',
          'B': 'Công thức chia băng thông tham chiếu cho băng thông cổng, nên 100 Mbps ra 1 chứ không phải 10. Cổng 1 Gbps không ra 100.',
          'C': 'Cost 100 không đúng với cổng 100 Mbps; công thức cho 1. Ngoài ra cổng nhanh hơn không thể có cost lớn hơn.',
          'D': 'Cost không bằng 1000 với băng thông tham chiếu mặc định, và cost trùng nhau không gây lặp vòng; nó chỉ làm chọn đường kém tối ưu.'}),
        ('M1 · Cấu hình OSPF · Vận dụng',
         'Cần bật **xác thực MD5** cho OSPF trên interface `Gi0/1`. Cấu hình nào đúng?',
         ['`ip ospf authentication message-digest` và khai báo `message-digest-key`',
          '`enable secret <khoá>` trong chế độ cấu hình chung của router',
          '`access-list 10 permit any` rồi gán ACL vào tiến trình OSPF',
          '`service password-encryption` để các bản tin hello được mã hoá'],
         0,
         {'ok': 'Xác thực OSPF cấu hình theo interface (hoặc area): bật chế độ message-digest và khai báo key ID cùng khoá; hai đầu phải khớp ID và khoá, nếu không neighbor không lên. Phiên bản mới có thể dùng key chain với HMAC-SHA.',
          'B': '`enable secret` chỉ bảo vệ vào chế độ đặc quyền của thiết bị, không liên quan tới xác thực giữa các router OSPF.',
          'C': 'ACL lọc lưu lượng, không xác thực bản tin OSPF; `permit any` còn không có tác dụng bảo vệ.',
          'D': '`service password-encryption` chỉ che mật khẩu dạng rõ trong file cấu hình, không mã hoá hay xác thực gói OSPF trên dây.'}),
        ('M1 · Neighbor kẹt · Phân tích',
         '`show ip ospf neighbor` cho thấy `10.0.0.2  1  EXSTART/DR  10.1.12.2 Gi0/1` kéo dài, `debug ip ospf adj` ghi `Nbr 10.0.0.2 has smaller interface MTU`. Nguyên nhân và cách sửa?',
         ['MTU hai đầu lệch nhau; chỉnh MTU cho khớp (hoặc tạm dùng `ip ospf mtu-ignore`)',
          'Hello/dead timer lệch nhau; phải đặt lại timer hai bên giống nhau',
          'Area ID khác nhau; phải đổi area trên một router cho cùng area',
          'Hai router trùng router-id; phải đổi router-id rồi khởi động lại'],
         0,
         {'ok': 'Trong ExStart/Exchange các router trao đổi DBD; nếu MTU interface khác nhau, DBD bị bên MTU nhỏ từ chối nên neighbor kẹt rồi lặp lại. Sửa MTU cho khớp là cách đúng; `ip ospf mtu-ignore` chỉ là biện pháp tạm.',
          'B': 'Lệch hello/dead timer ngăn neighbor tới 2-Way/Init, không để nó đi tới ExStart. Log cũng nêu rõ MTU.',
          'C': 'Lệch area ID làm gói hello bị loại ngay, neighbor không hình thành; ở đây đã tới ExStart nên area khớp.',
          'D': 'Router-id trùng gây hành vi bất thường về LSA, không sinh thông báo về MTU trong tiến trình DBD.'}),
    ]),
    ('Mục 6 – NAT/PAT và ACL', [
        ('M1 · NAT · Nhận biết',
         'Cấu hình `ip nat inside source list 10 interface Gi0/1 overload` thực hiện loại NAT nào?',
         ['PAT: nhiều địa chỉ nội bộ dùng chung IP của interface ngoài, phân biệt bằng số cổng',
          'NAT tĩnh một-một, mỗi máy nội bộ đổi sang một địa chỉ công cộng riêng',
          'NAT động từ pool, mỗi máy nhận một địa chỉ khác trong dải công cộng',
          'Chuyển tiếp cổng (port forwarding) đưa dịch vụ nội bộ ra Internet'],
         0,
         {'ok': 'Từ khoá `overload` biến NAT thành PAT: nhiều host trong ACL 10 cùng dịch ra IP của Gi0/1, mỗi phiên khác cổng nguồn (bảng thấy 203.0.113.2:1025, :1026...). Đây là kiểu NAT phổ biến cho truy cập Internet.',
          'B': 'NAT tĩnh dùng `ip nat inside source static <local> <global>`, ánh xạ một-một cố định thay vì chia sẻ một IP.',
          'C': 'NAT động cần khai báo pool (`ip nat pool`) và không có `overload`; mỗi máy chiếm hết một địa chỉ trong pool.',
          'D': 'Port forwarding là NAT tĩnh kèm cổng (`ip nat inside source static tcp ... 443 ... 443`), dùng để mở dịch vụ vào trong chứ không phải cho người dùng đi ra.'}),
        ('M1 · Thứ tự ACL · Nhận biết',
         'Điều gì xảy ra với gói không khớp dòng nào trong một **ACL extended** trên Cisco?',
         ['Bị chặn bởi implicit deny ẩn ở cuối ACL',
          'Được cho đi qua vì ACL mặc định cho phép mọi thứ',
          'Được chuyển sang ACL kế tiếp trên interface khác',
          'Được ghi log rồi tự động chuyển sang chế độ học'],
         0,
         {'ok': 'Mọi ACL kết thúc bằng deny any ngầm, nên lưu lượng không được liệt kê cho phép sẽ bị loại. Phải có ít nhất một dòng permit, nếu không ACL chặn toàn bộ.',
          'B': 'Ngược lại: ACL mặc định từ chối. Chỉ khi interface không áp ACL nào thì lưu lượng mới đi tự do.',
          'C': 'Mỗi interface/hướng chỉ áp một ACL cho một giao thức, và gói không được chuyển sang ACL khác sau khi bị xử lý.',
          'D': 'Router không có chế độ học cho ACL; log chỉ xuất hiện nếu dòng có từ khoá `log`, và dòng deny ngầm không tự log.'}),
        ('M1 · Vị trí ACL · Thông hiểu',
         'Vì sao quy tắc cổ điển khuyên đặt **ACL extended gần nguồn** còn **ACL standard gần đích**?',
         ['Extended chặn sớm vì lọc chính xác; standard chỉ biết nguồn nên đặt gần đích',
          'Vì standard mã hoá lưu lượng nên phải đặt gần đích để giải mã',
          'Vì extended chỉ hoạt động trên interface loopback của nguồn',
          'Vì đặt ở đâu cũng được nhưng Cisco bắt buộc theo thứ tự như vậy'],
         0,
         {'ok': 'Extended đủ chính xác (nguồn, đích, giao thức, cổng) nên đặt sát nguồn để loại lưu lượng không mong muốn sớm. Standard chỉ biết IP nguồn, đặt gần nguồn sẽ chặn nguồn đó tới mọi đích; đặt gần đích thu hẹp ảnh hưởng.',
          'B': 'ACL không mã hoá hay giải mã gì; chúng chỉ lọc theo điều kiện khớp.',
          'C': 'Extended áp được trên mọi interface L3 theo hướng in hoặc out, không bị giới hạn ở loopback.',
          'D': 'Không có ràng buộc bắt buộc; đây là khuyến nghị thực hành để tránh chặn nhầm và tiết kiệm tài nguyên.'}),
        ('M1 · Wildcard · Thông hiểu',
         'Dòng ACL `permit ip 192.168.10.0 0.0.0.255 any` khớp với những nguồn nào?',
         ['Mọi địa chỉ từ `192.168.10.0` đến `192.168.10.255`',
          'Chỉ đúng một host `192.168.10.0`',
          'Mọi địa chỉ có octet đầu là `192`',
          'Chỉ các địa chỉ có octet cuối khác 0'],
         0,
         {'ok': 'Wildcard là mặt nạ đảo: bit 0 phải khớp, bit 1 bỏ qua. `0.0.0.255` yêu cầu ba octet đầu khớp 192.168.10 và cho phép octet cuối bất kỳ, tương đương mạng /24.',
          'B': 'Khớp đúng một host cần wildcard `0.0.0.0` hoặc từ khoá `host`. Với 0.0.0.255 octet cuối được bỏ qua.',
          'C': 'Để chỉ khớp octet đầu 192 cần wildcard `0.255.255.255` cùng địa chỉ cơ sở khác; ở đây ba octet đầu đều phải khớp.',
          'D': 'Wildcard không loại giá trị 0 ở octet cuối; mọi giá trị 0 đến 255 đều khớp.'}),
        ('M1 · Viết ACL · Vận dụng',
         'Cho phép nhóm `192.168.10.0/24` truy cập **HTTPS** tới server `198.51.100.80` và chặn mọi thứ còn lại tới server đó. Dòng cấu hình nào đúng?',
         ['`permit tcp 192.168.10.0 0.0.0.255 host 198.51.100.80 eq 443` đặt trước dòng deny còn lại',
          '`permit tcp 192.168.10.0 255.255.255.0 host 198.51.100.80 eq 443` dùng subnet mask',
          '`deny ip any host 198.51.100.80` đặt trước dòng permit HTTPS',
          '`permit udp 192.168.10.0 0.0.0.255 host 198.51.100.80 eq 443` dùng giao thức UDP'],
         0,
         {'ok': 'Extended ACL dùng wildcard và khớp giao thức, nguồn, đích, cổng; dòng permit cụ thể đặt trước dòng deny ip còn lại. HTTPS truyền thống dùng TCP/443.',
          'B': 'ACL Cisco dùng wildcard mask, không phải subnet mask; 255.255.255.0 sẽ bị hiểu là wildcard khác hẳn và khớp sai phạm vi.',
          'C': 'ACL xử lý từ trên xuống, dòng deny any đặt trước sẽ chặn luôn cả HTTPS, dòng permit phía sau không bao giờ được xét.',
          'D': 'HTTPS chuẩn chạy trên TCP/443; UDP 443 chỉ dùng cho QUIC/HTTP3, khác phạm vi yêu cầu ở đây.'}),
        ('M1 · Đọc show access-lists · Phân tích',
         'Output `show access-lists 110`: `10 permit tcp 192.168.10.0 0.0.0.255 any eq 80 (0 matches)`, `20 deny ip any any (413 matches)`. Người dùng vẫn không vào web được dù đã sửa app. Kết luận?',
         ['Lưu lượng rơi vào deny; kiểm tra cổng thực tế, nguồn và hướng áp ACL',
          'ACL đang hoạt động tốt vì dòng deny đã có nhiều lần khớp',
          'Dòng permit hoạt động đúng vì ACL luôn chạy từ dưới lên trên',
          'ACL bị lỗi cú pháp nên router tự bỏ qua toàn bộ ACL'],
         0,
         {'ok': 'Bộ đếm `0 matches` cho dòng permit và 413 cho dòng deny nghĩa là lưu lượng đến đang rơi vào deny. Cần xem gói thực sự là gì (có thể 443 chứ không phải 80), nguồn đúng dải chưa, và ACL áp đúng interface/hướng.',
          'B': 'Số lần khớp lớn ở deny chính là dấu hiệu lưu lượng hợp lệ đang bị chặn, không phải dấu hiệu tốt.',
          'C': 'ACL được xử lý từ trên xuống, dòng đầu khớp thắng; không có chuyện duyệt ngược.',
          'D': 'Nếu cú pháp lỗi router đã từ chối dòng lệnh; ACL đã nạp và đếm số khớp như output cho thấy.'}),
    ]),
    ('Mục 7 – Syslog, SNMP, NTP, NetFlow', [
        ('M1 · Syslog · Nhận biết',
         'Mức **severity** nào của syslog nghiêm trọng nhất và mức nào chỉ dùng để gỡ lỗi?',
         ['0 (Emergency) nghiêm trọng nhất; 7 (Debug) dùng để gỡ lỗi',
          '7 (Emergency) nghiêm trọng nhất; 0 (Debug) dùng để gỡ lỗi',
          '1 (Notice) nghiêm trọng nhất; 6 (Alert) dùng để gỡ lỗi',
          '3 (Warning) nghiêm trọng nhất; 5 (Info) dùng để gỡ lỗi'],
         0,
         {'ok': 'Theo RFC 5424, severity đánh số từ 0 đến 7: Emergency, Alert, Critical, Error, Warning, Notice, Informational, Debug. Số càng nhỏ càng nghiêm trọng; ví dụ `logging trap warnings` gửi từ 0 đến 4.',
          'B': 'Thứ tự bị đảo ngược. Debug là mức 7, Emergency là mức 0 trong chuẩn syslog.',
          'C': 'Notice và Alert bị đặt sai vị trí: Alert là mức 1 (rất nghiêm trọng) còn Notice là mức 5, không phải mức đầu bảng.',
          'D': 'Warning là mức 4 và Informational là mức 6; cách gán số trong phương án này không khớp bảng chuẩn.'}),
        ('M1 · SNMP · Nhận biết',
         'Chuỗi **community** trong SNMPv2c có đặc điểm bảo mật nào?',
         ['Gửi dạng rõ, về bản chất như một mật khẩu dùng chung, không mã hoá',
          'Được mã hoá AES nên không thể bị nghe lén trên đường truyền',
          'Gắn với từng người dùng và có quyền riêng theo vai trò',
          'Chỉ dùng được một lần rồi tự thay đổi sau mỗi phiên làm việc'],
         0,
         {'ok': 'Community của v1/v2c nằm trong bản tin UDP không mã hoá, ai bắt được gói là thấy ngay; `public`/`private` mặc định còn bị dò. Cần dùng SNMPv3 để có người dùng, xác thực và mã hoá.',
          'B': 'Mã hoá AES là tính năng privacy của SNMPv3 (authPriv), không có trong v2c.',
          'C': 'Người dùng và vai trò (USM, VACM) là mô hình của SNMPv3. v2c chỉ có community chung.',
          'D': 'Community là chuỗi tĩnh, không tự đổi; đây chỉ là chuỗi cấu hình sẵn trên thiết bị và NMS.'}),
        ('M1 · SNMPv3 · Thông hiểu',
         'Trong **SNMPv3**, mức bảo mật nào đảm bảo cả xác thực lẫn mã hoá nội dung bản tin?',
         ['`authPriv` dùng xác thực (SHA) và mã hoá (AES)',
          '`noAuthNoPriv` chỉ dùng tên người dùng để nhận diện',
          '`authNoPriv` xác thực nhưng gửi nội dung ở dạng rõ',
          '`community` dùng chuỗi chia sẻ chung cho cả nhóm'],
         0,
         {'ok': 'authPriv xác minh người gửi bằng HMAC (ví dụ SHA) và mã hoá phần dữ liệu (ví dụ AES), bảo vệ cả danh tính lẫn thông tin cấu hình. Đây là mức khuyến nghị cho giám sát qua mạng không tin cậy.',
          'B': 'noAuthNoPriv không xác thực, không mã hoá; chỉ có username để nhận diện, tương đương không có bảo mật.',
          'C': 'authNoPriv có xác thực toàn vẹn nhưng nội dung vẫn đọc được, nên bị nghe lén lộ thông tin cấu hình.',
          'D': 'Community là khái niệm của v1/v2c, không phải mức bảo mật của SNMPv3, và không mã hoá gì.'}),
        ('M1 · NTP · Thông hiểu',
         'Vì sao **đồng bộ thời gian NTP** là điều kiện nền tảng cho giám sát an ninh?',
         ['Log nhiều thiết bị chỉ đối chiếu được khi đồng hồ khớp nhau',
          'NTP mã hoá toàn bộ log gửi về máy chủ syslog trung tâm',
          'NTP tự động chặn các gói tin có dấu hiệu tấn công mạng',
          'NTP tăng băng thông và giảm độ trễ cho các liên kết WAN'],
         0,
         {'ok': 'Khi điều tra sự cố, ta ghép log firewall, server, switch theo dòng thời gian; đồng hồ lệch vài phút làm sai lệch trình tự. Cần nguồn NTP tin cậy (có thể thêm xác thực) và cùng múi giờ.',
          'B': 'NTP chỉ đồng bộ giờ và không mã hoá log; mã hoá log cần TLS syslog hoặc VPN.',
          'C': 'NTP không có khả năng phát hiện hay chặn tấn công; nó cung cấp mốc thời gian cho các hệ thống khác.',
          'D': 'NTP dùng rất ít băng thông và không tối ưu đường truyền; hiệu năng WAN thuộc các cơ chế như QoS.'}),
        ('M1 · Cấu hình log · Vận dụng',
         'Muốn router gửi log từ mức **Warning (4)** trở lên tới syslog server `192.0.2.50`. Cấu hình phù hợp?',
         ['`logging host 192.0.2.50` cùng `logging trap warnings`',
          '`snmp-server host 192.0.2.50 public` cùng `logging buffered`',
          '`ntp server 192.0.2.50` cùng `logging console warnings`',
          '`ip flow-export destination 192.0.2.50 2055` cùng `logging trap 7`'],
         0,
         {'ok': '`logging host` khai báo máy chủ syslog (UDP 514 mặc định) và `logging trap warnings` giới hạn gửi các bản tin từ mức 0 đến 4. Nên bật `service timestamps log datetime msec` để log có thời gian chính xác.',
          'B': '`snmp-server host` gửi trap SNMP chứ không phải syslog, và `logging buffered` chỉ lưu log trong bộ nhớ thiết bị.',
          'C': '`ntp server` chỉ để đồng bộ giờ từ máy đó, còn `logging console` chỉ in ra cổng console cục bộ.',
          'D': '`ip flow-export` xuất bản ghi NetFlow, không phải syslog; `logging trap 7` còn gửi cả mức debug nên rất ồn.'}),
        ('M1 · NetFlow · Phân tích',
         'Bản ghi NetFlow: `203.0.113.77 -> 192.0.2.10 tcp dport 445, 38 000 flows/phút, mỗi flow 2 gói 120 byte`. Nhận định phù hợp nhất?',
         ['Nguồn đang quét cổng SMB 445 trên diện rộng; cần chặn hoặc điều tra nguồn đó',
          'Đây là phiên chép file lớn bình thường giữa hai máy chủ nội bộ',
          'Đây là bản tin hello của OSPF giữa hai router láng giềng',
          'Đây là lưu lượng truy vấn DNS thông thường của máy trạm'],
         0,
         {'ok': 'Số luồng cực lớn, mỗi luồng chỉ 2 gói rất nhỏ, tới một cổng dịch vụ cố định, là mẫu dò quét hoặc dò mật khẩu SMB. NetFlow cho thấy ai-với-ai và hành vi, không có nội dung nhưng đủ để khoanh vùng nguồn.',
          'B': 'Chép file lớn tạo ít luồng với nhiều gói và hàng megabyte, trái với hàng nghìn luồng nhỏ ở đây.',
          'C': 'OSPF dùng IP protocol 89 tới multicast 224.0.0.5 và không đi trên TCP cổng 445.',
          'D': 'DNS dùng cổng 53, và máy trạm không tạo hàng chục nghìn luồng nhỏ tới cổng 445 trên một máy đích.'}),
    ]),
    ('Mục 8 – Network Hardening thiết bị', [
        ('M1 · SSH · Nhận biết',
         'Vì sao quản trị thiết bị mạng nên dùng **SSH** thay vì **Telnet**?',
         ['SSH mã hoá phiên (cả mật khẩu và lệnh) còn Telnet gửi mọi thứ ở dạng rõ',
          'SSH chạy trên UDP nên nhanh hơn Telnet trong mạng WAN',
          'SSH không cần tài khoản và mật khẩu để đăng nhập thiết bị',
          'SSH chỉ truy cập được qua cổng console, an toàn hơn vì có dây riêng'],
         0,
         {'ok': 'Telnet (TCP/23) truyền cả mật khẩu lẫn lệnh dạng rõ nên bị nghe lén dễ dàng. SSH (TCP/22) mã hoá và xác thực máy chủ; cấu hình `ip ssh version 2` và `transport input ssh` trên VTY.',
          'B': 'SSH dùng TCP/22; tính an toàn đến từ mã hoá chứ không từ giao thức giao vận.',
          'C': 'SSH vẫn xác thực người dùng (mật khẩu hoặc khoá công khai); nó không bỏ qua xác thực.',
          'D': 'SSH là truy cập từ xa qua mạng, còn console mới là cổng vật lý cục bộ.'}),
        ('M1 · AAA · Nhận biết',
         '**TACACS+** khác **RADIUS** ở điểm nào thường được dùng để chọn cho quản trị thiết bị?',
         ['TACACS+ dùng TCP/49, mã hoá toàn thân gói và tách riêng AAA',
          'TACACS+ dùng UDP 1812 và chỉ mã hoá phần mật khẩu của người dùng',
          'TACACS+ chỉ dùng cho 802.1X; RADIUS chỉ dùng cho quản trị CLI',
          'TACACS+ không hỗ trợ uỷ quyền từng lệnh; RADIUS thì có'],
         0,
         {'ok': 'TACACS+ (TCP/49) mã hoá toàn bộ thân bản tin và cho phép uỷ quyền theo từng lệnh, rất hợp với quản trị thiết bị. RADIUS (UDP 1812/1813) chỉ mã hoá mật khẩu và hợp với truy cập mạng như 802.1X, VPN.',
          'B': 'UDP 1812 và việc chỉ mã hoá mật khẩu là đặc điểm của RADIUS, mô tả này nhầm tên giao thức.',
          'C': 'Phân vai bị đảo: RADIUS phổ biến cho 802.1X/VPN, còn TACACS+ mạnh ở AAA cho quản trị CLI.',
          'D': 'Ngược lại: TACACS+ hỗ trợ uỷ quyền từng lệnh, còn RADIUS gộp xác thực và uỷ quyền nên kém linh hoạt hơn.'}),
        ('M1 · Dịch vụ thừa · Thông hiểu',
         'Vì sao nên tắt **HTTP server** và hạn chế **CDP** trên các cổng hướng ra ngoài của thiết bị?',
         ['Giảm bề mặt tấn công và tránh lộ thông tin model, phiên bản, địa chỉ quản trị',
          'Vì chúng làm tăng số bản tin ARP và gây loop trong STP',
          'Vì hai dịch vụ này mã hoá lưu lượng nên khó giám sát bằng IDS',
          'Vì chúng chỉ chạy được khi thiết bị dùng OSPF và NAT cùng lúc'],
         0,
         {'ok': 'Dịch vụ không cần dùng là cửa vào cho khai thác lỗ hổng. CDP quảng bá model, IOS, địa chỉ quản trị cho kẻ nghe trên liên kết; `no ip http server`, `no cdp enable` trên cổng biên giúp giảm rò rỉ.',
          'B': 'CDP và HTTP không liên quan tới ARP hay loop STP; vòng lặp là việc của cây khung.',
          'C': 'HTTP server mặc định là không mã hoá, và CDP cũng ở dạng rõ, nên lý do tắt không phải vì mã hoá.',
          'D': 'Hai dịch vụ này không phụ thuộc OSPF hay NAT; chúng chạy độc lập trên thiết bị.'}),
        ('M1 · Mật khẩu · Thông hiểu',
         'Vì sao dùng `enable secret` thay cho `enable password`?',
         ['`enable secret` lưu băm một chiều; `enable password` có thể để dạng rõ',
          '`enable secret` mã hoá được cả các bản tin SNMP gửi qua mạng',
          '`enable secret` cho phép nhiều người dùng cùng tên đăng nhập',
          '`enable secret` tự động chuyển phiên Telnet sang SSH an toàn'],
         0,
         {'ok': '`enable secret` lưu mật khẩu bằng hàm băm (nên dùng loại scrypt/SHA-256 trên IOS mới) và có ưu tiên hơn `enable password`, vốn có thể ở dạng rõ hoặc mã hoá yếu kiểu type 7 dễ đảo ngược.',
          'B': 'Mật khẩu enable không liên quan tới SNMP; bảo mật SNMP nằm ở SNMPv3.',
          'C': 'Chức năng gán nhiều người dùng thuộc AAA/cơ sở dữ liệu cục bộ (`username`), không phải enable secret.',
          'D': 'Chuyển giao thức truy cập từ xa là cấu hình `transport input`; enable secret không làm việc đó.'}),
        ('M1 · Quản trị an toàn · Vận dụng',
         'Chỉ cho phép máy quản trị `192.0.2.100` đăng nhập VTY của router. Cấu hình nào đúng?',
         ['`access-list 5 permit host 192.0.2.100`, rồi `access-class 5 in` trên `line vty 0 4`',
          '`access-list 5 permit 192.0.2.100` rồi `interface Gi0/0` với `ip nat inside`',
          '`ip access-group 5 in` đặt trên line vty, không dùng ACL standard',
          '`no cdp run` toàn cục rồi mở VTY cho mọi địa chỉ nguồn kết nối vào'],
         0,
         {'ok': 'ACL standard nhận diện nguồn được phép, và lệnh `access-class 5 in` áp lên line vty (khác với `ip access-group` dành cho interface). Kết hợp `transport input ssh` và đặt trên mạng quản trị riêng/OOB.',
          'B': '`ip nat inside` thuộc cấu hình NAT và không hạn chế ai vào VTY của router.',
          'C': 'Trên line vty phải dùng `access-class`; `ip access-group` chỉ áp lên interface, nên lệnh này không hợp lệ ở đây.',
          'D': 'Tắt CDP không hạn chế nguồn kết nối; mở VTY cho mọi nguồn là trái yêu cầu.'}),
        ('M1 · Port security · Phân tích',
         'Log: `%PORT_SECURITY-2-PSECURE_VIOLATION: Security violation occurred, caused by MAC address 0050.7966.6801 on port Fa0/12` và `PM-4-ERR_DISABLE: psecure-violation error detected on Fa0/12`. Nên làm gì?',
         ['Xác định thiết bị lạ cắm vào cổng, rồi xử lý và khôi phục cổng khỏi err-disable',
          'Cổng vi phạm chuẩn STP; cần bật PortFast và BPDU Guard để khắc phục',
          'Router đã chặn lưu lượng vì ACL; cần xoá dòng deny trên ACL',
          'Có xung đột cấu hình VLAN native; cần đổi native VLAN trên trunk'],
         0,
         {'ok': 'Log psecure-violation nghĩa là MAC lạ vượt giới hạn `switchport port-security maximum`, mode shutdown đưa cổng vào err-disable. Cần tìm thiết bị ở cổng, xác nhận hợp lệ hay không, rồi `shutdown`/`no shutdown`.',
          'B': 'Vi phạm STP có log BPDU Guard hoặc root guard, khác loại với thông điệp port security ở trên.',
          'C': 'ACL của router không tạo log psecure; port security là tính năng cổng của switch.',
          'D': 'Lệch native VLAN báo bằng cảnh báo CDP/STP trên trunk, không sinh ra thông điệp vi phạm port security.'}),
    ]),
    ('Mục 9 – Xử lý sự cố kết nối bài bản', [
        ('M1 · Phương pháp · Nhận biết',
         'Phương pháp xử lý sự cố **từ dưới lên (bottom-up)** theo mô hình OSI bắt đầu từ đâu?',
         ['Tầng vật lý (cáp, đèn link), rồi lần lượt lên tới tầng ứng dụng',
          'Tầng ứng dụng, rồi đi xuống kiểm tra dần từng tầng bên dưới',
          'Tầng mạng với lệnh ping, rồi nhảy ngay lên tầng ứng dụng',
          'Điểm giữa đường đi, rồi chia đôi vùng nghi vấn liên tục'],
         0,
         {'ok': 'Bottom-up kiểm tra theo thứ tự L1 đến L7: cáp/đèn link, VLAN/ARP, IP/route, cổng giao vận, dịch vụ ứng dụng. Phù hợp khi nghi lỗi hạ tầng và không biết tầng nào hỏng.',
          'B': 'Đó là phương pháp từ trên xuống (top-down), thích hợp khi nghi lỗi ở ứng dụng hay cấu hình.',
          'C': 'Cách này bỏ qua tầng thấp nên không có hệ thống; ping chỉ là một bước kiểm tra L3.',
          'D': 'Đó là phương pháp chia đôi (divide and conquer), khác với đi tuần tự từ tầng dưới.'}),
        ('M1 · Công cụ · Nhận biết',
         'Lệnh nào trên Linux hiển thị **các cổng đang lắng nghe** cùng tiến trình sở hữu?',
         ['`ss -tulnp`',
          '`ip route`',
          '`dig example.com`',
          '`ping -c 2 192.0.2.1`'],
         0,
         {'ok': '`ss -tulnp` liệt kê socket TCP/UDP đang listen (`-l`), dạng số (`-n`) và tiến trình (`-p`), giúp biết dịch vụ có đang nghe cổng mong đợi không. Dùng thay cho `netstat` cũ.',
          'B': '`ip route` in bảng định tuyến (gateway, route mặc định), không liệt kê cổng đang nghe.',
          'C': '`dig` truy vấn DNS để lấy bản ghi tên miền, không cho biết cổng cục bộ nào đang mở.',
          'D': '`ping` chỉ kiểm tra khả năng đến được bằng ICMP echo, không liệt kê dịch vụ trên máy.'}),
        ('M1 · traceroute · Thông hiểu',
         'Trong `traceroute`, dòng hop hiển thị `* * *` có ý nghĩa gì?',
         ['Hop đó không trả ICMP time-exceeded (bị lọc hoặc giới hạn), chưa chắc đã đứt đường',
          'Hop đó chắc chắn đã hỏng nên toàn bộ đường đi phía sau không thể đến được',
          'Gói tin đã đến đích nhưng đích từ chối kết nối bằng RST',
          'Đường truyền đang quá tải làm TTL tăng thêm tại hop đó'],
         0,
         {'ok': 'traceroute dựa vào ICMP time-exceeded do router trả khi TTL về 0. Thiết bị có thể chặn hoặc rate-limit ICMP nên hiện sao, trong khi các hop sau vẫn trả lời; chỉ khi các hop sau cũng sao liên tục mới nghĩ tới đứt đường.',
          'B': 'Hop hiện sao mà hop sau vẫn có trả lời là chuyện thường gặp, nên không thể kết luận hỏng toàn tuyến.',
          'C': 'Khi đến đích, đích trả lời (echo reply hoặc port unreachable) và hiển thị địa chỉ; RST không phải kết quả hiển thị sao.',
          'D': 'TTL do nguồn đặt và giảm dần ở mỗi hop; tải cao không làm TTL tăng, và dấu sao nghĩa là không có phản hồi.'}),
        ('M1 · MTU/MSS · Thông hiểu',
         'Ping gói nhỏ qua VPN thành công nhưng tải trang lớn bị treo; ICMP "fragmentation needed" bị firewall chặn. Hiện tượng này gọi là gì và hướng xử lý?',
         ['Black hole do PMTUD; kẹp MSS hoặc hạ MTU và cho phép ICMP cần thiết',
          'DNS poisoning; cần đổi máy chủ DNS và xoá cache',
          'MAC flooding; cần bật port security trên switch truy cập',
          'Zero window; cần tăng bộ đệm nhận của ứng dụng phía máy chủ'],
         0,
         {'ok': 'Đường hầm giảm MTU hiệu dụng. Gói lớn đặt DF bị loại mà thông báo fragmentation needed bị chặn nên bên gửi không biết giảm kích thước, tạo black hole. Kẹp MSS hoặc giảm MTU và mở ICMP type 3 code 4 là cách khắc phục.',
          'B': 'DNS poisoning làm sai kết quả phân giải; ở đây tên miền vẫn phân giải đúng và triệu chứng liên quan kích thước gói.',
          'C': 'MAC flooding là tấn công bảng CAM của switch, không tạo ra triệu chứng chỉ lỗi với gói lớn.',
          'D': 'Zero window thể hiện server báo đệm đầy trong tiêu đề TCP, không gắn với việc ping nhỏ được mà gói lớn bị mất.'}),
        ('M1 · Khoanh vùng · Vận dụng',
         'Máy ping được gateway nhưng không ping được `198.51.100.80`, còn `nslookup example.com` trả IP đúng. Bước hợp lý tiếp theo?',
         ['Chạy `traceroute -n 198.51.100.80` để xem đường đi dừng ở hop nào',
          'Cài lại hệ điều hành máy trạm vì card mạng có thể bị hỏng',
          'Xoá bảng ARP rồi đổi địa chỉ MAC của card mạng',
          'Tắt DHCP và đặt IP tĩnh mới cho mọi máy trong VLAN'],
         0,
         {'ok': 'Gateway thông nên L1 đến L3 nội bộ ổn, DNS ổn; lỗi nằm ở đường đi phía sau gateway. traceroute cho biết hop dừng, từ đó nghi route, NAT, ACL hoặc ISP.',
          'B': 'Gateway ping được nghĩa là card mạng và hệ điều hành hoạt động; cài lại là quá tay và không nhắm trúng vùng lỗi.',
          'C': 'ARP và MAC không phải nguyên nhân khi gateway đã trả lời ping, vì phân giải ARP đã thành công.',
          'D': 'Thay đổi DHCP và IP hàng loạt gây ảnh hưởng rộng, trong khi triệu chứng chỉ liên quan một đích bên ngoài.'}),
        ('M1 · Đọc kết quả · Phân tích',
         '`ping -M do -s 1472 198.51.100.80` báo `Frag needed and DF set (mtu = 1400)`, còn `ping -s 1300` thành công. Kết luận?',
         ['Đường đi có liên kết MTU 1400; gói lớn hơn bị loại, cần chỉnh MTU/MSS cho phù hợp',
          'Server từ chối ICMP hoàn toàn nên không thể kiểm tra kết nối',
          'Switch đang bị MAC flooding nên làm rớt các gói kích thước lớn',
          'Máy chủ DNS trả sai bản ghi khiến gói bị phân mảnh bất thường'],
         0,
         {'ok': '1472 + 28 byte tiêu đề = 1500 vượt MTU 1400 trên đường đi và cờ DF cấm phân mảnh, nên có thông báo cần phân mảnh; gói 1300 byte lọt qua. Từ đó đặt MSS khoảng 1360 (MTU - 40) để tránh treo ứng dụng.',
          'B': 'Ping nhỏ vẫn thành công nên server và đường đi vẫn đáp ICMP; vấn đề là kích thước gói.',
          'C': 'MAC flooding ảnh hưởng bảng CAM của switch và không sinh thông báo Frag needed với giá trị MTU cụ thể.',
          'D': 'DNS không ảnh hưởng tới việc phân mảnh gói ICMP; thông báo MTU đến từ thiết bị trên đường đi.'}),
    ]),
    # @@NEXT
]


def build():
    return jd_lib.assemble(
        'vcsm1', 'Ôn M1', 'Ôn Module 1 – Network For Cyber Security (Nền tảng Mạng & Giám sát lưu lượng)',
        'Phạm vi: TCP/IP, phân tích gói tin Wireshark, Subnetting, VLAN, OSPF, NAT/ACL, Syslog/SNMP, Network Hardening và xử lý sự cố kết nối.',
        PARTS, theory=THEORY,
        intro_head='Bối cảnh: **Ôn theo khoá học – Module 1**. ')
