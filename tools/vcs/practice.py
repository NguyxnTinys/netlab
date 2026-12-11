# -*- coding: utf-8 -*-
"""Bộ luyện tập có hướng dẫn (lý thuyết + bài tập + tư duy giải) cho thi VCS Network Security.

Mỗi module: theory (markdown) + items. Item mở rộng so với đề thi:
  hints: [md, ...]  – gợi ý từng bước
  think: md         – tư duy giải (hiện sau khi kiểm tra)
  data:  {title, filename, text} – dữ liệu mẫu có trình xem/lọc regex
  pycode: starter, tests (Python, chạy bằng Pyodide), solution
Sinh ra: js/vcs_practice_data.js  (gọi từ build_vcs_exam.py)
"""
import base64
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'solutions'))


def M(mid, part, icon, title, minutes, theory, items, gaps=''):
    return {'id': mid, 'part': part, 'icon': icon, 'title': title, 'minutes': minutes, 'theory': theory,
            'items': items, 'gaps': gaps}


def mcq(iid, q, options, think, hints=(), data=None):
    return {'type': 'mcq', 'id': iid, 'q': q, 'options': options, 'answer': 0, 'think': think,
            'hints': list(hints), 'data': data}


def inp(iid, q, accept, answer, think, hints=(), data=None, placeholder=''):
    return {'type': 'input', 'id': iid, 'q': q, 'accept': accept, 'answerText': answer, 'think': think,
            'hints': list(hints), 'data': data, 'placeholder': placeholder}


def short(iid, q, model, think, hints=(), data=None):
    return {'type': 'short', 'id': iid, 'q': q, 'model': model, 'think': think, 'hints': list(hints), 'data': data}


def codebug(iid, q, lang, code, bug, ok, model, think, hints=()):
    return {'type': 'codebug', 'id': iid, 'q': q, 'lang': lang, 'code': code.strip('\n'), 'bugLines': bug,
            'okLines': ok, 'model': model, 'think': think, 'hints': list(hints)}


def pycode(iid, q, starter, tests, solution, think, hints=()):
    return {'type': 'pycode', 'id': iid, 'q': q, 'starter': starter.strip('\n') + '\n', 'tests': tests.strip('\n'),
            'solution': solution.strip('\n'), 'think': think, 'hints': list(hints)}


def data(title, filename, text):
    return {'title': title, 'filename': filename, 'mime': 'text/plain', 'text': text.strip('\n') + '\n'}


R = lambda *v: [{'t': 'regex', 'v': x} for x in v]
C = lambda *v: [{'t': 'contains', 'v': x} for x in v]
E = lambda *v: [{'t': 'exact', 'v': x} for x in v]
S = lambda v: [{'t': 'set', 'v': v}]

THINK_FORMAT = 'Kết luận → Bằng chứng → Nguyên nhân & Khắc phục'

# ======================================================================
# P1 – ôn nhanh nền tảng
# ======================================================================
P1 = M('p1-core', 'p1', '🧱', 'Ôn nhanh nền tảng: TCP/IP, định tuyến, Linux, TLS', 15, """
### Bản đồ trạng thái TCP cần thuộc
| Tình huống | Gói | Ý nghĩa |
|---|---|---|
| Mở kết nối | SYN → SYN/ACK → ACK | SYN và FIN đều tiêu tốn 1 số Seq |
| Đóng êm | FIN → ACK → FIN → ACK | Bên **chủ động** đóng giữ **TIME_WAIT** 2×MSL |
| Hủy ngang | RST | Không ACK, không TIME_WAIT, buffer bị bỏ |
| Cổng đóng | SYN → RST/ACK | Cổng bị DROP: **không phản hồi** (timeout) |
| Bên nhận chậm | Window=0 | Flow control (rwnd) – khác congestion control (cwnd) |

### Định tuyến & chuyển mạch (hay bị hỏi "vì sao")
- **OSPF**: link-state, chọn đường theo **cost** (= reference bandwidth / bandwidth), hội tụ nhanh, chia **area** (area 0 backbone). Neighbor phải khớp hello/dead timer, area, subnet, MTU.
- **BGP**: path-vector giữa các AS; chọn đường theo weight → local-pref → AS-path ngắn → … Dùng điều hướng DDoS: **RTBH** (blackhole /32), **Flowspec** (đẩy rule lọc), **diversion** sang scrubbing.
- **STP**: chống loop L2; bảo vệ bằng **BPDU Guard** (cổng access), **Root Guard**. **VLAN 802.1Q** chèn 4 byte, VLAN ID 12 bit.
- Định tuyến chọn **longest prefix match** trước, sau đó mới tới administrative distance và metric.

### Linux: câu hỏi "lệnh nào"
`ss -tulpn` (cổng listen + PID) · `ss -s` (tổng hợp socket) · `ip -br a`, `ip r get 8.8.8.8` (đi ra interface nào) · `mtr -rwzc 100` · `dig +trace` · `curl -v -w` · `conntrack -S` · `sar -n DEV 1` (pps) · `/proc/<pid>/exe`.

### TLS & mật mã – 3 câu "bẫy" kinh điển
- Base64 là **encoding**, không phải mã hóa. JWT (JWS) **chỉ ký**, payload đọc được.
- TLS 1.3 bắt buộc forward secrecy → có private key của server cũng **không giải mã thụ động** được.
- Mật khẩu: **Argon2id/bcrypt + salt**; SHA-256 an toàn về collision nhưng **quá nhanh** để lưu mật khẩu.
""", [
    mcq('a1', 'Router có các route `10.0.0.0/8` (OSPF, cost 10) và `10.1.0.0/16` (static, AD 1) và `10.1.2.0/24` (OSPF, cost 50). Gói tới `10.1.2.7` đi theo route nào?',
        ['`10.1.2.0/24` – longest prefix match được xét trước, AD/metric chỉ so khi prefix bằng nhau',
         '`10.1.0.0/16` – static có AD = 1 nhỏ nhất nên luôn được ưu tiên trước OSPF',
         '`10.0.0.0/8` – OSPF cost 10 nhỏ hơn cost 50 nên là đường tốt nhất tới đích',
         'Cân bằng tải giữa ba route vì cả ba đều chứa địa chỉ đích 10.1.2.7'],
        'Thứ tự quyết định: **(1) prefix dài nhất** → (2) administrative distance (giữa các nguồn route có **cùng** prefix) → (3) metric (trong cùng giao thức). Bẫy hay gặp: nghĩ AD quyết định trước.',
        ['Router xét gì đầu tiên khi có nhiều route chứa cùng địa chỉ đích?']),
    mcq('a2', 'Hai router OSPF nối trực tiếp nhưng **không lên neighbor** (kẹt ở trạng thái INIT/EXSTART). Nguyên nhân nào **không** gây ra hiện tượng này?',
        ['Hai router có router-id khác nhau và quảng bá các mạng LAN khác nhau',
         'Hello/Dead interval cấu hình khác nhau giữa hai đầu của cùng đường link',
         'Hai interface nằm khác area hoặc khác subnet trên cùng đường kết nối',
         'MTU hai đầu lệch nhau khiến quá trình trao đổi DBD bị kẹt ở EXSTART'],
        'Router-id **phải khác nhau** (trùng mới lỗi) và quảng bá mạng khác nhau là bình thường. Điều kiện để lên neighbor: cùng subnet, area, hello/dead, authentication, stub flag; MTU lệch → kẹt EXSTART/EXCHANGE.',
        ['Câu hỏi phủ định: tìm điều kiện **bình thường**.']),
    inp('a3', 'Client gửi SYN với Seq=7000, server trả SYN/ACK với Seq=300. Client gửi 100 byte dữ liệu ngay sau ACK. Gói dữ liệu đó có **Seq** bằng bao nhiêu?',
        R(r'^\D*7001\D*$'), '7001',
        'SYN tiêu tốn 1 → byte dữ liệu đầu tiên mang Seq = ISN+1 = 7001 (gói ACK thuần trước đó cũng có Seq 7001 vì không mang dữ liệu). Gói tiếp theo sẽ là 7101.',
        ['ACK thuần (Len=0) không làm tăng Seq.'], placeholder='số'),
    mcq('a4', 'Vì sao firewall **stateful** cho phép gói trả về của kết nối HTTPS do máy nội bộ mở mà không cần rule "cho phép vào cổng ngẫu nhiên"?',
        ['Nó lưu state (5-tuple, trạng thái TCP) trong bảng conntrack và tự cho phép gói thuộc kết nối ESTABLISHED',
         'Nó luôn cho phép mọi gói có cờ ACK đi vào, vì ACK chứng tỏ gói thuộc một kết nối hợp lệ',
         'Nó dựa vào cổng nguồn 443 của gói trả về, mọi gói từ cổng 443 đều được coi là an toàn',
         'Nó mở tạm thời toàn bộ dải cổng 32768–60999 trong 60 giây sau mỗi kết nối đi ra ngoài'],
        'Phương án 2 là cách **stateless ACL** "established" cũ – bị **ACK scan/ACK flood** lợi dụng. Phương án 3 là lỗ hổng kinh điển (attacker đặt source port 443/53). Stateful kiểm tra gói khớp với entry conntrack (và Seq trong cửa sổ).',
        ['Stateful nghĩa là firewall nhớ được điều gì?']),
])

# ======================================================================
# P2 – PCAP
# ======================================================================
SCAN_TXT = """
No.    Time (UTC)       Source          Destination     Proto    Len    Info
1      09:00:01.000100  172.20.1.50     172.20.1.10     TCP      74     52144 → 21 [SYN] Seq=0 Win=64240 Len=0
2      09:00:01.000400  172.20.1.10     172.20.1.50     TCP      54     21 → 52144 [RST, ACK] Seq=0 Ack=1 Win=0 Len=0
3      09:00:01.004100  172.20.1.50     172.20.1.10     TCP      74     52146 → 22 [SYN] Seq=0 Win=64240 Len=0
4      09:00:01.004300  172.20.1.10     172.20.1.50     TCP      74     22 → 52146 [SYN, ACK] Seq=0 Ack=1 Win=65160 Len=0
5      09:00:01.004400  172.20.1.50     172.20.1.10     TCP      66     52146 → 22 [ACK] Seq=1 Ack=1 Win=502 Len=0
6      09:00:01.004600  172.20.1.50     172.20.1.10     TCP      66     52146 → 22 [RST, ACK] Seq=1 Ack=1 Win=502 Len=0
7      09:00:01.008200  172.20.1.50     172.20.1.10     TCP      74     52147 → 23 [SYN] Seq=0 Win=64240 Len=0
8      09:00:01.008500  172.20.1.10     172.20.1.50     TCP      54     23 → 52147 [RST, ACK] Seq=0 Ack=1 Win=0 Len=0
9      09:00:01.012300  172.20.1.50     172.20.1.10     TCP      74     52149 → 80 [SYN] Seq=0 Win=64240 Len=0
10     09:00:01.012500  172.20.1.10     172.20.1.50     TCP      74     80 → 52149 [SYN, ACK] Seq=0 Ack=1 Win=65160 Len=0
11     09:00:01.012600  172.20.1.50     172.20.1.10     TCP      66     52149 → 80 [ACK] Seq=1 Ack=1 Win=502 Len=0
12     09:00:01.012800  172.20.1.50     172.20.1.10     TCP      66     52149 → 80 [RST, ACK] Seq=1 Ack=1 Win=502 Len=0
13     09:00:01.016400  172.20.1.50     172.20.1.10     TCP      74     52150 → 443 [SYN] Seq=0 Win=64240 Len=0
14     09:00:01.016600  172.20.1.10     172.20.1.50     TCP      54     443 → 52150 [RST, ACK] Seq=0 Ack=1 Win=0 Len=0
15     09:00:01.020500  172.20.1.50     172.20.1.10     TCP      74     52152 → 3389 [SYN] Seq=0 Win=64240 Len=0
16     09:00:02.021000  172.20.1.50     172.20.1.10     TCP      74     52152 → 3389 [SYN] Seq=0 Win=64240 Len=0  [TCP Retransmission]
17     09:00:01.024700  172.20.1.50     172.20.1.10     TCP      74     52153 → 8080 [SYN] Seq=0 Win=64240 Len=0
18     09:00:01.024900  172.20.1.10     172.20.1.50     TCP      74     8080 → 52153 [SYN, ACK] Seq=0 Ack=1 Win=65160 Len=0
19     09:00:01.025000  172.20.1.50     172.20.1.10     TCP      66     52153 → 8080 [ACK] Seq=1 Ack=1 Win=502 Len=0
20     09:00:01.025200  172.20.1.50     172.20.1.10     TCP      66     52153 → 8080 [RST, ACK] Seq=1 Ack=1 Win=502 Len=0
"""

