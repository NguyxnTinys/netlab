# -*- coding: utf-8 -*-
"""Question content for the VCS mock exams.

Placeholders <<KEY>> are filled by build_vcs_exam.py with facts computed from the generated artifacts.
Markdown subset supported by js/vcs_exam.js: ### heading, **bold**, `code`, ```code blocks```, '- ' lists, blank-line paragraphs.
"""
import base64
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))


def _read(name):
    with open(os.path.join(HERE, 'solutions', name), encoding='utf-8') as fh:
        return fh.read()


def _b64u(o):
    return base64.urlsafe_b64encode(json.dumps(o, separators=(',', ':')).encode()).decode().rstrip('=')


FORGED_JWT = _b64u({'alg': 'none', 'typ': 'JWT'}) + '.' + _b64u({'sub': 'u1024', 'role': 'admin'}) + '.'

TEMPLATE = 'Kết luận: \nBằng chứng: \nNguyên nhân & Khắc phục: '


def section(sid, title, md='', artifacts=None):
    return {'type': 'section', 'id': sid, 'title': title, 'md': md, 'artifacts': artifacts or []}


def mcq(iid, pts, topic, q, options, answer, explain, why=None):
    d = {'type': 'mcq', 'id': iid, 'points': pts, 'topic': topic, 'q': q, 'options': options,
         'answer': answer, 'explain': explain}
    if why is not None:
        d['why'] = why
    return d


def inp(iid, pts, topic, q, accept, answer, explain, placeholder=''):
    return {'type': 'input', 'id': iid, 'points': pts, 'topic': topic, 'q': q, 'accept': accept,
            'answerText': answer, 'explain': explain, 'placeholder': placeholder}


def short(iid, pts, topic, q, rubric, model, template=True):
    assert abs(sum(r[1] for r in rubric) - pts) < 1e-9, (iid, pts)
    return {'type': 'short', 'id': iid, 'points': pts, 'topic': topic, 'q': q,
            'rubric': [{'t': t, 'p': p} for t, p in rubric], 'model': model,
            'template': TEMPLATE if template else ''}


def codebug(iid, pts, topic, title, lang, code, bug_lines, ok_lines, q, rubric, model):
    line_pts = 1
    assert abs(sum(r[1] for r in rubric) + line_pts - pts) < 1e-9, iid
    return {'type': 'codebug', 'id': iid, 'points': pts, 'topic': topic, 'title': title, 'lang': lang,
            'code': code.strip('\n'), 'bugLines': bug_lines, 'okLines': ok_lines, 'linePoints': line_pts, 'q': q,
            'rubric': [{'t': t, 'p': p} for t, p in rubric], 'model': model}


def script(iid, pts, topic, q, rubric, model, artifact):
    assert abs(sum(r[1] for r in rubric) - pts) < 1e-9, iid
    return {'type': 'script', 'id': iid, 'points': pts, 'topic': topic, 'q': q,
            'rubric': [{'t': t, 'p': p} for t, p in rubric], 'model': model, 'artifact': artifact}


def exact(*vals):
    return [{'t': 'exact', 'v': v} for v in vals]


def contains(*vals):
    return [{'t': 'contains', 'v': v} for v in vals]


def regex(*vals):
    return [{'t': 'regex', 'v': v} for v in vals]


def tokset(vals):
    return [{'t': 'set', 'v': vals}]


PART_GOALS = {
    'p1': 'Kiểm tra độ chắc kiến thức gốc, không học vẹt.',
    'p2': 'Đọc dữ liệu thô, khoanh vùng bất thường và suy luận chuỗi tấn công.',
    'p3': 'Đọc hiểu code, chỉ ra root cause, viết payload minh họa và bản vá chuẩn.',
    'p4': 'Viết code sạch, chạy được ngay, xử lý dữ liệu nhiễu/ngoại lệ, tối ưu bộ nhớ.',
}

COMMON_RULES = (
    '- Bấm giờ nghiêm ngặt: **không tra Google/AI** trong 120 phút. Chỗ nào bí hãy ghi vào ô **Ghi chú** rồi chuyển câu.\n'
    '- Câu tự luận viết theo cấu trúc phỏng vấn: **Kết luận → Bằng chứng (dòng log/gói tin/dòng code) → Nguyên nhân & Cách khắc phục**.\n'
    '- Câu trắc nghiệm / điền đáp án / chọn dòng lỗi được **chấm tự động**; câu tự luận & script được **tự chấm theo rubric** sau khi nộp.\n'
    '- Phần 2 có file **.pcap thật** (mở bằng Wireshark) và log tải về được; nếu không có Wireshark, dùng bảng gói tin dạng tshark ngay trong trang.'
)

SCRIPT_RULES = """Viết script **Python hoặc Bash** nhận đầu vào là file `<<FILE>>` (tải ở trên — <<S_TOTAL>> dòng, có lẫn dòng hỏng). Yêu cầu:

1. **Lọc IP tấn công:** một request/sự kiện là *lỗi* nếu status ∈ {401, 403, 404, 500}. Gắn cờ IP có **số lỗi > N** (mặc định N = 20) trong **bất kỳ cửa sổ trượt 60 giây** nào (cửa sổ nửa mở: hai mốc cách nhau ≥ 60 s thì không cùng cửa sổ).
2. **Endpoint bất thường:** liệt kê các path (bỏ query string) có **≥ 10 phản hồi lỗi** (tính trên mọi IP) kèm số lượng theo từng mã trạng thái.
3. **Xuất `report.json`** đúng cấu trúc:

```json
{
  "summary": {"total_lines": 0, "parsed": 0, "malformed": 0, "threshold": 20, "window_seconds": 60},
  "flagged_ips": [
    {"ip": "x.x.x.x", "max_errors_in_window": 0, "window_start": "2026-12-08T03:06:10Z", "total_errors": 0}
  ],
  "suspicious_endpoints": [
    {"path": "/api/login", "errors": 0, "status_counts": {"401": 0}}
  ]
}
```

4. **Chịu lỗi & tối ưu bộ nhớ:** dòng sai định dạng → đếm vào `malformed`, không crash; đọc **streaming** (không `readlines()`/`read()` toàn bộ) để chạy được file hàng trăm MB. `window_start` ghi theo **UTC** dạng `YYYY-MM-DDTHH:MM:SSZ`; mỗi dòng của file (kể cả dòng trống) tính vào `total_lines`.

<<EXTRA>>

Dán script vào ô bên dưới. Sau khi chạy trên máy, dán nội dung `report.json` vào ô **Kiểm tra report** để đối chiếu với đáp án."""

SCRIPT_RUBRIC = [
    ('Parse đúng định dạng (regex/strptime hoặc json), tách path bỏ query string, chuẩn hóa timezone về UTC', 3),
    ('Xử lý dòng hỏng: try/except từng dòng, đếm đúng malformed, không crash; mở file với errors="replace"', 3),
    ('Đọc streaming từng dòng; bộ nhớ chỉ phụ thuộc số IP × kích thước cửa sổ (deque/two-pointer), không nạp cả file', 3),
    ('Sliding window đúng: ngưỡng là "> N" (IP đúng bằng N không bị gắn cờ) và bắt được IP có burst vắt qua ranh giới phút', 5),
    ('Danh sách endpoint bất thường + status_counts chính xác', 2),
    ('report.json đúng schema (json.dump, UTF-8), sắp xếp hợp lý', 2),
    ('Code sạch: tách hàm, argparse (input, N, window, output), thông báo lỗi & exit code rõ ràng', 2),
]


