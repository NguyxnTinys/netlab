# -*- coding: utf-8 -*-
"""Chặng 3 – Phân tích PCAP & log (Phần 2 của đề thi)."""
from practice_lib import M, L, mcq, multi, inp, short, data, R, E, S, num
from practice_assets import SCAN_TXT, ARP_TXT, DNS_TXT, FLOOD_TXT, ACC_TXT, AUTH_TXT, _B32

D_SCAN = data('Bảng gói tin (trích)', 'scan_excerpt.txt', SCAN_TXT)
D_ARP = data('ARP & HTTP (trích)', 'arp_excerpt.txt', ARP_TXT)
D_DNS = data('DNS (trích)', 'dns_excerpt.txt', DNS_TXT)
D_FLOOD = data('Flood (trích)', 'flood_excerpt.txt', FLOOD_TXT)
D_ACC = data('access.log (trích)', 'access_excerpt.log', ACC_TXT)
D_AUTH = data('auth.log (trích)', 'auth_excerpt.log', AUTH_TXT)

NGINX_TXT = """
log_format main '$remote_addr - $remote_user [$time_local] "$request" $status $body_bytes_sent "$http_referer" "$http_user_agent" rt=$request_time urt="$upstream_response_time"';

45.137.21.9 - - [11/Dec/2026:21:14:03 +0700] "POST /api/login HTTP/1.1" 401 52 "-" "python-requests/2.31" rt=0.212 urt="0.210"
45.137.21.9 - - [11/Dec/2026:21:14:03 +0700] "POST /api/login HTTP/1.1" 401 52 "-" "python-requests/2.31" rt=0.198 urt="0.197"
113.22.8.40 - - [11/Dec/2026:21:14:05 +0700] "GET /products?page=2 HTTP/2.0" 200 18234 "https://shop.vn/" "Mozilla/5.0 (iPhone; CPU iPhone OS 18_1)" rt=0.084 urt="0.080"
113.22.8.40 - - [11/Dec/2026:21:14:05 +0700] "GET /static/app.3f9c.js HTTP/2.0" 200 91822 "https://shop.vn/products?page=2" "Mozilla/5.0 (iPhone; CPU iPhone OS 18_1)" rt=0.002 urt="-"
10.0.5.20 - - [11/Dec/2026:21:14:06 +0700] "GET /health HTTP/1.1" 200 2 "-" "kube-probe/1.31" rt=0.001 urt="0.001"
45.137.21.9 - - [11/Dec/2026:21:14:06 +0700] "POST /api/login HTTP/1.1" 200 412 "-" "python-requests/2.31" rt=0.231 urt="0.229"
203.0.113.50 - - [11/Dec/2026:21:14:09 +0700] "GET /report/export?all=1 HTTP/1.1" 504 167 "-" "Mozilla/5.0" rt=60.001 urt="60.000"
"""
D_NGX = data('nginx access.log (có log_format)', 'nginx_excerpt.log', NGINX_TXT)

FWLOG_TXT = """
Dec 11 21:30:01 edge kernel: [FW-DROP] IN=eth0 OUT= MAC=00:50:56:aa:01:02:00:1c:73:00:00:01:08:00 SRC=185.220.101.7 DST=203.0.113.10 LEN=40 TOS=0x00 TTL=241 ID=54321 PROTO=TCP SPT=41234 DPT=23 WINDOW=1024 RES=0x00 SYN URGP=0
Dec 11 21:30:01 edge kernel: [FW-DROP] IN=eth0 OUT= MAC=00:50:56:aa:01:02:00:1c:73:00:00:01:08:00 SRC=185.220.101.7 DST=203.0.113.10 LEN=40 TOS=0x00 TTL=241 ID=54321 PROTO=TCP SPT=41234 DPT=3389 WINDOW=1024 RES=0x00 SYN URGP=0
Dec 11 21:30:02 edge kernel: [FW-DROP] IN=eth0 OUT= MAC=00:50:56:aa:01:02:00:1c:73:00:00:01:08:00 SRC=185.220.101.7 DST=203.0.113.11 LEN=40 TOS=0x00 TTL=241 ID=54321 PROTO=TCP SPT=41234 DPT=23 WINDOW=1024 RES=0x00 SYN URGP=0
Dec 11 21:30:05 edge kernel: [FW-DROP] IN=eth0 OUT= MAC=00:50:56:aa:01:02:00:1c:73:00:00:01:08:00 SRC=10.20.0.15 DST=203.0.113.10 LEN=60 TOS=0x00 TTL=57 ID=0 DF PROTO=TCP SPT=50211 DPT=22 WINDOW=64240 RES=0x00 SYN URGP=0
"""
D_FW = data('iptables LOG (trích)', 'fw_excerpt.log', FWLOG_TXT)