P2A = M('p2-pcap', 'p2', '🦈', 'Đọc PCAP: quy trình, bộ lọc & nhận diện kiểu quét', 25, """
### Quy trình 5 bước khi mở một PCAP (đừng đọc từ gói số 1!)
1. **Tổng quan:** *Statistics → Capture File Properties* (thời gian, số gói) và *Protocol Hierarchy* (giao thức lạ? DNS/ICMP chiếm tỷ lệ cao bất thường?).
2. **Ai nói nhiều nhất:** *Statistics → Conversations / Endpoints* – sắp theo Packets, Bytes, **Duration**. Một IP nói với rất nhiều cổng/host = scan; một phiên kéo dài/nhiều byte = phiên đáng chú ý.
3. **Khoanh vùng bằng bộ lọc** theo giả thuyết (bảng dưới).
4. **Dựng dòng thời gian:** đổi *View → Time Display Format → UTC Date and Time*, ghi mốc bắt đầu/kết thúc.
5. **Kết luận + bằng chứng:** số gói/khung giờ/IP/cổng/payload cụ thể – không viết "có dấu hiệu tấn công" chung chung.

### Ma trận nhận diện kiểu quét (Nmap)
| Kiểu | Probe | Cổng mở | Cổng đóng | Dấu hiệu nhận ra |
|---|---|---|---|---|
| SYN `-sS` | SYN | SYN/ACK → máy quét gửi **RST** | RST/ACK | Không có ACK hoàn tất; cổng nguồn thường cố định; Win=1024 |
| Connect `-sT` | SYN | SYN/ACK → **ACK** → RST/ACK | RST/ACK | Bắt tay đủ; cổng nguồn **tăng dần**; ứng dụng có log kết nối |
| FIN / NULL / Xmas | FIN / không cờ / FIN+PSH+URG | **Không phản hồi** | RST | Windows trả RST mọi cổng → không tin cậy |
| ACK `-sA` | ACK | RST (unfiltered) | RST (unfiltered) | Dò rule firewall, không phân biệt mở/đóng |
| UDP `-sU` | UDP | Có/không phản hồi | **ICMP port unreachable** | Chậm, nhiều ICMP type 3 code 3 |
| Bị lọc (filtered) | bất kỳ | – | – | **Không phản hồi** hoặc ICMP admin-prohibited, kèm retransmission |

### Display filter (Wireshark) vs Capture filter (tcpdump/BPF)
| Mục đích | Display filter | Capture filter (BPF) |
|---|---|---|
| Chỉ SYN | `tcp.flags.syn==1 && tcp.flags.ack==0` | `'tcp[tcpflags] & (tcp-syn|tcp-ack) == tcp-syn'` |
| SYN/ACK | `tcp.flags.syn==1 && tcp.flags.ack==1` | `'tcp[13] & 18 == 18'` |
| RST | `tcp.flags.reset==1` | `'tcp[tcpflags] & tcp-rst != 0'` |
| Một host | `ip.addr==10.0.0.5` | `host 10.0.0.5` |
| DNS | `dns` | `port 53` |
| ICMP echo | `icmp.type==8` | `'icmp[icmptype] == icmp-echo'` |

> Capture filter quyết định **cái gì được ghi** (giảm tải khi traffic lớn, ví dụ chỉ ghi SYN khi nghi SYN flood); display filter chỉ **ẩn/hiện** trên dữ liệu đã ghi. Byte 13 của TCP header là byte cờ: FIN=1, SYN=2, RST=4, PSH=8, ACK=16, URG=32.

### tshark – trả lời câu hỏi định lượng nhanh
```bash
tshark -r cap.pcap -q -z conv,tcp                       # bảng conversation
tshark -r cap.pcap -q -z endpoints,ip
tshark -r cap.pcap -Y 'tcp.flags==0x012' -T fields -e tcp.srcport | sort -n | uniq   # cổng mở
tshark -r cap.pcap -q -z io,stat,1,"tcp.flags==0x002"   # số SYN mỗi giây (pps)
tcpdump -nn -r cap.pcap 'tcp[13] == 2' | wc -l           # đếm SYN thuần
```
""", [
    mcq('b1', 'Dựa vào bảng gói tin, `172.20.1.50` đang dùng kiểu quét nào?',
        ['Connect scan – cổng mở được ACK hoàn tất rồi RST/ACK, cổng nguồn đổi theo từng probe',
         'SYN scan – cổng mở nhận SYN/ACK rồi máy quét gửi RST, không có gói ACK hoàn tất',
         'ACK scan – máy quét gửi ACK để xác định cổng nào bị firewall lọc hay không lọc',
         'Xmas scan – cổng mở không phản hồi, cổng đóng trả RST/ACK cho máy quét'],
        '**Tư duy:** nhìn vào **phản ứng của máy quét sau SYN/ACK** – đó là điểm khác biệt duy nhất giữa SYN và Connect scan. Gói 5, 11, 19 là `[ACK]` hoàn tất bắt tay → Connect. Củng cố thêm: cổng nguồn 52144, 52146, 52147… thay đổi (do `connect()` của OS cấp ephemeral port). Probe đều mang cờ SYN nên không phải ACK/Xmas.',
        ['Tìm các gói **từ máy quét** ngay sau một gói `[SYN, ACK]`.', 'Gói 5 là gì?'],
        data('Bảng gói tin (trích)', 'scan_excerpt.txt', SCAN_TXT)),
    inp('b2', 'Liệt kê **các cổng mở** trên `172.20.1.10`.', S(['22', '80', '8080']), '22, 80, 8080',
        '**Tư duy:** cổng mở = cổng **nguồn** của các gói `[SYN, ACK]` đi ra từ server. Filter: `\\[SYN, ACK\\]` → 22, 80, 8080. Đừng nhầm cổng 3389 (không phản hồi) là mở.',
        ['Trong trình xem, gõ regex `\\[SYN, ACK\\]`.'], data('Bảng gói tin (trích)', 'scan_excerpt.txt', SCAN_TXT), '22, ...'),
    mcq('b3', 'Cổng 3389 chỉ có SYN rồi SYN gửi lại (retransmission), không có phản hồi. Kết luận đúng?',
        ['Filtered – có thiết bị lọc DROP gói (không trả RST), nên máy quét phải gửi lại SYN',
         'Open – server nhận SYN nhưng bận nên chưa kịp trả SYN/ACK trong thời gian chờ',
         'Closed – cổng đóng không phản hồi gì cả, đó là hành vi mặc định của Linux',
         'Open|filtered – giống kết quả Xmas scan vì cổng mở luôn im lặng với probe'],
        '**Tư duy:** với SYN probe, cổng đóng **luôn** trả RST (gói 2, 8, 14 chứng minh host này có trả RST). Im lặng + retransmission ⇒ gói bị **DROP** giữa đường ⇒ `filtered`. "Open|filtered" chỉ dùng cho FIN/NULL/Xmas/UDP.',
        ['So sánh với cổng 21, 23, 443 – chúng phản hồi thế nào?'], data('Bảng gói tin (trích)', 'scan_excerpt.txt', SCAN_TXT)),
    inp('b4', 'Viết **capture filter tcpdump (BPF)** chỉ ghi các gói **SYN thuần** (có SYN, không có ACK) – dùng khi nghi SYN flood để file pcap không phình to.',
        R(r"tcp\s*\[\s*(13|tcpflags)\s*\]\s*(&\s*\(?\s*(18|0x12|tcp-syn\s*\|\s*tcp-ack)\s*\)?\s*)?==?\s*(2|0x0?2|tcp-syn)\b"),
        "tcp[tcpflags] & (tcp-syn|tcp-ack) == tcp-syn   (hoặc tcp[13] == 2, tcp[13] & 18 == 2)",
        "**Tư duy:** BPF đọc **byte 13** của TCP header (byte cờ). SYN = 2, ACK = 16 → mặt nạ 18. `tcp[13] & 18 == 2` nghĩa là: trong hai bit SYN/ACK chỉ có SYN bật. `tcp[13] == 2` chặt hơn (loại cả SYN+ECE/CWR). Lệnh: `tcpdump -ni eth0 -w syn.pcap 'tcp[13] & 18 == 2'`.",
        ['Cờ TCP nằm ở byte thứ mấy của TCP header?', 'SYN=2, ACK=16. Dùng phép AND bit.'], placeholder="tcp[...] ..."),
    inp('b5', 'Viết **display filter Wireshark** hiển thị các gói SYN/ACK **từ** host `172.20.1.10`.',
        R(r"ip\.src\s*==\s*172\.20\.1\.10.*tcp\.flags\.syn\s*==\s*1.*tcp\.flags\.ack\s*==\s*1|tcp\.flags\.syn\s*==\s*1.*tcp\.flags\.ack\s*==\s*1.*ip\.src\s*==\s*172\.20\.1\.10|ip\.src\s*==\s*172\.20\.1\.10.*tcp\.flags\s*==\s*0x0*12|tcp\.flags\s*==\s*0x0*12.*ip\.src\s*==\s*172\.20\.1\.10"),
        'ip.src==172.20.1.10 && tcp.flags.syn==1 && tcp.flags.ack==1  (hoặc tcp.flags==0x012)',
        '**Tư duy:** display filter dùng **tên trường** (`ip.src`, `tcp.flags.syn`), không dùng cú pháp BPF (`src host`). Nhầm hai cú pháp là lỗi rất hay gặp khi làm bài nhanh.',
        ['Wireshark: `ip.src`, `tcp.flags.syn`, `&&`.'], placeholder='ip.src==...'),
])

ARP_TXT = """
No.    Time (UTC)       Source            Destination       Proto  Len  Info
1      10:00:00.100000  aa:aa:aa:00:00:10 Broadcast         ARP    42   Who has 192.168.1.1? Tell 192.168.1.10
2      10:00:00.100300  00:1a:2b:3c:4d:01 aa:aa:aa:00:00:10 ARP    60   192.168.1.1 is at 00:1a:2b:3c:4d:01
3      10:00:05.000000  de:ad:be:ef:00:66 aa:aa:aa:00:00:10 ARP    60   192.168.1.1 is at de:ad:be:ef:00:66 (duplicate use of 192.168.1.1 detected!)
4      10:00:05.000200  de:ad:be:ef:00:66 00:1a:2b:3c:4d:01 ARP    60   192.168.1.10 is at de:ad:be:ef:00:66
5      10:00:07.000000  de:ad:be:ef:00:66 aa:aa:aa:00:00:10 ARP    60   192.168.1.1 is at de:ad:be:ef:00:66 (duplicate use of 192.168.1.1 detected!)
6      10:00:07.000200  de:ad:be:ef:00:66 00:1a:2b:3c:4d:01 ARP    60   192.168.1.10 is at de:ad:be:ef:00:66
7      10:00:08.312000  192.168.1.10      203.0.113.9       HTTP   412  POST /login HTTP/1.1
8      10:00:08.312210  192.168.1.10      203.0.113.9       HTTP   412  POST /login HTTP/1.1  [TCP Dup]  (eth.src de:ad:be:ef:00:66, ip.ttl 63)
"""
_B32 = base64.b32encode(b'user=svc_backup;pass=Bk@2026').decode().rstrip('=').lower()
DNS_TXT = """
No.  Time (UTC)       Source         Destination   Proto Len  Info
1    11:20:00.012000  10.8.0.23      10.8.0.1      DNS   78   Standard query 0x11a0 A www.google.com
2    11:20:00.403000  10.8.0.23      10.8.0.1      DNS   112  Standard query 0x5b21 TXT {a}.0.t.sync-cdn.net
3    11:20:05.391000  10.8.0.23      10.8.0.1      DNS   112  Standard query 0x7c02 TXT {b}.1.t.sync-cdn.net
4    11:20:06.800000  10.8.0.31      10.8.0.1      DNS   80   Standard query 0x0c33 A teams.microsoft.com
5    11:20:10.420000  10.8.0.23      10.8.0.1      DNS   96   Standard query 0x9d44 TXT hb.2.t.sync-cdn.net
6    11:20:15.388000  10.8.0.23      10.8.0.1      DNS   96   Standard query 0x2e55 TXT hb.3.t.sync-cdn.net
7    11:20:20.407000  10.8.0.23      10.8.0.1      DNS   96   Standard query 0x4f66 TXT hb.4.t.sync-cdn.net
""".format(a=_B32[:24], b=_B32[24:])
FLOOD_TXT = """
No.  Time (UTC)       Source           Destination     Proto Len   Info
1    14:00:00.000011  91.121.7.4       203.0.113.10    NTP   482   NTP Version 2, private (mode 7) response  sport 123
2    14:00:00.000015  185.62.188.20    203.0.113.10    NTP   482   NTP Version 2, private (mode 7) response  sport 123
3    14:00:00.000019  45.33.12.90      203.0.113.10    NTP   482   NTP Version 2, private (mode 7) response  sport 123
4    14:00:00.000023  103.25.61.7      203.0.113.10    IPv4  1514  Fragmented IP protocol (proto=UDP 17, off=1480)
5    14:00:00.000027  91.121.7.4       203.0.113.10    NTP   482   NTP Version 2, private (mode 7) response  sport 123
# Statistics → Capture File Properties: 4 800 000 gói trong 4,0 giây; Endpoints: 31 207 IP nguồn, tất cả sport 123
"""

