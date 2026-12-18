# NETLAB — Bộ Quy Tắc Thiết Kế & Xây Dựng Simulator

Tài liệu này quy định chuẩn chung khi thiết kế, lập trình và kiểm thử các **Interactive Simulator** nhúng trong NETLAB (WBS, Thi VCS, Thi Logic, CTF).

---

## 1. Mô phỏng chân thực theo hành vi hệ thống thật (*Realism First*)
- **Không làm "dễ giả tạo":** Simulator phải phản hồi đúng bản chất giao thức, DBMS, OS và Web Server ngoài đời thực.
  - **SQL Injection:** Gửi `'`, `admin'`, `'''` (lệch dấu nháy đơn) **chỉ được trả `HTTP 500 – SQL Syntax Error`**, tuyệt đối **không** tự bypass đăng nhập nếu payload chưa có biểu thức logic hợp lệ (`' OR 1=1 --`, `' OR '1'='1' --`, `admin' --`, `' UNION SELECT ...`).
  - **XSS:** Tách bạch 3 mức: (1) phản xạ chuỗi thường → (2) render thẻ HTML vô hại (`<b>`) → (3) thực thi JavaScript (`onerror` / `<script>`).
  - **LFI / Path Traversal:** Tách bạch: mở file hợp lệ (`?file=guide.pdf`) → nhập tên file rác lộ đường dẫn thật → leo thư mục `../` đúng độ sâu để đọc `/etc/passwd`.
  - **Network / DDoS / Routing:** Tuân thủ đúng RFC & thứ tự chọn tuyến thật (**Longest Prefix Match → Administrative Distance → OSPF Cost**; UDP Flood sinh `ICMP Type 3 Code 3`; SYN Flood làm đầy `SYN_RECV`; DNS/NTP Amp giả `Source IP = Victim` và phản xạ khuếch đại).

## 2. Bố cục 2 góc nhìn song song (*Red/User ↔ Blue/Server*)
- Với mọi Simulator tấn công & phòng thủ, ưu tiên bố cục **2 cột song song trên desktop (`xl:grid-cols-[1.25fr_1fr]`)**:
  - **Cột trái (Góc nhìn Attacker / Người dùng):** Giao diện tương tác như thật — Mini-Browser có form/nút bấm/thanh địa chỉ URL sửa trực tiếp được + **F12 DevTools giả lập** (`</> Elements`, `🌐 Network`, `⌨️ Console`, `🍪 Application/Cookies`), hoặc **Topo mạng SVG** cho phép click chọn điểm đặt đầu dò (`🔍 Tap`).
  - **Cột phải (Góc nhìn Blue Team / Server Monitor):** Luôn mở song song (không giấu trong `<details>` đóng), gồm Request/Backend/Telemetry và **luồng Log Server thời gian thực** (`Nginx`, `ModSecurity WAF`, `Suricata`, `ss`/`dmesg`/`iptables`).
- **Đồng bộ sự kiện 1:1:** Mỗi thao tác gửi lệnh/click ở cột trái **bắt buộc** ghi thêm 1 bản ghi log mới kèm timestamp `[HH:MM:SS]` vào luồng log server ở cột phải (phân màu theo mức độ: Đỏ = lỗi 500/khai thác, Vàng = 401/400/trễ bất thường, Xanh = sạch/đã chặn) và có nút **🧹 Xóa**.

## 3. Khám phá chủ động & Gợi ý từng bước (*No Spoilers*)
- **Tương tác thật:** Người học phải bấm được form, nhấn `Enter`, mở link, sửa URL, chuyển kịch bản, lọc Display Filter — không chỉ xem chữ tĩnh.
- **Gợi ý mở dần:** Mặc định **ẩn gợi ý**, chỉ mở từng bước (*Bước 1: Dò dấu hiệu → Bước 2: Kiểm chứng → Bước 3: PoC*), có kèm nút `⚡ Thử nhanh` tùy chọn và thanh tiến độ mục tiêu (`0/3 → 3/3`).
- **Công tắc Phòng thủ (`CHƯA VÁ ↔ ĐÃ VÁ` / `Phòng thủ: TẮT ↔ BẬT`):** Cho phép đối chiếu trực tiếp trước & sau khi áp dụng bản vá (Prepared Statement, Output Encoding + `HttpOnly`, Allowlist, `tcp_syncookies`, `iptables`, `BCP38/uRPF`).

## 4. Đa góc nhìn công cụ thực chiến (*GUI ↔ CLI Parity*)
- Các Simulator bắt gói tin mạng phải hỗ trợ chuyển trực tiếp giữa:
  - **🦈 Wireshark GUI:** Bảng gói tin phân màu + thanh *Display Filter* + nút `⚡ Lọc chuẩn` + khung giải mã **L2/L3/L4**.
  - **⌨️ tshark CLI:** Dòng lệnh thật `tshark -i <iface> -Y "<filter>"`, luồng output chuẩn và nút **📋 Copy lệnh**.
  - **💻 System & IDS Logs:** Lệnh chẩn đoán thực tế trên Linux/Windows (`ss`, `netstat`, `dmesg`, `iptables`, `suricata eve.json`).

## 5. Quy chuẩn UI, Đồ họa & Kiểm thử trên NETLAB
- **Đồ họa vector sắc nét:** Dùng SVG / thư viện **SVG.js** cho topo mạng, ma trận hình, hình chiếu 2D/3D (không vẽ bằng ký tự ASCII thô).
- **Cỡ chữ & Theme nhất quán:** Bám sát dark theme NETLAB (`slate-950/900`, `cyan-400`, `JetBrains Mono` cho code/log/URL). Không gắn class `.p-read` cho các khung giải thích nhỏ (*Tư duy giải*, *Gợi ý*) — dùng `text-xs leading-relaxed`.
- **Tránh chữ thừa:** Không lặp lại mô tả dài dòng trong markdown bài học khi Simulator đã đặt ngay bên dưới.
- **Quy trình kiểm thử bắt buộc trước khi push:**
  1. Kiểm tra cú pháp: `node --check <file.js>`.
  2. Test trên Chrome (CDP): xác nhận `errors: []`, không bị thanh điều hướng 2 hàng che nội dung dính (`sticky`), và test các **edge-case phản biện** (ví dụ: `'''` phải trả 500 chứ không bypass SQLi).
  3. Cập nhật cache-busting `?v=` trong `index.html` (và `PRACTICE_SRC` trong `js/vcs_exam.js` nếu có build lại `js/vcs_practice_data.js`).
