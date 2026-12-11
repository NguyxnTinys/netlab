"""Hình minh họa cho lý thuyết: (module id, chỉ số bài học, heading đặt hình ngay dưới | None = đầu bài, markdown).

Các khối hình được js/vcs_exam.js vẽ thành HTML co giãn:
  ```seq     actors: A=Tên | B=Tên ; dòng "A -> B : nhãn" (-> gửi, --> trả lời, -x bị bỏ), "note: …", "= chú thích"
  ```packet  "Nhãn hàng :: Trường @ kích thước | …" ("_ @ n" = khoảng trống để canh cột), "= chú thích"
  ```steps   mỗi dòng một bước, "a || b" = hai nhánh
  ```topo    thiết bị "💻 Tên ; ghi chú" xen kẽ đường nối "-- tên ; subnet | đầu trái | đầu phải"
"""

FIGS = [
    # ---------------------------------------------------------------- Chặng 1
    ('c1-osi', 0, 'Đóng gói (encapsulation) và bóc gói', r"""
```packet
Ứng dụng (L7) :: _ @ 14 B | _ @ 20 B | _ @ 20 B | Dữ liệu HTTP @ 1460 B | _ @ 4 B
Segment (L4) :: _ @ 14 B | _ @ 20 B | TCP @ 20 B | Dữ liệu HTTP @ 1460 B | _ @ 4 B
Packet (L3) :: _ @ 14 B | IP @ 20 B | TCP @ 20 B | Dữ liệu HTTP @ 1460 B | _ @ 4 B
Frame (L2) :: Ethernet @ 14 B | IP @ 20 B | TCP @ 20 B | Dữ liệu HTTP @ 1460 B | FCS @ 4 B
= Mỗi tầng bọc thêm header của mình bên ngoài; bên nhận bóc theo thứ tự ngược lại. Phần IP + TCP + dữ liệu = 1500 B = MTU Ethernet.
```
"""),
    ('c1-osi', 1, 'Bước 1 – Máy gửi quyết định: gửi thẳng hay qua gateway?', r"""
```steps
Tính **IP đích AND mask của mình**
So với **địa chỉ mạng của mình**
Trùng ⇒ ARP **chính IP đích**, gửi thẳng || Khác ⇒ ARP **IP gateway**, gửi frame tới MAC gateway
```
"""),
    ('c1-osi', 2, 'Phân mảnh IPv4', r"""
```packet
Gói gốc (DF=0) :: IP @ 20 B | Dữ liệu (có header UDP) @ 3980 B
Mảnh 1 · offset 0 · MF=1 :: IP @ 20 B | Dữ liệu (có header UDP) @ 1480 B
Mảnh 2 · offset 185 · MF=1 :: IP @ 20 B | Dữ liệu @ 1480 B
Mảnh 3 · offset 370 · MF=0 :: IP @ 20 B | Dữ liệu @ 1020 B
= Gói 4000 B qua liên kết MTU 1500: mỗi mảnh mang tối đa 1480 B dữ liệu (bội số của 8). Offset = byte đầu ÷ 8: 1480 ÷ 8 = 185, 2960 ÷ 8 = 370. Chỉ mảnh 1 có header UDP/TCP.
```
"""),
    ('c1-osi', 2, 'Hai hệ quả hay ra đề', r"""
```seq
actors: C=Client | R=Router;MTU chặng sau 1400 | S=Server
C -x R : Gói 1500 B, DF=1
R --> C : ICMP type 3 code 4 – "cần phân mảnh, MTU = 1400"
C -> S : Gửi lại gói 1400 B ✓
note: Nếu firewall chặn hết ICMP, bước 2 không bao giờ tới Client ⇒ Client gửi lại mãi gói 1500 B ⇒ kết nối treo (PMTUD black hole).
```
"""),
    ('c1-l2', 0, 'Tấn công MAC flooding (CAM overflow)', r"""
```steps
Kẻ tấn công gửi hàng trăm nghìn frame với **MAC nguồn giả** (macof)
**Bảng CAM đầy**, switch không học thêm được MAC thật
Frame tới MAC chưa học bị **flood ra mọi cổng** – switch hoạt động như hub
Kẻ tấn công **nghe lén** traffic của cả VLAN
= Phòng thủ: port-security giới hạn số MAC trên mỗi cổng (ví dụ maximum 2, violation restrict/shutdown).
```
"""),
    ('c1-l2', 1, 'ARP hoạt động thế nào', r"""
```seq
actors: A=PC A;10.0.0.10 · MAC AA | G=Gateway;10.0.0.1 · MAC GG | M=Kẻ tấn công;MAC MM
A -> M : ARP Request (broadcast): "Ai là 10.0.0.1?" – mọi máy trong VLAN đều nhận
G --> A : ARP Reply (unicast): "10.0.0.1 ở MAC GG"
M --> A : ARP Reply giả (gửi liên tục): "10.0.0.1 ở MAC MM"
note: ARP không xác thực: A ghi đè cache 10.0.0.1 → MM ⇒ traffic ra Internet của A đi qua M (MITM). DAI so Reply với bảng DHCP snooping và drop Reply giả.
```
"""),
    ('c1-l2', 2, 'VLAN', r"""
```packet
Frame thường :: MAC đích @ 6 B | MAC nguồn @ 6 B | _ @ 4 B | Type @ 2 B | Dữ liệu @ 46–1500 B | FCS @ 4 B
Frame 802.1Q :: MAC đích @ 6 B | MAC nguồn @ 6 B | Tag 802.1Q @ 4 B | Type @ 2 B | Dữ liệu @ 46–1500 B | FCS @ 4 B
= Tag 4 byte chèn sau MAC nguồn: TPID 0x8100 (16 bit) + PCP (3 bit) + DEI (1 bit) + VLAN ID (12 bit, dùng 1–4094). Native VLAN đi trên trunk không có tag.
```
"""),
    ('c1-l2', 2, 'Hai kiểu VLAN hopping', r"""
```packet
Kẻ tấn công gửi (cổng thuộc native VLAN 1) :: MAC @ 12 B | Tag VLAN 1 @ 4 B | Tag VLAN 20 @ 4 B | Dữ liệu
Switch 1 bóc tag native, đẩy lên trunk :: MAC @ 12 B | _ @ 4 B | Tag VLAN 20 @ 4 B | Dữ liệu
Switch 2 đọc tag còn lại ⇒ đưa vào VLAN 20 :: MAC @ 12 B | _ @ 4 B | _ @ 4 B | Dữ liệu
= Double tagging chỉ đi một chiều (không có đường về). Chống: đổi native VLAN sang VLAN không dùng, hoặc tag cả native VLAN.
```
"""),
    ('c1-l2', 3, 'Thuật toán (thi rất hay hỏi)', r"""
```steps
Bầu **Root Bridge**: Bridge ID nhỏ nhất (priority, rồi đến MAC)
Mỗi switch khác chọn **1 Root Port**: tổng cost tới root nhỏ nhất
Mỗi đoạn mạng chọn **1 Designated Port**: phía có cost tới root nhỏ nhất
Các cổng còn lại ⇒ **Blocking** – vòng lặp bị cắt
```
"""),
    ('c1-ip', 0, 'Cách tính nhanh bằng block size', r"""
```packet
192.168.10.77/27 :: Phần mạng: 3 octet đầu @ 24 bit | 3 bit mượn @ 3 bit | Host @ 5 bit
= Octet thứ 4: 77 = 010 | 01101. 5 bit host ⇒ block size 2⁵ = 32 ⇒ các mạng .0, .32, .64, .96… ⇒ 77 thuộc mạng .64, broadcast .95, host dùng được .65 – .94.
```
"""),
    ('c1-ip', 1, 'VLSM – chia subnet theo nhu cầu', r"""
```packet
192.168.1.0/24 :: /25 · 100 host · .0–.127 @ 128 | /26 · 50 host · .128–.191 @ 64 | /27 · 25 host · .192–.223 @ 32 | /30 · .224 @ 4 | Còn trống · .228–.255 @ 28
= Cấp cho nhu cầu lớn nhất trước, mỗi khối bắt đầu ở bội số của kích thước chính nó. Độ rộng mỗi ô tỷ lệ với số địa chỉ.
```
"""),
    ('c1-route', 0, 'Ba bước quyết định (theo đúng thứ tự)', r"""
```steps
**Longest prefix match**: route có prefix dài nhất khớp IP đích thắng
Cùng prefix từ nhiều nguồn ⇒ **AD** nhỏ nhất thắng (connected 0, static 1, OSPF 110…)
Cùng giao thức ⇒ **metric** nhỏ nhất; bằng nhau ⇒ chia tải (ECMP)
= Ví dụ: đích 10.1.1.5 khớp cả 10.0.0.0/8 (static) và 10.1.1.0/24 (OSPF) ⇒ chọn /24 dù AD của OSPF lớn hơn.
```
"""),
    ('c1-route', 1, 'Cơ chế', r"""
```steps
Down → Init: nhận Hello
2-Way: thấy Router ID của mình trong Hello của hàng xóm
ExStart → Exchange: chọn master/slave, trao đổi DBD
Loading: xin LSA còn thiếu (LSR/LSU)
**Full**: LSDB đồng bộ
= Hai DROTHER dừng ở 2-Way là bình thường. Kẹt ở ExStart/Exchange thường do lệch MTU; không lên 2-Way: lệch hello/dead timer, area, subnet hoặc xác thực.
```
"""),
    ('c1-transport', 1, 'Bốn quy tắc số học', r"""
```seq
actors: C=Client | S=Server
C -> S : SYN · seq=100
S --> C : SYN-ACK · seq=5000, ack=101
C -> S : ACK · seq=101, ack=5001
C -> S : 200 B dữ liệu · seq=101
S --> C : ACK · seq=5001, ack=301
note: SYN và FIN tiêu tốn 1 số thứ tự; ack = số byte tiếp theo mong nhận = seq + độ dài dữ liệu (101 + 200 = 301).
```
"""),
    ('c1-transport', 1, 'Các trường quan trọng', r"""
```packet
Header TCP 20 B :: Port nguồn @ 2 B | Port đích @ 2 B | Seq @ 4 B | Ack @ 4 B | Offset + cờ @ 2 B | Window @ 2 B | Checksum @ 2 B | Urgent @ 2 B
= Theo sau là Options 0–40 B (MSS, window scale, SACK, timestamp). Cờ: CWR ECE URG ACK PSH RST SYN FIN.
```
"""),
    ('c1-transport', 2, None, r"""
```steps
**Slow start**: cwnd tăng gấp đôi mỗi RTT
Chạm ssthresh ⇒ **tránh tắc nghẽn**: +1 MSS mỗi RTT
3 ACK trùng ⇒ **fast retransmit**: ssthresh = cwnd/2, tiếp tục từ đó || **Timeout** ⇒ cwnd = 1 MSS, quay lại slow start
= Cửa sổ thực gửi = min(cwnd của bên gửi, rwnd do bên nhận quảng bá). Window = 0 ⇒ bên nhận đang quá tải.
```
"""),
    ('c1-transport', 3, 'Traceroute', r"""
```seq
actors: P=PC | R1=R1 | R2=R2 | D=Đích
P -x R1 : TTL = 1
R1 --> P : ICMP Time Exceeded (type 11) ⇒ hop 1
P -x R2 : TTL = 2
R2 --> P : ICMP type 11 ⇒ hop 2
P -> D : TTL = 3
D --> P : Port Unreachable 3/3 (UDP, Linux) hoặc Echo Reply (ICMP, Windows) ⇒ tới đích
```
"""),
    ('c1-services', 0, 'DORA (UDP 67 server / 68 client)', r"""
```seq
actors: C=Client;chưa có IP | S=DHCP Server
C -> S : DISCOVER · 0.0.0.0:68 → 255.255.255.255:67 (broadcast)
S --> C : OFFER · đề nghị 192.168.1.50
C -> S : REQUEST (broadcast) · chọn 192.168.1.50 của server này
S --> C : ACK · lease, subnet mask, gateway, DNS
note: Rogue DHCP trả OFFER nhanh hơn server thật ⇒ gán gateway/DNS giả. DHCP snooping chỉ cho OFFER/ACK đi vào từ cổng trusted.
```
"""),
    ('c1-services', 1, 'Quá trình phân giải', r"""
```seq
actors: C=Client | R=Resolver | Root=Root | T=TLD .vn | A=Authoritative
C -> R : www.example.vn? (RD=1, đệ quy)
R -> Root : www.example.vn?
Root --> R : Referral: hỏi NS của .vn
R -> T : www.example.vn?
T --> R : Referral: hỏi NS của example.vn
R -> A : www.example.vn?
A --> R : A 203.0.113.10 (AA=1, TTL 300)
R --> C : 203.0.113.10 – resolver lưu cache 300 s
note: Cache poisoning nhắm vào bước cuối của resolver: đoán đúng Transaction ID (16 bit) và port nguồn trước khi trả lời thật về tới ⇒ cả mạng dùng bản ghi giả tới khi hết TTL.
```
"""),
    ('c1-services', 2, 'Ba loại NAT', r"""
```seq
actors: P=PC;192.168.1.10 | N=Router PAT;IP public 203.0.113.5 | W=Web;198.51.100.20
P -> N : src 192.168.1.10:51000 → dst 198.51.100.20:443
N -> W : src 203.0.113.5:40001 → dst 198.51.100.20:443
W --> N : dst 203.0.113.5:40001
N --> P : dst 192.168.1.10:51000 (tra bảng NAT)
note: Log của Web chỉ thấy 203.0.113.5:40001. Muốn truy ra máy nội bộ phải có log NAT ghi cả thời điểm và port.
```
"""),
    ('c1-acl', 0, 'Quy tắc xử lý', r"""
```steps
Duyệt rule **từ trên xuống**
Khớp rule đầu tiên ⇒ áp action và **dừng**
Không khớp rule nào ⇒ **deny ngầm định** ở cuối
= Hệ quả: rule cụ thể đặt trên, rule tổng quát đặt dưới. ACL chỉ có deny ⇒ chặn hết.
```
"""),
    # ---------------------------------------------------------------- Chặng 2
    ('s2-firewall', 1, 'Đường đi của gói', r"""
```steps
**PREROUTING** · raw, mangle, nat (DNAT)
**Quyết định định tuyến**: đích là chính máy này?
Có ⇒ **INPUT** ⇒ tiến trình local || Không ⇒ **FORWARD** ⇒ đi tiếp
**POSTROUTING** · mangle, nat (SNAT / MASQUERADE)
= Nhánh INPUT dừng ở tiến trình local. Gói do máy tự sinh đi OUTPUT ⇒ POSTROUTING. DNAT xảy ra trước định tuyến nên rule FORWARD phải dùng IP đích đã đổi.
```
"""),
    ('s2-attacks', 0, None, r"""
```seq
actors: A=Máy quét | T=Máy đích
A -> T : SYN tới :22
T --> A : SYN-ACK ⇒ cổng MỞ
A -> T : RST – không hoàn tất bắt tay (SYN scan)
A -> T : SYN tới :23
T --> A : RST-ACK ⇒ cổng ĐÓNG
A -x T : SYN tới :445
note: Không có phản hồi (hoặc ICMP 3/13) ⇒ cổng bị LỌC bởi firewall.
```
"""),
    ('s2-attacks', 2, 'SYN flood và SYN cookies', r"""
```seq
actors: A=Kẻ tấn công;IP nguồn giả | S=Server
A -> S : SYN (src giả #1)
A -> S : SYN (src giả #2) … hàng nghìn gói/giây
S --> A : SYN-ACK gửi tới các IP giả – không ai trả lời ACK
note: Hàng đợi half-open (SYN_RECV) đầy ⇒ client thật bị từ chối. SYN cookies: server không lưu trạng thái, mã hóa thông tin kết nối vào seq của SYN-ACK; chỉ cấp tài nguyên khi ACK hợp lệ quay về.
```
"""),
    ('s2-attacks', 2, 'Amplification (reflection)', r"""
```seq
actors: A=Kẻ tấn công | R=DNS resolver mở;(reflector) | V=Nạn nhân
A -> R : Query 60 B · src IP giả = IP nạn nhân
R -> V : Response ~3000 B (khuếch đại ~50 lần)
note: Nạn nhân nhận lưu lượng từ hàng nghìn reflector hợp lệ, cổng nguồn UDP 53 (DNS), 123 (NTP), 11211 (memcached)… Chống phía mạng: BCP 38 (lọc IP nguồn giả), đóng resolver mở.
```
"""),
    ('s2-attacks', 3, 'Lọc càng sớm càng tốt', r"""
```steps
**Upstream / ISP**: RTBH, BGP Flowspec, scrubbing center
**Biên mạng**: ACL router, thiết bị anti-DDoS
**Firewall / LB**: SYN cookies, giới hạn kết nối
**Reverse proxy / WAF**: rate-limit L7, challenge
**Ứng dụng**: cache, captcha, giới hạn theo user
= Volumetric phải chặn ở lớp đầu (đường truyền đã đầy thì lớp sau vô dụng); tấn công L7 chỉ lớp sau mới phân biệt được.
```
"""),
    ('s2-ids-waf', 0, None, r"""
```topo
🌐 Internet
-- traffic thật | |
🛡️ IPS ; inline: drop / reset được
-- | |
🔀 Switch ; cổng SPAN/TAP ⇒ 👁 IDS nhận bản sao
-- | |
🖥️ Server
= IPS nằm trên đường đi nên chặn được nhưng lỗi sẽ làm gián đoạn dịch vụ; IDS chỉ quan sát bản sao nên an toàn nhưng chỉ cảnh báo.
```
"""),
    ('s2-crypto', 1, 'TLS 1.2 và TLS 1.3', r"""
```seq
actors: C=Client | S=Server
C -> S : ClientHello · SNI, cipher suites, key_share (ECDHE)
S --> C : ServerHello · key_share + {Certificate, CertificateVerify, Finished} đã mã hóa
C -> S : {Finished} + dữ liệu ứng dụng
note: TLS 1.3 xong trong 1-RTT (TLS 1.2 cần 2-RTT) và chỉ còn ECDHE ⇒ luôn có forward secrecy. SNI trong ClientHello vẫn là bản rõ (trừ khi dùng ECH).
```
"""),
    ('s2-crypto', 2, 'Thành phần của IPsec', r"""
```packet
Gói gốc :: _ @ 20 B | _ @ 8 B | IP gốc @ 20 B | TCP + dữ liệu @ 1000 B | _ @ 16 B
Transport mode :: _ @ 20 B | IP gốc @ 20 B | ESP header @ 8 B | TCP + dữ liệu (mã hóa) @ 1000 B | ESP trailer + ICV @ 16 B
Tunnel mode :: IP mới @ 20 B | ESP header @ 8 B | IP gốc (mã hóa) @ 20 B | TCP + dữ liệu (mã hóa) @ 1000 B | ESP trailer + ICV @ 16 B
= Tunnel mode (site-to-site) giấu cả IP gốc và tốn thêm khoảng 50–73 B ⇒ dễ gặp vấn đề MTU/MSS. ESP header = SPI (4 B) + sequence (4 B).
```
"""),
    # ---------------------------------------------------------------- Chặng 3
    ('a3-pcap', 2, 'Quy trình 5 bước (đừng đọc từ gói số 1!)', r"""
```steps
**Tổng quan**: Protocol Hierarchy
**Ai nói nhiều**: Conversations / Endpoints
**Khoanh vùng**: display filter theo giả thuyết
**Timeline** (UTC)
**Kết luận + bằng chứng**
```
"""),
    ('a3-log', 3, 'Nối chuỗi', r"""
```steps
Trinh sát · web log: 404 hàng loạt, scanner UA
Khai thác · web log: payload, status 200, size lớn bất thường
Lấy credential / truy cập · auth.log: Accepted password
Leo thang + duy trì · sudo, useradd, SSH key, cron
Hành động · firewall/netflow: lưu lượng ra lớn (exfiltration)
= Nối các mốc bằng cùng IP và thời gian liền kề, sau khi đã quy đổi về cùng múi giờ.
```
"""),
    # ---------------------------------------------------------------- Chặng 4
    ('r4-code', 1, None, r"""
```steps
**Source**: dữ liệu kẻ tấn công kiểm soát (query, body, header, cookie, file, dữ liệu từ DB)
**Sanitizer** đúng loại? || Không có hoặc sai loại ⇒ **lỗ hổng**
**Sink**: SQL, shell, đường dẫn file, URL fetch, HTML, deserialize
```
"""),
    ('r4-infra', 0, 'Khái niệm', r"""
```topo
💻 Client ; 203.0.113.7
-- HTTPS | src 203.0.113.7 | TLS kết thúc tại proxy
⚖️ Reverse proxy ; Nginx / HAProxy
-- HTTP nội bộ | src 10.0.0.5 ; thêm X-Forwarded-For: 203.0.113.7 | Backend chỉ thấy 10.0.0.5
🖥️ Backend
= Backend phải lấy IP thật từ X-Forwarded-For, nhưng chỉ khi request đến từ proxy đã biết; nếu không, kẻ tấn công tự đặt header này để vượt rate-limit theo IP.
```
"""),
    ('r4-design', 0, 'Nguyên tắc', r"""
```topo
🌐 Internet
-- Anti-DDoS ; CDN / WAF | |
🧱 DMZ ; reverse proxy
-- chỉ 443 | |
⚙️ Vùng ứng dụng
-- chỉ 5432 | |
🗄️ Vùng DB
= Segmentation: mặc định từ chối giữa các vùng, chỉ mở đúng cổng cần thiết. Vùng quản trị (SSH, vCenter) tách riêng, truy cập qua VPN + MFA.
```
"""),
    # ---------------------------------------------------------------- Chặng 5
    ('p5-auto', 0, None, r"""
```packet
Đếm theo phút cố định :: 10:00 → 12 lỗi @ 60 s | 10:01 → 14 lỗi @ 60 s
Sự kiện thật :: _ @ 47 s | Burst 26 lỗi trong ~26 s @ 26 s | _ @ 47 s
Cửa sổ trượt 60 s :: _ @ 13 s | (t − 60, t] → 26 lỗi ⚠ @ 60 s | _ @ 47 s
= Burst vắt qua ranh giới phút: đếm theo phút chỉ thấy 12 và 14 (dưới ngưỡng 20), cửa sổ trượt kết thúc tại sự kiện cuối thấy đủ 26.
```
"""),
]


def apply(modules):
    """Chèn hình vào body bài học; báo lỗi nếu heading không tồn tại."""
    by_id = {m['id']: m for m in modules}
    for mid, li, heading, fig in FIGS:
        les = by_id[mid]['lessons'][li]
        fig = fig.strip('\n')
        if heading is None:
            les['body'] = fig + '\n\n' + les['body'].lstrip('\n')
            continue
        lines = les['body'].split('\n')
        idx = [i for i, ln in enumerate(lines) if ln.strip() == '### ' + heading]
        assert len(idx) == 1, f'figure heading not found: {mid}.{li} {heading!r}'
        lines.insert(idx[0] + 1, fig)
        les['body'] = '\n'.join(lines)
    return len(FIGS)
