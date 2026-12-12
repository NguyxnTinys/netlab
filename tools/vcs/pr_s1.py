# -*- coding: utf-8 -*-
"""Chặng 1 – Nền tảng mạng chuẩn CCNA (mức Vận dụng / Vận dụng cao)."""
import ipaddress as ipa

from practice_lib import M, L, mcq, multi, inp, short, codebug, data, R, E, S, num

# ---------------------------------------------------------------- kiểm chứng số liệu (build sẽ dừng nếu sai)
_n = ipa.ip_network('10.20.37.200/21', strict=False)
assert str(_n.broadcast_address) == '10.20.39.255' and str(_n.network_address) == '10.20.32.0'
assert ipa.ip_network('0.0.0.0/27').num_addresses - 2 == 30
assert ipa.ip_address('192.168.10.62') in ipa.ip_network('192.168.10.0/26')
assert ipa.ip_address('192.168.10.66') not in ipa.ip_network('192.168.10.0/26')
assert list(ipa.collapse_addresses(ipa.ip_network('172.16.%d.0/24' % i) for i in range(8, 16))) == [ipa.ip_network('172.16.8.0/21')]
_vl = list(ipa.ip_network('172.20.8.0/23').subnets(new_prefix=24))
assert str(_vl[0]) == '172.20.8.0/24' and str(list(ipa.ip_network('172.20.9.0/24').subnets(new_prefix=26))[2]) == '172.20.9.128/26'
# phân mảnh: 5000 B (20 header) qua MTU 1400 → data/mảnh = floor(1380/8)*8 = 1376
_d, _per = 4980, (1400 - 20) // 8 * 8
assert _per == 1376 and _d // _per == 3 and (_d // _per) * _per // 8 == 516
assert round(65535 * 8 / 0.1 / 1e6, 2) == 5.24

# ======================================================================
C1_OSI = M('c1-osi', 1, 'p1', '🧭', 'Mô hình OSI/TCP-IP, đóng gói & hành trình của một gói tin', 35,
           ['Xác định một hiện tượng/thiết bị/tấn công thuộc tầng nào và vì sao',
            'Mô tả chính xác trường nào thay đổi khi gói đi qua switch, router, NAT',
            'Tính MSS, kích thước frame, offset phân mảnh; chẩn đoán lỗi PMTUD'],
           [], [
    L('Các tầng, đơn vị dữ liệu (PDU) và đóng gói', r"""
### Vì sao phải nghĩ theo tầng?
Mỗi tầng giải quyết **một** việc và chỉ "nói chuyện" với tầng tương ứng ở máy bên kia thông qua **header** của nó. Khi gặp một sự cố hay một cuộc tấn công, câu hỏi đầu tiên luôn là *nó xảy ra ở tầng nào?* – vì công cụ quan sát và biện pháp phòng thủ ở mỗi tầng khác nhau (switch không thấy URL, WAF không thấy MAC).

| OSI | TCP/IP | PDU | Định danh | Thiết bị / giao thức | Tấn công tiêu biểu |
|---|---|---|---|---|---|
| 7 Application · 6 Presentation · 5 Session | Application | Data | URL, hostname, user | HTTP, DNS, SSH, TLS¹, WAF, proxy | SQLi, XSS, HTTP flood |
| 4 Transport | Transport | Segment (TCP) / Datagram (UDP) | **Port** | TCP, UDP, firewall L4 | SYN flood, port scan |
| 3 Network | Internet | Packet | **IP** | IP, ICMP, router, OSPF/BGP | IP spoofing, ICMP flood, route hijack |
| 2 Data link | Link | Frame | **MAC**, VLAN | Ethernet, switch, ARP², 802.1Q | ARP spoofing, MAC flooding, VLAN hopping |
| 1 Physical | Link | Bit | – | cáp, sóng, hub | nghe lén vật lý, gây nhiễu |

> ¹ TLS nằm giữa tầng 4 và 7; ² ARP dùng frame L2 để phân giải địa chỉ L3. Trong bài thi, **lập luận** (nó đọc trường nào, dựa vào header nào) quan trọng hơn con số tầng.

### Đóng gói (encapsulation) và bóc gói
Khi gửi, dữ liệu đi **từ trên xuống**, mỗi tầng thêm header của mình; bên nhận bóc **từ dưới lên**:
```
[ Ethernet 14B ][ IPv4 20B ][ TCP 20B ][ dữ liệu HTTP ... ][ FCS 4B ]
    tầng 2          tầng 3     tầng 4      tầng 7            tầng 2
```
Một thiết bị chỉ đọc tới tầng nó cần: **switch** đọc tới L2, **router** tới L3, **firewall stateful** tới L4, **WAF/IPS** tới L7. Thiết bị không giải mã TLS thì không thể đọc nội dung HTTP bên trong.

### Kích thước header cần thuộc
| Header | Kích thước | Ghi chú |
|---|---|---|
| Ethernet II | 14 B + 4 B FCS | thêm 4 B nếu có tag 802.1Q; frame tối thiểu **64 B** (gồm FCS), thiếu thì đệm (padding) |
| IPv4 | 20 B (tối đa 60 B) | trường IHL tính theo đơn vị 4 byte |
| IPv6 | 40 B cố định | |
| TCP | 20 B (tối đa 60 B) | Data offset tính theo đơn vị 4 byte |
| UDP | 8 B | |
| ICMP echo | 8 B | |
> Wireshark thường **không** hiển thị FCS (card mạng bỏ trước khi đưa lên), nên frame nhỏ nhất bạn thấy trong capture là 60 B chứ không phải 64 B.
""", [
        mcq('o1', 'VD', 'Một thiết bị chặn được request chứa `UNION SELECT` trong tham số URL khi đi qua HTTP, nhưng **cho qua** đúng request đó khi đi qua HTTPS (thiết bị không giải mã TLS). Thiết bị này lọc ở tầng nào và vì sao bị qua mặt?',
            ['Tầng 7 – nó phải đọc payload HTTP, mà payload đã bị TLS mã hóa nên không thấy chuỗi',
             'Tầng 4 – nó chỉ đọc cổng TCP, mà cổng 443 được cấu hình mặc định là luôn cho phép',
             'Tầng 3 – nó lọc theo IP, mà HTTPS làm thay đổi IP nguồn sau mỗi lần bắt tay TLS',
             'Tầng 2 – nó soi frame Ethernet, mà với HTTPS cả địa chỉ MAC đích cũng bị mã hóa'],
            '''Để nhận ra chuỗi `UNION SELECT` thiết bị phải đọc **nội dung HTTP** ⇒ tầng 7. TLS mã hóa toàn bộ dữ liệu ứng dụng (URL, header, body) – chỉ IP, port và một phần handshake (SNI) còn đọc được.
**Vì sao các phương án khác sai:** lọc theo cổng không bao giờ nhận ra được chuỗi SQL; HTTPS không đổi IP nguồn; TLS không mã hóa header Ethernet/IP (nếu thế thì gói không định tuyến được).
**Hệ quả thực tế:** WAF phải đứng ở điểm **kết thúc TLS** (reverse proxy, load balancer có chứng chỉ) hoặc làm SSL inspection.''',
            ['Muốn thấy chuỗi `UNION SELECT` thì phải đọc phần nào của gói?']),
        inp('o2', 'VDC', 'Một gói TCP SYN **không có option**, không có VLAN tag, gửi trên Ethernet. Kích thước **frame trên dây** (tính cả FCS) là bao nhiêu byte?',
            num(64), '64 byte',
            '''Cộng header: Ethernet 14 + IPv4 20 + TCP 20 + FCS 4 = **58 B** – nhỏ hơn mức tối thiểu 64 B của Ethernet ⇒ card mạng **đệm thêm 6 B** ⇒ frame thực tế **64 B**.
Bẫy: trả lời 58 (quên padding) hoặc 54/60 (số Wireshark hiển thị – không có FCS, có/không padding).''',
            ['Cộng 4 header lại.', 'So kết quả với kích thước frame Ethernet tối thiểu.'], placeholder='byte'),
    ]),
    L('Hành trình của một gói qua switch và router', r"""
### Bước 1 – Máy gửi quyết định: gửi thẳng hay qua gateway?
Máy lấy **IP đích AND subnet mask của chính nó**, so với địa chỉ mạng của mình:
- **Cùng mạng** → dùng ARP hỏi MAC **của chính IP đích**, gửi thẳng.
- **Khác mạng** → dùng ARP hỏi MAC **của default gateway**, gửi frame tới gateway. IP đích trong gói **vẫn là IP của máy đích**.

### Bước 2 – Tại mỗi router (mỗi "hop")
1. Kiểm tra FCS, **bỏ** header L2 cũ.
2. Tra bảng định tuyến theo **IP đích** → chọn next hop và interface ra.
3. **TTL − 1**; nếu TTL về 0 thì bỏ gói và gửi ICMP *Time Exceeded* về nguồn (đây là cơ chế của traceroute). Tính lại checksum IP.
4. Tìm MAC của next hop (ARP), đóng **frame mới**: MAC nguồn = MAC interface ra của router, MAC đích = MAC next hop.

Switch thì **không** đổi gì trong frame: nó chỉ đọc MAC đích để chọn cổng ra.

| Trường | Đổi khi qua router? |
|---|---|
| MAC nguồn / MAC đích | **Có** – đổi ở mỗi hop |
| IP nguồn / IP đích | **Không** (trừ khi có NAT) |
| TTL | Giảm 1 qua mỗi router |
| Port TCP/UDP | Không (trừ PAT) |

### Hệ quả cho người làm bảo mật
- MAC chỉ có ý nghĩa **trong một đoạn L2** ⇒ không thể dùng MAC trong capture để truy ra máy tấn công ở mạng khác.
- TTL ban đầu theo hệ điều hành: **Linux/macOS 64, Windows 128, thiết bị mạng 255**. Từ TTL quan sát được, suy ra được số hop và đoán hệ điều hành. Gói bị chèn hay giả mạo thường có TTL **lệch hẳn** so với các gói khác của cùng phiên.
""", [
        mcq('o3', 'VD', 'Theo ví dụ mẫu, nếu bắt gói ở **đoạn R1 → R2** thì gói từ PC A tới Server có **MAC nguồn** là gì?',
            ['MAC interface G0/1 của R1 (R1b) – vì router đóng frame mới ở mỗi hop',
             'MAC của PC A (AA) – vì địa chỉ nguồn được giữ nguyên suốt đường đi',
             'MAC interface G0/0 của R1 (R1a) – là gateway mà PC A đã gửi frame tới',
             'MAC interface G0/0 của R2 (R2a) – vì frame luôn mang MAC router kế tiếp'],
            '''Mỗi router **đóng frame mới**: MAC nguồn = MAC interface **đi ra** (R1b), MAC đích = MAC của next hop (R2a). R1a chỉ xuất hiện ở đoạn A → R1 (với vai trò MAC đích). AA không bao giờ đi qua khỏi LAN của A.''',
            ['Ai là người gửi frame trên đoạn R1 → R2?']),
        inp('o4', 'VD', 'Server nhận một gói có **TTL = 57**. Biết máy gửi chạy Linux. Gói đã đi qua bao nhiêu router?',
            num(7), '7 router',
            'Linux đặt TTL ban đầu 64; mỗi router trừ 1 ⇒ 64 − 57 = **7**. Nếu thấy TTL 121 thì máy gửi nhiều khả năng là Windows (128 − 7).',
            ['TTL ban đầu của Linux là bao nhiêu?'], placeholder='số router'),
        mcq('o5', 'VDC', 'PC cấu hình `10.0.0.10/16`, gateway `10.0.0.1`. Thực tế LAN là `10.0.0.0/24`; máy `10.0.5.20` nằm ở một mạng khác sau router. Ping `8.8.8.8` thành công, ping `10.0.5.20` **thất bại**. Vì sao?',
            ['PC coi 10.0.5.20 cùng mạng nên ARP trực tiếp IP đó thay vì gửi qua gateway; không ai trả lời',
             'Router chặn ICMP tới mạng 10.0.5.0/24 vì phát hiện PC khai báo sai subnet mask khi gửi',
             'Gói tới 10.0.5.20 bị NAT sai vì PC khai báo mask /16 rộng hơn so với mạng thực tế',
             'PC gửi gói qua gateway, nhưng máy đích trả lời đi thẳng nên firewall stateful chặn lại'],
            '''Áp dụng **bước 1**: 10.0.5.20 AND 255.255.0.0 = 10.0.0.0 – trùng mạng của PC (theo mask **sai** /16) ⇒ PC ARP trực tiếp 10.0.5.20 trong LAN; máy đó không cùng LAN nên không ai trả lời. 8.8.8.8 khác mạng ⇒ đi qua gateway ⇒ vẫn chạy.
Bẫy: nếu router bật **proxy ARP** thì router trả lời thay và ping lại **chạy** – lỗi bị che giấu, sau này rất khó điều tra. Router không biết mask của PC (mask không nằm trong gói).''',
            ['Làm lại bước 1 với mask /16 của PC.', 'Mask có nằm trong header IP không?']),
    ], example=r"""
```topo
# Topo của ví dụ: 3 đoạn L2 nối với nhau bởi 2 router
? Mỗi đường nối là một **đoạn L2** riêng. Chữ dưới dây là cổng, IP và MAC ở đúng đầu dây đó. Ba đoạn ứng với ba hàng của bảng ngay dưới.
💻 PC A
-- Đoạn 1 ; 192.168.1.0/24 | NIC ; 192.168.1.10 ; MAC AA | G0/0 ; 192.168.1.1 ; MAC R1a
🔀 R1;router
-- Đoạn 2 ; 10.0.0.0/30 | G0/1 ; 10.0.0.1 ; MAC R1b | G0/0 ; 10.0.0.2 ; MAC R2a
🔀 R2;router
-- Đoạn 3 ; 172.16.0.0/24 | G0/1 ; 172.16.0.1 ; MAC R2b | NIC ; 172.16.0.50 ; MAC SS
🖥️ Server
```

A gửi gói tới Server. Bước 1: 172.16.0.50 khác mạng 192.168.1.0/24 ⇒ ARP hỏi MAC của gateway 192.168.1.1 (= R1a).

| Đoạn | MAC nguồn | MAC đích | IP nguồn | IP đích | TTL |
|---|---|---|---|---|---|
| Đoạn 1: A → R1 | AA | R1a | 192.168.1.10 | 172.16.0.50 | 64 |
| Đoạn 2: R1 → R2 | R1b | R2a | 192.168.1.10 | 172.16.0.50 | 63 |
| Đoạn 3: R2 → Server | R2b | SS | 192.168.1.10 | 172.16.0.50 | 62 |

Quan sát: cột IP giữ nguyên, cột MAC đổi theo từng đoạn, TTL giảm dần.
"""),
    L('MTU, MSS, phân mảnh và Path MTU Discovery', r"""
### Định nghĩa
- **MTU** (Maximum Transmission Unit): kích thước lớn nhất của **gói IP** (header IP + payload) mà một liên kết mang được. Ethernet: **1500 B**.
- **MSS** (Maximum Segment Size): số byte **dữ liệu TCP** tối đa trong một segment. Mỗi bên khai báo MSS trong gói SYN. Với IPv4: MSS = MTU − 20 (IP) − 20 (TCP) = **1460**.
- Mỗi lớp bọc thêm (tunnel) làm MTU hiệu dụng nhỏ đi: PPPoE −8 (còn 1492), **GRE −24** (còn 1476), VXLAN khoảng −50, IPsec ESP khoảng −50 tới −73 tùy thuật toán.

### Phân mảnh IPv4
Khi gói lớn hơn MTU của liên kết kế tiếp:
- **DF = 0** (Don't Fragment tắt) → router cắt gói thành nhiều mảnh. Mỗi mảnh có header IP riêng. **Fragment Offset** tính theo đơn vị **8 byte**, nên phần dữ liệu của mọi mảnh (trừ mảnh cuối) phải là **bội số của 8**. Cờ **MF = 1** ở mọi mảnh trừ mảnh cuối. Chỉ mảnh đầu chứa header TCP/UDP ⇒ firewall/IDS phải **ghép lại** mới biết cổng.
- **DF = 1** → router bỏ gói và gửi về **ICMP type 3 code 4** (*Fragmentation needed*), kèm MTU của chặng kế tiếp. Máy gửi giảm kích thước gói – cơ chế này gọi là **Path MTU Discovery (PMTUD)**. Với IPv6, router **không bao giờ** phân mảnh; thay vào đó nó gửi ICMPv6 *Packet Too Big*.

### Hai hệ quả hay ra đề
1. **PMTUD black hole:** firewall chặn **toàn bộ** ICMP thì máy gửi không bao giờ nhận được thông báo "cần phân mảnh". Triệu chứng: bắt tay TCP thành công, trang nhỏ và SSH chạy bình thường, nhưng tải file hoặc trang lớn bị **treo**. Cách xử lý:
   - cho phép ICMP type 3 code 4 (và ICMPv6 type 2);
   - hoặc dùng **MSS clamping** trên router/firewall: `iptables -t mangle -A FORWARD -p tcp --tcp-flags SYN,RST SYN -j TCPMSS --clamp-mss-to-pmtu`.
2. **Tấn công dùng phân mảnh:**
   - *tiny fragment*: đẩy cờ TCP sang mảnh thứ hai để vượt bộ lọc;
   - *overlapping fragment*: IDS và máy đích ghép gói khác nhau;
   - các đợt **UDP amplification** thường mang gói rất lớn bị phân mảnh – đây là dấu hiệu nhận diện trong PCAP.
""", [
        inp('o6', 'VD', 'Đường hầm **GRE** (thêm 24 B header) chạy trên Ethernet MTU 1500. Giá trị **MSS** cần clamp cho TCP/IPv4 đi trong tunnel là bao nhiêu?',
            num(1436), '1436',
            'MTU trong tunnel = 1500 − 24 = 1476. MSS = 1476 − 20 (IP) − 20 (TCP) = **1436**. Bẫy: trừ header IP/TCP trước rồi quên trừ GRE, hoặc trừ GRE hai lần.',
            ['Tính MTU còn lại bên trong tunnel trước.'], placeholder='byte'),
        inp('o7', 'VDC', 'Gói IPv4 **5000 B** (header 20 B, DF=0) đi qua liên kết **MTU 1400**. Mảnh **cuối cùng** có Fragment Offset (đơn vị 8 byte) bằng bao nhiêu?',
            num(516), '516 (4 mảnh: 1376 + 1376 + 1376 + 852 byte dữ liệu)',
            '''1. Dữ liệu cần chuyển: 5000 − 20 = 4980 B.
2. Dữ liệu tối đa mỗi mảnh: 1400 − 20 = 1380 – **không chia hết cho 8** ⇒ hạ xuống **1376** (= 172 × 8). Đây là **bẫy chính** của bài.
3. 4980 = 1376 × 3 + 852 ⇒ 4 mảnh. Mảnh cuối bắt đầu tại byte 4128 ⇒ offset = 4128 / 8 = **516**.
Nếu dùng 1380 bạn sẽ ra 517,5 – không phải số nguyên, đó là dấu hiệu đã quên quy tắc bội số của 8.''',
            ['Dữ liệu mỗi mảnh (trừ mảnh cuối) phải là bội số của mấy?', 'Offset = byte bắt đầu / 8.'], placeholder='offset'),
        mcq('o8', 'VDC', 'Sau khi dựng **IPsec site-to-site**, người dùng chi nhánh mở trang chủ intranet và SSH bình thường, nhưng tải file lớn qua HTTP/SMB **treo giữa chừng**. Firewall hai đầu đang chặn **toàn bộ ICMP**. Nguyên nhân và cách xử lý?',
            ['PMTUD hỏng do ICMP "fragmentation needed" bị chặn; cho phép ICMP 3/4 hoặc clamp MSS trên tunnel',
             'Tunnel IPsec thiếu băng thông; cần nâng đường truyền chi nhánh và bật QoS ưu tiên lưu lượng file',
             'SMB và HTTP bị IPS chặn vì dung lượng lớn bất thường; cần thêm ngoại lệ cho dải IP chi nhánh',
             'Khóa phiên IPsec hết hạn trong lúc tải; cần tăng lifetime của phase 2 để không bị rekey giữa chừng'],
            '''Khớp **triệu chứng** với lý thuyết: gói nhỏ (bắt tay, SSH, trang nhỏ) đi qua được, còn gói đầy 1500 B thì không, vì IPsec làm MTU nhỏ đi. Thêm vào đó ICMP bị chặn ⇒ PMTUD black hole.
**Vì sao các phương án khác sai:** thiếu băng thông chỉ làm **chậm**, không làm treo đúng ở những gói lớn; IPS không chặn theo dung lượng file; rekey diễn ra trong suốt (không gây treo lặp lại có quy luật).''',
            ['Gói nhỏ đi được, gói lớn thì không – điều gì khác nhau giữa chúng?']),
    ], example=r"""
**Phân mảnh gói 4000 B (header 20 B) qua MTU 1500:**
1. Dữ liệu = 4000 − 20 = 3980 B. Dữ liệu tối đa mỗi mảnh = 1500 − 20 = 1480 (1480 / 8 = 185 ✔ chia hết cho 8).
2. Mảnh 1: byte 0–1479, offset **0**, MF=1, dài 1500 B.
3. Mảnh 2: byte 1480–2959, offset 1480/8 = **185**, MF=1, dài 1500 B.
4. Mảnh 3: byte 2960–3979 (1020 B), offset 2960/8 = **370**, MF=0, dài 1040 B.
Kiểm tra: 1480 + 1480 + 1020 = 3980 ✔.
"""),
], summary=r"""
- Hỏi "tầng nào" = hỏi "thiết bị đọc **header nào** để ra quyết định".
- Qua router: **MAC đổi, IP giữ nguyên, TTL − 1**. NAT/PAT mới đổi IP/port.
- MSS = MTU − 40 (IPv4). Tunnel làm MTU nhỏ đi. Phân mảnh tính offset theo đơn vị **8 byte**.
- Chặn hết ICMP ⇒ PMTUD black hole ⇒ gói lớn bị treo.
""")