# ======================================================================
A3_PCAP = M('a3-pcap', 3, 'p2', '🦈', 'PCAP 1: Wireshark/tshark, bộ lọc hiển thị & bộ lọc bắt gói, nhận diện quét', 45,
            ['Dùng thành thạo display filter (Wireshark) và capture filter (BPF/tcpdump)',
             'Áp dụng quy trình 5 bước để khoanh vùng nhanh một file PCAP lớn',
             'Kết luận kiểu quét, cổng mở/đóng/lọc từ bảng gói tin'],
            ['c1-transport', 's2-attacks'], [
    L('Wireshark & tshark: giao diện và cú pháp display filter', r"""
### Những chức năng dùng trong 90 % bài thi
- **Statistics → Capture File Properties** (thời lượng, số gói), **Protocol Hierarchy** (tỷ lệ từng giao thức), **Conversations / Endpoints** (ai nói với ai, bao nhiêu), **I/O Graphs** (gói/giây theo thời gian).
- **Follow → TCP/HTTP Stream**: ghép lại toàn bộ nội dung một phiên.
- **File → Export Objects → HTTP**: lấy ra các file đã truyền qua HTTP.
- **View → Time Display Format → UTC Date and Time**: luôn dùng chế độ này khi dựng timeline.
- Cột **Info** hiển thị `Seq/Ack` **tương đối** (bắt đầu từ 0) – đây là thiết lập mặc định.

### Cú pháp display filter
Dùng **tên trường** theo dạng `giao_thức.trường`:
| Toán tử | Ví dụ |
|---|---|
| `==`, `!=`, `>`, `<` | `ip.src == 10.0.0.5`, `frame.len > 1000` |
| `&&` `||` `!` | `tcp && !(tcp.port == 443)` |
| `contains` (chuỗi con) | `http.request.uri contains "../"` |
| `matches` (regex, PCRE) | `dns.qry.name matches "^[a-z2-7]{30,}\\."` |
| `in {…}` | `tcp.dstport in {22 3389 5900}` |
| Cờ TCP | `tcp.flags.syn == 1 && tcp.flags.ack == 0`, hoặc `tcp.flags == 0x002` |
| Phân tích sẵn của Wireshark | `tcp.analysis.retransmission`, `tcp.analysis.flags`, `arp.duplicate-address-detected` |
| HTTP | `http.request.method == "POST"`, `http.response.code >= 400`, `http.host` |
| DNS / TLS | `dns.qry.type == 16` (TXT), `tls.handshake.extensions_server_name` (SNI) |

`ip.addr == X` khớp **cả hai chiều**. `ip.addr != X` **không** có nghĩa "không liên quan tới X" – hãy viết `!(ip.addr == X)`.

### tshark để trả lời câu hỏi định lượng
```bash
tshark -r cap.pcap -q -z conv,tcp                    # bảng conversation
tshark -r cap.pcap -q -z endpoints,ip
tshark -r cap.pcap -Y 'tcp.flags==0x012' -T fields -e ip.src -e tcp.srcport | sort -u   # cổng mở
tshark -r cap.pcap -q -z io,stat,1,"tcp.flags==0x002"  # số SYN mỗi giây
tshark -r cap.pcap -Y dns -T fields -e frame.time_epoch -e dns.qry.name
```
""", [
        inp('p1', 'VD', 'Viết **display filter** hiển thị các gói SYN/ACK **gửi từ** host `172.20.1.10`.',
            R(r"ip\.src\s*==\s*172\.20\.1\.10.*tcp\.flags\.syn\s*==\s*1.*tcp\.flags\.ack\s*==\s*1|tcp\.flags\.syn\s*==\s*1.*tcp\.flags\.ack\s*==\s*1.*ip\.src\s*==\s*172\.20\.1\.10|ip\.src\s*==\s*172\.20\.1\.10.*tcp\.flags\s*==\s*0x0*12|tcp\.flags\s*==\s*0x0*12.*ip\.src\s*==\s*172\.20\.1\.10"),
            'ip.src==172.20.1.10 && tcp.flags.syn==1 && tcp.flags.ack==1   (hoặc tcp.flags==0x012)',
            '"Gửi từ" ⇒ dùng `ip.src` (không dùng `ip.addr` vì nó khớp cả hai chiều). SYN/ACK ⇒ cả hai cờ đều bật. Không dùng cú pháp BPF (`src host`) trong display filter.', [], placeholder='ip.src==...'),
        inp('p2', 'VD', 'Viết display filter tìm mọi **request POST** tới đường dẫn chứa `/login`.',
            R(r'^(?=.*http\.request\.method\s*==\s*"?post"?)(?=.*http\.request\.uri\s*(contains|matches|~)\s*"[^"]*/login).*$'),
            'http.request.method == "POST" && http.request.uri contains "/login"',
            'Hai điều kiện ghép bằng `&&`: phương thức (chuỗi phải đặt trong nháy kép) và `contains` trên URI. Dùng tiếp *Statistics → HTTP → Requests* hoặc Conversations để xem nguồn nào gửi nhiều nhất ⇒ brute-force.', [], placeholder='http...'),
    ]),
    L('Capture filter (BPF/tcpdump) và offset byte', r"""
### Display filter và capture filter khác nhau thế nào
- **Capture filter** quyết định **cái gì được ghi** (lọc ngay lúc bắt gói). Dùng khi traffic lớn, ví dụ chỉ ghi SYN khi nghi bị SYN flood.
- **Display filter** chỉ ẩn/hiện trên dữ liệu **đã ghi**.
- Hai loại có **cú pháp khác nhau** – nhầm lẫn giữa chúng là lỗi hay gặp nhất.

### Cú pháp BPF
`host 10.0.0.5` · `src net 10.0.0.0/8` · `port 53` · `tcp dst port 443` · `not port 22` · `icmp` · `vlan 10` · kết hợp bằng `and`, `or`, `not` và ngoặc.

### Lọc theo byte: `proto[offset:size]`
- TCP header: byte **13** là **byte cờ**. Các bit: FIN = 1, SYN = 2, RST = 4, PSH = 8, ACK = 16, URG = 32 (ECE = 64, CWR = 128).
```
 bit:   CWR ECE URG ACK PSH RST SYN FIN
 giá trị:128  64  32  16   8   4   2   1
```
- **Chỉ SYN** (SYN bật, ACK tắt): `tcp[13] & 18 == 2`. Tức là xét riêng 2 bit SYN và ACK (18 = 16 + 2), kết quả phải là SYN. Cách viết dễ đọc hơn: `tcp[tcpflags] & (tcp-syn|tcp-ack) == tcp-syn`.
- **SYN/ACK**: `tcp[13] & 18 == 18`. **Có RST**: `tcp[tcpflags] & tcp-rst != 0`. **Xmas** (FIN + PSH + URG = 41): `tcp[13] & 41 == 41`.
- ICMP echo request: `icmp[icmptype] == icmp-echo`. Gói lớn: `greater 1000`.

```bash
tcpdump -ni eth0 -w syn.pcap 'tcp[13] & 18 == 2'          # chỉ ghi SYN
tcpdump -nn -r cap.pcap 'udp src port 123' | head          # đọc lại, lọc NTP response
tcpdump -ni eth0 -c 1000 -w sample.pcap 'not port 22'      # lấy mẫu, bỏ phiên SSH của chính mình
```
""", [
        inp('p3', 'VDC', 'Viết **capture filter BPF** chỉ ghi các gói **SYN thuần** (có SYN, không có ACK).',
            R(r"tcp\s*\[\s*(13|tcpflags)\s*\]\s*(&\s*\(?\s*(18|0x12|tcp-syn\s*\|\s*tcp-ack)\s*\)?\s*)?==?\s*(2|0x0?2|tcp-syn)\b"),
            "tcp[tcpflags] & (tcp-syn|tcp-ack) == tcp-syn   (hoặc tcp[13] & 18 == 2, tcp[13] == 2)",
            'Byte 13 là byte cờ; mặt nạ 18 giữ lại hai bit SYN và ACK; kết quả bằng 2 ⇒ chỉ có SYN. `tcp[13] == 2` chặt hơn: nó loại cả các SYN có kèm ECE/CWR (SYN có bật ECN).',
            ['SYN = 2, ACK = 16.'], placeholder='tcp[...] ...'),
        mcq('p4', 'VD', 'Capture filter `tcp[13] & 41 == 41` bắt loại gói nào?',
            ['Xmas scan – các gói bật đồng thời cả ba cờ FIN, PSH và URG (1 + 8 + 32)',
             'SYN flood – các gói chỉ bật cờ SYN và không bật cờ ACK trong byte cờ TCP',
             'RST flood – các gói bật cờ RST và ACK trong byte cờ của TCP header',
             'NULL scan – các gói không bật bất kỳ cờ nào trong byte cờ của TCP header'],
            '41 = 32 (URG) + 8 (PSH) + 1 (FIN) ⇒ đúng tổ hợp cờ của Xmas scan. Phân tích giá trị bit: bài toán đọc BPF luôn quy về việc cộng các trọng số bit.', ['Phân tích 41 thành tổng các lũy thừa của 2.']),
    ]),
    L('Quy trình 5 bước và bài thực hành nhận diện quét', r"""
### Quy trình 5 bước (đừng đọc từ gói số 1!)
1. **Tổng quan:** Capture File Properties + Protocol Hierarchy ⇒ giao thức nào bất thường (DNS hoặc ICMP chiếm tỷ lệ lớn?).
2. **Ai nói nhiều nhất:** Conversations/Endpoints, sắp theo Packets, Bytes, **Duration**.
   - Một IP chạm tới nhiều cổng hoặc nhiều host ⇒ scan.
   - Một phiên kéo dài hoặc rất nhiều byte ⇒ C2 hoặc exfiltration.
3. **Khoanh vùng** bằng display filter theo từng giả thuyết.
4. **Dựng timeline** theo giờ UTC: mốc bắt đầu và kết thúc của từng hành vi.
5. **Kết luận kèm bằng chứng:** số frame, mốc thời gian, IP, cổng, payload cụ thể. Không viết chung chung "có dấu hiệu tấn công".

### Áp dụng cho câu hỏi về quét
Bám theo ma trận quét ở module **Tấn công mạng**:
1. Lọc các probe từ máy quét.
2. Nhìn **phản hồi của máy đích**: SYN/ACK = mở, RST = đóng, im lặng = lọc.
3. Nhìn **phản ứng của máy quét sau SYN/ACK**: gửi RST = SYN scan, gửi ACK = Connect scan.
""", [
        mcq('p5', 'VD', 'Dựa vào bảng gói tin, `172.20.1.50` đang dùng kiểu quét nào?',
            ['Connect scan – cổng mở được ACK hoàn tất rồi RST/ACK, và cổng nguồn đổi theo từng probe',
             'SYN scan – cổng mở nhận SYN/ACK rồi máy quét gửi RST, không có gói ACK hoàn tất nào',
             'ACK scan – máy quét gửi gói ACK để xác định cổng nào bị firewall lọc hay không lọc',
             'Xmas scan – cổng mở không phản hồi, còn cổng đóng trả về RST/ACK cho máy quét'],
            'Áp dụng bước 3: gói 5, 11, 19 là `[ACK]` **hoàn tất bắt tay** ngay sau SYN/ACK ⇒ Connect scan. Bằng chứng củng cố: cổng nguồn 52144, 52146, 52147… thay đổi theo từng probe (do `connect()` của hệ điều hành cấp phát). Các probe đều là SYN ⇒ không phải ACK hay Xmas scan.',
            ['Tìm gói **từ máy quét** ngay sau một gói `[SYN, ACK]`.'], D_SCAN),
        inp('p6', 'VD', 'Liệt kê **các cổng mở** trên `172.20.1.10`.', S(['22', '80', '8080']), '22, 80, 8080',
            'Cổng mở = **cổng nguồn** của các gói `[SYN, ACK]` do server gửi ra. Trong trình xem, lọc bằng regex `\\[SYN, ACK\\]` ⇒ 22, 80, 8080.', ['Gõ regex `\\[SYN, ACK\\]` vào ô lọc.'], D_SCAN, '22, ...'),
        mcq('p7', 'VDC', 'Cổng 3389 chỉ có SYN rồi SYN gửi lại (retransmission), không có phản hồi nào. Kết luận đúng?',
            ['Filtered – có thiết bị lọc DROP gói (không trả RST) nên máy quét phải gửi lại SYN',
             'Open – server có nhận SYN nhưng đang bận nên chưa kịp trả SYN/ACK trong thời gian chờ',
             'Closed – cổng đóng không phản hồi gì cả, đó là hành vi mặc định của Linux với SYN',
             'Open|filtered – giống kết quả Xmas scan, vì cổng mở luôn im lặng trước mọi probe'],
            'Cùng một host này **có trả RST** cho các cổng đóng (gói 2, 8, 14) ⇒ im lặng ở cổng 3389 nghĩa là gói bị **DROP giữa đường** ⇒ *filtered*. Kết quả *open|filtered* chỉ dùng cho FIN/NULL/Xmas/UDP scan.', [], D_SCAN),
    ]),
], summary=r"""
- Display filter dùng **tên trường** (`ip.src`, `tcp.flags.syn`); capture filter dùng **BPF** (`host`, `port`, `tcp[13]`).
- Byte cờ: FIN 1, SYN 2, RST 4, PSH 8, ACK 16, URG 32 ⇒ SYN thuần là `tcp[13] & 18 == 2`.
- Quy trình: tổng quan → ai nói nhiều → lọc theo giả thuyết → timeline UTC → kết luận có số liệu.
""")

