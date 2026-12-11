# -*- coding: utf-8 -*-
"""Chặng 5 – Scripting & tự động hóa (Phần 4 của đề thi). Bài pycode chạy bằng Pyodide."""
import json
import os
import sys

from practice_lib import M, L, mcq, multi, inp, pycode, R, E, num
import practice_assets as A

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'solutions'))

TOP_STARTER = r'''
from collections import Counter

def top_ips(lines, n=3):
    """lines: iterable các dòng access log (IP là trường đầu tiên; bỏ qua dòng rỗng).
    Trả về list (ip, count) – nhiều request nhất trước; bằng nhau thì IP nhỏ hơn (so chuỗi) trước."""
    # TODO: Counter + sắp xếp theo khóa (-count, ip)
    return []
'''
TOP_SOLUTION = r'''
from collections import Counter

def top_ips(lines, n=3):
    c = Counter()
    for line in lines:
        parts = line.split(maxsplit=1)
        if parts:
            c[parts[0]] += 1
    return sorted(c.items(), key=lambda kv: (-kv[1], kv[0]))[:n]
'''
TOP_TESTS = r'''
LOG = ["1.1.1.1 - - x", "2.2.2.2 - - x", "1.1.1.1 - - y", "", "3.3.3.3 - - z", "2.2.2.2 - - q", "4.4.4.4 a"]
check("Đếm và sắp đúng, hòa thì IP nhỏ hơn trước", lambda: _eq(top_ips(LOG, 3), [("1.1.1.1", 2), ("2.2.2.2", 2), ("3.3.3.3", 1)]))
check("Bỏ qua dòng rỗng / toàn khoảng trắng", lambda: _eq(top_ips(["", "   ", "9.9.9.9 x"], 5), [("9.9.9.9", 1)]))
check("Nhận generator (streaming)", lambda: _eq(top_ips((l for l in LOG), 1), [("1.1.1.1", 2)]))
'''