# ======================================================================
C1_L2 = M('c1-l2', 1, 'p1', '🔀', 'Switching, ARP, VLAN/802.1Q, STP và các tấn công tầng 2', 40,
          ['Dự đoán switch chuyển/flood frame thế nào từ bảng MAC',
           'Giải thích cơ chế ARP spoofing, MAC flooding, VLAN hopping, tấn công STP',
           'Chọn đúng tính năng bảo vệ L2: port security, DHCP snooping, DAI, BPDU/Root guard'],
          ['c1-osi'], [
    L('Switch học và chuyển frame như thế nào', r"""
### Bảng MAC (CAM table)
Mỗi khi nhận một frame, switch làm 2 việc:
1. **Học (learn):** ghi `MAC nguồn → cổng vào, VLAN` vào bảng MAC. Mục học được tự xóa sau thời gian **aging**, mặc định **300 s**.
2. **Chuyển (forward):** tra **MAC đích** trong bảng:
   - có trong bảng → gửi ra **đúng một cổng** đó;
   - không có (*unknown unicast*), hoặc là broadcast `ff:ff:ff:ff:ff:ff`, hoặc multicast → **flood** ra mọi cổng **cùng VLAN**, trừ cổng vào.

### Miền đụng độ và miền quảng bá
- **Collision domain:** mỗi cổng switch là một miền đụng độ riêng (hub thì gộp tất cả lại thành một).
- **Broadcast domain:** mỗi VLAN là một miền quảng bá. Router (hoặc L3 switch) **chặn** broadcast.

### Tấn công MAC flooding (CAM overflow)
Kẻ tấn công gửi hàng trăm nghìn frame với MAC nguồn ngẫu nhiên (công cụ `macof`) ⇒ bảng MAC đầy ⇒ frame tới MAC "chưa học được" bị **flood** ⇒ switch hoạt động như hub, kẻ tấn công **nghe lén** được traffic của người khác.

**Port security** giới hạn số MAC trên mỗi cổng access:
```
interface Gi0/5
 switchport mode access
 switchport port-security
 switchport port-security maximum 2
 switchport port-security mac-address sticky
 switchport port-security violation restrict
```
Có 3 chế độ xử lý vi phạm:

| Chế độ | Bỏ frame vi phạm | Ghi log/SNMP, tăng bộ đếm | Tắt cổng (err-disabled) |
|---|---|---|---|
| `protect` | ✔ | ✘ | ✘ |
| `restrict` | ✔ | ✔ | ✘ |
| `shutdown` (mặc định) | ✔ | ✔ | ✔ |
""", [
        mcq('l1', 'VD', 'Bảng MAC: `aa:01 → Gi0/1 (VLAN 10)`, `aa:02 → Gi0/2 (VLAN 10)`, `aa:03 → Gi0/3 (VLAN 20)`. Gi0/4 thuộc VLAN 10, Gi0/5 thuộc VLAN 20. Máy ở Gi0/1 gửi frame unicast tới `aa:09` (chưa có trong bảng). Switch xử lý thế nào?',
            ['Flood ra Gi0/2 và Gi0/4 – các cổng VLAN 10 trừ cổng vào – và học aa:01 ở Gi0/1',
             'Flood ra mọi cổng Gi0/2 → Gi0/5 vì MAC đích chưa có trong bảng của switch',
             'Bỏ frame vì switch chỉ chuyển frame tới những MAC đã có trong bảng MAC',
             'Gửi ARP request hỏi aa:09 nằm ở cổng nào rồi chuyển frame ra đúng cổng đó'],
            '''Unknown unicast ⇒ flood, nhưng **chỉ trong VLAN của frame** (VLAN 10), trừ cổng vào ⇒ Gi0/2, Gi0/4. Đồng thời switch vẫn học MAC nguồn.
**Vì sao các phương án khác sai:** flood sang VLAN 20 là phá vỡ ranh giới VLAN; switch không bỏ unknown unicast; switch L2 không dùng ARP (ARP là việc của máy tính để tìm MAC từ IP).''',
            ['Flood có vượt qua ranh giới VLAN không?']),
        mcq('l2', 'VDC', 'Sau khi một sinh viên chạy `macof` trên cổng Gi0/7, máy Wireshark của sinh viên đó bắt được traffic của các máy khác trong lab. Cấu hình nào ngăn được **và** vẫn để cổng hoạt động cho máy hợp lệ?',
            ['port-security maximum 1–2 với violation restrict: frame từ MAC lạ bị bỏ và ghi log',
             'Bật DHCP snooping trên VLAN lab, đặt cổng Gi0/7 là cổng untrusted để chặn macof',
             'Giảm mac aging-time xuống 10 giây để bảng MAC tự xóa nhanh hơn tốc độ của macof',
             'Bật BPDU Guard trên Gi0/7 để cổng tự tắt khi phát hiện lượng frame bất thường'],
            '''Gốc của tấn công là **quá nhiều MAC nguồn** trên một cổng ⇒ giới hạn số MAC (port security). `restrict` bỏ frame vi phạm, có log, nhưng **không** tắt cổng (đề yêu cầu cổng vẫn hoạt động; `shutdown` sẽ làm cổng err-disabled).
**Vì sao các phương án khác sai:** DHCP snooping chỉ kiểm soát bản tin DHCP; aging ngắn không theo kịp tốc độ hàng trăm nghìn MAC/giây của macof; BPDU Guard chỉ phản ứng với **BPDU**.''',
            ['Tấn công khai thác giới hạn nào của switch?']),
    ]),
    L('ARP, DHCP snooping và Dynamic ARP Inspection', r"""
### ARP hoạt động thế nào
- **ARP request** (broadcast): *"Who has 192.168.1.1? Tell 192.168.1.10"*.
- **ARP reply** (unicast): *"192.168.1.1 is at 00:1a:2b:…"* ⇒ người hỏi lưu vào **ARP cache** (Linux: `ip neigh`).
- **Gratuitous ARP:** một máy tự quảng bá ánh xạ IP↔MAC của chính nó mà không ai hỏi (dùng khi failover, hoặc để phát hiện IP trùng).
- ARP **không có xác thực**: máy nhận chấp nhận reply kể cả khi nó chưa hỏi ⇒ **ARP spoofing/poisoning**. Kẻ tấn công liên tục gửi "gateway IP is at **MAC của tôi**" cho nạn nhân, và "nạn nhân IP is at MAC của tôi" cho gateway ⇒ **MITM hai chiều** (bật IP forwarding để nạn nhân không mất mạng).
- ARP chỉ có tác dụng **trong một broadcast domain**. Muốn tới đích ở mạng khác, máy ARP **gateway**.

### DHCP snooping ⇒ nền tảng cho DAI
- Switch chia cổng thành **trusted** (đi về DHCP server hợp lệ, uplink) và **untrusted** (cổng người dùng). Trên cổng untrusted, bản tin của *server* (Offer/Ack) bị **chặn** ⇒ chống **rogue DHCP**. Có thể giới hạn tốc độ bản tin DHCP ⇒ chống **DHCP starvation**.
- Switch ghi lại **binding table**: `MAC – IP – VLAN – cổng – thời hạn lease` từ các giao dịch DHCP hợp lệ.

### Dynamic ARP Inspection (DAI)
Trên cổng untrusted, DAI kiểm tra mỗi gói ARP: cặp (IP nguồn, MAC nguồn) có **khớp binding table** không? Không khớp ⇒ drop và ghi log. Vì vậy:
- DAI **cần DHCP snooping** để có binding table.
- Máy đặt **IP tĩnh** không có binding ⇒ ARP của nó bị DAI drop. Cần thêm **ARP ACL** hoặc **static binding** cho máy đó.
- **IP Source Guard** dùng cùng binding table nhưng lọc **gói IP** (chống giả mạo IP nguồn trong LAN).
""", [
        mcq('l3', 'VD', 'PC `192.168.1.10/24` (gateway `192.168.1.1`) vừa khởi động, ARP cache trống, rồi `ping 8.8.8.8`. Gói ARP request **đầu tiên** PC gửi đi hỏi địa chỉ nào?',
            ['Hỏi MAC của 192.168.1.1 – vì 8.8.8.8 khác mạng nên frame phải gửi tới gateway',
             'Hỏi MAC của 8.8.8.8 – vì đó là địa chỉ đích mà PC đang muốn gửi gói ICMP tới',
             'Hỏi MAC của DNS server – vì PC phải phân giải 8.8.8.8 trước khi gửi ping đi',
             'Không gửi ARP – vì gói đi ra Internet nên dùng MAC broadcast ff:ff:ff:ff:ff:ff'],
            'Áp dụng bước 1 của bài trước: khác mạng ⇒ frame gửi tới **gateway** ⇒ ARP hỏi 192.168.1.1. 8.8.8.8 là IP, không cần DNS. Unicast IP không bao giờ đi bằng MAC broadcast.',
            []),
        mcq('l4', 'VDC', 'Vừa bật **DHCP snooping + DAI** trên VLAN server, một máy chủ đặt **IP tĩnh** `10.10.0.50` lập tức mất kết nối, còn các máy nhận IP qua DHCP vẫn bình thường. Nguyên nhân và cách khắc phục đúng?',
            ['Máy IP tĩnh không có mục trong binding table nên ARP bị DAI drop; thêm ARP ACL/static binding',
             'DHCP snooping chặn máy IP tĩnh vì máy này không gửi DHCP Discover; chuyển máy sang DHCP',
             'DAI làm cổng err-disabled vì máy chủ gửi quá nhiều ARP; tăng rate-limit ARP trên cổng đó',
             'IP 10.10.0.50 nằm trong pool DHCP nên bị xung đột; đổi sang một IP nằm ngoài dải cấp phát'],
            '''DAI so ARP với **binding table**, mà binding table chỉ được tạo từ các giao dịch DHCP ⇒ máy IP tĩnh "không tồn tại" với DAI ⇒ ARP của nó bị drop ⇒ không ai học được MAC của nó.
Cách khắc phục đúng: `ip arp inspection filter` với ARP ACL, hoặc `ip source binding … ` (static binding); hoặc đặt cổng trusted nếu đó là cổng hạ tầng tin cậy.
**Vì sao các phương án khác sai:** DHCP snooping không chặn traffic IP thường; không có dấu hiệu nào về err-disabled hay rate-limit; xung đột IP thì đã hỏng từ trước khi bật DAI.''',
            ['DAI kiểm tra ARP dựa vào dữ liệu nào?', 'Dữ liệu đó được tạo ra từ đâu?']),
    ]),
    L('VLAN, trunk 802.1Q và VLAN hopping', r"""
### VLAN
- Mỗi VLAN là một **broadcast domain** riêng. Hai máy khác VLAN muốn nói chuyện phải đi qua thiết bị **L3**: router-on-a-stick (sub-interface trên router) hoặc **SVI** trên L3 switch. Đây là nơi đặt ACL để phân tách mạng.
- **Cổng access:** thuộc một VLAN, frame đi qua **không tag**.
- **Cổng trunk:** mang nhiều VLAN, frame được gắn **tag 802.1Q** dài 4 byte:
  - TPID `0x8100`;
  - PCP 3 bit (độ ưu tiên QoS);
  - DEI 1 bit;
  - **VID 12 bit** ⇒ VLAN 1–4094 dùng được (0 và 4095 dành riêng).
- **Native VLAN:** VLAN mà frame của nó đi **không tag** trên trunk (mặc định là VLAN 1). Hai đầu trunk phải cấu hình **cùng** native VLAN.

### Hai kiểu VLAN hopping
1. **Switch spoofing:** máy tấn công giả làm switch, dùng **DTP** để đàm phán thành trunk ⇒ nhận được traffic mọi VLAN.
   Phòng: đặt cổng người dùng `switchport mode access` và `switchport nonegotiate`.
2. **Double tagging:** máy tấn công nằm trong **native VLAN** của trunk, gửi frame có **2 tag**: ngoài = native VLAN, trong = VLAN nạn nhân. Switch 1 bóc tag ngoài (vì native VLAN đi không tag) rồi chuyển frame qua trunk, lúc này frame còn tag trong ⇒ switch 2 đưa frame vào VLAN nạn nhân.
   - Chỉ đi được **một chiều**, vì phản hồi không quay lại được.
   - Phòng: native VLAN là một VLAN **không dùng cho máy nào**, hoặc `vlan dot1q tag native`; không bao giờ để cổng người dùng thuộc native VLAN.
""", [
        inp('l5', 'VD', 'Trường VID của 802.1Q dài 12 bit. Số VLAN **có thể gán cho cổng** (dùng được) tối đa là bao nhiêu?',
            num(4094), '4094 (VLAN 1–4094)', '2¹² = 4096 giá trị, trừ VLAN 0 (frame chỉ mang priority) và 4095 (dành riêng) ⇒ **4094**.', [], placeholder='số VLAN'),
        multi('l6', 'VDC', 'Double-tagging thành công khi **những điều kiện nào** đồng thời đúng? (chọn tất cả)',
              ['Cổng của kẻ tấn công thuộc đúng native VLAN của trunk',
               'Trunk giữa hai switch không tag native VLAN',
               'Có ít nhất 2 switch nối với nhau bằng trunk'],
              ['Kẻ tấn công cần nhận được phản hồi từ nạn nhân',
               'Cổng của kẻ tấn công phải đàm phán được DTP'],
              '''Cơ chế: switch 1 bóc tag **native** (điều kiện 1 và 2), frame qua trunk tới switch 2 (điều kiện 3), rồi switch 2 đọc tag trong.
- Phản hồi **không** quay về được ⇒ đây là tấn công một chiều, kẻ tấn công không cần (và không thể) nhận phản hồi.
- DTP thuộc kiểu tấn công **khác** (switch spoofing).''',
              ['Vẽ đường đi của frame 2 tag qua 2 switch.']),
    ]),
    L('Spanning Tree Protocol (STP) và bảo vệ STP', r"""
### Vì sao cần STP?
Header Ethernet **không có TTL**. Nếu có vòng lặp L2, broadcast sẽ quay vòng mãi:
- **broadcast storm** làm CPU và băng thông lên 100 %;
- bảng MAC "nhảy" liên tục (*MAC flapping*);
- frame bị nhân bản.

STP (802.1D) và RSTP (802.1w, hội tụ nhanh) chặn bớt một số cổng để topo trở thành **cây** không có vòng lặp.

### Thuật toán (thi rất hay hỏi)
1. **Bầu root bridge:** switch có **Bridge ID nhỏ nhất** thắng. Bridge ID = **priority** (mặc định 32768, cộng thêm VLAN ID nếu dùng extended system ID) + **MAC**. So **priority trước**, chỉ khi priority bằng nhau mới so MAC.
2. **Mỗi switch không phải root** chọn một **root port**: cổng có tổng **path cost** tới root nhỏ nhất. Cost theo chuẩn ngắn: 10 Mbps = 100, 100 Mbps = 19, 1 Gbps = 4, 10 Gbps = 2.
3. **Mỗi đoạn mạng** có một **designated port**: cổng phía gần root hơn. Mọi cổng còn lại chuyển sang **blocking** (RSTP gọi là *alternate/backup*).

### Tấn công và bảo vệ
- Kẻ tấn công cắm thiết bị gửi **BPDU có priority 0** ⇒ trở thành root ⇒ traffic giữa các switch đi qua máy nó (MITM), hoặc topo bị tính lại liên tục (DoS).
- **PortFast + BPDU Guard** trên cổng access: nhận BPDU ⇒ cổng chuyển err-disabled.
- **Root Guard** trên các designated port hướng xuống lớp access: nhận BPDU tốt hơn ⇒ cổng vào trạng thái *root-inconsistent* (không cho thiết bị phía dưới làm root).
- Chủ động đặt priority thấp cho **core switch** (`spanning-tree vlan 10 root primary`).
""", [
        inp('l7', 'VD', 'SW1: priority 32778, MAC `0011.0000.0001`. SW2: priority 32778, MAC `0011.0000.0aaa`. SW3: priority **24586**, MAC `00ff.ffff.ffff`. Switch nào là **root bridge**?',
            R(r'^\s*(sw\s*3|3)\s*$'), 'SW3',
            'So **priority trước**: 24586 < 32778 ⇒ SW3 thắng, dù MAC của nó lớn nhất. Bẫy: nhìn MAC trước rồi chọn SW1. (32778 = 32768 + VLAN 10; 24586 = 24576 + VLAN 10.)',
            ['Bridge ID = priority + MAC. So phần nào trước?'], placeholder='SW?'),
        mcq('l8', 'VDC', 'Một nhân viên cắm switch mini mang từ nhà vào cổng Gi0/12, sau đó toàn bộ tầng 3 bị gián đoạn vài chục giây và đường đi của traffic thay đổi. Biện pháp nào **ngăn đúng** sự cố này trên cổng access?',
            ['PortFast + BPDU Guard trên cổng access: nhận BPDU thì cổng chuyển err-disabled ngay',
             'Port security maximum 1 trên Gi0/12 để switch lạ không học được nhiều địa chỉ MAC',
             'Đặt priority 61440 cho mọi switch access để switch lạ không thể trở thành root bridge',
             'Tắt STP trên VLAN người dùng để tránh việc topo bị tính toán lại khi có thiết bị mới'],
            '''Switch lạ gửi BPDU ⇒ STP tính lại (hoặc nó thành root nếu priority thấp) ⇒ gián đoạn. Cổng access **không bao giờ** được phép nhận BPDU ⇒ **BPDU Guard** là đúng chỗ.
**Vì sao các phương án khác sai:** port security không xử lý BPDU; tăng priority cho switch của mình không ngăn được switch lạ có priority thấp hơn; tắt STP thì một vòng lặp sẽ gây broadcast storm.''',
            ['Thứ gì từ switch lạ làm STP tính lại?']),
    ]),
], summary=r"""
- Switch: **học MAC nguồn**, chuyển theo **MAC đích**, flood unknown/broadcast **trong VLAN**.
- ARP không có xác thực ⇒ spoofing. DHCP snooping (trusted/untrusted, binding table) là nền tảng cho **DAI** và **IP Source Guard**.
- VLAN hopping: switch spoofing (DTP) / double tagging (native VLAN, một chiều).
- STP: so **priority rồi mới tới MAC**; BPDU Guard cho cổng access, Root Guard cho cổng hướng xuống.
""")

