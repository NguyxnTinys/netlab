#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Lý thuyết tóm tắt cho bộ đề "Chuẩn JD" (Đề 04–07), theo từng PHẦN.

jd_lib.assemble() gắn chuỗi markdown này vào part['theory']; vcs_exam.js hiển thị
hộp "📚 Lý thuyết phần này" (gập/mở) KHI luyện tự do hoặc khi xem lại sau nộp bài,
và ẨN trong lúc thi thử 120' để không lộ đáp án.

THEORY[eid] = [md_phần1, md_phần2, md_phần3, md_phần4]  (đúng thứ tự các phần).
Dùng markdown app hỗ trợ: ### tiêu đề, danh sách '-', **đậm**.
"""

THEORY = {
    # ===================== Đề 04 – WAF & An toàn Web =====================
    'vcs04': [
        # P1 – WAF & OWASP CRS
        '### WAF & OWASP CRS – cơ chế\n'
        '- **WAF** (Web Application Firewall) lọc ở **tầng ứng dụng (L7)**: đọc HTTP, '
        'chặn SQLi/XSS/path traversal… Thường đặt kiểu **reverse proxy** và phải '
        '**terminate TLS** để thấy dữ liệu đã giải mã (khác tường lửa L3/L4 chỉ lọc IP/cổng).\n'
        '- **OWASP CRS** (Core Rule Set) là bộ luật mã nguồn mở chuẩn cho ModSecurity.\n'
        '- **Paranoia Level (PL1→PL4)**: PL cao bật thêm luật nghiêm ngặt → bắt nhiều '
        'biến thể hơn nhưng **dương tính giả tăng**.\n'
        '- **Anomaly scoring** (mặc định): mỗi luật khớp cộng điểm; chặn khi tổng điểm '
        'vượt **ngưỡng inbound** (khác traditional = chặn ngay luật đầu).\n'
        '- Triển khai đúng: bật **DetectionOnly** (chỉ log) → tinh chỉnh dương tính giả → '
        'mới bật chặn. **Virtual patching** = luật WAF chặn khai thác lỗ hổng đã biết trong lúc chờ vá code.\n'
        '- **Negative model** = chặn mẫu xấu (blacklist, CRS mặc định); **Positive model** = '
        'chỉ cho qua đặc tả hợp lệ (whitelist, chặt nhưng khó duy trì).',
        # P2 – OWASP Top 10
        '### OWASP Top 10 (2021)\n'
        '- **A01 Broken Access Control** – truy cập ngoài quyền (gồm **IDOR**: đổi id để xem dữ liệu người khác).\n'
        '- **A02 Cryptographic Failures** – mã hoá yếu/thiếu, lộ dữ liệu nhạy cảm.\n'
        '- **A03 Injection** – **SQLi**, OS command injection; phòng bằng **tham số hoá** & escape.\n'
        '- **A04 Insecure Design**; **A05 Security Misconfiguration** (để mặc định, lộ banner, bật dịch vụ thừa).\n'
        '- **A06 Vulnerable Components** – thư viện có **CVE** chưa vá.\n'
        '- **A07 Identification/Auth Failures**; **A08 Software & Data Integrity**.\n'
        '- **A09 Logging & Monitoring Failures** – không log/giám sát thì không phát hiện & điều tra được.\n'
        '- **A10 SSRF** – ép máy chủ gọi tới đích nội bộ/metadata.\n'
        '- **XSS** (Reflected/Stored): chèn JS chạy trên trình duyệt nạn nhân → chống bằng escape output, '
        '**CSP**, cookie **HttpOnly**. **CSRF**: chống bằng token/SameSite.',
        # P3 – Tấn công web & log
        '### Nhận diện tấn công web qua log\n'
        '- `\' OR 1=1`, `UNION SELECT …FROM users--` → **SQL Injection** (UNION-based rút dữ liệu bảng khác).\n'
        '- `../../../../etc/passwd` → **Path Traversal** (thoát thư mục đọc tệp hệ thống).\n'
        '- `;cat /etc/passwd`, `| whoami` → **OS Command Injection** (ký tự shell `; | &&`).\n'
        '- `<img src=x onerror=…document.cookie>` → **XSS** đánh cắp cookie/phiên.\n'
        '- Hàng loạt `POST /login` từ một dải IP, nhiều username → **brute-force / credential stuffing**.\n'
        '- **Access log** là nguồn chính: lưu IP, thời gian, phương thức, URL, mã trạng thái, user-agent; '
        'đối chiếu nhiều dòng để thấy chuỗi dò quét → khai thác.',
        # P4 – Vận hành & SLA
        '### Vận hành & tinh chỉnh WAF theo SLA\n'
        '- **Dương tính giả (false positive)** = chặn nhầm khách (hại trải nghiệm, phá SLA khả dụng); '
        '**âm tính giả (false negative)** = bỏ sót tấn công. Tinh chỉnh là **cân bằng** hai lỗi này.\n'
        '- Xử lý FP đúng chuẩn: **rule exclusion có mục tiêu** theo path/param/rule-id — KHÔNG tắt cả luật, '
        'KHÔNG hạ PL toàn hệ thống, KHÔNG để DetectionOnly vĩnh viễn.\n'
        '- Cập nhật **CRS** định kỳ; dùng **virtual patching** khi có CVE chưa vá.\n'
        '- WAF **không thay thế** secure coding — là phòng thủ nhiều lớp; cần **phối hợp WAF + chống DDoS + rate limit**.\n'
        '- Chỉ số SLA hay gặp: **khả dụng** (99,9%/tháng), **TTM** (thời gian tới khi biện pháp có hiệu lực). '
        'Log đầy đủ để **điều tra sự cố**.',
    ],

    # ===================== Đề 05 – DDoS & Giảm thiểu =====================
    'vcs05': [
        # P1 – L3/L4
        '### DDoS L3/L4 – volumetric & protocol\n'
        '- **Volumetric** (đo bằng Gbps/pps): làm ngập băng thông. Thường dùng '
        '**amplification/reflection**: giả IP nạn nhân (**IP spoofing**) gửi truy vấn nhỏ tới dịch vụ UDP '
        '(DNS/NTP/memcached) để dội phản hồi lớn; **BAF** càng cao càng mạnh.\n'
        '- **Protocol attack**: **SYN flood** làm cạn bảng kết nối nửa mở → chống bằng **SYN cookies** '
        '(`tcp_syncookies`). Khai thác điểm yếu giao thức, không cần băng thông lớn.\n'
        '- Giảm thiểu tại nguồn: **BCP38/uRPF** chống spoofing, không để hệ thống thành nguồn reflection.',
        # P2 – L7
        '### DDoS L7 & giảm thiểu\n'
        '- **HTTP flood**: request hợp lệ tần suất cao (GET/POST) → **khó lọc** vì giống người dùng thật '
        '(không thể chỉ nhìn băng thông).\n'
        '- **Slowloris / slow-attack**: mở nhiều kết nối, gửi nhỏ giọt giữ chúng mở → cạn worker web server, '
        'lưu lượng rất thấp.\n'
        '- **DNS water-torture**: flood tên miền con ngẫu nhiên, resolver không cache được.\n'
        '- Giảm thiểu: phân tích L7, **rate limit theo đặc trưng request**, **JS challenge**, '
        '**GeoIP/IP reputation**; phân biệt với **flash crowd** (đỉnh tải THẬT) để không chặn nhầm khách.',
        # P3 – Hạ tầng
        '### Hạ tầng chống DDoS\n'
        '- **Anycast**: cùng một IP quảng bá từ nhiều PoP → phân tán & hấp thụ tải thể tích.\n'
        '- **Scrubbing center**: hút traffic qua, lọc gói tấn công, trả traffic sạch. Mô hình '
        '**always-on** (luôn bật, phản ứng tức thì) vs **on-demand** (bật khi bị tấn công, có độ trễ).\n'
        '- **CDN**: cache biên, hấp thụ tải, giảm tải gốc.\n'
        '- BGP: **RTBH** (blackhole vứt bỏ mọi lưu lượng tới IP nạn nhân — cứu phần còn lại nhưng IP đó mất kết nối); '
        '**BGP Flowspec** (lọc chọn lọc theo cổng/giao thức, mịn hơn blackhole).\n'
        '- Thiết kế hướng **tính sẵn sàng & khả năng mở rộng** (dự phòng, co giãn).',
        # P4 – Phân tích & IR
        '### Phân tích, vận hành & ứng phó\n'
        '- Nghi HTTP flood: phân tích **access log**, **xếp hạng IP theo số request** '
        '(`awk \'{print $1}\' | sort | uniq -c | sort -rn | head`).\n'
        '- Chỉ số **TTM** (time-to-mitigate) phản ánh tốc độ giảm thiểu — cam kết SLA quan trọng.\n'
        '- Vòng đời ứng phó (tinh thần **NIST**): Chuẩn bị → Phát hiện & Phân tích → Ngăn chặn → Khôi phục → '
        'Hậu sự cố (rút kinh nghiệm).\n'
        '- Khi vượt dung lượng cục bộ & đe doạ SLA → chuyển hướng qua **scrubbing/nhà cung cấp upstream**.\n'
        '- **Giám sát liên tục** để phát hiện sớm; báo cáo khách hàng rõ ràng; **diễn tập (drill)** trước sự cố thật.',
    ],

    # ============ Đề 06 – Linux, Web, Ảo hóa & Cloud ============
    'vcs06': [
        # P1 – Linux
        '### Linux máy chủ – vận hành & gia cố\n'
        '- Gia cố: **tắt dịch vụ không dùng** (giảm bề mặt tấn công), **least privilege**, dùng **sudo** '
        '(có log) thay root, **quản lý bản vá (patching)** kịp thời.\n'
        '- SSH: ưu tiên **khoá public key**, tắt đăng nhập mật khẩu, fail2ban chống **brute-force SSH**; '
        'nhật ký đăng nhập ở `/var/log/auth.log` hoặc `secure`.\n'
        '- Lệnh hữu ích: `ss -tlnp` liệt kê **cổng đang lắng nghe** + tiến trình; `journalctl` xem log.\n'
        '- **Giới hạn tài nguyên** tiến trình bằng **cgroups** (systemd: CPUQuota/MemoryMax).\n'
        '- Chống **SYN flood**: `net.ipv4.tcp_syncookies=1`.',
        # P2 – Web server
        '### Máy chủ web (nginx/apache)\n'
        '- Rate limiting nginx: **limit_req** (tốc độ request, leaky-bucket), **limit_conn** '
        '(số kết nối đồng thời) — kìm flood/lạm dụng ở **L7**.\n'
        '- **TLS an toàn**: bật TLS 1.2/1.3, tắt SSLv3/TLS 1.0-1.1 & cipher yếu, ưu tiên forward secrecy.\n'
        '- Ẩn **banner phiên bản** (`server_tokens off`) để không lộ thông tin cho kẻ tấn công.\n'
        '- Quyền **document root**: không cho web ghi, không `777`; tách user chạy web.\n'
        '- **Access log** là nguồn phát hiện bất thường (IP, URL, mã trạng thái, user-agent).',
        # P3 – Ảo hóa
        '### Ảo hóa VMware (ESXi/vCenter)\n'
        '- **ESXi**: hypervisor bare-metal chạy VM; **vCenter Server**: quản trị tập trung nhiều host.\n'
        '- **vMotion**: di chuyển VM đang chạy giữa host không gián đoạn → nên **tách mạng riêng** '
        '(cách ly management & vMotion).\n'
        '- **HA**: tự khởi động lại VM trên host khác khi host chết. **DRS**: tự cân bằng tải bằng vMotion.\n'
        '- **Snapshot** = ảnh trạng thái để quay lui nhanh, **KHÔNG phải backup**; để lâu phình đĩa, giảm hiệu năng.\n'
        '- **Resource pool**: reservation (đảm bảo tối thiểu) & limit (trần). Cảnh giác **VM sprawl** '
        '(máy ảo mọc tràn lan). Có kế hoạch **sao lưu & khôi phục** riêng.',
        # P4 – Cloud/Container
        '### Cloud, Docker & Container\n'
        '- **Container** đóng gói app + phụ thuộc, **chia sẻ kernel** host (nhẹ hơn VM), cô lập bằng '
        '**namespace & cgroups**.\n'
        '- Gia cố: **không chạy privileged**, **least privilege**, **giới hạn tài nguyên** mỗi container, '
        'dùng **image tin cậy & quét lỗ hổng**.\n'
        '- **Secrets** (khoá/mật khẩu): không hard-code/không in log → dùng kho bí mật (Vault/Secrets Manager), xoay vòng.\n'
        '- **IaC** (hạ tầng dưới dạng mã) để tái lập & soát lỗi; **shared responsibility** (khách lo dữ liệu/cấu hình/truy cập).\n'
        '- Rủi ro lộ dữ liệu phổ biến nhất trên cloud = **cấu hình sai** (bucket/kho lưu trữ để công khai).',
    ],

    # ============ Đề 07 – Giám sát, SOC & Ứng phó ============
    'vcs07': [
        # P1 – Prometheus
        '### Prometheus – thu thập & cảnh báo\n'
        '- Mô hình **pull**: Prometheus scrape **metrics** qua HTTP từ các **exporter** (vd node_exporter); '
        '**service discovery** tự tìm target. Lưu cục bộ, **không** làm kho dài hạn.\n'
        '- Kiểu metric: **counter** (chỉ tăng → dùng `rate()`), **gauge** (lên xuống), histogram.\n'
        '- Cảnh báo bằng **PromQL**; mệnh đề **`for: 5m`** buộc điều kiện giữ đủ lâu → chống cảnh báo chớp nhoáng (nhiễu).\n'
        '- Target **ngừng phản hồi scrape** → `up == 0` (cảnh báo target down).\n'
        '- **Alertmanager** khử trùng lặp, gộp, định tuyến và gửi cảnh báo (bản thân Prometheus đánh giá luật).',
        # P2 – Grafana/TICK
        '### Grafana, TICK & quan sát\n'
        '- **Grafana**: trực quan hoá dashboard, cắm nhiều datasource — **không** tự thu thập số liệu.\n'
        '- **TICK stack** (InfluxDB): **T**elegraf thu thập – **I**nfluxDB (TSDB) – **C**hronograf hiển thị – '
        '**K**apacitor xử lý/cảnh báo.\n'
        '- **Observability** = 3 trụ cột: **metrics** (số đo, nhẹ, hợp cảnh báo xu hướng), **logs** '
        '(sự kiện chi tiết, giàu ngữ cảnh, nặng), **traces**.\n'
        '- **Dashboard tốt** ưu tiên **triệu chứng/SLI** người dùng cảm nhận trước (lỗi, độ trễ), rồi mới tới chi tiết hệ thống.\n'
        '- **Retention & downsampling**: giữ dữ liệu bao lâu và gộp mẫu thưa dần → tiết kiệm lưu trữ dài hạn.',
        # P3 – SOC/mạng
        '### Giám sát mối đe dọa cấp mạng\n'
        '- **IDS** phát hiện & cảnh báo (không chặn); **IPS** đặt inline và tự chặn. **SIEM** gom log nhiều nguồn, '
        'tương quan & cảnh báo cho SOC.\n'
        '- **NetFlow/IPFIX**: thông tin luồng (ai nói với ai, bao nhiêu) để phát hiện bất thường.\n'
        '- Phát hiện theo **chữ ký (signature)** = khớp mẫu đã biết (bỏ sót biến thể mới) vs theo **bất thường/anomaly** '
        '(so với **baseline**).\n'
        '- **IoC** (Indicator of Compromise): IP/hash/domain độc để truy tìm & chặn.\n'
        '- Vận hành: **triage** cảnh báo theo ưu tiên; chống **alert fatigue** (gộp, chỉnh ngưỡng, cảnh báo theo triệu chứng); '
        'bảo vệ **quyền truy cập hệ giám sát**; đồng bộ **NTP** để mốc thời gian log khớp nhau.',
        # P4 – SLA/IR
        '### SLA & Ứng phó sự cố\n'
        '- **SLA** cam kết mức dịch vụ. Khả dụng **99,9%/tháng** ≈ **~43 phút** gián đoạn/tháng '
        '(99,99% ≈ ~4,3 phút).\n'
        '- Chỉ số: **MTTD** (tới khi phát hiện), **MTTR** (tới khi khắc phục), **TTM** (tới khi giảm thiểu có hiệu lực).\n'
        '- Vòng đời **NIST SP 800-61**: Chuẩn bị → Phát hiện & Phân tích → **Ngăn chặn (containment)** → Diệt trừ → '
        'Khôi phục → **Hậu sự cố (lessons learned)**.\n'
        '- Khi xử lý: **giữ nguyên bằng chứng (preserve evidence)** trước khi thao tác; làm tròn nghĩa vụ '
        '**truyền thông (communication)** với khách hàng.\n'
        '- **Diễn tập (tabletop/drill)** định kỳ để kiểm thử kế hoạch IR trước khi sự cố thật xảy ra.',
    ],
}