P2B = M('p2-arp-dns-ddos', 'p2', '🧪', 'ARP spoofing, DNS tunneling/C2 beacon & DDoS trong PCAP', 25, """
### ARP spoofing / MITM – 4 dấu hiệu
1. **ARP reply không có request** tương ứng (gratuitous), lặp đều đặn (1–2 s).
2. Một IP (thường là **gateway**) được tuyên bố ở **hai MAC khác nhau** → Wireshark: `arp.duplicate-address-detected`.
3. Một MAC "sở hữu" nhiều IP (gateway và nạn nhân).
4. Gói IP xuất hiện **2 lần**: lần 1 tới MAC kẻ tấn công, lần 2 từ MAC kẻ tấn công với **TTL giảm 1** (IP forwarding).
Phòng: **DHCP Snooping + Dynamic ARP Inspection**, 802.1X, static ARP cho gateway ở máy quan trọng, HTTPS/HSTS.

### DNS tunneling / C2 – chấm điểm từng dấu hiệu
| Dấu hiệu | Bình thường | Tunnel / C2 |
|---|---|---|
| Độ dài label | < 20 ký tự | 30–63, gần chạm giới hạn |
| Bảng chữ cái | từ có nghĩa | `[a-z2-7]` (base32), `[0-9a-f]` (hex), entropy cao |
| Số subdomain duy nhất / domain | ít | rất nhiều, mỗi query một subdomain |
| Kiểu bản ghi | A/AAAA | **TXT**, NULL, CNAME |
| Nhịp | ngẫu nhiên theo người dùng | **đều đặn** (beacon) + jitter nhỏ |
Giải mã: ghép label dữ liệu theo **số thứ tự**, bỏ heartbeat, thêm padding `=` cho base32 rồi decode.

### Nhận diện DDoS trong capture
| Loại | Dấu hiệu trong PCAP | Đối sách chính |
|---|---|---|
| SYN flood | Nhiều SYN, IP nguồn ngẫu nhiên, TTL/Win lộn xộn, không ACK | SYN cookies, SYN proxy, scrubbing |
| ACK / RST flood | ACK/RST không thuộc phiên nào (Wireshark: *ACKed unseen segment*) | Firewall stateful drop INVALID, rate-limit |
| UDP flood | UDP tới cổng ngẫu nhiên, nạn nhân trả ICMP unreachable | ACL/Flowspec, rate-limit ICMP trả lời |
| Amplification | UDP **source port** 53/123/11211/1900, gói lớn, phân mảnh, nhiều reflector | Upstream: Flowspec drop theo sport, scrubbing |
| ICMP flood | Echo request dồn dập, gói to | Rate-limit ICMP, drop ở biên |
| HTTP flood | Bắt tay đủ, nhiều GET/POST hợp lệ | WAF/CDN, challenge, rate-limit L7 |
> **PPS = số gói / số giây**. Đội Anti-DDoS luôn nói cả **bps lẫn pps**: flood gói nhỏ làm sập thiết bị theo pps trước khi đầy băng thông.
""", [
    inp('c1', 'MAC address của kẻ tấn công là gì?', R(r'^\s*de[:-]ad[:-]be[:-]ef[:-]00[:-]66\s*$'), 'de:ad:be:ef:00:66',
        '**Tư duy:** IP `192.168.1.1` (gateway) được "trả lời" bởi **hai MAC**: `00:1a:2b:3c:4d:01` (gói 2 – trả lời cho một request thật) và `de:ad:be:ef:00:66` (gói 3, 5 – **không ai hỏi**, lặp mỗi 2 s). MAC tự gửi reply không có request + làm trùng địa chỉ = kẻ tấn công. Gói 4, 6 đầu độc cả chiều gateway → MITM hai chiều.',
        ['Gateway 192.168.1.1 có mấy MAC?', 'Reply nào **không có request** đi trước?'], data('ARP & HTTP (trích)', 'arp_excerpt.txt', ARP_TXT), 'xx:xx:xx:xx:xx:xx'),
    mcq('c2', 'Gói 7 và 8 giống hệt nhau nhưng gói 8 có MAC nguồn của kẻ tấn công và TTL 63. Điều này chứng minh điều gì?',
        ['Gói đi vòng qua máy kẻ tấn công: nhận ở MAC giả rồi được forward tiếp với TTL giảm 1',
         'Client gửi lại (retransmission) vì không nhận được ACK từ server trong thời gian chờ',
         'Switch nhân bản gói do có loop L2, STP chưa hội tụ nên frame bị lặp hai lần',
         'Port mirroring ghi trùng gói, không mang ý nghĩa bảo mật, có thể bỏ qua khi phân tích'],
        '**Tư duy:** retransmission giữ nguyên MAC/TTL và có độ trễ RTO; loop L2 không đổi TTL (switch không chạm IP). **TTL giảm đúng 1 + MAC nguồn là máy lạ** = một router "giả" nằm giữa đường → bằng chứng MITM mạnh hơn cả ARP log.',
        ['Thiết bị nào giảm TTL? Switch hay router?'], data('ARP & HTTP (trích)', 'arp_excerpt.txt', ARP_TXT)),
    inp('c3', 'Ghép label dữ liệu (gói 2, 3), giải mã base32. Mật khẩu bị rò rỉ là gì?', E('Bk@2026'), 'Bk@2026  (user=svc_backup)',
        '**Tư duy:** (1) chọn query TXT tới `sync-cdn.net`, (2) **bỏ** heartbeat `hb.*`, (3) xếp theo số thứ tự label thứ 2, (4) ghép label đầu, upper-case, thêm `=` cho đủ bội số 8, (5) decode.\n```python\nimport base64\ns = "' + _B32 + '".upper()\nprint(base64.b32decode(s + "=" * (-len(s) % 8)))\n```',
        ['Bảng chữ base32 là A–Z và 2–7.', 'Độ dài chuỗi base32 phải là bội số của 8 → thêm `=`.'],
        data('DNS (trích)', 'dns_excerpt.txt', DNS_TXT), 'password'),
    inp('c4', 'Chu kỳ beacon của `10.8.0.23` khoảng bao nhiêu giây?', R(r'^\D*~?\s*5([.,]0+)?\s*(s|giây|sec|seconds)?\s*$'), '≈ 5 giây',
        '**Tư duy:** lấy hiệu thời gian các query liên tiếp của cùng host tới cùng domain: 0.403 → 5.391 → 10.420 → 15.388 → 20.407 ⇒ ~5 s ± 0.03 s (jitter). Query DNS của người dùng không bao giờ đều như vậy.',
        ['Trừ thời gian giữa các gói 2, 3, 5, 6, 7.'], data('DNS (trích)', 'dns_excerpt.txt', DNS_TXT), 'giây'),
    mcq('c5', 'Đây là kiểu tấn công gì và đối sách **đầu tiên** cần làm?',
        ['NTP amplification (mode 7 monlist); nhờ upstream Flowspec/scrubbing drop UDP sport 123',
         'SYN flood giả mạo nguồn; bật SYN cookies trên máy chủ 203.0.113.10 là đủ xử lý',
         'NTP amplification; chặn 31 207 IP nguồn bằng iptables trên chính máy chủ nạn nhân',
         'UDP flood tới cổng ngẫu nhiên; tắt dịch vụ NTP trên máy 203.0.113.10 để hết bị tấn công'],
        '**Tư duy:** UDP **sport 123**, NTP mode 7 *response* (không ai hỏi), gói lớn + phân mảnh, hàng chục nghìn reflector ⇒ **amplification**. Nạn nhân không chạy NTP nên tắt NTP vô nghĩa; chặn trên máy chủ cũng vô ích vì **uplink đã nghẽn** trước khi gói tới iptables ⇒ phải lọc ở **upstream**.',
        ['Nhìn cổng nguồn và kiểu gói (request hay response?).', 'Lọc ở đâu thì băng thông uplink mới được giải phóng?'],
        data('Flood (trích)', 'flood_excerpt.txt', FLOOD_TXT)),
    inp('c6', 'Tính **PPS** trung bình của đợt tấn công (gói/giây).', R(r'^\D*1[\s.,]?200[\s.,]?000\D*$|^\D*1[.,]2\s*(m|mpps|triệu)\D*$'), '1 200 000 pps (1,2 Mpps)',
        '**Tư duy:** PPS = 4 800 000 gói / 4,0 s = **1,2 Mpps**. Băng thông ≈ 1,2M × ~482 B × 8 ≈ 4,6 Gbps (chưa kể gói phân mảnh 1514 B). Trình bày cả pps và bps khi báo cáo.',
        ['Dòng thống kê ở cuối bảng.'], data('Flood (trích)', 'flood_excerpt.txt', FLOOD_TXT), 'pps'),
])

# ======================================================================
# P2 – Logs
# ======================================================================
ACC_TXT = """
203.0.113.7 - - [10/Dec/2026:09:00:01 +0700] "GET /item.php?id=5 HTTP/1.1" 200 4821 "-" "Mozilla/5.0 Chrome/131" rt=0.031
203.0.113.7 - - [10/Dec/2026:09:00:09 +0700] "GET /item.php?id=5%27 HTTP/1.1" 500 612 "-" "Mozilla/5.0 Chrome/131" rt=0.012
203.0.113.7 - - [10/Dec/2026:09:00:15 +0700] "GET /item.php?id=5%20AND%201%3D1 HTTP/1.1" 200 4821 "-" "Mozilla/5.0 Chrome/131" rt=0.030
203.0.113.7 - - [10/Dec/2026:09:00:22 +0700] "GET /item.php?id=5%20AND%201%3D2 HTTP/1.1" 200 1290 "-" "Mozilla/5.0 Chrome/131" rt=0.011
203.0.113.7 - - [10/Dec/2026:09:00:30 +0700] "GET /page.php?f=../../../../etc/passwd HTTP/1.1" 200 3310 "-" "Mozilla/5.0 Chrome/131" rt=0.009
203.0.113.7 - - [10/Dec/2026:09:00:37 +0700] "GET /page.php?f=about HTTP/1.1" 200 3310 "-" "Mozilla/5.0 Chrome/131" rt=0.008
203.0.113.7 - - [10/Dec/2026:09:00:44 +0700] "GET /search?q=%27%20OR%20SLEEP(5)--%20 HTTP/1.1" 200 2210 "-" "Mozilla/5.0 Chrome/131" rt=0.020
203.0.113.7 - - [10/Dec/2026:09:00:51 +0700] "GET /admin/backup.zip HTTP/1.1" 403 199 "-" "Mozilla/5.0 Chrome/131" rt=0.001
203.0.113.7 - - [10/Dec/2026:09:00:58 +0700] "GET /item.php?id=-5%20UNION%20SELECT%201,group_concat(email,0x3a,pass),3%20FROM%20users HTTP/1.1" 200 38114 "-" "Mozilla/5.0 Chrome/131" rt=0.140
"""
AUTH_TXT = """
Dec 10 09:05:12 web01 sshd[2210]: Failed password for root from 203.0.113.7 port 50122 ssh2
Dec 10 09:05:31 web01 sshd[2214]: Accepted password for webadmin from 203.0.113.7 port 50131 ssh2
Dec 10 09:06:02 web01 sudo: webadmin : TTY=pts/0 ; PWD=/home/webadmin ; USER=root ; COMMAND=/usr/bin/less /var/log/syslog
Dec 10 09:06:40 web01 useradd[2290]: new user: name=nginx-cache, UID=0, GID=0, home=/var/cache/nginx, shell=/bin/sh
Dec 10 09:07:15 web01 sshd[2301]: Accepted publickey for nginx-cache from 203.0.113.7 port 50160 ssh2
"""