# ======================================================================
A3_PCAP2 = M('a3-pcap2', 3, 'p2', '🧪', 'PCAP 2: ARP/MITM, encoding & DNS tunneling/C2, DDoS trong capture', 45,
             ['Chứng minh MITM bằng ARP + TTL/MAC trong capture',
              'Nhận diện bảng mã base64/base32/hex, ghép và giải mã dữ liệu bị tuồn qua DNS',
              'Phân loại DDoS từ capture; tính pps/bps để báo cáo'],
             ['a3-pcap', 'c1-l2', 'c1-services'], [
    L('ARP spoofing và MITM trong capture', r"""
Bốn dấu hiệu, bám theo cơ chế đã học ở module L2:
1. **ARP reply không có request** đi trước (gratuitous), lặp đều đặn mỗi 1–2 giây.
2. Một IP (thường là **gateway**) được "trả lời" bởi **hai MAC khác nhau** ⇒ Wireshark gắn nhãn `duplicate use of … detected` (`arp.duplicate-address-detected`).
3. Một MAC "sở hữu" **nhiều IP** (vừa là gateway, vừa là nạn nhân).
4. Gói IP xuất hiện **hai lần**: lần đầu tới MAC của kẻ tấn công, lần sau đi ra **từ** MAC của kẻ tấn công với **TTL giảm 1** (máy kẻ tấn công đang forward như một router).

Filter hữu ích: `arp.opcode == 2`, `arp.duplicate-address-detected`, `eth.src == de:ad:be:ef:00:66 && ip`.
""", [
        inp('q1', 'VD', 'MAC address của kẻ tấn công là gì?', R(r'^\s*de[:-]ad[:-]be[:-]ef[:-]00[:-]66\s*$'), 'de:ad:be:ef:00:66',
            '''Gateway 192.168.1.1 có **hai MAC**:
- `00:1a:2b:3c:4d:01` ở gói 2 – trả lời cho một request thật;
- `de:ad:be:ef:00:66` ở gói 3 và 5 – **không ai hỏi**, lặp lại mỗi 2 giây.
Các gói 4 và 6 đầu độc cả chiều về gateway ⇒ MITM hai chiều.''',
            ['Gateway có mấy MAC?', 'Reply nào không có request đi trước?'], D_ARP, 'xx:xx:xx:xx:xx:xx'),
        mcq('q2', 'VDC', 'Gói 7 và 8 giống hệt nhau, nhưng gói 8 có MAC nguồn của kẻ tấn công và TTL 63. Điều này chứng minh gì?',
            ['Gói đi vòng qua máy kẻ tấn công: nhận vào ở MAC giả rồi được forward tiếp với TTL giảm 1',
             'Client gửi lại (retransmission) vì không nhận được ACK từ server trong thời gian chờ',
             'Switch nhân bản gói do có vòng lặp L2, STP chưa hội tụ nên frame bị lặp lại hai lần',
             'Port mirroring ghi trùng gói, không có ý nghĩa bảo mật, có thể bỏ qua khi phân tích'],
            'Áp dụng bài "hành trình gói": chỉ **router** mới giảm TTL và đổi MAC nguồn. Retransmission giữ nguyên MAC và TTL, có độ trễ RTO. Vòng lặp L2 không đổi TTL. ⇒ máy của kẻ tấn công đang đóng vai router ⇒ bằng chứng MITM còn mạnh hơn cả các gói ARP.', [], D_ARP),
    ]),
    L('Nhận diện encoding trước khi giải mã', r"""
| Encoding | Bảng ký tự | Độ dài | Dấu hiệu |
|---|---|---|---|
| **Hex** | `0-9 a-f` | Luôn chẵn; 2 ký tự = 1 byte | Không có chữ g–z |
| **Base32** | `A-Z 2-7` (DNS thường viết thường) | Bội số của 8 (padding `=`) | **Không có** 0, 1, 8, 9 |
| **Base64** | `A-Z a-z 0-9 + /` (biến thể URL: `- _`) | Bội số của 4 (padding `=`/`==`) | Lẫn chữ hoa và chữ thường |

**Vì sao DNS tunnel hay dùng base32 hoặc hex?** Tên miền **không phân biệt hoa thường**, và chỉ cho phép chữ, số và dấu `-` ⇒ base64 không dùng được an toàn.

Các bước giải mã dữ liệu tuồn qua DNS:
1. Lọc các truy vấn tới **domain đáng ngờ**.
2. **Bỏ** những truy vấn không mang dữ liệu (heartbeat, ví dụ `hb.*`).
3. Sắp xếp theo **số thứ tự** nằm trong label (nếu có).
4. Ghép các label dữ liệu lại.
5. Chuẩn hóa: base32 thì đổi sang chữ hoa và thêm `=` cho đủ bội số của 8; base64url thì thêm `=` cho đủ bội số của 4.
6. Decode, kiểm tra kết quả có đọc được không.
```python
import base64, binascii
base64.b32decode(s.upper() + "=" * (-len(s) % 8))
binascii.unhexlify(h)
base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))
```
CyberChef: dùng **Magic** để tự đoán, hoặc chuỗi thao tác *From Base32 → From Hex…*.
""", [
        mcq('q3', 'VD', 'Label DNS `mzxw6ytboi2dmnbq` có khả năng cao là encoding gì?',
            ['Base32 – chỉ gồm chữ a–z và chữ số 2–7, độ dài là bội số của 8 ký tự',
             'Hex – vì DNS chỉ cho phép ký tự hexa trong label của các tên miền con',
             'Base64 – vì có lẫn cả chữ cái và chữ số trong cùng một chuỗi ký tự ngắn',
             'Mã hóa AES – vì chuỗi trông ngẫu nhiên và không đọc được bằng mắt thường'],
            '''Đối chiếu bảng:
- có chữ m, z, x, w ⇒ **không phải hex**;
- chỉ có số 2, 4, 6 (không có 0/1/8/9) và đúng 16 ký tự (bội số của 8) ⇒ **base32**;
- không có chữ hoa hay `+ /` ⇒ không phải base64 (và base64 cũng không an toàn trong DNS).
Chuỗi này giải ra `foobar` cùng vài byte phía sau. AES không có "bảng ký tự" – bản mã luôn phải đi qua một encoding nào đó.''', []),
        inp('q4', 'VDC', 'Ghép label dữ liệu (gói 2, 3) và giải mã base32. **Mật khẩu** bị rò rỉ là gì?', E('Bk@2026'), 'Bk@2026  (user=svc_backup)',
            '''Làm theo 6 bước:
1. Lọc TXT tới `sync-cdn.net`.
2. **Bỏ** `hb.*` (heartbeat).
3. Sắp theo số thứ tự ở label thứ hai (0, 1).
4. Ghép label đầu của hai gói.
5. Đổi sang chữ hoa, thêm `=`.
6. Decode:
```python
import base64
s = "''' + _B32 + '''".upper()
print(base64.b32decode(s + "=" * (-len(s) % 8)))
```''', ['Bảng chữ của base32 là gì?', 'Độ dài chuỗi phải là bội số của 8 ⇒ thêm `=`.'], D_DNS, 'password'),
        inp('q5', 'VD', 'Chu kỳ beacon của `10.8.0.23` khoảng bao nhiêu giây?', R(r'^\D*~?\s*5([.,]0+)?\s*(s|giây|sec|seconds)?\s*$'), '≈ 5 giây',
            'Lấy hiệu thời gian giữa các truy vấn liên tiếp của cùng host tới cùng domain: 0.403 → 5.391 → 10.420 → 15.388 → 20.407 ⇒ khoảng **5 s ± 0,03 s** (jitter). Truy vấn DNS do người dùng tạo ra không bao giờ đều đặn như vậy.', [], D_DNS, 'giây'),
    ]),
    L('DDoS trong capture: phân loại và định lượng', r"""
| Loại | Dấu hiệu trong PCAP |
|---|---|
| SYN flood | Rất nhiều SYN, IP nguồn ngẫu nhiên, TTL/Window lộn xộn, **không có ACK** hoàn tất |
| ACK/RST flood | ACK/RST không thuộc phiên nào (Wireshark báo *ACKed unseen segment*) |
| UDP flood | UDP tới cổng ngẫu nhiên; nạn nhân trả về rất nhiều ICMP 3/3 |
| **Amplification** | UDP có **cổng nguồn** là 53/123/1900/11211, là **response** mà không có request đi trước, gói lớn hoặc phân mảnh, hàng nghìn reflector |
| ICMP flood | Echo request dồn dập, gói lớn |
| HTTP flood | Bắt tay đầy đủ, nhiều GET/POST "hợp lệ", cùng User-Agent, tham số ngẫu nhiên |

**Định lượng (luôn báo cáo cả hai số):**
- **pps** = số gói / số giây;
- **bps** ≈ pps × kích thước gói trung bình (byte) × 8.
Lấy từ Capture File Properties, hoặc `tshark -q -z io,stat,1`.
""", [
        mcq('q6', 'VDC', 'Đây là kiểu tấn công gì, và đối sách **đầu tiên** cần làm là gì?',
            ['NTP amplification (mode 7 monlist); nhờ upstream dùng Flowspec/scrubbing drop UDP sport 123',
             'SYN flood giả mạo nguồn; bật SYN cookies trên máy chủ 203.0.113.10 là đủ để xử lý',
             'NTP amplification; chặn 31 207 IP nguồn bằng iptables trên chính máy chủ nạn nhân',
             'UDP flood tới cổng ngẫu nhiên; tắt dịch vụ NTP trên máy 203.0.113.10 để hết bị tấn công'],
            '''Đối chiếu bảng: UDP **sport 123**, NTP mode 7 **response**, gói lớn và bị phân mảnh, hàng chục nghìn nguồn ⇒ amplification.
- Nạn nhân không chạy NTP ⇒ tắt NTP chẳng có tác dụng.
- Lọc trên máy chủ cũng vô ích vì **uplink đã nghẽn** ⇒ phải xử lý ở upstream (xem module Định tuyến – Flowspec).''', [], D_FLOOD),
        inp('q7', 'VD', 'Tính **PPS** trung bình của đợt tấn công.', R(r'^\D*1[\s.,]?200[\s.,]?000\D*$|^\D*1[.,]2\s*(m|mpps|triệu)\D*$'), '1 200 000 pps (1,2 Mpps)',
            'PPS = 4 800 000 / 4,0 = **1,2 Mpps**. Ước lượng bps ≈ 1,2M × ~482 B × 8 ≈ 4,6 Gbps (chưa tính các gói phân mảnh 1514 B).', [], D_FLOOD, 'pps'),
    ]),
], summary=r"""
- MITM: reply không có request + một IP có hai MAC + gói bị nhân đôi với TTL − 1.
- Nhận diện encoding theo bảng ký tự và độ dài; DNS tunnel dùng base32/hex; nhớ thêm padding khi decode.
- DDoS: phân loại theo cờ, cổng nguồn và kích thước gói; báo cáo cả pps lẫn bps.
""")