# ======================================================================
C1_IP = M('c1-ip', 1, 'p1', '🔢', 'Địa chỉ IPv4: chia subnet, VLSM, gộp route, wildcard mask', 40,
          ['Tính nhanh network/broadcast/dải host của bất kỳ địa chỉ nào',
           'Chia VLSM theo yêu cầu số host, gộp route (summarization) đúng và không thừa',
           'Viết wildcard mask cho ACL/OSPF; nhận biết các dải địa chỉ đặc biệt (quan trọng khi lọc SSRF/bogon)'],
          [], [
    L('Subnet mask và phương pháp "block size"', r"""
### Cơ sở
- Địa chỉ IPv4 dài 32 bit, gồm phần **network** (n bit đầu, viết `/n`) và phần **host** (h = 32 − n bit).
- **Network** = IP AND mask. **Broadcast** = network với mọi bit host bằng 1.
- Số host dùng được = 2^h − 2. Riêng `/31` dùng cho link point-to-point (2 địa chỉ, RFC 3021), `/32` là một host đơn lẻ.

### Cách tính nhanh bằng block size
1. Tìm **octet "thú vị"**: octet mà mask không phải 255 và không phải 0.
2. **Block size** = 256 − giá trị mask ở octet đó.
3. Network = bội số lớn nhất của block size mà **≤** giá trị octet của IP.
4. Broadcast = network + block − 1 (ở octet đó); các octet phía sau bằng 255.

| Prefix | Mask | Block | Host dùng được |
|---|---|---|---|
| /24 | 255.255.255.0 | 256 (octet 4) | 254 |
| /25 | .128 | 128 | 126 |
| /26 | .192 | 64 | 62 |
| /27 | .224 | 32 | 30 |
| /28 | .240 | 16 | 14 |
| /29 | .248 | 8 | 6 |
| /30 | .252 | 4 | 2 |
| /21 | 255.255.**248**.0 | 8 (octet 3) | 2046 |
| /20 | 255.255.**240**.0 | 16 (octet 3) | 4094 |

### Dải đặc biệt – người làm bảo mật phải thuộc
| Dải | Ý nghĩa | Liên quan bảo mật |
|---|---|---|
| 10/8, 172.16/12, 192.168/16 | Private (RFC 1918) | Lọc **bogon** ở biên; mục tiêu SSRF |
| 100.64.0.0/10 | CGNAT (shared) | Không route trên Internet |
| 127.0.0.0/8 | Loopback | SSRF tới dịch vụ local |
| **169.254.0.0/16** | Link-local | **169.254.169.254 = metadata cloud** (lộ khóa IAM qua SSRF) |
| 224.0.0.0/4 | Multicast | |
| 0.0.0.0/8, 240.0.0.0/4 | Dành riêng | Nguồn giả mạo trong flood |
""", [
        inp('i1', 'VD', 'Địa chỉ **broadcast** của mạng chứa `10.20.37.200/21` là gì?', E('10.20.39.255'), '10.20.39.255 (network 10.20.32.0)',
            '/21 ⇒ octet thứ 3 là octet thú vị, mask 248 ⇒ block 8. Bội số của 8 ≤ 37 là **32** ⇒ network 10.20.32.0. Broadcast: 32 + 8 − 1 = 39 ở octet 3 và 255 ở octet 4 ⇒ **10.20.39.255**.',
            ['Mask /21 ở octet nào khác 255 và 0?', 'Block = 256 − 248.'], placeholder='a.b.c.d'),
        inp('i2', 'VD', 'Một subnet `/27` có bao nhiêu địa chỉ host dùng được?', num(30), '30', 'h = 32 − 27 = 5 ⇒ 2⁵ − 2 = **30**.', [], placeholder='số host'),
        mcq('i3', 'VD', 'Hai máy `192.168.10.62/26` và `192.168.10.66/26` cắm cùng một switch, cùng VLAN, **không có router**. Chúng có ping được nhau không?',
            ['Không – .62 thuộc mạng .0/26 còn .66 thuộc mạng .64/26, mỗi máy coi máy kia ở mạng khác',
             'Có – cùng switch và cùng VLAN thì mọi máy luôn liên lạc được trực tiếp với nhau',
             'Có – hai địa chỉ chỉ cách nhau 4 nên chắc chắn nằm trong cùng một subnet /26',
             'Không – .62 là địa chỉ broadcast của mạng .0/26 nên không thể gán cho một máy'],
            '''Block /26 = 64 ⇒ các mạng: .0–.63, .64–.127. Vậy .62 thuộc mạng **.0**, còn .66 thuộc mạng **.64** ⇒ mỗi máy gửi gói tới **gateway** (không có) ⇒ thất bại, dù hai máy cùng L2.
Bẫy cuối: broadcast của .0/26 là **.63**, không phải .62.''',
            ['Liệt kê các mạng /26 trong 192.168.10.0/24.']),
        mcq('i4', 'VDC', 'Bộ lọc SSRF chặn đích thuộc 10/8, 172.16/12, 192.168/16 và 127/8. Địa chỉ nào **vẫn nguy hiểm nhất** trên máy chủ chạy trên cloud?',
            ['169.254.169.254 – link-local, là dịch vụ metadata có thể trả về khóa truy cập IAM',
             '100.64.10.1 – thuộc dải CGNAT, kẻ tấn công dùng để chiếm router của nhà mạng',
             '224.0.0.5 – địa chỉ multicast OSPF, có thể làm sập toàn bộ hạ tầng định tuyến',
             '8.8.8.8 – DNS công cộng, kẻ tấn công dùng để rò rỉ dữ liệu qua truy vấn DNS'],
            '''169.254.0.0/16 không có trong danh sách chặn, và `http://169.254.169.254/latest/meta-data/iam/…` trả về **credential tạm thời** của máy chủ. Đây là con đường SSRF kinh điển (vụ Capital One 2019).
Cách phòng: chặn cả link-local và các dải đặc biệt khác, **resolve rồi kiểm tra IP** (`ipaddress.ip_address(x).is_private/is_link_local`), bật IMDSv2.''',
            ['Dải nào trong bảng "đặc biệt" chưa có trong bộ lọc?']),
    ], example=r"""
**Ví dụ: 172.16.45.130/26**
1. /26 ⇒ octet thú vị là octet 4, mask 192 ⇒ block = 256 − 192 = **64**.
2. Các mạng con trong octet 4: 0, 64, **128**, 192. Bội số lớn nhất ≤ 130 là **128**.
3. Network `172.16.45.128`, broadcast `172.16.45.191` (128 + 64 − 1), host dùng được `.129 – .190` (62 host).

**Ví dụ 2: 10.1.77.9/20**: octet 3, mask 240 ⇒ block 16. Bội số của 16 ≤ 77 là 64 ⇒ network `10.1.64.0`, broadcast `10.1.79.255`.
"""),
    L('VLSM và gộp route (summarization)', r"""
### VLSM – chia subnet theo nhu cầu
1. Sắp xếp các yêu cầu theo **số host giảm dần**.
2. Với mỗi yêu cầu, chọn prefix nhỏ nhất thỏa mãn 2^h − 2 ≥ số host.
3. Cấp phát **lần lượt từ đầu** khối địa chỉ. Cấp cho mạng lớn trước thì mọi subnet đều tự **căn biên** (network là bội số của block size của nó).
4. Link point-to-point dùng `/30` (hoặc `/31`).

### Summarization – gộp nhiều mạng thành một route
1. Viết các mạng ở dạng nhị phân, tại octet nơi chúng bắt đầu khác nhau.
2. Đếm số bit đầu **giống nhau** ⇒ đó là prefix của route gộp.
3. Kiểm tra: số mạng gộp phải là **lũy thừa của 2**, và mạng đầu tiên phải **căn biên**. Nếu không, route gộp sẽ **bao cả mạng không tồn tại**.

Gộp thừa thì router quảng bá cả những dải nó không có ⇒ traffic tới các dải đó bị hút vào, rồi bị drop hoặc tạo **routing loop**. Cách giảm thiểu: tạo route `Null0` cho dải gộp (Cisco làm tự động) để drop ngay tại chỗ thay vì để gói lặp vòng.
""", [
        inp('i5', 'VDC', 'Chia khối `172.20.8.0/23` bằng VLSM cho: LAN A 200 host, LAN B 120 host, LAN C **60 host**, LAN D 25 host, rồi 2 link P2P. Cấp phát theo đúng quy tắc (lớn trước, từ đầu khối). **Subnet của LAN C** là gì?',
            R(r'^\s*172\.20\.9\.128\s*/\s*26\s*$'), '172.20.9.128/26',
            '''1. A 200 host ⇒ /24 (254) ⇒ **172.20.8.0/24**.
2. B 120 host ⇒ /25 (126) ⇒ **172.20.9.0/25** (.0–.127).
3. C 60 host ⇒ /26 (62) ⇒ **172.20.9.128/26** (.128–.191).
4. D 25 host ⇒ /27 ⇒ 172.20.9.192/27. Hai link P2P ⇒ 172.20.9.224/30 và 172.20.9.228/30.
Bẫy: chọn /27 cho 60 host (chỉ được 30), hoặc cấp C trước B khiến các block không căn biên.''',
            ['Sắp xếp theo số host giảm dần trước.', '60 host cần ít nhất bao nhiêu bit host?'], placeholder='a.b.c.d/n'),
        inp('i6', 'VDC', 'Gộp các mạng `172.16.8.0/24` đến `172.16.15.0/24` thành **một** route chính xác nhất.', R(r'^\s*172\.16\.8\.0\s*/\s*21\s*$'), '172.16.8.0/21',
            '''Octet 3: 8 = 0000**1**000 … 15 = 0000**1**111 ⇒ 5 bit đầu giống nhau ⇒ prefix = 16 + 5 = **/21**. Kiểm tra: 8 mạng (= 2³) và 8 là bội số của 8 ⇒ căn biên ⇒ gộp vừa khít, không thừa.''',
            ['Viết 8 và 15 ở dạng nhị phân.'], placeholder='a.b.c.d/n'),
        mcq('i7', 'VDC', 'R1 có các mạng 10.1.0.0/24, 10.1.1.0/24, 10.1.2.0/24 và quảng bá route gộp **10.1.0.0/22** tới core. Có người ping `10.1.3.5`. Điều gì xảy ra và cách giảm thiểu?',
            ['Gói tới R1 vì /22 bao cả 10.1.3.0; nên có route Null0 cho /22 để drop tại chỗ, tránh lặp vòng',
             'Gói bị drop ngay tại core vì 10.1.3.0/24 không có trong bảng định tuyến của router core',
             'R1 tự tạo ra mạng 10.1.3.0/24 và trả lời ping thay cho máy không tồn tại trong mạng',
             'Không vấn đề gì vì router luôn chọn longest prefix, nên 10.1.3.5 không khớp với /22'],
            '''/22 = 10.1.0.0–10.1.3.255 ⇒ core gửi 10.1.3.5 về **R1**. R1 không có 10.1.3.0/24: nếu R1 có default route trỏ ngược về core ⇒ **routing loop** cho tới khi TTL = 0. Route `Null0` cho dải gộp (route kém cụ thể hơn các /24 thật) sẽ drop ngay.
**Vì sao các phương án khác sai:** longest prefix match vẫn **khớp** với /22 (khớp prefix kém cụ thể hơn vẫn là khớp); core có route /22 nên không drop.''',
            ['10.1.3.5 có nằm trong 10.1.0.0/22 không?', 'R1 làm gì với gói mà nó không có route cụ thể?']),
    ], example=r"""
**VLSM cho 192.168.50.0/24:** LAN1 100 host, LAN2 50 host, LAN3 20 host, 2 link P2P.

| Yêu cầu | Prefix (host dùng được) | Subnet | Dải host |
|---|---|---|---|
| LAN1 100 | /25 (126) | 192.168.50.0/25 | .1 – .126 |
| LAN2 50 | /26 (62) | 192.168.50.128/26 | .129 – .190 |
| LAN3 20 | /27 (30) | 192.168.50.192/27 | .193 – .222 |
| P2P 1 | /30 (2) | 192.168.50.224/30 | .225 – .226 |
| P2P 2 | /30 (2) | 192.168.50.228/30 | .229 – .230 |

**Gộp 10.1.0.0/24 … 10.1.3.0/24:** octet 3 = 000000**00**, …01, …10, …11 ⇒ 22 bit đầu giống nhau ⇒ `10.1.0.0/22`.
"""),
    L('Wildcard mask (ACL, OSPF) và sơ lược IPv6', r"""
### Wildcard mask
Wildcard mask là **đảo bit** của subnet mask: bit **0 = phải khớp**, bit **1 = bỏ qua**. Cách tính nhanh: lấy **255 trừ từng octet** của mask.

| Ý định | Cách viết |
|---|---|
| Mạng /24 | `192.168.1.0 0.0.0.255` |
| Mạng /20 | `172.16.0.0 0.0.15.255` |
| Một host | `host 10.1.1.5` = `10.1.1.5 0.0.0.0` |
| Mọi địa chỉ | `any` = `0.0.0.0 255.255.255.255` |
| Chỉ các host **lẻ** trong /24 | `192.168.1.1 0.0.0.254` (bit cuối phải là 1) |

Wildcard **không cần liên tục** như subnet mask – đó là điểm mạnh và cũng là nguồn gây lỗi.

### IPv6 – những điểm khác biệt cần biết
- 128 bit. LAN chuẩn là **/64**. **Không có broadcast** (dùng multicast).
- **NDP** (ICMPv6) thay cho ARP; Router Advertisement (RA) phục vụ SLAAC.
- **Link-local** `fe80::/10`. Unique local `fc00::/7` tương đương private.
- Rủi ro: **rogue RA** (giả làm router, tương tự rogue DHCP) ⇒ bật **RA Guard**. Nhiều máy chạy IPv6 **mặc định** nhưng firewall chỉ có rule IPv4 ⇒ có đường vòng qua IPv6.
""", [
        inp('i8', 'VD', 'Viết wildcard mask tương ứng prefix `/20`.', E('0.0.15.255'), '0.0.15.255', 'Mask /20 = 255.255.240.0 ⇒ đảo bit: 0.0.(255 − 240).255 = **0.0.15.255**.', [], placeholder='w.x.y.z'),
        mcq('i9', 'VDC', 'Server chỉ có rule iptables (IPv4) cho phép 22/443, policy DROP; card mạng có cả địa chỉ IPv6 toàn cầu. Từ Internet, dịch vụ Redis (6379, bind `::` và `0.0.0.0`) có bị truy cập được không?',
            ['Có – iptables chỉ lọc IPv4; cần rule tương đương bằng ip6tables/nftables inet cho IPv6',
             'Không – policy DROP của iptables áp dụng chung cho mọi giao thức IP kể cả IPv6',
             'Không – IPv6 trên Internet luôn đi qua NAT nên không thể truy cập vào cổng Redis',
             'Có – nhưng chỉ khi kẻ tấn công nằm cùng mạng LAN vì IPv6 chỉ dùng được link-local'],
            '`iptables` và `ip6tables` là **hai bộ rule riêng biệt**. Redis nghe trên `::` ⇒ lộ qua IPv6. Cách sửa: `ip6tables` với policy DROP, hoặc dùng nftables `table inet` (một bộ rule cho cả hai). IPv6 thường **không** có NAT – mỗi máy có địa chỉ toàn cầu.',
            ['iptables có lọc gói IPv6 không?']),
    ]),
], summary=r"""
- Block size = 256 − octet mask. Network là bội số của block. Broadcast = network + block − 1.
- VLSM: cấp mạng **lớn trước**, cấp từ đầu khối. Summarization: đếm bit giống nhau, kiểm tra lũy thừa của 2 và căn biên.
- Wildcard = 255 − mask (0 = phải khớp). IPv6 cần **rule firewall riêng**. 169.254.169.254 là mục tiêu SSRF số 1.
""")