P2C = M('p2-logs', 'p2', '📜', 'Đọc access log, auth.log & WAF log như một analyst', 25, """
### Ba tín hiệu của mỗi request: **status – size – time**
| Quan sát | Ý nghĩa |
|---|---|
| 200 + size **bằng trang mặc định/trang lỗi** | Thất bại (ứng dụng "nuốt" lỗi) – đừng báo cáo thành công |
| 200 + size **thay đổi theo payload** (`1=1` ≠ `1=2`) | Boolean-based injection **thành công** |
| rt ≈ đúng giá trị `SLEEP(n)` | Time-based injection **thành công** |
| 200 + size **lớn bất thường** (dump, export, file) | Lộ dữ liệu – mốc quan trọng của timeline |
| 500 sau dấu `'` | Có lỗi cú pháp → *có thể* injectable, chưa phải khai thác |
| 403 + size cố định (vd. 548) + rt ~ms | Bị WAF chặn |
| 404 hàng loạt trong vài giây | Dò thư mục (gobuster, ffuf, dirsearch) |

### Phân biệt bot và người thật
Người thật: có **Referer**, tải **CSS/JS/ảnh** ngay sau trang, nhịp ngẫu nhiên, UA đa dạng. Bot/flood: cùng UA, không Referer, không tải asset, tham số ngẫu nhiên (cache-busting), nhịp đều, IP tập trung theo /24 hoặc ASN.

### auth.log: các mẫu cần grep
`Failed password` · `Invalid user` · `Accepted (password|publickey)` · `sudo: .* COMMAND=` · `useradd|usermod|groupadd|passwd` · `crontab` · `session opened for user root`.
> Đối chiếu **cùng IP + thời gian liền kề** giữa web log và auth.log để nối chuỗi tấn công: web exploit → lấy credential → SSH → leo thang → persistence.

### WAF – OWASP CRS (anomaly scoring)
Mỗi rule khớp **cộng điểm** (critical = 5). Rule **949110** chặn khi tổng ≥ ngưỡng (mặc định 5). Paranoia Level 1–4: càng cao càng bắt nhiều nhưng càng nhiều **false positive**.
- **False positive** (chặn nhầm) → exclusion **hẹp nhất**: rule × biến × URL (`ctl:ruleRemoveTargetById`).
- **False negative** (bỏ lọt) → tìm request *không có trong WAF log* nhưng có dấu hiệu khai thác trong access log (rt, size); kiểm tra exclusion quá rộng (`ruleEngine=Off`).

### Bộ lệnh 1 dòng nên thuộc
```bash
awk '{print $1}' access.log | sort | uniq -c | sort -rn | head        # top IP
awk '$9>=400{print $9}' access.log | sort | uniq -c                   # phân bố status lỗi
awk '{print substr($4,14,5)}' access.log | sort | uniq -c             # request theo phút
grep -iE "union|sleep\\(|\\.\\./|etc/passwd|<script" access.log        # payload phổ biến
awk '$10>20000' access.log                                            # response lớn bất thường
grep -E "Accepted|useradd|usermod|COMMAND=" auth.log
```
""", [
    mcq('d1', 'Trong log, những request nào là bằng chứng khai thác **thành công**?',
        ['`id=5 AND 1=2` trả 1290 byte khác `AND 1=1` 4821 byte, và UNION trả 38 114 byte',
         'LFI `../../etc/passwd` trả 200 OK với 3310 byte nên đã đọc được /etc/passwd',
         '`SLEEP(5)` trên /search trả 200 OK nên time-based injection đã thành công',
         '`/admin/backup.zip` trả 403 chứng tỏ file tồn tại và đã bị tải về thành công'],
        '**Tư duy – luôn so sánh với baseline:** LFI trả 3310 byte **bằng đúng** `f=about` (trang mặc định) ⇒ thất bại. SLEEP(5) có `rt=0.020` (không trễ) ⇒ thất bại. 403 = bị chặn. Chỉ `/item.php?id` có size **phản ứng theo điều kiện** + UNION trả dữ liệu lớn ⇒ SQLi thành công.',
        ['Với mỗi request đáng ngờ, tìm request "bình thường" cùng endpoint để so kích thước.', 'Nhìn trường `rt` của request SLEEP.'],
        data('access.log (trích)', 'access_excerpt.log', ACC_TXT)),
    mcq('d2', 'Lệnh nào đếm đúng **top IP** theo số request?',
        ["awk '{print $1}' access.log | sort | uniq -c | sort -rn | head",
         "awk '{print $1}' access.log | uniq -c | sort -rn | head -n 10",
         "awk '{print $9}' access.log | sort | uniq -c | sort -rn | head",
         "cut -d' ' -f1 access.log | sort -rn | uniq -c | head -n 10"],
        '**Tư duy:** `uniq -c` chỉ gộp các dòng **liền kề** ⇒ phải `sort` trước (phương án 2 sai). `$9` là status code, không phải IP. Phương án 4 có đếm nhưng **không sắp theo số lượng** (sort trước uniq là sort theo IP).',
        ['`uniq` hoạt động thế nào với dòng không liền kề?']),
    mcq('d3', 'Từ auth.log, nhận định nào đúng nhất?',
        ['Tạo user UID 0 tên giả dịch vụ rồi đăng nhập lại bằng key – duy trì truy cập với quyền root',
         'Lệnh sudo `less` là hành vi đọc log bình thường của quản trị viên nên không đáng chú ý',
         'Tài khoản root bị chiếm vì có dòng Failed password for root ngay trước khi Accepted',
         'webadmin đăng nhập bằng key nên không thể là tài khoản bị chiếm bởi IP 203.0.113.7'],
        '**Tư duy:** (1) cùng IP 203.0.113.7 với web attack; (2) `sudo less` là **GTFOBins** (`!sh` trong less) – không có COMMAND tiếp theo nhưng sau đó có `useradd` (cần root) ⇒ đã leo thang; (3) **UID=0** + tên ngụy trang `nginx-cache` + login bằng key ⇒ persistence. Root **không** bị chiếm qua SSH (Failed); webadmin đăng nhập bằng **password**.',
        ['Sau `sudo less` có hành động nào cần quyền root?', 'UID của user mới?'],
        data('auth.log (trích)', 'auth_excerpt.log', AUTH_TXT)),
    mcq('d4', 'CRS chặn form "Góp ý" vì nội dung chứa "select ... from". Cách xử lý **đúng nhất**?',
        ['Exclusion chỉ bỏ biến `ARGS:message` khỏi rule gây lỗi, chỉ áp dụng cho URL /gop-y',
         'Hạ Paranoia Level toàn site xuống 1 và tăng ngưỡng anomaly lên 10 cho chắc chắn',
         'Tắt hẳn rule SQLi đó trên toàn site vì người dùng Việt hay viết lẫn tiếng Anh',
         'Bỏ /gop-y khỏi WAF (ctl:ruleEngine=Off) vì form này không truy vấn cơ sở dữ liệu'],
        '**Tư duy:** mục tiêu là **giữ nguyên khả năng chặn ở mọi chỗ khác**. Mỗi phương án sai đều mở rộng vùng bỏ lọt (toàn site hoặc toàn URL). "Form không truy vấn DB" là giả định nguy hiểm – code thay đổi theo thời gian.',
        ['Exclusion nên hẹp theo 3 chiều nào?']),
    short('d5', 'Viết **timeline + kết luận** cho dữ liệu access.log và auth.log ở trên theo cấu trúc ' + THINK_FORMAT + '.',
          """**Kết luận:** 203.0.113.7 khai thác **SQLi** tại `/item.php?id`, lấy credential, SSH bằng `webadmin`, leo thang root qua `sudo less`, tạo backdoor **UID 0** `nginx-cache`.
**Bằng chứng (10/12/2026, +0700):**
- 09:00:09 `id=5'` → 500 (lỗi cú pháp); 09:00:15/22 `AND 1=1` 4821 B vs `AND 1=2` 1290 B (boolean) → injectable.
- 09:00:30 LFI → 3310 B = trang mặc định (**thất bại**); 09:00:44 SLEEP rt 0.02 s (**thất bại**); 09:00:51 backup.zip 403 (**bị chặn**).
- 09:00:58 UNION `users(email:pass)` → **38 114 B** (dump).
- 09:05:31 `Accepted password for webadmin` cùng IP; 09:06:02 `sudo less` (thoát ra shell root); 09:06:40 `useradd` UID 0; 09:07:15 login bằng **key**.
**Khắc phục:** prepared statement; đổi mật khẩu & băm Argon2id; xóa user UID 0, rà `authorized_keys`/cron; bỏ `less` khỏi sudoers (dùng `sudoedit`/xem log qua nhóm `adm`); SSH chỉ key + giới hạn IP; cô lập & rebuild.""",
          '**Tư duy:** viết timeline theo **thứ tự thời gian**, mỗi dòng = mốc + hành vi + bằng chứng định lượng (byte, rt, status). Ghi rõ cả các nỗ lực **thất bại** – người chấm đánh giá cao việc không "báo động nhầm".',
          ['Bắt đầu bằng 1 câu kết luận tổng.', 'Mỗi mốc cần một con số làm bằng chứng.'],
          data('access.log + auth.log', 'logs_excerpt.log', ACC_TXT + '\n# ---- auth.log ----\n' + AUTH_TXT)),
])

