"""Hình minh họa cho lý thuyết, đặt SAU đoạn chữ mà hình vẽ lại.

Mỗi mục: (module id, chỉ số bài học, vị trí, markdown). Vị trí:
  '### Heading'   → cuối phần có heading đó (trước heading kế tiếp)
  'after:<chuỗi>' → ngay sau dòng (duy nhất) chứa chuỗi
  'replace:<chuỗi>' → thay khối ``` (sơ đồ ASCII cũ) chứa chuỗi
  'end'           → cuối bài học

Cú pháp chung trong khối hình (js/vcs_exam.js vẽ thành HTML co giãn):
  "# tiêu đề" (tự đánh số "Hình N –"), "? cách đọc", "= rút ra"
  ```seq     actors: A=Tên;dòng 2 | B=… ; "A -> B : nhãn" (-> gửi, --> trả lời, -x dừng/bị hủy tại B), "why: giải thích mũi tên trên", "note: …"
  ```packet  "Nhãn hàng :: Trường @ kích thước | … :: giải thích hàng" ("_ @ n" = ô trống để canh cột)
  ```steps   mỗi dòng một bước, "a || b" = hai nhánh
  ```topo    thiết bị "💻 Tên ; ghi chú" xen kẽ đường nối "-- tên ; subnet | đầu trái | đầu phải"
"""
import re