# ======================================================================
C1_RT = M('c1-route', 1, 'p1', '🛣️', 'Định tuyến: bảng định tuyến, static, OSPF, BGP & điều hướng chống DDoS', 45,
          ['Dự đoán route được chọn (longest prefix → AD → metric), cấu hình floating static',
           'Giải thích OSPF neighbor/DR/cost, tìm lỗi không lên neighbor, bảo vệ OSPF',
           'Chọn RTBH / Flowspec / scrubbing đúng tình huống DDoS và giải thích cơ chế BGP phía sau'],
          ['c1-ip'], [
    L('Router chọn đường như thế nào', r"""
### Ba bước quyết định (theo đúng thứ tự)
1. **Longest prefix match:** trong các route **chứa** địa chỉ đích, chọn route có prefix **dài nhất** – luôn thắng, bất kể nguồn route.
2. **Administrative distance (AD):** khi **cùng prefix** nhưng học từ các nguồn khác nhau, nguồn có AD **nhỏ hơn** được đưa vào bảng định tuyến.
3. **Metric:** khi cùng prefix và cùng giao thức, metric nhỏ hơn thắng (bằng nhau ⇒ ECMP – chia tải).

| Nguồn route | AD (Cisco) |
|---|---|
| Connected | 0 |
| Static | 1 |
| eBGP | 20 |
| EIGRP | 90 |
| OSPF | 110 |
| RIP | 120 |
| iBGP | 200 |

### Ứng dụng
- **Default route** `0.0.0.0/0`: khớp mọi đích, nhưng prefix ngắn nhất ⇒ chỉ được dùng khi không còn route nào khác.
- **Floating static:** route tĩnh dự phòng, đặt **AD lớn hơn** route chính (ví dụ lớn hơn 110 nếu route chính học qua OSPF). Khi route chính mất, route tĩnh mới được cài vào bảng.
- **Định tuyến bất đối xứng** (đi đường này, về đường khác) làm **firewall stateful** drop gói: firewall chỉ thấy một chiều nên không có state cho chiều kia.
- **uRPF** (Unicast Reverse Path Forwarding) chống giả mạo IP nguồn:
  - **strict**: gói phải vào đúng interface mà router dùng để đi **tới** IP nguồn đó ⇒ sai khi đường bất đối xứng;
  - **loose**: chỉ cần IP nguồn **có route** trong bảng ⇒ dùng ở biên multihome.
""", [
        mcq('r1', 'VD', 'Router có: `10.0.0.0/8` (OSPF, cost 10), `10.1.0.0/16` (static, AD 1), `10.1.2.0/24` (OSPF, cost 50). Gói tới `10.1.2.7` đi theo route nào?',
            ['10.1.2.0/24 – longest prefix match xét trước; AD và metric chỉ so khi prefix bằng nhau',
             '10.1.0.0/16 – static có AD bằng 1 nhỏ nhất nên luôn được ưu tiên hơn route OSPF',
             '10.0.0.0/8 – cost 10 nhỏ hơn cost 50 nên đây là đường tốt nhất tới địa chỉ đích',
             'Chia tải trên cả ba route vì cả ba đều chứa địa chỉ đích 10.1.2.7 trong dải của mình'],
            'Bước 1 đã quyết định: /24 là prefix dài nhất chứa 10.1.2.7. AD chỉ so giữa các route **cùng** prefix; metric chỉ so **trong cùng giao thức**. Đây là lỗi tư duy phổ biến nhất khi đọc bảng định tuyến.', []),
        mcq('r2', 'VD', 'Đường chính tới `0.0.0.0/0` học qua **OSPF**. Bạn thêm route tĩnh dự phòng qua đường 4G. Lệnh nào đúng?',
            ['ip route 0.0.0.0 0.0.0.0 192.0.2.1 130  – AD 130 lớn hơn 110 nên chỉ cài khi OSPF mất',
             'ip route 0.0.0.0 0.0.0.0 192.0.2.1 1  – AD 1 để route dự phòng sẵn sàng ngay lập tức',
             'ip route 0.0.0.0 0.0.0.0 192.0.2.1 90  – AD 90 để dự phòng được ưu tiên ngang EIGRP',
             'ip route 0.0.0.0 0.0.0.0 192.0.2.1 110  – AD 110 để chia tải đều với route OSPF chính'],
            'Route dự phòng phải **thua** route chính khi cả hai cùng tồn tại ⇒ AD > 110. AD 1 hay 90 sẽ **thay thế** OSPF ngay lập tức (đẩy traffic sang 4G). AD bằng nhau giữa hai nguồn khác nhau **không** tạo ra chia tải.', []),
        mcq('r3', 'VDC', 'Công ty có 2 ISP và 2 firewall stateful độc lập (FW-A với ISP-A, FW-B với ISP-B). Sau khi đổi chính sách BGP, nhiều kết nối HTTPS vào web **bị reset ngẫu nhiên**. Log FW-B đầy "**TCP packet out of state: ACK without SYN**". Nguyên nhân?',
            ['Định tuyến bất đối xứng: SYN vào qua FW-A, gói trả lời ra qua FW-B nên FW-B không có state',
             'FW-B bị tấn công ACK flood từ Internet nên phải drop các gói ACK không hợp lệ',
             'Chứng chỉ TLS trên web hết hạn khiến trình duyệt gửi ACK sai rồi reset kết nối',
             'ISP-B lọc gói SYN theo Flowspec nên firewall chỉ còn nhìn thấy các gói ACK đi qua'],
            '''"ACK without SYN" tức là firewall thấy gói **giữa phiên** mà chưa từng thấy bắt tay ⇒ phiên đó bắt đầu ở **firewall kia**. Triệu chứng xuất hiện đúng sau khi đổi BGP ⇒ đường đi và đường về đã lệch nhau.
Cách sửa: đồng bộ state (cluster firewall), hoặc chỉnh BGP/route để đường đi và đường về đối xứng (ví dụ SNAT theo từng ISP).''',
            ['Firewall stateful cần thấy những gói nào để tạo state?']),
    ]),
    L('OSPF: neighbor, DR/BDR, cost và bảo vệ', r"""
### Cơ chế
- **Link-state:** mỗi router quảng bá **LSA** mô tả các link của mình. Tất cả router trong area có cùng **LSDB** (cơ sở dữ liệu link-state); mỗi router tự chạy **Dijkstra (SPF)** để tìm đường ngắn nhất.
- **Hello** (multicast `224.0.0.5`) mặc định mỗi **10 s**, dead interval **40 s** trên mạng broadcast.
- Trạng thái neighbor: Down → Init → **2-Way** → ExStart → Exchange → Loading → **Full**.
- Hai router chỉ lên neighbor khi khớp: **subnet và mask**, **area ID**, **hello/dead timer**, **authentication**, **stub flag**. Ngoài ra **MTU lệch** làm neighbor kẹt ở ExStart/Exchange.
- **Router-ID phải khác nhau** – trùng router-ID mới gây lỗi.
- Trên mạng đa truy cập, có bầu **DR/BDR** (priority cao nhất, rồi router-ID cao nhất; priority 0 thì không bao giờ làm DR). DROther chỉ lên **Full** với DR/BDR; giữa các DROther với nhau dừng ở **2-Way** – đó là trạng thái **bình thường**.
- **Cost** = reference bandwidth / bandwidth của interface. Mặc định reference là 100 Mbps ⇒ mọi link từ 100M trở lên đều có cost 1. Vì vậy cần `auto-cost reference-bandwidth 100000` (100 Gbps).
- Mạng chia **area** (area 0 là backbone); ABR là router nối các area.

### Bảo mật OSPF
- **Rogue router:** máy trong LAN người dùng chạy FRR/Quagga, phát Hello ⇒ lên neighbor ⇒ chèn route (ví dụ quảng bá default route để hút traffic).
- Phòng thủ:
  - `passive-interface` trên mọi interface hướng về người dùng (vẫn quảng bá mạng đó, nhưng không gửi và không nhận Hello);
  - **authentication** (MD5, tốt hơn là HMAC-SHA);
  - ACL chặn protocol 89 từ cổng người dùng.
""", [
        inp('r4', 'VD', 'OSPF với `reference-bandwidth 100000` (Mbps). Đường A: 1 link 10G rồi 1 link 1G. Đường B: 3 link 10G nối tiếp. **Cost của đường được chọn** là bao nhiêu?',
            num(30), '30 (đường B)', 'Cost 10G = 100000/10000 = 10; cost 1G = 100000/1000 = 100. Đường A = 10 + 100 = 110. Đường B = 3 × 10 = **30** ⇒ chọn B dù đi qua nhiều hop hơn (OSPF không đếm số hop).',
            ['Tính cost từng link = ref / bandwidth (cùng đơn vị Mbps).']),
        mcq('r5', 'VDC', 'Hai router OSPF nối trực tiếp nhưng **không lên neighbor** (kẹt ở Init/ExStart). Nguyên nhân nào dưới đây **không** gây ra hiện tượng này?',
            ['Hai router có router-id khác nhau và quảng bá các mạng LAN khác nhau',
             'Hello/Dead interval cấu hình khác nhau giữa hai đầu của cùng một đường link',
             'Hai interface nằm khác area hoặc khác subnet trên cùng một đường kết nối',
             'MTU hai đầu lệch nhau khiến quá trình trao đổi DBD bị kẹt ở trạng thái ExStart'],
            'Câu hỏi phủ định – hãy tìm phương án mô tả trạng thái **bình thường**. Router-ID **bắt buộc** khác nhau; quảng bá mạng khác nhau là chuyện đương nhiên. Ba phương án còn lại là các điều kiện neighbor đã học.', ['Đọc kỹ chữ "không".']),
        mcq('r6', 'VDC', 'Một máy trong VLAN sinh viên chạy FRR, lên neighbor OSPF với router phân phối và quảng bá `0.0.0.0/0` ⇒ Internet của cả tòa nhà đi qua máy đó. Biện pháp **đúng gốc** là gì?',
            ['passive-interface trên SVI của VLAN sinh viên và bật OSPF authentication trên các link hạ tầng',
             'Giảm hello interval xuống 1 giây để router hợp lệ luôn hội tụ nhanh hơn router giả mạo',
             'Đặt OSPF priority 0 trên SVI VLAN sinh viên để máy giả mạo không thể trở thành DR',
             'Bật port security trên VLAN sinh viên để giới hạn số MAC trên mỗi cổng truy cập'],
            '''Gốc vấn đề: router **gửi và nhận Hello** trên một mạng không có router hợp lệ nào. `passive-interface` tắt việc đó mà vẫn quảng bá mạng VLAN; authentication bảo vệ các link hạ tầng.
**Vì sao các phương án khác sai:** priority 0 chỉ ngăn router của **mình** làm DR, máy giả mạo vẫn lên neighbor; hello nhanh không ngăn chèn route; port security không liên quan đến OSPF.''',
            []),
    ]),
    L('BGP và các kỹ thuật điều hướng chống DDoS', r"""
### BGP trong một trang
- BGP là giao thức **path-vector** giữa các **AS** (Autonomous System). **eBGP** chạy giữa các AS, **iBGP** chạy trong cùng một AS, qua **TCP 179**.
- Mỗi route mang **thuộc tính** (attribute). Thứ tự chọn đường trên Cisco, rút gọn: **Weight** (cao) → **Local Preference** (cao) → route do chính router tạo ra → **AS_PATH ngắn** → Origin → **MED** (thấp) → eBGP hơn iBGP → IGP metric tới next hop…
- Điều khiển traffic **đi ra**: dùng Local Pref. Điều khiển traffic **đi vào**: dùng AS-path prepend, MED, hoặc quảng bá **prefix cụ thể hơn** (longest prefix match vẫn thắng trên toàn Internet).
- Prefix IPv4 dài nhất được chấp nhận rộng rãi trên Internet là **/24**; prefix dài hơn thường bị lọc.
- Rủi ro: **route hijack** (AS khác quảng bá prefix của bạn) ⇒ phòng bằng **RPKI/ROV** và prefix filter với khách hàng.

### Ba công cụ của đội chống DDoS
| Kỹ thuật | Cơ chế | Ưu điểm | Đánh đổi |
|---|---|---|---|
| **RTBH** (Remotely Triggered Black Hole) | Quảng bá **/32 của nạn nhân** kèm community BLACKHOLE (`65535:666`, RFC 7999) ⇒ upstream drop **mọi** traffic tới IP đó | Nhanh, rẻ, cứu được phần còn lại của mạng | **Hoàn tất cuộc tấn công** – nạn nhân mất kết nối hoàn toàn |
| **BGP Flowspec** (RFC 8955) | Đẩy **rule lọc** qua BGP: khớp prefix đích/nguồn, protocol, port, độ dài gói, cờ TCP… ⇒ hành động discard / rate-limit / redirect | Lọc **có chọn lọc** ở upstream (ví dụ chỉ UDP sport 123) | Cần upstream hỗ trợ; một rule sai có thể ảnh hưởng diện rộng |
| **Scrubbing (diversion)** | Trung tâm scrubbing quảng bá prefix **cụ thể hơn** (thường là /24) ⇒ traffic bị hút về đó, được lọc sạch, rồi trả về qua **GRE** hoặc kênh riêng | Giữ dịch vụ hoạt động, lọc được cả L7 | Thêm độ trễ; MTU của GRE ⇒ cần clamp MSS |
""", [
        mcq('r7', 'VD', 'Máy chủ `203.0.113.10` bị **NTP amplification** 40 Gbps; uplink 10 Gbps đã nghẽn. Website trên chính IP đó vẫn phải chạy. Công cụ nào phù hợp **nhất** để áp dụng ngay ở upstream?',
            ['Flowspec: discard UDP sport 123 tới 203.0.113.10/32, giữ nguyên TCP 80/443 tới máy chủ',
             'RTBH: quảng bá 203.0.113.10/32 kèm community 65535:666 để upstream drop toàn bộ traffic',
             'iptables trên máy chủ: DROP mọi gói UDP có cổng nguồn 123 trước khi tới ứng dụng web',
             'Tăng AS-path prepend cho prefix chứa máy chủ để traffic tấn công đi vòng sang ISP khác'],
            '''Yêu cầu có **hai vế**: chặn ở **upstream** (vì uplink đã nghẽn ⇒ lọc trên máy chủ là quá muộn) **và** giữ được dịch vụ web (⇒ RTBH bị loại vì drop tất cả). Flowspec lọc đúng chữ ký `UDP sport 123`.
Prepend chỉ dịch chuyển traffic sang ISP khác, không giảm khối lượng tấn công.''',
            ['Chặn ở đâu thì giải phóng được uplink?', 'Cách nào giữ được traffic web hợp lệ?']),
        mcq('r8', 'VDC', 'AS khách hàng quảng bá `45.117.80.0/22`. Máy bị tấn công là `45.117.81.10`. Để **chỉ** dải chứa máy này đi qua trung tâm scrubbing, nhà cung cấp scrubbing nên quảng bá prefix nào?',
            ['45.117.81.0/24 – cụ thể hơn /22 nên thắng trên Internet, và /24 vẫn được các AS chấp nhận',
             '45.117.81.10/32 – cụ thể nhất nên chắc chắn chỉ hút đúng traffic tới máy chủ bị tấn công',
             '45.117.80.0/22 – trùng prefix của khách hàng, kèm AS-path ngắn hơn để được ưu tiên chọn',
             '45.117.80.0/21 – dải rộng hơn để bao trọn cả prefix gốc và dải dự phòng của khách hàng'],
            '''Áp dụng **longest prefix match trên toàn Internet**: /24 cụ thể hơn /22 nên traffic tới 45.117.81.0/24 chọn đường qua scrubbing, bất kể AS-path.
**Vì sao các phương án khác sai:** /32 bị hầu hết các AS **lọc bỏ** (dài hơn /24); quảng bá cùng /22 thì việc chọn đường phụ thuộc AS-path/chính sách nên không chắc chắn; /21 kém cụ thể hơn nên **thua** /22 của khách hàng.
Thêm: traffic sạch được trả về qua GRE ⇒ nhớ **clamp MSS** (bài OSI).''',
            ['Prefix dài nhất mà Internet thường chấp nhận là bao nhiêu?']),
    ]),
], summary=r"""
- Thứ tự chọn route: **prefix dài nhất → AD → metric**. Floating static: AD > AD của route chính.
- OSPF: các điều kiện neighbor (subnet, area, timer, auth, MTU); cost = ref/bw; dùng `passive-interface` + auth để chống rogue router.
- DDoS: RTBH (drop tất cả), Flowspec (lọc chọn lọc ở upstream), scrubbing (/24 cụ thể hơn + GRE).
""")