# ======================================================================
# P3 – Code review
# ======================================================================
P3A = M('p3-code', 'p3', '🔍', 'Code review: Source → Sink → Sanitizer & bản vá chuẩn', 25, """
### Phương pháp 3 bước (taint analysis bằng mắt)
1. **Source** – dữ liệu attacker kiểm soát: query/body/header/cookie/JWT claim/tên file upload/URL.
2. **Sink** – nơi dữ liệu đó gây hại nếu không được xử lý (bảng dưới).
3. **Sanitizer** – có kiểm tra/chuẩn hóa/tham số hóa **đúng loại** giữa source và sink không? Blacklist, `replace` một lượt, `startswith("http")`, kiểm tra phía client = **không đạt**.

| Lỗ hổng | Sink điển hình | Bản vá chuẩn |
|---|---|---|
| SQLi | `execute(f"...{x}")`, `Statement`, `fmt.Sprintf` vào SQL | Prepared statement / ORM tham số |
| Command injection | `os.system`, `subprocess(..., shell=True)`, `exec()` Node, `Runtime.exec(String)` | Gọi **mảng tham số**, `shell=False`, allowlist giá trị |
| Path traversal / LFI | `open`, `readfile`, `include`, `send_file` | Map ID→file, `realpath` + kiểm prefix, `basename` |
| SSRF | `requests.get(url)`, `curl`, `file_get_contents(url)` | Allowlist host, resolve & chặn IP nội bộ, tắt redirect, egress firewall |
| XSS / SSTI | `innerHTML`, `render_template_string(user)` | Template có autoescape, encode theo ngữ cảnh, CSP |
| Broken auth / IDOR | `jwt.decode` không verify, so quyền với tham số client | `jwt.verify` + cố định thuật toán; kiểm tra **owner** phía server |

### Payload "chứng minh" (đủ thuyết phục, không phá hoại)
- SQLi: `' OR '1'='1' -- ` · `' UNION SELECT NULL,version()-- ` · `1 AND SLEEP(5)`
- CMDi: `;id` · `$(id)` · `` `id` `` · `%0aid` · `${IFS}` thay dấu cách
- Traversal: `../../../../etc/passwd` · `....//....//etc/passwd` (vượt replace 1 lượt) · `..%2f`
- SSRF: `http://169.254.169.254/latest/meta-data/` · `http://2130706433/` · `http://[::1]/` · redirect 302
- JWT: header `{"alg":"none"}`, đổi claim `role`

> Trình bày mỗi câu theo thứ tự: **dòng lỗi → vì sao (source/sink) → payload → bản vá → biện pháp bổ sung** (least privilege, WAF rule, log).
""", [
    codebug('e1', 'Chọn dòng gây lỗi (Go).', 'go', '''
func GetUser(w http.ResponseWriter, r *http.Request) {
    name := r.URL.Query().Get("name")
    if name == "" {
        http.Error(w, "missing name", 400)
        return
    }
    q := fmt.Sprintf("SELECT id, email FROM users WHERE name = '%s'", name)
    rows, err := db.Query(q)
    if err != nil {
        http.Error(w, "db error", 500)
        return
    }
    defer rows.Close()
    writeJSON(w, rows)
}
''', [7], [7, 8], 'Dòng 7 ghép `name` vào SQL bằng `fmt.Sprintf` (source: query string → sink: `db.Query`). Vá: `db.Query("SELECT id, email FROM users WHERE name = $1", name)`.',
            '**Tư duy:** tìm sink trước (`db.Query`), lần ngược biến `q` → được dựng bằng `Sprintf` từ `name` → `name` đến từ URL. Dòng 8 chỉ là nơi thực thi; **root cause** nằm ở dòng 7 (chọn dòng 8 không sai nhưng thiếu).',
            ['Sink là hàm nào?', 'Biến truyền vào sink được tạo ở đâu?']),
    mcq('e2', 'Bản vá nào xử lý **triệt để** SQLi cho đoạn Go ở trên?',
        ['Dùng placeholder `$1` của driver và truyền `name` làm tham số riêng cho `db.Query`',
         'Thay mọi dấu `\'` trong `name` bằng `\'\'` trước khi đưa vào `fmt.Sprintf` như cũ',
         'Từ chối request nếu `name` chứa các từ khóa SELECT, UNION, OR, SLEEP hoặc dấu --',
         'Đặt WAF với OWASP CRS phía trước API để chặn mọi payload SQL injection đã biết'],
        '**Tư duy:** escape thủ công dễ sót (encoding, backslash, kiểu số không có nháy); blacklist bị vượt bằng biến thể (`SeLeCt`, `/**/`, hàm khác); WAF là **lớp bổ sung**, không phải bản vá code. Chỉ tham số hóa tách **dữ liệu** khỏi **câu lệnh** ở tầng giao thức DB.',
        ['Câu hỏi hỏi "triệt để" – sửa ở gốc hay thêm lớp lọc?']),
    codebug('e3', 'Chọn dòng gây lỗi (Node.js).', 'javascript', '''
const { exec } = require('child_process');
app.get('/api/dns', requireAdmin, (req, res) => {
  const host = String(req.query.host || '');
  if (!/^[a-z0-9.-]+/i.test(host)) {
    return res.status(400).send('invalid host');
  }
  exec('nslookup ' + host, { timeout: 5000 }, (err, stdout) => {
    res.type('text/plain').send(stdout);
  });
});
''', [4, 7], [4, 7, 8], 'Dòng 4: regex **thiếu `$`** nên chỉ kiểm tra phần đầu – `8.8.8.8;id` vẫn qua. Dòng 7: `exec` chạy qua shell với chuỗi ghép. Vá: regex `^[a-z0-9.-]{1,253}$` + `execFile("nslookup", [host])`.',
            '**Tư duy:** khi thấy "có validate", đừng dừng lại – **đọc kỹ regex**: thiếu neo `$` (hoặc `\\z`) là lỗi kinh điển. Sau đó kiểm tra sink: `exec` (shell) vs `execFile`/`spawn` (không shell).',
            ['Regex có neo cả đầu và cuối chuỗi không?', '`exec` khác `execFile` thế nào?']),
    inp('e4', 'Server lọc bằng `name = name.replace("../", "")` (PHP `str_replace`, một lượt). Viết payload đọc `/etc/passwd` khi file được ghép vào `/var/www/files/` + name.',
        R(r'(\.\.\.\./){3,}.*etc/passwd|(\.\.\.\.//){3,}.*etc/passwd|(\.\./\./){3,}etc/passwd|(\.\.\./\./?){3,}'),
        '....//....//....//etc/passwd',
        '**Tư duy:** `replace` một lượt xóa `../` **ở giữa** `....//` → để lại đúng `../`. Kiểm tra bằng cách tự "chạy" hàm lọc trong đầu: `....//` → bỏ `../` (ký tự 3–5) → `../`. Cần ít nhất 3 cấp để từ `/var/www/files/` lên `/`.',
        ['Ghép sao cho sau khi xóa `../` thì phần còn lại tạo thành `../`.'], placeholder='payload'),
    mcq('e5', 'Bộ lọc SSRF: `if "127.0.0.1" in url or "localhost" in url: abort(403)`. URL nào **vượt qua** bộ lọc và vẫn trỏ về máy chủ?',
        ['http://2130706433:8080/admin', 'http://127.0.0.1.nip.io:8080/', 'http://localhost.:8080/admin', 'http://x@127.0.0.1:8080/admin'],
        '**Tư duy:** kiểm tra từng URL với **đúng điều kiện lọc** (so khớp chuỗi con): phương án 2 và 4 vẫn chứa "127.0.0.1", phương án 3 vẫn chứa "localhost" → bị chặn. `2130706433` là 127.0.0.1 viết dạng **số thập phân** (0x7f000001) – không chứa chuỗi cấm nhưng vẫn trỏ về máy chủ. Các biến thể khác: `0x7f.1`, `127.1`, `[::1]`, DNS rebinding, redirect 302. Bài học: blacklist chuỗi luôn thất bại → phải **resolve rồi kiểm tra IP** (`ipaddress.ip_address(x).is_private/is_loopback`) và chặn egress.',
        ['127.0.0.1 = 0x7f000001 = ? (thập phân)']),
])

IPT_RULES = """
# iptables -L INPUT -n --line-numbers   (policy DROP)
1  ACCEPT  all  --  0.0.0.0/0      0.0.0.0/0     ctstate RELATED,ESTABLISHED
2  ACCEPT  tcp  --  10.0.0.0/8     0.0.0.0/0     tcp dpt:22
3  DROP    tcp  --  0.0.0.0/0      0.0.0.0/0     tcp dpt:22
4  ACCEPT  tcp  --  0.0.0.0/0      0.0.0.0/0     multiport dports 80,443
5  DROP    all  --  198.51.100.0/24 0.0.0.0/0
"""

