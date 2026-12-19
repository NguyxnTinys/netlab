# NETLAB — Bộ Quy Tắc Thiết Kế & Xây Dựng Simulator (v2.0)

Tài liệu này là chuẩn bắt buộc khi thiết kế, lập trình, bổ sung lý thuyết/câu hỏi và kiểm thử mọi **Interactive Simulator** trong NETLAB (WBS, Thi VCS, Thi Logic, CTF).

---

## 1. Động Cơ Thực Thi Thật — Không Giới Hạn Kịch Bản (*Real Engine, Zero Hardcoding*)
**Tuyệt đối cấm** viết Simulator kiểu `if (input === 'payload mẫu')` hoặc hardcode hiệu ứng cho riêng 1 thẻ/chuỗi cố định (như chỉ render `<b>` mà gõ `<i>` không nghiêng, hay gõ `'''` lại bypass được SQLi). Mỗi nhóm lỗ hổng phải có **động cơ thực thi thu nhỏ (Mini Engine)** hoạt động đúng nguyên lý thực tế:

- **XSS (Cross-Site Scripting):**
  - Bắt buộc chạy nội dung trang web đích bên trong **Sandboxed `<iframe sandbox="allow-scripts">` cô lập origin (`null`)** để trình duyệt render **thật 100%** mọi thẻ HTML/CSS/JS người học gõ (`<i>`, `<b>`, `<u>`, `<h1>`, `<marquee>`, `<style>`, `<svg/onload=...>`, `<details open ontoggle=...>`, `<script>...`, `<img src=x onerror=...>`).
  - Tiêm shim an toàn bên trong iframe (giả lập `document.cookie`, chặn `alert`/`confirm`/`prompt`/`fetch` chuyển thành sự kiện `postMessage` báo về khung Mini-Browser & Blue Team) — tuyệt đối không đọc được dữ liệu thật của trang chủ NETLAB.
- **SQL Injection:**
  - Chạy **In-Memory SQL Tokenizer + Parser + Evaluator thật** trên bảng dữ liệu nhiều dòng (`admin`, `staff`, `guest`...).
  - Thực sự nối chuỗi vào câu SQL khi chưa vá, kiểm tra cân bằng dấu nháy đơn (lẻ dấu nháy như `'`, `admin'`, `'''` **bắt buộc trả HTTP 500 SQL Syntax Error**, không bao giờ tự bypass), hỗ trợ comment `-- `, `#`, `/*`, đánh giá logic `AND`/`OR`, so sánh `=`, `!=`, `<`, `>`, `LIKE`, `UNION SELECT`, và hàm `SLEEP(n)` đo độ trễ thật.
- **LFI / Path Traversal:**
  - Chạy trên **POSIX Virtual Filesystem (VFS) thật** chuẩn hóa đường dẫn (`../`, `./`, `//`, URL-decode) với cây thư mục thật (`/etc/passwd`, `/etc/hosts`, `/etc/os-release`, `/proc/self/environ`, `/var/www/html/.env`, `/var/www/html/config.php`, `/var/www/html/uploads/*`, `/var/log/nginx/access.log` tự cập nhật log thật).
  - Trả đúng mã lỗi hệ điều hành (`No such file or directory`, `Is a directory`) khi sai đường dẫn.
- **OS Command Injection (RCE):**
  - Chạy **Virtual Linux Shell Interpreter thật** (tách chuỗi lệnh qua `;`, `&&`, `||`, `|`, `$(...)`, `` `...` ``) dùng chung VFS với LFI.
  - Thực thi thật các lệnh cơ bản: `ping`, `id`, `whoami`, `pwd`, `ls`, `cat`, `head`, `tail`, `grep`, `env`, `uname`, `ps`, `hostname`, `ip`, `echo`, `wc`, `find` với mọi đường dẫn/tham số người dùng tự gõ.
- **IDOR / BOLA (API):**
  - Dùng kho dữ liệu API đa bản ghi in-memory (dải ID rộng, nhiều user/role), cho phép gõ tự do mọi ID hoặc query trên URL và trả JSON đúng chuẩn `200 / 403 / 404`.
- **SSRF (Cloud & Internal Network):**
  - Dùng **Virtual Internal Router** nhận diện thật mọi biến thể IP/hostname nội bộ (`localhost`, `127.0.0.1`, `127.1`, `0.0.0.0`, `2130706433` decimal IP, dải `10.x`/`192.168.x`) và cây thư mục **AWS IMDS** nhiều cấp (`/latest/meta-data/` → `iam/` → `security-credentials/` → role JSON).