# ======================================================================
C1_TP = M('c1-transport', 1, 'p1', '🔁', 'TCP, UDP, ICMP chi tiết: Seq/Ack, trạng thái, cửa sổ, traceroute', 40,
          ['Tính đúng Seq/Ack trong mọi tình huống (mất gói, dữ liệu nhiều segment)',
           'Đọc trạng thái socket (ss/netstat) để chẩn đoán lỗi ứng dụng và tấn công',
           'Tính thông lượng tối đa theo cửa sổ; hiểu ICMP để không chặn sai'],
          ['c1-osi'], [
    L('Port, socket và các cổng phải thuộc', r"""
- Một kết nối được định danh bằng **5-tuple**: (protocol, IP nguồn, port nguồn, IP đích, port đích). Phía client dùng **ephemeral port**: Linux 32768–60999, Windows 49152–65535.
- Cổng **listen** chỉ cho biết dịch vụ nghe ở đâu. Kiểm tra bằng `ss -tulpn` (t = TCP, u = UDP, l = listen, p = tiến trình, n = không phân giải tên).

| Port | Dịch vụ | Ghi chú bảo mật |
|---|---|---|
| 20/21 | FTP | Gửi credential cleartext |
| 22 | SSH | Đích brute-force số 1 |
| 23 | Telnet | Cleartext – tắt |
| 25 | SMTP | Open relay |
| 53 UDP/TCP | DNS | Amplification, tunneling. TCP dùng cho zone transfer và phản hồi lớn |
| 67/68 UDP | DHCP | Rogue DHCP |
| 80/443 | HTTP/HTTPS | 443/UDP = HTTP/3 (QUIC) |
| 123 UDP | NTP | Amplification (monlist) |
| 161/162 UDP | SNMP | v1/v2c dùng community cleartext |
| 389/636 | LDAP/LDAPS | CLDAP 389/UDP amplification |
| 445 | SMB | Lây lan worm (WannaCry) |
| 1900 UDP | SSDP | Amplification |
| 3306, 5432, 6379, 27017 | MySQL, PostgreSQL, Redis, MongoDB | Không bao giờ mở ra Internet |
| 3389 | RDP | Brute-force, ransomware |
| 11211 UDP | Memcached | Amplification lớn nhất |
""", [
        multi('t1', 'VD', 'Bạn rà soát firewall biên của một web server. Những cổng nào **không bao giờ** nên mở ra Internet? (chọn tất cả)',
              ['6379/TCP (Redis)', '11211/UDP (Memcached)', '23/TCP (Telnet)'],
              ['443/TCP (HTTPS)', '443/UDP (HTTP/3)'],
              'Redis/Memcached là dịch vụ **nội bộ**, mặc định không có xác thực (Memcached UDP còn là nguồn amplification); Telnet truyền cleartext. HTTP/3 chạy trên **UDP 443** – chặn cổng này thì trình duyệt tự quay về TCP, không gây lỗi, nhưng đó là cổng hợp lệ của web.', []),
    ]),
    L('Header TCP, bắt tay và số học Seq/Ack', r"""
### Các trường quan trọng
- **Seq**: số thứ tự của **byte dữ liệu đầu tiên** trong segment.
- **Ack**: số thứ tự byte **tiếp theo** mà bên gửi ACK mong nhận (ACK cộng dồn – *cumulative*).
- **Cờ**: SYN, ACK, FIN, RST, PSH, URG (cùng ECE, CWR).
- **Window**: dung lượng buffer nhận còn trống.
- **Options**: MSS, SACK, Window Scale, Timestamps – chỉ trao đổi trong gói **SYN**.

### Bốn quy tắc số học
1. **SYN** và **FIN** mỗi cái tiêu tốn **1** số thứ tự (dù không mang dữ liệu).
2. Segment mang N byte dữ liệu ⇒ segment kế tiếp có Seq = Seq + N.
3. ACK thuần (Len = 0) **không** làm tăng Seq.
4. Mất một đoạn ở giữa ⇒ bên nhận tiếp tục gửi Ack = **byte đầu tiên còn thiếu** (*duplicate ACK*), kể cả khi các đoạn phía sau đã tới (có thể kèm **SACK** báo những khối đã nhận được). Nhận 3 duplicate ACK ⇒ bên gửi **fast retransmit**.

### Trạng thái socket – công cụ chẩn đoán
| Trạng thái | Ý nghĩa | Nhiều bất thường ⇒ |
|---|---|---|
| LISTEN | Đang chờ kết nối | – |
| SYN_RECV | Đã nhận SYN, đã gửi SYN/ACK, chờ ACK | **SYN flood** (backlog đầy) |
| ESTABLISHED | Đang truyền dữ liệu | Có thể là kết nối thật, hoặc Slowloris giữ kết nối |
| CLOSE_WAIT | Phía **kia** đã đóng, ứng dụng **của mình chưa gọi `close()`** | **Bug ứng dụng** (rò rỉ socket/fd) |
| TIME_WAIT | Bên **chủ động đóng** chờ 2×MSL | Client/proxy hết ephemeral port |
| FIN_WAIT_2 | Đã gửi FIN, chờ FIN của bên kia | Phía kia treo |

Lệnh: `ss -s` (tổng hợp), `ss -tan state syn-recv | wc -l`, `ss -tanp state close-wait`.
""", [
        inp('t2', 'VD', 'Client gửi SYN với Seq = 7000; server trả SYN/ACK với Seq = 300. Ngay sau ACK, client gửi 100 byte dữ liệu. Gói dữ liệu đó có **Seq** bằng bao nhiêu?',
            num(7001), '7001', 'SYN tiêu tốn 1 ⇒ byte dữ liệu đầu tiên có Seq 7001. Gói ACK thuần trước đó cũng có Seq 7001 vì nó không mang dữ liệu (quy tắc 3). Gói kế tiếp sẽ có Seq 7101.', [], placeholder='Seq'),
        inp('t3', 'VDC', 'Sau bắt tay, byte dữ liệu đầu tiên của client có Seq = 1001. Client gửi 3 segment lần lượt 500 B, 500 B, 300 B. **Segment 2 bị mất**; server nhận được segment 1 và 3. Gói ACK server gửi ngay sau khi nhận segment 3 có **Ack** bằng bao nhiêu?',
            num(1501), '1501 (duplicate ACK, có thể kèm SACK 2001–2301)',
            '''- Segment 1: byte 1001–1500 ⇒ server ACK **1501**.
- Segment 2: byte 1501–2000 – **mất**.
- Segment 3: byte 2001–2300 tới **sai thứ tự** ⇒ ACK cộng dồn vẫn chỉ tới byte đầu tiên còn thiếu ⇒ **1501** (duplicate ACK), kèm SACK block 2001–2301 nếu SACK được bật.
Bẫy: trả lời 2301 (quên rằng ACK là cộng dồn) hoặc 2001.''',
            ['ACK cộng dồn báo điều gì?', 'Byte đầu tiên còn thiếu là byte nào?'], placeholder='Ack'),
        mcq('t4', 'VD', '`ss -s` trên web server Java cho thấy **4 800 socket CLOSE_WAIT** và con số tăng dần theo giờ, cho tới khi ứng dụng báo "Too many open files". Kết luận đúng?',
            ['Ứng dụng không đóng socket sau khi phía kia đã đóng – rò rỉ kết nối trong code',
             'Server đang bị SYN flood, các kết nối nửa mở chiếm hết bảng socket của kernel',
             'Client đóng kết nối quá nhanh nên kernel phải giữ TIME_WAIT trong 2 lần MSL',
             'Firewall phía trước drop gói FIN nên kernel không thể kết thúc được các kết nối'],
            'CLOSE_WAIT nghĩa là kernel đã nhận FIN của phía kia và **đang chờ ứng dụng gọi `close()`**. Con số tăng mãi ⇒ code quên đóng (connection pool, HTTP client không đóng response…). SYN flood biểu hiện ở **SYN_RECV**; TIME_WAIT nằm ở bên **chủ động đóng**.', []),
    ], example=r"""
**Một phiên HTTP ngắn (Seq/Ack tương đối, client ISN = 0, server ISN = 0):**

| # | Chiều | Cờ | Seq | Ack | Len | Giải thích |
|---|---|---|---|---|---|---|
| 1 | C→S | SYN | 0 | – | 0 | SYN tiêu tốn 1 |
| 2 | S→C | SYN,ACK | 0 | 1 | 0 | Ack = 0 + 1 |
| 3 | C→S | ACK | 1 | 1 | 0 | ACK thuần, không tăng Seq |
| 4 | C→S | PSH,ACK | 1 | 1 | 120 | request GET 120 byte |
| 5 | S→C | ACK | 1 | 121 | 0 | 1 + 120 |
| 6 | S→C | PSH,ACK | 1 | 121 | 900 | response |
| 7 | C→S | FIN,ACK | 121 | 901 | 0 | client chủ động đóng ⇒ sẽ vào TIME_WAIT |
| 8 | S→C | FIN,ACK | 901 | 122 | 0 | FIN tiêu tốn 1 ⇒ 121 + 1 |
| 9 | C→S | ACK | 122 | 902 | 0 | |
"""),
    L('Cửa sổ, kiểm soát luồng và kiểm soát tắc nghẽn', r"""
- **Flow control** (bảo vệ **bên nhận**): bên nhận quảng bá *receive window* (rwnd). Gặp **Zero Window** ⇒ bên nhận xử lý không kịp (ứng dụng chậm), **không phải** do mạng chậm.
  - Header chỉ có 16 bit cho window (tối đa 65 535 B). **Window Scale** (option trong SYN) nhân thêm 2^n.
- **Congestion control** (bảo vệ **mạng**): bên gửi tự giữ *congestion window* (cwnd).
  - **Slow start**: tăng gấp đôi mỗi RTT.
  - **Congestion avoidance**: tăng tuyến tính.
  - Gặp mất gói ⇒ giảm cwnd (3 duplicate ACK ⇒ fast retransmit; hết thời gian chờ RTO ⇒ quay lại slow start).
- Lượng dữ liệu đang "bay" trên đường ≤ min(rwnd, cwnd) ⇒ **thông lượng tối đa ≈ window / RTT**.
- Dấu hiệu trong Wireshark: `tcp.analysis.retransmission`, `tcp.analysis.duplicate_ack`, `tcp.analysis.zero_window`, `tcp.analysis.window_full`.
""", [
        inp('t5', 'VDC', 'Kết nối **không** bật window scaling (window 65 535 B), RTT giữa Hà Nội và Singapore là **100 ms**. Thông lượng TCP tối đa của **một** kết nối xấp xỉ bao nhiêu **Mbps**? (2 chữ số thập phân)',
            R(r'^\D*5[.,]2[0-9]?\D*$'), '≈ 5,24 Mbps',
            'Thông lượng ≈ window / RTT = 65 535 × 8 bit / 0,1 s ≈ **5,24 Mbps** – dù đường truyền là 1 Gbps. Đây là lý do cần Window Scale, hoặc tải song song nhiều luồng. Bẫy: quên nhân 8 (byte → bit).',
            ['Đổi byte sang bit.'], placeholder='Mbps'),
    ]),
    L('UDP và ICMP', r"""
### UDP
Header 8 byte, **không bắt tay**, không có trạng thái ⇒ dễ **giả mạo IP nguồn** ⇒ là nền tảng của các tấn công **reflection/amplification**. Cổng UDP đóng ⇒ máy đích trả về **ICMP type 3 code 3** (port unreachable). Đó là cách UDP scan phân biệt cổng đóng.

### Các loại ICMP phải thuộc
| Type/Code | Tên | Dùng cho |
|---|---|---|
| 0 / 8 | Echo reply / request | ping |
| 3/0, 3/1 | Net / Host unreachable | không có đường đi |
| **3/3** | **Port unreachable** | UDP đóng; traceroute trên Linux kết thúc bằng gói này |
| **3/4** | **Fragmentation needed** | PMTUD – **không được chặn** |
| 3/13 | Administratively prohibited | Firewall REJECT |
| 5 | Redirect | Có thể bị lợi dụng để MITM ⇒ tắt trên host |
| **11/0** | **Time exceeded** | traceroute |

### Traceroute
Gửi các gói với TTL = 1, 2, 3, …; router làm TTL về 0 sẽ gửi **ICMP 11** về nguồn ⇒ biết được từng hop.
- Linux mặc định dùng **UDP cổng 33434+**, Windows `tracert` dùng **ICMP echo**, `tcptraceroute`/`mtr -T` dùng TCP SYN – giúp vượt firewall chỉ mở cổng 443.
- `* * *` nghĩa là hop đó không trả lời (lọc hoặc rate-limit ICMP). Đó **không** nhất thiết là lỗi nếu các hop sau vẫn trả lời.
""", [
        mcq('t6', 'VD', '`traceroute` (Linux mặc định) tới web server: hop 1–5 có kết quả, từ hop 6 trở đi toàn `* * *` đến hết 30 hop. Trong khi đó `curl https://server` vẫn chạy bình thường. Giải thích hợp lý nhất?',
            ['Từ hop 6 có thiết bị chặn UDP cổng cao hoặc ICMP time-exceeded; TCP 443 vẫn được phép',
             'Server đã ngừng hoạt động từ hop 6, curl chạy được là nhờ trình duyệt lưu đệm trang',
             'Đường truyền từ hop 6 bị mất gói 100 %, curl chỉ tình cờ thành công nhờ cơ chế gửi lại',
             'Traceroute chỉ chạy được trong mạng LAN nên không thể đi xa hơn router của nhà mạng'],
            'traceroute Linux dùng **UDP 33434+** và phụ thuộc vào **ICMP** trả về. Firewall chỉ mở TCP 443 ⇒ traceroute "mù", nhưng dịch vụ vẫn chạy. Thử lại bằng `mtr -T -P 443` hoặc `tcptraceroute` để kiểm chứng. curl không dùng cache của trình duyệt.', []),
        mcq('t7', 'VDC', 'Đội vận hành muốn "chặn toàn bộ ICMP cho an toàn" ở firewall biên. Phương án **cân bằng** nhất?',
            ['Cho phép type 3 (đặc biệt là 3/4) và 11, cho echo request với rate-limit, chặn redirect và các type còn lại',
             'Chặn toàn bộ ICMP vì đây là giao thức chẩn đoán, không cần thiết cho mọi dịch vụ ứng dụng',
             'Cho phép toàn bộ ICMP vì ICMP không mang dữ liệu nên không thể bị lợi dụng để tấn công',
             'Chỉ cho phép echo reply đi vào để quản trị viên ping được ra ngoài, chặn tất cả các type khác'],
            '''- Chặn hết ⇒ PMTUD black hole (3/4), mất khả năng chẩn đoán (11, 3/3).
- Mở hết ⇒ ICMP flood, redirect, ICMP tunneling.
- Chỉ mở echo reply ⇒ vẫn làm hỏng PMTUD.
Cách đúng: allowlist theo **type** kèm **rate-limit** (`-m limit` / `hashlimit`).''',
            ['Gói ICMP nào bắt buộc phải có để TCP hoạt động tốt?']),
    ]),
], summary=r"""
- SYN/FIN tiêu tốn 1 số thứ tự; ACK là **cộng dồn** ⇒ mất gói ⇒ duplicate ACK.
- CLOSE_WAIT tăng dần = bug ứng dụng; SYN_RECV tăng vọt = SYN flood; TIME_WAIT nằm ở bên chủ động đóng.
- Thông lượng ≈ window / RTT. ICMP: phải giữ 3/4 và 11, dùng allowlist kèm rate-limit.
""")