P3B = M('p3-config', 'p3', '🧱', 'Review cấu hình biên: iptables/nftables, Nginx/HAProxy, IDS/IPS (Suricata)', 30, """
### Netfilter: gói đi qua đâu?
- Gói **tới chính máy**: `raw PREROUTING → (conntrack) → mangle → nat PREROUTING (DNAT) → filter INPUT`.
- Gói **đi xuyên qua** (router/NAT): `… nat PREROUTING (DNAT) → filter FORWARD → nat POSTROUTING (SNAT/MASQUERADE)`.
- Hệ quả: rule FORWARD phải so với **địa chỉ sau DNAT**; `NOTRACK` ở bảng **raw** để traffic không tạo entry conntrack.
- Rule khớp theo **thứ tự từ trên xuống, dừng ở rule đầu tiên** có target ACCEPT/DROP/REJECT.

### Checklist review firewall (đọc lần lượt)
1. Policy mặc định INPUT/FORWARD = **DROP**? 2. Có `ESTABLISHED,RELATED` ở đầu và `INVALID → DROP`? 3. Dịch vụ quản trị (SSH, web admin, SNMP) có bị mở ra Internet? 4. Rule nguồn nội bộ có gắn **interface** (chống giả mạo nguồn)? 5. Rule chặn có nằm **sau** rule cho phép rộng hơn (vô hiệu)? 6. Có giới hạn ICMP/SYN (`hashlimit`), `tcp_syncookies`, `rp_filter`?

### Reverse proxy chống L7 DDoS
| Nginx | HAProxy | Mục đích |
|---|---|---|
| `limit_req_zone $binary_remote_addr …` + `limit_req` | `stick-table type ip … store http_req_rate(10s)` + `http-request deny if { sc_http_req_rate(0) gt 100 }` | Giới hạn tốc độ request |
| `limit_conn` | `sc_conn_cur` / `maxconn` | Giới hạn kết nối đồng thời |
| `client_header_timeout`, `client_body_timeout` ngắn | `timeout http-request 10s` | Chống **Slowloris** |
| `proxy_cache` + key chuẩn hóa | `http-request cache-use` | Chống cache-busting |
| `set_real_ip_from` + `real_ip_header` | `option forwardfor`, `src` tin cậy | Lấy IP thật – chỉ tin proxy đã biết |

### IDS/IPS: Signature vs Anomaly
| | Signature-based (Snort/Suricata rule) | Anomaly-based (baseline/ML, NetFlow) |
|---|---|---|
| Bắt được | Tấn công **đã biết** có mẫu rõ | Hành vi **lệch baseline**, cả zero-day/DDoS |
| Điểm yếu | Bỏ lọt biến thể/mã hóa, cần cập nhật | **False positive** cao, cần học baseline |
| Tuning | Sửa rule, `threshold`, suppress theo IP | Điều chỉnh ngưỡng, khung thời gian, mùa vụ |
IDS chỉ **cảnh báo** (thụ động, SPAN/TAP); IPS **inline** có thể drop → lỗi FP gây gián đoạn dịch vụ.

### Giải phẫu một rule Suricata
```
alert http $EXTERNAL_NET any -> $HOME_NET any (msg:"LFI /etc/passwd in URI"; flow:established,to_server;
  http.uri; content:"/etc/passwd"; nocase; classtype:web-application-attack; sid:9100001; rev:1;)
```
`action proto src sport -> dst dport (options)` · `flow:` chỉ chiều/trạng thái · **sticky buffer** (`http.uri`, `http.user_agent`, `dns.query`) chọn vùng so khớp · `content` + `nocase` · `pcre` khi cần regex · `threshold:type both, track by_src, count 20, seconds 60;` cho hành vi lặp · `sid` duy nhất (≥ 1 000 000 cho rule nội bộ).

### Hạ tầng ảo hóa (hay bị hỏi khi triển khai IDS)
- **VMware vSwitch/Port group**: muốn VM IDS nhận traffic SPAN phải bật **Promiscuous mode** (và có thể Forged transmits) trên port group, hoặc dùng **port mirroring** của Distributed Switch.
- **Docker**: `bridge` (NAT, mặc định), `host` (chung network namespace), `macvlan` (container có MAC/IP trên LAN – host **không** nói chuyện trực tiếp được với container qua interface cha).
""", [
    mcq('f1', 'Với bảng INPUT ở trên, gói **SSH mới** từ `198.51.100.23` tới máy chủ có bị chặn không?',
        ['Bị chặn ở rule 3 – nguồn không thuộc 10.0.0.0/8 nên rule 2 không khớp, rule 3 DROP cổng 22',
         'Bị chặn ở rule 5 – mọi gói từ 198.51.100.0/24 đều bị DROP ngay khi vào chain INPUT',
         'Được chấp nhận ở rule 1 – mọi gói TCP tới cổng 22 đều được conntrack coi là RELATED',
         'Được chấp nhận ở rule 4 – multiport bao gồm cả cổng 22 khi không khai báo giao thức'],
        '**Tư duy:** duyệt từ trên xuống, dừng ở rule **đầu tiên khớp**. Gói SYN mới → không ESTABLISHED (rule 1 không khớp) → không thuộc 10/8 (rule 2) → rule 3 khớp ⇒ DROP. Kết quả đúng là "bị chặn", nhưng **lý do** là rule 3 chứ không phải rule 5. Bài học thêm: rule 5 đặt cuối nên dải 198.51.100.0/24 **vẫn vào được web 80/443** qua rule 4 – nếu ý định là chặn hoàn toàn thì rule 5 phải đặt lên đầu.',
        ['Gói SSH mới có trạng thái conntrack gì?', 'Rule nào khớp **đầu tiên**?'], data('iptables INPUT', 'iptables.txt', IPT_RULES)),
    mcq('f2', 'Ý định "chặn hoàn toàn dải 198.51.100.0/24" ở bảng trên có đạt không?',
        ['Không – rule 4 cho phép 80/443 nằm trước rule 5, nên dải này vẫn truy cập được web',
         'Có – rule 5 DROP toàn bộ giao thức của dải nguồn này nên mọi gói đều bị chặn',
         'Có – policy mặc định DROP nên mọi gói từ dải này đều bị chặn kể cả gói web',
         'Không – iptables không hỗ trợ chặn theo dải /24, cần dùng ipset để thay thế'],
        '**Tư duy:** "rule chặn đặt sau rule cho phép rộng hơn" là lỗi review phổ biến nhất. Sửa: chèn lên đầu `iptables -I INPUT 1 -s 198.51.100.0/24 -j DROP` (hoặc dùng `ipset` + bảng `raw` để drop sớm, rẻ CPU khi bị flood).',
        [], data('iptables INPUT', 'iptables.txt', IPT_RULES)),
    inp('f3', 'Viết **một rule Suricata** (1 dòng) cảnh báo khi URI HTTP chứa `/etc/passwd` (không phân biệt hoa thường), có `sid`.',
        R(r'^(?=.*\balert\s+http\b)(?=.*content\s*:\s*"[^"]*etc/passwd[^"]*")(?=.*(http\.uri|http_uri))(?=.*\bnocase\b)(?=.*\bsid\s*:\s*\d+).*$'),
        'alert http any any -> $HOME_NET any (msg:"LFI /etc/passwd"; flow:established,to_server; http.uri; content:"/etc/passwd"; nocase; sid:9100001; rev:1;)',
        '**Tư duy:** chọn đúng **buffer** (`http.uri`) để tránh khớp nhầm body/response và giảm tải; `flow:to_server` để chỉ soi request. Mở rộng: biến thể encode đã được Suricata **normalize** trong `http.uri` (dùng `http.uri.raw` nếu muốn bắt bản chưa decode).',
        ['Cấu trúc: `action proto src sport -> dst dport (options;)`', 'Cần: `http.uri; content:"…"; nocase; sid:…;`'],
        placeholder='alert http ...'),
    mcq('f4', 'Rule sau sinh **hàng nghìn cảnh báo/giờ** từ một máy giám sát nội bộ gọi `/health?probe=../` hợp lệ. Cách tuning tốt nhất?',
        ['Thêm suppress theo IP nguồn của máy giám sát cho đúng sid đó, giữ nguyên rule cho các nguồn khác',
         'Tắt hẳn rule vì phần lớn cảnh báo là false positive, không còn giá trị cho đội giám sát',
         'Chuyển rule từ alert sang drop để IPS tự chặn, khi đó sẽ không còn sinh cảnh báo nữa',
         'Tăng threshold lên 10 000 sự kiện mỗi giờ cho mọi nguồn để giảm số lượng cảnh báo'],
        '**Tư duy:** giống exclusion WAF – **hẹp nhất** (sid × IP nguồn). Chuyển sang drop sẽ **chặn nhầm** dịch vụ giám sát; tăng threshold toàn cục làm mù với tấn công thật. Cú pháp: `suppress gen_id 1, sig_id 9100002, track by_src, ip 10.0.5.20`.',
        ['Tuning nên thu hẹp theo những chiều nào?']),
    mcq('f5', 'HAProxy: cấu hình nào giới hạn mỗi IP **100 request / 10 giây** và trả 429 khi vượt?',
        ['stick-table type ip size 1m expire 30s store http_req_rate(10s); http-request track-sc0 src; http-request deny deny_status 429 if { sc_http_req_rate(0) gt 100 }',
         'stick-table type ip size 1m expire 30s store conn_cur; http-request track-sc0 src; http-request deny deny_status 429 if { sc_conn_cur(0) gt 100 }',
         'maxconn 100; timeout http-request 10s; http-request deny deny_status 429 if { src_conn_rate gt 100 } # áp dụng cho toàn frontend',
         'stick-table type string size 1m store http_req_rate(10s); http-request track-sc0 hdr(User-Agent); http-request deny if { sc_http_req_rate(0) gt 100 }'],
        '**Tư duy:** đề yêu cầu **tốc độ request** theo **IP**: cần `http_req_rate(10s)` + `track-sc0 src`. `conn_cur` là số kết nối đồng thời; `maxconn` là trần toàn cục; track theo User-Agent bị bot đổi UA vượt qua và chặn nhầm người dùng chung UA.',
        ['Đếm cái gì (request hay kết nối)? Theo khóa nào (IP hay UA)?']),
    mcq('f6', 'Triển khai Suricata trên một VM ESXi để nhận traffic mirror từ port group "DMZ", nhưng VM không thấy gói của máy khác. Cần làm gì?',
        ['Bật Promiscuous mode cho port group mà vNIC giám sát gắn vào (hoặc cấu hình port mirroring trên vDS)',
         'Đổi vNIC của VM Suricata từ VMXNET3 sang E1000 để card mạng ảo hỗ trợ chế độ bắt gói tin',
         'Gán VM Suricata vào VLAN 4095 trên vSwitch chuẩn, khi đó vSwitch sẽ tự sao chép toàn bộ frame',
         'Bật MAC address changes cho port group để VM có thể nhận các frame không gửi tới MAC của nó'],
        '**Tư duy:** mặc định vSwitch chỉ chuyển frame tới MAC đích → VM IDS chỉ thấy traffic của chính nó. **Promiscuous mode** (hoặc vDS port mirroring/ERSPAN) mới cho nhận mọi frame. VLAN 4095 chỉ có nghĩa là "trunk mọi VLAN tới guest" (vẫn cần promiscuous để thấy frame của máy khác); "MAC address changes"/"Forged transmits" liên quan việc **gửi/đổi** MAC, không phải nhận bản sao.',
        ['Switch ảo mặc định chuyển frame dựa trên gì?']),
])

P3C = M('p3-defense', 'p3', '🏰', 'Thiết kế phòng thủ theo chiều sâu & Anti-DDoS (câu 10 điểm)', 20, """
### Khung trả lời 10 điểm (người chấm tìm đủ 3 lớp × loại tấn công)
| Lớp | Câu hỏi tự đặt | Ví dụ biện pháp |
|---|---|---|
| **Network / Anti-DDoS / WAF** | Chặn được sớm nhất ở đâu? Cái gì vượt khả năng on-prem? | Scrubbing/BGP diversion, Flowspec, RTBH (đánh đổi), SYN proxy, CDN/WAF, rate-limit đa chiều (IP, user, ASN, fingerprint JA4), challenge |
| **Application logic** | Lỗ hổng gốc là gì? Sửa ở code ra sao? | MFA/step-up, lockout mềm theo tài khoản, kiểm tra mật khẩu lộ, object-level authorization, ID khó đoán, circuit breaker, cache |
| **Monitoring / Alerting** | Phát hiện bằng chỉ số nào? Ai làm gì khi có cảnh báo? | NetFlow (bps/pps), CPS, tỷ lệ 4xx/5xx, p95 latency, login fail ratio, SIEM correlation, runbook/playbook |

### Bảng tra nhanh DDoS → đối sách
| Tầng | Kiểu | Đối sách đúng | Đối sách **sai** hay gặp |
|---|---|---|---|
| L3/4 volumetric | UDP/NTP/DNS/Memcached amp | Upstream scrubbing, Flowspec drop sport | Chặn IP trên server (uplink đã nghẽn) |
| L4 protocol | SYN flood | SYN cookies, SYN proxy | Chặn IP nguồn (giả mạo) |
| L4 protocol | ACK/RST flood | Stateful drop INVALID, rate-limit | Tăng conntrack mãi mãi |
| L7 | HTTP GET/POST flood, cache-busting | Challenge, rate-limit đa chiều, cache key chuẩn hóa | Chỉ rate-limit theo IP (proxy dân cư) |
| L7 | Slowloris / slow POST | Timeout ngắn, `limit_conn`, reverse proxy event-driven | Tăng `worker_connections` vô hạn |

### Tư duy "credential stuffing + IDOR"
- Credential stuffing **không phải** brute-force: mỗi tài khoản chỉ thử 1–2 lần, IP xoay vòng → rate-limit theo IP thất bại → cần chiều **username, device, fingerprint, tỷ lệ fail toàn cục**.
- IDOR **không** sửa bằng ID ngẫu nhiên – đó chỉ là lớp phụ. Sửa bằng **kiểm tra quyền sở hữu từng object** ở server.
""", [
    mcq('g1', 'Website bị **SYN flood 6 Mpps** từ IP giả mạo, uplink 10 Gbps chưa đầy nhưng firewall stateful báo conntrack đầy. Ưu tiên xử lý?',
        ['SYN cookies/SYN proxy và đưa lọc SYN ra trước firewall stateful (Anti-DDoS hoặc NOTRACK/XDP)',
         'Chặn top 1000 IP nguồn gửi nhiều SYN nhất bằng ipset trên chính firewall stateful đang bị đầy',
         'Kích hoạt RTBH cho IP website để bảo vệ phần còn lại của hạ tầng ngay lập tức không chờ đợi',
         'Tăng nf_conntrack_max lên 50 triệu và chờ đợt tấn công kết thúc, không cần thay đổi kiến trúc'],
        '**Tư duy:** xác định **điểm nghẽn**: không phải băng thông mà là **state** trên firewall. IP giả mạo ⇒ chặn IP vô nghĩa. RTBH tự làm sập dịch vụ khi chưa cần. Tăng conntrack chỉ dời điểm vỡ. Giải pháp: không để SYN giả tạo state (SYN proxy xác thực bắt tay trước).',
        ['Thứ gì đang cạn: băng thông, pps hay bảng state?']),
    short('g2', 'API `/api/login` bị credential stuffing qua 15 000 IP proxy dân cư (mỗi IP 2–3 request/giờ) và `/api/orders/{id}` bị vét ID. Đề xuất phòng thủ **3 lớp** (≈10 dòng).',
          """**Network/WAF:** bot management (fingerprint JA4, header order, hành vi), challenge cho client lạ, rate-limit theo **username/device/ASN** (không chỉ IP), IP reputation proxy dân cư; rule WAF khi một phiên truy cập nhiều `order_id` khác nhau.
**Application:** MFA/step-up theo rủi ro, chặn mật khẩu đã lộ (HIBP k-anonymity), lockout mềm + thông báo, lỗi đăng nhập chung chung; **kiểm tra `order.owner_id == session.user_id`** ở server, trả 404 đồng nhất, ID UUID là lớp phụ; giới hạn số order khác nhau/phiên.
**Monitoring:** tỷ lệ login fail **toàn cục** so với baseline, số username/ASN, login thành công từ thiết bị mới sau chuỗi fail, một token gọi nhiều ID tuần tự; SIEM correlation + playbook (revoke session, buộc reset mật khẩu, thông báo khách hàng).""",
          '**Tư duy:** (1) gạch ra **vì sao cách đơn giản thất bại** (IP xoay vòng → rate-limit IP vô dụng; ID ngẫu nhiên không thay kiểm tra quyền) – đây là điểm phân loại ứng viên; (2) điền đủ 3 lớp cho **từng** tấn công; (3) mỗi biện pháp nêu **cơ chế**, không chỉ tên sản phẩm.',
          ['Viết 1 câu giải thích vì sao rate-limit theo IP thất bại.', 'IDOR sửa ở lớp nào là gốc?']),
])