- **JWT Auth Bypass:**
  - Dùng bộ **Base64URL Encode/Decode + HMAC Verify thật**, cho phép người học sửa trực tiếp chuỗi token thô `header.payload.signature` hoặc JSON tùy ý (từ chối `401 Invalid Signature` nếu sửa payload mà không khớp chữ ký; cho phép khai thác bằng `alg: none` hoặc tự ký đúng với weak secret).
- **Prompt Injection (OWASP LLM):**
  - Dùng **Simulated LLM Agent** có System Prompt thật + nhiều Tool nội bộ thật (`get_warranty`, `lookup_order`, `export_users_db`, `issue_refund`), phản ứng linh hoạt theo ngữ nghĩa tự do của người dùng (không khóa cứng 1 câu lệnh duy nhất).
- **Network / DDoS / Routing:**
  - Tuân thủ đúng RFC & thuật toán thật (**Longest Prefix Match → Administrative Distance → OSPF Cost**; ICMP Type 3 Code 3 cho UDP Flood; `SYN_RECV` cho SYN Flood; Spoofed Source IP cho DNS/NTP Amp).

---

## 2. Bắt Buộc Đồng Bộ Lý Thuyết ↔ Simulator ↔ Trắc Nghiệm (*Curriculum-Quiz Sync*)
Mỗi khi xây mới hoặc mở rộng bất kỳ Simulator/chủ đề nào, **BẮT BUỘC** hoàn thành đủ vòng tròn 3 bước sau (không được bỏ trống phần trắc nghiệm):

1. **Cập nhật Lý thuyết:** Bổ sung bảng/mục lý thuyết ngắn gọn, súc tích trong file nguồn `tools/vcs/pr_*.py` (bao gồm dấu hiệu nhận biết ở góc nhìn Attacker và cách phòng chống chuẩn ở góc nhìn Blue Team).
2. **Xây dựng Simulator thực chiến:** Đảm bảo người học tự thực hành được mọi cơ chế vừa đọc ở phần lý thuyết.
3. **Bổ sung Câu hỏi Trắc nghiệm ôn tập:**
   - Thêm tối thiểu **2 câu MCQ** cho mỗi lỗ hổng/chủ đề mới (gồm ít nhất **1 câu `TH`** nắm bản chất/dấu hiệu nhận biết + **1 câu `VD`/`VDC`** xử lý tình huống log, mã nguồn hoặc phòng chống).
   - **Cấm chèn giải thích / lộ đáp án ngay trong phương án chọn (*No-Spoiler Options*):**
     - **Tuyệt đối KHÔNG** ghi thêm chú thích giải thích nghĩa hoặc mô tả chức năng trong ngoặc đơn `(...)` hay nối phía sau đáp án (ví dụ cấm viết `/etc/passwd (thông tin tài khoản)`, `IEEE 802.1Q (VLAN Tagging)`, `chmod +x audit.sh (cấp quyền chạy)`, `ip.src == 10.10.1.5 (lọc IP nguồn)`), vì như vậy là giải thích và tiết lộ luôn lời giải ngay trên lựa chọn.
     - Mỗi phương án chỉ chứa thuật ngữ, lệnh, đường dẫn, header, mã lỗi hoặc mệnh đề trả lời thuần túy; toàn bộ phần giải nghĩa phải nằm trong **`Tư duy giải`**.
     - Khi cần cân bằng độ dài giữa các đáp án để đạt `MAX_RATIO ≤ 1.6`, chỉ dùng tiền tố trung tính đồng nhất (như `Lệnh ...`, `Tệp ...`, `Header ...`, `Địa chỉ ...`, `Thiết bị ...`), tuyệt đối không độn chữ giải thích.
   - **Chuẩn viết `Tư duy giải` (bắt buộc):** Mỗi câu hỏi phải nêu đủ 2 ý:
     - **Vì sao đáp án đúng:** Giải thích rõ bản chất/cơ chế/nguyên lý khiến đáp án đó đúng.
     - **Các đáp án còn lại sai ở đâu / thuộc loại lý thuyết nào:** Chỉ rõ từng phương án nhiễu sai về kỹ thuật ở điểm nào hoặc thực chất thuộc nhóm lỗ hổng/tầng mạng/cơ chế khác nào để người học biết cách loại trừ.
   - **Cân bằng độ dài đáp án:** Tỷ lệ độ dài phương án dài nhất / ngắn nhất phải **≤ 1.6×** (theo kiểm tra tự động `MAX_RATIO` của `tools/vcs/practice.py`).
   - Sau khi sửa `tools/vcs/*.py`, bắt buộc chạy `python3 tools/vcs/build_vcs_exam.py | tail -n 5` và bump `PRACTICE_SRC` trong `js/vcs_exam.js`.

