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


def mcq(iid, pts, topic, q, options, answer, explain):
    return {'type': 'mcq', 'id': iid, 'points': pts, 'topic': topic, 'q': q, 'options': options,
            'answer': answer, 'explain': explain}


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
            ['Cổng đóng (không có tiến trình listen) hoặc firewall REJECT bằng tcp-reset',
             'Cổng mở nhưng firewall DROP lặng lẽ nên kernel của server trả RST thay cho dịch vụ phía sau',
             'Server đang bật SYN cookies nên trả RST,ACK để buộc client bắt tay lại từ đầu',
             'Cổng mở, server đã nhận SYN và đang chờ client gửi ACK để hoàn tất kết nối'],
            0, 'RST/ACK cho một SYN nghĩa là "không có ai nghe" (hoặc firewall REJECT with tcp-reset). Cổng bị *drop* thì client **không nhận gì** → timeout (nmap báo `filtered`). Cổng mở trả **SYN/ACK**.' + '\n\n**Vì sao các phương án khác sai:** DROP thì client không nhận gì (timeout → `filtered`); SYN cookies vẫn trả **SYN/ACK**; cổng mở trả **SYN/ACK** chứ không phải RST.'),
        mcq('q2', 1, 'TCP/IP', 'Đang truyền dữ liệu giữa chừng thì một bên gửi **RST**. Điều gì xảy ra?',
            ['Kết nối hủy ngay, dữ liệu còn trong buffer bị bỏ, bên kia báo "Connection reset by peer"',
             'Kết nối đóng êm qua 4 bước FIN/ACK, dữ liệu còn trong buffer vẫn được gửi hết',
             'Bên nhận phải ACK lại gói RST rồi mới giải phóng socket và chuyển sang TIME_WAIT',
             'Kết nối chuyển sang CLOSE_WAIT và chờ ứng dụng hai bên gọi close() để giải phóng tài nguyên'],
            0, 'RST là **abortive close**: không ACK lại RST, không TIME_WAIT, dữ liệu chưa gửi/chưa đọc bị loại. Đóng êm (graceful) mới dùng FIN. RST đột ngột thường do: cổng đóng, ứng dụng crash, firewall/IPS chèn RST (TCP reset injection), hoặc `SO_LINGER=0`. Kẻ tấn công off-path muốn chèn RST phải đoán Seq nằm trong cửa sổ nhận (RFC 5961 thắt chặt thêm bằng challenge ACK).' + '\n\n**Vì sao các phương án khác sai:** Đóng êm 4 bước là cơ chế của **FIN**; RST **không được ACK** và **không có TIME_WAIT**; CLOSE_WAIT là trạng thái sau khi nhận **FIN**.'),
        mcq('q3', 1, 'NAT/Proxy', 'Router biên ánh xạ `203.0.113.10:443 → 192.168.1.20:8443` để người dùng Internet truy cập web nội bộ. Đây là cơ chế gì?',
            ['DNAT (port forwarding) – đổi địa chỉ/cổng đích của gói đi vào tại PREROUTING',
             'SNAT – đổi địa chỉ nguồn của gói đi vào để server nội bộ trả lời ngược về router',
             'PAT/Masquerade – nhiều máy dùng chung IP public, phân biệt bằng cổng nguồn',
             'Reverse proxy tầng 4 – router kết thúc phiên TCP rồi mở phiên mới tới 8443'],
            0, 'DNAT sửa **destination** (thường ở PREROUTING). SNAT/Masquerade sửa **source** (POSTROUTING) để nội bộ ra Internet; PAT là SNAT many-to-one phân biệt bằng cổng nguồn.' + '\n\n**Vì sao các phương án khác sai:** SNAT/PAT sửa **nguồn** (POSTROUTING), dùng cho chiều đi ra; reverse proxy **terminate** kết nối – NAT thì chỉ viết lại header trên cùng luồng.'),
        mcq('q4', 1, 'NAT/Proxy', 'Điểm khác biệt **bản chất** giữa NAT và Proxy là gì?',
            ['NAT chỉ viết lại IP/port trên cùng một luồng; proxy kết thúc kết nối và mở kết nối mới ở tầng 7',
             'NAT kết thúc kết nối TCP rồi mở kết nối mới; proxy chỉ viết lại IP/port trên cùng một luồng gốc',
             'NAT hoạt động ở tầng 7 nên đọc được URL; proxy hoạt động ở tầng 3 nên chỉ thấy địa chỉ IP',
             'Proxy là DNAT có thêm cache; cả hai đều giữ nguyên kết nối TCP gốc giữa client và server'],
            0, 'Vì proxy terminate kết nối nên nó lọc URL, cache, chèn header (`X-Forwarded-For`), terminate TLS (reverse proxy) hoặc SSL inspection (forward proxy). NAT không thấy/không sửa payload (trừ ALG). Hệ quả với điều tra: sau reverse proxy, log backend thấy IP của proxy – phải đọc `X-Forwarded-For`/`X-Real-IP` (và chỉ tin header này từ proxy tin cậy).' + '\n\n**Vì sao các phương án khác sai:** Phương án 2 đảo ngược hai khái niệm; NAT ở tầng 3/4, proxy ở tầng 7; proxy luôn có **hai** kết nối riêng (client↔proxy, proxy↔server).'),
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
            ['`b` vẫn đọc được (cùng inode, link count giảm 1); `c` thành symlink hỏng',
             '`c` vẫn đọc được vì symlink lưu số inode đích; `b` hỏng vì hard link lưu đường dẫn',
             'Cả `b` và `c` vẫn đọc được vì kernel chỉ xóa dữ liệu khi mọi link đều bị xóa',
             'Cả `b` và `c` đều hỏng vì dữ liệu bị giải phóng ngay khi tên gốc bị xóa'],
            0, 'Hard link là thêm một tên trỏ vào **cùng inode**; dữ liệu chỉ bị giải phóng khi link count = 0 và không còn tiến trình mở file. Symlink lưu **đường dẫn** nên gãy khi đích biến mất. Hard link không trỏ được tới thư mục và không vượt filesystem; symlink thì được.' + '\n\n**Vì sao các phương án khác sai:** Symlink lưu **đường dẫn** (không lưu inode) nên gãy; kernel chỉ đếm **hard link** (link count), symlink không giữ inode sống.'),
        mcq('q7', 1, 'Linux', 'Ý nghĩa của `-rwsr-xr-x root root /usr/bin/passwd` và `drwxrwxrwt root root /tmp`?',
            ['`s`: chạy với quyền owner (SUID); `t`: chỉ chủ file/root được xóa file trong /tmp',
             '`s`: chạy với quyền group của file (SGID); `t`: file trong /tmp tự xóa khi hệ thống khởi động lại',
             '`s`: chạy với quyền của người gọi lệnh; `t`: chỉ root được tạo file mới trong /tmp',
             '`s`: file được kernel ký số khi cài đặt; `t`: thư mục chỉ cho phép ghi, không cho đọc'],
            0, 'SUID (4000) trên binary → effective UID = owner. SGID (2000) trên binary → effective GID = group; trên thư mục → file mới kế thừa group. Sticky (1000) trên thư mục chống xóa file của người khác. Tìm SUID bất thường khi săn privesc: `find / -perm -4000 -type f 2>/dev/null`.' + '\n\n**Vì sao các phương án khác sai:** SGID hiển thị `s` ở **vị trí group** (`-rwxr-sr-x`); dọn /tmp khi reboot là việc của tmpfs/systemd-tmpfiles, không phải sticky bit.'),
        mcq('q8', 1, 'Linux', 'Lệnh nào cho biết **tiến trình nào** đang lắng nghe cổng TCP 4444?',
            ['`ss -tulpn | grep 4444` (hoặc `lsof -i :4444`)',
             '`ps aux | grep 4444` (hoặc `pgrep -af 4444`) ',
             '`netstat -rn | grep 4444` (hoặc `ip route`)',
             '`top -p 4444` (hoặc `htop -p 4444`)'],
            0, '`ss -tulpn`: t=TCP, u=UDP, l=listening, p=process, n=numeric (cần root để thấy process của user khác). `ps | grep 4444` chỉ khớp chuỗi trong command line; `netstat -r` là bảng định tuyến; `top -p` nhận **PID** chứ không phải port.' + '\n\n**Vì sao các phương án khác sai:** `ps/pgrep` chỉ khớp chuỗi trong command line; `netstat -r`/`ip route` là bảng định tuyến; `top -p` nhận **PID**, không phải cổng.'),
        mcq('q9', 1, 'Linux', 'Cách phát hiện tiến trình đang chạy nhưng **file thực thi đã bị xóa** khỏi đĩa (kỹ thuật malware hay dùng) và thu mẫu?',
            ['`ls -l /proc/*/exe | grep deleted`, rồi `cp /proc/<pid>/exe` để lấy lại binary',
             '`find / -nouser -nogroup`, rồi chạy `strings` trên các file tìm được để lấy IOC',
             '`lsof +L1` để liệt kê, rồi `kill -9` tiến trình và khôi phục file bằng extundelete',
             '`ls -la /tmp /dev/shm`, rồi `sha256sum` các file ẩn để đối chiếu VirusTotal'],
            0, 'Symlink `/proc/<pid>/exe` vẫn trỏ tới inode đang mở nên có thể copy ra để phân tích (hash, strings, sandbox). Thu thêm `/proc/<pid>/cmdline`, `environ`, `maps`, `fd/`, `cwd`. **Không kill ngay** – mất bằng chứng bộ nhớ.' + '\n\n**Vì sao các phương án khác sai:** `lsof +L1` cũng phát hiện được, nhưng **kill trước khi copy** làm mất mẫu (inode bị giải phóng); file đã xóa không còn trên đĩa để `find`/`ls` thấy.'),
        mcq('q10', 1, 'Windows/AD', 'Vai trò của tiến trình **LSASS** (`lsass.exe`) và vì sao attacker hay nhắm vào nó?',
            ['Xử lý xác thực, giữ NTLM hash và Kerberos ticket trong RAM → bị dump để lấy credential',
             'Lưu file SAM trên đĩa và mã hóa nó bằng BitLocker → bị đánh cắp ổ đĩa để giải mã offline',
             'Quản lý Windows Update và chữ ký driver → bị lạm dụng để cài driver độc hại',
             'Quản lý phiên RDP và clipboard người dùng → bị chiếm để theo dõi màn hình'],
            0, 'Phòng thủ: bật **LSA Protection (RunAsPPL)**, **Credential Guard**, ASR rule "Block credential stealing from LSASS", giám sát Sysmon **Event 10** (ProcessAccess tới lsass.exe với GrantedAccess 0x1010/0x1410).' + '\n\n**Vì sao các phương án khác sai:** SAM là hive registry được mã hóa bằng **bootkey (SYSKEY)**, không liên quan BitLocker; Windows Update là `wuauserv`; RDP do **TermService** quản lý.'),
        mcq('q11', 1, 'Windows/AD', 'Trong Kerberos (AD), **Kerberoasting** khai thác điều gì?',
            ['Service ticket mã hóa bằng key của tài khoản dịch vụ có SPN → user bất kỳ xin TGS rồi crack offline',
             'TGT mã hóa bằng key dẫn xuất từ mật khẩu của chính user → xin TGT cho user khác rồi crack offline',
             'Tài khoản tắt Kerberos pre-authentication → xin AS-REP rồi crack offline',
             'Hash krbtgt bị lộ → tự ký TGT cho bất kỳ user nào với thời hạn tùy ý'],
            0, 'Luồng: AS-REQ/AS-REP → **TGT** (mã hóa bằng hash **krbtgt**) → TGS-REQ/TGS-REP → **service ticket** (mã hóa bằng key của service account) → AP-REQ tới dịch vụ. Lộ hash krbtgt → **Golden Ticket**; lộ hash service → **Silver Ticket**. Dấu hiệu Kerberoasting: nhiều **Event 4769** với Ticket Encryption Type **0x17 (RC4)** từ một user tới nhiều SPN. Phòng: gMSA, mật khẩu service ≥ 25 ký tự, tắt RC4.' + '\n\n**Vì sao các phương án khác sai:** TGT được mã hóa bằng key **krbtgt**, không phải key user; phương án 3 là **AS-REP Roasting**; phương án 4 là **Golden Ticket**.'),
        mcq('q12', 1, 'Windows/AD', 'Trên DC/Server thấy chuỗi sự kiện: hàng trăm **4625** từ cùng IP → một **4624 (Logon Type 3)** từ IP đó → **7045** trên server đích. Diễn giải đúng?',
            ['Brute-force thành công, đăng nhập qua SMB rồi tạo service chạy lệnh (kiểu PsExec)',
             'Brute-force thành công, đăng nhập qua RDP (Logon Type 3) rồi cài phần mềm điều khiển từ xa',
             'Password spraying thất bại, tài khoản bị khóa (4740) rồi admin tạo lại service hệ thống',
             'Kerberoasting thành công, ticket được dùng để tạo tài khoản admin mới trên server đích'],
            0, 'Ghi nhớ: **4624** đăng nhập thành công, **4625** thất bại, **4634/4647** đăng xuất, **4672** đăng nhập với đặc quyền admin, **4720** tạo user, **4732/4728** thêm vào group, **4697** (Security)/**7045** (System) cài service mới, **4688** tạo tiến trình, **1102** xóa Security log. Logon Type: 2 interactive, **3 network**, 4 batch, 5 service, **10 RemoteInteractive (RDP)**.' + '\n\n**Vì sao các phương án khác sai:** Logon Type **3 = Network**, RDP là **Type 10**; có 4624 nghĩa là **thành công**; 7045 là **cài service**, tạo user là **4720**.'),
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
            ['Bảo mật và toàn vẹn (AEAD, có tag); nonce không được lặp lại với cùng khóa',
             'Chỉ bảo mật; phải ghép thêm HMAC-SHA256 để phát hiện dữ liệu bị sửa trên đường truyền',
             'Bảo mật và chống chối bỏ, vì tag xác thực đóng vai trò như chữ ký số của người gửi',
             'Toàn vẹn nhưng không bảo mật, vì GCM chỉ tính GHASH trên bản rõ mà không mã hóa'],
            0, 'GCM = CTR mode + GHASH → AEAD. Lặp nonce với cùng key: lộ XOR của hai bản rõ và attacker có thể **giả mạo tag**. Non-repudiation cần chữ ký số (RSA/ECDSA) vì khóa đối xứng do hai bên cùng giữ.' + '\n\n**Vì sao các phương án khác sai:** GCM đã là AEAD nên không cần HMAC thêm; tag dùng khóa **đối xứng** chung nên không chống chối bỏ; GCM có mã hóa bằng CTR.'),
        mcq('q16', 1, 'Crypto', 'Vì sao thực tế ít khi dùng RSA để mã hóa trực tiếp một file 2 GB?',
            ['RSA chậm và chỉ mã hóa khối nhỏ hơn modulus → RSA bảo vệ khóa AES, AES mã hóa dữ liệu',
             'RSA bị cấm cho dữ liệu lớn theo FIPS → phải chia file thành khối 2048 bit rồi mã hóa lần lượt',
             'RSA là hàm một chiều không giải mã được → chỉ dùng để băm file, còn AES dùng để mã hóa',
             'RSA chỉ hỗ trợ dữ liệu văn bản → phải Base64 file nhị phân trước khi mã hóa bằng RSA'],
            0, 'Với RSA-2048 + OAEP-SHA256, mỗi khối tối đa ~190 byte. TLS, PGP, S/MIME đều dùng mô hình hybrid. RSA còn dùng cho **chữ ký** (RSA-PSS).' + '\n\n**Vì sao các phương án khác sai:** Không có quy định "cấm" – vấn đề là tốc độ & kích thước khối; RSA là mã hóa **hai chiều** (có private key); RSA làm việc trên số nguyên, không phân biệt văn bản/nhị phân.'),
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
            ['SYN scan (-sS): cổng mở trả SYN/ACK thì máy quét gửi RST ngay, không ACK, cổng nguồn cố định, Win=1024',
             'Connect scan (-sT): cổng mở được bắt tay đủ 3 bước rồi đóng ngay bằng RST, cổng nguồn cố định',
             'FIN scan (-sF): máy quét gửi FIN, cổng đóng trả RST/ACK, cổng mở không phản hồi gì cả',
             'ACK scan (-sA): máy quét gửi ACK để dò firewall, mọi cổng không bị lọc đều trả về RST'],
            0, 'Filter `ip.src==<<P_ATK>> && tcp.flags.reset==1 && tcp.flags.ack==0` → đúng bằng số cổng mở; không có ACK hoàn tất bắt tay. Tỷ lệ cờ: ~1 SYN/1 RST-ACK (cổng đóng) và SYN → SYN/ACK → RST (cổng mở). Connect scan sẽ có **ACK** hoàn tất và cổng nguồn **thay đổi** mỗi probe vì đi qua `connect()` của OS.' + '\n\n**Vì sao các phương án khác sai:** Máy quét **không** gửi ACK hoàn tất (nên không phải Connect scan – Connect scan còn đổi cổng nguồn mỗi probe); các probe mang cờ **SYN**, không phải FIN hay ACK.'),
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
            0, 'Chỉ `/product.php?id=` có phản hồi **thay đổi theo payload**. `search.php` luôn trả 6122 byte (không injectable); LFI luôn trả 5102 byte = trang mặc định (bị lọc); `/.git/HEAD` trả 403.' + '\n\n**Vì sao các phương án khác sai:** LFI luôn trả 5102 byte (= trang mặc định); `search.php` luôn trả 6122 byte bất kể payload; `/.git/HEAD` trả 403.'),
        mcq('q31', 2, 'Log', 'Nhóm bằng chứng nào chứng minh đúng kết luận ở câu trên?',
            ['`AND 1=2` trả 1830 byte so với 5213; `SLEEP(5)` có %D ≈ 5 s; UNION lấy users trả 48 KB',
             '`../../etc/passwd` trả 200 OK; `php://filter` cũng trả 200 OK; cùng IP với sqlmap trước đó',
             "Nhiều mã 500 cho `id=1'` chứng tỏ server đã thực thi câu lệnh SQL của attacker",
             '`/.git/HEAD` và `/.env` trả 403 chứng tỏ file tồn tại và đã bị tải về thành công'],
            0, 'Đọc log phải dựa vào **status + kích thước + thời gian phản hồi**, không chỉ status. 200 OK với kích thước bằng trang mặc định là dấu hiệu **thất bại**. Lệnh: `grep product.php access.log | awk \'{print $9, $10, $NF, $7}\'`. Bản ghi dump users lúc ≈ <<L_UNION_TS>>.' + '\n\n**Vì sao các phương án khác sai:** 200 OK với kích thước bằng trang mặc định là **thất bại**; 500 chỉ cho thấy lỗi cú pháp (dấu hiệu có thể injectable), chưa phải khai thác thành công; 403 là **bị chặn**.'),
        inp('q32', 1, 'Log', 'Sau khi lấy được mật khẩu admin, attacker đăng nhập trang quản trị và **xuất dữ liệu khách hàng** qua endpoint nào? (chỉ path)', contains('/admin/export.php'), '/admin/export.php',
            'Cùng IP nhưng UA đổi sang Firefox: `POST /admin/login.php` 302 → `/admin/export.php?table=customers&format=csv` **200 / 2.381.904 byte** – request 200 OK bất thường nhất trong log.', '/path'),
        inp('q33', 1, 'Log', 'Đối chiếu `auth.log`: tài khoản SSH nào bị chiếm? (gợi ý: password reuse từ DB)', exact('deploy'), 'deploy',
            '`grep "Accepted" auth.log` → `Accepted password for deploy from <<L_ATK>>` lúc <<L_SSH_ACC>> – cùng IP với web attack, ~5 phút sau khi dump bảng users.', 'username'),
        inp('q34', 1, 'Log', 'Attacker leo thang đặc quyền bằng **binary** nào (sudo + GTFOBins)?', exact('find', '/usr/bin/find'), 'find',
            '`grep COMMAND auth.log` → `sudo -l` (COMMAND=list) rồi `/usr/bin/find … -exec /bin/sh -p \\; -quit` lúc <<L_PRIVESC>>. Nguyên nhân: sudoers cho `deploy` chạy `find` với quyền root.', 'binary'),
        inp('q35', 1, 'Log', 'Tài khoản **backdoor** được tạo tên là gì?', exact('sysupdate'), 'sysupdate',
            '`grep -E "useradd|usermod|passwd" auth.log` → tạo lúc <<L_USERADD>>, đăng nhập lại từ <<L_ATK>> lúc <<L_BACKDOOR_LOGIN>>.', 'username'),
        mcq('q36', 1, 'Log', 'Điều gì khiến tài khoản backdoor trên đặc biệt nguy hiểm?',
            ['UID=0 nên có toàn quyền root nhưng mang tên khác, dễ lọt khi chỉ rà tài khoản "root"',
             'Shell là /bin/bash nên đăng nhập tương tác được, trong khi tài khoản dịch vụ dùng nologin',
             'GID=1005 trùng group hệ thống nên kế thừa quyền sudo mà không cần sửa file sudoers',
             'Được tạo từ /dev/pts/1 nên không ghi vào wtmp, các lần đăng nhập sau không để dấu vết'],
            0, 'Săn tài khoản UID 0 ẩn: `awk -F: \'$3==0\' /etc/passwd`. Đồng thời kiểm tra `authorized_keys`, cron, systemd unit, `/etc/sudoers.d/`.' + '\n\n**Vì sao các phương án khác sai:** Shell bash là bình thường với user thật; GID 1005 không phải group `sudo`; đăng nhập của sysupdate **vẫn được ghi** (chính auth.log cho thấy).'),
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
            ['Yêu cầu bên nhận đẩy ngay dữ liệu trong buffer lên ứng dụng, không chờ gom thêm',
             'Yêu cầu router ưu tiên chuyển tiếp segment này trước các gói khác trong hàng đợi',
             'Đánh dấu dữ liệu khẩn, ứng dụng phải xử lý trước dữ liệu thường (Urgent Pointer)',
             'Báo bên nhận đây là segment cuối, sau đó bên gửi sẽ gửi FIN để đóng kết nối'],
            0, 'PSH thường xuất hiện cùng ACK ở segment chứa dữ liệu ứng dụng (`[PSH, ACK]`). URG + Urgent Pointer mới là dữ liệu "khẩn".' + '\n\n**Vì sao các phương án khác sai:** Router không đọc cờ TCP để xếp hàng (đó là DSCP/QoS); dữ liệu khẩn là cờ **URG**; PSH không liên quan việc đóng kết nối.'),
        mcq('q3', 1, 'NAT/Proxy', '200 máy nội bộ `192.168.10.0/24` truy cập Internet qua **một** IP public `203.0.113.5`; router phân biệt các phiên bằng **cổng nguồn**. Đây là?',
            ['PAT (NAT overload) – SNAT many-to-one, phân biệt phiên bằng cổng nguồn',
             'DNAT – đổi địa chỉ đích để 200 máy cùng nhận phản hồi qua một IP public',
             'NAT tĩnh 1-1 – mỗi máy nội bộ ánh xạ cố định tới một cổng của IP public',
             'Forward proxy – router kết thúc kết nối của 200 máy rồi mở kết nối mới ra ngoài'],
            0, 'Bảng NAT lưu (IP nội bộ, port nội bộ) ↔ (IP public, port public). Hệ quả điều tra: log của web bên ngoài chỉ thấy 203.0.113.5 – cần **log NAT/firewall** (thời gian + port nguồn) để truy ra máy nội bộ.' + '\n\n**Vì sao các phương án khác sai:** DNAT sửa **đích** cho chiều vào; NAT tĩnh 1-1 ánh xạ **IP↔IP**, không theo cổng; proxy terminate kết nối – router NAT thì không.'),
        mcq('q4', 1, 'NAT/Proxy', 'Công ty bắt nhân viên đi web qua Squid để lọc URL, cache và ghi log; website bên ngoài chỉ thấy IP của Squid. Đây là gì?',
            ['Forward proxy – đại diện cho client đi ra Internet, server đích chỉ thấy IP proxy',
             'Reverse proxy – đại diện cho server nội bộ, ẩn backend và cân bằng tải đầu vào',
             'DNAT – đổi địa chỉ đích của nhân viên sang IP Squid ở tầng mạng, không đọc URL',
             'Transparent bridge – Squid chuyển tiếp frame ở tầng 2 nên website chỉ thấy IP của proxy'],
            0, 'Forward proxy đứng phía client (có thể làm SSL inspection nếu cài CA nội bộ). Reverse proxy (Nginx, Cloudflare) đứng trước server: ẩn backend, terminate TLS, cân bằng tải, WAF.' + '\n\n**Vì sao các phương án khác sai:** Reverse proxy đứng phía **server**; DNAT không lọc URL/cache được; bridge tầng 2 không đổi IP nguồn – "transparent proxy" thực chất vẫn là forward proxy.'),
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
            ['Bị từ chối – sticky bit chỉ cho chủ file, chủ thư mục hoặc root xóa',
             'Xóa được – file có quyền rw cho other nên user nào cũng có thể xóa hoặc ghi đè',
             'Xóa được – thư mục có quyền rwx cho other nên mọi user đều xóa được file',
             'Bị từ chối – B thiếu quyền x trên file report.txt nên không thể xóa file'],
            0, 'Xóa file là thao tác trên **thư mục** (cần w+x), sticky bit thêm điều kiện về chủ sở hữu. B vẫn **ghi đè nội dung** được vì file mode 666 – chỉ không xóa/đổi tên được.' + '\n\n**Vì sao các phương án khác sai:** Quyền xóa phụ thuộc **thư mục**, không phụ thuộc quyền của file; quyền x trên file chỉ để thực thi. Không có sticky bit thì phương án 3 mới đúng.'),
        mcq('q8', 1, 'Linux', 'Phát biểu nào **đúng** về hard link và soft link?',
            ['Hard link không trỏ tới thư mục, không vượt filesystem; symlink làm được và có inode riêng',
             'Symlink không trỏ tới thư mục, không vượt filesystem; hard link làm được và có inode riêng',
             'Hard link có inode riêng và lưu đường dẫn; symlink dùng chung inode với file gốc',
             'Hard link và symlink đều vượt được filesystem, nhưng chỉ hard link trỏ được thư mục'],
            0, '`ls -li` để thấy số inode và link count. Attacker hay dùng symlink cho tấn công **symlink race/TOCTOU** trong /tmp – lý do có `fs.protected_symlinks=1`.' + '\n\n**Vì sao các phương án khác sai:** Phương án 2 và 3 đảo ngược hai loại link; hard link chỉ là thêm một **tên** cho cùng inode nên không thể vượt sang filesystem khác.'),
        mcq('q9', 1, 'Linux', 'Tiến trình tên `[kworker/0:2]` chiếm **390% CPU**; `ls -l /proc/4127/exe` → `/tmp/.X11-unix/.x (deleted)`, user `www-data`. Kết luận?',
            ['Malware giả danh kernel thread: thread thật không có exe, không chạy bằng www-data',
             'Kernel thread bình thường đang xử lý I/O; exe hiện "deleted" do /tmp được dọn định kỳ',
             'Kernel thread bị kẹt do driver lỗi; cần nạp lại module kernel tương ứng',
             'Tiến trình hợp lệ của X11 bị đổi tên; nên khởi động lại dịch vụ đồ họa'],
            0, 'Kernel thread thật có PPID 2 (`kthreadd`), `/proc/<pid>/exe` rỗng. Xử lý: copy `/proc/4127/exe`, lấy `cmdline/environ` (thường có pool/wallet), xem kết nối `ss -tnp | grep 4127`, rồi tìm vector (web shell của www-data).' + '\n\n**Vì sao các phương án khác sai:** Kernel thread thật có PPID 2 (`kthreadd`) và `/proc/<pid>/exe` rỗng – không bao giờ trỏ tới file trong /tmp hay chạy dưới user `www-data`.'),
        mcq('q10', 1, 'Windows/AD', 'Event **4624** với **Logon Type 10** cho biết điều gì?',
            ['Đăng nhập thành công qua RDP (RemoteInteractive)',
             'Đăng nhập thành công qua mạng SMB (Network)',
             'Dịch vụ khởi động bằng tài khoản riêng (Service)',
             'Mở khóa màn hình máy trạm đang khóa (Unlock)'],
            0, 'Type 2 Interactive · 3 Network · 4 Batch · 5 Service · 7 Unlock · 8 NetworkCleartext · 9 NewCredentials (runas /netonly) · 10 RemoteInteractive · 11 CachedInteractive.' + '\n\n**Vì sao các phương án khác sai:** Network = Type **3**, Service = Type **5**, Unlock = Type **7**.'),
        mcq('q11', 1, 'Windows/AD', 'File **SAM** chứa gì và nằm ở đâu?',
            ['NTLM hash tài khoản local, trong hive HKLM\\SAM, mã hóa bằng bootkey của hive SYSTEM',
             'NTLM hash mọi tài khoản domain, trong HKLM\\SAM của từng máy trạm đã join domain',
             'Mật khẩu rõ của tài khoản local, trong HKLM\\SECURITY, được bảo vệ bằng DPAPI',
             'Kerberos TGT của user đang đăng nhập, trong bộ nhớ, mã hóa bằng hash krbtgt'],
            0, 'Dump: `reg save HKLM\\SAM` + `HKLM\\SYSTEM` (cần admin) rồi `secretsdump`. NTDS.dit trên DC: lấy qua `ntdsutil ifm`, VSS hoặc **DCSync** (Event 4662 với GUID replication).' + '\n\n**Vì sao các phương án khác sai:** Hash tài khoản domain nằm trong **NTDS.dit** trên DC; SAM lưu **hash**, không lưu mật khẩu rõ (HKLM\\SECURITY chứa LSA secrets/cached credentials); ticket nằm trong bộ nhớ LSASS.'),
        mcq('q12', 1, 'Windows/AD', 'Attacker có được **hash NTLM của tài khoản krbtgt**. Họ có thể làm gì?',
            ['Golden Ticket – TGT giả cho mọi user, dùng được tới khi krbtgt đổi mật khẩu 2 lần',
             'Tạo Silver Ticket – service ticket giả cho một dịch vụ, hiệu lực tới khi dịch vụ restart',
             'Đọc mật khẩu rõ của mọi user vì krbtgt giữ khóa giải mã bản sao mật khẩu trong AD',
             'Không khai thác được vì krbtgt luôn bị disable, chỉ dùng được khi admin kích hoạt lại tài khoản'],
            0, 'TGT được KDC mã hóa/ký bằng key của krbtgt → có key là tự cấp TGT. Khắc phục: reset krbtgt hai lần (cách nhau ≥ thời gian sống ticket), điều tra DCSync/NTDS dump.' + '\n\n**Vì sao các phương án khác sai:** Silver Ticket cần hash của **tài khoản dịch vụ**, không phải krbtgt; krbtgt không giải mã được mật khẩu; tài khoản krbtgt bị disable nhưng **key của nó vẫn được KDC dùng** để ký TGT.'),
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
            ['Sai – Base64 là encoding, ai cũng đảo được; mật khẩu phải băm chậm có salt (Argon2id)',
             'Sai – Base64 là mã hóa đối xứng yếu; nên thay bằng AES-256 và giữ khóa trong file cấu hình',
             'Đúng – Base64 không thể đảo ngược nếu không biết bảng mã gốc mà ứng dụng sử dụng',
             'Đúng – chỉ cần chuỗi Base64 dài hơn 16 ký tự thì việc brute-force là không khả thi'],
            0, 'Mã hóa (AES) mật khẩu cũng là **sai**: có khóa là giải ra toàn bộ. Mật khẩu chỉ cần **xác minh**, không cần khôi phục → dùng password hashing.' + '\n\n**Vì sao các phương án khác sai:** Mã hóa AES cũng sai cho mật khẩu: lộ khóa là giải được toàn bộ – mật khẩu chỉ cần **xác minh**; bảng mã Base64 là chuẩn công khai (RFC 4648).'),
        mcq('q15', 1, 'Crypto', 'Một dịch vụ dùng AES-GCM với **cùng key và cùng nonce** cho mọi tin nhắn. Hậu quả?',
            ['Lộ XOR các bản rõ và attacker khôi phục được khóa GHASH để giả mạo tag xác thực',
             'Không ảnh hưởng vì tag xác thực của GCM phát hiện mọi bản mã bị dùng lại',
             'Chỉ làm giảm hiệu năng vì GCM phải tính lại bảng nhân GHASH cho từng thông điệp mới',
             'Chỉ lộ độ dài thông điệp, nội dung vẫn an toàn nhờ khóa AES-256 không đổi'],
            0, 'Nonce 96-bit phải **duy nhất** cho mỗi key: dùng counter hoặc random 96-bit và xoay key trước ~2^32 thông điệp; hoặc dùng AES-GCM-SIV/XChaCha20-Poly1305 nếu khó đảm bảo.' + '\n\n**Vì sao các phương án khác sai:** Tag chỉ bảo vệ toàn vẹn của từng bản mã, không chống lặp nonce; cùng key + nonce ⇒ **cùng keystream** ⇒ XOR hai bản mã ra XOR hai bản rõ.'),
        mcq('q16', 1, 'Crypto', 'Vì sao **bcrypt/Argon2** phù hợp để lưu mật khẩu hơn SHA-256?',
            ['Chủ đích chậm, có tham số cost (Argon2 tốn RAM), salt tích hợp → brute-force đắt',
             'Cho đầu ra dài hơn SHA-256 nên không gian hash lớn hơn → không thể brute-force được',
             'Có thể giải mã khi người dùng quên mật khẩu nên vừa an toàn vừa tiện cho quản trị',
             'SHA-256 đã bị phá collision từ 2017 nên mọi hash SHA-256 đều có thể bị đảo ngược nhanh chóng'],
            0, 'SHA-256 vẫn an toàn về collision; vấn đề là nó **quá nhanh**. Argon2id (memory-hard) là khuyến nghị của OWASP.' + '\n\n**Vì sao các phương án khác sai:** Attacker brute-force **mật khẩu**, không brute-force không gian hash; bcrypt/Argon2 không giải mã được; SHA-256 **chưa** bị phá collision – vấn đề là nó quá nhanh.'),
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
            ['Connect scan (-sT): cổng mở được bắt tay đủ (SYN, SYN/ACK, ACK) rồi RST, cổng nguồn tăng dần',
             'SYN scan (-sS): cổng mở trả SYN/ACK thì máy quét gửi RST ngay, không ACK, cổng nguồn cố định',
             'Xmas scan (-sX): gói mang FIN, PSH, URG; cổng đóng trả RST/ACK, cổng mở không phản hồi',
             'ACK scan (-sA): máy quét gửi ACK thuần, cổng không bị lọc trả RST bất kể đóng hay mở'],
            0, 'Filter `ip.src==<<P_ATK>> && tcp.flags==0x010` (ACK thuần) → chỉ xuất hiện ở cổng mở; ngay sau đó là `[RST, ACK]`. Connect scan dùng `connect()` (không cần root) nên để lại log kết nối ở ứng dụng (vsftpd/sshd thấy "connection closed").' + '\n\n**Vì sao các phương án khác sai:** Trong capture có gói **ACK** hoàn tất bắt tay và cổng nguồn thay đổi mỗi probe – trái với đặc điểm SYN scan; probe mang cờ **SYN**, không phải FIN/PSH/URG hay ACK thuần.'),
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
            ['Không – đều 403/548 byte (trang chặn WAF), rt vài ms, payload SLEEP không gây trễ',
             'Có – mã 403 nghĩa là request đã chạm tới vùng cấm của ứng dụng và lấy được dữ liệu',
             'Có – payload SLEEP(5) đã được thực thi nên WAF mới trả 403 sau khi phát hiện độ trễ bất thường',
             'Không xác định – cần thêm error.log vì access log không ghi kích thước phản hồi'],
            0, 'Đối chiếu **kích thước** (548 = WAF block page) và **thời gian phản hồi** (không có độ trễ 5 s). Đây là "mồi nhử" – đừng báo cáo SQLi thành công.' + '\n\n**Vì sao các phương án khác sai:** 403 là **bị từ chối**; nếu SLEEP được thực thi thì `rt` phải ≈ 5 s; access log Nginx **có** `$body_bytes_sent` (548).'),
        mcq('q30', 2, 'Log', 'Lỗ hổng nào đã bị **khai thác thành công**, bằng chứng là gì?',
            ['Path Traversal ở download.php: passwd 2847 B, .env 1093 B khác trang lỗi 312 B',
             'SQLi ở /api/employee: payload UNION trả 403 kèm 548 B dữ liệu bảng nhân viên',
             'XSS ở /search: payload <script> được phản hồi lại với kích thước 548 B mỗi lần',
             'Path Traversal ở download.php: /etc/shadow và id_rsa trả 200 nên đã bị đọc'],
            0, 'Mọi request tới download.php đều trả **200** – phải phân biệt bằng **kích thước**: 312 byte = "File not found", còn 2847/1093/731 byte là nội dung thật. `/etc/shadow` và `id_rsa` trả 312 → thất bại (không đủ quyền / không tồn tại).' + '\n\n**Vì sao các phương án khác sai:** 548 B là **trang chặn của WAF**; `/etc/shadow` và `id_rsa` trả 200 nhưng chỉ **312 B = trang "File not found"** → thất bại. Phải đọc kích thước, không chỉ status.'),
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
            0, 'Rà thêm: `crontab -l -u root`, `/home/svc-monitor/.ssh/authorized_keys`, `/etc/sudoers.d/`, systemd unit mới, `last`/`wtmp`.' + '\n\n**Vì sao các phương án khác sai:** auth.log không có bằng chứng về rootkit, /etc/hosts, đổi mật khẩu root hay systemd; svc-monitor có **UID 1006** (không phải 0) và crontab bị thay là của **root**.'),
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