# ======================================================================
# ĐỀ 01
# ======================================================================
def exam01():
    p1 = [
        section('s11', 'A. TCP/IP & Giao thức (8 điểm)'),
        mcq('q1', 1, 'TCP/IP', 'Client gửi **SYN** tới cổng 443 của server và ngay lập tức nhận về gói **[RST, ACK]**. Kết luận đúng nhất là gì?',
            ['Cổng đóng hoặc firewall REJECT bằng tcp-reset',
             'Cổng mở nhưng firewall DROP gói SYN',
             'Server đang bật SYN cookies',
             'Cổng mở, server đang chờ ACK cuối của client'],
            0, 'RST/ACK cho một gói SYN nghĩa là tại cổng 443 không có dịch vụ nào đang lắng nghe (closed port), hoặc firewall chủ động từ chối bằng hành động `REJECT --reject-with tcp-reset`.',
            why=['',
                 'Khi firewall DROP gói SYN, server không phản hồi bất kỳ gói nào về cho client; client sẽ phải thử gửi lại rồi hết thời gian chờ (timeout → Nmap báo `filtered`).',
                 'SYN cookies vẫn trả về `[SYN, ACK]` như bình thường (chỉ thay đổi cách mã hóa ISN để không tốn bảng state), không trả `[RST, ACK]`.',
                 'Cổng đang mở sẽ phản hồi bằng `[SYN, ACK]` ở bước 2 của bắt tay ba bước; trạng thái chờ ACK cuối là `SYN_RECV`, không phải gửi RST.']),
        mcq('q2', 1, 'TCP/IP', 'Đang truyền dữ liệu giữa chừng thì một bên gửi **RST**. Điều gì xảy ra?',
            ['Kết nối hủy ngay, bên kia báo "Connection reset by peer"',
             'Kết nối đóng êm qua 4 bước FIN/ACK',
             'Bên nhận ACK lại gói RST rồi chuyển sang TIME_WAIT',
             'Kết nối chuyển sang CLOSE_WAIT chờ ứng dụng gọi close()'],
            0, 'Cờ **RST** là đóng đột ngột (*abortive close*): hủy kết nối ngay lập tức, loại bỏ dữ liệu chưa gửi/chưa đọc, thường xảy ra khi tiến trình crash, `SO_LINGER=0`, hoặc firewall/IPS chèn gói RST ngắt phiên.',
            why=['',
                 'Đóng kết nối êm (*graceful close*) qua 4 bước dùng cờ **FIN**, cho phép hai bên hoàn tất truyền nốt dữ liệu còn lại trước khi đóng.',
                 'Theo đặc tả TCP, gói RST không bao giờ được bên nhận ACK lại và cũng không đưa socket vào trạng thái `TIME_WAIT`.',
                 '`CLOSE_WAIT` là trạng thái xuất hiện khi socket nhận được gói **FIN** từ đầu kia và đang chờ ứng dụng cục bộ gọi hàm `close()`.']),
        mcq('q3', 1, 'NAT/Proxy', 'Router biên ánh xạ `203.0.113.10:443 → 192.168.1.20:8443` để người dùng Internet truy cập web nội bộ. Đây là cơ chế gì?',
            ['DNAT',
             'SNAT',
             'PAT/Masquerade',
             'Reverse proxy tầng 4'],
            0, '**DNAT (Destination NAT / Port Forwarding)** thay đổi địa chỉ IP đích và/hoặc cổng đích của gói tin đi vào (thường thực hiện ở chain `PREROUTING`) để chuyển hướng lưu lượng từ ngoài Internet vào máy chủ nội bộ.',
            why=['',
                 '**SNAT (Source NAT)** sửa IP **nguồn** ở chiều đi ra (`POSTROUTING`) để che giấu IP nội bộ khi truy cập Internet, không dùng để ánh xạ dịch vụ đi vào.',
                 '**PAT / Masquerade** là dạng SNAT nhiều-ra-một (many-to-one) phân biệt các phiên ra ngoài bằng cổng nguồn, không ánh xạ cố định vào dịch vụ nội bộ.',
                 '**Reverse proxy tầng 4** (như HAProxy TCP mode) kết thúc kết nối TCP từ client rồi tự mở một kết nối TCP mới tới backend; còn NAT chỉ viết lại header trên cùng một luồng.']),
        mcq('q4', 1, 'NAT/Proxy', 'Điểm khác biệt **bản chất** giữa NAT và Proxy là gì?',
            ['NAT chỉ viết lại IP/port trên cùng luồng; proxy kết thúc kết nối và mở kết nối mới',
             'NAT kết thúc kết nối rồi mở kết nối mới; proxy chỉ viết lại IP/port trên cùng luồng',
             'NAT hoạt động ở tầng 7; proxy hoạt động ở tầng 3',
             'Proxy là DNAT có thêm cache'],
            0, 'NAT xử lý trên một luồng kết nối duy nhất (chỉ sửa IP/port trong header), còn Proxy đứng giữa **kết thúc (terminate)** kết nối từ client và mở một kết nối độc lập tới server. Vì vậy sau reverse proxy, log backend thấy IP của proxy nên phải đọc `X-Forwarded-For` (chỉ tin từ proxy tin cậy).',
            why=['',
                 'Phương án này đảo ngược hoàn toàn hai khái niệm: chính **Proxy** mới kết thúc kết nối và mở kết nối mới, còn **NAT** chỉ sửa IP/port trên cùng luồng.',
                 'Ngược tầng hoạt động: NAT làm việc ở tầng 3–4 (IP/TCP/UDP), còn Proxy truyền thống làm việc ở tầng 7 (ứng dụng như HTTP/SOCKS) để hiểu và lọc nội dung.',
                 'DNAT không kết thúc kết nối và không đọc/lọc được payload tầng ứng dụng; còn Proxy luôn duy trì 2 kết nối TCP tách biệt (client↔proxy và proxy↔server).']),
        short('q5', 4, 'TCP/IP', 'Mô tả **đầy đủ** luồng hoạt động từ lúc gõ `https://example.com` trên trình duyệt đến khi nhận được trang web (DNS, TCP, TLS handshake, HTTP).',
              [('Phân tích URL, HSTS/cache trình duyệt; xác định scheme https → cổng 443', 0.5),
               ('DNS: cache trình duyệt → OS/hosts → recursive resolver → root → TLD .com → authoritative; bản ghi A/AAAA, TTL', 1),
               ('Định tuyến: so subnet, ARP lấy MAC default gateway, gói đi qua NAT của router', 0.5),
               ('TCP 3-way handshake SYN → SYN/ACK → ACK tới IP:443', 0.5),
               ('TLS 1.3: ClientHello (SNI, ALPN, key_share) → ServerHello + Certificate + CertificateVerify + Finished; client kiểm tra chuỗi chứng chỉ/hostname/hạn/thu hồi; ECDHE sinh khóa phiên', 1),
               ('HTTP/2 hoặc HTTP/1.1: GET / với Host, nhận response (status, header, body), render, tải tài nguyên phụ, keep-alive', 0.5)],
              """### Đáp án mẫu
1. **Trình duyệt** phân tích URL; nếu domain nằm trong HSTS preload thì bắt buộc HTTPS; kiểm tra cache trang/Service Worker.
2. **DNS**: cache trình duyệt → cache OS / `/etc/hosts` → gửi truy vấn tới **recursive resolver** (UDP/53 hoặc DoH). Resolver hỏi lần lượt **root** → **TLD `.com`** → **authoritative NS của example.com**, nhận bản ghi `A`/`AAAA` và cache theo TTL.
3. **Định tuyến**: IP đích ngoài subnet → gửi tới default gateway (ARP để lấy MAC gateway) → router SNAT/PAT → Internet.
4. **TCP**: `SYN` (Seq=x) → `SYN/ACK` (Seq=y, Ack=x+1) → `ACK` (Ack=y+1) tới cổng 443.
5. **TLS 1.3** (1-RTT): `ClientHello` (phiên bản, cipher suites, **SNI**=example.com, **ALPN**=h2, `key_share` ECDHE) → `ServerHello` + `EncryptedExtensions` + `Certificate` + `CertificateVerify` + `Finished`. Client **xác thực chứng chỉ** (chuỗi tới Root CA tin cậy, đúng hostname, còn hạn, OCSP/CRL) rồi gửi `Finished`. Hai bên dẫn xuất khóa phiên từ ECDHE (forward secrecy).
6. **HTTP**: `GET / HTTP/2`, header `Host`, `Cookie`, `Accept`… Server (thường sau reverse proxy/CDN) trả `200 OK` + HTML; trình duyệt parse HTML, tải CSS/JS/ảnh (tái dùng kết nối), render DOM/CSSOM."""),

        section('s12', 'B. Linux & Windows Internals (10 điểm)'),
        mcq('q6', 1, 'Linux', 'Trên cùng một filesystem: `b` là **hard link** tới `/data/a.txt`, `c` là **symlink** tới `/data/a.txt`. Xóa `/data/a.txt`. Kết quả?',
            ['`b` đọc được; `c` hỏng',
             '`c` vẫn đọc được; `b` hỏng',
             'Cả `b` và `c` vẫn đọc được',
             'Cả `b` và `c` đều hỏng'],
            0, '**Hard link** là một tên tệp mới trỏ trực tiếp tới cùng **inode** dữ liệu. Khi xóa `/data/a.txt`, link count giảm đi 1 nhưng vẫn còn `b` trỏ tới inode đó nên dữ liệu không bị giải phóng. Ngược lại, **symlink** (soft link) chỉ lưu chuỗi đường dẫn `/data/a.txt` nên sẽ thành *broken link* khi file gốc biến mất.',
            why=['',
                 'Đảo ngược bản chất: symlink lưu đường dẫn văn bản nên hỏng khi đích bị xóa, còn hard link giữ trực tiếp tham chiếu inode nên vẫn đọc được bình thường.',
                 'Vì `c` là symlink phụ thuộc vào tên file `/data/a.txt`, nên sau khi `rm /data/a.txt` thì `c` không còn trỏ tới đâu và báo lỗi `No such file or directory`.',
                 'Dữ liệu inode chỉ bị xóa khi link count (số hard link) về 0 và không còn tiến trình nào đang mở file; ở đây `b` vẫn giữ link count = 1.']),
        mcq('q7', 1, 'Linux', 'Ý nghĩa của `-rwsr-xr-x root root /usr/bin/passwd` và `drwxrwxrwt root root /tmp`?',
            ['`s`: chạy với quyền owner; `t`: chỉ chủ file hoặc root được xóa file',
             '`s`: chạy với quyền group; `t`: file tự xóa khi khởi động lại',
             '`s`: chạy với quyền người gọi lệnh; `t`: chỉ root được tạo file',
             '`s`: file được kernel ký số; `t`: thư mục chỉ cho ghi, không cho đọc'],
            0, 'Bit **SUID (`s` ở vị trí owner, 4000)** giúp người dùng thường khi chạy `/usr/bin/passwd` tạm thời mang quyền của chủ sở hữu (`root`) để cập nhật `/etc/shadow`. Bit **Sticky (`t`, 1000)** trên thư mục dùng chung `/tmp` ngăn user này xóa/đổi tên tệp của user khác.',
            why=['',
                 'Chạy với quyền group là **SGID**, chữ `s` sẽ nằm ở nhóm quyền thứ hai (`-rwxr-sr-x`); còn việc dọn `/tmp` khi reboot là do `tmpfs` hoặc `systemd-tmpfiles`, không phải do sticky bit.',
                 'Quyền người gọi lệnh là mặc định của file thường (không cần `s`); trên `/tmp` (`drwxrwxrwt`) mọi user đều có quyền tạo file mới, sticky bit chỉ hạn chế việc **xóa/đổi tên** file của người khác.',
                 'Chữ `s` không phải chữ ký số kernel (đó là IMA/SecureBoot), và thư mục `rwxrwxrwt` vẫn có đầy đủ quyền đọc (`r`) và ghi (`w`) cho tất cả user.']),
        mcq('q8', 1, 'Linux', 'Lệnh nào cho biết **tiến trình nào** đang lắng nghe cổng TCP 4444?',
            ['`ss -tulpn | grep 4444`',
             '`ps aux | grep 4444`',
             '`netstat -rn | grep 4444`',
             '`top -p 4444`'],
            0, '`ss -tulpn` liệt kê các socket mạng đang lắng nghe: `-t` (TCP), `-u` (UDP), `-l` (listening), `-p` (hiện tên/PID tiến trình), `-n` (hiện số cổng thay vì tên dịch vụ). Cần quyền `root`/`sudo` để thấy PID tiến trình của user khác.',
            why=['',
                 '`ps aux | grep 4444` chỉ tìm chuỗi `4444` xuất hiện trong dòng lệnh khởi chạy tiến trình, sẽ bỏ sót nếu tiến trình đọc cổng từ file cấu hình hoặc tham số khác.',
                 '`netstat -rn` (tương đương `ip route`) chỉ in ra **bảng định tuyến (routing table)** của kernel, hoàn toàn không hiển thị socket hay cổng ứng dụng.',
                 'Tham số `-p` của lệnh `top` nhận vào **PID (Process ID)** chứ không phải số hiệu cổng mạng TCP.']),
        mcq('q9', 1, 'Linux', 'Cách phát hiện tiến trình đang chạy nhưng **file thực thi đã bị xóa** khỏi đĩa (kỹ thuật malware hay dùng) và thu mẫu?',
            ['`ls -l /proc/*/exe | grep deleted`, rồi `cp /proc/<pid>/exe`',
             '`find / -nouser -nogroup`, rồi chạy `strings` trên các file tìm được',
             '`lsof +L1`, rồi `kill -9` tiến trình và khôi phục bằng extundelete',
             '`ls -la /tmp /dev/shm`, rồi `sha256sum` các file ẩn'],
            0, 'Khi file thực thi bị xóa trong lúc tiến trình vẫn chạy, kernel vẫn giữ inode của file trong RAM. Symlink `/proc/<pid>/exe` hiển thị kèm `(deleted)` và bạn có thể copy trực tiếp ra đĩa để giữ mẫu phân tích trước khi chấm dứt tiến trình.',
            why=['',
                 '`find / -nouser -nogroup` tìm các file còn tồn tại trên đĩa nhưng không thuộc user/group nào (orphan owner), không tìm được file thực thi đã bị `unlink` khỏi đĩa.',
                 '`lsof +L1` đúng là giúp phát hiện file đã xóa đang mở, nhưng hành động **`kill -9` trước khi copy** sẽ làm kernel giải phóng ngay inode, khiến mẫu mã độc biến mất vĩnh viễn.',
                 '`/tmp` và `/dev/shm` chỉ chứa các file đang hiện hữu trên đĩa/tmpfs; file đã bị `unlink` sau khi chạy sẽ không còn thấy bằng `ls -la`.']),
        mcq('q10', 1, 'Windows/AD', 'Vai trò của tiến trình **LSASS** (`lsass.exe`) và vì sao attacker hay nhắm vào nó?',
            ['Giữ NTLM hash và Kerberos ticket trong RAM',
             'Lưu file SAM trên đĩa và mã hóa bằng BitLocker',
             'Quản lý Windows Update và chữ ký driver',
             'Quản lý phiên RDP và clipboard người dùng'],
            0, '**LSASS (Local Security Authority Subsystem Service)** xác thực đăng nhập người dùng và lưu giữ **NTLM hash, Kerberos ticket (TGT/TGS)** ngay trong bộ nhớ RAM để phục vụ Single Sign-On, nên là mục tiêu hàng đầu cho kỹ thuật dump credential (như Mimikatz, ProcDump).',
            why=['',
                 'File SAM (`C:\\Windows\\System32\\config\\SAM`) do kernel/registry quản lý và được mã hóa bằng **SYSKEY/BootKey**, không phải do LSASS mã hóa bằng BitLocker.',
                 'Dịch vụ quản lý cập nhật Windows là `wuauserv` (Windows Update Service), còn chữ ký driver do nhân hệ điều hành và Code Integrity (`ci.dll`) kiểm tra.',
                 'Phiên Remote Desktop và chuyển tiếp clipboard do dịch vụ `TermService` cùng tiến trình `rdpclip.exe` đảm nhiệm, không phải LSASS.']),
        mcq('q11', 1, 'Windows/AD', 'Trong Kerberos (AD), **Kerberoasting** khai thác điều gì?',
            ['Service ticket (TGS) của tài khoản có SPN, crack offline',
             'TGT của user khác, crack offline',
             'Tài khoản tắt pre-authentication, crack AS-REP offline',
             'Hash krbtgt bị lộ, tự ký TGT'],
            0, 'Trong Active Directory, mọi tài khoản domain hợp lệ đều có thể yêu cầu KDC cấp **Service Ticket (TGS)** cho bất kỳ dịch vụ nào có gán **SPN**. TGS này được mã hóa bằng hash mật khẩu của tài khoản dịch vụ đó, nên attacker xin TGS rồi mang về crack offline mà không cần gửi thêm gói tin nào tới dịch vụ.',
            why=['',
                 '**TGT** luôn được mã hóa bằng khóa bí mật của tài khoản **krbtgt**, chứ không mã hóa bằng mật khẩu của user khác nên không thể xin TGT của user khác để crack.',
                 'Lợi dụng tài khoản tắt Kerberos pre-authentication để xin và crack `AS-REP` là kỹ thuật **AS-REP Roasting**, không phải Kerberoasting.',
                 'Đánh cắp hash của tài khoản `krbtgt` để tự tạo TGT giả mạo toàn miền là kỹ thuật **Golden Ticket** (hậu khai thác), không phải Kerberoasting.']),
        mcq('q12', 1, 'Windows/AD', 'Trên DC/Server thấy chuỗi sự kiện: hàng trăm **4625** từ cùng IP → một **4624 (Logon Type 3)** từ IP đó → **7045** trên server đích. Diễn giải đúng?',
            ['Brute-force thành công, đăng nhập SMB rồi tạo service chạy lệnh',
             'Brute-force thành công, đăng nhập RDP rồi cài phần mềm điều khiển từ xa',
             'Password spraying thất bại, tài khoản bị khóa (4740) rồi admin tạo lại service',
             'Kerberoasting thành công, tạo tài khoản admin mới trên server đích'],
            0, '**Event 4625** lặp lại hàng trăm lần từ 1 IP là brute-force thất bại; **4624 với Logon Type 3 (Network)** là đăng nhập mạng thành công (qua SMB/RPC); **7045** là cài đặt một Windows Service mới — đặc trưng của công cụ di chuyển ngang kiểu `PsExec` / `smbexec`.',
            why=['',
                 'Đăng nhập qua giao diện đồ họa **RDP** phải ghi nhận **Logon Type 10 (RemoteInteractive)**, không phải Logon Type 3 (Network).',
                 'Sự kiện `4624` chứng tỏ kẻ tấn công đã **đăng nhập thành công** chứ không phải thất bại, và không có dấu hiệu Event `4740` (Account Lockout).',
                 'Kerberoasting ghi nhận qua Event `4769` (yêu cầu TGS), còn tạo tài khoản mới là Event `4720`; chuỗi `4624 Type 3 → 7045` là tạo service từ xa.']),
        short('q13', 3, 'Linux', 'Bạn SSH vào một Linux server nghi bị nhiễm. Nêu **các lệnh cụ thể** và ý nghĩa để: (1) tìm tiến trình đang mở cổng/kết nối mạng, (2) tìm tiến trình ngốn CPU/RAM bất thường, (3) phát hiện tiến trình chạy từ file đã bị xóa, và (4) nguyên tắc thu thập bằng chứng.',
              [('Mạng: `ss -tulpn`, `ss -tanp state established`, `lsof -i -P -n` (hoặc netstat -antp)', 1),
               ('Tài nguyên: `top`/`htop`, `ps aux --sort=-%cpu | head`, `ps aux --sort=-%mem`', 0.5),
               ('File bị xóa: `ls -l /proc/*/exe | grep deleted`, xem `/proc/<pid>/cmdline|environ|maps|fd`, copy `/proc/<pid>/exe` ra để hash', 1),
               ('Nguyên tắc: không kill/reboot vội, thu thập volatile trước (memory, kết nối), ghi hash & timestamp, kiểm tra persistence (cron, systemd, authorized_keys, ~/.bashrc)', 0.5)],
              """### Đáp án mẫu
```bash
# 1) Tiến trình mở cổng / kết nối
sudo ss -tulpn                      # cổng đang LISTEN + PID/program
sudo ss -tanp state established     # kết nối đang thiết lập (tìm IP lạ, cổng 4444/1337…)
sudo lsof -i -P -n                  # mọi socket mạng theo tiến trình
# 2) Tiến trình ngốn tài nguyên
ps aux --sort=-%cpu | head -n 10
ps aux --sort=-%mem | head -n 10
top -c                               # chú ý tên giả mạo [kworker], khoảng trắng lạ
# 3) Tiến trình chạy từ file đã bị xóa
ls -l /proc/*/exe 2>/dev/null | grep '(deleted)'
cat /proc/<pid>/cmdline | tr '\\0' ' '; ls -l /proc/<pid>/cwd /proc/<pid>/fd
cp /proc/<pid>/exe /root/ir/sample.bin && sha256sum /root/ir/sample.bin
```
**Nguyên tắc:** thu thập theo thứ tự biến động (RAM → kết nối → tiến trình → đĩa), không kill/reboot trước khi lấy mẫu, ghi lại hash + thời gian, sau đó rà persistence: `crontab -l`, `/etc/cron*`, `systemctl list-unit-files --state=enabled`, `~/.ssh/authorized_keys`, `/etc/ld.so.preload`, `~/.bashrc`."""),

        section('s13', 'C. Mật mã ứng dụng (7 điểm)'),
        inp('q14', 1, 'Crypto', 'Header bắt được: `Authorization: Basic YWRtaW46UEBzc3cwcmQ=`. Giá trị gốc là gì? (đây là encoding hay encryption?)',
            exact('admin:P@ssw0rd'), 'admin:P@ssw0rd',
            'Base64 chỉ là **encoding** – đảo ngược không cần khóa: `echo YWRtaW46UEBzc3cwcmQ= | base64 -d`. Basic Auth vì vậy **bắt buộc** đi qua TLS.', 'user:password'),
        mcq('q15', 1, 'Crypto', 'AES-GCM cung cấp những thuộc tính nào?',
            ['Bảo mật và toàn vẹn',
             'Chỉ bảo mật',
             'Bảo mật và chống chối bỏ',
             'Chỉ toàn vẹn'],
            0, '**AES-GCM** (Galois/Counter Mode) là chế độ **AEAD** kết hợp mã hóa dòng CTR (đảm bảo **bảo mật**) và hàm GHASH sinh authentication tag (đảm bảo **toàn vẹn** dữ liệu lẫn header AAD). Lưu ý tuyệt đối không tái sử dụng cặp `(key, nonce)`.',
            why=['',
                 'Các chế độ cũ như AES-CBC hay AES-CTR thuần chỉ cung cấp tính bảo mật (cần ghép thêm HMAC); còn AES-GCM tích hợp sẵn tag xác thực toàn vẹn.',
                 'Chống chối bỏ (*non-repudiation*) đòi hỏi **chữ ký số bất đối xứng** (RSA/ECDSA) dùng khóa riêng tư, vì ở AES-GCM cả hai bên đều giữ chung một khóa bí mật nên ai cũng tạo được tag.',
                 'AES-GCM mã hóa toàn bộ bản rõ bằng chế độ CTR chứ không phải chỉ tính tag xác thực (khác với GMAC vốn chỉ xác thực không mã hóa).']),
        mcq('q16', 1, 'Crypto', 'Vì sao thực tế ít khi dùng RSA để mã hóa trực tiếp một file 2 GB?',
            ['RSA chậm và chỉ mã hóa được khối nhỏ',
             'RSA bị cấm cho dữ liệu lớn theo FIPS',
             'RSA là hàm một chiều, không giải mã được',
             'RSA chỉ hỗ trợ dữ liệu văn bản'],
            0, 'Phép toán lũy thừa modulo số lớn của **RSA** chậm hơn AES hàng nghìn lần và kích thước dữ liệu mỗi lần mã hóa phải nhỏ hơn độ dài khóa (với RSA-2048 + OAEP chỉ chứa tối đa ~190 byte). Do đó thực tế dùng **mã hóa lai (hybrid)**: AES mã hóa file 2 GB, rồi dùng RSA mã hóa khóa AES.',
            why=['',
                 'Chuẩn FIPS không đặt lệnh cấm RSA vì lý do pháp lý; đây là giới hạn toán học về kích thước khối dữ liệu và chi phí tính toán.',
                 'RSA là thuật toán **mã hóa bất đối xứng hai chiều** (dùng public key để mã hóa và private key để giải mã), không phải hàm băm một chiều.',
                 'RSA xử lý trên số nguyên/chuỗi byte nhị phân nên không phân biệt văn bản hay tệp nhị phân.']),
        short('q17', 4, 'Crypto', 'Tại sao lưu mật khẩu bằng `MD5(password)` hoặc `SHA256(password)` **không kèm salt** lại không an toàn? Đề xuất cách lưu đúng.',
              [('Hàm băm nhanh → GPU thử hàng tỷ hash/giây; brute-force/dictionary rất rẻ', 1),
               ('Không salt → cùng mật khẩu cùng hash: dùng rainbow table/bảng tra sẵn, crack một lần lộ mọi user trùng mật khẩu, lộ cả việc ai dùng chung mật khẩu', 1),
               ('MD5 đã bị phá về collision; nhưng nêu rõ vấn đề chính là tốc độ + thiếu salt (không phải "giải mã được")', 0.5),
               ('Giải pháp: Argon2id/bcrypt/scrypt (salt ngẫu nhiên riêng từng user, cost/memory điều chỉnh), có thể thêm pepper trong HSM/secret; migrate bằng rehash khi user đăng nhập', 1.5)],
              """### Đáp án mẫu
**Kết luận:** MD5/SHA-256 là hàm băm **thiết kế để nhanh**, và thiếu salt khiến tấn công tiền tính toán khả thi.
- **Tốc độ:** một GPU hiện đại tính hàng chục tỷ MD5/s, hàng tỷ SHA-256/s → thử toàn bộ mật khẩu 8 ký tự thường + wordlist + rule (hashcat) trong vài giờ.
- **Không salt:** `SHA256("123456")` luôn giống nhau → tra ngay trong **rainbow table**/Google; một lần crack lộ mọi tài khoản trùng mật khẩu; attacker còn thấy nhóm user dùng chung mật khẩu.
- MD5 còn yếu collision, nhưng với mật khẩu vấn đề chính là **tốc độ + thiếu salt** – hash không "giải mã" được, chỉ **đoán** được.

**Khắc phục:**
```python
from argon2 import PasswordHasher
ph = PasswordHasher(time_cost=3, memory_cost=64*1024, parallelism=2)   # Argon2id, salt 16B tự sinh
stored = ph.hash(password)          # $argon2id$v=19$m=65536,t=3,p=2$<salt>$<hash>
ph.verify(stored, attempt)          # so sánh constant-time
```
- Hoặc `bcrypt` (cost ≥ 12). Có thể thêm **pepper** (khóa bí mật lưu ngoài DB/HSM).
- **Migrate:** bọc hash cũ `argon2(sha256(pw))` ngay, hoặc rehash khi user đăng nhập thành công; buộc đổi mật khẩu nếu nghi lộ DB."""),
    ]

    p2 = [
        section('s21', 'A. Phân tích PCAP (15 điểm)',
                'File capture từ segment LAN `10.10.20.0/24` của công ty ShopX, ngày **08/12/2026**, khoảng **07:05–07:16 (UTC)**. '
                'Máy chủ nội bộ `10.10.20.5`, DNS resolver `10.10.20.1`. Tải file `.pcap` để mở bằng Wireshark, hoặc dùng bảng gói tin dạng tshark bên dưới (lọc bằng regex).\n\n'
                'Thời gian trả lời theo **UTC**, định dạng `HH:MM:SS`.',
                ['pcap', 'pcap_summary']),
        inp('q18', 2, 'PCAP', 'IP nguồn thực hiện **quét cổng** là gì?', exact('<<P_ATK>>'), '<<P_ATK>>',
            'Wireshark: *Statistics → Conversations → TCP*, hoặc filter `tcp.flags.syn==1 && tcp.flags.ack==0` → một IP gửi <<P_SCAN_N>> SYN tới <<P_SRV>> trong vài giây (<<P_SCAN_START>>–<<P_SCAN_END>>), cổng đích ngẫu nhiên, cổng nguồn cố định 41873.', 'x.x.x.x'),
        mcq('q19', 2, 'PCAP', 'Kỹ thuật quét được sử dụng là gì? Chọn đáp án có **lập luận đúng**.',
            ['SYN scan (-sS): cổng mở trả SYN/ACK, máy quét gửi RST, không ACK',
             'Connect scan (-sT): cổng mở bắt tay đủ 3 bước rồi RST',
             'FIN scan (-sF): cổng đóng trả RST/ACK, cổng mở không phản hồi',
             'ACK scan (-sA): cổng không bị lọc đều trả về RST'],
            0, 'Trong PCAP, filter `ip.src==<<P_ATK>> && tcp.flags.reset==1 && tcp.flags.ack==0` khớp đúng số cổng mở và **không có gói ACK** nào hoàn tất bắt tay ba bước (half-open scan). Cổng đóng trả `[RST, ACK]`, cổng mở theo chuỗi `SYN → SYN/ACK → RST`.',
            why=['',
                 '**Connect scan (`-sT`)** đi qua hàm `connect()` của hệ điều hành nên phải gửi gói **ACK** hoàn tất bắt tay ba bước rồi mới đóng, đồng thời cổng nguồn thay đổi theo từng probe (trái với PCAP này).',
                 '**FIN scan (`-sF`)** gửi gói chỉ bật cờ `FIN` (không bật `SYN`), trong khi capture cho thấy các probe đều mang cờ `SYN`.',
                 '**ACK scan (`-sA`)** gửi gói mang cờ `ACK` để dò luật firewall (stateful/stateless), không gửi `SYN` và không phân biệt được cổng mở hay đóng.']),
        inp('q20', 2, 'PCAP', 'Liệt kê **các cổng mở** trên <<P_SRV>> (cách nhau bởi dấu phẩy).', tokset(['22', '80', '3306', '8080']), '<<P_OPEN>>',
            'Filter `ip.src==<<P_SRV>> && tcp.flags.syn==1 && tcp.flags.ack==1` → cổng nguồn của các SYN/ACK là cổng mở. MySQL 3306 lộ ra LAN là một phát hiện cần báo cáo.', '22, 80, ...'),
        inp('q21', 1, 'PCAP', 'Sau khi quét, máy tấn công brute-force SSH. Dựa vào **SSH client banner**, công cụ/thư viện nào được dùng?', contains('libssh', 'hydra'), 'libssh (SSH-2.0-libssh_0.10.6 – đặc trưng của Hydra)',
            'Filter `ssh.protocol` → client gửi `SSH-2.0-libssh_0.10.6` (Hydra/Medusa dùng libssh), khác hẳn OpenSSH client của người dùng thật. ~30 phiên ngắn liên tiếp từ <<P_BRUTE_START>>.', 'tên công cụ / thư viện'),
        inp('q22', 1, 'PCAP', 'Phiên SSH **bất thường kéo dài** (nghi brute-force thành công) dùng **cổng nguồn** nào?', exact('<<P_SUCC_PORT>>'), '<<P_SUCC_PORT>>',
            '*Statistics → Conversations → TCP*, sắp xếp theo **Duration/Bytes**: các phiên thất bại chỉ ~3 s và bị server đóng (FIN từ cổng 22); phiên cổng <<P_SUCC_PORT>> kéo dài <<P_SUCC_START>>–<<P_SUCC_END>> với hàng trăm gói tương tác → đăng nhập thành công.', 'port'),
        inp('q23', 2, 'PCAP', 'Máy `<<P_VICTIM>>` có dấu hiệu **DNS tunneling**. Tên miền gốc (registered domain) được dùng là gì?', contains('cdn-telemetry.net'), '<<P_TUN_DOMAIN>>',
            'Filter `dns.qry.name.len > 60` hoặc `dns.qry.type == 16` (TXT). Dấu hiệu: label dài 52 ký tự toàn `[a-z2-7]` (base32), entropy cao, cùng một domain gốc, đều đặn ~2.5 s, kiểu TXT, response cực ngắn.', 'domain'),
        inp('q24', 3, 'PCAP', 'Ghép & giải mã payload tunneling. Chuỗi cờ có dạng `VCS{...}` là gì?', contains('vcs{dns_tunnel_b32_exfil_0812}'), '<<P_SECRET>>',
            """Label đầu tiên là dữ liệu **base32** (chữ thường, bỏ padding), label thứ hai là số thứ tự.
```bash
tshark -r capture_shopx.pcap -Y 'dns.flags.response==0 && dns.qry.name contains "cdn-telemetry"' \\
  -T fields -e dns.qry.name | cut -d. -f1 | tr -d '\\n' > b32.txt
python3 -c "import base64;s=open('b32.txt').read().strip().upper();print(base64.b32decode(s+'='*(-len(s)%8)).decode())"
```
Nội dung: `<<P_SECRET_FULL>>` → **rò rỉ file khách hàng** qua DNS.""", 'VCS{...}'),
        inp('q25', 1, 'PCAP', 'Phiên DNS tunneling **bắt đầu** lúc mấy giờ (truy vấn đầu tiên, UTC)?', contains('<<P_TUN_START>>'), '<<P_TUN_START>>',
            'Gói truy vấn đầu tiên tới `*.cdn-telemetry.net`. (Trong Wireshark: *View → Time Display Format → UTC Date and Time*.)', 'HH:MM:SS'),
        inp('q26', 1, 'PCAP', 'Phiên DNS tunneling **kết thúc** lúc mấy giờ (truy vấn cuối cùng, UTC)?', contains('<<P_TUN_END>>'), '<<P_TUN_END>>',
            'Tổng cộng <<P_TUN_N>> truy vấn TXT, kéo dài <<P_TUN_START>> → <<P_TUN_END>>.', 'HH:MM:SS'),

        section('s22', 'B. Phân tích Web Access Log & auth.log (15 điểm)',
                'Web server `shopx-web01` (Apache, múi giờ +0700) ngày **08/12/2026**. Định dạng: `%h %l %u %t "%r" %>s %b "%{Referer}i" "%{User-Agent}i" %D` '
                '(trường cuối `%D` = **thời gian xử lý tính bằng micro-giây**). Kèm `/var/log/auth.log` cùng máy.\n\n'
                'Gợi ý lệnh: `awk \'{print $1}\' access.log | sort | uniq -c | sort -rn`, `grep -v \'" 200 \'`, so sánh **kích thước response** và **%D**.',
                ['access', 'auth']),
        inp('q27', 1, 'Log', 'IP tấn công chính là gì?', exact('<<L_ATK>>'), '<<L_ATK>>',
            '`awk \'$9>=400{print $1}\' access.log | sort | uniq -c | sort -rn | head` → <<L_ATK>> có hàng trăm request lỗi, đổi nhiều User-Agent.', 'x.x.x.x'),
        inp('q28', 1, 'Log', 'User-Agent của công cụ **rà quét thư mục** (404 liên tục) là gì?', contains('gobuster'), 'gobuster/3.6',
            'Từ <<L_GOB_START>> đến <<L_GOB_END>>: ~100 request/phút, hầu hết 404 (196 byte), vài 301/403 (`/admin`, `/uploads`, `/.git/HEAD`, `/.env`).', 'tên công cụ'),
        inp('q29', 1, 'Log', 'User-Agent của công cụ **khai thác SQL injection** là gì?', contains('sqlmap'), 'sqlmap/1.8.11#stable',
            '`grep -i sqlmap access.log` – sqlmap không đổi UA mặc định nếu không dùng `--random-agent`.', 'tên công cụ'),
        mcq('q30', 2, 'Log', 'Lỗ hổng nào đã bị **khai thác thành công**?',
            ['SQL Injection tại tham số `id` của endpoint `/product.php`',
             'Local File Inclusion tại tham số `page` của `/index.php`',
             'SQL Injection tại tham số `q` của `/search.php`',
             'Lộ mã nguồn qua thư mục `/.git/` (HEAD, config)'],
            0, 'Chỉ có `/product.php?id=` xuất hiện sự biến thiên rõ rệt về kích thước response và độ trễ `%D` theo từng payload SQLi (boolean, time-based, UNION dump bảng `users`).',
            why=['',
                 'Các payload LFI tới `/index.php?page=` luôn trả về kích thước cố định 5.102 byte (= trang mặc định), chứng tỏ tham số đã bị lọc và không đọc được tệp nội bộ.',
                 '`/search.php?q=` luôn trả về đúng 6.122 byte bất kể payload là gì, chứng tỏ tham số không bị tiêm SQL.',
                 'Các yêu cầu tới `/.git/HEAD` hay `/.env` đều nhận mã lỗi **403 Forbidden**, nghĩa là máy chủ đã chặn truy cập chứ không lộ mã nguồn.']),
        mcq('q31', 2, 'Log', 'Nhóm bằng chứng nào chứng minh đúng kết luận ở câu trên?',
            ['`AND 1=2` trả 1830 byte so với 5213; `SLEEP(5)` có %D ≈ 5 s; UNION lấy users trả 48 KB',
             '`../../etc/passwd` trả 200 OK; `php://filter` cũng trả 200 OK; cùng IP với sqlmap trước đó',
             "Nhiều mã 500 cho `id=1'` chứng tỏ server đã thực thi câu lệnh SQL của attacker",
             '`/.git/HEAD` và `/.env` trả 403 chứng tỏ file tồn tại và đã bị tải về thành công'],
            0, 'Phân tích log web phải kết hợp **mã trạng thái + kích thước phản hồi + thời gian xử lý (`%D`)**: độ dài thay đổi giữa `1=1` (5213 B) và `1=2` (1830 B) chứng minh boolean SQLi; `%D ≈ 5 s` chứng minh `SLEEP(5)`; và response 48 KB là dữ liệu dump bảng `users` lúc ≈ <<L_UNION_TS>>.',
            why=['',
                 'Cả hai request đều trả 200 OK nhưng kích thước vẫn y hệt trang mặc định (5.102 B) — dấu hiệu rõ ràng là LFI đã **thất bại**.',
                 'Mã 500 khi gặp `id=1\'` chỉ cho thấy ứng dụng văng lỗi cú pháp SQL (dấu hiệu nghi ngờ có lỗ hổng), chưa đủ bằng chứng cho thấy dữ liệu đã bị trích xuất thành công.',
                 'Mã **403 Forbidden** nghĩa là máy chủ từ chối cấp quyền truy cập, tệp hoàn toàn chưa bị tải về.']),
        inp('q32', 1, 'Log', 'Sau khi lấy được mật khẩu admin, attacker đăng nhập trang quản trị và **xuất dữ liệu khách hàng** qua endpoint nào? (chỉ path)', contains('/admin/export.php'), '/admin/export.php',
            'Cùng IP nhưng UA đổi sang Firefox: `POST /admin/login.php` 302 → `/admin/export.php?table=customers&format=csv` **200 / 2.381.904 byte** – request 200 OK bất thường nhất trong log.', '/path'),
        inp('q33', 1, 'Log', 'Đối chiếu `auth.log`: tài khoản SSH nào bị chiếm? (gợi ý: password reuse từ DB)', exact('deploy'), 'deploy',
            '`grep "Accepted" auth.log` → `Accepted password for deploy from <<L_ATK>>` lúc <<L_SSH_ACC>> – cùng IP với web attack, ~5 phút sau khi dump bảng users.', 'username'),
        inp('q34', 1, 'Log', 'Attacker leo thang đặc quyền bằng **binary** nào (sudo + GTFOBins)?', exact('find', '/usr/bin/find'), 'find',
            '`grep COMMAND auth.log` → `sudo -l` (COMMAND=list) rồi `/usr/bin/find … -exec /bin/sh -p \\; -quit` lúc <<L_PRIVESC>>. Nguyên nhân: sudoers cho `deploy` chạy `find` với quyền root.', 'binary'),
        inp('q35', 1, 'Log', 'Tài khoản **backdoor** được tạo tên là gì?', exact('sysupdate'), 'sysupdate',
            '`grep -E "useradd|usermod|passwd" auth.log` → tạo lúc <<L_USERADD>>, đăng nhập lại từ <<L_ATK>> lúc <<L_BACKDOOR_LOGIN>>.', 'username'),
        mcq('q36', 1, 'Log', 'Điều gì khiến tài khoản backdoor trên đặc biệt nguy hiểm?',
            ['UID=0, toàn quyền root dưới tên khác',
             'Shell là /bin/bash, đăng nhập tương tác được',
             'GID=1005 trùng group hệ thống',
             'Được tạo từ /dev/pts/1, không ghi vào wtmp'],
            0, 'Tài khoản `sysupdate` được gán **UID=0** (ngang hàng với `root` trong kernel Linux), cho phép toàn quyền hệ thống nhưng ẩn dưới một tên tài khoản khác để tránh bị chú ý. Săn kiểm tra bằng `awk -F: \'$3==0\' /etc/passwd`.',
            why=['',
                 'Shell `/bin/bash` là shell đăng nhập tương tác tiêu chuẩn của hầu hết người dùng Linux thông thường, tự nó không tạo ra đặc quyền quản trị.',
                 'GID 1005 chỉ là nhóm người dùng thông thường, không phải nhóm đặc quyền (`sudo`/`wheel` hay GID 0).',
                 'Phiên đăng nhập của `sysupdate` vẫn được hệ thống ghi nhận bình thường trong `auth.log` và `wtmp`, `/dev/pts/1` chỉ là pseudo-terminal nơi kẻ tấn công gõ lệnh tạo user.']),
        short('q37', 3, 'Log', 'Viết **báo cáo sự cố ngắn**: dựng timeline chuỗi tấn công (từ trinh sát đến duy trì truy cập), đánh giá tác động và đề xuất khắc phục.',
              [('Timeline đúng thứ tự: gobuster → sqlmap (boolean/time/UNION) → LFI thất bại → login admin & export → SSH deploy → sudo find → useradd UID 0 → login backdoor', 1.5),
               ('Tác động: lộ bảng users + toàn bộ dữ liệu khách hàng; máy chủ bị root; cần coi là compromised', 0.5),
               ('Khắc phục: prepared statement; đổi toàn bộ mật khẩu, tắt SSH password/giới hạn IP; gỡ quyền sudo find; xóa sysupdate & rà persistence; cô lập/rebuild; WAF/rate-limit; thông báo theo quy định', 1)],
              """### Đáp án mẫu
**Kết luận:** IP **<<L_ATK>>** khai thác **SQLi** tại `/product.php?id`, lấy credential, xuất dữ liệu khách hàng, rồi dùng lại mật khẩu để SSH, leo thang **root** và tạo backdoor **UID 0**.

**Timeline (08/12/2026, +0700):**
- <<L_GOB_START>>–<<L_GOB_END>> – `gobuster/3.6` dò thư mục (≈100 request, chủ yếu 404).
- 09:18 – `sqlmap` thử `id`: boolean (5213 vs 1830 byte), time-based (`SLEEP(5)` → %D ≈ 5.0 s), UNION 4 cột → dump `users` lúc ≈ <<L_UNION_TS>> (48 KB).
- 09:23 – thử LFI `index.php?page=` → **thất bại** (luôn 5102 byte).
- 09:26 – đổi UA sang Firefox, đăng nhập `/admin/login.php`, gọi `/admin/export.php?table=customers` (**2,38 MB**).
- <<L_SSH_ACC>> – `Accepted password for deploy` (mật khẩu dùng lại từ DB).
- <<L_PRIVESC>> – `sudo find … -exec /bin/sh -p` → root.
- <<L_USERADD>> – `useradd` **sysupdate UID=0**; <<L_BACKDOOR_LOGIN>> đăng nhập lại bằng backdoor.

**Tác động:** lộ thông tin khách hàng & hash mật khẩu; máy chủ bị chiếm hoàn toàn.

**Khắc phục:** cô lập máy, thu thập bằng chứng, rebuild từ image sạch; vá SQLi bằng prepared statement; reset mật khẩu mọi tài khoản (web + OS), băm Argon2id; SSH chỉ dùng key + giới hạn nguồn; bỏ `find` khỏi sudoers (nguyên tắc least privilege); xóa `sysupdate`, rà cron/systemd/authorized_keys; WAF + rate-limit; chặn IP; cảnh báo SIEM cho UA công cụ quét, response size bất thường, `useradd` UID 0; thông báo sự cố theo quy định (Nghị định 13/2023 về dữ liệu cá nhân)."""),
    ]

    p3 = [
        section('s31', 'A. Đọc mã nguồn chứa lỗ hổng (15 điểm)',
                'Với mỗi đoạn code: **(1)** bấm chọn các dòng gây lỗi (chấm tự động, 1 điểm), **(2)** viết payload khai thác minh họa, **(3)** viết lại đoạn code đã vá triệt để.'),
        codebug('q38', 5, 'AppSec', 'Đoạn A – API tra cứu đơn hàng (Python/Flask)', 'python', '''
from flask import Flask, request, jsonify
import sqlite3

app = Flask(__name__)

def get_db():
    return sqlite3.connect("shop.db")

@app.route("/api/orders")
def orders():
    user = request.args.get("user", "")
    status = request.args.get("status", "paid")
    db = get_db()
    sql = "SELECT id, total, created_at FROM orders " \\
          "WHERE username = '" + user + "' AND status = '" + status + "'"
    rows = db.execute(sql).fetchall()
    return jsonify([dict(id=r[0], total=r[1], at=r[2]) for r in rows])
''', [15], [14, 15, 16], 'Chỉ ra dòng gây lỗi, payload và bản vá.',
                [('Payload đúng (vd. `user=\' OR \'1\'=\'1\' --` hoặc UNION lấy bảng khác) và giải thích vì sao chạy', 2),
                 ('Bản vá dùng truy vấn tham số hóa (placeholder `?`), không tự escape; nêu thêm: lấy user từ session thay vì tham số (tránh IDOR), least-privilege DB', 2)],
                """**Root cause:** dòng 14–15 nối chuỗi input người dùng vào câu SQL, dòng 16 thực thi → **SQL Injection**.

**Payload:**
```
GET /api/orders?user=' OR '1'='1' --&status=x            → trả đơn hàng của MỌI user
GET /api/orders?user=' UNION SELECT name, sql, 1 FROM sqlite_master --   → lộ schema
```
**Bản vá:**
```python
@app.route("/api/orders")
@login_required
def orders():
    status = request.args.get("status", "paid")
    if status not in {"paid", "pending", "cancelled"}:
        abort(400)
    rows = get_db().execute(
        "SELECT id, total, created_at FROM orders WHERE username = ? AND status = ?",
        (current_user.username, status),   # user lấy từ session, không tin tham số
    ).fetchall()
    return jsonify([dict(id=r[0], total=r[1], at=r[2]) for r in rows])
```
Lưu ý: tham số `user` còn là lỗi **IDOR** – kể cả khi đã tham số hóa, ai cũng xem được đơn của người khác."""),
        codebug('q39', 5, 'AppSec', 'Đoạn B – Tải hóa đơn theo tên file (PHP)', 'php', '''
<?php
// download.php - tải hóa đơn của khách hàng
$base = "/var/www/shopx/invoices/";
$name = $_GET['file'] ?? '';

if (strpos($name, '../') !== false) {
    $name = str_replace('../', '', $name);   // "lọc" path traversal
}

$path = $base . $name;
if (!file_exists($path)) {
    http_response_code(404);
    exit('Not found');
}
header('Content-Type: application/octet-stream');
header('Content-Disposition: attachment; filename="' . basename($path) . '"');
readfile($path);
''', [7, 10], [6, 7, 10, 17], 'Chỉ ra dòng gây lỗi, payload vượt bộ lọc và bản vá.',
                [('Payload vượt bộ lọc không đệ quy: `?file=....//....//....//etc/passwd` (sau khi xóa `../` còn lại `../../../`), giải thích', 2),
                 ('Bản vá: realpath() + kiểm tra prefix thư mục gốc, hoặc map ID → file trong DB + kiểm tra quyền sở hữu hóa đơn; không dùng blacklist', 2)],
                """**Root cause:** dòng 7 lọc bằng `str_replace` **một lượt** (blacklist), dòng 10 ghép thẳng vào đường dẫn, dòng 17 đọc file → **Path Traversal**. Ngoài ra không kiểm tra hóa đơn có thuộc user hiện tại hay không (IDOR).

**Payload:** `GET /download.php?file=....//....//....//etc/passwd` → sau `str_replace` thành `../../../etc/passwd`.

**Bản vá:**
```php
<?php
$base = realpath('/var/www/shopx/invoices');
$id   = filter_input(INPUT_GET, 'id', FILTER_VALIDATE_INT);
$inv  = $db->prepare('SELECT filename FROM invoices WHERE id = ? AND user_id = ?');
$inv->execute([$id, $_SESSION['uid']]);
$row  = $inv->fetch() ?: exit(http_response_code(404));

$path = realpath($base . DIRECTORY_SEPARATOR . basename($row['filename']));
if ($path === false || strncmp($path, $base . DIRECTORY_SEPARATOR, strlen($base) + 1) !== 0) {
    http_response_code(403); exit;
}
header('Content-Type: application/pdf');
header('Content-Disposition: attachment; filename="invoice-' . $id . '.pdf"');
readfile($path);
```
Thêm: `open_basedir`, chạy PHP-FPM với user ít quyền."""),
        codebug('q40', 5, 'AppSec', 'Đoạn C – Xem hóa đơn qua JWT (Node.js/Express)', 'javascript', '''
const express = require('express');
const jwt = require('jsonwebtoken');
const app = express();

function auth(req, res, next) {
  const token = (req.headers.authorization || '').replace('Bearer ', '');
  const payload = jwt.decode(token);          // lấy thông tin user từ token
  if (!payload) return res.status(401).json({ error: 'no token' });
  req.user = payload;
  next();
}

app.get('/api/invoices/:id', auth, async (req, res) => {
  const inv = await db.invoices.findById(req.params.id);
  if (!inv) return res.status(404).end();
  if (req.user.role === 'admin' || req.query.owner === req.user.sub) {
    return res.json(inv);
  }
  res.status(403).json({ error: 'forbidden' });
});
''', [7, 16], [7, 9, 16], 'Chỉ ra **các** dòng gây lỗi (có 2 lỗi độc lập), payload và bản vá.',
                [('Payload: JWT tự ký/`alg:none` với `role:admin`, HOẶC token hợp lệ + `?owner=<sub của mình>` để đọc hóa đơn người khác; nêu cả hai', 2),
                 ('Bản vá: `jwt.verify` với secret/public key, cố định `algorithms`, kiểm `iss/aud/exp`; kiểm tra `inv.ownerId === req.user.sub` phía server; role lấy từ DB/claim đã xác thực', 2)],
                """**Root cause:**
- Dòng 7: `jwt.decode()` **không kiểm tra chữ ký** → ai cũng tự tạo token với claim tùy ý (Broken Authentication).
- Dòng 16: quyền sở hữu so với `req.query.owner` – **tham số do client gửi** – thay vì chủ thực sự của hóa đơn → **IDOR / Broken Access Control**.

**Payload:**
```
# 1) Token giả, không cần chữ ký:
Authorization: Bearer """ + FORGED_JWT + """
GET /api/invoices/1
# 2) Token hợp lệ của chính mình (sub=u1024) + vét ID:
GET /api/invoices/1..5000?owner=u1024
```
**Bản vá:**
```javascript
const PUBLIC_KEY = fs.readFileSync('jwt_pub.pem');
function auth(req, res, next) {
  const m = /^Bearer (.+)$/.exec(req.headers.authorization || '');
  if (!m) return res.status(401).end();
  try {
    req.user = jwt.verify(m[1], PUBLIC_KEY, {
      algorithms: ['RS256'], issuer: 'https://auth.shopx.vn', audience: 'shopx-api',
    });
    next();
  } catch { return res.status(401).end(); }
}
app.get('/api/invoices/:id', auth, async (req, res) => {
  const inv = await db.invoices.findById(req.params.id);
  const isAdmin = await rbac.hasRole(req.user.sub, 'admin');      // tra từ server
  if (!inv || (!isAdmin && inv.ownerId !== req.user.sub)) {
    return res.status(404).end();                                   // không lộ ID tồn tại
  }
  res.json(inv);
});
```"""),
        section('s32', 'B. Thiết kế phòng thủ theo chiều sâu (10 điểm)'),
        short('q41', 10, 'Defense', 'API `POST /api/login` và `GET /api/users/{id}` của ShopX đang bị **credential stuffing** (hàng nghìn cặp email/mật khẩu lộ từ nơi khác, xoay vòng IP) và **vét cạn ID** (IDOR, ID tăng dần). Đề xuất giải pháp bảo vệ ở **3 lớp**: Network/WAF, Application Logic, Monitoring/Alerting.',
              [('Network/WAF: rate-limit theo IP **và** theo account/ASN/fingerprint; bot management/JS challenge; IP reputation, chặn datacenter/Tor nếu phù hợp', 3),
               ('App – đăng nhập: MFA/step-up; kiểm tra mật khẩu lộ (HIBP k-anonymity); progressive delay/lockout mềm theo tài khoản; CAPTCHA thích ứng; thông báo lỗi chung chung; device binding', 2),
               ('App – IDOR: kiểm tra quyền sở hữu từng object (object-level authorization) phía server; trả 404 đồng nhất; ID không đoán được (UUIDv4) chỉ là lớp phụ; rate-limit theo token', 2),
               ('Monitoring: log đủ trường (user, IP, UA, kết quả); cảnh báo tỷ lệ login fail, nhiều username/IP, 1 user/nhiều IP, chuỗi 403/404 trên /api/users/{id} tuần tự; SIEM correlation + playbook (khóa phiên, buộc đổi mật khẩu)', 3)],
              """### Đáp án mẫu
**1. Network / WAF (chặn sớm, rẻ):**
- Rate-limit nhiều chiều: theo IP, theo **username**, theo ASN/fingerprint TLS (JA4) – vì credential stuffing xoay IP nên giới hạn chỉ theo IP là không đủ.
- Bot management: JS challenge/Turnstile, chặn headless; IP reputation (proxy dân cư, Tor, datacenter); geo-fencing nếu dịch vụ chỉ phục vụ VN.
- Rule WAF cho `/api/users/\\d+` khi một token gọi > X ID khác nhau/phút.

**2. Application logic (sửa gốc):**
- **Đăng nhập:** MFA (TOTP/WebAuthn) hoặc step-up khi rủi ro cao; kiểm tra mật khẩu nằm trong danh sách lộ (HIBP k-anonymity); progressive delay + lockout mềm theo tài khoản; CAPTCHA thích ứng sau N lần fail; thông báo lỗi chung ("Sai thông tin đăng nhập") và thời gian phản hồi đồng nhất để chống user enumeration.
- **IDOR:** mọi truy vấn object phải kiểm tra `object.owner_id == session.user_id` (hoặc policy RBAC/ABAC) **ở server**; không tin ID/role từ client; trả **404** đồng nhất; dùng UUIDv4 làm định danh công khai (giảm đoán, *không thay thế* kiểm tra quyền).
- Token ngắn hạn, refresh rotation, thu hồi phiên khi đổi mật khẩu.

**3. Monitoring / Alerting:**
- Log có cấu trúc: thời gian, user, IP, UA, ASN, kết quả, lý do fail, object ID.
- Cảnh báo: tỷ lệ login fail vượt baseline; 1 IP thử > N username; 1 username từ > N IP/quốc gia; login thành công ngay sau chuỗi fail; một token truy cập ID tuần tự hoặc nhiều 403/404 trên `/api/users/{id}`.
- SIEM correlation + SOAR playbook: chặn IP/ASN tạm thời, buộc reset mật khẩu, revoke session, thông báo người dùng; dashboard theo dõi; review sau sự cố.""", template=False),
    ]

    p4 = [
        section('s41', 'Lập trình xử lý dữ liệu & Tự động hóa (20 điểm)', 'Dữ liệu: access log Apache ngày 08/12/2026, 10:00–10:40 (+0700).', ['part4']),
        script('q42', 20, 'Scripting', SCRIPT_RULES.replace('<<FILE>>', 'part4_access.log').replace(
            '<<EXTRA>>', 'Định dạng giống Phần 2: `IP - - [dd/Mon/YYYY:HH:MM:SS +0700] "METHOD PATH HTTP/1.1" STATUS SIZE "REF" "UA" MICROSEC`.'),
            SCRIPT_RUBRIC,
            """### Lời giải tham khảo (Python 3, chỉ dùng thư viện chuẩn)
```python
""" + _read('solve01_access_log.py') + """```
### Kết quả kỳ vọng trên dữ liệu đề
- IP bị gắn cờ: **<<S_FLAGGED>>**; dòng hỏng: **<<S_MALFORMED>>** / <<S_TOTAL>>.
- Bẫy 1: `192.0.2.77` có 26 lỗi liên tục nhưng **vắt qua ranh giới phút** (12 + 14) → đếm theo từng phút cố định sẽ **bỏ sót**.
- Bẫy 2: `192.0.2.88` có **đúng 20** lỗi trong 60 s → **không** bị gắn cờ (điều kiện là > N).
- Bẫy 3: `100.64.7.9` quét chậm ~18 lỗi/phút → dưới ngưỡng (nên nêu ý tưởng cảnh báo bổ sung theo tổng lỗi/giờ).
### Thử với file lớn
```bash
for i in $(seq 1 400); do cat part4_access.log; done > big.log      # ~100+ MB
/usr/bin/time -l python3 solve.py big.log -o report.json            # macOS: xem "maximum resident set size"
```""", 'part4'),
    ]

    return {
        'id': 'vcs01', 'title': 'Đề 01 – ShopX bị xâm nhập (SYN scan · SQLi · DNS tunnel base32)',
        'short': 'Đề 01', 'durationMin': 120,
        'intro': 'Bối cảnh: hệ thống thương mại điện tử **ShopX** nghi bị xâm nhập. Bạn là chuyên viên SOC/Pentest được giao điều tra và đánh giá.\n\n' + COMMON_RULES,
        'parts': [
            {'id': 'p1', 'title': 'Phần 1 – Nền tảng Mạng, Hệ điều hành & Mật mã', 'points': 25, 'suggestMin': 25, 'goal': PART_GOALS['p1'], 'items': p1},
            {'id': 'p2', 'title': 'Phần 2 – Phân tích lưu lượng mạng & Điều tra log', 'points': 30, 'suggestMin': 35, 'goal': PART_GOALS['p2'], 'items': p2},
            {'id': 'p3', 'title': 'Phần 3 – Lỗ hổng ứng dụng & Code review', 'points': 25, 'suggestMin': 35, 'goal': PART_GOALS['p3'], 'items': p3},
            {'id': 'p4', 'title': 'Phần 4 – Scripting & Tự động hóa', 'points': 20, 'suggestMin': 25, 'goal': PART_GOALS['p4'], 'items': p4},
        ],
    }