FIGS = [
    # ================================================================ Chặng 1
    ('c1-osi', 0, 'replace:[ Ethernet 14B ]', r"""
```packet
# Đóng gói: mỗi tầng bọc thêm một header
? Đọc **từ trên xuống** là chiều gửi: mỗi hàng thêm một header mới ở ngoài cùng. Đọc **từ dưới lên** là chiều nhận: mỗi tầng bóc header của mình. Dòng chữ nhỏ dưới mỗi hàng cho biết tầng đó thêm gì và thiết bị nào đọc tới tầng đó.
Tầng 7 – dữ liệu :: _ @ 14 B | _ @ 20 B | _ @ 20 B | Dữ liệu HTTP @ 1460 B | _ @ 4 B :: Ứng dụng tạo dữ liệu, chưa có header nào. WAF/IPS phải đọc tới đây.
Tầng 4 – segment :: _ @ 14 B | _ @ 20 B | TCP @ 20 B | Dữ liệu HTTP @ 1460 B | _ @ 4 B :: TCP thêm port nguồn/đích, seq, ack. Firewall stateful đọc tới đây.
Tầng 3 – packet :: _ @ 14 B | IPv4 @ 20 B | TCP @ 20 B | Dữ liệu HTTP @ 1460 B | _ @ 4 B :: IP thêm IP nguồn/đích, TTL. Router đọc tới đây.
Tầng 2 – frame :: Ethernet @ 14 B | IPv4 @ 20 B | TCP @ 20 B | Dữ liệu HTTP @ 1460 B | FCS @ 4 B :: Ethernet thêm MAC nguồn/đích ở đầu và FCS kiểm lỗi ở cuối. Switch đọc tới đây.
= IP + TCP + dữ liệu = 20 + 20 + 1460 = 1500 B, đúng bằng MTU Ethernet. Nếu dữ liệu HTTP bị mã hóa TLS, thiết bị không giải mã TLS chỉ thấy được tới hàng Tầng 4.
```
"""),
    ('c1-osi', 1, '### Bước 1 – Máy gửi quyết định: gửi thẳng hay qua gateway?', r"""
```steps
# Áp dụng bước 1 cho PC 192.168.1.10/24 gửi tới Server 172.16.0.50
? Ba ô là ba ý của đoạn trên theo đúng thứ tự. Ô 3 có hai nhánh; ví dụ này rơi vào nhánh **Khác mạng**.
Tính **IP đích AND mask của chính mình**: 172.16.0.50 AND 255.255.255.0 = 172.16.0.0
So với **mạng của mình** 192.168.1.0 ⇒ khác nhau
**Cùng mạng** ⇒ ARP hỏi MAC của chính IP đích, gửi thẳng || **Khác mạng** ⇒ ARP hỏi MAC của gateway 192.168.1.1, gửi frame tới gateway; IP đích trong gói vẫn là 172.16.0.50
= Frame có MAC đích là gateway, còn gói bên trong có IP đích là máy đích. Vì vậy trong bảng của Ví dụ mẫu, MAC đổi qua từng đoạn còn IP giữ nguyên.
```
"""),
    ('c1-osi', 2, '### Phân mảnh IPv4', r"""
```packet
# Trường hợp DF = 0: gói 4000 B đi vào liên kết có MTU 1500
? Hàng trên cùng là gói trước khi tới router; ba hàng dưới là ba mảnh router cắt ra. Nhãn bên trái mỗi mảnh ghi **Fragment Offset** và cờ **MF** như đoạn trên mô tả.
Gói gốc :: IPv4 @ 20 B | Dữ liệu (mở đầu là header UDP) @ 3980 B :: 3980 B lớn hơn 1480 B mà một mảnh chứa được (1500 − 20 B header IP) ⇒ phải cắt.
Mảnh 1 · offset 0 · MF = 1 :: IPv4 @ 20 B | Dữ liệu byte 0 – 1479 (có header UDP) @ 1480 B :: 1480 chia hết cho 8 ✔. Chỉ mảnh này chứa header UDP/TCP ⇒ firewall chỉ thấy port ở mảnh 1.
Mảnh 2 · offset 185 · MF = 1 :: IPv4 @ 20 B | Dữ liệu byte 1480 – 2959 @ 1480 B :: Offset tính theo đơn vị 8 byte: 1480 ÷ 8 = 185. MF = 1 nghĩa là "còn mảnh sau".
Mảnh 3 · offset 370 · MF = 0 :: IPv4 @ 20 B | Dữ liệu byte 2960 – 3979 @ 1020 B :: 2960 ÷ 8 = 370. MF = 0: mảnh cuối, được phép không chia hết cho 8.
= 1480 + 1480 + 1020 = 3980 B. Mỗi mảnh có header IP riêng (cùng giá trị Identification) để máy đích ghép lại đúng gói.
```
"""),
    ('c1-osi', 2, '### Hai hệ quả hay ra đề', r"""
```seq
# Ý 1 – PMTUD hoạt động thế nào và black hole xảy ra ở đâu
? Đọc mũi tên theo số thứ tự từ trên xuống. Mũi tên 2 chính là thông báo "cần phân mảnh" mà ý 1 nói tới; dòng nghiêng giải thích mũi tên ngay phía trên nó.
actors: C=Client | R=Router;MTU chặng sau 1400 | S=Server
C -x R : Gói 1500 B, DF = 1
why: Lớn hơn MTU 1400 mà bị cấm phân mảnh ⇒ router bỏ gói (trường hợp DF = 1 ở phần trên).
R --> C : ICMP type 3 code 4: "cần phân mảnh, MTU = 1400"
why: Firewall nằm giữa chặn toàn bộ ICMP ⇒ bản tin này không tới được Client ⇒ black hole.
C -> S : Gửi lại gói ≤ 1400 B ✓
note: Khi thiếu mũi tên 2, Client cứ gửi lại gói 1500 B. Gói nhỏ (bắt tay TCP, SSH) vẫn qua nên kết nối có vẻ bình thường; tải file lớn thì treo. MSS clamping sửa từ gốc: ép MSS trong gói SYN nhỏ lại để gói không bao giờ vượt 1400 B.
```
"""),
    ('c1-l2', 0, 'after:nghe lén** được traffic', r"""
```steps
# Câu trên tách thành chuỗi nhân quả
? Mỗi ô là một vế của câu "gửi frame MAC giả ⇒ bảng MAC đầy ⇒ flood ⇒ nghe lén". Chặn được ô nào thì chuỗi đứt từ ô đó.
Kẻ tấn công gửi hàng trăm nghìn frame với **MAC nguồn ngẫu nhiên** (`macof`)
Switch học hết các MAC giả ⇒ **bảng MAC (CAM) đầy**, không học thêm được MAC thật
Frame tới MAC chưa học bị **flood ra mọi cổng** ⇒ switch hoạt động như hub
Kẻ tấn công **nghe lén** được traffic của các máy khác trong VLAN
= Port security (cấu hình ngay dưới) chặn ngay từ ô 1: mỗi cổng chỉ được tối đa 2 MAC, nên frame với MAC giả thứ ba trở đi bị xử lý theo chế độ vi phạm.
```
"""),
    ('c1-l2', 1, '### ARP hoạt động thế nào', r"""
```seq
# ARP bình thường (gạch 1–2) và ARP spoofing hai chiều (gạch 4)
? Mũi tên 1–2 là ARP bình thường. Mũi tên 3–4 là kẻ tấn công gửi reply **dù không ai hỏi** – đúng điểm yếu "không có xác thực" ở gạch 4.
actors: A=Nạn nhân;192.168.1.10 · MAC AA | M=Kẻ tấn công;192.168.1.66 · MAC MM | G=Gateway;192.168.1.1 · MAC GG
A -> G : ARP request (broadcast): "Who has 192.168.1.1? Tell 192.168.1.10"
why: Broadcast nên mọi máy trong broadcast domain, kể cả M, đều nhận được.
G --> A : ARP reply (unicast): "192.168.1.1 is at GG" ⇒ A lưu vào ARP cache
M -> A : Reply giả, gửi liên tục: "192.168.1.1 is at MM"
why: A chấp nhận và ghi đè cache: gateway ⇒ MM.
M -> G : Reply giả: "192.168.1.10 is at MM"
why: Gateway ghi đè cache: nạn nhân ⇒ MM.
note: Kết quả: mọi gói giữa A và gateway, cả hai chiều, đều đi qua M (MITM hai chiều). M bật IP forwarding để A không mất mạng nên rất khó phát hiện.
```
"""),
    ('c1-l2', 2, '### VLAN', r"""
```packet
# Cùng một frame trên cổng access và trên cổng trunk
? Hàng trên là frame đi qua **cổng access** (không tag); hàng dưới là chính frame đó khi đi qua **cổng trunk**. So hai hàng để thấy tag 802.1Q được chèn vào đâu.
Trên cổng access :: MAC đích @ 6 B | MAC nguồn @ 6 B | _ @ 4 B | Type @ 2 B | Dữ liệu @ 46–1500 B | FCS @ 4 B :: Không có tag. Frame thuộc native VLAN đi trên trunk cũng trông như thế này.
Trên cổng trunk :: MAC đích @ 6 B | MAC nguồn @ 6 B | Tag 802.1Q @ 4 B | Type @ 2 B | Dữ liệu @ 46–1500 B | FCS @ 4 B :: Tag 4 B nằm ngay sau MAC nguồn: TPID 0x8100 (16 bit) · PCP 3 bit · DEI 1 bit · VID 12 bit.
= VID có 12 bit ⇒ 2¹² = 4096 giá trị; bỏ 0 và 4095 (dành riêng) ⇒ VLAN dùng được là 1 – 4094.
```
"""),
    ('c1-l2', 2, '### Hai kiểu VLAN hopping', r"""
```packet
# Ý 2 – Double tagging: một frame biến đổi qua hai switch
? Ba hàng là **cùng một frame** ở ba thời điểm, theo đường đi: máy tấn công ⇒ Switch 1 ⇒ trunk ⇒ Switch 2. Giả sử native VLAN = 1, máy nạn nhân ở VLAN 20. Dòng chữ nhỏ dưới mỗi hàng giải thích switch vừa làm gì.
① Máy tấn công gửi :: MAC đích + nguồn @ 12 B | Tag ngoài: VLAN 1 (native) @ 4 B | Tag trong: VLAN 20 @ 4 B | Dữ liệu :: Máy tấn công cắm vào cổng thuộc native VLAN 1 và tự chèn 2 tag.
② Switch 1 đẩy lên trunk :: MAC đích + nguồn @ 12 B | _ @ 4 B | Tag trong: VLAN 20 @ 4 B | Dữ liệu :: Tag ngoài là native VLAN, mà native VLAN đi không tag ⇒ Switch 1 bóc tag ngoài. Nó không kiểm tra tag bên trong.
③ Switch 2 nhận từ trunk :: MAC đích + nguồn @ 12 B | _ @ 4 B | _ @ 4 B | Dữ liệu :: Switch 2 coi tag VLAN 20 là tag thật ⇒ bóc ra và đưa frame vào VLAN 20 của nạn nhân.
= Frame đã nhảy từ VLAN 1 sang VLAN 20 mà không qua router. Chỉ đi được một chiều: nạn nhân trả lời thì gói không có đường quay về. Chống: native VLAN là VLAN không máy nào dùng, hoặc `vlan dot1q tag native`.
```
"""),
    ('c1-l2', 3, '### Thuật toán (thi rất hay hỏi)', r"""
```steps
# Ba bước của STP theo đúng thứ tự 1–2–3 ở trên
? Ô 1–3 ứng với ba bước đánh số; ô 4 là kết quả. Mỗi bước chỉ dùng kết quả của bước trước.
Bầu **root bridge**: Bridge ID nhỏ nhất thắng (so **priority** trước, bằng nhau mới so **MAC**)
Mỗi switch **không phải root** chọn 1 **root port**: tổng path cost tới root nhỏ nhất
Mỗi **đoạn mạng** chọn 1 **designated port**: cổng phía gần root hơn
Các cổng còn lại ⇒ **blocking** ⇒ vòng lặp bị cắt
= Ví dụ: SW1 priority 4096, SW2 và SW3 để mặc định 32768 ⇒ SW1 là root dù MAC của SW1 lớn hơn, vì priority được so trước.
```
"""),
    ('c1-ip', 0, 'after:4. Broadcast = network', r"""
```packet
# Làm 4 bước trên với 192.168.10.77/27
? Hai hàng đầu đặt mask và IP thẳng cột theo từng octet; hàng cuối là kết quả. Dòng chữ nhỏ dưới mỗi hàng là bước 1–4 tương ứng.
Mask /27 :: 255 (mạng) @ 8 bit | 255 (mạng) @ 8 bit | 255 (mạng) @ 8 bit | 224 = 111 00000 @ 8 bit :: Bước 1: octet "thú vị" là octet 4 (mask = 224, không phải 255 cũng không phải 0). Bước 2: block = 256 − 224 = 32.
IP :: 192 (mạng) @ 8 bit | 168 (mạng) @ 8 bit | 10 (mạng) @ 8 bit | 77 = 010 01101 @ 8 bit :: Bước 3: bội số lớn nhất của 32 mà ≤ 77 là 64 (các bội số: 0, 32, 64, 96…).
Kết quả :: Địa chỉ mạng .64 @ 1 địa chỉ | Host .65 → .94 @ 30 địa chỉ | Broadcast .95 @ 1 địa chỉ :: Bước 4: broadcast = 64 + 32 − 1 = 95. Host dùng được: 32 − 2 = 30, khớp hàng /27 trong bảng dưới.
= 3 bit đầu của octet 4 (010) thuộc phần mạng, 5 bit sau (01101) là phần host. Đặt hết 5 bit host về 0 ra .64, về 1 ra .95.
```
"""),
    ('c1-ip', 1, '### VLSM – chia subnet theo nhu cầu', r"""
```packet
# Chia 192.168.1.0/24 cho LAN 100 host, LAN 50 host, LAN 25 host và 1 link point-to-point
? Thanh ngang là toàn bộ 256 địa chỉ của /24; độ rộng mỗi ô tỷ lệ với số địa chỉ. Các ô xếp từ trái sang phải đúng thứ tự cấp phát ở bước 3.
192.168.1.0/24 :: /25 · 100 host · .0 – .127 @ 128 | /26 · 50 host · .128 – .191 @ 64 | /27 · 25 host · .192 – .223 @ 32 | /30 · link · .224 @ 4 | Còn trống · .228 – .255 @ 28 :: Bước 1–2: sắp giảm dần rồi chọn prefix: 100 host ⇒ /25 (126 ≥ 100), 50 ⇒ /26 (62), 25 ⇒ /27 (30), link ⇒ /30 (2).
= Bước 3: cấp từ đầu, mạng lớn trước ⇒ các network .0, .128, .192, .224 đều là bội số của block size của chính nó (128, 64, 32, 4), tức là tự căn biên.
```
"""),
    ('c1-route', 0, '### Ba bước quyết định (theo đúng thứ tự)', r"""
```steps
# Ba bước trên áp vào một ví dụ
? Gói tới 10.1.1.5. Bảng có: 10.0.0.0/8 (static), 10.1.1.0/24 (OSPF), 10.1.1.0/24 (RIP). Mỗi ô là một bước 1–3, dòng sau dấu ⇒ là kết quả trong ví dụ.
**Longest prefix match**: cả 3 route đều chứa 10.1.1.5 ⇒ /24 dài hơn /8 ⇒ loại 10.0.0.0/8, dù static có AD 1
**AD**: còn hai route /24 cùng prefix ⇒ OSPF 110 < RIP 120 ⇒ OSPF vào bảng định tuyến
**Metric**: nếu OSPF có hai đường tới 10.1.1.0/24 ⇒ cost nhỏ hơn thắng; bằng nhau ⇒ ECMP
= Sai lầm hay gặp: nghĩ static (AD 1) luôn thắng. AD chỉ được so khi prefix dài bằng nhau.
```
"""),
    ('c1-route', 1, '### Cơ chế', r"""
```steps
# Các trạng thái neighbor OSPF và chỗ hay bị kẹt
? Đi từ trái sang phải là quá trình lên neighbor bình thường. Ô có nét đứt chia đôi: nửa trên là khi mọi thứ đúng, nửa dưới là lý do bị kẹt ở bước đó (lấy từ các gạch đầu dòng ở trên).
**Down → Init**: đã nhận Hello của hàng xóm || Không lên được: lệch subnet/mask, area ID, hello/dead, authentication, stub flag
**2-Way**: thấy Router-ID của mình trong Hello của hàng xóm || Hai DROther dừng ở đây là **bình thường**
**ExStart → Exchange**: chọn master/slave, trao đổi DBD || Kẹt ở đây: **MTU lệch**
**Loading**: xin các LSA còn thiếu
**Full**: LSDB giống nhau, mỗi router tự chạy SPF
```
"""),
    ('c1-transport', 1, '### Bốn quy tắc số học', r"""
```seq
# Kiểm tra bốn quy tắc trên một phiên TCP
? Đọc mũi tên theo số. Dòng nghiêng dưới mũi tên chỉ ra quy tắc nào cho ra con số đó.
actors: C=Client | S=Server
C -> S : SYN · seq = 100
S --> C : SYN-ACK · seq = 5000, ack = 101
why: Quy tắc 1: SYN của client tiêu tốn 1 số ⇒ ack = 100 + 1.
C -> S : ACK · seq = 101, ack = 5001
why: Quy tắc 1 cho SYN của server: 5000 + 1.
C -> S : 200 B dữ liệu · seq = 101, ack = 5001
why: Quy tắc 3: mũi tên 3 là ACK thuần (Len = 0) nên seq vẫn là 101.
S --> C : ACK · seq = 5001, ack = 301
why: Quy tắc 2: 101 + 200 = 301, là byte tiếp theo server mong nhận.
C -> S : 300 B dữ liệu · seq = 301
why: Quy tắc 2 phía client: segment kế tiếp bắt đầu từ 301.
```
"""),
    ('c1-transport', 1, '### Các trường quan trọng', r"""
```packet
# Vị trí các trường vừa học trong 20 byte header TCP
? Một hàng là 20 byte header theo đúng thứ tự trên dây; ô càng rộng, trường càng nhiều byte.
Header TCP :: Port nguồn @ 2 B | Port đích @ 2 B | Seq @ 4 B | Ack @ 4 B | Offset + Cờ @ 2 B | Window @ 2 B | Checksum @ 2 B | Urgent @ 2 B :: 2 + 2 + 4 + 4 + 2 + 2 + 2 + 2 = 20 B. Options (MSS, SACK, Window Scale, Timestamps) nối thêm phía sau, tối đa 40 B, và được khai báo trong gói SYN.
= Seq và Ack mỗi trường 4 byte (32 bit) ⇒ số thứ tự quay vòng sau 4 GB dữ liệu. Window chỉ 2 byte ⇒ tối đa 65 535 B, nên mới cần Window Scale.
```
"""),
    ('c1-transport', 2, 'end', r"""
```steps
# Congestion control: cwnd thay đổi thế nào
? Ứng với ba gạch con của Congestion control ở trên. Ô 3 có hai nhánh tùy cách phát hiện mất gói.
**Slow start**: cwnd tăng gấp đôi mỗi RTT (1 → 2 → 4 → 8 MSS…)
Chạm ngưỡng ssthresh ⇒ **congestion avoidance**: +1 MSS mỗi RTT (tăng tuyến tính)
Mất gói, nhận **3 duplicate ACK** ⇒ fast retransmit, cwnd giảm một nửa rồi tăng tuyến tính tiếp || Mất gói, **hết RTO** ⇒ cwnd về 1 MSS, quay lại slow start
= Bên gửi chỉ được có tối đa min(rwnd, cwnd) byte "đang bay": rwnd do bên nhận quyết định (flow control), cwnd do bên gửi tự điều chỉnh như hình. Thông lượng ≈ window / RTT.
```
"""),
    ('c1-transport', 3, '### Traceroute', r"""
```seq
# Traceroute: TTL tăng dần để lộ từng hop
? Mỗi cặp mũi tên là một lần thử: gửi gói với TTL = n, router thứ n trừ TTL về 0, bỏ gói (✕) và gửi ICMP 11 về nguồn.
actors: P=PC | R1=R1 | R2=R2 | D=Đích
P -x R1 : TTL = 1
why: R1 trừ TTL 1 ⇒ 0 ⇒ bỏ gói.
R1 --> P : ICMP Time Exceeded (type 11) ⇒ hop 1 là R1
P -x R2 : TTL = 2
R2 --> P : ICMP type 11 ⇒ hop 2 là R2
P -> D : TTL = 3 ⇒ tới được đích
D --> P : Port Unreachable 3/3 (Linux gửi UDP 33434+) hoặc Echo Reply (Windows gửi ICMP echo)
note: Hop nào lọc hoặc rate-limit ICMP sẽ hiện `* * *`, nhưng các hop sau vẫn có kết quả – đó không nhất thiết là lỗi.
```
"""),
    ('c1-services', 0, 'after:| 4 | **A**ck', r"""
```seq
# Bốn hàng DORA của bảng trên, khi có Rogue DHCP chen vào
? Mũi tên DISCOVER, OFFER, REQUEST, ACK ứng với bốn hàng của bảng. Ở đây kẻ tấn công (Rogue DHCP) trả OFFER nhanh hơn server thật; nếu không có kẻ tấn công thì REQUEST và ACK đi với server thật.
actors: C=Client;chưa có IP | R=Rogue DHCP;kẻ tấn công | S=DHCP server thật
C -> S : DISCOVER · broadcast, 0.0.0.0:68 → 255.255.255.255:67
why: Là broadcast nên Rogue DHCP cũng nhận được.
R --> C : OFFER giả, đến trước · gateway = DNS = IP kẻ tấn công
S --> C : OFFER thật, đến sau · gateway và DNS đúng
C -> R : REQUEST (broadcast) · chọn offer đến trước
why: Request là broadcast để server thật biết offer của nó không được chọn (hàng 3 của bảng).
R --> C : ACK ⇒ client dùng gateway/DNS giả ⇒ MITM hoặc phishing
note: DHCP snooping: chỉ cổng trusted (nối tới server thật) được gửi OFFER/ACK ⇒ OFFER từ cổng của kẻ tấn công bị drop ngay ở switch.
```
"""),
    ('c1-services', 1, 'after:Lệnh tương ứng:', r"""
```seq
# Câu đầu của phần này vẽ thành 8 mũi tên
? Mũi tên 1 và 8 là client nói với resolver; mũi tên 2–7 là resolver tự đi hỏi từng cấp. `dig +trace` cho thấy đúng các bước 2–7.
actors: C=Client | R=Resolver đệ quy | Root=Root | T=TLD .vn | A=Authoritative
C -> R : www.example.vn? (RD = 1: xin hỏi đệ quy)
R -> Root : www.example.vn?
Root --> R : Referral: hãy hỏi NS của .vn
why: Root không biết IP, chỉ chỉ đường xuống cấp dưới.
R -> T : www.example.vn?
T --> R : Referral: hãy hỏi NS của example.vn
R -> A : www.example.vn?
A --> R : A 203.0.113.10 (AA = 1, TTL 300)
why: Chỉ authoritative trả lời chính thức (cờ AA).
R --> C : 203.0.113.10 – resolver lưu cache 300 s
note: Trong 300 s sau, resolver trả lời ngay từ cache, bỏ qua bước 2–7. Cache poisoning nhắm vào bước 7: gói trả lời giả đoán đúng Transaction ID (16 bit) và port nguồn ⇒ mọi client dùng bản ghi giả tới khi hết TTL.
```
"""),
    ('c1-services', 2, '### Ba loại NAT', r"""
```seq
# PAT (gạch thứ ba): nhiều máy dùng chung một IP public, phân biệt bằng port
? Đọc mũi tên theo số và để ý phần IP:port: chỉ router PAT sửa nó, hai đầu không biết gì.
actors: P=PC;192.168.1.10 | N=Router PAT;IP public 203.0.113.5 | W=Web server;198.51.100.20
P -> N : src 192.168.1.10:51000 → dst 198.51.100.20:443
N -> W : src 203.0.113.5:40001 → dst 198.51.100.20:443
why: Router ghi vào bảng NAT (conntrack): 192.168.1.10:51000 ⇔ 203.0.113.5:40001.
W --> N : dst 203.0.113.5:40001
N --> P : dst 192.168.1.10:51000
why: Tra bảng NAT theo port 40001 để biết trả về máy nội bộ nào.
note: Hệ quả khi điều tra: log của Web chỉ có 203.0.113.5. Muốn biết máy nội bộ nào, phải có log NAT ghi cả thời điểm và port (40001).
```
"""),
    ('c1-acl', 0, 'after:**out**: lọc gói **đi ra**', r"""
```steps
# Quy tắc 1–2 áp vào một gói cụ thể
? ACL có hai dòng: 10 `deny tcp any host 10.0.0.5 eq 22`, 20 `permit tcp any any eq 80`. Theo dõi gói TCP tới 10.0.0.5 cổng 443 đi qua từng ô.
Dòng 10: cổng 443 ≠ 22 ⇒ không khớp ⇒ xét dòng tiếp
Dòng 20: cổng 443 ≠ 80 ⇒ không khớp ⇒ xét dòng tiếp
Dòng ẩn `deny any` (quy tắc 2) ⇒ **gói bị chặn**
= Gói khớp dòng nào thì dừng ngay ở dòng đó (quy tắc 1). Vì vậy rule cụ thể phải đặt trước rule tổng quát: rule tổng quát đặt trước sẽ "nuốt" gói trước khi tới rule cụ thể.
```
"""),
    # ================================================================ Chặng 2
    ('s2-firewall', 1, 'replace:Gói vào ─►', r"""
```steps
# Đường đi của một gói qua netfilter
? Đọc từ ô 1. Tới ô 3 gói rẽ vào một trong hai nhánh, tùy đích có phải chính máy này không. Trong mỗi ô, các bảng (raw, mangle, nat, filter) được xử lý theo thứ tự ghi.
Gói vào: **PREROUTING** · raw → (conntrack) → mangle → nat (**DNAT**)
**Định tuyến**: IP đích (đã DNAT) có phải chính máy này?
Có ⇒ filter **INPUT** ⇒ tiến trình trên máy || Không ⇒ filter **FORWARD** ⇒ đi tiếp
(nhánh FORWARD) **POSTROUTING** · nat (**SNAT / MASQUERADE**) ⇒ ra interface
= Gói do chính máy tạo đi đường khác: OUTPUT (raw/mangle/nat/filter) ⇒ POSTROUTING ⇒ ra. DNAT nằm ở ô 1, trước định tuyến, nên rule FORWARD phải viết theo IP nội bộ sau khi DNAT.
```
"""),
    ('s2-attacks', 0, 'after:| UDP `-sU`', r"""
```seq
# Hàng SYN `-sS` của bảng trên, vẽ thành mũi tên
? Ba lần thử ứng với ba cột của hàng SYN: **Cổng mở**, **Cổng đóng**, **Bị lọc**.
actors: A=Máy quét | T=Máy đích
A -> T : SYN tới cổng 22
T --> A : SYN/ACK ⇒ cổng MỞ
A -> T : RST – không hoàn tất bắt tay
why: Connect scan `-sT` thì khác: gửi ACK để bắt tay đủ rồi mới RST/ACK, nên ứng dụng ghi log được kết nối.
A -> T : SYN tới cổng 23
T --> A : RST/ACK ⇒ cổng ĐÓNG
A -x T : SYN tới cổng 445
why: Firewall drop ⇒ không có phản hồi, hoặc nhận ICMP 3/13 ⇒ BỊ LỌC.
```
"""),
    ('s2-attacks', 2, '### SYN flood và SYN cookies', r"""
```seq
# Gạch 1: SYN flood làm đầy backlog
? Mũi tên 1–2 là hàng nghìn lần lặp lại; mũi tên 3 là hậu quả với client thật. Khung vàng cuối là cách SYN cookies (gạch 2) cắt chuỗi này.
actors: A=Kẻ tấn công;IP nguồn giả | S=Server;backlog | U=Client thật
A -> S : SYN (nguồn giả #1, #2, … hàng nghìn gói/giây)
why: Mỗi SYN tạo một entry nửa mở SYN_RECV trong backlog.
S --> A : SYN/ACK gửi tới các IP giả – không ai trả ACK ⇒ entry nằm chờ tới timeout
U -x S : SYN thật
why: Backlog đầy ⇒ SYN thật bị drop.
note: SYN cookies: server không lưu entry nào; nó mã hóa timestamp, chỉ số MSS và hash(4-tuple, secret) vào ISN của SYN/ACK. Chỉ client thật mới gửi lại ACK với ack = ISN + 1 ⇒ server kiểm tra cookie hợp lệ rồi mới tạo kết nối.
```
"""),
    ('s2-attacks', 2, 'after:**BAF** (Bandwidth', r"""
```seq
# Gạch 1–2: reflection và hệ số khuếch đại BAF
? Mũi tên 1 nhỏ, mũi tên 2 lớn. Tỷ lệ giữa hai kích thước chính là BAF.
actors: A=Kẻ tấn công | R=Reflector;DNS resolver mở | V=Nạn nhân
A -> R : Request 60 B · IP nguồn giả = IP nạn nhân
why: Reflector tin IP nguồn nên gửi câu trả lời "về" nạn nhân.
R -> V : Phản hồi 3 000 B ⇒ BAF = 3000 / 60 = 50
note: Lặp lại qua hàng nghìn reflector: 100 Mbps request × BAF 50 ≈ 5 Gbps đổ về nạn nhân. Trong PCAP của nạn nhân thấy port nguồn là 53/123/1900/11211, gói lớn, rất nhiều nguồn khác nhau.
```
"""),
    ('s2-attacks', 3, '### Lọc càng sớm càng tốt', r"""
```steps
# Các hàng của bảng trên, xếp theo đường traffic từ Internet vào
? Ô 1 xa máy chủ nhất, ô 5 là chính ứng dụng. Sau dấu ⇒ là loại tấn công lớp đó xử lý tốt (cột cuối của bảng).
**ISP / upstream**: RTBH, Flowspec ⇒ volumetric khi uplink đã nghẽn
**Scrubbing center**: lọc sạch rồi trả traffic về ⇒ volumetric + protocol
**Biên**: ACL, SYN proxy, giới hạn conntrack ⇒ protocol
**CDN / WAF / reverse proxy**: challenge, rate-limit L7 ⇒ application
**Ứng dụng**: cache, circuit breaker ⇒ endpoint tốn tài nguyên
= Càng gần ô 1, càng chặn được lưu lượng lớn trước khi nó làm nghẽn đường truyền. Càng gần ô 5, càng hiểu ngữ cảnh ứng dụng. Lộ IP origin thì kẻ tấn công đi thẳng vào ô 3, bỏ qua ô 4.
```
"""),
    ('s2-ids-waf', 0, 'after:| Rủi ro |', r"""
```topo
# Hàng "Vị trí" của bảng trên: IPS nằm trên đường đi, IDS chỉ nhận bản sao
? Traffic thật đi theo đường nối từ trái sang phải và xuyên qua IPS. IDS không nằm trên đường này: nó chỉ nhận bản sao từ cổng SPAN/TAP của switch.
🌐 Internet
-- traffic thật | |
🛡️ IPS ; inline: drop / reset được
-- traffic đã lọc | |
🔀 Switch ; cổng SPAN/TAP ⇒ 👁 IDS nhận bản sao
-- | |
🖥️ Server
= IPS hỏng hoặc báo nhầm thì traffic thật bị chặn (hàng "Rủi ro"). IDS hỏng thì chỉ mất cảnh báo, dịch vụ vẫn chạy.
```
"""),
    ('s2-crypto', 1, '### TLS 1.2 và TLS 1.3', r"""
```seq
# Bắt tay TLS 1.3 – nhìn thấy các hàng của bảng trên
? Đọc mũi tên theo số. Dòng nghiêng chỉ ra hàng nào của bảng được thể hiện ở mũi tên đó.
actors: C=Client | S=Server
C -> S : ClientHello · SNI (bản rõ), cipher suites, key_share (ECDHE tạm thời)
why: Client gửi luôn phần khóa DH ngay gói đầu ⇒ hàng "Số vòng bắt tay": 1-RTT.
S --> C : ServerHello · key_share + {Certificate, CertificateVerify, Finished} đã mã hóa
why: Hai bên đã tính được khóa ⇒ chứng chỉ gửi đi được mã hóa (hàng "Chứng chỉ server").
C -> S : {Finished} + dữ liệu ứng dụng
note: Khóa phiên sinh từ cặp ECDHE tạm thời và bị xóa sau phiên ⇒ forward secrecy: lộ private key server sau này cũng không giải mã được capture cũ. Muốn đọc capture phải có SSLKEYLOGFILE.
```
"""),
    ('s2-crypto', 2, '### Thành phần của IPsec', r"""
```packet
# Gạch cuối: transport mode và tunnel mode bọc gói khác nhau thế nào
? Hàng trên là gói gốc; hai hàng dưới là gói sau khi ESP xử lý. Phần có chữ "(mã hóa)" là phần người nghe lén không đọc được.
Gói gốc :: _ @ 20 B | _ @ 8 B | IP gốc @ 20 B | TCP + dữ liệu @ 1000 B | _ @ 16 B :: Gói host A gửi host B.
Transport mode :: _ @ 20 B | IP gốc @ 20 B | ESP header @ 8 B | TCP + dữ liệu (mã hóa) @ 1000 B | ESP trailer + ICV @ 16 B :: Giữ nguyên header IP gốc, chỉ bảo vệ payload ⇒ vẫn thấy IP thật của hai host (host-to-host).
Tunnel mode :: IP mới (2 gateway) @ 20 B | ESP header @ 8 B | IP gốc (mã hóa) @ 20 B | TCP + dữ liệu (mã hóa) @ 1000 B | ESP trailer + ICV @ 16 B :: Thêm header IP mới của hai gateway, mã hóa cả IP gốc ⇒ giấu địa chỉ nội bộ (site-to-site).
= ESP header = SPI 4 B + sequence 4 B. Tunnel mode tốn thêm khoảng 50–73 B ⇒ dễ gặp lỗi MTU/MSS. AH không đi qua NAT được vì nó xác thực cả header IP mà NAT phải sửa.
```
"""),
    # ================================================================ Chặng 3
    ('a3-pcap', 2, '### Quy trình 5 bước (đừng đọc từ gói số 1!)', r"""
```steps
# Năm bước trên: đi từ rộng đến hẹp
? Mỗi ô là một bước đánh số ở trên, kèm câu hỏi cần trả lời ở bước đó.
**Tổng quan** · Protocol Hierarchy: giao thức nào chiếm tỷ lệ bất thường?
**Ai nói nhiều** · Conversations/Endpoints: IP nào chạm nhiều cổng, nhiều host? Phiên nào dài, nhiều byte?
**Khoanh vùng** · display filter theo giả thuyết vừa đặt
**Timeline** (UTC): hành vi bắt đầu và kết thúc lúc nào?
**Kết luận**: số frame, giờ, IP, cổng, payload cụ thể
= Đọc từ gói số 1 là đi ngược chiều: thấy chi tiết trước khi biết chi tiết nào quan trọng.
```
"""),
    ('a3-log', 3, '### Nối chuỗi', r"""
```steps
# Kill chain ở ý 2, kèm nguồn log để tìm từng mắt xích
? Năm ô là các bước kill chain theo thứ tự thời gian. Sau dấu · là log nào chứa bằng chứng và dấu hiệu cần tìm (ý 1 và ý 3).
**Trinh sát** · web log: hàng loạt 404, User-Agent của scanner
**Khai thác** · web log: payload trong request, status 200, size lớn bất thường
**Lấy credential, truy cập** · auth.log: `Accepted password` từ cùng IP
**Leo thang, duy trì** · auth.log: `sudo` lệnh thoát shell, `useradd` UID 0, SSH key, cron
**Hành động** · firewall log: lưu lượng ra lớn (exfiltration)
= Các ô được nối với nhau bằng cùng IP và thời gian liền kề, sau khi đã quy đổi tất cả log về cùng múi giờ.
```
"""),
    # ================================================================ Chặng 4
    ('r4-code', 1, 'after:3. **Sanitizer**', r"""
```steps
# Ba khái niệm trên xếp theo đường đi của dữ liệu
? Dữ liệu đi từ ô 1 qua ô 2 tới ô 3. Ô 2 có hai nhánh: sanitizer đúng loại hoặc không (xem bảng ngay dưới).
**Source**: dữ liệu kẻ tấn công kiểm soát được – query, body, header, cookie, tên file, dữ liệu đọc từ DB
**Sanitizer** đúng loại (tham số hóa, allowlist, `realpath`…) ⇒ an toàn || Không có hoặc sai loại (blacklist, `replace` một lượt, regex thiếu neo) ⇒ **lỗ hổng**
**Sink**: SQL, shell, đường dẫn file, URL fetch, HTML – nơi dữ liệu gây hại
= Cách trình bày bài (dòng cuối của phần này) đi đúng theo hình: chỉ ra source ⇒ sink ⇒ vì sao sanitizer không đạt ⇒ payload ⇒ bản vá.
```
"""),
    ('r4-infra', 0, '### Khái niệm', r"""
```topo
# Gạch cuối: vì sao backend chỉ thấy IP của proxy
? Nhìn IP nguồn ghi dưới mỗi đoạn dây: đoạn thứ hai do proxy mở kết nối mới, nên IP nguồn đổi thành IP của proxy.
💻 Client ; 203.0.113.7
-- HTTPS | src 203.0.113.7 | TLS kết thúc tại proxy
⚖️ Reverse proxy ; Nginx / HAProxy
-- HTTP nội bộ | src 10.0.0.5 ; thêm X-Forwarded-For: 203.0.113.7 | Backend thấy kết nối từ 10.0.0.5
🖥️ Backend
= Backend lấy IP thật từ X-Forwarded-For, nhưng chỉ khi kết nối đến từ proxy đã biết (`set_real_ip_from`). Nếu tin mọi nguồn, kẻ tấn công gửi thẳng kèm `X-Forwarded-For` giả để né rate-limit.
```
"""),
    ('r4-design', 0, '### Nguyên tắc', r"""
```topo
# Defense in depth và segmentation trên một sơ đồ
? Mỗi thiết bị/vùng là một lớp phòng thủ (defense in depth). Chữ trên dây là thứ duy nhất được phép đi qua ranh giới giữa hai vùng; mọi thứ khác bị từ chối mặc định (segmentation).
🌐 Internet
-- Anti-DDoS ; CDN / WAF | |
🧱 DMZ ; reverse proxy
-- chỉ 443 | |
⚙️ Vùng ứng dụng
-- chỉ 5432 | |
🗄️ Vùng DB
= Kẻ tấn công chiếm được DMZ vẫn chỉ nói chuyện được với vùng ứng dụng qua 443, không chạm trực tiếp DB. Vùng quản trị (SSH, vCenter) tách riêng, truy cập qua VPN + MFA.
```
"""),
    # ================================================================ Chặng 5
    ('p5-auto', 0, 'after:Mỗi phần tử vào và ra deque', r"""
```packet
# Ví dụ trong bài toán, đặt lên trục thời gian 10:00:00 → 10:02:00
? Ba hàng dùng chung một trục 120 giây; độ rộng ô tỷ lệ với số giây. Giả sử ngưỡng N = 20 lỗi.
Đếm theo phút cố định :: 10:00 → 12 lỗi @ 60 s | 10:01 → 14 lỗi @ 60 s :: Cả hai phút đều dưới 20 ⇒ không cảnh báo, tức là bỏ sót.
Lỗi xảy ra thật :: _ @ 47 s | 26 lỗi từ 10:00:47 tới 10:01:13 @ 26 s | _ @ 47 s :: Burst vắt qua ranh giới phút 10:01:00.
Cửa sổ trượt tại lỗi cuối (t = 10:01:13) :: _ @ 13 s | (t − 60, t] = (10:00:13, 10:01:13] → 26 lỗi @ 60 s | _ @ 47 s :: Cửa sổ chứa đủ 26 lỗi > 20 ⇒ phát hiện được.
= Cửa sổ trượt "đi theo" từng sự kiện nên không có ranh giới cố định để burst vắt qua. Đó là điều đoạn code deque ở trên làm.
```
"""),
]