# ======================================================================
# P4 – Scripting (Pyodide)
# ======================================================================
PARSE_TESTS = r'''
from datetime import datetime, timezone
OK = '1.2.3.4 - - [08/Dec/2026:10:00:01 +0700] "GET /a/b?x=1 HTTP/1.1" 404 196 "-" "curl/8.0" 1200'
def t_ok():
    r = parse_line(OK)
    assert r is not None, "dòng hợp lệ lại trả về None"
    assert len(r) == 4, "phải trả về tuple 4 phần tử (epoch, ip, path, status)"
    ep, ip, path, st = r
    assert ip == "1.2.3.4", f"ip sai: {ip!r}"
    assert path == "/a/b", f"path phải bỏ query string: {path!r}"
    assert st == 404 and isinstance(st, int), f"status phải là int 404: {st!r}"
    exp = datetime(2026, 12, 8, 3, 0, 1, tzinfo=timezone.utc).timestamp()
    assert abs(ep - exp) < 1e-6, f"epoch sai (nhớ múi giờ +0700): {ep} != {exp}"
check("Parse dòng hợp lệ (ip, path bỏ query, status int, epoch UTC)", t_ok)
def t_bad():
    for bad in ["", "-", 'GET / HTTP/1.1', '1.2.3.4 - - [08/Dec/2026:10:0', '1.2.3.4 - - [99/Foo/2026:25:61:00 +0700] "GET / HTTP/1.1" 200 1 "-" "x" 1',
                '1.2.3.4 - - [08/Dec/2026:10:00:01 +0700] "GET / HTTP/1.1" 2OO 1 "-" "x" 1', '\x16\x03\x01\x00']:
        assert parse_line(bad) is None, f"dòng hỏng phải trả None: {bad!r}"
check("Dòng hỏng / ngày sai / status sai → None (không ném exception)", t_bad)
def t_post():
    r = parse_line('10.0.0.9 - admin [08/Dec/2026:23:59:59 +0700] "POST /api/login HTTP/2.0" 401 98 "https://x/" "Mozilla/5.0 (X11)" 5321')
    assert r and r[2] == "/api/login" and r[3] == 401 and r[1] == "10.0.0.9", f"kết quả: {r!r}"
check("Có user, HTTP/2.0, UA có dấu cách", t_post)
'''
PARSE_STARTER = r'''
import re
from datetime import datetime

LINE_RE = re.compile(r"")   # TODO: viết regex cho combined log

def parse_line(line):
    """Trả về (epoch: float, ip: str, path: str, status: int) hoặc None nếu dòng hỏng."""
    # TODO
    return None
'''
PARSE_SOLUTION = r'''
import re
from datetime import datetime

LINE_RE = re.compile(
    r'^(?P<ip>\d{1,3}(?:\.\d{1,3}){3}) \S+ \S+ \[(?P<ts>[^\]]+)\] '
    r'"(?P<method>[A-Z]+) (?P<path>\S+) HTTP/[\d.]+" (?P<status>\d{3}) (?P<size>\d+|-)')

def parse_line(line):
    m = LINE_RE.match(line)
    if not m:
        return None
    try:
        ts = datetime.strptime(m["ts"], "%d/%b/%Y:%H:%M:%S %z")
    except ValueError:
        return None
    return ts.timestamp(), m["ip"], m["path"].split("?", 1)[0], int(m["status"])
'''

WIN_STARTER = r'''
from collections import deque

def max_in_window(timestamps, window=60):
    """timestamps đã sắp tăng dần (giây). Trả về số sự kiện lớn nhất nằm trong
    một cửa sổ nửa mở dài `window` giây (hai mốc cách nhau >= window thì KHÔNG cùng cửa sổ)."""
    # TODO: dùng deque, mỗi phần tử vào/ra đúng 1 lần -> O(n)
    return 0
'''
WIN_SOLUTION = r'''
from collections import deque

def max_in_window(timestamps, window=60):
    q, best = deque(), 0
    for t in timestamps:
        q.append(t)
        while t - q[0] >= window:
            q.popleft()
        best = max(best, len(q))
    return best
'''
WIN_TESTS = r'''
check("Danh sách rỗng → 0", lambda: _eq(max_in_window([]), 0))
check("26 sự kiện cách nhau 1 s → 26", lambda: _eq(max_in_window(list(range(26))), 26))
check("Hai mốc cách đúng 60 s không cùng cửa sổ (nửa mở) → 1", lambda: _eq(max_in_window([0, 60]), 1))
check("Cách 59.9 s vẫn cùng cửa sổ → 2", lambda: _eq(max_in_window([0, 59.9]), 2))
check("Burst vắt qua ranh giới phút (12 + 14) → 26", lambda: _eq(max_in_window([48 + i for i in range(26)]), 26))
check("Quét chậm 1 sự kiện / 3.4 s → 18", lambda: _eq(max_in_window([i * 3.4 for i in range(90)]), 18))
def t_perf():
    import time
    ts = [i // 100 for i in range(200_000)]   # 100 sự kiện mỗi giây
    t0 = time.time(); r = max_in_window(ts); dt = time.time() - t0
    _eq(r, 6000); assert dt < 3, f"quá chậm ({dt:.1f}s) – có đang lặp lồng nhau O(n²)?"
check("200 000 sự kiện chạy nhanh (O(n))", t_perf)
'''

ANALYZE_SAMPLE = [
    '9.9.9.9 - - [08/Dec/2026:10:00:00 +0700] "GET / HTTP/1.1" 200 5100 "-" "ua" 100',
] + ['5.5.5.5 - - [08/Dec/2026:10:00:%02d +0700] "GET /wp-login.php?x=%d HTTP/1.1" 404 196 "-" "scan" 100' % (i, i) for i in range(0, 8)] + [
    'garbage line',
    '6.6.6.6 - - [08/Dec/2026:10:00:10 +0700] "POST /api/login HTTP/1.1" 401 98 "-" "ua" 100',
    '6.6.6.6 - - [08/Dec/2026:10:01:20 +0700] "POST /api/login HTTP/1.1" 401 98 "-" "ua" 100',
    '6.6.6.6 - - [08/Dec/2026:10:02:30 +0700] "POST /api/login HTTP/1.1" 401 98 "-" "ua" 100',
    '7.7.7.7 - - [08/Dec/2026:10:00:58 +0700] "GET /admin HTTP/1.1" 403 199 "-" "ua" 100',
    '7.7.7.7 - - [08/Dec/2026:10:00:59 +0700] "GET /admin HTTP/1.1" 403 199 "-" "ua" 100',
    '7.7.7.7 - - [08/Dec/2026:10:01:00 +0700] "GET /admin HTTP/1.1" 403 199 "-" "ua" 100',
    '7.7.7.7 - - [08/Dec/2026:10:01:01 +0700] "GET /admin HTTP/1.1" 500 199 "-" "ua" 100',
    '',
]
ANALYZE_STARTER = r'''
import re, json
from collections import Counter, defaultdict, deque
from datetime import datetime, timezone

ERR = {401, 403, 404, 500}
LINE_RE = re.compile(
    r'^(?P<ip>\d{1,3}(?:\.\d{1,3}){3}) \S+ \S+ \[(?P<ts>[^\]]+)\] '
    r'"(?P<method>[A-Z]+) (?P<path>\S+) HTTP/[\d.]+" (?P<status>\d{3}) (?P<size>\d+|-)')

def analyze(lines, threshold=3, window=60, min_endpoint_errors=3):
    """Trả về dict: summary{total_lines, parsed, malformed, threshold, window_seconds},
    flagged_ips[{ip, max_errors_in_window, window_start, total_errors}] (lỗi > threshold),
    suspicious_endpoints[{path, errors, status_counts}] (errors >= min_endpoint_errors)."""
    # TODO: một vòng lặp duy nhất qua `lines` (có thể là file object rất lớn)
    return {}
'''
ANALYZE_TESTS = r'''
SAMPLE = __SAMPLE__
EXPECTED = __EXPECTED__
R = analyze(iter(SAMPLE))
check("summary đúng (total/parsed/malformed)", lambda: _eq({k: R.get("summary", {}).get(k) for k in ("total_lines", "parsed", "malformed")},
      {k: EXPECTED["summary"][k] for k in ("total_lines", "parsed", "malformed")}))
check("Tập IP bị gắn cờ đúng (> threshold, cửa sổ trượt)", lambda: _eq(sorted(x["ip"] for x in R.get("flagged_ips", [])), sorted(x["ip"] for x in EXPECTED["flagged_ips"])))
check("max_errors_in_window & window_start đúng", lambda: _eq({x["ip"]: (x["max_errors_in_window"], x["window_start"]) for x in R.get("flagged_ips", [])},
      {x["ip"]: (x["max_errors_in_window"], x["window_start"]) for x in EXPECTED["flagged_ips"]}))
check("suspicious_endpoints đúng (path bỏ query, status_counts)", lambda: _eq({x["path"]: x["status_counts"] for x in R.get("suspicious_endpoints", [])},
      {x["path"]: x["status_counts"] for x in EXPECTED["suspicious_endpoints"]}))
def t_stream():
    def gen():
        yield from SAMPLE
    analyze(gen())
check("Chạy được với generator (không dùng len()/index – sẵn sàng cho file lớn)", t_stream)
'''

BL_STARTER = r'''
import ipaddress, json

def build_blocklist(flagged, whitelist_cidrs, already_blocked):
    """flagged: list IP (có thể trùng, có thể có chuỗi rác).
    Trả về list IP hợp lệ, KHÔNG thuộc whitelist, CHƯA bị chặn, không trùng, sắp xếp theo giá trị IP."""
    # TODO
    return []

def make_payload(ips, ttl_seconds=3600):
    """Trả về chuỗi JSON: {"action": "block", "ttl_seconds": ..., "ips": [...]}"""
    # TODO
    return ""
'''
BL_SOLUTION = r'''
import ipaddress, json

def build_blocklist(flagged, whitelist_cidrs, already_blocked):
    nets = [ipaddress.ip_network(c, strict=False) for c in whitelist_cidrs]
    done = {ipaddress.ip_address(x) for x in already_blocked}
    out = set()
    for raw in flagged:
        try:
            ip = ipaddress.ip_address(str(raw).strip())
        except ValueError:
            continue
        if ip in done or any(ip in n for n in nets):
            continue
        out.add(ip)
    return [str(x) for x in sorted(out, key=lambda a: (a.version, a))]   # IPv4 trước IPv6

def make_payload(ips, ttl_seconds=3600):
    return json.dumps({"action": "block", "ttl_seconds": int(ttl_seconds), "ips": list(ips)})
'''
BL_TESTS = r'''
import json
F = ["45.142.212.17", "10.0.5.20", "45.142.212.17", "103.97.125.11", "not-an-ip", "1.1.1.1", "203.0.113.9 ", "2001:db8::1"]
WL = ["10.0.0.0/8", "1.1.1.0/24"]
DONE = ["103.97.125.11"]
check("Lọc whitelist, đã chặn, trùng, rác; sắp theo IP", lambda: _eq(build_blocklist(F, WL, DONE), ["45.142.212.17", "203.0.113.9", "2001:db8::1"]))
check("Danh sách rỗng → []", lambda: _eq(build_blocklist([], WL, DONE), []))
def t_payload():
    p = json.loads(make_payload(["1.2.3.4"], 600))
    _eq(p, {"action": "block", "ttl_seconds": 600, "ips": ["1.2.3.4"]})
check("make_payload đúng JSON", t_payload)
'''