# ======================================================================
C1_SV = M('c1-services', 1, 'p1', '🧩', 'Dịch vụ mạng: DHCP, DNS, NAT/PAT, HTTP & TLS cơ bản', 40,
          ['Giải thích DORA, các tấn công DHCP và cách phòng',
           'Mô tả quá trình phân giải DNS, đọc bản ghi, hiểu cache poisoning và DNS amplification',
           'Đọc bảng NAT, biết giới hạn truy vết sau NAT; nhận biết HTTP/2, HTTP/3, SNI, SSL inspection'],
          ['c1-transport'], [
    L('DHCP: DORA và tấn công DHCP', r"""
### DORA (UDP 67 server / 68 client)
| Bước | Bản tin | Gửi kiểu | Ghi chú |
|---|---|---|---|
| 1 | **D**iscover | Broadcast | Client chưa có IP (nguồn 0.0.0.0) |
| 2 | **O**ffer | Unicast hoặc broadcast | Server đề nghị IP, mask, gateway, DNS, lease |
| 3 | **R**equest | **Broadcast** | Để mọi server khác biết offer nào đã được chọn |
| 4 | **A**ck | Unicast hoặc broadcast | Xác nhận; client bắt đầu dùng IP |

- Khác subnet ⇒ cần **DHCP relay** (`ip helper-address`): router chuyển broadcast thành unicast tới server, ghi `giaddr` để server biết nên cấp IP thuộc pool nào.
- **Starvation:** gửi hàng nghìn Discover với MAC giả ⇒ cạn pool ⇒ máy mới không có IP (thường là bước dọn đường cho rogue DHCP).
- **Rogue DHCP:** máy tấn công trả Offer với **gateway/DNS là chính nó** ⇒ MITM, hoặc chuyển hướng sang trang phishing.
- Phòng thủ: **DHCP snooping** (chỉ cổng trusted được gửi Offer/Ack, giới hạn tốc độ bản tin DHCP trên cổng untrusted) cộng với port security.
""", [
        mcq('d1', 'VDC', 'Nhiều máy trong VLAN nhận được gateway `192.168.1.66` thay vì `192.168.1.1`, và truy cập ngân hàng bị cảnh báo chứng chỉ. Máy `.66` là laptop cắm ở cổng Gi0/14. Biện pháp **ngăn tái diễn** đúng nhất?',
            ['DHCP snooping: chỉ cổng uplink về DHCP server là trusted, Offer/Ack từ cổng untrusted bị drop',
             'Đặt lease time ngắn còn 5 phút để máy nhanh chóng nhận lại cấu hình đúng từ server thật',
             'Bật Dynamic ARP Inspection để chặn laptop .66 giả mạo địa chỉ IP của gateway thật',
             'Cấu hình port security maximum 1 cho Gi0/14 để laptop chỉ dùng được đúng một địa chỉ MAC'],
            '''Đây là **rogue DHCP**: laptop gửi Offer chứa gateway là chính nó. Chặn **nguồn** là Offer/Ack từ cổng người dùng ⇒ DHCP snooping.
**Vì sao các phương án khác sai:** DAI chống ARP spoofing, nhưng ở đây nạn nhân được **cấu hình** gateway sai một cách "hợp lệ" chứ không bị đầu độc ARP; lease ngắn khiến rogue server có thêm cơ hội trả lời; port security không chặn được bản tin DHCP.''',
            ['Laptop đã lừa nạn nhân bằng bản tin nào?']),
    ]),
    L('DNS: phân giải, bản ghi, cache poisoning, amplification', r"""
### Quá trình phân giải
Client → **resolver đệ quy** (ví dụ 8.8.8.8, DNS nội bộ) → nếu chưa có trong cache: hỏi **root** → máy chủ **TLD** (.vn) → **authoritative** của domain → trả kết quả về cho client và **cache** theo **TTL**.
Lệnh tương ứng: `dig +trace example.vn` (đi lần lượt từng cấp), `dig @8.8.8.8 example.vn A +short`, `dig -x 1.2.3.4` (tra PTR).

| Bản ghi | Ý nghĩa |
|---|---|
| A / AAAA | Tên → IPv4 / IPv6 |
| CNAME | Bí danh (alias) trỏ tới một tên khác |
| MX | Máy chủ nhận mail (kèm độ ưu tiên) |
| NS | Máy chủ có thẩm quyền của zone |
| SOA | Thông tin quản lý zone (serial, các timer) |
| TXT | Văn bản tùy ý: SPF, DKIM, DMARC, xác thực domain – và cả **dữ liệu tunneling** |
| PTR | Ánh xạ ngược IP → tên |
| SRV, CAA | Dịch vụ (`_ldap._tcp`); CA nào được phép cấp chứng chỉ cho domain |

### Giao thức và tấn công
- DNS dùng **UDP 53**. Dùng **TCP 53** khi phản hồi lớn (bị cắt, cờ TC) và khi **zone transfer (AXFR)** – AXFR mở cho mọi người ⇒ lộ toàn bộ zone.
- **Cache poisoning:** kẻ tấn công gửi phản hồi giả **trước** phản hồi thật. Muốn được chấp nhận, phản hồi giả phải khớp **TXID 16 bit** (và port nguồn). Kiểu Kaminsky (2008) hỏi các subdomain ngẫu nhiên để có thể thử lại vô hạn. Phòng thủ: **ngẫu nhiên hóa port nguồn** (thêm khoảng 16 bit entropy), **DNSSEC** (chữ ký số cho bản ghi), 0x20 encoding.
- **Open resolver:** resolver trả lời truy vấn từ mọi nơi ⇒ bị dùng làm **reflector** cho amplification (truy vấn ANY/TXT/DNSSEC nhỏ ⇒ phản hồi lớn).
- **DNS tunneling:** nhét dữ liệu vào **label subdomain** (mỗi label ≤ 63 ký tự, cả tên ≤ 253 ký tự), nhận lệnh qua bản ghi TXT/NULL. Chỉ cần resolver nội bộ được phép đi ra Internet là đủ để tunnel hoạt động.
""", [
        inp('d2', 'VD', 'Cần kiểm tra domain `congty.vn` có cho phép **zone transfer** với mọi người không. Viết lệnh `dig` (máy chủ authoritative là `ns1.congty.vn`).',
            R(r'^\s*dig\s+(.*\s)?(@ns1\.congty\.vn\s+.*axfr|axfr\s+.*@ns1\.congty\.vn|@ns1\.congty\.vn\s+axfr|.*-t\s*axfr.*@ns1\.congty\.vn|@ns1\.congty\.vn.*-t\s*axfr)'),
            'dig @ns1.congty.vn congty.vn AXFR',
            'Zone transfer = truy vấn kiểu **AXFR** gửi thẳng tới máy chủ authoritative (qua TCP 53). Nếu nhận được danh sách bản ghi ⇒ lộ toàn bộ hạ tầng (vpn., dev., admin.…). Cách sửa: chỉ cho phép AXFR tới IP của máy chủ secondary, kèm TSIG.',
            ['Cú pháp: `dig @<server> <zone> <TYPE>`'], placeholder='dig ...'),
        mcq('d3', 'VDC', 'Vì sao việc **ngẫu nhiên hóa port nguồn** của resolver làm cache poisoning (kiểu Kaminsky) khó hơn rất nhiều?',
            ['Kẻ tấn công phải đoán cả TXID 16 bit lẫn port khoảng 16 bit – không gian đoán tăng khoảng 65 000 lần',
             'Port ngẫu nhiên khiến gói phản hồi giả bị firewall chặn vì không khớp cổng 53 quen thuộc',
             'Port ngẫu nhiên mã hóa nội dung truy vấn DNS nên kẻ tấn công không đọc được tên miền',
             'Port ngẫu nhiên buộc resolver dùng DNSSEC nên mọi phản hồi giả đều có chữ ký không hợp lệ'],
            'Phản hồi giả chỉ được chấp nhận khi khớp **TXID và port đích** (tức port nguồn của truy vấn). Trước đây port cố định ⇒ chỉ cần đoán 2¹⁶ giá trị TXID. Ngẫu nhiên hóa port ⇒ khoảng 2³² tổ hợp. Đây không phải mã hóa; còn DNSSEC là một cơ chế riêng.', []),
    ]),
    L('NAT/PAT và hệ quả khi điều tra', r"""
### Thuật ngữ Cisco
| Thuật ngữ | Ý nghĩa |
|---|---|
| Inside local | IP **thật** của máy nội bộ (private) |
| Inside global | IP **public** đại diện cho máy nội bộ khi ra Internet |
| Outside global | IP thật của máy ở Internet |

### Ba loại NAT
- **Static NAT** (1:1): thường dùng để publish server.
- **Dynamic NAT**: lấy IP từ một pool.
- **PAT / overload** (nhiều:1): nhiều máy dùng chung **một IP public**, phân biệt nhau bằng **port**.

Trên Linux: SNAT/MASQUERADE ở chain **POSTROUTING**, DNAT (port forward) ở **PREROUTING**; bảng NAT chính là **conntrack** (`conntrack -L`).

### Hệ quả bảo mật
- NAT **không phải** firewall. Nó che giấu địa chỉ một cách tình cờ, chứ không thay cho chính sách lọc.
- Khi nhận báo cáo lạm dụng (abuse) chỉ có **IP public + thời gian**, phía sau PAT/CGNAT có hàng trăm người dùng ⇒ phải có thêm **port nguồn**, **mốc thời gian chính xác** (NTP) và **log NAT**. Đây là lý do log phải ghi port nguồn và đồng bộ giờ.
""", [
        inp('d4', 'VD', 'Bảng NAT trên router:\n```\nPro Inside global       Inside local        Outside global\ntcp 113.160.5.20:40112  192.168.1.37:52811  104.18.2.9:443\ntcp 113.160.5.20:40113  192.168.1.52:61002  104.18.2.9:443\n```\nServer 104.18.2.9 ghi log tấn công từ `113.160.5.20:40113`. Máy nội bộ nào đã gửi?',
            E('192.168.1.52'), '192.168.1.52',
            'Tra theo cặp **IP:port** ở cột *Inside global* ⇒ ra *Inside local* 192.168.1.52. Nếu chỉ có IP 113.160.5.20 mà không có port thì **không xác định được** máy nào (vì cả hai máy dùng chung IP public).', [], placeholder='IP'),
        mcq('d5', 'VDC', 'Một hệ thống nhận thư abuse: "IP 113.160.5.20 tấn công brute-force lúc **14:05 UTC**". Mạng dùng PAT cho 400 nhân viên; log NAT có lưu, nhưng đồng hồ router lệch **7 phút** và không chạy NTP. Đánh giá đúng nhất?',
            ['Chưa đủ để xác định người dùng: cần port nguồn và giờ chuẩn; trước hết phải sửa NTP và lưu log NAT đúng',
             'Đủ để xác định: chỉ cần lọc log NAT ở thời điểm 14:05 rồi lấy máy có nhiều kết nối nhất',
             'Đủ để xác định: IP public trong PAT luôn ứng với máy nội bộ mở kết nối đầu tiên trong ngày',
             'Không thể xác định được bằng bất kỳ cách nào, vì PAT xóa hoàn toàn thông tin của máy nội bộ'],
            'PAT cho 400 người dùng chung **một** IP ⇒ cần **port nguồn**, và mốc thời gian phải chính xác tới từng giây (lệch 7 phút ⇒ khớp nhầm phiên khác). Log NAT **có** chứa thông tin nội bộ ⇒ hoàn toàn truy được nếu dữ liệu đúng. Bài học vận hành: NTP + log NAT là bắt buộc.', []),
    ]),
    L('HTTP/1.1, HTTP/2, HTTP/3 và TLS nhìn từ góc mạng', r"""
### HTTP
- Request gồm: dòng `METHOD /path?query HTTP/1.1`, các **header** (`Host`, `User-Agent`, `Cookie`, `Referer`, `X-Forwarded-For`…), rồi **body**. Status code: 2xx thành công · 3xx chuyển hướng · **4xx lỗi phía client** (401 chưa xác thực, 403 bị cấm, 404 không có, 429 quá nhiều request) · **5xx lỗi phía server** (500, 502 lỗi upstream, 503 quá tải, 504 upstream timeout).
- **HTTP/1.1:** keep-alive, mỗi kết nối xử lý tuần tự từng request (head-of-line blocking).
- **HTTP/2:** nhị phân, **multiplexing** nhiều stream trên **một** kết nối TCP, nén header (HPACK). Tấn công **Rapid Reset** (CVE-2023-44487): mở stream rồi gửi `RST_STREAM` ngay lập tức, lặp liên tục ⇒ server tốn tài nguyên cho từng request, trong khi client không bị giới hạn bởi số stream đồng thời.
- **HTTP/3:** chạy trên **QUIC (UDP 443)**, TLS 1.3 được tích hợp sẵn, hết head-of-line blocking ở tầng TCP. Firewall/IPS chỉ hiểu TCP sẽ **không soi được** HTTP/3 ⇒ nhiều doanh nghiệp chặn UDP 443 để trình duyệt quay về TCP.

### TLS nhìn từ thiết bị mạng
- ClientHello chứa **SNI** (tên miền) ở dạng **cleartext** (trừ khi dùng ECH) ⇒ firewall/proxy chặn được theo tên miền mà **không cần giải mã**.
- **SSL inspection:** firewall đóng vai MITM có chủ đích – tự tạo chứng chỉ cho từng site, ký bằng **CA nội bộ** đã cài sẵn trên máy người dùng. Hệ quả: hỏng các ứng dụng dùng **certificate pinning**; vi phạm quyền riêng tư nếu soi cả traffic ngân hàng/y tế ⇒ cần danh sách loại trừ.
""", [
        mcq('d6', 'VD', 'Công ty muốn chặn truy cập `*.tiktok.com` qua HTTPS nhưng **không** triển khai SSL inspection. Firewall dựa vào thông tin nào?',
            ['Trường SNI trong TLS ClientHello – tên miền được gửi dạng cleartext trước khi mã hóa',
             'Đường dẫn URL trong request HTTP – firewall đọc được vì URL không nằm trong phần mã hóa',
             'Nội dung chứng chỉ do client gửi kèm mỗi request để chứng minh danh tính người dùng',
             'Header Host của HTTP – firewall đọc được vì header luôn được gửi ở dạng không mã hóa'],
            'Không giải mã thì chỉ còn đọc được phần **handshake**: SNI (và chứng chỉ server ở TLS 1.2). URL và header HTTP đều đã nằm trong kênh mã hóa. Client thường không gửi chứng chỉ (trừ mTLS). Giới hạn của cách này: **ECH/DoH** có thể vượt qua.', []),
        mcq('d7', 'VDC', 'Vì sao tấn công **HTTP/2 Rapid Reset** tạo ra số request/giây rất lớn từ một lượng nhỏ kết nối, vượt qua giới hạn `max_concurrent_streams`?',
            ['Client hủy stream bằng RST_STREAM ngay sau khi mở, nên số stream đồng thời luôn thấp nhưng server vẫn xử lý từng request',
             'HTTP/2 không có giới hạn stream, nên client mở được hàng triệu stream đồng thời trên một kết nối',
             'Client gửi request qua UDP nên không cần bắt tay, vì vậy tốc độ không bị giới hạn bởi TCP',
             'Header nén HPACK làm server giải nén sai và lặp vô hạn trên cùng một request được gửi đến'],
            '`max_concurrent_streams` giới hạn số stream **đang mở**. Stream bị reset ngay ⇒ không còn tính là đồng thời ⇒ client mở stream mới liền sau đó. Trong khi đó server/backend **đã bắt đầu** xử lý request. Bản vá: giới hạn tốc độ RST, đóng kết nối có tỷ lệ reset bất thường. HTTP/2 chạy trên **TCP** (HTTP/3 mới dùng UDP).', []),
    ]),
], summary=r"""
- DHCP: rogue/starvation ⇒ DHCP snooping (trusted/untrusted) + port security.
- DNS: AXFR mở, open resolver, cache poisoning (TXID + port), tunneling qua label/TXT.
- PAT: truy vết cần **IP + port + giờ chuẩn**. SNI cho phép chặn theo tên miền khi không giải mã.
""")