FIG_RE = re.compile(r'^```(seq|packet|steps|topo)\s*$')


def _insert(lines, idx, fig):
    block = [''] + fig.split('\n') + ['']
    lines[idx:idx] = block


def _number(text, start):
    """Đánh số "Hình N –" cho mọi khối hình trong text, trả về (text mới, số kế tiếp)."""
    lines, n, i = text.split('\n'), start, 0
    while i < len(lines):
        if FIG_RE.match(lines[i]):
            j = i + 1
            while j < len(lines) and not lines[j].startswith('```'):
                if lines[j].startswith('# '):
                    lines[j] = f'# Hình {n} – {lines[j][2:]}'
                    break
                j += 1
            else:
                lines.insert(i + 1, f'# Hình {n}')
            n += 1
        i += 1
    return '\n'.join(lines), n


def apply(modules):
    """Chèn hình vào bài học theo vị trí, rồi đánh số hình trong từng bài."""
    by_id = {m['id']: m for m in modules}
    for mid, li, where, fig in FIGS:
        les = by_id[mid]['lessons'][li]
        fig = fig.strip('\n')
        lines = les['body'].split('\n')
        if where == 'end':
            _insert(lines, len(lines), fig)
        elif where.startswith('### '):
            hs = [k for k, ln in enumerate(lines) if ln.strip() == where]
            assert len(hs) == 1, f'heading not found: {mid}.{li} {where!r}'
            nxt = next((k for k in range(hs[0] + 1, len(lines)) if lines[k].startswith('### ')), len(lines))
            while nxt > hs[0] + 1 and not lines[nxt - 1].strip():
                nxt -= 1
            _insert(lines, nxt, fig)
        elif where.startswith('after:'):
            key = where[6:]
            hs = [k for k, ln in enumerate(lines) if key in ln]
            assert len(hs) == 1, f'anchor not unique: {mid}.{li} {key!r} {len(hs)}'
            _insert(lines, hs[0] + 1, fig)
        elif where.startswith('replace:'):
            key = where[8:]
            hs = [k for k, ln in enumerate(lines) if key in ln]
            assert len(hs) == 1, f'replace anchor: {mid}.{li} {key!r}'
            a = max(k for k in range(hs[0]) if lines[k].startswith('```'))
            b = next(k for k in range(hs[0], len(lines)) if lines[k].startswith('```'))
            lines[a:b + 1] = fig.split('\n')
        else:
            raise ValueError(where)
        les['body'] = '\n'.join(lines)
    for m in modules:
        for les in m['lessons']:
            les['body'], n = _number(les['body'], 1)
            if les.get('example'):
                les['example'], _ = _number(les['example'], n)
    return len(FIGS)