P4A = M('p4-script', 'p4', '🐍', 'Scripting log lớn: parse, cửa sổ trượt, báo cáo (chạy Python ngay trong trình duyệt)', 40, """
### Khung chuẩn của mọi script xử lý log (học thuộc để viết trong 5 phút)
```python
import argparse, json, re, sys
from collections import Counter, defaultdict, deque
from datetime import datetime, timezone

LINE_RE = re.compile(r'^(?P<ip>\\S+) \\S+ \\S+ \\[(?P<ts>[^\\]]+)\\] "(?P<m>[A-Z]+) (?P<path>\\S+) [^"]*" (?P<st>\\d{3}) ')

def parse_line(line):            # 1) parse một dòng → tuple hoặc None, KHÔNG ném lỗi
    ...

def analyze(lines, n, window):   # 2) một vòng lặp, cấu trúc dữ liệu nhỏ
    ...

def main(argv=None):             # 3) argparse + mở file streaming + ghi JSON + exit code
    ap = argparse.ArgumentParser(); ap.add_argument("log"); ap.add_argument("-n", type=int, default=20)
    args = ap.parse_args(argv)
    with open(args.log, encoding="utf-8", errors="replace") as fh:   # streaming, chịu byte lỗi
        report = analyze(fh, args.n, 60)
    json.dump(report, open("report.json", "w"), indent=2, ensure_ascii=False)
    return 0

if __name__ == "__main__":
    sys.exit(main())
```

### 5 nguyên tắc người chấm nhìn vào
1. **Streaming:** `for line in fh` – không `read()`, không `readlines()`, không `list(fh)` → file 500 MB vẫn chạy với vài MB RAM.
2. **Chịu lỗi từng dòng:** regex không khớp / `strptime` lỗi / status không phải số → đếm `malformed` và `continue`.
3. **Thời gian chuẩn hóa:** parse cả múi giờ (`%z`), so sánh bằng epoch, xuất ISO **UTC** (`...Z`).
4. **Thuật toán đúng:** cửa sổ trượt bằng `deque` – mỗi phần tử vào/ra **một lần** → O(n). Đếm theo phút cố định sẽ **bỏ sót** burst vắt qua ranh giới phút.
5. **Code sạch:** hàm nhỏ có docstring, `argparse`, không hard-code đường dẫn/token, exit code ≠ 0 khi lỗi.

### Cửa sổ trượt bằng deque – hình dung
```
thời gian:  0   1   2 ... 47  48  49 ... 59 | 60  61 ... 73
deque:     [0]  [0,1] ...                   | t=60: bỏ 0 (60-0 >= 60) → giữ (1..60]
max = độ dài lớn nhất của deque tại mọi thời điểm
```
Mỗi IP một deque: `windows = defaultdict(deque)`; bộ nhớ ~ số IP × số sự kiện trong 60 s.

### Bash khi cần nhanh (và hạn chế của nó)
```bash
awk '$9 ~ /^(401|403|404|500)$/ {split($4,t,":"); print $1, t[2]":"t[3]}' access.log | sort | uniq -c | awk '$1>20'
```
→ đếm theo **phút cố định** – nêu được hạn chế này khi phỏng vấn là điểm cộng.

> Bài tập bên dưới chạy **Python thật trong trình duyệt** (Pyodide, tải ~10 MB lần đầu). Viết code → bấm **▶ Chạy kiểm thử** → sửa đến khi tất cả ✔.
""", [
    pycode('h1', 'Viết `parse_line(line)` cho Apache combined log: trả về `(epoch, ip, path_bỏ_query, status_int)` hoặc `None` với dòng hỏng.',
           PARSE_STARTER, PARSE_TESTS, PARSE_SOLUTION,
           '**Tư duy:** (1) regex **neo đầu** `^` và chỉ bắt các trường cần dùng; (2) request line có thể có dấu cách trong UA – dùng `"[^"]*"` cho các trường sau; (3) `strptime(..., "%d/%b/%Y:%H:%M:%S %z")` ném `ValueError` với ngày sai → bọc `try`; (4) status `\\d{3}` tự loại `2OO`; (5) `path.split("?", 1)[0]` bỏ query.',
           ['Bắt đầu regex bằng `^(?P<ip>\\d{1,3}(?:\\.\\d{1,3}){3}) \\S+ \\S+ \\[(?P<ts>[^\\]]+)\\]`',
            'Request: `"(?P<method>[A-Z]+) (?P<path>\\S+) HTTP/[\\d.]+"` rồi ` (?P<status>\\d{3})`', 'Ngày: `datetime.strptime(ts, "%d/%b/%Y:%H:%M:%S %z").timestamp()`']),
    pycode('h2', 'Viết `max_in_window(timestamps, window=60)` – số sự kiện lớn nhất trong một cửa sổ trượt nửa mở, độ phức tạp O(n).',
           WIN_STARTER, WIN_TESTS, WIN_SOLUTION,
           '**Tư duy:** giữ deque các mốc còn "sống" trong cửa sổ kết thúc tại `t`. Thêm `t`, rồi bỏ đầu deque khi `t - q[0] >= window` (nửa mở: đúng 60 s là **ra ngoài**). Kích thước deque lúc đó là số sự kiện trong `(t-60, t]`. Mỗi phần tử vào/ra một lần ⇒ O(n). Sai lầm hay gặp: dùng `>` thay `>=` (lệch 1 ở biên), hoặc vòng lặp lồng O(n²).',
           ['Mỗi bước: `q.append(t)`; `while t - q[0] >= window: q.popleft()`', 'Cập nhật `best = max(best, len(q))`']),
    None,  # h3 filled below (needs expected output)
    pycode('h4', 'Tự động hóa: viết `build_blocklist()` (lọc whitelist CIDR, IP đã chặn, trùng, rác; hỗ trợ IPv6) và `make_payload()` cho API chặn.',
           BL_STARTER, BL_TESTS, BL_SOLUTION,
           '**Tư duy:** **luôn chuẩn hóa bằng `ipaddress`** – vừa validate (bỏ rác), vừa so sánh đúng (`"203.0.113.9 "` có dấu cách), vừa kiểm tra thuộc CIDR (`ip in network`), vừa sắp xếp theo **giá trị** chứ không theo chuỗi (`"10.0.0.9" > "10.0.0.10"` khi so chuỗi!). Whitelist là bắt buộc trong vận hành: chặn nhầm IP monitoring/đối tác/NAT văn phòng = tự gây sự cố.',
           ['`ipaddress.ip_network(c, strict=False)` cho whitelist', 'Dùng `set` để bỏ trùng; IPv4 và IPv6 không so sánh trực tiếp được → `sorted(out, key=lambda a: (a.version, a))`']),
    mcq('h5', 'Script tự động đẩy blocklist lên firewall mỗi 5 phút. Thiết kế nào **an toàn** nhất?',
        ['Dry-run mặc định, token từ biến môi trường, TTL cho mỗi IP, whitelist, log ai/khi nào chặn',
         'Token ghi thẳng trong code cho tiện, chặn vĩnh viễn để attacker không quay lại được nữa',
         'Chặn toàn bộ /16 của IP vi phạm để chắc chắn bắt hết botnet cùng nhà cung cấp mạng',
         'Bỏ qua lỗi API và thử lại liên tục không giới hạn cho đến khi firewall nhận được lệnh'],
        '**Tư duy:** automation chặn traffic là thao tác **có thể tự gây sự cố** → cần cơ chế an toàn: dry-run, whitelist, TTL (IP proxy dân cư được tái sử dụng), audit log, retry có giới hạn + backoff, secret không nằm trong code/git. Chặn /16 gây chặn nhầm diện rộng.',
        ['Điều gì xảy ra nếu script chặn nhầm IP của chính hệ thống giám sát?']),
    mcq('h6', 'Prometheus có counter `node_network_receive_packets_total{device="eth0"}`. Biểu thức nào cho **PPS** nhận trên eth0?',
        ['rate(node_network_receive_packets_total{device="eth0"}[1m])',
         'node_network_receive_packets_total{device="eth0"} / 60',
         'increase(node_network_receive_packets_total{device="eth0"}[1m])',
         'sum(node_network_receive_packets_total{device="eth0"}) by (device)'],
        '**Tư duy:** counter chỉ **tăng dần** từ lúc khởi động – giá trị tuyệt đối vô nghĩa. `rate()` = tốc độ tăng **mỗi giây** trung bình trong cửa sổ (tự xử lý counter reset) ⇒ chính là PPS. `increase([1m])` là số gói **trong 1 phút** (= rate × 60). CPS của Nginx tương tự: `rate(nginx_connections_accepted[1m])`.',
        ['Counter khác gauge thế nào?']),
])


def _expected_analyze():
    import solve01_access_log as s
    return s.analyze(iter(ANALYZE_SAMPLE), 3, 60, 3)


def build():
    exp = _expected_analyze()
    tests = ANALYZE_TESTS.replace('__SAMPLE__', json.dumps(ANALYZE_SAMPLE, ensure_ascii=False)).replace(
        '__EXPECTED__', json.dumps(exp, ensure_ascii=False))
    sol = PARSE_SOLUTION.strip() + '\n\n' + r'''
from collections import Counter, defaultdict, deque
from datetime import timezone
ERR = {401, 403, 404, 500}

def iso(e):
    return datetime.fromtimestamp(e, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

def analyze(lines, threshold=3, window=60, min_endpoint_errors=3):
    win, peak, tot = defaultdict(deque), {}, Counter()
    eps = defaultdict(Counter)
    total = bad = 0
    for line in lines:
        total += 1
        r = parse_line(line.rstrip("\r\n"))
        if r is None:
            bad += 1
            continue
        ts, ip, path, st = r
        if st not in ERR:
            continue
        tot[ip] += 1
        eps[path][str(st)] += 1
        q = win[ip]; q.append(ts)
        while ts - q[0] >= window:
            q.popleft()
        if len(q) > peak.get(ip, (0, 0))[0]:
            peak[ip] = (len(q), q[0])
    flagged = sorted(({"ip": ip, "max_errors_in_window": c, "window_start": iso(w), "total_errors": tot[ip]}
                      for ip, (c, w) in peak.items() if c > threshold), key=lambda x: (-x["max_errors_in_window"], x["ip"]))
    endpoints = sorted(({"path": p, "errors": sum(c.values()), "status_counts": dict(sorted(c.items()))}
                        for p, c in eps.items() if sum(c.values()) >= min_endpoint_errors), key=lambda x: (-x["errors"], x["path"]))
    return {"summary": {"total_lines": total, "parsed": total - bad, "malformed": bad, "threshold": threshold, "window_seconds": window},
            "flagged_ips": flagged, "suspicious_endpoints": endpoints}
'''
    h3 = pycode('h3', 'Ghép lại: viết `analyze(lines, threshold=3, window=60, min_endpoint_errors=3)` trả về dict đúng schema của đề thi. Dữ liệu kiểm thử có dòng rác, IP vắt qua ranh giới phút, IP lỗi rải rác (không bị gắn cờ).',
                ANALYZE_STARTER, tests, sol,
                '**Tư duy:** một vòng `for` duy nhất, mọi bộ đếm cập nhật tại chỗ: `total` (mọi dòng), `malformed` (parse None), deque theo IP (chỉ sự kiện lỗi), `Counter` theo path. Sau vòng lặp mới dựng output (sắp xếp, định dạng UTC). Kiểm tra trên dữ liệu mẫu: `5.5.5.5` 8 lỗi/8 s → cờ; `7.7.7.7` 4 lỗi **vắt qua phút 10:00→10:01** → cờ (đếm theo phút sẽ chỉ thấy 2+2); `6.6.6.6` 3 lỗi cách nhau ~70 s → không cờ.',
                ['Dùng lại `parse_line` từ bài h1 (đã có `LINE_RE` sẵn).', 'Đếm `total_lines` cho **mọi** dòng, kể cả dòng trống.',
                 '`window_start` = `q[0]` tại thời điểm deque dài nhất, định dạng `%Y-%m-%dT%H:%M:%SZ` theo UTC.'])
    P4A['items'] = [x if x is not None else h3 for x in P4A['items']]
    modules = [P1, P2A, P2B, P2C, P3A, P3B, P3C, P4A]
    # sanity: mcq option balance
    for m in modules:
        for it in m['items']:
            if it['type'] == 'mcq':
                L = [len(o) for o in it['options']]
                assert max(L) / min(L) <= 1.6, (m['id'], it['id'], L)
    return {'version': '2026-12-11.1', 'modules': modules,
            'parts': {'p1': 'Phần 1 – Nền tảng', 'p2': 'Phần 2 – PCAP & Log', 'p3': 'Phần 3 – Code/Config review & Thiết kế phòng thủ',
                      'p4': 'Phần 4 – Scripting & Tự động hóa'}}


if __name__ == '__main__':
    b = build()
    print(len(b['modules']), 'modules')