# ======================================================================
C1_ACL = M('c1-acl', 1, 'p1', '🧾', 'ACL, hardening thiết bị, AAA và tổng hợp bảo mật L2 (CCNA Security)', 35,
           ['Viết và đặt ACL standard/extended đúng vị trí, đúng thứ tự',
            'Hardening thiết bị: SSH, mật khẩu, SNMPv3, AAA (TACACS+ / RADIUS), 802.1X',
            'Ghép đúng mối đe dọa L2 với tính năng phòng thủ'],
           ['c1-ip', 'c1-l2'], [
    L('Access Control List', r"""
### Quy tắc xử lý
1. Duyệt từ **trên xuống**, gói khớp dòng nào thì **dừng** ở dòng đó.
2. Cuối mỗi ACL luôn có một dòng ẩn **`deny any`** (implicit deny).
3. Mỗi interface chỉ có **một ACL** cho mỗi chiều (in/out) và mỗi giao thức.
   - **in**: lọc gói **đi vào** interface, trước khi định tuyến;
   - **out**: lọc gói **đi ra** khỏi interface.

| Loại | Số hiệu | So khớp | Nên đặt ở đâu |
|---|---|---|---|
| Standard | 1–99, 1300–1999 | Chỉ **IP nguồn** | **Gần đích** (để không chặn nhầm luồng đi tới nơi khác) |
| Extended | 100–199, 2000–2699 | Nguồn, đích, protocol, port, `established` | **Gần nguồn** (drop sớm, tiết kiệm băng thông) |

- `established` trong ACL extended chỉ kiểm tra **cờ ACK/RST** – đây là **stateless**, bị ACK scan vượt qua.
- Rule cụ thể (`host`, một port cụ thể) phải đặt **trước** rule tổng quát.
""", [
        codebug('x1', 'VDC', 'Mục tiêu: mọi máy trong `10.1.1.0/24` được truy cập Internet, **riêng** máy `10.1.1.66` không được SSH ra ngoài. ACL áp dụng `in` trên interface LAN. Chọn dòng gây lỗi.', 'text', '''
ip access-list extended LAN_IN
 remark --- chinh sach LAN 10.1.1.0/24 ---
 permit ip 10.1.1.0 0.0.0.255 any
 deny tcp host 10.1.1.66 any eq 22
 deny ip any any log
!
interface GigabitEthernet0/1
 ip access-group LAN_IN in
''', [3, 4], [3, 4],
                'Dòng 3 (`permit ip` cả /24) khớp trước ⇒ dòng 4 **không bao giờ** được xét. Sửa: đưa `deny tcp host 10.1.1.66 any eq 22` lên **trước** dòng permit.',
                'Áp dụng quy tắc "khớp dòng đầu tiên thì dừng": lấy một gói SSH từ .66 và chạy thử qua từng dòng. Dòng 4 viết đúng cú pháp nhưng bị **che khuất** (shadowed rule) – loại lỗi các công cụ audit firewall luôn kiểm tra.',
                ['Gói SSH từ 10.1.1.66 khớp dòng nào trước tiên?']),
        mcq('x2', 'VD', 'Bạn chỉ được dùng **ACL standard** để cấm mạng `10.5.5.0/24` truy cập **server tài chính** 172.16.9.10 (các dịch vụ khác của mạng đó vẫn phải chạy). Đặt ACL ở đâu?',
            ['Outbound trên interface của router nối vào mạng chứa server tài chính – gần đích',
             'Inbound trên interface của router nối vào mạng 10.5.5.0/24 – gần nguồn để drop sớm',
             'Outbound trên interface WAN ra Internet để chặn mọi gói từ dải 10.5.5.0/24 đi ra',
             'Inbound trên interface WAN vì gói từ dải 10.5.5.0/24 luôn đi vào từ phía Internet'],
            'ACL standard chỉ xem **IP nguồn**. Nếu đặt gần nguồn thì nó chặn 10.5.5.0/24 đi tới **mọi nơi** ⇒ vi phạm yêu cầu. Đặt ở **gần đích** thì chỉ traffic tới mạng server bị ảnh hưởng. (ACL extended thì đặt gần nguồn.)', []),
        inp('x3', 'VD', 'Viết cặp địa chỉ + wildcard khớp đúng các host `192.168.1.0` – `192.168.1.63`.', R(r'^\s*192\.168\.1\.0\s+0\.0\.0\.63\s*$'), '192.168.1.0 0.0.0.63',
            'Dải .0–.63 = một block /26 (mask .192) ⇒ wildcard 255 − 192 = **63**.', [], placeholder='địa chỉ wildcard'),
    ], example=r"""
**Yêu cầu:** chỉ mạng `10.1.1.0/24` được truy cập web server `172.16.0.10` qua **HTTPS**; mọi traffic khác tới server bị chặn; các luồng khác vẫn đi bình thường. Router R1: G0/1 hướng về 10.1.1.0/24.
```
ip access-list extended WEB_ONLY
 permit tcp 10.1.1.0 0.0.0.255 host 172.16.0.10 eq 443
 deny   ip any host 172.16.0.10 log
 permit ip any any
interface G0/1
 ip access-group WEB_ONLY in      ! extended ⇒ đặt gần nguồn
```
Giải thích: dòng 1 cho phép đúng luồng hợp lệ; dòng 2 chặn mọi thứ còn lại tới server và ghi log; dòng 3 cần thiết vì nếu thiếu, **implicit deny** sẽ chặn toàn bộ traffic khác của LAN.
"""),
    L('Hardening thiết bị và AAA', r"""
| Hạng mục | Làm đúng | Sai lầm hay gặp |
|---|---|---|
| Truy cập quản trị | **SSH v2**, `transport input ssh`, `access-class` trên vty chỉ cho mạng quản trị | Mở Telnet; mở SSH ra Internet |
| Mật khẩu | `enable algorithm-type scrypt secret` (type 9) | `password 7` – **giải ngược** được ngay; type 5 (MD5) đã yếu |
| SNMP | **SNMPv3 authPriv** | v2c với community `public` gửi cleartext |
| Log và thời gian | syslog tập trung + **NTP** có xác thực | Log nằm trên thiết bị, giờ lệch |
| Dịch vụ thừa | Tắt CDP/LLDP ở biên, HTTP server, các cổng không dùng (shutdown, đưa vào VLAN "chết") | |

### AAA: TACACS+ và RADIUS
| | TACACS+ | RADIUS |
|---|---|---|
| Transport | TCP 49 | UDP 1812/1813 |
| Mã hóa | **Toàn bộ** payload | Chỉ trường **mật khẩu** |
| Tách riêng A–A–A | Có ⇒ **phân quyền từng lệnh** (command authorization) và accounting | Authentication và authorization gộp chung |
| Dùng cho | **Quản trị thiết bị** | **Truy cập mạng**: 802.1X, VPN, Wi-Fi |

### 802.1X (Network Access Control)
- Ba vai trò: **supplicant** (máy người dùng), **authenticator** (switch/AP), **authentication server** (RADIUS).
- Trước khi xác thực xong, cổng chỉ cho EAPoL đi qua.
- Thiết bị không hỗ trợ 802.1X (máy in, camera) dùng **MAB** (xác thực theo MAC). Đây là điểm yếu: MAC giả được ⇒ nên đưa các thiết bị này vào VLAN hạn chế.
""", [
        mcq('x4', 'VD', 'Yêu cầu: đội NOC dùng tài khoản riêng đăng nhập router, **chỉ được chạy các lệnh show**, và mọi lệnh đều được ghi lại. Chọn giải pháp.',
            ['AAA với TACACS+: command authorization theo nhóm cùng accounting cho từng lệnh',
             'AAA với RADIUS: gán privilege level 15 cho cả đội và bật logging buffered trên router',
             'Tạo một tài khoản local dùng chung và đặt enable secret mạnh bằng type 9 scrypt',
             'Bật 802.1X trên cổng console để chỉ người có chứng chỉ mới vào được thiết bị'],
            'Phân quyền **từng lệnh** và ghi log từng lệnh là đặc trưng của **TACACS+**. RADIUS gộp authentication với authorization và không cấp quyền theo từng lệnh. Tài khoản dùng chung thì không truy được trách nhiệm cá nhân. 802.1X dùng cho truy cập **mạng**, không dùng cho đăng nhập quản trị thiết bị.', []),
        mcq('x5', 'VDC', 'Khi rà soát cấu hình, bạn thấy `username backup password 7 0822455D0A16` trong một file cấu hình bị lộ trên Git. Đánh giá đúng?',
            ['Type 7 chỉ là che giấu đảo ngược được, coi như lộ cleartext: đổi mật khẩu và dùng secret type 9',
             'Type 7 là băm một chiều nên an toàn; chỉ cần xóa file khỏi Git là đủ khắc phục',
             'Type 7 mã hóa bằng AES-256 với khóa riêng của thiết bị nên không thể giải được ở máy khác',
             'Type 7 an toàn nếu mật khẩu dài hơn 12 ký tự vì thời gian giải ngược tăng theo độ dài'],
            'Type 7 là mã Vigenère với khóa **cố định và công khai** ⇒ có công cụ giải ngược ngay lập tức. Xử lý: coi credential là **đã lộ** ⇒ đổi mật khẩu trên mọi nơi dùng chung, chuyển sang `secret` (type 8/9), xóa khỏi **lịch sử** Git (không chỉ xóa file), quét secret trong pipeline.', []),
    ]),
    L('Tổng hợp: mối đe dọa L2/L3 truy cập ⇒ tính năng phòng thủ', r"""
| Mối đe dọa | Cơ chế | Tính năng | Phụ thuộc |
|---|---|---|---|
| MAC flooding | Làm tràn bảng CAM | **Port security** | – |
| Rogue DHCP / starvation | Offer giả / cạn pool | **DHCP snooping** (+ rate limit) | – |
| ARP spoofing | Gửi ARP reply giả | **DAI** | Binding table của DHCP snooping |
| Giả mạo IP trong LAN | Đặt IP của máy khác | **IP Source Guard** | Binding table của DHCP snooping |
| Switch spoofing | Đàm phán DTP | `mode access` + `nonegotiate` | – |
| Double tagging | Lợi dụng native VLAN | Native VLAN không dùng cho máy nào / tag native | – |
| Giành quyền root STP | Gửi BPDU tốt hơn | **BPDU Guard**, **Root Guard** | – |
| Thiết bị lạ | Cắm vào cổng trống | **802.1X**, shutdown cổng không dùng | RADIUS |
| Rogue RA (IPv6) | RA giả | **RA Guard** | – |
""", [
        mcq('x6', 'VDC', 'Bạn được giao bật lần lượt các tính năng bảo vệ L2 trên một VLAN người dùng đang chạy DHCP. Thứ tự triển khai **hợp lý** nhất?',
            ['DHCP snooping (đặt trusted uplink) → kiểm tra binding table đã đầy đủ → bật DAI và IP Source Guard',
             'Bật DAI trước để chặn ARP spoofing ngay, sau đó bật DHCP snooping để bổ sung binding table',
             'Bật IP Source Guard trước, rồi DAI, và cuối cùng mới bật DHCP snooping để xác nhận cấu hình',
             'Bật cả ba tính năng cùng lúc vì chúng hoạt động độc lập, không phụ thuộc vào nhau'],
            'DAI và IP Source Guard **dựa vào binding table** do DHCP snooping tạo ra. Bật chúng trước khi binding table có dữ liệu (các máy cần gia hạn lease) ⇒ **drop toàn bộ** traffic hợp lệ ⇒ tự gây sự cố. Ngoài ra cần đặt trusted uplink **trước**, nếu không Offer từ server thật cũng bị chặn.', []),
    ]),
], summary=r"""
- ACL: dòng đầu tiên khớp thì dừng, cuối luôn có `deny any`; rule cụ thể đặt trước; standard đặt gần đích, extended đặt gần nguồn.
- Hardening: SSH, secret type 9, SNMPv3, NTP, syslog. TACACS+ cho quản trị thiết bị, RADIUS cho 802.1X/VPN.
- DHCP snooping là nền tảng cho DAI và IP Source Guard ⇒ bật nó trước.
""")

MODULES = [C1_OSI, C1_L2, C1_IP, C1_RT, C1_TP, C1_SV, C1_ACL]