# ======================================================================
A3_LOG = M('a3-log', 3, 'p2', '📜', 'Phân tích log: định dạng, công cụ dòng lệnh, phát hiện tấn công, dựng timeline', 55,
           ['Đọc đúng từng trường của access log Apache/Nginx, auth.log, iptables LOG',
            'Dùng grep/awk/sort/uniq để trả lời câu hỏi định lượng trong vài phút',
            'Phân biệt nỗ lực thất bại với khai thác thành công; dựng timeline và viết kết luận chuẩn'],
           ['c1-services', 's2-ids-waf'], [
    L('Định dạng log: đọc đúng từng trường', r"""
### Apache/Nginx "combined"
```
203.0.113.7 - - [10/Dec/2026:09:00:09 +0700] "GET /item.php?id=5%27 HTTP/1.1" 500 612 "-" "Mozilla/5.0" rt=0.012
 $1 IP      $2 $3   $4 thời gian  $5 múi giờ  $6 method $7 URL     $8 proto  $9 $10 size  $11 referer  UA…
```
| Trường | Ý nghĩa | Lưu ý |
|---|---|---|
| IP | Địa chỉ client | Đứng sau proxy/CDN ⇒ phải dùng `X-Forwarded-For` (`real_ip`), nhưng **chỉ tin** khi request đi qua proxy đã biết |
| `[thời gian]` | Thời điểm **nhận xong** request (Apache) / ghi log (Nginx) | Có **múi giờ** ⇒ đổi sang UTC trước khi so với log khác |
| `"request"` | method, URL (đã **URL-encode**), giao thức | `%27` = `'`, `%20` = dấu cách, `%2e%2e%2f` = `../` |
| status | Mã phản hồi | |
| size | Số byte **body** trả về | Cột "vàng" để biết khai thác thành công hay chưa |
| referer, UA | Do client gửi | **Giả được** – chỉ dùng làm tín hiệu phụ |
| `rt=` / `%D` | Thời gian xử lý (Nginx tính bằng **giây**, `%D` của Apache tính bằng **micro giây**) | Dùng để phát hiện time-based SQLi, endpoint chậm |

Nginx cho phép tùy biến định dạng qua `log_format` ⇒ **luôn đọc log_format trước**. `$upstream_response_time` = thời gian của backend; `-` nghĩa là không gọi backend (file tĩnh hoặc cache).

### auth.log / secure (sshd, sudo)
`Failed password for [invalid user] X from IP` · `Accepted password|publickey for X from IP` · `sudo: user : … COMMAND=…` · `useradd`, `usermod`, `passwd` · `session opened for user root`.

### iptables LOG
Các trường `IN=` (interface vào), `SRC=`, `DST=`, `TTL=`, `PROTO=`, `SPT=`, `DPT=`, cờ `SYN/ACK/…`, `WINDOW=`. Tiền tố (ví dụ `[FW-DROP]`) do `--log-prefix` đặt.
""", [
        mcq('g1', 'VD', 'Theo `log_format` trong dữ liệu, request `/report/export?all=1` cho thấy điều gì?',
            ['Backend xử lý 60 s rồi bị timeout (504): endpoint export nặng có thể bị lợi dụng làm L7 DoS',
             'Client tải chậm trong 60 giây vì đường truyền yếu, Nginx trả 504 để báo lỗi phía client',
             'Request bị WAF chặn sau 60 giây kiểm tra nội dung, mã 504 là mã chặn mặc định của WAF',
             'Nginx phục vụ file tĩnh từ cache nên upstream_response_time bằng 60 giây là bình thường'],
            '`urt="60.000"` là thời gian của **backend** và status **504** (Gateway Timeout) ⇒ backend không trả lời kịp trước ngưỡng `proxy_read_timeout` 60 s. Một endpoint tốn 60 s cho mỗi request là **mục tiêu L7 DoS** lý tưởng (vài chục request đồng thời là đủ làm cạn worker). 5xx là lỗi phía **server**; cache/file tĩnh thì `urt="-"`.',
            ['`urt` đo thời gian của ai?'], D_NGX),
        mcq('g2', 'VDC', 'Trong `nginx_excerpt.log`, dấu hiệu nào cho thấy `45.137.21.9` **đã đăng nhập thành công** sau một chuỗi thử?',
            ['POST /api/login đổi từ 401 (52 byte) sang 200 (412 byte) với cùng UA python-requests',
             'Thời gian rt của các request tăng dần từ 0.198 lên 0.231 giây qua từng lần thử',
             'IP này không tải file JavaScript nên chắc chắn đã đăng nhập vào được hệ thống',
             'Referer luôn là "-" chứng tỏ đây là request từ API nội bộ đã được xác thực sẵn'],
            '**Status và size thay đổi** ở cùng endpoint, cùng nguồn: 401/52 B (thất bại) chuyển sang **200/412 B** (có token) ⇒ thành công. UA `python-requests` và việc không có Referer cho thấy đây là script (credential stuffing). Thời gian rt dao động nhẹ là bình thường; không tải JS chỉ cho thấy đây là bot, không chứng minh việc đăng nhập.', [], D_NGX),
        mcq('g3', 'VD', 'Trong log iptables, điều gì cho thấy `185.220.101.7` đang **quét bằng Nmap SYN scan**?',
            ['Cùng SPT 41234 và WINDOW=1024 với các DPT 23, 3389 trên nhiều IP đích trong vài giây',
             'TTL=241 cho thấy gói đi qua rất ít router nên máy quét nằm ngay trong mạng nội bộ',
             'LEN=40 chứng tỏ gói mang theo payload khai thác dịch vụ Telnet và RDP của máy chủ',
             'Tiền tố FW-DROP cho thấy chính firewall đã phát hiện ra công cụ Nmap trong gói tin'],
            'Bám theo các dấu hiệu SYN scan đã học: **cổng nguồn cố định**, **Window 1024**, SYN chạm tới nhiều cổng và nhiều host. LEN = 40 = 20 (IP) + 20 (TCP), **không có option và không có payload** – đúng kiểu gói Nmap tạo thủ công (raw socket). TTL 241 ≈ 255 − 14 hop ⇒ thiết bị khởi tạo với 255, ở rất xa. FW-DROP chỉ là log-prefix.', [], D_FW),
    ], example=r"""
**Đọc dòng thứ 3 của access log trích:**
`203.0.113.7 … "GET /item.php?id=5%20AND%201%3D1 HTTP/1.1" 200 4821 … rt=0.030`
1. Decode URL: `id=5 AND 1=1` ⇒ kiểm tra boolean SQLi.
2. Status 200, **4821 B** – bằng đúng size của request gốc `id=5` (dòng 1) ⇒ điều kiện đúng thì trang hiển thị bình thường.
3. Dòng 4: `AND 1=2` ⇒ **1290 B** – nội dung khác hẳn ⇒ ứng dụng **thực thi** điều kiện SQL ⇒ injectable.
"""),
    L('Công cụ dòng lệnh: grep, awk, sort, uniq, cut', r"""
### awk tách trường theo khoảng trắng
`$1` là trường 1 (IP), `$9` là status, `$10` là size; `NF` = số trường của dòng.
```bash
awk '{print $1}' access.log                       # in cột IP
awk '$9 >= 500' access.log                        # lọc status 5xx (so sánh số)
awk '$9 ~ /^(401|403)$/ {print $1}' access.log     # so khớp regex trên một trường
awk '{s+=$10} END {print s}' access.log           # tổng số byte
awk -F'"' '{print $6}' access.log                 # -F: đổi ký tự phân tách ⇒ lấy User-Agent
```

### Quy tắc vàng: `sort | uniq -c | sort -rn`
`uniq` chỉ gộp các dòng **liền kề** ⇒ **phải `sort` trước**, sau đó `uniq -c` đếm, cuối cùng `sort -rn` sắp theo số giảm dần.
```bash
awk '{print $1}' access.log | sort | uniq -c | sort -rn | head        # top IP
awk '{print $9}' access.log | sort | uniq -c                          # phân bố status
awk '{print substr($4,14,5)}' access.log | sort | uniq -c             # số request theo phút (HH:MM)
grep -iE "union|sleep\(|\.\./|etc/passwd|<script" access.log          # tìm payload phổ biến
grep -c "Failed password" auth.log                                    # đếm số dòng khớp
grep -oE "from [0-9.]+" auth.log | sort | uniq -c | sort -rn          # IP brute-force SSH
zgrep "POST /api/login" access.log.*.gz                               # tìm trong log đã nén
```
- `grep -E` (regex mở rộng), `-i` (không phân biệt hoa thường), `-v` (đảo kết quả), `-o` (chỉ in phần khớp), `-c` (đếm).
- `cut -d' ' -f1` = awk `$1` (nhưng không gộp được nhiều dấu cách liền nhau).
""", [
        mcq('g4', 'VD', 'Lệnh nào đếm đúng **top IP** theo số request?',
            ["awk '{print $1}' access.log | sort | uniq -c | sort -rn | head",
             "awk '{print $1}' access.log | uniq -c | sort -rn | head -n 10",
             "awk '{print $9}' access.log | sort | uniq -c | sort -rn | head",
             "cut -d' ' -f1 access.log | sort -rn | uniq -c | head -n 10"],
            '''- Thiếu `sort` trước `uniq` ⇒ đếm sai (phương án 2).
- `$9` là status, không phải IP (phương án 3).
- `sort` trước `uniq -c` nhưng **không** sort theo số lượng ở cuối ⇒ kết quả sắp theo IP chứ không theo số request (phương án 4).''', []),
        inp('g5', 'VDC', 'Viết một pipeline đếm **số request trả về 5xx theo từng phút** (định dạng combined, thời gian ở `$4` dạng `[10/Dec/2026:09:00:09`).',
            R(r'^(?=.*awk)(?=.*\$9\s*(>=\s*500|~\s*/\^?5|>\s*499|~\s*"\^?5))(?=.*(substr\s*\(\s*\$4\s*,\s*14\s*,\s*5\s*\)|split\s*\(\s*\$4|substr\s*\(\s*\$4\s*,\s*2\s*,\s*17\s*\)))(?=.*sort)(?=.*uniq\s+-c).*$'),
            "awk '$9 >= 500 {print substr($4,14,5)}' access.log | sort | uniq -c",
            '''Ghép ba thao tác đã học:
1. Lọc bằng điều kiện trên `$9` (so sánh số ≥ 500, hoặc regex `^5`).
2. Cắt phần `HH:MM`: trong `[10/Dec/2026:09:00:09`, ký tự thứ 14 là chữ số đầu của giờ (tính cả dấu `[`) ⇒ `substr($4,14,5)`.
3. `sort | uniq -c`.
Muốn gom theo ngày + giờ + phút thì dùng `substr($4,2,17)`.''',
            ['Đếm vị trí ký tự trong `[10/Dec/2026:09:00:09`.'], placeholder="awk '...' access.log | ..."),
    ]),
    L('Ba tín hiệu status – size – time: thất bại hay thành công?', r"""
| Quan sát | Ý nghĩa |
|---|---|
| 200 + size **bằng** trang mặc định hoặc trang lỗi | **Thất bại** (ứng dụng "nuốt" lỗi) – đừng báo cáo là thành công |
| 200 + size **thay đổi theo payload** (`1=1` ≠ `1=2`) | Boolean-based injection **thành công** |
| `rt` ≈ đúng giá trị `SLEEP(n)` | Time-based injection **thành công** |
| 200 + size **lớn bất thường** (dump, export, file) | Lộ dữ liệu – mốc quan trọng của timeline |
| 500 sau dấu `'` | Có lỗi cú pháp ⇒ *có thể* injectable, **chưa phải** đã khai thác |
| 403 + size cố định (ví dụ 548) + rt vài ms | Bị WAF chặn |
| Hàng loạt 404 trong vài giây | Dò thư mục (gobuster, ffuf) |

**Bot hay người thật?**
- Người thật có **Referer**, tải **CSS/JS/ảnh** ngay sau trang, nhịp truy cập ngẫu nhiên, UA đa dạng.
- Bot: cùng một UA, không Referer, không tải tài nguyên tĩnh, tham số ngẫu nhiên (cache-busting), nhịp đều đặn, IP tập trung theo /24 hoặc ASN.
""", [
        mcq('g6', 'VDC', 'Trong access log, những request nào là bằng chứng khai thác **thành công**?',
            ['id=5 AND 1=2 trả 1290 byte khác AND 1=1 trả 4821 byte, và UNION trả về 38 114 byte',
             'LFI ../../etc/passwd trả 200 OK với 3310 byte nên đã đọc được nội dung /etc/passwd',
             'SLEEP(5) trên /search trả 200 OK nên time-based injection đã thành công ở đó',
             '/admin/backup.zip trả 403 chứng tỏ file có tồn tại và đã bị tải về thành công'],
            'So sánh **từng request với baseline**:\n- LFI trả 3310 B **bằng đúng** `f=about` (trang mặc định) ⇒ thất bại.\n- SLEEP(5) có `rt=0.020` ⇒ không bị trễ ⇒ thất bại.\n- 403 = bị chặn.\n- Chỉ `/item.php?id` có size **thay đổi theo điều kiện**, và UNION trả về dữ liệu lớn ⇒ SQLi thành công.',
            ['Với mỗi request đáng ngờ, tìm một request bình thường cùng endpoint để so sánh.'], D_ACC),
        multi('g7', 'VD', 'Những dấu hiệu nào giúp phân biệt **bot HTTP flood** với người dùng thật? (chọn tất cả)',
              ['Không bao giờ tải CSS/JS/ảnh sau khi tải trang', 'Tham số ngẫu nhiên kiểu ?_=8f3a… ở mọi request', 'Hàng trăm IP cùng một UA, nhịp gửi đều'],
              ['Có header Referer trỏ về chính site', 'Mọi request đều nhận status 200 OK'],
              'Ba dấu hiệu đầu đều là đặc trưng của bot (đúng theo bảng). Referer hợp lệ là dấu hiệu của **người thật**. Status 200 không phân biệt được gì – flood thường **cố ý** gọi các trang hợp lệ.', []),
    ]),
    L('Nối chuỗi tấn công qua nhiều nguồn log và viết kết luận', r"""
### Nối chuỗi
1. Đối chiếu **cùng IP** và **thời gian liền kề** giữa web log, auth.log, firewall log. Nhớ chuẩn hóa múi giờ (log web là +0700, syslog thường là giờ địa phương không ghi múi giờ, PCAP là UTC).
2. Xếp các mốc theo kill chain: **trinh sát → khai thác → lấy credential → truy cập (SSH/VPN) → leo thang → duy trì (persistence) → hành động (exfiltration)**.
3. Mẫu cần chú ý trong auth.log:
   - `sudo` với **lệnh có thể thoát ra shell** (less, vim, find, awk, python – xem GTFOBins);
   - `useradd` với **UID=0**;
   - thêm SSH key;
   - cron mới.

### Mẫu viết câu trả lời (người chấm đọc theo thứ tự này)
**Kết luận** (1–2 câu: ai, làm gì, thành công tới đâu) → **Bằng chứng** (timeline: giờ + hành vi + số liệu: status, byte, rt, dòng log) → **Nguyên nhân & khắc phục** (vá gốc + ngăn chặn + phát hiện).

Ghi rõ cả các nỗ lực **thất bại** – điều đó chứng tỏ bạn không "báo động nhầm".
""", [
        mcq('g8', 'VDC', 'Từ auth.log, nhận định nào đúng nhất?',
            ['Tạo user UID 0 tên giả dịch vụ rồi đăng nhập lại bằng key – duy trì truy cập với quyền root',
             'Lệnh sudo less là hành vi đọc log bình thường của quản trị viên nên không đáng chú ý',
             'Tài khoản root bị chiếm vì có dòng Failed password for root ngay trước dòng Accepted',
             'webadmin đăng nhập bằng key nên không thể là tài khoản bị IP 203.0.113.7 chiếm quyền'],
            '''Áp dụng mục "Nối chuỗi":
1. Cùng IP với web attack.
2. `sudo less` là một mục **GTFOBins** (gõ `!sh` trong less ⇒ ra shell root). Ngay sau đó là `useradd` – lệnh **cần root** ⇒ đã leo thang thành công.
3. **UID=0** + tên ngụy trang `nginx-cache` + đăng nhập bằng key ⇒ persistence.
Root **không** bị chiếm qua SSH (dòng đó là Failed). webadmin đăng nhập bằng **password**.''', [], D_AUTH),
        short('g9', 'VDC', 'Viết **timeline + kết luận** cho access.log và auth.log theo đúng mẫu "Kết luận → Bằng chứng → Nguyên nhân & Khắc phục".',
              """**Kết luận:** 203.0.113.7 khai thác **SQLi** tại `/item.php?id`, lấy credential, SSH vào bằng `webadmin`, leo thang lên root qua `sudo less`, rồi tạo backdoor **UID 0** tên `nginx-cache`.

**Bằng chứng (10/12/2026, +0700):**
- 09:00:09 `id=5'` → 500 (lỗi cú pháp). 09:00:15/22: `AND 1=1` trả 4821 B, `AND 1=2` trả 1290 B (boolean) → injectable.
- 09:00:30 LFI → 3310 B, bằng trang mặc định (**thất bại**). 09:00:44 SLEEP: rt 0,02 s (**thất bại**). 09:00:51 backup.zip → 403 (**bị chặn**).
- 09:00:58 UNION `users(email:pass)` → **38 114 B** (dump dữ liệu).
- 09:05:31 `Accepted password for webadmin` từ cùng IP. 09:06:02 `sudo less` (thoát ra shell root). 09:06:40 `useradd` UID 0. 09:07:15 đăng nhập bằng **key**.

**Khắc phục:**
- Dùng prepared statement; đổi toàn bộ mật khẩu và băm bằng Argon2id.
- Xóa user UID 0, rà `authorized_keys` và cron.
- Bỏ `less` khỏi sudoers (dùng `sudoedit`, hoặc cho xem log qua nhóm `adm`).
- SSH chỉ cho phép key và giới hạn theo IP.
- Cô lập và dựng lại máy chủ; bổ sung cảnh báo SIEM cho `useradd`/UID 0.""",
              'Viết theo **thứ tự thời gian**. Mỗi dòng gồm: mốc + hành vi + **con số làm bằng chứng**. Ghi rõ cả nỗ lực thất bại. Phần khắc phục phải có cả **vá gốc** lẫn **phát hiện**.',
              ['Bắt đầu bằng một câu kết luận tổng.'], data('access.log + auth.log', 'logs_excerpt.log', ACC_TXT + '\n# ---- auth.log ----\n' + AUTH_TXT)),
    ]),
], summary=r"""
- Đọc `log_format` trước. Ba tín hiệu: status – size – time; luôn so với baseline.
- `sort | uniq -c | sort -rn`; awk lọc theo trường; `substr($4,14,5)` cho HH:MM.
- Nối chuỗi theo IP + thời gian đã chuẩn hóa múi giờ; viết theo mẫu Kết luận → Bằng chứng → Khắc phục.
""")

MODULES = [A3_PCAP, A3_PCAP2, A3_LOG]