# ======================================================================
P5_PY = M('p5-python', 5, 'p4', '🐍', 'Python cho xử lý log: regex từ con số 0, datetime/múi giờ, collections, streaming', 50,
          ['Tự viết regex parse một dòng log, hiểu tham lam/không tham lam, neo, nhóm có tên',
           'Xử lý thời gian có múi giờ đúng cách và xuất UTC',
           'Dùng Counter/defaultdict/deque và đọc file kiểu streaming'],
          ['a3-log'], [
    L('Regex từ con số 0', r"""
### Các khối cơ bản
| Ký hiệu | Khớp | Ví dụ |
|---|---|---|
| `.` | Một ký tự bất kỳ (trừ xuống dòng) | `a.c` khớp `abc` |
| `\d` `\w` `\s` | Chữ số · chữ, số và `_` · khoảng trắng | `\d{3}` khớp `404` |
| `\D` `\W` `\S` | **Phủ định** của các lớp tương ứng | `\S+` = một "từ" không chứa khoảng trắng |
| `[abc]` `[^"]` `[a-z0-9.-]` | Tập ký tự / phủ định tập | `[^\]]+` = mọi ký tự trừ `]` |
| `*` `+` `?` `{m,n}` | 0+ · 1+ · 0 hoặc 1 · từ m tới n lần | |
| `*?` `+?` | Bản **không tham lam** (lấy ít nhất có thể) | `".*?"` dừng ở dấu nháy **đầu tiên** |
| `^` `$` | Neo đầu / cuối chuỗi | **Thiếu neo là lỗi bảo mật** (bài code review) |
| `( )` `(?P<ten>…)` `(?:…)` | Nhóm bắt · nhóm có tên · nhóm không bắt | |
| `a|b` | Hoặc | `(GET|POST)` |
| `\.` `\[` `\(` | Ký tự đặc biệt dùng như ký tự thường | IP: `\d{1,3}(?:\.\d{1,3}){3}` |

Trong Python luôn viết regex bằng **raw string** `r"..."` để `\d` không bị hiểu thành escape của chuỗi.
- `re.match` (khớp từ **đầu** chuỗi), `re.search` (khớp ở **bất kỳ** vị trí nào), `re.fullmatch` (khớp **toàn bộ** chuỗi).
- Biên dịch một lần bằng `re.compile` ở ngoài vòng lặp.

### Tham lam và không tham lam
Với chuỗi `"GET /a HTTP/1.1" 200 "-" "curl"`:
- `".*"` khớp từ dấu nháy đầu tiên tới dấu nháy **cuối cùng** (nuốt cả status);
- `"[^"]*"` hoặc `".*?"` dừng đúng ở dấu nháy thứ hai.
""", [
        mcq('u1', 'VD', 'Regex nào lấy **đúng** phần request `GET /a?x=1 HTTP/1.1` (không lấy thêm gì) từ dòng `1.2.3.4 - - [..] "GET /a?x=1 HTTP/1.1" 200 5 "-" "Mozilla/5.0 (X11)"`?',
            ['"([^"]*)"  – lấy nhóm 1 của lần khớp đầu tiên',
             '"(.*)"  – lấy nhóm 1 của lần khớp đầu tiên',
             '"(\\S+)"  – lấy nhóm 1 của lần khớp đầu tiên',
             '\\[(.*)\\]  – lấy nhóm 1 của lần khớp đầu tiên'],
            '''- `"(.*)"` **tham lam** ⇒ chạy tới dấu nháy cuối dòng (sau `(X11)`).
- `\S+` không khớp được vì request có dấu cách.
- `\[(.*)\]` lấy phần **thời gian**.
- `[^"]*` dừng đúng ở dấu nháy đóng ⇒ đúng.''', []),
        inp('u2', 'VDC', 'Viết regex (Python) **neo đầu dòng** bắt nhóm có tên `ip` là một IPv4 dạng `a.b.c.d` (mỗi phần 1–3 chữ số), theo sau là một dấu cách.',
            R(r'^(?=.*\^\(\?P<ip>)(?=.*\\d\{1,3\})(?=.*\\\.)(?=.*\)( |\\s)?["\']?\s*$).*$'),
            r'^(?P<ip>\d{1,3}(?:\.\d{1,3}){3}) ',
            '`^` để neo đầu dòng; `(?P<ip>…)` là nhóm có tên; `\\d{1,3}` cho mỗi phần; `(?:\\.\\d{1,3}){3}` lặp 3 lần "chấm + số" (nhóm **không bắt** để không sinh thêm nhóm thừa); dấu `.` phải escape thành `\\.`. Regex này chưa kiểm tra giá trị ≤ 255 – nếu cần thì kiểm tra lại bằng `ipaddress`.',
            ['Dấu chấm trong regex cần viết thế nào?', 'Lặp 3 lần cụm "chấm + số".'], placeholder=r'^(?P<ip>...) '),
        pycode('u3', 'VD', 'Viết `parse_line(line)` cho Apache combined log: trả về `(epoch, ip, path_bỏ_query, status_int)`, hoặc `None` nếu dòng hỏng.',
               A.PARSE_STARTER, A.PARSE_TESTS, A.PARSE_SOLUTION,
               '''Ghép các khối vừa học:
1. Neo `^` + nhóm `ip`.
2. `\\S+ \\S+` cho ident và user.
3. `\\[(?P<ts>[^\\]]+)\\]` cho thời gian.
4. `"(?P<method>[A-Z]+) (?P<path>\\S+) HTTP/[\\d.]+"`.
5. ` (?P<status>\\d{3})` – tự loại được giá trị kiểu `2OO`.
Sau đó dùng `strptime(..., "%d/%b/%Y:%H:%M:%S %z")` trong `try` (bài kế tiếp), và `path.split("?", 1)[0]` để bỏ query.''',
               ['Bắt đầu: `^(?P<ip>\\d{1,3}(?:\\.\\d{1,3}){3}) \\S+ \\S+ \\[(?P<ts>[^\\]]+)\\]`', 'Request: `"(?P<method>[A-Z]+) (?P<path>\\S+) HTTP/[\\d.]+" (?P<status>\\d{3})`',
                'Ngày: `datetime.strptime(ts, "%d/%b/%Y:%H:%M:%S %z").timestamp()` – bọc trong try/except ValueError']),
    ]),
    L('Thời gian và múi giờ', r"""
- **Naive datetime** (không có tzinfo) là nguồn của mọi lỗi lệch giờ. Log Apache có `+0700` ⇒ parse bằng `%z` để được **aware datetime**.
- Mã định dạng: `%d` ngày, `%b` tháng viết tắt (Dec), `%Y` năm, `%H:%M:%S`, `%z` múi giờ `+0700`. ISO 8601 thì dùng `datetime.fromisoformat()`.
- So sánh và tính hiệu bằng **epoch** (`.timestamp()`, số giây kể từ 1970-01-01 UTC) ⇒ không phụ thuộc múi giờ.
- Xuất báo cáo theo **UTC**: `datetime.fromtimestamp(e, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")`.
- `%b` phụ thuộc **locale**: máy đặt locale tiếng Việt có thể không parse được "Dec" ⇒ chạy với locale C/POSIX, hoặc tự map tên tháng.
```python
from datetime import datetime, timezone
t = datetime.strptime("08/Dec/2026:10:00:01 +0700", "%d/%b/%Y:%H:%M:%S %z")
t.timestamp()                                    # 1796698801.0
t.astimezone(timezone.utc).isoformat()           # '2026-12-08T03:00:01+00:00'
```
""", [
        mcq('u4', 'VDC', 'Log Apache (`+0700`) ghi `10:00:01`; PCAP (UTC) có gói lúc `03:00:01`; syslog của server (giờ địa phương, **không ghi múi giờ**) ghi `10:00:01`. Có bao nhiêu sự kiện xảy ra **cùng thời điểm**?',
            ['Cả ba – sau khi đổi về UTC đều là 03:00:01, với giả định syslog dùng giờ +07',
             'Chỉ log Apache và syslog – vì cùng hiển thị 10:00:01 nên chắc chắn trùng thời điểm',
             'Không sự kiện nào – vì ba nguồn dùng ba múi giờ khác nhau nên không thể so sánh được',
             'Chỉ PCAP và log Apache – vì syslog không ghi múi giờ nên phải loại khỏi phân tích'],
            '''Đổi về UTC:
- Apache: 10:00:01 +0700 = **03:00:01 UTC**.
- PCAP: 03:00:01 UTC.
- Syslog không ghi múi giờ ⇒ phải **xác minh** cấu hình máy (`timedatectl`). Nếu là Asia/Ho_Chi_Minh thì cũng là 03:00:01 UTC.
Bài học: luôn ghi rõ múi giờ của từng nguồn trong báo cáo; không loại bỏ nguồn, mà **xác minh** nó.''', []),
    ]),
    L('collections, streaming và khung script chuẩn', r"""
| Cấu trúc | Dùng cho | Ví dụ |
|---|---|---|
| `Counter` | Đếm tần suất | `c[ip] += 1`; `c.most_common(10)` |
| `defaultdict(list)` / `defaultdict(Counter)` | Gom nhóm, không cần kiểm tra key | `eps[path][status] += 1` |
| `deque` | Hàng đợi hai đầu, thêm/bớt **O(1)** ở cả hai đầu | Cửa sổ trượt (module sau) |
| `set` | Kiểm tra thành viên O(1), loại trùng | Whitelist, IP đã chặn |

**Streaming:**
- Viết `for line in fh:` (đọc từng dòng, RAM gần như không đổi).
- **Không** dùng `fh.read()`, `readlines()`, `list(fh)` với file hàng GB.
- Mở file với `errors="replace"` để byte lỗi không làm script dừng.

**Sắp xếp nhiều khóa:** `sorted(items, key=lambda kv: (-kv[1], kv[0]))` ⇒ số lượng giảm dần, nếu bằng nhau thì theo tên tăng dần (dấu `-` để đảo chiều riêng một khóa số).

### Khung script chuẩn (học thuộc)
```python
import argparse, json, sys

def main(argv=None):
    ap = argparse.ArgumentParser(description="Phân tích access log")
    ap.add_argument("log"); ap.add_argument("-n", "--threshold", type=int, default=20)
    ap.add_argument("-o", "--output", default="report.json")
    args = ap.parse_args(argv)
    try:
        with open(args.log, encoding="utf-8", errors="replace") as fh:
            report = analyze(fh, args.threshold, 60)
    except OSError as e:
        print(f"Lỗi: {e}", file=sys.stderr); return 1
    with open(args.output, "w", encoding="utf-8") as out:
        json.dump(report, out, indent=2, ensure_ascii=False)
    return 0

if __name__ == "__main__":
    sys.exit(main())
```
""", [
        pycode('u5', 'VD', 'Viết `top_ips(lines, n)` – trả về n IP có nhiều request nhất, dạng `(ip, count)`; nếu số request bằng nhau thì IP nhỏ hơn (so theo chuỗi) đứng trước; bỏ qua dòng rỗng.',
               TOP_STARTER, TOP_TESTS, TOP_SOLUTION,
               '`line.split(maxsplit=1)` vừa lấy được trường đầu, vừa trả về list rỗng với dòng trắng. `Counter` để đếm; `sorted(..., key=lambda kv: (-kv[1], kv[0]))` để sắp xếp theo hai khóa. `most_common()` **không** đảm bảo thứ tự khi số lượng bằng nhau theo yêu cầu đề, nên phải tự sort.',
               ['Dòng trắng: `"   ".split()` trả về gì?', 'Khóa sắp xếp: `(-count, ip)`']),
    ]),
], summary=r"""
- Regex: raw string, neo `^…$`, `[^"]*` thay cho `.*`, nhóm có tên, `re.compile` ngoài vòng lặp.
- Thời gian: `%z`, aware datetime, so sánh bằng epoch, xuất UTC `…Z`.
- Counter / defaultdict / deque / set; streaming `for line in fh`; khung argparse + exit code.
""")