---

## 3. Bố Cục 2 Góc Nhìn Song Song (*Red/User ↔ Blue/Server*)
- Ưu tiên bố cục **2 cột song song trên desktop (`xl:grid-cols-[1.25fr_1fr]`)**:
  - **Cột trái (Red Team / Người dùng):** Giao diện tương tác như thật — Mini-Browser có form/link/URL bar sửa được + **F12 DevTools giả lập** (`</> Elements`, `🌐 Network`, `⌨️ Console`, `🍪 Cookies/Application`), hoặc **Topo mạng SVG** bấm chọn điểm đặt đầu dò (`🔍 Tap`).
  - **Cột phải (Blue Team / Server Monitor):** Luôn mở song song (không giấu trong `<details>` đóng), gồm HTTP Request, Backend Execution/Telemetry và **Live Server & WAF/IDS Log Stream**.
- **Đồng bộ sự kiện 1:1:** Mọi thao tác gửi lệnh/click ở cột trái **bắt buộc** đẩy 1 bản ghi log mới kèm timestamp `[HH:MM:SS]` vào cột phải (phân màu: Đỏ = lỗi 500/khai thác, Vàng = 401/403/400/trễ, Xanh = sạch/đã chặn) và có nút **🧹 Xóa**.

---

## 4. Khám Phá Chủ Động, Gợi Ý Từng Bước & Đa Công Cụ
- **Gợi ý mở dần & Đa dạng biến thể (No Spoilers):** Mặc định ẩn gợi ý, chỉ mở từng bước (*Dò dấu hiệu → Kiểm chứng → PoC*), mỗi bước cung cấp **nhiều nút `⚡ Thử nhanh` với nhiều kỹ thuật/biến thể payload khác nhau** (ví dụ: SQLi có `' OR 1=1 --`, `admin'#`, `UNION SELECT`, `ORDER BY`; XSS có `<i>`, `<marquee>`, `<style>`, `<img onerror>`, `<svg/onload>`, `<script>`, `<details ontoggle>`; SSRF có `127.1`, Decimal IP, AWS IMDS...) và thanh tiến độ mục tiêu (`0/3 → 3/3`).
- **Công tắc Phòng thủ (`CHƯA VÁ ↔ ĐÃ VÁ` / `Phòng thủ: TẮT ↔ BẬT`):** Cho phép kiểm chứng ngay bản vá ở cả hai cột Red và Blue.
- **GUI ↔ CLI Parity (mạng/PCAP):** Hỗ trợ chuyển trực tiếp giữa **🦈 Wireshark GUI**, **⌨️ tshark CLI** (kèm nút Copy lệnh) và **💻 Linux/Suricata Logs**.

---

## 5. Quy Chuẩn UI & Cổng Kiểm Thử Trước Khi Push (*Verification Gate*)
- **Đồ họa vector sắc nét:** Dùng SVG / **SVG.js** cho topo, ma trận, 2D/3D.
- **Cỡ chữ & Theme nhất quán:** Dark theme NETLAB (`slate-950/900`, `cyan-400`, `JetBrains Mono` cho code/log/URL); dùng `text-xs leading-relaxed` (không dùng `.p-read`) cho các hộp giải thích nhỏ.
- **Tránh chữ thừa:** Không chèn dòng quảng cáo/giới thiệu Simulator lặp lại trong markdown bài học.
- **Checklist bắt buộc trước khi `git push`:**
  1. `node --check <file.js>` cho toàn bộ file JS đã sửa/tạo mới.
  2. `python3 tools/vcs/build_vcs_exam.py | tail -n 5` không lỗi (nếu sửa nội dung/câu hỏi Python).
  3. Test trên Chrome CDP: `errors: []`, kiểm tra **input tự do / edge-case** (vd: `<i>`, `<h1>`, `<svg onload=...>` trong iframe XSS; `'''`, `' OR 'x'='x' --`, `' UNION SELECT` trong SQL Engine; `ls -la /etc`, `cat ../.env` trong Virtual Shell; duyệt từng cấp IMDS trong SSRF).
  4. Bump cache-busting `?v=` trong `index.html` (và `PRACTICE_SRC` trong `js/vcs_exam.js` nếu data đổi).