# ======================================================================
# ĐỀ 02
# ======================================================================
def exam02():
    p1 = [
        section('s11', 'A. TCP/IP & Giao thức (8 điểm)'),
        inp('q1', 1, 'TCP/IP', 'Client gửi `SYN` với **Seq=1000**. Server trả `SYN/ACK` với **Seq=5000**. Gói `ACK` thứ ba của client có **Seq** và **Ack** bằng bao nhiêu? (ghi theo thứ tự `Seq, Ack`)',
            regex(r'^\D*1001\D+5001\D*$'), 'Seq=1001, Ack=5001',
            'SYN và FIN đều "tiêu tốn" 1 số thứ tự dù không mang dữ liệu: client Seq = ISN_c + 1 = 1001; Ack = ISN_s + 1 = 5001 (byte tiếp theo mong đợi từ server).', 'Seq, Ack'),
        mcq('q2', 1, 'TCP/IP', 'Ý nghĩa của cờ **PSH** trong TCP?',
            ['Yêu cầu bên nhận đẩy ngay dữ liệu lên ứng dụng',
             'Yêu cầu router ưu tiên chuyển tiếp segment này',
             'Đánh dấu dữ liệu khẩn cần xử lý trước',
             'Báo đây là segment cuối trước khi gửi FIN'],
            0, 'Cờ **PSH (Push)** yêu cầu TCP stack ở bên nhận chuyển ngay dữ liệu đang có trong buffer lên cho ứng dụng đọc mà không chờ gom đầy bộ đệm (thường đi kèm ACK ở các segment chứa dữ liệu tương tác như `[PSH, ACK]`).',
            why=['',
                 'Router hoạt động ở tầng 3 nên không đọc cờ TCP để xếp hàng ưu tiên; việc ưu tiên gói tin do trường **DSCP/QoS** trong IP header đảm nhiệm.',
                 'Đánh dấu dữ liệu khẩn cấp để xử lý ưu tiên là chức năng của cờ **URG** kết hợp trường Urgent Pointer, không phải PSH.',
                 'Cờ PSH không liên quan đến quá trình ngắt kết nối TCP; việc báo kết thúc luồng dữ liệu dùng cờ **FIN**.']),
        mcq('q3', 1, 'NAT/Proxy', '200 máy nội bộ `192.168.10.0/24` truy cập Internet qua **một** IP public `203.0.113.5`; router phân biệt các phiên bằng **cổng nguồn**. Đây là?',
            ['PAT',
             'DNAT',
             'NAT tĩnh 1-1',
             'Forward proxy'],
            0, '**PAT (Port Address Translation / NAT Overload)** là cơ chế SNAT nhiều-ra-một: hàng trăm máy nội bộ dùng chung 1 IP public và router ánh xạ mỗi phiên bằng một cổng nguồn khác nhau. Để truy vết máy nội bộ từ log web bên ngoài, cần đối chiếu log NAT theo **thời gian + cổng nguồn**.',
            why=['',
                 '**DNAT** sửa địa chỉ/cổng **đích** cho lưu lượng đi từ ngoài vào máy chủ nội bộ, không dùng để chia sẻ một IP public cho nhiều máy đi ra Internet.',
                 '**NAT tĩnh 1-1** ánh xạ cố định 1 IP nội bộ ↔ 1 IP public nên 200 máy sẽ cần tới 200 IP public, không phân biệt phiên bằng cổng nguồn.',
                 '**Forward proxy** hoạt động ở tầng ứng dụng, kết thúc kết nối của client rồi mở kết nối mới; còn PAT chỉ viết lại IP/cổng ở tầng 3–4 trên cùng một luồng.']),
        mcq('q4', 1, 'NAT/Proxy', 'Công ty bắt nhân viên đi web qua Squid để lọc URL, cache và ghi log; website bên ngoài chỉ thấy IP của Squid. Đây là gì?',
            ['Forward proxy',
             'Reverse proxy',
             'DNAT',
             'Transparent bridge'],
            0, '**Forward proxy** (như Squid) đứng ở phía client, đại diện cho các máy nhân viên gửi yêu cầu ra Internet nhằm kiểm soát truy cập (lọc URL), lưu cache và ghi log (có thể làm SSL inspection nếu cài CA nội bộ).',
            why=['',
                 '**Reverse proxy** (như Nginx, Cloudflare) đứng ở phía trước **máy chủ web (server)** để ẩn backend, cân bằng tải và WAF, không phải đứng phía client đi ra ngoài.',
                 '**DNAT** chỉ chuyển tiếp địa chỉ IP/cổng ở tầng mạng–giao vận, không đọc hiểu HTTP để lọc URL hay lưu cache nội dung web.',
                 '**Transparent bridge** hoạt động ở tầng 2 (chuyển tiếp frame theo MAC) nên không thay đổi địa chỉ IP nguồn; nếu có lọc URL thì thực chất là *transparent proxy*.']),
        short('q5', 4, 'NAT/Proxy', 'So sánh cơ chế hoạt động của **NAT (SNAT/DNAT/PAT)** và **Proxy (Forward/Reverse)**: tầng hoạt động, cách xử lý kết nối, khả năng kiểm soát nội dung, ảnh hưởng tới việc truy vết IP nguồn trong log.',
              [('NAT: tầng 3/4, viết lại IP/port trên cùng luồng, giữ bảng conntrack; phân biệt đúng SNAT/DNAT/PAT kèm ví dụ', 1.5),
               ('Proxy: tầng 7, terminate kết nối và mở kết nối mới; forward (đại diện client) vs reverse (đại diện server) kèm ví dụ', 1.5),
               ('Truy vết: sau NAT cần log NAT (thời gian+port); sau reverse proxy cần X-Forwarded-For/PROXY protocol và chỉ tin từ proxy tin cậy', 1)],
              """### Đáp án mẫu
| | NAT | Proxy |
|---|---|---|
| Tầng | 3/4 | 7 (HTTP, SOCKS…) |
| Kết nối | Một luồng, chỉ sửa header (conntrack) | Hai kết nối riêng: client↔proxy, proxy↔server |
| Nội dung | Không thấy/không sửa payload | Đọc/sửa được: lọc URL, cache, WAF, chèn header, TLS termination |

- **SNAT**: đổi IP nguồn khi đi ra (VD 10.0.0.5 → 203.0.113.5). **PAT**: SNAT many-to-one, phân biệt bằng port. **DNAT**: đổi IP/port đích khi đi vào (port forwarding 203.0.113.5:443 → 10.0.0.20:8443).
- **Forward proxy** (Squid, proxy công ty): đại diện client, kiểm soát truy cập ra Internet. **Reverse proxy** (Nginx, HAProxy, CDN): đại diện server, ẩn backend, cân bằng tải, WAF.
- **Truy vết:** web log sau PAT chỉ thấy IP public → đối chiếu **log NAT theo thời gian + port nguồn**. Backend sau reverse proxy thấy IP proxy → dùng `X-Forwarded-For`/`X-Real-IP`/PROXY protocol, nhưng **chỉ tin** header từ proxy tin cậy (`set_real_ip_from`), nếu không attacker giả mạo được IP."""),

        section('s12', 'B. Linux & Windows Internals (10 điểm)'),
        inp('q6', 1, 'Linux', 'Viết lệnh tìm **tất cả file có bit SUID** trên toàn hệ thống (ẩn lỗi permission denied).',
            regex(r'find\s+/\S*\s.*-perm\s+(-4000|/4000|-u=s|/u=s|-u\+s|-04000)'), 'find / -perm -4000 -type f 2>/dev/null',
            'Biến thể: `-perm -u=s`. Tìm cả SGID: `find / -perm /6000 -type f`. So với danh sách chuẩn của distro; SUID lạ (vd. `/usr/bin/find`, `vim`, `python3`, bash copy trong /tmp) là đường leo thang.', 'find ...'),
        mcq('q7', 1, 'Linux', '`/srv/share` có quyền `drwxrwxrwt`. User **B** cố xóa file `report.txt` do user **A** tạo (quyền `-rw-rw-rw-`). Kết quả?',
            ['Bị từ chối – chỉ chủ file/thư mục hoặc root xóa được',
             'Xóa được – file mode 666 cho phép other ghi',
             'Xóa được – thư mục mode 777 cho phép other xóa',
             'Bị từ chối – B thiếu quyền x trên file report.txt'],
            0, 'Thao tác xóa file phụ thuộc quyền ghi trên **thư mục chứa** (`/srv/share`), nhưng bit **Sticky (`t`)** trên `drwxrwxrwt` đặt thêm ràng buộc: chỉ chủ sở hữu file (`A`), chủ thư mục hoặc `root` mới được xóa/đổi tên. Tuy nhiên `B` vẫn có thể ghi đè nội dung bên trong file vì file có mode `666`.',
            why=['',
                 'Quyền `666` của file cho phép `B` đọc và ghi sửa **nội dung** bên trong tệp, nhưng quyền xóa/gỡ tên tệp khỏi thư mục lại do quyền thư mục và **sticky bit** quyết định.',
                 'Mode `777` bình thường đúng là cho phép mọi người xóa, nhưng ở đây có thêm bit **sticky (`t`)** nên đã chặn việc user khác xóa file không phải của mình.',
                 'Quyền `x` trên tệp thông thường chỉ dùng để thực thi chương trình, hoàn toàn không liên quan đến quyền xóa tệp.']),
        mcq('q8', 1, 'Linux', 'Phát biểu nào **đúng** về hard link và soft link?',
            ['Hard link không trỏ tới thư mục, không vượt filesystem; symlink làm được',
             'Symlink không trỏ tới thư mục, không vượt filesystem; hard link làm được',
             'Hard link có inode riêng và lưu đường dẫn; symlink dùng chung inode với file gốc',
             'Hard link và symlink đều vượt được filesystem, nhưng chỉ hard link trỏ được thư mục'],
            0, '**Hard link** trỏ trực tiếp tới cùng số **inode** trong bảng inode của một phân vùng, nên không thể vượt sang filesystem khác và hệ điều hành cấm trỏ vào thư mục (tránh vòng lặp). **Symlink (soft link)** có inode riêng chứa chuỗi đường dẫn, nên trỏ được tới thư mục và vượt mọi filesystem.',
            why=['',
                 'Đảo ngược hai khái niệm: chính **Symlink** mới trỏ được tới thư mục và vượt phân vùng khác, còn **Hard link** bị giới hạn trong cùng filesystem và chỉ trỏ vào tệp.',
                 'Đảo ngược cấu trúc lưu trữ: **Hard link** dùng chung inode với tệp gốc, còn **Symlink** có inode riêng chứa chuỗi đường dẫn.',
                 'Hard link không thể trỏ sang filesystem khác (vì mỗi filesystem có bảng inode độc lập) và cũng không thể tạo cho thư mục thông thường.']),
        mcq('q9', 1, 'Linux', 'Tiến trình tên `[kworker/0:2]` chiếm **390% CPU**; `ls -l /proc/4127/exe` → `/tmp/.X11-unix/.x (deleted)`, user `www-data`. Kết luận?',
            ['Malware giả danh kernel thread',
             'Kernel thread bình thường đang xử lý I/O',
             'Kernel thread bị kẹt do driver lỗi',
             'Tiến trình hợp lệ của X11 bị đổi tên'],
            0, 'Kernel thread thật luôn có PPID = 2 (`kthreadd`), chạy dưới quyền `root` và `/proc/<pid>/exe` trống (không trỏ tới file nhị phân nào). Việc chạy dưới user `www-data`, trỏ tới tệp ẩn bị xóa trong `/tmp/.X11-unix/` và ngốn 390% CPU là dấu hiệu rõ ràng của **malware (thường là cryptominer) giả mạo tên kernel thread**.',
            why=['',
                 'Kernel thread thật không bao giờ có tệp thực thi nằm trong `/tmp` hay chạy dưới tài khoản dịch vụ web `www-data`.',
                 'Driver kernel bị kẹt không tạo tiến trình thuộc user `www-data` với tệp thực thi nằm ở `/tmp/.X11-unix/.x (deleted)`.',
                 'Dịch vụ đồ họa X11 không chạy dưới user `www-data` và cũng không ngụy trang tên `[kworker/0:2]` hay xóa file nhị phân đang chạy.']),
        mcq('q10', 1, 'Windows/AD', 'Event **4624** với **Logon Type 10** cho biết điều gì?',
            ['Đăng nhập thành công qua RDP',
             'Đăng nhập thành công qua mạng SMB',
             'Dịch vụ khởi động bằng tài khoản riêng',
             'Mở khóa màn hình máy trạm'],
            0, 'Trong Windows Security Log, Event **4624** là đăng nhập thành công và **Logon Type 10 (RemoteInteractive)** đánh dấu phiên đăng nhập từ xa qua giao thức **RDP (Remote Desktop Protocol)**.',
            why=['',
                 'Đăng nhập qua mạng chia sẻ tệp **SMB/RPC** (hoặc xác thực mạng không tương tác) được ghi nhận là **Logon Type 3 (Network)**.',
                 'Khởi chạy một Windows Service bằng tài khoản riêng được ghi nhận là **Logon Type 5 (Service)**.',
                 'Thao tác mở khóa màn hình (*Unlock*) trên máy trạm đang khóa được ghi nhận là **Logon Type 7 (Unlock)**.']),
        mcq('q11', 1, 'Windows/AD', 'File **SAM** chứa gì và nằm ở đâu?',
            ['NTLM hash tài khoản local, trong hive HKLM\\SAM',
             'NTLM hash mọi tài khoản domain, trong HKLM\\SAM',
             'Mật khẩu rõ của tài khoản local, trong HKLM\\SECURITY',
             'Kerberos TGT của user, trong bộ nhớ'],
            0, 'Hive registry `HKLM\\SAM` (tệp `C:\\Windows\\System32\\config\\SAM`) lưu **NTLM hash** của các tài khoản **local** trên máy, được mã hóa bằng BootKey từ hive `SYSTEM` nên khi dump thường phải lấy cả hai hive `SAM` và `SYSTEM`.',
            why=['',
                 'Hash mật khẩu của tất cả tài khoản **Active Directory domain** không nằm trong SAM của máy trạm mà được lưu tập trung trong tệp **`NTDS.dit`** trên Domain Controller.',
                 'SAM lưu giá trị **băm (hash)** chứ không lưu mật khẩu dạng rõ; còn `HKLM\\SECURITY` lưu LSA secrets và cached domain credentials.',
                 'Kerberos TGT (Ticket Granting Ticket) được lưu tạm trong bộ nhớ RAM của tiến trình **`lsass.exe`**, không lưu trong file SAM trên đĩa.']),
        mcq('q12', 1, 'Windows/AD', 'Attacker có được **hash NTLM của tài khoản krbtgt**. Họ có thể làm gì?',
            ['Golden Ticket',
             'Tạo Silver Ticket',
             'Đọc mật khẩu rõ của mọi user',
             'Không khai thác được'],
            0, 'Mọi **TGT (Ticket Granting Ticket)** trong Active Directory đều được KDC ký và mã hóa bằng khóa của tài khoản **`krbtgt`**. Do đó, chiếm được hash `krbtgt` cho phép tạo **Golden Ticket** giả mạo danh tính bất kỳ tài khoản quản trị nào trên toàn domain cho tới khi đổi mật khẩu `krbtgt` 2 lần liên tiếp.',
            why=['',
                 '**Silver Ticket** là vé dịch vụ (TGS) giả mạo được ký bằng hash của **tài khoản dịch vụ (service account)** có SPN cụ thể, không dùng hash `krbtgt`.',
                 'Hash NTLM là hàm băm một chiều (MD4) nên không thể giải mã ngược để đọc mật khẩu văn bản rõ của người dùng.',
                 'Dù tài khoản `krbtgt` mặc định bị vô hiệu hóa đăng nhập, khóa bí mật của nó vẫn được KDC sử dụng liên tục để ký mọi TGT trong domain nên cực kỳ nguy hiểm.']),
        short('q13', 3, 'Windows/AD', 'Trình bày luồng xác thực **Kerberos** trong AD (AS → TGT → TGS → dịch vụ) và vai trò của **LSASS**, đồng thời liệt kê các **Event ID** dùng để phát hiện: đăng nhập thành công/thất bại, tạo tài khoản, tạo service mới, Kerberoasting.',
              [('Luồng: AS-REQ (pre-auth) → AS-REP chứa TGT (key krbtgt) → TGS-REQ → TGS-REP service ticket (key service) → AP-REQ', 1),
               ('LSASS xử lý xác thực, cache credential/ticket trong RAM; rủi ro dump', 0.5),
               ('Event ID: 4624/4625, 4720, 4697/7045, 4768/4769 (0x17 RC4 → Kerberoasting), 4672', 1.5)],
              """### Đáp án mẫu
1. **AS-REQ**: client gửi tới KDC timestamp mã hóa bằng key từ mật khẩu user (pre-auth). → **AS-REP**: **TGT** (mã hóa bằng key **krbtgt**) + session key. *(Event 4768)*
2. **TGS-REQ**: client gửi TGT + SPN dịch vụ cần dùng. → **TGS-REP**: **service ticket** mã hóa bằng key của **tài khoản dịch vụ**. *(Event 4769)*
3. **AP-REQ**: client trình service ticket cho dịch vụ → dịch vụ giải mã bằng key của mình, đọc PAC (group) → cấp quyền. *(4624 Logon Type 3 trên server)*

**LSASS** thực hiện xác thực, giữ NTLM hash/Kerberos ticket trong bộ nhớ để SSO → mục tiêu dump credential (Mimikatz `sekurlsa::logonpasswords`).

**Event ID:** 4624 thành công · 4625 thất bại (Sub Status 0xC000006A sai mật khẩu, 0xC0000064 user không tồn tại) · 4672 đặc quyền · 4720 tạo user · 4728/4732 thêm vào group · 4697 / 7045 tạo service · 4768 TGT · 4769 TGS (Encryption 0x17 hàng loạt → **Kerberoasting**) · 4771 pre-auth fail · 1102 xóa log."""),

        section('s13', 'C. Mật mã ứng dụng (7 điểm)'),
        mcq('q14', 1, 'Crypto', 'Dev nói: "Mật khẩu trong DB đã được **mã hóa Base64** nên an toàn". Nhận xét đúng?',
            ['Sai – mật khẩu phải băm chậm có salt (Argon2id)',
             'Sai – nên thay bằng AES-256 và giữ khóa trong file cấu hình',
             'Đúng – Base64 không thể đảo ngược nếu không biết bảng mã',
             'Đúng – chuỗi Base64 dài hơn 16 ký tự thì brute-force không khả thi'],
            0, '**Base64 chỉ là encoding** (mã hóa biểu diễn dữ liệu không dùng khóa), bất kỳ ai cũng giải mã ngược về chuỗi gốc ngay lập tức. Mật khẩu chỉ cần xác minh chứ không cần khôi phục nguyên văn, nên bắt buộc dùng hàm băm chậm có salt như **Argon2id** hoặc **bcrypt**.',
            why=['',
                 'Dùng mã hóa đối xứng **AES-256** cho mật khẩu vẫn sai về thiết kế: nếu lộ file cấu hình hoặc khóa AES thì kẻ tấn công giải mã được toàn bộ mật khẩu của mọi user.',
                 'Bảng ký tự Base64 là chuẩn công khai (RFC 4648), không có khóa bí mật nào nên hoàn toàn có thể decode dễ dàng.',
                 'Độ dài chuỗi Base64 không tạo ra bất kỳ lớp bảo mật nào vì thuật toán giải mã là cố định và công khai.']),
        mcq('q15', 1, 'Crypto', 'Một dịch vụ dùng AES-GCM với **cùng key và cùng nonce** cho mọi tin nhắn. Hậu quả?',
            ['Lộ XOR bản rõ, giả mạo tag',
             'Không ảnh hưởng gì đến an toàn',
             'Chỉ làm giảm hiệu năng',
             'Chỉ lộ độ dài thông điệp'],
            0, 'AES-GCM dựa trên chế độ CTR: dùng lại `(key, nonce)` sẽ tạo ra **cùng một keystream**. Khi XOR hai bản mã, keystream tự triệt tiêu để lộ **XOR của hai bản rõ**, đồng thời cho phép kẻ tấn công khôi phục khóa xác thực GHASH (`H`) để giả mạo tag toàn vẹn.',
            why=['',
                 'Tag xác thực của GCM chỉ bảo vệ từng gói tin riêng lẻ chứ không ngăn được việc tái sử dụng nonce; lặp nonce phá vỡ hoàn toàn cả tính bảo mật lẫn toàn vẹn.',
                 'Sử dụng lại nonce là lỗ hổng mật mã nghiêm trọng (*nonce reuse attack*), không liên quan gì đến hiệu năng xử lý.',
                 'Bản thân chế độ CTR đã để lộ độ dài tương đương bản rõ từ đầu; hậu quả của lặp nonce là mất trắng bí mật nội dung và mất khả năng chống giả mạo tag.']),
        mcq('q16', 1, 'Crypto', 'Vì sao **bcrypt/Argon2** phù hợp để lưu mật khẩu hơn SHA-256?',
            ['Chủ đích chậm, có tham số cost, salt tích hợp',
             'Cho đầu ra dài hơn SHA-256',
             'Có thể giải mã khi người dùng quên mật khẩu',
             'SHA-256 đã bị phá collision từ 2017'],
            0, '**SHA-256** quá nhanh (GPU thử hàng tỷ hash mỗi giây). Ngược lại, **Argon2id** và **bcrypt** được thiết kế chủ đích **chậm và tốn bộ nhớ (memory-hard)** với tham số *cost* điều chỉnh được, kèm **salt ngẫu nhiên** chống bảng tra sẵn (rainbow table).',
            why=['',
                 'Kẻ tấn công brute-force dựa trên tập từ điển mật khẩu đầu vào chứ không vét cạn không gian đầu ra 256-bit, nên độ dài chuỗi hash không giúp chống crack mật khẩu.',
                 'Cả `bcrypt` và `Argon2` đều là hàm băm **một chiều** không thể giải mã; khi quên mật khẩu, hệ thống phải tạo luồng đặt lại (reset) mới.',
                 'Thuật toán bị phá collision năm 2017 là **SHA-1** (tấn công SHAttered), không phải SHA-256.']),
        short('q17', 4, 'Crypto', 'Phân biệt rõ **Encoding (Base64)**, **Hashing (SHA-256, bcrypt/Argon2)** và **Encryption (AES-GCM, RSA)**: mục đích, có khóa hay không, có đảo ngược được không, ví dụ dùng đúng/sai.',
              [('Encoding: biểu diễn dữ liệu, không khóa, đảo ngược tự do – không phải bảo mật', 1),
               ('Hashing: một chiều, cố định độ dài; SHA-256 cho toàn vẹn/HMAC; bcrypt/Argon2 cho mật khẩu (chậm + salt)', 1),
               ('Encryption: hai chiều có khóa; đối xứng AES-GCM (AEAD) vs bất đối xứng RSA (trao đổi khóa/chữ ký), mô hình hybrid, quản lý khóa', 1.5),
               ('Ví dụ thực tế đúng/sai (Basic Auth, JWT không mã hóa payload, lưu mật khẩu…)', 0.5)],
              """### Đáp án mẫu
| | Encoding | Hashing | Encryption |
|---|---|---|---|
| Mục đích | Biểu diễn/truyền dữ liệu | Dấu vân tay, toàn vẹn, lưu mật khẩu | Bảo mật nội dung |
| Khóa | Không | Không (HMAC có key) | Có |
| Đảo ngược | Có, ai cũng làm được | Không (chỉ đoán & so) | Có, nếu có khóa |
| Ví dụ | Base64, URL-encode, hex | SHA-256, HMAC-SHA256, bcrypt, Argon2id | AES-GCM, ChaCha20-Poly1305, RSA-OAEP |

- **Hashing:** SHA-256 dùng cho checksum, chữ ký, HMAC; **không** dùng trực tiếp cho mật khẩu (quá nhanh) → bcrypt/Argon2id có salt.
- **Encryption:** đối xứng (AES-GCM) nhanh, cần chia sẻ khóa; bất đối xứng (RSA, ECC) giải bài toán trao đổi khóa và chữ ký → **hybrid** (TLS). Bài toán khó nhất là **quản lý khóa** (KMS/HSM, rotation).
- **Sai lầm hay gặp:** coi Base64 là mã hóa (Basic Auth, "mã hóa" mật khẩu); tưởng **JWT** được mã hóa (JWS chỉ ký – payload đọc được bằng base64); dùng MD5 cho mật khẩu; dùng AES-ECB."""),
    ]

    p2 = [
        section('s21', 'A. Phân tích PCAP (15 điểm)',
                'Capture từ segment `172.16.5.0/24` (phòng Nhân sự) ngày **09/12/2026**, khoảng **02:20–02:32 (UTC)**. '
                'File server `172.16.5.10`, DNS resolver `172.16.5.1`. Thời gian trả lời theo **UTC**, định dạng `HH:MM:SS`.',
                ['pcap', 'pcap_summary']),
        inp('q18', 2, 'PCAP', 'IP nguồn thực hiện **quét cổng** là gì?', exact('<<P_ATK>>'), '<<P_ATK>>',
            '`tcp.flags.syn==1 && tcp.flags.ack==0` → <<P_SCAN_N>> SYN từ <<P_ATK>> tới <<P_SRV>> trong khoảng <<P_SCAN_START>>–<<P_SCAN_END>>.', 'x.x.x.x'),
        mcq('q19', 2, 'PCAP', 'Kỹ thuật quét là gì? Chọn đáp án có **lập luận đúng**.',
            ['Connect scan (-sT): cổng mở bắt tay đủ 3 bước rồi RST',
             'SYN scan (-sS): cổng mở trả SYN/ACK, máy quét gửi RST, không ACK',
             'Xmas scan (-sX): cổng đóng trả RST/ACK, cổng mở không phản hồi',
             'ACK scan (-sA): cổng không bị lọc trả RST'],
            0, 'Trong PCAP, filter `ip.src==<<P_ATK>> && tcp.flags==0x010` (gói chỉ bật cờ **ACK thuần**, `0x10 = 16`) chỉ xuất hiện ở các cổng mở để hoàn tất bắt tay 3 bước (`SYN → SYN/ACK → ACK`), ngay sau đó đóng bằng `[RST, ACK]`, đồng thời cổng nguồn thay đổi mỗi probe (gọi qua `connect()` của OS).',
            why=['',
                 '**SYN scan (`-sS`)** là quét nửa mở (*half-open*): ngay khi nhận `[SYN, ACK]`, máy quét gửi `RST` chứ **không** gửi gói ACK thuần (`0x010`) để hoàn tất bắt tay 3 bước.',
                 '**Xmas scan (`-sX`)** gửi các probe mang tổ hợp 3 cờ `FIN + PSH + URG`, trong khi capture cho thấy các probe ban đầu chỉ mang cờ `SYN`.',
                 '**ACK scan (`-sA`)** gửi probe chỉ mang cờ `ACK` để kiểm tra luật lọc gói của firewall, không bắt tay 3 bước với cổng mở.']),
        inp('q20', 2, 'PCAP', 'Liệt kê **các cổng mở** trên <<P_SRV>>.', tokset(['21', '22', '80', '445']), '<<P_OPEN>>',
            '`ip.src==<<P_SRV>> && tcp.flags.syn==1 && tcp.flags.ack==1` → sport của SYN/ACK. FTP (21) cleartext và SMB (445) lộ trên LAN là phát hiện cần báo cáo.', '21, 22, ...'),
        inp('q21', 1, 'PCAP', 'Attacker brute-force **FTP** tài khoản `ftpadmin`. Mật khẩu **đúng** là gì?', exact('<<P_FTP_PASS>>'), '<<P_FTP_PASS>>',
            '`ftp.request.command == "PASS"` + `ftp.response.code == 230`, hoặc *Follow TCP Stream* phiên cuối. FTP truyền **cleartext** nên mật khẩu lộ hoàn toàn. Tổng <<P_FTP_TRIES>> lần thử, bắt đầu <<P_BRUTE_START>>.', 'password'),
        inp('q22', 1, 'PCAP', 'Sau khi đăng nhập, attacker tải **file nào** về?', contains('hr_payroll_2026.sql.gz'), '<<P_FTP_FILE>>',
            '`ftp.request.command == "RETR"` → `RETR hr_payroll_2026.sql.gz` (~48 MB, 226 Transfer complete) trong phiên <<P_SUCC_START>>–<<P_SUCC_END>>.', 'tên file'),
        inp('q23', 2, 'PCAP', 'Máy `<<P_VICTIM>>` có dấu hiệu **DNS C2/tunneling**. Tên miền gốc là gì?', contains('update-checker.io'), '<<P_TUN_DOMAIN>>',
            '`dns.qry.name.len > 50` → label 40 ký tự `[0-9a-f]` (hex), label thứ hai là số thứ tự hex, cùng domain gốc, chu kỳ đều.', 'domain'),
        inp('q24', 3, 'PCAP', 'Ghép & giải mã payload. Chuỗi cờ `VCS{...}` là gì?', contains('vcs{hex_dns_c2_beacon_0912}'), '<<P_SECRET>>',
            """Payload hex nằm ở label đầu (bỏ các truy vấn `hb.*` – heartbeat).
```bash
tshark -r capture_hrportal.pcap -Y 'dns.flags.response==0 && dns.qry.name contains "update-checker" && !(dns.qry.name matches "^hb\\\\.")' \\
  -T fields -e dns.qry.name | cut -d. -f1 | tr -d '\\n' | xxd -r -p; echo
```
Nội dung: `<<P_SECRET_FULL>>` → beacon C2 gửi thông tin máy, user và kết quả lệnh.""", 'VCS{...}'),
        inp('q25', 1, 'PCAP', 'Chu kỳ beacon (khoảng cách trung bình giữa hai truy vấn) là bao nhiêu **giây**?', regex(r'^\D*~?\s*5([.,]0+)?\s*(s|giây|sec|seconds|gi[aâ]y)?\s*$'), '≈ 5 giây',
            '*Statistics → I/O Graph* với filter domain, hoặc `frame.time_delta_displayed`. Chu kỳ đều + jitter nhỏ (±0.15 s) là đặc trưng beaconing của C2 (Cobalt Strike, Sliver…).', 'số giây'),
        inp('q26', 1, 'PCAP', 'Phiên DNS C2 **bắt đầu** lúc mấy giờ (UTC)?', contains('<<P_TUN_START>>'), '<<P_TUN_START>>',
            'Truy vấn đầu tiên tới `*.update-checker.io`; phiên kéo dài tới <<P_TUN_END>> (gồm <<P_TUN_N>> truy vấn dữ liệu + 6 heartbeat).', 'HH:MM:SS'),

        section('s22', 'B. Phân tích Web Access Log & auth.log (15 điểm)',
                'Máy chủ `hr-portal` (Nginx, +0700) ngày **09/12/2026**. Định dạng: `$remote_addr - $remote_user [$time_local] "$request" $status $body_bytes_sent "$http_referer" "$http_user_agent" rt=$request_time` '
                '(rt tính bằng giây). Phía trước có **WAF** trả trang chặn 403 (548 byte).',
                ['access', 'auth']),
        inp('q27', 1, 'Log', 'IP tấn công chính là gì?', exact('<<L_ATK>>'), '<<L_ATK>>',
            '`awk \'{print $1}\' access.log | sort | uniq -c | sort -rn | head`, kết hợp lọc status ≥ 400.', 'x.x.x.x'),
        inp('q28', 1, 'Log', 'Công cụ **fuzz thư mục** được dùng là gì (theo User-Agent)?', contains('ffuf', 'fuzz faster u fool'), 'ffuf (Fuzz Faster U Fool v2.1.0-dev)',
            'Từ <<L_FFUF_START>> đến <<L_FFUF_END>>, hàng loạt 404 (153 byte). Phát hiện ra `/download.php` (200, 312 byte).', 'tên công cụ'),
        mcq('q29', 2, 'Log', 'Các request chứa payload SQLi/XSS tới `/api/employee` và `/search` có thành công không?',
            ['Không – đều bị WAF chặn với 403/548 byte',
             'Có – mã 403 nghĩa là đã lấy được dữ liệu',
             'Có – payload SLEEP(5) đã được thực thi',
             'Không xác định – cần thêm error.log'],
            0, 'Tất cả các request chứa payload SQLi/XSS tới hai endpoint này đều nhận về mã **403 Forbidden** với cùng kích thước **548 byte** (trang chặn của WAF) và thời gian xử lý `rt` chỉ vài mili-giây — đây là nỗ lực bị chặn ngay ở lớp WAF.',
            why=['',
                 'Mã HTTP **403 Forbidden** nghĩa là máy chủ/WAF từ chối và chặn đứng yêu cầu, không trả về dữ liệu ứng dụng.',
                 'Nếu hàm `SLEEP(5)` thực sự chạy trong cơ sở dữ liệu, thời gian xử lý `rt` phải kéo dài xấp xỉ **5 giây**, chứ không phải vài mili-giây.',
                 'Access log của Nginx đã ghi đầy đủ `$status` (403), `$body_bytes_sent` (548) và `rt`, đủ cơ sở kết luận mà không cần `error.log`.']),
        mcq('q30', 2, 'Log', 'Lỗ hổng nào đã bị **khai thác thành công**, bằng chứng là gì?',
            ['Path Traversal ở download.php: passwd 2847 B, .env 1093 B khác trang lỗi 312 B',
             'SQLi ở /api/employee: payload UNION trả 403 kèm 548 B dữ liệu bảng nhân viên',
             'XSS ở /search: payload <script> được phản hồi lại với kích thước 548 B mỗi lần',
             'Path Traversal ở download.php: /etc/shadow và id_rsa trả 200 nên đã bị đọc'],
            0, 'Tất cả request tới `/download.php` đều trả mã **200**, nhưng khi đối chiếu **kích thước phản hồi**: các tệp không đọc được chỉ trả 312 byte ("File not found"), còn `/etc/passwd` (2.847 B) và `.env` (1.093 B) trả kích thước lớn khác biệt rõ rệt — chứng minh đọc thành công.',
            why=['',
                 'Mã **403** và kích thước **548 B** là trang thông báo chặn của **WAF**, hoàn toàn không phải dữ liệu bảng nhân viên.',
                 'Tương tự, `403 / 548 B` ở `/search` là kết quả bị WAF chặn lại trước khi tới ứng dụng.',
                 'Dù `/etc/shadow` và `id_rsa` trả mã 200 nhưng kích thước vẫn chỉ đúng **312 B** (trang thông báo "File not found"), chứng tỏ đọc thất bại do thiếu quyền hoặc không tồn tại.']),
        inp('q31', 1, 'Log', 'File chứa **thông tin xác thực** mà attacker đọc được qua lỗ hổng (đường dẫn đầy đủ trên server)?', contains('/var/www/hr-portal/.env'), '/var/www/hr-portal/.env',
            'Đọc lúc <<L_ENV_TS>>; file `.env` thường chứa `DB_PASSWORD`, secret key… Sau đó attacker còn đọc `/home/backup/.bash_history`.', '/path/to/file'),
        inp('q32', 1, 'Log', 'Đối chiếu `auth.log`: tài khoản SSH nào bị chiếm?', exact('backup'), 'backup',
            '`Accepted password for backup from <<L_ATK>>` lúc <<L_SSH_ACC>> (sau 2 lần thử root/hrops thất bại) – mật khẩu dùng lại từ `.env`/`.bash_history`.', 'username'),
        inp('q33', 1, 'Log', 'Binary nào bị lạm dụng qua sudo để **leo thang lên root**?', exact('vim', '/usr/bin/vim'), 'vim',
            '`sudo: backup : … COMMAND=/usr/bin/vim -c :!/bin/bash` lúc <<L_PRIVESC>> (GTFOBins: vim cho phép thoát ra shell).', 'binary'),
        inp('q34', 1, 'Log', 'Tài khoản **duy trì truy cập** được tạo tên là gì?', exact('svc-monitor'), 'svc-monitor',
            '`useradd` lúc <<L_USERADD>> rồi `usermod` thêm vào group **sudo**; đăng nhập lại bằng **public key** lúc <<L_BACKDOOR_LOGIN>>.', 'username'),
        mcq('q35', 2, 'Log', 'Những cơ chế **persistence** nào có bằng chứng trong auth.log?',
            ['Tạo user + thêm vào sudo; thay crontab root; đăng nhập user mới bằng SSH key',
             'Tạo user + thêm vào sudo; cài kernel module rootkit; sửa /etc/hosts chặn update',
             'Đổi mật khẩu root; thêm alias vào ~/.bashrc; tạo service systemd tên svc-monitor',
             'Tạo user UID 0; thay crontab của backup; thêm khóa SSH cho tài khoản root'],
            0, '`auth.log` ghi nhận chuỗi lệnh qua `sudo`: tạo tài khoản `svc-monitor` (`useradd`), thêm vào nhóm `sudo` (`usermod`), sửa crontab của `root`, và sau đó `svc-monitor` đăng nhập lại thành công bằng **SSH public key**.',
            why=['',
                 'Trong `auth.log` không hề có dấu vết nạp kernel module (rootkit) hay chỉnh sửa `/etc/hosts`.',
                 'Không có sự kiện đổi mật khẩu `root`, sửa `~/.bashrc` hay tạo systemd service; `svc-monitor` là tên **tài khoản người dùng mới**.',
                 'Tài khoản `svc-monitor` được cấp **UID 1006** (chứ không phải UID 0), và crontab bị chỉnh sửa là crontab của **root**.']),
        short('q36', 3, 'Log', 'Viết **báo cáo sự cố ngắn** cho sự việc trên: timeline, tác động, khắc phục. Lưu ý phân biệt hoạt động **thất bại** và **thành công**.',
              [('Timeline: ffuf → SQLi/XSS bị WAF chặn → LFI download.php (passwd, .env, bash_history) → SSH backup → sudo vim → useradd svc-monitor + sudo + crontab → login bằng key', 1.5),
               ('Nêu rõ các nỗ lực thất bại (WAF 403, /etc/shadow, id_rsa) và tác động thực tế', 0.5),
               ('Khắc phục: vá download.php (whitelist/realpath), xoay vòng secret trong .env, đổi mật khẩu backup, sửa sudoers, xóa svc-monitor/key/crontab, rebuild, giám sát', 1)],
              """### Đáp án mẫu
**Kết luận:** <<L_ATK>> khai thác **Path Traversal** ở `/download.php?file=`, đọc `.env` và `.bash_history`, dùng lại mật khẩu để SSH vào `backup`, leo thang root qua `sudo vim`, rồi tạo tài khoản **svc-monitor** (sudo) + crontab + SSH key để duy trì.

**Timeline (09/12/2026, +0700):**
- <<L_FFUF_START>>–<<L_FFUF_END>> – `ffuf` dò thư mục, tìm thấy `/download.php`.
- 10:07 – thử SQLi/XSS → **bị WAF chặn** (403/548 byte, rt ~ms) → *thất bại*.
- 10:09 – traversal: `/etc/passwd` (2847 B) ✔, `/etc/shadow` ✘, `.env` (1093 B, lúc <<L_ENV_TS>>) ✔, `.bash_history` (731 B) ✔, `id_rsa` ✘.
- <<L_SSH_ACC>> – `Accepted password for backup`.
- <<L_PRIVESC>> – `sudo vim -c :!/bin/bash` → root.
- <<L_USERADD>> – `useradd svc-monitor`, thêm vào `sudo`, `crontab REPLACE (root)`.
- <<L_BACKDOOR_LOGIN>> – đăng nhập `svc-monitor` bằng publickey.

**Khắc phục:** cô lập & rebuild; vá download.php (map ID→file + `realpath` prefix check); xoay vòng mọi secret trong `.env` (DB, API key), đổi mật khẩu `backup`; bỏ `vim` khỏi sudoers (dùng `sudoedit`); xóa `svc-monitor`, authorized_keys, crontab độc hại; SSH chỉ key + MFA + allowlist IP; cảnh báo SIEM: response size bất thường ở download.php, `../` trong URL, `usermod -aG sudo`, crontab root thay đổi."""),
    ]

    p3 = [
        section('s31', 'A. Đọc mã nguồn chứa lỗ hổng (15 điểm)',
                'Với mỗi đoạn code: **(1)** bấm chọn các dòng gây lỗi (chấm tự động, 1 điểm), **(2)** viết payload khai thác minh họa, **(3)** viết lại đoạn code đã vá triệt để.'),
        codebug('q37', 5, 'AppSec', 'Đoạn A – API đăng nhập (Java/Spring + JDBC)', 'java', '''
@PostMapping("/api/login")
public ResponseEntity<?> login(@RequestParam String username,
                               @RequestParam String password) throws SQLException {
    String hash = DigestUtils.sha256Hex(password);
    String q = "SELECT id, role FROM users WHERE username = '" + username
             + "' AND password_hash = '" + hash + "'";
    try (Connection c = dataSource.getConnection();
         Statement st = c.createStatement();
         ResultSet rs = st.executeQuery(q)) {
        if (rs.next()) {
            String token = jwtService.issue(rs.getLong("id"), rs.getString("role"));
            return ResponseEntity.ok(Map.of("token", token));
        }
    }
    return ResponseEntity.status(401).body(Map.of("error", "invalid"));
}
''', [5], [4, 5, 6, 8, 9], 'Chỉ ra dòng gây lỗi, payload bypass đăng nhập và bản vá.',
                [('Payload: `username=admin\'-- ` (comment phần so khớp hash) hoặc `\' OR 1=1 ORDER BY role-- `; giải thích câu SQL sau khi ghép', 2),
                 ('Bản vá: PreparedStatement với `?`; lấy hash theo username rồi so bằng bcrypt/Argon2 (không SHA-256 không salt); thông báo lỗi chung + rate-limit', 2)],
                """**Root cause:** dòng 5–6 nối `username` vào SQL, dòng 9 thực thi bằng `Statement` → **SQL Injection** (bypass xác thực). Dòng 4 thêm lỗi phụ: SHA-256 **không salt** cho mật khẩu.

**Payload:** `username=admin'-- &password=x` → câu thành `SELECT id, role FROM users WHERE username = 'admin'-- ' AND password_hash = '…'` → đăng nhập thành admin không cần mật khẩu.

**Bản vá:**
```java
@PostMapping("/api/login")
public ResponseEntity<?> login(@RequestParam String username, @RequestParam String password) throws SQLException {
    String sql = "SELECT id, role, password_hash FROM users WHERE username = ?";
    try (Connection c = dataSource.getConnection();
         PreparedStatement ps = c.prepareStatement(sql)) {
        ps.setString(1, username);
        try (ResultSet rs = ps.executeQuery()) {
            if (rs.next() && argon2.verify(rs.getString("password_hash"), password.toCharArray())) {
                return ResponseEntity.ok(Map.of("token", jwtService.issue(rs.getLong("id"), rs.getString("role"))));
            }
        }
    }
    loginThrottle.recordFailure(username, request.getRemoteAddr());
    return ResponseEntity.status(401).body(Map.of("error", "Sai thông tin đăng nhập"));
}
```"""),
        codebug('q38', 5, 'AppSec', 'Đoạn B – Lấy ảnh đại diện từ URL (Python/Flask)', 'python', '''
import requests
from flask import Flask, request, abort

app = Flask(__name__)

@app.route("/api/avatar/fetch", methods=["POST"])
def fetch_avatar():
    url = request.json.get("url", "")
    if not url.startswith("http"):
        abort(400)
    if "localhost" in url or "127.0.0.1" in url:
        abort(403)
    r = requests.get(url, timeout=5, allow_redirects=True)
    if r.status_code != 200:
        abort(502)
    save_avatar(request.user_id, r.content)
    return {"ok": True, "size": len(r.content), "preview": r.text[:200]}
''', [11, 13], [8, 9, 11, 13, 17], 'Chỉ ra dòng gây lỗi, payload SSRF (kể cả cách vượt bộ lọc) và bản vá.',
                [('Payload: `http://169.254.169.254/latest/meta-data/iam/security-credentials/` (cloud metadata) và cách vượt blacklist: `http://2130706433/`, `http://[::1]/`, `http://127.1/`, DNS trỏ về 127.0.0.1, redirect 302', 2),
                 ('Bản vá: chỉ https + allowlist host; resolve DNS và chặn IP private/loopback/link-local (ipaddress), kết nối tới đúng IP đã kiểm tra; tắt redirect hoặc kiểm tra lại từng bước; không trả nội dung; kiểm tra content-type ảnh, giới hạn kích thước; egress firewall/IMDSv2', 2)],
                """**Root cause:** dòng 11 dùng **blacklist chuỗi** (dễ vượt), dòng 13 gửi request tới URL tùy ý **và theo redirect** → **SSRF**. Dòng 17 trả `preview` → full-read SSRF (đọc được phản hồi nội bộ).

**Payload:**
```json
{"url": "http://169.254.169.254/latest/meta-data/iam/security-credentials/"}
{"url": "http://2130706433:6379/"}            // 127.0.0.1 dạng thập phân
{"url": "http://[::1]:8080/actuator/env"}
{"url": "https://attacker.tld/r?to=http://10.0.0.5/admin"}   // redirect 302
```
**Bản vá:**
```python
import ipaddress, socket
from urllib.parse import urlparse
ALLOWED_HOSTS = {"avatars.githubusercontent.com", "lh3.googleusercontent.com"}

def safe_ip(host):
    infos = socket.getaddrinfo(host, 443, proto=socket.IPPROTO_TCP)
    ips = {ipaddress.ip_address(i[4][0]) for i in infos}
    if any(ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved or ip.is_multicast for ip in ips):
        abort(403)
    return ips.pop()

@app.route("/api/avatar/fetch", methods=["POST"])
def fetch_avatar():
    u = urlparse(request.json.get("url", ""))
    if u.scheme != "https" or u.hostname not in ALLOWED_HOSTS:
        abort(400)
    safe_ip(u.hostname)            # + pin IP ở tầng kết nối để chống DNS rebinding
    r = requests.get(u.geturl(), timeout=5, allow_redirects=False, stream=True)
    if r.status_code != 200 or not r.headers.get("Content-Type", "").startswith("image/"):
        abort(502)
    data = r.raw.read(2 * 1024 * 1024 + 1)
    if len(data) > 2 * 1024 * 1024:
        abort(413)
    save_avatar(request.user_id, data)
    return {"ok": True}
```
Kèm: egress firewall chặn dải nội bộ từ app server, bật **IMDSv2** (bắt buộc token)."""),
        codebug('q39', 5, 'AppSec', 'Đoạn C – Xem phiếu lương (Node.js/Express)', 'javascript', '''
// GET /api/employees/:id/payslip?month=2026-11
router.get('/api/employees/:id/payslip', requireLogin, async (req, res) => {
  const { id } = req.params;
  const month = req.query.month;
  const isManager = req.cookies.role === 'manager';
  if (!isManager && Number(id) !== req.session.employeeId) {
    // nhân viên thường chỉ được xem phiếu lương của mình
    return res.status(403).json({ error: 'forbidden' });
  }
  const slip = await Payslip.findOne({ employeeId: id, month });
  if (!slip) return res.status(404).json({ error: 'not found' });
  res.json(slip);
});
''', [5], [5, 6, 10], 'Chỉ ra dòng gây lỗi, payload và bản vá.',
                [('Payload: thêm cookie `role=manager` rồi vét `id` 1000→1400 (IDOR); giải thích vì sao cookie do client kiểm soát', 2),
                 ('Bản vá: role lấy từ session/DB phía server; manager chỉ xem nhân viên thuộc phòng ban mình (policy check); validate month; log & rate-limit truy cập', 2)],
                """**Root cause:** dòng 5 tin vào `req.cookies.role` – **giá trị client tự đặt** → **Broken Access Control / IDOR**: ai cũng thành "manager" và xem phiếu lương của mọi nhân viên. Thêm: manager thật cũng không bị giới hạn theo phòng ban.

**Payload:**
```bash
for id in $(seq 1000 1400); do
  curl -s -b "sid=<phiên của mình>; role=manager" \\
       "https://hr.company.local/api/employees/$id/payslip?month=2026-11"
done
```
**Bản vá:**
```javascript
router.get('/api/employees/:id/payslip', requireLogin, async (req, res) => {
  const id = Number.parseInt(req.params.id, 10);
  const month = String(req.query.month || '');
  if (!Number.isInteger(id) || !/^\\d{4}-(0[1-9]|1[0-2])$/.test(month)) return res.status(400).end();

  const me = await Employee.findById(req.session.employeeId);          // nguồn sự thật phía server
  const target = await Employee.findById(id);
  const allowed = target && (me.id === target.id ||
                  (me.role === 'manager' && me.departmentId === target.departmentId));
  if (!allowed) return res.status(404).end();                            // không lộ ID tồn tại

  audit.log('payslip.view', { actor: me.id, target: id, month });
  const slip = await Payslip.findOne({ employeeId: id, month });
  return slip ? res.json(slip) : res.status(404).end();
});
```"""),
        section('s32', 'B. Thiết kế phòng thủ theo chiều sâu (10 điểm)'),
        short('q40', 10, 'Defense', 'Ứng dụng mobile banking có `POST /api/v2/login` và `GET /api/v2/accounts/{accountId}/transactions`. SOC ghi nhận: ~40 000 lần đăng nhập/giờ từ **hàng nghìn IP proxy dân cư** (mỗi IP chỉ 3–5 lần, vượt rate-limit theo IP), tỷ lệ thành công 0,8%; đồng thời một số token hợp lệ đang gọi `accountId` tuần tự. Đề xuất giải pháp ở **3 lớp**: Network/WAF, Application Logic, Monitoring/Alerting – nêu rõ vì sao rate-limit theo IP đơn thuần thất bại.',
              [('Network/WAF: giải thích vì sao rate-limit theo IP thất bại; thay bằng giới hạn theo username/device/fingerprint (JA4, header order), bot management, IP reputation proxy dân cư, chặn theo ASN có kiểm soát', 3),
               ('App – login: MFA/OTP/biometric step-up, device binding + attestation (Play Integrity/App Attest), kiểm tra mật khẩu lộ, risk-based auth, lỗi chung chung, khóa mềm theo tài khoản', 2),
               ('App – IDOR: kiểm tra accountId thuộc customer trong token ở server (object-level authZ), ID không đoán được, trả 404 đồng nhất, giới hạn số account/token', 2),
               ('Monitoring: metric tỷ lệ fail toàn cục & theo username, phát hiện "low-and-slow" phân tán, đăng nhập thành công từ thiết bị mới, truy cập accountId tuần tự; SIEM correlation, playbook khóa phiên/buộc reset & thông báo khách hàng', 3)],
              """### Đáp án mẫu
**Vì sao rate-limit theo IP thất bại:** attacker phân tán qua hàng nghìn IP proxy dân cư, mỗi IP chỉ vài request → không IP nào vượt ngưỡng. Phải giới hạn theo **chiều khác**: username, thiết bị, fingerprint, và theo **tổng thể** (tỷ lệ fail toàn hệ thống).

**1. Network / WAF:** bot management (fingerprint TLS JA4/HTTP2, header order, hành vi); IP reputation cho proxy dân cư; giới hạn theo username và device-id; chặn/challenge ASN bất thường; chỉ chấp nhận request có **app attestation** hợp lệ (Play Integrity/App Attest) → script ngoài app bị loại.

**2. Application logic:**
- Login: MFA/OTP hoặc sinh trắc học trên thiết bị đã đăng ký; **device binding** – thiết bị mới phải xác minh OTP/eKYC; kiểm tra mật khẩu lộ; risk-based auth (IP mới, quốc gia mới, thiết bị root/jailbreak); khóa mềm + thông báo khi fail nhiều theo tài khoản; thông báo lỗi chung chung.
- IDOR: `accountId` phải thuộc `customerId` trong token – kiểm tra ở server cho **mọi** request; ID ngẫu nhiên không tuần tự; trả 404 đồng nhất; giới hạn số accountId khác nhau/token/phút.

**3. Monitoring / Alerting:** dashboard tỷ lệ login fail toàn cục so với baseline (cảnh báo khi tăng đột biến dù mỗi IP thấp); số username khác nhau theo ASN/fingerprint; login thành công từ thiết bị mới sau nhiều fail; một token truy cập > N accountId; correlation trên SIEM; playbook: revoke token, buộc đổi mật khẩu cho 0,8% tài khoản đăng nhập thành công, thông báo khách hàng, báo cáo theo quy định ngân hàng.""", template=False),
    ]

    p4 = [
        section('s41', 'Lập trình xử lý dữ liệu & Tự động hóa (20 điểm)', 'Dữ liệu: file NDJSON sự kiện mạng (mỗi dòng một JSON object) ngày 09/12/2026 03:00–03:45 UTC.', ['part4']),
        script('q41', 20, 'Scripting', SCRIPT_RULES.replace('<<FILE>>', 'part4_events.ndjson').replace(
            '<<EXTRA>>', 'Mỗi bản ghi hợp lệ là **JSON object** có `ts` (ISO-8601, UTC), `src_ip` (IP hợp lệ), `path`, `status` – `status` có thể là số **hoặc chuỗi số** (`"404"`, phải ép kiểu). Bản ghi thiếu trường, JSON hỏng, `status` không phải số, `ts` không parse được → malformed. Trường thừa (vd. `tags`) bỏ qua. IP lấy theo `src_ip`.'),
            SCRIPT_RUBRIC,
            """### Lời giải tham khảo (Python 3, chỉ dùng thư viện chuẩn)
```python
""" + _read('solve02_ndjson.py') + """```
### Kết quả kỳ vọng trên dữ liệu đề
- IP bị gắn cờ: **<<S_FLAGGED>>**; bản ghi hỏng: **<<S_MALFORMED>>** / <<S_TOTAL>>.
- Bẫy: `status` dạng chuỗi `"404"` phải được tính; `10.20.1.250` có **đúng 20** lỗi/60 s → không gắn cờ; `45.9.20.11` có burst 500 **vắt qua ranh giới phút**.
### Phương án Bash/jq (tham khảo, không xử lý sliding window chính xác)
```bash
jq -cR 'fromjson? | select(type=="object" and .src_ip and .ts and ((.status|tostring)|test("^[0-9]+$")))
        | select((.status|tonumber) as $s | [401,403,404,500] | index($s))
        | [.src_ip, .ts[0:16]] | @tsv' -r part4_events.ndjson | sort | uniq -c | awk '$1>20'
```
→ đếm theo **phút cố định**, sẽ bỏ sót burst vắt qua ranh giới phút – nêu được hạn chế này là điểm cộng khi phỏng vấn.""", 'part4'),
    ]

    return {
        'id': 'vcs02', 'title': 'Đề 02 – HR Portal (Connect scan · FTP brute · LFI · DNS C2 hex)',
        'short': 'Đề 02', 'durationMin': 120,
        'intro': 'Bối cảnh: cổng thông tin nhân sự **HR Portal** và một máy trạm phòng Nhân sự có dấu hiệu bị xâm nhập. Bạn được giao điều tra, review code và viết công cụ tự động hóa.\n\n' + COMMON_RULES,
        'parts': [
            {'id': 'p1', 'title': 'Phần 1 – Nền tảng Mạng, Hệ điều hành & Mật mã', 'points': 25, 'suggestMin': 25, 'goal': PART_GOALS['p1'], 'items': p1},
            {'id': 'p2', 'title': 'Phần 2 – Phân tích lưu lượng mạng & Điều tra log', 'points': 30, 'suggestMin': 35, 'goal': PART_GOALS['p2'], 'items': p2},
            {'id': 'p3', 'title': 'Phần 3 – Lỗ hổng ứng dụng & Code review', 'points': 25, 'suggestMin': 35, 'goal': PART_GOALS['p3'], 'items': p3},
            {'id': 'p4', 'title': 'Phần 4 – Scripting & Tự động hóa', 'points': 20, 'suggestMin': 25, 'goal': PART_GOALS['p4'], 'items': p4},
        ],
    }


from content03 import exam03  # noqa: E402,F401