def _analyze_expected():
    import solve01_access_log as s
    return s.analyze(iter(A.ANALYZE_SAMPLE), 3, 60, 3)


_TESTS_H3 = A.ANALYZE_TESTS.replace('__SAMPLE__', json.dumps(A.ANALYZE_SAMPLE, ensure_ascii=False)).replace(
    '__EXPECTED__', json.dumps(_analyze_expected(), ensure_ascii=False))

P5_AUTO = M('p5-auto', 5, 'p4', '⚙️', 'Cửa sổ trượt, báo cáo JSON, tự động hóa chặn IP & giám sát (Prometheus)', 55,
            ['Cài đặt cửa sổ trượt O(n) chính xác ở biên, so sánh với cách đếm theo phút cố định',
             'Viết analyze() hoàn chỉnh theo schema báo cáo của đề thi',
             'Tự động hóa chặn IP an toàn (whitelist, TTL, dry-run); viết PromQL cho bps/pps/latency'],
            ['p5-python'], [
    L('Cửa sổ trượt (sliding window) bằng deque', r"""
**Bài toán:** "IP nào có **hơn N lỗi trong bất kỳ 60 giây nào**?"
- Đếm theo **phút cố định** (10:00, 10:01…) sẽ **bỏ sót** những burst vắt qua ranh giới phút. Ví dụ 12 lỗi cuối phút 10:00 cộng 14 lỗi đầu phút 10:01 = 26 lỗi trong 26 giây, nhưng mỗi phút chỉ đếm được 12 và 14.
- **Cửa sổ trượt nửa mở** `(t − 60, t]` kết thúc tại mỗi sự kiện:
```python
q = deque()
for t in times:                 # times đã tăng dần
    q.append(t)
    while t - q[0] >= 60:       # đúng 60 s là RA NGOÀI (nửa mở)
        q.popleft()
    best = max(best, len(q))
```
- Mỗi phần tử vào và ra deque **đúng một lần** ⇒ **O(n)**. Cách ngây thơ (với mỗi sự kiện đếm lại tất cả các sự kiện khác) là O(n²) ⇒ treo với file lớn.
- Xử lý **nhiều IP**: `windows = defaultdict(deque)`; RAM ≈ số IP × số sự kiện trong 60 s.
- Ghi lại `window_start = q[0]` tại thời điểm deque dài nhất để đưa vào báo cáo.
- Dùng `>` hay `>=` quyết định biên đóng hay mở – đề thường nói rõ, **đọc kỹ**.
""", [
        pycode('h2', 'VD', 'Viết `max_in_window(timestamps, window=60)` – số sự kiện lớn nhất nằm trong một cửa sổ trượt nửa mở, độ phức tạp O(n).',
               A.WIN_STARTER, A.WIN_TESTS, A.WIN_SOLUTION,
               'Đúng theo đoạn mã của lý thuyết. Kiểm thử bắt hai lỗi kinh điển: dùng `>` thay `>=` (lệch 1 ở biên đúng 60 s), và vòng lặp lồng nhau O(n²) (kiểm thử 200 000 sự kiện).',
               ['`q.append(t)`; `while t - q[0] >= window: q.popleft()`', '`best = max(best, len(q))`']),
        mcq('h1', 'VDC', 'Ngưỡng "> 20 lỗi / 60 s". IP A có 12 lỗi trong khoảng 10:00:48–10:00:59 và 14 lỗi trong khoảng 10:01:00–10:01:13. Đếm theo phút cố định và đếm theo cửa sổ trượt cho kết quả thế nào?',
            ['Phút cố định: không gắn cờ (12 và 14). Cửa sổ trượt: gắn cờ (26 lỗi trong 26 s)',
             'Cả hai cách đều gắn cờ vì tổng số lỗi của IP A là 26, lớn hơn ngưỡng 20',
             'Cả hai cách đều không gắn cờ vì không có phút nào vượt quá 20 lỗi cả',
             'Phút cố định: gắn cờ. Cửa sổ trượt: không gắn cờ vì cửa sổ bị cắt ở 10:01:00'],
            'Đúng ví dụ của lý thuyết: khung cố định bị ranh giới phút **cắt đôi** burst. Cửa sổ trượt kết thúc tại 10:01:13 bao trọn 26 sự kiện từ 10:00:48 (cách nhau 25 s < 60 s). Đây chính là lý do đề yêu cầu "sliding window".', []),
    ]),
    L('Ghép thành analyze() theo schema báo cáo', r"""
**Thiết kế một lượt duyệt duy nhất:**
1. `total += 1` cho **mọi** dòng (kể cả dòng trống).
2. `r = parse_line(...)`; nếu `None` ⇒ `malformed += 1; continue`.
3. Không phải status lỗi ⇒ `continue`.
4. Cập nhật: `tot[ip] += 1`, `eps[path][str(st)] += 1`, deque của IP ⇒ cập nhật `peak[ip] = (len, q[0])` khi dài hơn giá trị cũ.
5. **Sau** vòng lặp mới dựng output: lọc `> threshold`, sắp xếp ổn định (`-count`, rồi `ip`), đổi thời gian sang ISO UTC.

```json
{"summary": {"total_lines": 0, "parsed": 0, "malformed": 0, "threshold": 3, "window_seconds": 60},
 "flagged_ips": [{"ip": "...", "max_errors_in_window": 0, "window_start": "...Z", "total_errors": 0}],
 "suspicious_endpoints": [{"path": "...", "errors": 0, "status_counts": {"404": 0}}]}
```
""", [
        pycode('h3', 'VDC', 'Viết `analyze(lines, threshold=3, window=60, min_endpoint_errors=3)` trả về dict đúng schema trên. Dữ liệu kiểm thử có dòng rác, một IP có burst vắt qua ranh giới phút, và một IP lỗi rải rác (không được gắn cờ).',
               A.ANALYZE_STARTER, _TESTS_H3, A.ANALYZE_SOLUTION,
               '''Làm đúng 5 bước thiết kế. Đối chiếu với dữ liệu mẫu:
- `5.5.5.5`: 8 lỗi trong 8 s ⇒ gắn cờ.
- `7.7.7.7`: 4 lỗi **vắt qua phút** 10:00 → 10:01 ⇒ gắn cờ (đếm theo phút sẽ chỉ thấy 2 + 2).
- `6.6.6.6`: 3 lỗi, cách nhau khoảng 70 s ⇒ không gắn cờ.''',
               ['Dùng lại `parse_line` (đã có sẵn `LINE_RE`).', 'Đếm `total_lines` cho **mọi** dòng.',
                '`window_start` = `q[0]` tại lúc deque dài nhất, định dạng `%Y-%m-%dT%H:%M:%SZ` theo UTC.']),
    ]),
    L('Tự động hóa chặn IP một cách an toàn', r"""
Script **tự chặn traffic** là thao tác có thể **tự gây sự cố**. Các nguyên tắc:
1. **Chuẩn hóa và validate** bằng `ipaddress`:
   - loại bỏ chuỗi rác;
   - so sánh đúng giá trị (`"203.0.113.9 "` có dấu cách thừa);
   - kiểm tra thuộc CIDR: `ip in network`;
   - sắp xếp theo **giá trị** (so theo chuỗi thì `"10.0.0.9" > "10.0.0.10"`);
   - IPv4 và IPv6 không so sánh trực tiếp được ⇒ dùng khóa `(ip.version, ip)`.
2. **Whitelist** (monitoring, đối tác, NAT văn phòng, dải CDN) – bắt buộc.
3. **TTL** cho mỗi lệnh chặn (IP proxy dân cư được tái sử dụng cho người khác).
4. **Dry-run mặc định**, có cờ `--apply`; ghi **audit log** (ai chặn, khi nào, vì sao).
5. **Secret** lấy từ biến môi trường hoặc vault, không ghi trong code hay Git; retry có giới hạn với backoff; timeout cho mọi HTTP call.
```python
import os, json, urllib.request
req = urllib.request.Request(API, data=json.dumps(payload).encode(), method="POST",
      headers={"Authorization": f"Bearer {os.environ['BLOCK_API_TOKEN']}", "Content-Type": "application/json"})
with urllib.request.urlopen(req, timeout=10) as r: print(r.status)
```
""", [
        pycode('h4', 'VD', 'Viết `build_blocklist()` (lọc whitelist CIDR, IP đã chặn, trùng, rác; hỗ trợ IPv6) và `make_payload()` cho API chặn.',
               A.BL_STARTER, A.BL_TESTS, A.BL_SOLUTION,
               'Áp dụng nguyên tắc 1 và 2: `ipaddress.ip_address(str(x).strip())` bọc trong try (bỏ rác); `ip in network` cho whitelist; dùng `set` để bỏ trùng; `sorted(key=(version, ip))`.',
               ['`ipaddress.ip_network(c, strict=False)` cho whitelist', 'IPv4 và IPv6 không so sánh trực tiếp ⇒ `key=lambda a: (a.version, a)`']),
        mcq('h5', 'VD', 'Script tự động đẩy blocklist lên firewall mỗi 5 phút. Thiết kế nào **an toàn** nhất?',
            ['Dry-run mặc định, token từ biến môi trường, TTL cho mỗi IP, whitelist, ghi log ai/khi nào chặn',
             'Token ghi thẳng trong code cho tiện, chặn vĩnh viễn để attacker không quay lại được nữa',
             'Chặn toàn bộ /16 của IP vi phạm để chắc chắn bắt hết botnet cùng nhà cung cấp mạng',
             'Bỏ qua lỗi API và thử lại liên tục không giới hạn cho tới khi firewall nhận được lệnh'],
            'Đối chiếu 5 nguyên tắc: phương án đúng thỏa cả 5. Chặn /16 gây chặn nhầm diện rộng; retry vô hạn có thể tự DoS API của firewall; token trong code sẽ bị lộ qua Git.', []),
    ]),
    L('Giám sát: Prometheus/Grafana/Zabbix và PromQL', r"""
### Bốn kiểu metric
| Kiểu | Ý nghĩa | Ví dụ |
|---|---|---|
| **Counter** | Chỉ **tăng** (reset về 0 khi khởi động lại) | `node_network_receive_bytes_total`, `nginx_http_requests_total` |
| **Gauge** | Tăng hoặc giảm | `node_load1`, `node_memory_MemAvailable_bytes`, số conntrack hiện tại |
| **Histogram** | Phân bố, chia theo bucket | `http_request_duration_seconds_bucket` |
| Summary | Quantile tính sẵn ở client | |

### Các hàm phải thuộc
- `rate(counter[5m])` = tốc độ tăng trung bình **mỗi giây** trong cửa sổ (tự xử lý khi counter reset).
- `irate` = tốc độ tức thời (chỉ dùng 2 mẫu cuối – nhạy, nhiều nhiễu).
- `increase(counter[1h])` = tổng mức tăng trong cửa sổ (= rate × số giây).
- **Không bao giờ** dùng giá trị thô của counter để vẽ đồ thị hay đặt cảnh báo.

| Muốn biết | PromQL |
|---|---|
| **bps** nhận trên eth0 | `rate(node_network_receive_bytes_total{device="eth0"}[1m]) * 8` |
| **pps** | `rate(node_network_receive_packets_total{device="eth0"}[1m])` |
| CPU % | `100 - avg by(instance)(rate(node_cpu_seconds_total{mode="idle"}[5m])) * 100` |
| Tỷ lệ lỗi 5xx | `sum(rate(nginx_http_requests_total{status=~"5.."}[5m])) / sum(rate(nginx_http_requests_total[5m]))` |
| **p95 latency** | `histogram_quantile(0.95, sum by (le)(rate(http_request_duration_seconds_bucket[5m])))` |
| conntrack sắp đầy | `node_nf_conntrack_entries / node_nf_conntrack_entries_limit > 0.8` |

**Cảnh báo tốt:** có `for: 5m` để chống nhấp nháy (flapping), so với **baseline** (`offset 1w`), cảnh báo theo **triệu chứng** người dùng cảm nhận được (lỗi, độ trễ) trước, theo nguyên nhân (CPU) sau. Zabbix dùng **trigger** với hàm `avg()`, `last()`, `nodata()` – cùng tư duy.
""", [
        mcq('h6', 'VD', 'Prometheus có counter `node_network_receive_packets_total{device="eth0"}`. Biểu thức nào cho **PPS** nhận trên eth0?',
            ['rate(node_network_receive_packets_total{device="eth0"}[1m])',
             'node_network_receive_packets_total{device="eth0"} / 60',
             'increase(node_network_receive_packets_total{device="eth0"}[1m])',
             'sum(node_network_receive_packets_total{device="eth0"}) by (device)'],
            'Counter chỉ tăng từ lúc khởi động ⇒ giá trị thô vô nghĩa. `rate()` cho kết quả **mỗi giây** ⇒ chính là PPS. `increase([1m])` là số gói **trong một phút** (= rate × 60).', []),
        inp('h7', 'VDC', 'Viết PromQL tính **băng thông nhận (bit/giây)** trên `eth0`, lấy trung bình trong 1 phút.',
            R(r'^\s*(rate|irate)\s*\(\s*node_network_receive_bytes_total\s*\{\s*device\s*=\s*"eth0"\s*\}\s*\[\s*1m\s*\]\s*\)\s*\*\s*8\s*$|^\s*8\s*\*\s*rate\s*\(\s*node_network_receive_bytes_total\s*\{\s*device\s*=\s*"eth0"\s*\}\s*\[\s*1m\s*\]\s*\)\s*$'),
            'rate(node_network_receive_bytes_total{device="eth0"}[1m]) * 8',
            'Metric đếm **byte** ⇒ `rate()` cho ra byte/s ⇒ **nhân 8** để có bit/s (đơn vị mà ISP và anti-DDoS dùng). Hai bẫy: quên `rate` (dùng giá trị thô của counter), hoặc quên nhân 8.', ['Metric đếm byte hay bit?'], placeholder='rate(...)'),
    ]),
], summary=r"""
- Cửa sổ trượt nửa mở bằng deque, O(n); phút cố định bỏ sót burst vắt qua ranh giới phút.
- analyze(): một lượt duyệt, dựng output sau vòng lặp, thời gian xuất UTC.
- Chặn tự động: ipaddress, whitelist, TTL, dry-run, secret trong biến môi trường. PromQL: `rate()` cho counter, nhân 8 cho bps, `histogram_quantile` cho p95.
""")

MODULES = [P5_PY, P5_AUTO]
