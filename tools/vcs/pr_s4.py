# -*- coding: utf-8 -*-
"""Chặng 4 – Code review, review cấu hình hạ tầng, thiết kế phòng thủ (Phần 3 của đề thi)."""
from practice_lib import M, L, mcq, multi, inp, short, codebug, data, R, E, num

LINUX_TXT = """
$ tail -3 /var/log/nginx/error.log
2026/12/11 21:40:02 [crit] 1187#1187: accept4() failed (24: Too many open files)
2026/12/11 21:40:02 [crit] 1187#1187: accept4() failed (24: Too many open files)
2026/12/11 21:40:03 [alert] 1187#1187: *88231 socket() failed (24: Too many open files) while connecting to upstream
$ cat /proc/1187/limits | grep 'open files'
Max open files            1024                 524288               files
$ ss -s
TCP:   18452 (estab 1012, closed 16890, orphaned 4, timewait 16880)
$ grep -E 'worker_(connections|rlimit_nofile)' /etc/nginx/nginx.conf
    worker_connections 8192;
$ dmesg | tail -1
(không có dòng nf_conntrack)
"""

# ======================================================================
R4_CODE = M('r4-code', 4, 'p3', '🔍', 'Code review bảo mật: lớp lỗ hổng, Source → Sink → Sanitizer, bản vá chuẩn', 45,
            ['Giải thích cơ chế của SQLi, command injection, path traversal, SSRF, XSS/SSTI, lỗi xác thực',
             'Tìm dòng lỗi bằng phương pháp taint (source → sink → sanitizer)',
             'Chứng minh bằng payload phù hợp và đề xuất bản vá ở gốc'],
            ['s2-ids-waf', 's2-crypto'], [
    L('Các lớp lỗ hổng: cơ chế chung là "dữ liệu bị hiểu thành lệnh"', r"""
Hầu hết các lỗi injection có **cùng một gốc**: dữ liệu do người dùng gửi lên được **ghép thành chuỗi** rồi đưa cho một **trình thông dịch** (SQL engine, shell, filesystem, HTTP client, template engine). Ký tự đặc biệt trong dữ liệu (`'`, `;`, `../`, `{{`) khiến dữ liệu **thoát** khỏi vai trò "giá trị" và trở thành **cú pháp**.

| Lỗ hổng | Trình thông dịch | Ký tự/kỹ thuật thoát | Hậu quả |
|---|---|---|---|
| **SQLi** | DB | `'`, `--`, `UNION`, `;` | Đọc/sửa dữ liệu, bỏ qua đăng nhập |
| **Command injection** | `/bin/sh` | `;` `|` `&&` `$( )`, dấu backtick, xuống dòng | Chạy lệnh trên máy chủ (RCE) |
| **Path traversal / LFI** | Filesystem | `../`, đường dẫn tuyệt đối, encode | Đọc file tùy ý (config, khóa) |
| **SSRF** | HTTP client phía server | URL nội bộ, redirect, IP viết dạng khác | Truy cập dịch vụ nội bộ, metadata cloud |
| **XSS** | Trình duyệt của **nạn nhân** | `<`, `"`, `javascript:` | Chiếm phiên, thao tác thay nạn nhân |
| **SSTI** | Template engine | `{{ }}`, `${ }` | Thường dẫn tới RCE |

Các lớp lỗi **logic** (không phải injection):
- **Broken authentication:** JWT không được verify, so sánh mật khẩu sai cách, mật khẩu cứng trong code.
- **IDOR / Broken access control:** lấy object theo ID mà **không kiểm tra chủ sở hữu**.
- **Mass assignment**, **race condition**.
""", [
        multi('e1', 'VD', 'Những hàm/cách dùng nào là **sink** của command injection? (chọn tất cả)',
              ['os.system("ping " + host)', 'subprocess.run(cmd, shell=True)', "child_process.exec('nslookup ' + h)"],
              ['subprocess.run(["ping", "-c1", host])', "child_process.execFile('nslookup', [h])"],
              'Sink nguy hiểm khi **chuỗi lệnh đi qua shell**: `os.system`, `shell=True`, `exec()` của Node. Truyền **mảng đối số** (`shell=False`, `execFile`) thì không có shell ⇒ `;`, `|` chỉ là ký tự bình thường. (Vẫn cần chặn đối số bắt đầu bằng `-` để tránh argument injection.)', []),
    ]),
    L('Phương pháp Source → Sink → Sanitizer', r"""
1. **Source**: dữ liệu kẻ tấn công kiểm soát được – query, body, header, cookie, claim trong JWT, tên file upload, URL, **cả dữ liệu đọc ra từ DB** (stored injection).
2. **Sink**: nơi dữ liệu gây hại (xem bảng của bài trước).
3. **Sanitizer**: giữa source và sink có biện pháp **đúng loại** không?

| Sanitizer | Đạt? |
|---|---|
| Tham số hóa (prepared statement), mảng đối số, allowlist giá trị | ✔ Đúng gốc |
| `realpath` + kiểm tra prefix; map ID → tên file | ✔ |
| Resolve DNS rồi kiểm tra IP thuộc dải được phép; tắt redirect | ✔ |
| Blacklist từ khóa; `replace` một lượt; `startswith("http")`; regex thiếu neo `^…$` | ✘ Bị vượt |
| Chỉ kiểm tra phía client (JavaScript) | ✘ |

**Cách trình bày để được đủ điểm:** dòng lỗi → vì sao (source/sink) → payload chứng minh → bản vá → biện pháp bổ sung (least privilege, WAF rule, log, test).
""", [
        codebug('e2', 'VD', 'Chọn dòng gây lỗi (Go).', 'go', '''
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
                'Đi ngược từ **sink** (`db.Query`, dòng 8) về biến `q` ⇒ `q` được dựng bằng `Sprintf` từ `name` ⇒ `name` đến từ URL. **Root cause** nằm ở dòng 7. Chọn dòng 8 không sai, nhưng nếu chỉ chọn dòng 8 thì thiếu.', ['Sink là hàm nào?']),
        mcq('e3', 'VD', 'Bản vá nào xử lý **triệt để** SQLi cho đoạn Go ở trên?',
            ['Dùng placeholder $1 của driver và truyền name làm tham số riêng cho db.Query',
             'Thay mọi dấu nháy đơn trong name bằng hai dấu nháy trước khi đưa vào Sprintf',
             'Từ chối request nếu name chứa SELECT, UNION, OR, SLEEP hoặc chuỗi comment --',
             'Đặt WAF có OWASP CRS phía trước API để chặn mọi payload SQL injection đã biết'],
            'Đối chiếu bảng sanitizer: escape thủ công dễ sót (encoding, backslash, cột kiểu số không có nháy); blacklist bị vượt bằng biến thể (`SeLeCt`, `/**/`); WAF chỉ là **lớp bổ sung**. Chỉ tham số hóa mới tách **dữ liệu** khỏi **câu lệnh** ở tầng giao thức DB.', []),
        codebug('e4', 'VDC', 'Chọn dòng gây lỗi (Node.js).', 'javascript', '''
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
''', [4, 7], [4, 7, 8], 'Dòng 4: regex **thiếu `$`** nên chỉ kiểm tra phần đầu chuỗi – `8.8.8.8;id` vẫn qua. Dòng 7: `exec` chạy qua shell với chuỗi ghép. Vá: regex `^[a-z0-9.-]{1,253}$` + `execFile("nslookup", [host])`.',
                'Thấy "có validate" thì đừng dừng lại – hãy **đọc kỹ regex** (thiếu neo `$` là lỗi kinh điển của bảng sanitizer). Sau đó kiểm tra sink: `exec` (có shell) hay `execFile` (không shell). Có `requireAdmin` không có nghĩa là an toàn: tài khoản admin có thể bị chiếm, hoặc bị CSRF.', ['Regex có neo cả đầu và cuối không?']),
    ]),
    L('Vượt bộ lọc yếu và chứng minh bằng payload', r"""
| Bộ lọc yếu | Cách vượt | Bản vá |
|---|---|---|
| `replace("../", "")` **một lượt** | `....//` ⇒ sau khi xóa còn lại `../` | `realpath` rồi kiểm tra prefix; map ID → file |
| Chặn chuỗi `127.0.0.1`, `localhost` | `2130706433`, `0x7f000001`, `127.1`, `[::1]`, `0.0.0.0`, tên miền trỏ về 127.0.0.1, **redirect 302**, DNS rebinding | Resolve DNS → kiểm tra **IP** (`is_private`, `is_loopback`, `is_link_local`) → kết nối đúng IP đó, tắt redirect, chặn bằng egress firewall |
| Chặn khoảng trắng trong lệnh | `${IFS}`, `<`, `%09` (tab) | Không dùng shell |
| Chặn `<script>` | `<img onerror>`, `<svg onload>`, viết hoa/thường lẫn lộn | Encode theo ngữ cảnh + CSP |
| `startswith("https://ok.com")` | `https://ok.com.evil.io`, `https://ok.com@evil.io` | Parse URL, so sánh **hostname** chính xác |

**Payload chứng minh nên an toàn:** `id`, `whoami`, `sleep 5`, `/etc/passwd`, `version()`. **Không** dùng `rm -rf` hay `DROP TABLE` – người chấm đánh giá cả tác phong làm việc.
""", [
        inp('e5', 'VD', 'Server lọc bằng `str_replace("../", "", $name)` (một lượt) rồi đọc `/var/www/files/` + name. Viết payload đọc `/etc/passwd`.',
            R(r'(\.\.\.\./){3,}.*etc/passwd|(\.\.\.\.//){3,}.*etc/passwd|(\.\./\./){3,}etc/passwd|(\.\.\./\./?){3,}'), '....//....//....//etc/passwd',
            'Tự "chạy" hàm lọc trong đầu: `....//` – bỏ `../` ở giữa – còn lại `../`. Cần ít nhất 3 cấp để đi từ `/var/www/files/` lên `/`. Đúng như dòng đầu tiên của bảng.', ['Thiết kế sao cho sau khi xóa `../` thì phần còn lại ghép thành `../`.'], placeholder='payload'),
        mcq('e6', 'VDC', 'Bộ lọc SSRF: `if "127.0.0.1" in url or "localhost" in url: abort(403)`. URL nào **vượt qua** bộ lọc mà vẫn trỏ về chính máy chủ?',
            ['http://2130706433:8080/admin', 'http://127.0.0.1.nip.io:8080/', 'http://localhost.:8080/admin', 'http://x@127.0.0.1:8080/admin'],
            'Kiểm tra từng URL với **đúng** điều kiện lọc (tìm chuỗi con): phương án 2 và 4 vẫn chứa "127.0.0.1", phương án 3 vẫn chứa "localhost" ⇒ đều bị chặn. `2130706433` = 0x7f000001 = 127.0.0.1 viết dạng **số thập phân** ⇒ vượt qua. Bản vá đúng nằm ở dòng 2 của bảng.', ['127 × 2²⁴ + 1 = ?']),
    ]),
], summary=r"""
- Injection = dữ liệu thoát ra thành cú pháp ⇒ bản vá gốc là **tách dữ liệu khỏi lệnh** (tham số hóa, mảng đối số).
- Taint: đi ngược từ sink về source; soi kỹ sanitizer (regex thiếu neo, replace một lượt, blacklist).
- Payload chứng minh phải an toàn; trình bày theo thứ tự dòng lỗi → lý do → payload → vá → bổ sung.
""")

# ======================================================================
R4_INFRA = M('r4-infra', 4, 'p3', '🛠️', 'Review cấu hình hạ tầng: reverse proxy, Linux tuning, ảo hóa & container', 45,
             ['Cấu hình đúng rate-limit/timeout chống L7 DDoS trên Nginx và HAProxy',
              'Chẩn đoán cạn tài nguyên (fd, backlog, conntrack, ephemeral port) bằng công cụ Linux',
              'Hiểu mạng ảo của ESXi và Docker cùng các bẫy bảo mật đi kèm'],
             ['s2-firewall', 's2-attacks'], [
    L('Reverse proxy, load balancer và rate-limit tầng 7', r"""
### Khái niệm
- **Reverse proxy** đứng trước backend: kết thúc TLS, cache, nén, WAF, rate-limit, ẩn backend.
- **Load balancer**:
  - **L4**: chia theo kết nối TCP, không đọc HTTP;
  - **L7**: đọc HTTP ⇒ định tuyến theo path/host, sticky session.
  - Health check (active hoặc passive).
- Backend chỉ thấy IP của proxy ⇒ proxy thêm header **X-Forwarded-For**. Backend **chỉ tin** XFF khi request đến từ proxy đã biết (Nginx: `set_real_ip_from` + `real_ip_header`); nếu tin mọi nguồn thì kẻ tấn công **tự giả IP** để né rate-limit.

### Nginx `limit_req` (leaky bucket)
```nginx
limit_req_zone $binary_remote_addr zone=perip:10m rate=10r/s;   # 10m bộ nhớ ≈ 160 000 IP
server {
  location /api/ {
    limit_req zone=perip burst=20 nodelay;     # cho phép vượt tức thời tối đa 20 request
    limit_req_status 429;
    limit_conn perip_conn 20;                   # tối đa 20 kết nối đồng thời mỗi IP (cần limit_conn_zone)
  }
  client_header_timeout 10s;  client_body_timeout 10s;  send_timeout 10s;   # chống Slowloris
}
```
- Không có `burst`: mọi request vượt 10 r/s (tính theo mili giây – 1 request mỗi 100 ms) **bị từ chối ngay**.
- `burst=20` **không có** `nodelay`: phần vượt được **xếp hàng** và trả ra đều theo tốc độ rate ⇒ tăng độ trễ.
- `burst=20 nodelay`: phục vụ **ngay** tới 1 + 20 request trong một đợt dồn dập; các "ô" trong burst được trả lại dần theo rate.

### HAProxy stick-table
```
frontend fe_web
  stick-table type ip size 1m expire 30s store http_req_rate(10s),conn_cur
  http-request track-sc0 src
  http-request deny deny_status 429 if { sc_http_req_rate(0) gt 100 }
  timeout http-request 10s
```
`http_req_rate(10s)` đếm **tốc độ request**; `conn_cur` đếm **kết nối đồng thời**; `track-sc0 src` dùng **IP nguồn** làm khóa.
""", [
        inp('f1', 'VDC', 'Cấu hình `limit_req zone=perip burst=20 nodelay;` với `rate=10r/s`. Một IP gửi **50 request cùng lúc** (trong vài ms). Có bao nhiêu request được **phục vụ ngay**?',
            num(21), '21 (1 + burst 20); 29 request còn lại nhận 429/503',
            'Theo cơ chế leaky bucket: request đầu tiên nằm trong tốc độ cho phép, cộng thêm **burst 20** "ô" được dùng ngay nhờ `nodelay` ⇒ **21**. Các request còn lại bị từ chối (503 mặc định, hoặc 429 nếu đặt `limit_req_status`). Nếu bỏ `nodelay` thì vẫn 21 request được chấp nhận, nhưng 20 request bị **trì hoãn** và trả ra đều mỗi 100 ms.',
            ['Đọc lại 3 trường hợp burst/nodelay.']),
        mcq('f2', 'VD', 'HAProxy: cấu hình nào giới hạn mỗi IP **100 request / 10 giây** và trả 429 khi vượt?',
            ['stick-table type ip size 1m expire 30s store http_req_rate(10s); http-request track-sc0 src; http-request deny deny_status 429 if { sc_http_req_rate(0) gt 100 }',
             'stick-table type ip size 1m expire 30s store conn_cur; http-request track-sc0 src; http-request deny deny_status 429 if { sc_conn_cur(0) gt 100 }',
             'maxconn 100; timeout http-request 10s; http-request deny deny_status 429 if { src_conn_rate gt 100 } # áp dụng cho toàn frontend',
             'stick-table type string size 1m store http_req_rate(10s); http-request track-sc0 hdr(User-Agent); http-request deny if { sc_http_req_rate(0) gt 100 }'],
            'Hỏi **tốc độ request** theo **IP** ⇒ `http_req_rate(10s)` + `track-sc0 src`. `conn_cur` đếm kết nối đồng thời; `maxconn` là trần toàn cục; theo dõi theo User-Agent thì bot chỉ cần đổi UA, và người dùng thật dùng chung UA phổ biến sẽ bị chặn nhầm.', []),
        mcq('f3', 'VDC', 'Nginx đứng sau CDN có cấu hình `set_real_ip_from 0.0.0.0/0; real_ip_header X-Forwarded-For;` và rate-limit theo `$binary_remote_addr`. Bot vẫn gửi 5 000 request/giây mà **không** bị giới hạn. Vì sao?',
            ['Nginx tin XFF từ mọi nguồn nên bot tự đặt XFF ngẫu nhiên, mỗi request trông như một IP khác',
             'limit_req chỉ đếm request GET nên bot dùng POST để vượt qua toàn bộ giới hạn tốc độ',
             'CDN gộp tất cả request thành một kết nối nên Nginx không đếm được số request riêng',
             '$binary_remote_addr chỉ hỗ trợ IPv6 nên các request IPv4 của bot không bị đếm'],
            '`set_real_ip_from 0.0.0.0/0` nghĩa là "tin header XFF từ **bất kỳ ai**" ⇒ kẻ tấn công gửi thẳng tới origin (hoặc qua CDN kèm XFF tự đặt) ⇒ `$remote_addr` thành giá trị ngẫu nhiên ⇒ mỗi request có một "bucket" mới. Sửa: chỉ khai báo **dải IP của CDN**, dùng `real_ip_recursive on`, và firewall chỉ cho phép CDN vào origin.', []),
    ]),
    L('Chẩn đoán cạn tài nguyên trên Linux', r"""
| Triệu chứng | Kiểm tra | Nguyên nhân | Khắc phục |
|---|---|---|---|
| `Too many open files` (errno 24) | `/proc/<pid>/limits`, `ls /proc/<pid>/fd | wc -l` | Giới hạn file descriptor (mỗi socket là một fd) | `LimitNOFILE` (systemd), `worker_rlimit_nofile` (Nginx), `ulimit -n` |
| Kết nối mới bị drop, `ss -lnt` có Recv-Q ≈ Send-Q | `nstat -az | grep -i listen`, `ss -lnt` | Hàng đợi accept (backlog) đầy | `net.core.somaxconn`, tham số `backlog` của ứng dụng; tìm hiểu vì sao ứng dụng accept chậm |
| `nf_conntrack: table full` | `dmesg`, `conntrack -C` | Bảng conntrack đầy | Xem module Firewall |
| `Cannot assign requested address` khi kết nối ra | `ss -tan state time-wait | wc -l` | Hết ephemeral port (proxy → backend) | Keepalive tới upstream, mở rộng `ip_local_port_range`, thêm IP nguồn |
| CPU `si` (softirq) cao, có drop | `mpstat -P ALL 1`, `sar -n DEV 1` (pps), `ethtool -S` | Flood gói nhỏ (pps) | RSS/RPS, XDP, lọc ở upstream |

Bộ công cụ: `ss -s`, `ss -tanp`, `ip -s link`, `sar -n DEV,EDEV 1`, `vmstat 1`, `top`/`htop`, `mtr -rwzc 100`, `dig +trace`, `curl -v -w '%{time_connect} %{time_starttransfer}\n'`.
""", [
        mcq('f4', 'VDC', 'Dựa vào kết quả lệnh trong dữ liệu, nguyên nhân **trực tiếp** khiến Nginx lỗi trong đợt cao điểm là gì?',
            ['Soft limit file descriptor của worker chỉ là 1024 trong khi worker_connections là 8192',
             'Bảng conntrack của kernel đầy nên các kết nối mới bị kernel drop trước khi tới Nginx',
             'Hết ephemeral port vì có 16 880 kết nối TIME_WAIT đi tới upstream của máy chủ',
             'Backend upstream phản hồi chậm nên Nginx đóng các socket và báo lỗi file descriptor'],
            '''`accept4() failed (24: Too many open files)` + `Max open files 1024` (soft limit) ⇒ worker cạn **fd**. `worker_connections 8192` là con số không thể đạt được vì mỗi kết nối client (cộng thêm kết nối tới upstream) tốn 1–2 fd.
- dmesg không có dòng nf_conntrack ⇒ loại conntrack.
- Lỗi ở đây là `accept4/socket` errno 24, không phải `Cannot assign requested address` ⇒ không phải hết port. TIME_WAIT nhiều chỉ là hệ quả phụ.
Sửa: `worker_rlimit_nofile 65535;` và `LimitNOFILE=65535` trong unit systemd.''', [], data('Kết quả lệnh', 'linux_diag.txt', LINUX_TXT)),
    ]),
    L('Mạng ảo hóa: VMware ESXi và Docker', r"""
### VMware vSphere
- **Standard vSwitch** (cấu hình riêng trên từng host) và **Distributed Switch** (vDS, quản lý tập trung qua vCenter, có port mirroring, NetFlow).
- **Port group** gán VLAN theo ba kiểu:
  - **EST**: switch vật lý gắn tag;
  - **VST**: vSwitch gắn tag (VLAN 1–4094);
  - **VGT**: VLAN **4095** – chuyển nguyên tag xuống guest.
- Ba chính sách bảo mật của port group (nên để **Reject**, trừ khi có lý do):

| Chính sách | Cho phép |
|---|---|
| **Promiscuous mode** | VM nhận **mọi** frame trên port group – cần cho IDS/sniffer |
| MAC address changes | Guest đổi MAC **hiệu dụng** và vẫn nhận được traffic tới MAC mới |
| Forged transmits | Guest **gửi** frame có MAC nguồn khác MAC đã cấp |
⇒ Muốn VM chạy Suricata thấy traffic: bật Promiscuous trên một port group **riêng** cho IDS, hoặc dùng port mirroring/ERSPAN của vDS.

### Docker networking
| Driver | Đặc điểm |
|---|---|
| `bridge` (mặc định) | Mạng riêng 172.17.0.0/16, ra ngoài bằng NAT; `-p 8080:80` tạo **DNAT** |
| `host` | Dùng chung network namespace với host (không có cô lập mạng) |
| `macvlan` | Container có MAC/IP riêng trên LAN; host **không** nói chuyện trực tiếp được với container qua interface cha |
| `none` | Không có mạng |

**Bẫy kinh điển:** `docker run -p 3306:3306` ⇒ Docker chèn rule **DNAT** (PREROUTING) và rule trong chain **DOCKER/FORWARD** ⇒ traffic đã DNAT tới container **đi qua FORWARD, không đi qua INPUT** ⇒ `ufw deny 3306` (rule nằm ở INPUT) **không có tác dụng**.
Sửa:
- bind vào localhost: `-p 127.0.0.1:3306:3306`;
- hoặc đặt rule trong chain **`DOCKER-USER`**;
- hoặc không publish cổng DB.
""", [
        mcq('f5', 'VDC', 'Triển khai Suricata trên một VM ESXi để nhận traffic mirror từ port group "DMZ", nhưng VM không thấy gói của các máy khác. Cần làm gì?',
            ['Bật Promiscuous mode cho port group mà vNIC giám sát gắn vào (hoặc cấu hình port mirroring trên vDS)',
             'Đổi vNIC của VM Suricata từ VMXNET3 sang E1000 để card ảo hỗ trợ chế độ bắt gói tin',
             'Gán VM Suricata vào VLAN 4095, khi đó vSwitch sẽ tự sao chép toàn bộ frame tới VM này',
             'Bật MAC address changes cho port group để VM nhận được các frame không gửi tới MAC của nó'],
            'Theo bảng chính sách: chỉ **Promiscuous** cho phép **nhận** frame không gửi tới mình. VLAN 4095 chỉ có nghĩa là chuyển tag xuống guest (vẫn cần promiscuous). MAC changes và Forged transmits liên quan tới việc **đổi/gửi** MAC. Loại vNIC không quyết định điều này.', []),
        mcq('f6', 'VDC', 'Máy chủ Ubuntu bật `ufw default deny incoming` và chỉ `allow 22,443`. Container MySQL chạy bằng `docker run -p 3306:3306 mysql`. Từ Internet, có kết nối được tới 3306 không?',
            ['Có – Docker DNAT tới container nên traffic đi qua FORWARD/DOCKER, không qua INPUT nơi ufw lọc',
             'Không – ufw default deny chặn mọi cổng không được allow, kể cả các cổng của container',
             'Không – container dùng mạng bridge riêng 172.17.0.0/16 nên không thể truy cập từ ngoài',
             'Có – nhưng chỉ khi MySQL trong container được cấu hình bind-address là 0.0.0.0'],
            'Áp dụng đường đi Netfilter (module Firewall): DNAT ở PREROUTING ⇒ đích là IP của container ⇒ đi **FORWARD** (Docker đã chèn rule ACCEPT) ⇒ không bao giờ chạm tới INPUT. Sửa: `-p 127.0.0.1:3306:3306`, rule trong `DOCKER-USER`, hoặc không publish cổng. (Image MySQL mặc định đã nghe trên 0.0.0.0 bên trong container.)', ['Gói sau khi DNAT đi qua chain nào?']),
    ]),
], summary=r"""
- `limit_req`: rate + burst (+ nodelay); chỉ tin XFF từ proxy đã biết; HAProxy `http_req_rate` + `track-sc0 src`.
- Cạn tài nguyên: fd (errno 24), backlog, conntrack, ephemeral port, softirq – mỗi loại có lệnh kiểm tra riêng.
- ESXi: Promiscuous cho IDS. Docker `-p` đi qua FORWARD ⇒ ufw/INPUT không chặn được ⇒ dùng DOCKER-USER hoặc bind 127.0.0.1.
""")

# ======================================================================
R4_DESIGN = M('r4-design', 4, 'p3', '🏰', 'Thiết kế phòng thủ theo chiều sâu & Anti-DDoS (câu 10 điểm)', 35,
              ['Áp dụng các nguyên tắc defense-in-depth, least privilege, segmentation',
               'Lập luận vì sao cách đơn giản thất bại trước khi đề xuất giải pháp',
               'Viết đáp án đủ 3 lớp (mạng/WAF – ứng dụng – giám sát) cho từng loại tấn công'],
              ['s2-attacks', 's2-ids-waf', 'r4-infra'], [
    L('Nguyên tắc và khung trả lời', r"""
### Nguyên tắc
- **Defense in depth:** nhiều lớp độc lập; một lớp hỏng vẫn còn lớp khác.
- **Least privilege:** mỗi thành phần chỉ có đúng quyền nó cần (tài khoản DB của ứng dụng không phải root, container không chạy privileged).
- **Segmentation / Zero Trust:** chia vùng (DMZ, app, DB, quản trị); mặc định từ chối giữa các vùng; xác thực mọi truy cập.
- **Fail secure** và **khả năng quan sát** (log, metric, cảnh báo, playbook).

### Khung 3 lớp (người chấm tìm đủ 3 lớp cho **từng** loại tấn công)
| Lớp | Câu hỏi tự đặt | Ví dụ |
|---|---|---|
| **Mạng / Anti-DDoS / WAF** | Chặn được sớm nhất ở đâu? Cái gì vượt quá khả năng on-prem? | Scrubbing, Flowspec, SYN proxy, CDN/WAF, rate-limit nhiều chiều (IP, user, ASN, fingerprint JA4), challenge |
| **Ứng dụng** | Lỗ hổng gốc là gì, sửa trong code thế nào? | MFA, lockout mềm, kiểm tra quyền sở hữu object, cache, circuit breaker, giới hạn kích thước truy vấn |
| **Giám sát / Cảnh báo** | Chỉ số nào phát hiện được? Ai làm gì khi có cảnh báo? | bps/pps (NetFlow), CPS, tỷ lệ 4xx/5xx, p95 latency, tỷ lệ login fail, SIEM correlation, runbook |

### Mẹo ghi điểm
1. Mở đầu bằng **một câu giải thích vì sao cách đơn giản thất bại** – đây là điểm phân loại ứng viên.
2. Mỗi biện pháp nêu **cơ chế**, không chỉ nêu tên sản phẩm.
3. Có **đánh đổi**: chi phí, false positive, trải nghiệm người dùng.
""", [
        mcq('z1', 'VD', 'Credential stuffing đến từ **15 000 IP proxy dân cư**, mỗi IP chỉ 2–3 request/giờ. Vì sao "rate-limit theo IP" **thất bại**?',
            ['Mỗi IP luôn nằm dưới mọi ngưỡng hợp lý; cần đếm theo username, thiết bị, ASN và tỷ lệ fail toàn cục',
             'Rate-limit theo IP chỉ áp dụng được với IPv6, trong khi proxy dân cư dùng IPv4 nên không đếm được',
             'Proxy dân cư mã hóa traffic bằng TLS nên WAF không đọc được IP nguồn thật của từng request',
             'Rate-limit theo IP chỉ chặn được request GET, còn đăng nhập dùng POST nên không bị giới hạn'],
            'Bài toán phân phối: 15 000 IP × 3 request/giờ = 45 000 lần thử mỗi giờ, nhưng **mỗi IP** trông như một người dùng bình thường. Phải đổi **chiều đếm**: username bị nhắm tới, fingerprint, ASN, tỷ lệ fail toàn hệ thống so với baseline.', []),
    ]),
    L('Bảng tra DDoS → đối sách đúng và sai', r"""
| Tầng | Kiểu tấn công | Đối sách đúng | Đối sách **sai** hay gặp |
|---|---|---|---|
| L3/4 volumetric | UDP flood, NTP/DNS/Memcached amplification | Upstream: scrubbing, Flowspec drop theo sport | Chặn IP trên server (uplink đã nghẽn) |
| L4 protocol | SYN flood | SYN cookies, SYN proxy, lọc trước firewall stateful | Chặn IP nguồn (giả mạo) |
| L4 protocol | ACK/RST flood | Stateful drop INVALID, rate-limit | Tăng conntrack vô hạn |
| L7 | HTTP GET/POST flood, cache-busting | Challenge, rate-limit nhiều chiều, chuẩn hóa cache key, cache | Chỉ rate-limit theo IP |
| L7 | Slowloris / slow POST | Timeout ngắn, `limit_conn`, proxy event-driven | Tăng `worker_connections` vô hạn |
| L7 | Endpoint nặng (search, export, report) | Cache, phân trang, queue bất đồng bộ, giới hạn riêng cho endpoint, circuit breaker | Scale ngang vô hạn (tốn tiền, vẫn sập DB) |
""", [
        short('z2', 'VDC', 'Một báo điện tử bị **HTTP GET flood** 400 000 rps vào `/search?q=<chuỗi ngẫu nhiên>` từ khoảng 20 000 IP (UA giống trình duyệt thật). DB tìm kiếm quá tải, CDN không cache được. Đề xuất phòng thủ **3 lớp** (khoảng 10 dòng).',
              """**Vì sao cách đơn giản thất bại:** mỗi query là duy nhất ⇒ cache miss, mọi request đều chạm tới DB; 20 000 IP ⇒ mỗi IP chỉ khoảng 20 rps ⇒ rate-limit theo IP với ngưỡng thấp sẽ chặn nhầm người dùng NAT.

**Lớp mạng / CDN / WAF:**
- Challenge (JS/managed challenge) riêng cho `/search` với client chưa có cookie hợp lệ.
- Rate-limit theo fingerprint (JA4/header order) và theo ASN.
- Chuẩn hóa và giới hạn `q` (độ dài, ký tự); cache kết quả rỗng/thường gặp trong ngắn hạn.

**Lớp ứng dụng:**
- Tách search sang engine riêng (Elasticsearch) có **circuit breaker** và **timeout** để không kéo sập DB chính.
- Đặt quota truy vấn đồng thời; trả kết quả đã cache hoặc kết quả rút gọn khi quá tải (graceful degradation).
- Yêu cầu token chống bot (ký HMAC từ trang gốc) cho API search.

**Lớp giám sát:**
- Theo dõi rps theo endpoint, tỷ lệ cache-miss, p95 latency của search, CPU DB, số `q` duy nhất mỗi phút.
- Cảnh báo theo baseline; playbook: bật challenge → hạ ngưỡng → báo nhà cung cấp CDN/scrubbing.""",
              'Tự kiểm tra theo khung: (1) có câu "vì sao thất bại"? (2) đủ 3 lớp? (3) mỗi biện pháp nêu **cơ chế**? (4) có nêu đánh đổi (challenge làm phiền người dùng)? Bài này kết hợp kiến thức về rate-limit, cache và log (cache-busting).', ['Vì sao CDN không giúp được gì?']),
    ]),
    L('Tình huống tổng hợp: credential stuffing + IDOR', r"""
- **Credential stuffing ≠ brute-force:** dùng các cặp email/mật khẩu **đã lộ** từ nơi khác, mỗi tài khoản chỉ thử 1–2 lần, IP xoay vòng.
- **IDOR:** `/api/orders/{id}` trả về đơn hàng mà **không kiểm tra** `order.owner_id == user_id`. ID ngẫu nhiên (UUID) **không phải** bản vá – nó chỉ làm việc dò khó hơn, ID vẫn có thể lộ qua log, link chia sẻ hoặc API khác.
- Giám sát: login thành công từ thiết bị mới ngay sau một chuỗi fail; một token truy cập nhiều ID tuần tự.
""", [
        short('z3', 'VDC', 'API `/api/login` bị credential stuffing qua 15 000 IP proxy dân cư, còn `/api/orders/{id}` bị vét ID. Đề xuất phòng thủ **3 lớp** (khoảng 10 dòng).',
              """**Mạng / WAF:**
- Bot management (fingerprint JA4, thứ tự header, hành vi), challenge cho client lạ.
- Rate-limit theo **username, thiết bị, ASN** (không chỉ theo IP); dùng IP reputation của proxy dân cư.
- Rule WAF khi một phiên truy cập nhiều `order_id` khác nhau.

**Ứng dụng:**
- MFA/step-up theo mức rủi ro; chặn mật khẩu đã lộ (HIBP k-anonymity); lockout mềm kèm thông báo; thông báo lỗi đăng nhập chung chung.
- **Kiểm tra `order.owner_id == session.user_id`** ở server, trả 404 đồng nhất cho mọi trường hợp không có quyền.
- UUID chỉ là lớp phụ; giới hạn số order khác nhau mỗi phiên.

**Giám sát:**
- Tỷ lệ login fail **toàn cục** so với baseline; số username bị thử trên mỗi ASN.
- Login thành công từ thiết bị mới sau chuỗi fail; một token gọi nhiều ID tuần tự.
- SIEM correlation + playbook: thu hồi session, buộc đặt lại mật khẩu, thông báo cho khách hàng.""",
              '(1) Gạch ra **vì sao cách đơn giản thất bại** (IP xoay vòng ⇒ rate-limit IP vô dụng; UUID không thay được kiểm tra quyền). (2) Điền đủ 3 lớp cho **từng** loại tấn công. (3) Mỗi biện pháp nêu cơ chế.',
              ['IDOR được sửa ở lớp nào thì mới là sửa gốc?']),
    ]),
], summary=r"""
- Khung 3 lớp × từng loại tấn công; mở đầu bằng "vì sao cách đơn giản thất bại"; nêu cơ chế và đánh đổi.
- DDoS: đối sách đúng theo tầng; endpoint nặng cần cache, circuit breaker và giới hạn riêng.
- IDOR sửa bằng kiểm tra quyền sở hữu ở server; credential stuffing đếm theo chiều khác IP.
""")

MODULES = [R4_CODE, R4_INFRA, R4_DESIGN]
