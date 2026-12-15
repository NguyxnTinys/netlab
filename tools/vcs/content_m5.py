#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Ôn Module 5 – Cyber Security (Kiến trúc Bảo mật & Ứng phó sự cố).
Nguồn: ISO/IEC 27001:2022 & 27002:2022 (iso.org), NIST CSF 2.0, NIST SP 800-61 Rev 3 (2025) & Rev 2,
NIST SP 800-207, SP 800-63B, SP 800-57 Part 1, RFC 8446 (TLS 1.3), RFC 5280 (X.509), RFC 6960 (OCSP),
RFC 6797 (HSTS), RFC 3227, FIRST CVSS v3.1/v4.0 & EPSS, CISA KEV, MITRE ATT&CK, OASIS STIX/TAXII 2.1, FIRST TLP 2.0."""
import jd_lib

GLOSSARY_EXTRA = [
    (('ale', 'aro', 'sle'), 'SLE / ARO / ALE', 'SLE = thiệt hại một lần xảy ra (giá trị tài sản × tỷ lệ phơi nhiễm); ARO = số lần dự kiến xảy ra mỗi năm; ALE = SLE × ARO = thiệt hại kỳ vọng mỗi năm.'),
    (('rủi ro tồn dư', 'residual risk'), 'Rủi ro tồn dư', 'Phần rủi ro còn lại sau khi đã áp dụng biện pháp xử lý; lãnh đạo phải chấp nhận nó một cách có ý thức.'),
    (('jit', 'pam'), 'PAM / JIT', 'PAM = quản lý truy cập đặc quyền (kho mật khẩu, ghi phiên). JIT = chỉ cấp quyền cao trong thời gian ngắn khi cần rồi thu hồi.'),
    (('ocsp',), 'OCSP', 'Giao thức hỏi máy chủ của CA theo thời gian thực: chứng chỉ này còn hiệu lực hay đã bị thu hồi. OCSP stapling = máy chủ web đính kèm sẵn câu trả lời đã ký.'),
    (('hsts',), 'HSTS', 'Header khiến trình duyệt tự ép mọi truy cập tới tên miền đó qua HTTPS trong thời gian max-age, chặn tấn công hạ cấp.'),
    (('forward secrecy', 'pfs'), 'Forward secrecy', 'Mỗi phiên dùng khoá tạm thời (ephemeral) nên dù khoá riêng của server bị lộ sau này, phiên cũ ghi lại vẫn không giải mã được.'),
    (('epss',), 'EPSS', 'Điểm xác suất (0–1) một lỗ hổng sẽ bị khai thác ngoài thực tế trong 30 ngày tới; bổ sung cho CVSS vốn đo mức nghiêm trọng.'),
    (('kev',), 'CISA KEV', 'Danh mục các lỗ hổng đã xác nhận bị khai thác thật, do CISA duy trì; có trong KEV là tín hiệu cần vá ngay.'),
    (('ioc', 'ioa'), 'IOC / IOA', 'IOC = dấu vết sau sự việc (hash, IP, domain). IOA = dấu hiệu hành vi đang diễn ra (vd chuỗi hành động của kẻ tấn công), bền hơn IOC.'),
    (('chain of custody',), 'Chain of custody', 'Hồ sơ ghi ai thu, giữ, chuyển bằng chứng lúc nào, ở đâu để chứng minh bằng chứng không bị sửa đổi.'),
    (('soa', 'statement of applicability'), 'SoA', 'Tuyên bố áp dụng: danh sách biện pháp Annex A được chọn/loại trừ kèm lý do và tình trạng triển khai.'),
]

THEORY = '''
::note 🔑 Giải nghĩa nhanh (đọc 30 giây, không hàn lâm)
- **Tài sản & rủi ro** = biết nhà mình có gì quý (tài sản), ai có thể lấy (đe doạ), cửa nào hở (lỗ hổng) rồi mới quyết định mua khoá nào.
- **IAM** = bảo vệ + sổ ra vào của toà nhà: ai là ai, được vào phòng nào, và ghi lại ai đã vào.
- **PKI/TLS** = giấy chứng minh thư do "công an" (CA) cấp cho website, kèm ổ khoá mã hoá đường truyền.
- **Defense-in-Depth** = nhiều lớp cửa: bảo vệ, cổng, khoá phòng, két sắt; qua một lớp vẫn còn lớp khác.
- **Zero Trust** = không tin ai chỉ vì "đang ở trong toà nhà"; mỗi lần vào phòng đều kiểm tra lại thẻ.
- **IOC** = dấu vân tay/dấu giày kẻ trộm để lại; **TTP** = thói quen, cách thức hành động của kẻ trộm (khó đổi hơn).
- **Incident Response** = quy trình chữa cháy: chuẩn bị, phát hiện, dập lửa, khôi phục, rút kinh nghiệm.
- **ISO 27001 / NIST CSF / ATT&CK** = ba cuốn "sách": hệ thống quản lý (làm gì để quản trị), khung chức năng (có đủ việc chưa), bản đồ kỹ thuật kẻ tấn công (chúng làm gì).
::

### Mục 1 – Quản trị tài sản & rủi ro
Thứ tự đúng: **kiểm kê tài sản → phân loại → đánh giá rủi ro → xử lý → theo dõi**. Không biết mình có gì thì không bảo vệ được.

- **Bộ ba CIA**: Confidentiality (bí mật), Integrity (toàn vẹn), Availability (sẵn sàng). Mỗi tài sản được chấm theo từng yếu tố.
- **Phân loại dữ liệu** (vd: Công khai / Nội bộ / Mật / Tuyệt mật) quyết định mức bảo vệ, mã hoá, ai được xem.
- **Rủi ro = Khả năng xảy ra × Tác động** (đe doạ khai thác lỗ hổng trên tài sản).

| Phương pháp | Đầu ra | Khi nào dùng |
|---|---|---|
| Định tính | Ma trận 5×5: Thấp/Trung bình/Cao | Nhanh, chưa đủ số liệu |
| Định lượng | Số tiền: SLE, ALE | Cần biện minh ngân sách |

- **SLE** = Giá trị tài sản (AV) × Tỷ lệ phơi nhiễm (EF). **ALE** = SLE × **ARO** (số lần xảy ra/năm).
- Ví dụ: AV = 2 tỷ, EF = 40%, ARO = 0,5 → SLE = 800 triệu, ALE = 400 triệu/năm. Biện pháp đáng làm khi chi phí/năm thấp hơn mức giảm ALE.

| Cách xử lý | Ý nghĩa | Ví dụ |
|---|---|---|
| Giảm (mitigate) | Thêm biện pháp kiểm soát | Bật MFA, vá lỗi |
| Chuyển (transfer) | Chia sẻ tổn thất | Mua bảo hiểm an ninh mạng, thuê ngoài |
| Tránh (avoid) | Dừng hoạt động gây rủi ro | Ngừng dịch vụ FTP công khai |
| Chấp nhận (accept) | Biết và chịu rủi ro, có phê duyệt | Rủi ro thấp, chi phí xử lý cao hơn thiệt hại |

- **Rủi ro tồn dư** = phần còn lại sau xử lý; chủ sở hữu rủi ro (risk owner) phải ký chấp nhận.
- **Sổ đăng ký rủi ro (risk register)**: mã rủi ro, tài sản, đe doạ, mức, chủ sở hữu, cách xử lý, hạn, trạng thái; cập nhật định kỳ.

### Mục 2 – IAM (quản lý danh tính và truy cập)
**AAA**: Authentication (xác thực) → Authorization (ủy quyền) → Accounting/Auditing (ghi vết, kiểm toán). Định danh (identification) là bước khai "tôi là ai".

| Mức MFA | Ví dụ | Chống phishing? |
|---|---|---|
| Yếu | SMS OTP, email OTP | Không (lộ khi bị lừa/SIM swap) |
| Trung bình | TOTP, push duyệt | Hạn chế (bị relay, MFA fatigue) |
| Mạnh | **FIDO2/WebAuthn, passkey**, thẻ thông minh PKI | **Có** (gắn với tên miền thật nên trang giả không dùng được) |

- NIST SP 800-63B: AAL3 yêu cầu bộ xác thực phần cứng dùng khoá mật mã, chống phishing.
- **SSO** một lần đăng nhập cho nhiều ứng dụng. **SAML 2.0** (XML, doanh nghiệp/web cũ), **OIDC** (lớp danh tính trên OAuth 2.0, JSON/JWT, hiện đại). OAuth 2.0 tự nó chỉ là **ủy quyền**, không phải xác thực.
- **RBAC**: quyền theo vai trò (Kế toán). **ABAC**: quyền theo thuộc tính (phòng ban, giờ, thiết bị, mức nhạy cảm) – linh hoạt hơn.
- **Least privilege**: chỉ cấp quyền tối thiểu để làm việc. **PAM**: kho mật khẩu quản trị, ghi lại phiên. **JIT**: cấp quyền cao có thời hạn khi có yêu cầu được duyệt.
- **Vòng đời Joiner–Mover–Leaver**: vào (cấp quyền), chuyển (thu quyền cũ, cấp quyền mới), nghỉ (khoá ngay). Lỗi kinh điển: "privilege creep" khi chuyển phòng mà giữ quyền cũ.
- **Rà soát quyền định kỳ (access recertification)**: chủ sở hữu hệ thống xác nhận từng quyền, nhất là tài khoản đặc quyền, tài khoản dịch vụ, tài khoản mồ côi.

### Mục 3 – Mật mã ứng dụng
| Loại | Khoá | Dùng để | Ví dụ |
|---|---|---|---|
| Đối xứng | 1 khoá chung | Mã hoá khối lượng dữ liệu lớn, nhanh | AES-128/256 |
| Bất đối xứng | Cặp công khai/riêng | Trao đổi khoá, chữ ký, chứng chỉ | RSA, ECDSA, ECDH |

| Công cụ | Có khoá? | Bảo đảm | Ghi chú |
|---|---|---|---|
| Hash (SHA-256) | Không | Toàn vẹn (phát hiện thay đổi) | Ai cũng tính lại được |
| MAC / HMAC | Khoá bí mật chung | Toàn vẹn + xác thực nguồn | Hai bên cùng biết khoá nên không chống chối bỏ |
| Chữ ký số | Khoá riêng ký, khoá công khai kiểm | Toàn vẹn + xác thực + **không chối bỏ** | Dùng trong chứng chỉ, ký mã |

- **Băm mật khẩu**: dùng hàm cố ý chậm, tốn bộ nhớ: **Argon2id**, **bcrypt**, scrypt, PBKDF2; luôn có **salt** ngẫu nhiên riêng từng người để chống bảng rainbow và hai người cùng mật khẩu ra hai hash khác nhau. Không dùng SHA-256 trần hay MD5 cho mật khẩu.
- **AEAD** (AES-GCM, ChaCha20-Poly1305): vừa mã hoá vừa xác thực toàn vẹn; AES-CBC không có MAC dễ bị padding oracle nếu cấu hình sai.
- Độ dài khuyến nghị (SP 800-57/800-131A): AES-128 trở lên, **RSA ≥ 2048 bit** (3072 cho dài hạn), ECC P-256 trở lên, SHA-256 trở lên; SHA-1, MD5, 3DES, RC4 đã lỗi thời.
- **Quản lý khoá**: sinh bằng bộ sinh ngẫu nhiên an toàn, lưu trong **HSM/KMS** (khoá riêng không rời thiết bị), phân tách nhiệm vụ, **xoay vòng** theo vòng đời (cryptoperiod), thu hồi/huỷ khi lộ. Không nhúng khoá vào mã nguồn.

### Mục 4 – PKI & TLS
- **CA** (Certificate Authority) ký chứng chỉ; **RA** (Registration Authority) xác minh danh tính người xin. Chuỗi tin cậy: **Root CA** (ngoại tuyến, nằm trong kho tin cậy) → **Intermediate CA** → **chứng chỉ máy chủ (leaf)**. Máy chủ phải gửi kèm intermediate.
- **X.509 (RFC 5280)** có: Subject, Issuer, thời hạn (notBefore/notAfter), khoá công khai, chữ ký. Phần mở rộng quan trọng: **SAN** (danh sách tên hợp lệ; trình duyệt dùng SAN, CN không còn đủ), **KeyUsage/ExtendedKeyUsage** (được ký, mã hoá khoá, server auth, client auth), **BasicConstraints** (CA:TRUE/FALSE).

| Thu hồi | Cách hoạt động | Nhược điểm |
|---|---|---|
| CRL | Danh sách số seri bị thu hồi, tải về định kỳ | Lớn, cập nhật chậm |
| OCSP | Hỏi CA theo từng chứng chỉ | Chậm, lộ lịch sử duyệt web cho CA |
| OCSP stapling | Server đính kèm sẵn phản hồi OCSP đã ký trong handshake | Cần cấu hình; giải quyết hai nhược điểm trên |

| | TLS 1.2 | TLS 1.3 (RFC 8446) |
|---|---|---|
| Số vòng handshake | 2-RTT | **1-RTT** (có 0-RTT resumption, rủi ro replay) |
| Trao đổi khoá | RSA hoặc (EC)DHE | Chỉ (EC)DHE tạm thời → **luôn có forward secrecy** |
| Mã hoá | Có cả CBC, RC4 (cũ) | Chỉ **AEAD** (AES-GCM, ChaCha20-Poly1305) |
| Mã hoá handshake | Certificate gửi rõ | Certificate được mã hoá |

```seq
actors: C=Client | S=Server
# TLS 1.3 handshake (1-RTT)
C -> S : ClientHello (versions, cipher suites, key_share ECDHE)
S --> C : ServerHello (key_share) + {EncryptedExtensions, Certificate, CertificateVerify, Finished}
C -> S : {Finished} rồi gửi dữ liệu ứng dụng
why: Hai bên cùng tính khoá phiên từ ECDHE; phần sau ServerHello đã được mã hoá. Khoá tạm thời bị huỷ nên có forward secrecy.
```

- **HSTS** (`Strict-Transport-Security: max-age=31536000; includeSubDomains`) ép trình duyệt chỉ dùng HTTPS, chống hạ cấp/SSL stripping. **mTLS**: cả client cũng xuất trình chứng chỉ (API nội bộ, service mesh, Zero Trust).
- **Lỗi chứng chỉ thường gặp**: hết hạn; tên không khớp SAN; thiếu intermediate (`unable to get local issuer certificate`); tự ký/CA không tin cậy; bị thu hồi; đồng hồ máy lệch.

```term
title: Admin — kiểm tra chứng chỉ máy chủ bằng openssl s_client
prompt: admin@ops:~$
> openssl s_client -connect app.example.com:443 -servername app.example.com </dev/null 2>/dev/null | openssl x509 -noout -subject -issuer -dates -ext subjectAltName
subject=CN = app.example.com
issuer=C = US, O = Example CA, CN = Example Issuing CA 1
notBefore=Aug  4 08:00:00 2026 GMT
~notAfter=Nov  2 08:00:00 2026 GMT
X509v3 Subject Alternative Name:
    DNS:app.example.com, DNS:www.example.com
!! Hôm nay là 16/12/2026 nên **notAfter đã qua** → chứng chỉ hết hạn. SAN chỉ có 2 tên; nếu truy cập `api.example.com` bằng chứng chỉ này sẽ báo sai tên.
> openssl s_client -connect app.example.com:443 -servername app.example.com </dev/null 2>&1 | grep -E "verify|Verification|Verify return"
depth=0 CN = app.example.com
~verify error:num=10:certificate has expired
~Verification error: certificate has expired
~Verify return code: 10 (certificate has expired)
!! Mã **10** = hết hạn. Khác với mã **20** (`unable to get local issuer certificate`: thiếu intermediate) và mã **18/19** (tự ký / chuỗi tự ký).
= Quy trình: lấy chứng chỉ → đọc subject/issuer/ngày/SAN → đọc verify return code → gia hạn hoặc sửa chuỗi.
```

### Mục 5 – Kiến trúc phòng thủ nhiều lớp & Zero Trust
**Defense-in-Depth**: không tin một biện pháp duy nhất; mỗi lớp bù cho lớp kia.

| Lớp | Ví dụ biện pháp |
|---|---|
| Vật lý | Khoá, thẻ ra vào, camera, phòng máy |
| Mạng | Tường lửa, phân đoạn VLAN, IPS, VPN |
| Host/Endpoint | Hardening, EDR, vá lỗi, mã hoá ổ đĩa |
| Ứng dụng | WAF, kiểm tra đầu vào, SAST/DAST |
| Dữ liệu | Mã hoá, DLP, sao lưu, phân quyền |
| Con người & quy trình | Đào tạo, chính sách, diễn tập |

- **Phân đoạn mạng** (VLAN, DMZ) chia vùng để hạn chế lan truyền. **Micro-segmentation** đi xa hơn: chính sách theo từng workload/ứng dụng, ngay cả giữa hai VM cùng mạng.
- **Zero Trust (NIST SP 800-207)**: "không tin ngầm vị trí mạng", xác thực và ủy quyền từng yêu cầu theo danh tính, thiết bị, ngữ cảnh. Thành phần: **Policy Engine (PE)** ra quyết định cho phép/từ chối, **Policy Administrator (PA)** thiết lập/ngắt phiên (PE + PA = **Policy Decision Point**), **Policy Enforcement Point (PEP)** là cổng thực thi chặn hoặc mở kết nối.
- **Assume breach**: thiết kế như thể kẻ tấn công đã ở trong; vì vậy cần giám sát, phân đoạn, quyền tối thiểu, và khả năng phát hiện/khôi phục.

```topo
# Zero Trust (SP 800-207) – luồng quyết định
🧑‍💻 Subject ; người dùng + thiết bị
🚪 PEP ; Policy Enforcement Point – cổng thực thi
🧠 PE + PA ; Policy Decision Point – quyết định và cấp phiên
🗄️ Resource ; ứng dụng/dữ liệu
-- yêu cầu truy cập | Subject | PEP
-- hỏi chính sách | PEP | PE + PA
-- phiên được cấp | PEP | Resource
= Mọi yêu cầu đều đi qua PEP; PEP không tự quyết mà hỏi PDP (PE + PA).
```

### Mục 6 – Quản lý lỗ hổng
```steps
# Vòng đời quản lý lỗ hổng
Phát hiện (quét, pentest, thông báo nhà cung cấp, threat intel)
Đánh giá (xác nhận, CVSS, ngữ cảnh tài sản)
Ưu tiên (EPSS, KEV, mức quan trọng tài sản, có bị lộ ra Internet không)
Khắc phục (vá, cấu hình, gỡ bỏ) || Biện pháp bù trừ khi chưa vá được (WAF rule, cô lập, tắt tính năng)
Xác minh (quét lại, kiểm thử)
Báo cáo & cải tiến
```

- **CVE** = mã định danh một lỗ hổng cụ thể (CVE-năm-số). **CWE** = loại điểm yếu (vd CWE-79 XSS, CWE-89 SQL injection). Một CWE có nhiều CVE.
- **CVSS** đo **mức nghiêm trọng**, không phải rủi ro thật. Điểm: 0,1–3,9 Low; 4,0–6,9 Medium; 7,0–8,9 High; 9,0–10,0 Critical.

| | CVSS v3.1 | CVSS v4.0 |
|---|---|---|
| Nhóm chỉ số | Base, Temporal, Environmental | Base, **Threat**, Environmental, **Supplemental** |
| Cách gọi điểm | Điểm Base thường dùng | CVSS-B, CVSS-BT, CVSS-BE, CVSS-BTE |
| Mới | Scope (Changed/Unchanged) | **Attack Requirements (AT)**, tác động hệ thống phụ thuộc (Subsequent System), User Interaction chia None/Passive/Active |

- **EPSS** (FIRST): xác suất bị khai thác trong 30 ngày tới (0–1). **CISA KEV**: danh mục lỗ hổng đã bị khai thác thật. Ưu tiên nên kết hợp: CVSS (độ nặng) + EPSS/KEV (khả năng thực tế) + giá trị tài sản.
- **Quét có xác thực** (credentialed): đăng nhập vào host, thấy gói/phiên bản/cấu hình → ít dương tính giả. **Không xác thực**: nhìn như kẻ tấn công từ ngoài, thấy ít hơn.
- **SLA vá theo mức** (ví dụ tham khảo, mỗi tổ chức tự đặt): Critical/KEV 7 ngày hoặc ít hơn, High 30 ngày, Medium 90 ngày. **Ngoại lệ** phải có phê duyệt, thời hạn, và **biện pháp bù trừ**.

### Mục 7 – IOC & Threat Intelligence
- **IOC** (Indicator of Compromise) là dấu vết kỹ thuật cụ thể: hash tệp, IP, tên miền, URL, tên mutex, khoá registry. **IOA/TTP** mô tả **hành vi** (kỹ thuật tấn công).

| Tầng Pyramid of Pain (David Bianco) | Kẻ tấn công đổi thế nào? |
|---|---|
| Hash | Rất dễ (sửa 1 byte) |
| Địa chỉ IP | Dễ |
| Tên miền | Đơn giản |
| Dấu vết mạng/host (User-Agent, mutex) | Phiền toái |
| Công cụ | Khó |
| **TTP** | **Rất khó** (phải đổi cách hành động) |

- **Chia sẻ**: **STIX 2.1** là ngôn ngữ mô tả (indicator, malware, attack-pattern), **TAXII 2.1** là giao thức vận chuyển, **MISP** là nền tảng chia sẻ mã nguồn mở.
- **TLP 2.0** (FIRST) giới hạn phạm vi chia sẻ: TLP:RED (chỉ người nhận trực tiếp), TLP:AMBER+STRICT, TLP:AMBER, TLP:GREEN, TLP:CLEAR (công khai).
- **Hạn chế IOC**: mau hết hạn (IP dùng chung/CDN, hash đổi liên tục), dương tính giả, chỉ bắt được cái đã biết. Phải kèm ngữ cảnh, độ tin cậy, thời hạn và săn tìm theo hành vi.

```term
title: SOC analyst — kiểm tra IOC trong log và trên host
prompt: soc@web01:~$
> grep -c "203.0.113.45" /var/log/nginx/access.log
37
!! 37 dòng log có IP nghi vấn (IOC loại IP). Chưa kết luận bị xâm nhập: mới chỉ biết có kết nối.
> grep "203.0.113.45" /var/log/nginx/access.log | awk '{print $4, $7, $9}' | head -3
[16/Dec/2026:02:11:08 POST /upload.php 200
[16/Dec/2026:02:11:41 GET /uploads/x.php?cmd=id 200
[16/Dec/2026:02:12:15 GET /uploads/x.php?cmd=whoami 200
~/uploads/x.php?cmd=id trả về 200
!! POST tệp lên `/upload.php` rồi gọi `/uploads/x.php?cmd=...` trả 200 → rất giống **web shell** (kỹ thuật, không chỉ IP).
> sha256sum /var/www/html/uploads/x.php
9f2b6c0e1a7d4b83c5e0f9a1d2c3b4a5968778695a4b3c2d1e0f9a8b7c6d5e4f  /var/www/html/uploads/x.php
> grep -c 9f2b6c0e1a7d4b83c5e0f9a1d2c3b4a5968778695a4b3c2d1e0f9a8b7c6d5e4f /opt/intel/ioc_hashes.txt
1
~Hash khớp danh sách IOC
!! Hash trùng IOC đã biết → xác nhận. Nhưng nếu hash **không** khớp thì vẫn chưa thể nói sạch: kẻ tấn công chỉ cần sửa 1 byte (tầng thấp nhất của Pyramid of Pain).
= Quy trình: tìm IOC trong log → xác định hành vi → băm tệp so với intel → mở sự cố, không chỉ chặn IP.
```

### Mục 8 – Incident Response (ứng phó sự cố)
- **NIST SP 800-61 Rev 3** (tháng 4/2025) thay Rev 2; gắn việc ứng phó với **NIST CSF 2.0**: Govern, Identify, Protect (chuẩn bị, giảm rủi ro) và Detect, Respond, Recover (xử lý sự cố), cộng cải tiến liên tục. Rev 3 không còn bốn pha tuyến tính, coi IR là một phần quản trị rủi ro.
- **Vòng đời Rev 2** (vẫn dùng rộng rãi để học):

```steps
# Vòng đời IR theo NIST SP 800-61 Rev 2
Chuẩn bị (chính sách, đội IR, công cụ, huấn luyện, playbook)
Phát hiện & Phân tích (cảnh báo, xác nhận, phân loại mức độ, xác định phạm vi)
Ngăn chặn (cô lập) || Diệt trừ (xoá mã độc, vá, đổi mật khẩu) || Khôi phục (đưa hệ thống về, theo dõi)
Hoạt động hậu sự cố (họp rút kinh nghiệm, báo cáo, cải tiến)
```

- **Phân loại mức độ** theo tác động nghiệp vụ, dữ liệu bị ảnh hưởng, phạm vi (vd P1 nghiêm trọng đến P4 thấp) để quyết định nguồn lực và leo thang.
- **Bằng chứng**: **chain of custody** ghi ai, khi nào, ở đâu, đã làm gì với bằng chứng; băm (hash) bản sao để chứng minh không bị sửa; làm việc trên **bản sao pháp y**.
- **Thứ tự thu thập theo độ biến động (RFC 3227)**: thanh ghi/bộ nhớ đệm → bảng định tuyến, ARP, tiến trình, thống kê kernel, **RAM** → hệ thống tệp tạm → **đĩa** → log từ xa/giám sát → cấu hình vật lý, topology → phương tiện lưu trữ lưu trữ dài hạn.
- **Playbook**: kịch bản từng bước cho loại sự cố (ransomware, lộ tài khoản, web shell) với người phụ trách, điều kiện leo thang, lệnh/công cụ. **Bài học kinh nghiệm**: họp trong vài ngày sau sự cố, không đổ lỗi, ra hành động có chủ sở hữu và hạn.

```term
title: IR analyst — điều tra theo playbook web shell
prompt: ir@web01:~$
> sudo ss -tnp | grep ESTAB | grep 203.0.113.45
ESTAB 0 0 10.0.5.20:51844 203.0.113.45:4444 users:(("php-fpm8.2",pid=2211,fd=7))
~users:(("php-fpm8.2",pid=2211,fd=7))
!! Tiến trình `php-fpm` đang giữ kết nối ra cổng lạ 4444 → reverse shell. **Thu thập dữ liệu biến động (kết nối, tiến trình, RAM) trước**, khi chưa tắt máy.
> sudo ps -o pid,ppid,user,etime,cmd -p 2211
  PID  PPID USER     ELAPSED CMD
 2211   890 www-data   03:12 php-fpm: pool www
> sudo sha256sum /var/www/html/uploads/x.php > /evidence/x.php.sha256
!! Lưu hash để phục vụ chain of custody, rồi sao chép tệp sang chỗ chỉ đọc.
> sudo iptables -I OUTPUT -d 203.0.113.45 -j DROP
!! **Ngăn chặn** bằng cách chặn kết nối ra mà không tắt máy (giữ RAM). Sau đó mới diệt trừ: xoá web shell, vá lỗ hổng tải lên, đổi khoá.
= Thứ tự: thu bằng chứng biến động → ngăn chặn → diệt trừ → khôi phục → rút kinh nghiệm.
```

### Mục 9 – Khung chuẩn (ISO 27001, NIST CSF, ATT&CK)
- **ISO/IEC 27001:2022**: yêu cầu cho **ISMS** (hệ thống quản lý an toàn thông tin), có thể được chứng nhận. Điều khoản bắt buộc **4–10**: 4 Bối cảnh tổ chức, 5 Lãnh đạo, 6 Hoạch định (đánh giá & xử lý rủi ro), 7 Hỗ trợ, 8 Vận hành, 9 Đánh giá hiệu năng (giám sát, đánh giá nội bộ, soát xét của lãnh đạo), 10 Cải tiến. Tư duy **PDCA** (Plan–Do–Check–Act).
- **Annex A (2022): 93 biện pháp** chia **4 nhóm**: Tổ chức (37), Con người (8), Vật lý (14), Công nghệ (34). Tổ chức lập **SoA** (Tuyên bố áp dụng) nêu biện pháp nào áp dụng/loại trừ và vì sao. **ISO/IEC 27002:2022** là hướng dẫn chi tiết cách triển khai (không dùng để chứng nhận).
- **NIST CSF 2.0** (2024) có **6 chức năng**: **Govern** (mới), Identify, Protect, Detect, Respond, Recover. Là khung tự nguyện, mô tả kết quả cần đạt, không yêu cầu chứng nhận.
- **MITRE ATT&CK**: cơ sở tri thức về hành vi kẻ tấn công: **tactic** (mục tiêu, "tại sao") → **technique** (cách, "như thế nào", T1566) → **sub-technique** (chi tiết, T1566.001). **ATT&CK Navigator** tô màu ma trận để thấy độ phủ phát hiện.

| Tactic (ID) | Ví dụ technique | Cách phát hiện/giảm thiểu |
|---|---|---|
| Initial Access (TA0001) | T1566 Phishing; T1190 Exploit Public-Facing Application | Lọc email, WAF, vá |
| Execution (TA0002) | T1059.001 PowerShell | Script block logging, AMSI |
| Persistence (TA0003) | T1053 Scheduled Task/Job; T1547.001 Registry Run Keys | Giám sát tác vụ, registry |
| Credential Access (TA0006) | T1003.001 LSASS Memory | EDR, Credential Guard |
| Lateral Movement (TA0008) | T1021.001 Remote Desktop Protocol | Phân đoạn, MFA, giám sát RDP |
| Exfiltration (TA0010) | T1041 Exfiltration Over C2 Channel | Giám sát lưu lượng ra, DLP |
| Impact (TA0040) | T1486 Data Encrypted for Impact | Sao lưu bất biến, EDR |

| Khung | Bản chất | Dùng để |
|---|---|---|
| ISO 27001 | Yêu cầu hệ thống quản lý, chứng nhận được | Chứng minh với khách hàng/đối tác |
| ISO 27002 | Hướng dẫn biện pháp | Triển khai Annex A |
| NIST CSF 2.0 | Khung kết quả theo chức năng | Đánh giá mức trưởng thành, giao tiếp với lãnh đạo |
| MITRE ATT&CK | Kiến thức đối thủ | Phân tích phát hiện, red/purple team, threat hunting |

### 🖥️ Xem giao diện & thực hành
- [MITRE ATT&CK Navigator](https://mitre-attack.github.io/attack-navigator/) – tô ma trận ATT&CK trực tuyến, miễn phí.
- [CISA KEV Catalog](https://www.cisa.gov/known-exploited-vulnerabilities-catalog) và [FIRST EPSS](https://www.first.org/epss/) – tra cứu thực tế.
- [CVSS v4.0 Calculator (FIRST)](https://www.first.org/cvss/calculator/4.0) – tự tính điểm.
- [NIST CSF 2.0](https://www.nist.gov/cyberframework) và [SP 800-61 Rev 3](https://csrc.nist.gov/pubs/sp/800/61/r3/final).
- Lab: dùng `openssl s_client` với chính server thử nghiệm của bạn; thử [MISP](https://www.misp-project.org/) trong máy ảo.

> Nguồn: ISO/IEC 27001:2022 (iso.org); NIST CSF 2.0; NIST SP 800-61 Rev 3; SP 800-207; SP 800-63B; SP 800-57; RFC 8446, 5280, 6960, 6797, 3227; FIRST CVSS v4.0 và EPSS; CISA KEV; MITRE ATT&CK; OASIS STIX/TAXII 2.1; FIRST TLP 2.0.
'''

PARTS = [
    ('Mục 1 – Quản trị tài sản & rủi ro', [
        ('M5 · Kiểm kê tài sản · Nhận biết',
         'Vì sao **kiểm kê tài sản** (asset inventory) được coi là bước đầu tiên của quản trị rủi ro an ninh thông tin?',
         ['Không biết tổ chức đang có tài sản nào thì không thể đánh giá, bảo vệ hay giám sát chúng',
          'Danh sách tài sản là căn cứ duy nhất để mua bản quyền phần mềm và tính khấu hao hằng năm',
          'Danh sách tài sản giúp kiểm toán viên tài chính đối chiếu sổ sách mà không liên quan tới an ninh',
          'Danh sách tài sản chỉ cần cho thiết bị mạng, còn dữ liệu và con người đã có quy trình riêng'],
         0,
         {'ok': 'Rủi ro được xác định trên từng tài sản (đe doạ nào, lỗ hổng nào, tác động ra sao). Thiếu kiểm kê thì có thiết bị, ứng dụng, dữ liệu không ai biết, không được vá, không được giám sát, nên tạo điểm mù (shadow IT).',
          'B': 'Quản lý bản quyền và khấu hao là mục đích phụ của kiểm kê tài chính. Với an ninh, mục tiêu chính là biết cái gì cần bảo vệ và ở mức nào, nên đây không phải lý do cốt lõi.',
          'C': 'Đối chiếu sổ sách là việc của kế toán. Kiểm kê tài sản an ninh còn gồm dữ liệu, dịch vụ đám mây, tài khoản, nên phạm vi rộng hơn nhiều và phục vụ đánh giá rủi ro.',
          'D': 'Phạm vi tài sản theo ISO 27001 gồm thông tin, phần mềm, phần cứng, dịch vụ, con người và cơ sở vật chất. Giới hạn ở thiết bị mạng sẽ bỏ sót dữ liệu quan trọng nhất.'}),
        ('M5 · Bộ ba CIA · Nhận biết',
         'Ở góc độ kiến trúc bảo mật, một cơ sở dữ liệu bệnh án bị nhân viên không có thẩm quyền mở xem. Yếu tố nào trong bộ ba **CIA** bị vi phạm trực tiếp?',
         ['**Confidentiality** (tính bí mật) vì thông tin bị người không được phép truy cập',
          '**Integrity** (tính toàn vẹn) vì nội dung bệnh án có thể bị sửa đổi không ghi nhận',
          '**Availability** (tính sẵn sàng) vì dịch vụ không còn phục vụ được người dùng hợp lệ',
          '**Non-repudiation** (chống chối bỏ) vì không chứng minh được ai đã thực hiện thao tác'],
         0,
         {'ok': 'Việc xem thông tin khi không có thẩm quyền là vi phạm tính bí mật, kể cả khi dữ liệu không bị sửa hay xoá. Cách bảo vệ là phân quyền, mã hoá, phân loại dữ liệu và ghi log truy cập.',
          'B': 'Toàn vẹn bị vi phạm khi dữ liệu bị thay đổi trái phép. Ở đây chỉ có hành vi xem, chưa có bằng chứng nội dung bị sửa, nên đây không phải yếu tố bị vi phạm trực tiếp.',
          'C': 'Sẵn sàng bị ảnh hưởng khi hệ thống không truy cập được (DDoS, ransomware). Hệ thống vẫn chạy bình thường nên yếu tố này không bị vi phạm.',
          'D': 'Chống chối bỏ là thuộc tính mở rộng (thường đạt bằng chữ ký số, log), không nằm trong ba chữ cái của CIA. Việc xem trái phép trước hết là vấn đề bí mật.'}),
        ('M5 · Công thức rủi ro · Thông hiểu',
         'Trong đánh giá rủi ro của doanh nghiệp, vì sao **rủi ro = khả năng xảy ra × tác động**, chứ không chỉ nhìn vào độ nghiêm trọng của lỗ hổng?',
         ['Lỗ hổng nghiêm trọng nhưng ít khả năng bị khai thác hoặc trên tài sản vô giá trị vẫn có thể là rủi ro thấp',
          'Vì tác động luôn được tính bằng điểm CVSS, còn khả năng xảy ra luôn được lấy cố định bằng một',
          'Vì công thức này do ISO 27001 quy định bắt buộc và mọi tổ chức phải dùng đúng một thang điểm',
          'Vì khả năng xảy ra chỉ phụ thuộc vào đe doạ bên ngoài, còn tác động chỉ phụ thuộc đe doạ nội bộ'],
         0,
         {'ok': 'Rủi ro phản ánh khả năng một đe doạ khai thác lỗ hổng cộng với hậu quả lên tài sản. Một lỗ hổng điểm cao nằm trong máy thử nghiệm cô lập thì rủi ro thấp hơn lỗ hổng trung bình trên máy chủ thanh toán nối Internet.',
          'B': 'CVSS đo mức nghiêm trọng kỹ thuật, không phải toàn bộ tác động kinh doanh. Khả năng xảy ra cũng thay đổi theo ngữ cảnh chứ không cố định bằng một.',
          'C': 'ISO 27001 yêu cầu có phương pháp đánh giá rủi ro nhất quán và lặp lại được nhưng không áp đặt một công thức hay thang điểm duy nhất cho mọi tổ chức.',
          'D': 'Cả khả năng lẫn tác động đều chịu ảnh hưởng của nhiều yếu tố (lỗ hổng, biện pháp sẵn có, giá trị tài sản). Chia theo nguồn bên ngoài hay nội bộ không phải cách tách đúng.'}),
        ('M5 · Xử lý rủi ro · Thông hiểu',
         'Trong quản trị an ninh doanh nghiệp, công ty mua **bảo hiểm an ninh mạng** để bù đắp thiệt hại nếu bị tấn công. Đây là phương án xử lý rủi ro nào?',
         ['**Chuyển giao rủi ro** (transfer): chia sẻ phần tổn thất tài chính cho bên thứ ba',
          '**Giảm thiểu rủi ro** (mitigate): giảm khả năng xảy ra hoặc tác động bằng biện pháp kỹ thuật',
          '**Tránh rủi ro** (avoid): ngừng hẳn hoạt động hoặc dịch vụ tạo ra rủi ro',
          '**Chấp nhận rủi ro** (accept): ghi nhận và chịu rủi ro với sự phê duyệt của lãnh đạo'],
         0,
         {'ok': 'Bảo hiểm và thuê ngoài chuyển một phần hậu quả tài chính sang bên khác nhưng không loại bỏ khả năng bị tấn công, và trách nhiệm pháp lý, uy tín vẫn thuộc về tổ chức.',
          'B': 'Giảm thiểu là thêm biện pháp làm rủi ro nhỏ đi như MFA, vá lỗi, phân đoạn mạng. Bảo hiểm không giảm khả năng hay mức độ sự cố nên không thuộc nhóm này.',
          'C': 'Tránh rủi ro là dừng hoạt động gây ra rủi ro, chẳng hạn gỡ dịch vụ FTP công khai. Công ty vẫn tiếp tục hoạt động như cũ nên chưa phải tránh.',
          'D': 'Chấp nhận là quyết định chịu rủi ro mà không làm gì thêm, có ký duyệt. Mua bảo hiểm là hành động chủ động chia sẻ tổn thất nên khác với chấp nhận.'}),
        ('M5 · ALE · Vận dụng',
         'Máy chủ có giá trị tài sản (AV) **3 tỷ đồng**, tỷ lệ phơi nhiễm (EF) **20%**, dự kiến xảy ra sự cố **0,5 lần/năm** (ARO). Một biện pháp có chi phí **250 triệu/năm** làm ARO còn **0,1**. Kết luận nào đúng?',
         ['ALE ban đầu 300 triệu, sau biện pháp còn 60 triệu; giảm 240 triệu nhỏ hơn chi phí 250 triệu nên chưa đáng đầu tư',
          'ALE ban đầu 300 triệu, sau biện pháp còn 60 triệu; giảm 240 triệu gần bằng chi phí nên đáng đầu tư',
          'ALE ban đầu 600 triệu, sau biện pháp còn 120 triệu; giảm 480 triệu lớn hơn chi phí nên rất đáng đầu tư',
          'ALE ban đầu 1,5 tỷ, sau biện pháp còn 300 triệu; giảm 1,2 tỷ lớn hơn chi phí nên rất đáng đầu tư'],
         0,
         {'ok': 'SLE = 3 tỷ × 20% = 600 triệu. ALE trước = SLE × ARO = 600 × 0,5 = 300 triệu/năm; sau = 600 × 0,1 = 60 triệu/năm. Giá trị biện pháp = 300 - 60 - 250 = -10 triệu, tức tiết kiệm 240 triệu thấp hơn chi phí 250 triệu, về tài chính chưa đáng (có thể cân nhắc yếu tố tuân thủ).',
          'B': 'Số liệu ALE đúng nhưng kết luận sai: mức giảm 240 triệu thấp hơn chi phí 250 triệu, nên giá trị ròng âm 10 triệu chứ không đáng đầu tư.',
          'C': 'Nhầm SLE với ALE: 600 triệu là SLE của một lần sự cố. ALE phải nhân thêm ARO nên 300 triệu trước và 60 triệu sau chứ không phải 600 và 120.',
          'D': 'Nhầm ALE bằng giá trị tài sản nhân ARO mà bỏ qua EF. Thiệt hại mỗi lần chỉ là 20% giá trị tài sản chứ không phải toàn bộ.'}),
        ('M5 · Sổ đăng ký rủi ro · Phân tích',
         'Trong quản trị an ninh doanh nghiệp, trích **sổ đăng ký rủi ro**: `R-07 | Máy chủ HR | Inherent: Cao | Biện pháp: MFA + EDR | Residual: Trung bình | Owner: (trống) | Xử lý: Giảm | Hạn: (trống)`. Điểm yếu lớn nhất của dòng này là gì?',
         ['Rủi ro tồn dư Trung bình chưa có chủ sở hữu và hạn xử lý nên không ai chịu trách nhiệm chấp nhận hay giảm thêm',
          'Biện pháp MFA và EDR không được dùng để xử lý rủi ro nên phải đổi sang phương án chuyển giao',
          'Rủi ro tồn dư không bao giờ được ghi vào sổ, chỉ ghi rủi ro gốc (inherent) ban đầu',
          'Mức Trung bình bắt buộc phải về Thấp thì mới được ghi nhận vào sổ đăng ký rủi ro'],
         0,
         {'ok': 'Sổ rủi ro phải có chủ sở hữu (risk owner), biện pháp, mức tồn dư và hạn. Ở đây tồn dư còn Trung bình mà không có owner hay hạn, nên không ai ký chấp nhận hoặc cam kết giảm thêm, đúng yêu cầu ISO 27001 về phê duyệt rủi ro tồn dư.',
          'B': 'MFA và EDR là biện pháp kỹ thuật giảm khả năng bị chiếm tài khoản và phát hiện mã độc, nên phương án Giảm là phù hợp. Không cần đổi sang chuyển giao.',
          'C': 'Sổ đăng ký rủi ro nên ghi cả mức gốc và mức tồn dư để thấy hiệu quả biện pháp. Không ghi tồn dư sẽ không biết còn rủi ro nào cần chấp nhận.',
          'D': 'Mức tồn dư được phép khác Thấp nếu lãnh đạo đã chấp nhận theo tiêu chí rủi ro của tổ chức. Không có quy định phải về Thấp mới được ghi nhận.'}),
    ]),
    ('Mục 2 – IAM (định danh, xác thực, ủy quyền)', [
        ('M5 · AAA · Nhận biết',
         'Trong mô hình **AAA**, bước nào quyết định người dùng đã đăng nhập được phép làm những thao tác gì?',
         ['**Authorization** (ủy quyền): xác định quyền theo danh tính đã được xác thực',
          '**Authentication** (xác thực): chứng minh người dùng đúng là người họ tuyên bố',
          '**Accounting** (ghi vết): ghi lại ai đã làm gì, lúc nào để phục vụ kiểm toán',
          '**Identification** (định danh): khai báo tên đăng nhập hoặc mã người dùng ban đầu'],
         0,
         {'ok': 'Sau khi xác thực xong, hệ thống tra chính sách (vai trò, thuộc tính, ACL) để quyết định cho phép đọc, ghi, xoá hay quản trị. Đó là ủy quyền, ví dụ sinh viên xem điểm nhưng không sửa điểm.',
          'B': 'Xác thực chỉ trả lời câu hỏi bạn là ai (mật khẩu, MFA, chứng chỉ). Nó không nói bạn được làm gì nên chưa phải bước quyết định quyền.',
          'C': 'Ghi vết (accounting/auditing) lưu lại hành động để truy vết sau này. Nó không ngăn hay cho phép thao tác ngay lúc đó.',
          'D': 'Định danh chỉ là việc khai báo danh tính, chưa được kiểm chứng. Quyền chỉ được xét sau khi danh tính đã được xác thực.'}),
        ('M5 · MFA chống phishing · Nhận biết',
         'Trong quản trị an ninh doanh nghiệp, loại yếu tố xác thực nào sau đây được xem là **chống phishing** vì gắn với tên miền thật của dịch vụ?',
         ['Khoá bảo mật **FIDO2/WebAuthn** hoặc passkey dùng cặp khoá riêng cho từng website',
          'Mã **OTP gửi qua SMS** tới số điện thoại đã đăng ký của người dùng',
          'Mã **TOTP** sinh ra mỗi 30 giây trên ứng dụng xác thực của điện thoại',
          'Thông báo **push** bấm Chấp nhận trên điện thoại khi có yêu cầu đăng nhập'],
         0,
         {'ok': 'WebAuthn tạo cặp khoá riêng cho mỗi tên miền (origin) và ký thách thức của đúng site. Trang giả mạo có tên miền khác sẽ không nhận được chữ ký hợp lệ, và khoá riêng không rời thiết bị, nên không thể bị lừa nhập hộ.',
          'B': 'SMS OTP có thể bị lừa nhập vào trang giả, bị chuyển tiếp theo thời gian thực, hoặc bị chiếm qua SIM swap. NIST xếp nó là bộ xác thực bị hạn chế.',
          'C': 'TOTP an toàn hơn SMS nhưng người dùng vẫn gõ mã vào trang giả được và kẻ tấn công chuyển tiếp ngay (kỹ thuật proxy như AiTM). Mã không gắn với tên miền.',
          'D': 'Push dễ bị tấn công mệt mỏi MFA (gửi liên tục cho tới khi người dùng bấm nhầm). Nó không kiểm tra người dùng đang ở trang thật hay giả.'}),
        ('M5 · SAML/OIDC · Thông hiểu',
         'Trong quản trị an ninh doanh nghiệp, ứng dụng web hiện đại cần **đăng nhập một lần (SSO)** và lấy thông tin danh tính dạng JSON/JWT. Giao thức nào phù hợp nhất?',
         ['**OpenID Connect (OIDC)**: lớp danh tính chạy trên OAuth 2.0, trả ID token dạng JWT',
          '**SAML 2.0**: trao đổi assertion dạng XML, phổ biến với ứng dụng doanh nghiệp cũ',
          '**OAuth 2.0 thuần**: cấp access token để gọi API thay mặt người dùng, không nói người dùng là ai',
          '**Kerberos**: vé dịch vụ do KDC cấp trong miền Active Directory nội bộ'],
         0,
         {'ok': 'OIDC bổ sung vào OAuth 2.0 một ID token (JWT) chứa thông tin người dùng đã xác thực, phù hợp ứng dụng web/mobile/SPA. Nó là tiêu chuẩn hiện đại cho SSO ở môi trường đám mây.',
          'B': 'SAML 2.0 cũng làm SSO nhưng dùng XML assertion, nặng hơn và hay gặp ở ứng dụng doanh nghiệp truyền thống. Đề nêu JSON/JWT nên OIDC khớp hơn.',
          'C': 'OAuth 2.0 là khung ủy quyền: access token cho phép gọi API, không bảo đảm danh tính người dùng. Dùng nó làm xác thực là lỗi thiết kế phổ biến.',
          'D': 'Kerberos dùng vé trong miền AD, tốt cho mạng nội bộ nhưng không phải chuẩn SSO web liên miền trả JWT.'}),
        ('M5 · RBAC/ABAC · Thông hiểu',
         'Trong quản trị an ninh doanh nghiệp, tổ chức muốn quyền truy cập thay đổi theo **giờ làm việc, vị trí, tình trạng thiết bị và mức nhạy cảm của tài liệu**. Mô hình nào hợp lý hơn?',
         ['**ABAC**: quyết định theo thuộc tính của người dùng, tài nguyên và môi trường',
          '**RBAC**: gán quyền cố định theo vai trò như Kế toán hoặc Quản trị viên',
          '**DAC**: chủ sở hữu tài nguyên tự quyết định chia sẻ cho ai',
          '**MAC**: nhãn bảo mật do hệ thống áp đặt, người dùng không thay đổi được'],
         0,
         {'ok': 'ABAC đánh giá chính sách trên nhiều thuộc tính (phòng ban, thiết bị tuân thủ, thời gian, nhãn dữ liệu), nên diễn đạt được điều kiện ngữ cảnh động. Đây cũng là nền cho quyết định của Zero Trust.',
          'B': 'RBAC gán quyền theo vai trò nên đơn giản và dễ kiểm toán nhưng không biểu diễn tốt điều kiện thay đổi như giờ, thiết bị hay vị trí.',
          'C': 'DAC để chủ sở hữu tự chia sẻ (như quyền tệp trên Linux). Nó linh hoạt nhưng khó kiểm soát tập trung và không dựa theo ngữ cảnh.',
          'D': 'MAC dùng nhãn phân loại (ví dụ Mật, Tuyệt mật) do chính sách hệ thống áp đặt. Nó chặt nhưng cứng, không xét giờ hay tình trạng thiết bị.'}),
        ('M5 · Joiner-Mover-Leaver · Vận dụng',
         'Nhân viên **chuyển từ phòng Kế toán sang phòng Kinh doanh** nhưng vẫn giữ quyền ghi vào hệ thống thanh toán. Cách xử lý đúng theo vòng đời tài khoản là gì?',
         ['Ở bước **Mover** thu hồi quyền cũ không còn cần thiết, cấp quyền mới theo vai trò mới, ghi lại phê duyệt',
          'Giữ nguyên quyền cũ vì thu hồi sẽ làm gián đoạn công việc, chỉ cần thêm quyền mới',
          'Khoá tài khoản cũ và yêu cầu nhân viên làm thủ tục như một người nghỉ việc hoàn toàn',
          'Chờ kỳ rà soát cuối năm rồi mới quyết định giữ hay thu hồi quyền kế toán'],
         0,
         {'ok': 'Mover là điểm dễ sinh ra privilege creep (quyền tích tụ). Phải thu quyền theo vai trò cũ, cấp theo vai trò mới theo nguyên tắc least privilege, và có phê duyệt. Quyền ghi thanh toán không còn lý do tồn tại ở phòng Kinh doanh.',
          'B': 'Cộng dồn quyền là nguyên nhân kinh điển gây vi phạm tách biệt nhiệm vụ (vừa bán hàng vừa thanh toán). Thu hồi là bắt buộc.',
          'C': 'Nhân viên vẫn còn làm việc nên không phải Leaver. Khoá hoàn toàn gây gián đoạn không cần thiết; cần thay đổi quyền chứ không xoá danh tính.',
          'D': 'Để quyền thừa tồn tại cả năm kéo dài thời gian phơi nhiễm. Rà soát định kỳ chỉ là lưới an toàn, không thay cho xử lý khi chuyển vị trí.'}),
        ('M5 · Rà soát quyền · Phân tích',
         'Kết quả rà soát quyền: `svc_backup: Domain Admins, đăng nhập lần cuối 14 tháng trước, owner: (không rõ)`. Hành động phù hợp nhất?',
         ['Tìm chủ sở hữu; nếu không dùng thì vô hiệu hoá, nếu cần thì hạ quyền tối thiểu và xoay vòng mật khẩu',
          'Giữ nguyên vì tài khoản dịch vụ cần quyền cao để sao lưu và việc rà soát chỉ áp dụng cho người dùng thật',
          'Đổi tên tài khoản sang tên khó đoán hơn để che giấu rồi vẫn để nguyên quyền Domain Admins',
          'Chỉ bật thêm MFA cho tài khoản dịch vụ này rồi coi như đã xử lý xong toàn bộ rủi ro quyền'],
         0,
         {'ok': 'Tài khoản đặc quyền không rõ chủ, không dùng 14 tháng là dấu hiệu tài khoản mồ côi, mục tiêu lý tưởng cho kẻ tấn công. Cần xác minh, vô hiệu hoá hoặc hạ quyền xuống tối thiểu, lưu mật khẩu trong PAM và xoay vòng; sao lưu không nhất thiết cần Domain Admins.',
          'B': 'Tài khoản dịch vụ chính là nhóm rủi ro cao cần rà soát vì thường có quyền lớn và không bị ai theo dõi. Miễn trừ chúng là lỗ hổng quy trình.',
          'C': 'Đổi tên là che giấu chứ không giảm rủi ro; kẻ tấn công liệt kê thành viên nhóm bằng SID chứ không dựa vào tên.',
          'D': 'Tài khoản dịch vụ thường không tương tác nên không dùng MFA như người dùng. Vấn đề thật là quyền quá lớn và không có chủ sở hữu, MFA không giải quyết.'}),
    ]),
    ('Mục 3 – Mật mã ứng dụng', [
        ('M5 · Đối xứng vs bất đối xứng · Nhận biết',
         'Vì sao các giao thức như TLS thường dùng **mã hoá bất đối xứng** để trao đổi khoá rồi chuyển sang **mã hoá đối xứng** cho dữ liệu?',
         ['Đối xứng nhanh và hiệu quả với dữ liệu lớn, còn bất đối xứng giải quyết việc thoả thuận khoá qua kênh không an toàn',
          'Bất đối xứng nhanh hơn đối xứng nhiều lần nên dùng cho dữ liệu, đối xứng chỉ dùng cho khoá nhỏ',
          'Đối xứng không cần khoá nên không phải lo việc phân phối, còn bất đối xứng cần hai khoá',
          'Hai loại mã hoá cho cùng mức bảo vệ và tốc độ, việc kết hợp chỉ nhằm tuân thủ quy định'],
         0,
         {'ok': 'AES hay ChaCha20 mã hoá hàng gigabyte rất nhanh nhưng hai bên phải có chung khoá. Bất đối xứng (ECDH, RSA) giúp hai bên thoả thuận khoá đó mà không gửi khoá rõ qua mạng; chậm nên chỉ dùng ở bước này và để ký.',
          'B': 'Ngược lại: bất đối xứng chậm hơn đối xứng hàng trăm đến nghìn lần và tốn tài nguyên, nên không dùng cho khối dữ liệu lớn.',
          'C': 'Mã hoá đối xứng vẫn cần một khoá bí mật chung; bài toán khó của nó chính là làm sao phân phối khoá an toàn, do đó cần bất đối xứng hỗ trợ.',
          'D': 'Hai loại khác nhau rõ về tốc độ, kích thước khoá và vai trò. Sự kết hợp là thiết kế kỹ thuật (hybrid encryption) chứ không phải quy định hành chính.'}),
        ('M5 · Hash/MAC/chữ ký · Nhận biết',
         'Cần bảo đảm tệp cập nhật phần mềm **không bị sửa** và **đúng do nhà phát hành tạo ra**, ai cũng kiểm tra được bằng khoá công khai. Dùng gì?',
         ['**Chữ ký số**: nhà phát hành ký bằng khoá riêng, người dùng kiểm bằng khoá công khai',
          '**Hash SHA-256** đặt trên cùng trang tải xuống với tệp cập nhật',
          '**HMAC-SHA256** với khoá bí mật chung giữa nhà phát hành và mọi người dùng',
          '**Mã hoá AES** toàn bộ tệp cập nhật bằng một khoá phát hành công khai'],
         0,
         {'ok': 'Chữ ký số cho toàn vẹn, xác thực nguồn và chống chối bỏ, mà người kiểm tra chỉ cần khoá công khai. Đó là lý do hệ điều hành và trình quản lý gói dùng chữ ký để xác minh bản cập nhật.',
          'B': 'Hash chỉ phát hiện thay đổi ngẫu nhiên. Nếu kẻ tấn công thay được tệp trên trang tải thì cũng thay được hash, nên nó không chứng minh nguồn gốc.',
          'C': 'HMAC cần khoá chung; nếu đã chia sẻ khoá cho mọi người dùng thì ai cũng tự tạo được tag hợp lệ, nên không chứng minh được nhà phát hành thật và không chống chối bỏ.',
          'D': 'Mã hoá bảo vệ tính bí mật chứ không chứng minh nguồn gốc. Khoá công khai cho mọi người thì ai cũng giải mã và tự mã hoá lại được.'}),
        ('M5 · Băm mật khẩu · Thông hiểu',
         'Vì sao lưu mật khẩu bằng **Argon2id hoặc bcrypt có salt** an toàn hơn **SHA-256 một lần**?',
         ['Chúng cố ý chậm, tốn tài nguyên, còn salt riêng vô hiệu hoá bảng tính sẵn của kẻ tấn công',
          'Chúng cho phép khôi phục mật khẩu gốc khi người dùng quên, trong khi SHA-256 thì không thể làm được',
          'Chúng tạo cùng một giá trị cho cùng mật khẩu để quản trị viên dễ so sánh giữa các tài khoản',
          'Chúng mã hoá mật khẩu bằng khoá bí mật của máy chủ nên kẻ tấn công cần khoá đó mới dò được'],
         0,
         {'ok': 'SHA-256 rất nhanh nên GPU dò hàng tỷ mật khẩu mỗi giây. Argon2id/bcrypt có tham số chi phí (thời gian, bộ nhớ) làm chậm mỗi lần thử, còn salt ngẫu nhiên riêng khiến rainbow table vô dụng và hai người cùng mật khẩu có hash khác nhau.',
          'B': 'Hàm băm mật khẩu là một chiều, không khôi phục được mật khẩu. Quên mật khẩu thì đặt lại chứ không giải mã ra.',
          'C': 'Salt làm cùng mật khẩu cho hash khác nhau, đúng ngược với mô tả. Đây là mục đích: kẻ tấn công không nhìn ra các tài khoản dùng chung mật khẩu.',
          'D': 'Băm không phải mã hoá bằng khoá. Có thể thêm pepper bí mật làm lớp phụ, nhưng cơ chế bảo vệ chính là hàm chậm và salt.'}),
        ('M5 · AEAD · Thông hiểu',
         '**AES-GCM** và **ChaCha20-Poly1305** được gọi là **AEAD**. Ưu điểm cốt lõi so với **AES-CBC** thuần là gì?',
         ['Mã hoá đồng thời bảo đảm toàn vẹn và xác thực, nên bản mã bị sửa sẽ bị phát hiện khi giải mã',
          'Dùng khoá công khai nên không cần chia sẻ khoá bí mật giữa hai bên',
          'Cho phép dùng lại cùng một nonce với cùng khoá mà không làm giảm độ an toàn',
          'Tạo bản mã luôn có kích thước bằng đúng bản rõ nên không để lộ độ dài'],
         0,
         {'ok': 'AEAD gắn thẻ xác thực (tag) vào bản mã, nên giải mã sẽ thất bại nếu bản mã hoặc dữ liệu liên kết bị sửa. AES-CBC thuần không có xác thực, dễ bị tấn công sửa bit hoặc padding oracle nếu không thêm MAC đúng cách.',
          'B': 'Cả hai đều là mã đối xứng nên vẫn cần khoá bí mật chung. Khoá công khai thuộc về thuật toán bất đối xứng như RSA hay ECDH.',
          'C': 'Dùng lại nonce với AES-GCM là lỗi nghiêm trọng, làm lộ khoá xác thực và cho phép giả mạo. Nonce phải duy nhất cho mỗi khoá.',
          'D': 'Bản mã AEAD còn dài hơn bản rõ do có tag xác thực. Nó vẫn lộ độ dài xấp xỉ của dữ liệu.'}),
        ('M5 · Độ dài khoá · Vận dụng',
         'Hệ thống mới cần chọn tham số mật mã **hiện còn được khuyến nghị** (theo hướng dẫn NIST). Tập nào hợp lý?',
         ['AES-256-GCM, RSA 3072 bit hoặc ECDSA P-256, băm SHA-256',
          'AES-128-CBC không MAC, RSA 1024 bit, băm SHA-1 cho chữ ký',
          '3DES với khoá 168 bit, RSA 2048 bit, băm MD5 cho chữ ký số',
          'RC4 128 bit, Diffie-Hellman 768 bit, băm SHA-1 cho chứng chỉ'],
         0,
         {'ok': 'AES-256-GCM là AEAD mạnh; RSA từ 2048 trở lên (3072 cho dài hạn) hoặc ECDSA P-256 có độ an toàn khoảng 112 đến 128 bit; SHA-256 còn được khuyến nghị. SP 800-57 và 800-131A mô tả mức an toàn và các thuật toán cần loại bỏ.',
          'B': 'RSA 1024 bit và SHA-1 cho chữ ký đã bị loại bỏ vì bị phá hoặc quá yếu; CBC không có MAC thiếu xác thực toàn vẹn.',
          'C': '3DES bị NIST cho ngừng sử dụng vì kích thước khối nhỏ (tấn công Sweet32), còn MD5 đã bị phá va chạm nên không dùng cho chữ ký.',
          'D': 'RC4 có thiên lệch dòng khoá và đã bị cấm trong TLS; DH 768 bit có thể bị phá bằng tài nguyên hiện nay; SHA-1 không còn tin cậy cho chứng chỉ.'}),
        ('M5 · Quản lý khoá · Phân tích',
         'Kiểm tra mã nguồn thấy: `AES_KEY = "7f3a...e1"` hằng số trong repo Git, cùng khoá dùng cho mọi môi trường từ 3 năm nay. Điểm sai chính và hướng sửa đúng?',
         ['Khoá nằm trong mã nguồn và không xoay vòng; chuyển sang KMS/HSM, tách khoá theo môi trường, xoay vòng và thu hồi khoá cũ',
          'Khoá AES 128 bit quá ngắn nên chỉ cần tăng lên 256 bit và giữ nguyên chỗ lưu trong repo',
          'Việc dùng chung khoá cho mọi môi trường là hợp lý vì dễ vận hành, chỉ cần đặt repo ở chế độ riêng tư',
          'Cần băm khoá bằng SHA-256 trước khi đưa vào mã nguồn để người đọc repo không thấy giá trị thật'],
         0,
         {'ok': 'Ai đọc được repo hoặc lịch sử Git đều có khoá, và khoá không đổi lâu năm làm tăng cửa sổ phơi nhiễm. Cần KMS/HSM (khoá không rời thiết bị), phân tách theo môi trường, kiểm soát truy cập, ghi log sử dụng và xoay vòng theo cryptoperiod.',
          'B': 'Độ dài khoá không phải vấn đề chính; khoá 128 bit vẫn mạnh. Lộ khoá trong repo làm độ dài trở nên vô nghĩa.',
          'C': 'Repo riêng tư vẫn bị lộ khi có tài khoản bị chiếm, bản sao hoặc lịch sử Git. Dùng chung khoá ở mọi môi trường làm lộ ở thử nghiệm kéo theo lộ ở sản xuất.',
          'D': 'Băm khoá tạo ra giá trị khác và nếu mã nguồn dùng giá trị băm đó làm khoá thì kẻ đọc repo vẫn lấy được nó. Băm không phải biện pháp bảo vệ khoá.'}),
    ]),
    ('Mục 4 – PKI & TLS', [
        ('M5 · Chuỗi chứng chỉ · Nhận biết',
         'Trong **chuỗi chứng chỉ** (certificate chain), máy chủ web nên gửi những chứng chỉ nào cho client?',
         ['Chứng chỉ của nó cùng **Intermediate CA**; Root CA đã có sẵn trong kho tin cậy của client',
          'Chỉ chứng chỉ của chính nó, vì mọi client đều tự tìm được Intermediate CA qua DNS',
          'Cả chuỗi kèm **khoá riêng** của Root CA để client tự kiểm tra chữ ký trong chuỗi',
          'Chỉ chứng chỉ Root CA, vì chứng chỉ máy chủ có thể được tính ra từ chính Root CA đó'],
         0,
         {'ok': 'Client chỉ tin các Root CA trong kho tin cậy, nên máy chủ phải cung cấp leaf cộng intermediate để dựng được đường tới root. Thiếu intermediate gây lỗi `unable to get local issuer certificate` trên một số client.',
          'B': 'Client không tự tra intermediate qua DNS; một số trình duyệt có thể tải qua AIA nhưng nhiều client và thư viện thì không, nên thiếu intermediate là lỗi cấu hình.',
          'C': 'Khoá riêng của Root CA không bao giờ được rời khỏi nơi cất giữ (thường ngoại tuyến, HSM). Lộ khoá này làm sụp đổ cả hệ thống tin cậy.',
          'D': 'Chứng chỉ máy chủ do CA ký và chứa khoá công khai riêng của máy chủ, không thể suy ra từ root. Không gửi leaf thì không có gì để xác thực.'}),
        ('M5 · X.509 SAN · Nhận biết',
         'Trường nào trong chứng chỉ X.509 hiện được trình duyệt dùng để so khớp **tên miền** đang truy cập?',
         ['**Subject Alternative Name (SAN)** chứa danh sách DNS name hợp lệ',
          '**Key Usage** chỉ ra khoá được dùng để ký hay mã hoá khoá',
          '**Basic Constraints** cho biết chứng chỉ có phải của CA hay không',
          '**Serial Number** là số duy nhất do CA đặt cho mỗi chứng chỉ'],
         0,
         {'ok': 'Các trình duyệt hiện đại kiểm tên miền với SAN dạng dNSName và bỏ qua Common Name. Chứng chỉ không có SAN cho tên đó sẽ báo lỗi tên không khớp (NET::ERR_CERT_COMMON_NAME_INVALID).',
          'B': 'Key Usage và Extended Key Usage giới hạn mục đích (chữ ký, server auth, client auth), không dùng để so khớp tên máy chủ.',
          'C': 'Basic Constraints (CA:TRUE hoặc FALSE) cho biết có được phép cấp chứng chỉ khác hay không, rất quan trọng để chặn leaf giả làm CA nhưng không liên quan khớp tên.',
          'D': 'Serial Number định danh chứng chỉ trong CA và dùng trong CRL khi thu hồi, không chứa tên miền.'}),
        ('M5 · Thu hồi chứng chỉ · Thông hiểu',
         'Vì sao **OCSP stapling** thường được ưu tiên hơn việc để mỗi client tự hỏi **OCSP responder** của CA?',
         ['Server đính kèm sẵn phản hồi OCSP đã ký nên client khỏi gọi tới CA, nhanh hơn và kín đáo hơn',
          'Nó thay thế chữ ký số của CA trên chứng chỉ nên chứng chỉ không cần được CA ký nữa',
          'Nó cho phép chứng chỉ không bao giờ hết hạn miễn là server còn đính kèm phản hồi mới',
          'Nó chuyển toàn bộ danh sách thu hồi (CRL) về client để client tự tra cứu ngoại tuyến'],
         0,
         {'ok': 'Với OCSP thường, mỗi client gọi tới CA nên chậm, tạo điểm nghẽn và cho CA biết người dùng đang vào trang nào. Stapling để server lấy phản hồi có chữ ký của CA định kỳ rồi gửi kèm trong handshake, giải quyết cả hiệu năng lẫn riêng tư.',
          'B': 'Stapling chỉ bổ sung trạng thái thu hồi; chữ ký của CA trên chứng chỉ vẫn cần thiết và được kiểm tra như thường.',
          'C': 'Phản hồi OCSP có thời hạn ngắn (vài ngày) và chứng chỉ vẫn có notAfter riêng. Stapling không kéo dài hiệu lực chứng chỉ.',
          'D': 'Chuyển cả danh sách về client là cách của CRL, vốn lớn và cập nhật chậm. Stapling chỉ gửi trạng thái của đúng một chứng chỉ.'}),
        ('M5 · TLS 1.3 · Thông hiểu',
         'So với **TLS 1.2**, điểm nào đúng với **TLS 1.3** (RFC 8446)?',
         ['Handshake chỉ cần 1-RTT và chỉ dùng trao đổi khoá (EC)DHE tạm thời nên luôn có forward secrecy',
          'Cho phép trao đổi khoá bằng RSA tĩnh để server giải mã được lưu lượng cũ khi cần giám sát',
          'Handshake cần 3-RTT vì có thêm bước thương lượng nén dữ liệu để tiết kiệm băng thông',
          'Giữ nguyên các bộ mã CBC và RC4 để tương thích ngược với máy chủ đời cũ'],
         0,
         {'ok': 'TLS 1.3 bỏ RSA key transport và DH tĩnh, bắt buộc (EC)DHE tạm thời, nên lộ khoá riêng của server sau này không giải mã được phiên đã ghi. Handshake rút còn 1-RTT, và phần lớn thông điệp, kể cả Certificate, được mã hoá.',
          'B': 'RSA tĩnh tạo ra rủi ro ngược: lộ khoá riêng giải mã được mọi phiên cũ. TLS 1.3 loại bỏ nó chính vì thiếu forward secrecy.',
          'C': 'Handshake TLS 1.3 nhanh hơn chứ không chậm hơn, và nén ở tầng TLS đã bị bỏ vì tấn công kiểu CRIME.',
          'D': 'TLS 1.3 chỉ giữ các bộ mã AEAD; CBC, RC4 và 3DES đã bị loại. Điều này làm tăng an toàn dù mất tương thích với client rất cũ.'}),
        ('M5 · HSTS & mTLS · Vận dụng',
         'Cần (1) ngăn trình duyệt bị hạ cấp xuống HTTP trên `www.example.com`, và (2) bắt dịch vụ nội bộ **chứng minh danh tính bằng chứng chỉ** khi gọi API. Cấu hình phù hợp?',
         ['Header `Strict-Transport-Security: max-age=31536000` kèm **mTLS** yêu cầu chứng chỉ client',
          'Gửi header `X-Frame-Options: DENY` và bật **TLS một chiều** chỉ với chứng chỉ của server',
          'Gửi header `Content-Security-Policy: default-src self` và bật **VPN** giữa các dịch vụ',
          'Gửi header `Referrer-Policy: no-referrer` và bật **CORS** cho mọi nguồn gốc gọi tới API'],
         0,
         {'ok': 'HSTS bảo trình duyệt chỉ dùng HTTPS tới tên miền trong thời gian max-age, chặn SSL stripping. mTLS bắt cả client trình chứng chỉ do CA nội bộ cấp, nên server xác thực được dịch vụ gọi tới.',
          'B': 'X-Frame-Options chống clickjacking chứ không ép HTTPS. TLS một chiều chỉ xác thực server, không buộc client chứng minh danh tính.',
          'C': 'CSP hạn chế nguồn tài nguyên tải (chống XSS) và VPN mã hoá đường hầm nhưng không xác thực từng dịch vụ ở tầng ứng dụng như mTLS. Không đáp ứng cả hai yêu cầu.',
          'D': 'Referrer-Policy kiểm soát thông tin Referer gửi đi, còn CORS là chính sách trình duyệt về gọi chéo nguồn gốc. Hai tính năng này không ép HTTPS hay xác thực client.'}),
        ('M5 · Phân tích openssl · Phân tích',
         'Kết quả: `verify error:num=20:unable to get local issuer certificate` và `Certificate chain: 0 s:CN = shop.example.com, i:CN = Example Issuing CA 1` (chỉ có một chứng chỉ). Nguyên nhân khả dĩ nhất và cách sửa?',
         ['Server không gửi kèm Intermediate CA; cấu hình bundle gồm leaf và intermediate rồi nạp lại dịch vụ',
          'Chứng chỉ đã hết hạn; cần xin gia hạn chứng chỉ mới từ CA và thay vào server',
          'Tên miền không nằm trong SAN; cần phát hành lại chứng chỉ với đúng tên miền',
          'Chứng chỉ đã bị thu hồi; cần kiểm tra CRL và đổi sang một CA khác ngay'],
         0,
         {'ok': 'Mã 20 nghĩa là client không dựng được đường từ chứng chỉ tới root tin cậy vì không tìm thấy issuer. Chuỗi chỉ có một mục (leaf) và issuer là Issuing CA nên thiếu intermediate. Sửa bằng cách ghép fullchain (leaf rồi intermediate) trong cấu hình web server.',
          'B': 'Hết hạn cho mã khác (10, certificate has expired) và hiện ngày notAfter đã qua. Ở đây không có dấu hiệu đó.',
          'C': 'Sai tên cho lỗi hostname mismatch ở bước kiểm tra tên, không phải mã 20 khi dựng chuỗi.',
          'D': 'Thu hồi báo mã 23 (certificate revoked) khi có thông tin CRL/OCSP. Mã 20 chỉ nói không tìm được issuer.'}),
    ]),
    ('Mục 5 – Phòng thủ nhiều lớp & Zero Trust', [
        ('M5 · Defense-in-Depth · Nhận biết',
         'Nguyên lý cốt lõi của **Defense-in-Depth** (phòng thủ nhiều lớp) là gì?',
         ['Nhiều lớp biện pháp độc lập bổ trợ nhau, nên một lớp thất bại vẫn còn lớp khác ngăn hoặc phát hiện',
          'Dồn toàn bộ ngân sách vào một tường lửa thế hệ mới đặt ở biên mạng để chặn mọi mối đe doạ',
          'Chỉ tin người dùng đã đăng nhập thành công và bỏ qua kiểm tra lại cho các yêu cầu sau đó',
          'Tập trung vào đào tạo nhân viên vì yếu tố con người thay thế được các biện pháp kỹ thuật'],
         0,
         {'ok': 'Không biện pháp nào hoàn hảo. Bằng cách xếp lớp (vật lý, mạng, host, ứng dụng, dữ liệu, con người), kẻ tấn công phải vượt nhiều chốt; mỗi lớp vừa ngăn chặn vừa tạo cơ hội phát hiện.',
          'B': 'Dựa vào một điểm duy nhất ở biên (single point of failure) là mô hình chu vi truyền thống. Khi kẻ tấn công vượt qua hoặc đã ở bên trong thì không còn gì ngăn.',
          'C': 'Tin tưởng ngầm sau khi đăng nhập trái với Zero Trust và cả phòng thủ nhiều lớp; phiên bị chiếm cho phép kẻ tấn công làm mọi thứ.',
          'D': 'Đào tạo là một lớp quan trọng nhưng không thay thế được biện pháp kỹ thuật. Con người có thể mắc lỗi nên cần lớp khác bù lại.'}),
        ('M5 · Phân đoạn · Nhận biết',
         '**Micro-segmentation** khác **phân đoạn mạng truyền thống bằng VLAN/DMZ** ở điểm nào?',
         ['Áp chính sách cho từng workload hoặc ứng dụng, kể cả giữa hai máy cùng một vùng mạng',
          'Chia mạng thành các vùng lớn như người dùng, máy chủ, DMZ, nhưng không kiểm soát bên trong vùng',
          'Chỉ chặn truy cập từ Internet vào mạng nội bộ ở cổng biên, không áp dụng cho luồng bên trong',
          'Mã hoá toàn bộ lưu lượng trong mạng bằng một khoá chung duy nhất cho mọi thiết bị'],
         0,
         {'ok': 'Micro-segmentation đặt chính sách chi tiết (thường dựa trên danh tính workload, thẻ gán) tới mức từng VM, container hay ứng dụng, giới hạn di chuyển ngang (lateral movement) ngay cả khi kẻ tấn công đã vào cùng vùng.',
          'B': 'Đó là phân đoạn truyền thống: ranh giới thô giữa các vùng, còn trong cùng vùng các máy thường nói chuyện tự do nên kẻ xâm nhập lan rộng được.',
          'C': 'Đó là chức năng tường lửa biên (north-south). Micro-segmentation tập trung vào luồng ngang (east-west) bên trong trung tâm dữ liệu.',
          'D': 'Dùng một khoá chung cho mọi thiết bị là thiết kế yếu, không phải phân đoạn; micro-segmentation dựa trên chính sách cho phép/từ chối chứ không chỉ mã hoá.'}),
        ('M5 · Zero Trust · Thông hiểu',
         'Theo **NIST SP 800-207**, thành phần nào đóng vai trò **Policy Enforcement Point (PEP)**?',
         ['Cổng hoặc proxy đứng trước tài nguyên, mở hoặc ngắt kết nối theo quyết định đã nhận',
          'Bộ máy chính sách đánh giá yêu cầu và quyết định cho phép hay từ chối truy cập',
          'Thành phần quản trị cấp thông tin xác thực hoặc token cho phiên khi đã có quyết định',
          'Kho dữ liệu SIEM thu thập log và hiển thị bảng điều khiển cho nhân viên SOC'],
         0,
         {'ok': 'PEP là điểm thực thi: nằm trên đường truy cập tới tài nguyên, chuyển yêu cầu cho Policy Decision Point rồi cho qua hoặc chặn. Nó không tự ra quyết định; ví dụ là reverse proxy, agent trên endpoint, cổng truy cập mạng.',
          'B': 'Đó là Policy Engine (PE), thành phần quyết định cho phép dựa trên chính sách và thông tin từ các nguồn như nhật ký, tình trạng thiết bị.',
          'C': 'Đó là Policy Administrator (PA), thiết lập hoặc ngắt đường truyền phiên và cấp token. PE cùng PA hợp thành Policy Decision Point.',
          'D': 'SIEM là nguồn dữ liệu đầu vào cho quyết định (một nguồn ngữ cảnh) chứ không phải điểm thực thi truy cập.'}),
        ('M5 · Assume breach · Thông hiểu',
         'Nguyên tắc **assume breach** (giả định đã bị xâm nhập) dẫn tới ưu tiên thiết kế nào?',
         ['Tăng giám sát, phân đoạn, quyền tối thiểu và khả năng phát hiện/khôi phục thay vì chỉ ngăn ở biên',
          'Ngừng đầu tư phòng ngừa vì chắc chắn bị xâm nhập nên chỉ cần mua bảo hiểm an ninh mạng',
          'Tin tưởng mọi thiết bị trong mạng nội bộ vì kẻ tấn công thường chỉ xuất hiện từ Internet',
          'Chặn toàn bộ truy cập từ xa và cấm sử dụng dịch vụ đám mây để giữ kín dữ liệu'],
         0,
         {'ok': 'Giả định kẻ tấn công có thể đã ở trong làm bạn giới hạn tầm ảnh hưởng (blast radius): phân đoạn, least privilege, xác thực liên tục, ghi log tập trung để phát hiện lateral movement và có sao lưu, kế hoạch khôi phục.',
          'B': 'Assume breach không có nghĩa bỏ phòng ngừa; mà là bổ sung phát hiện và ứng phó. Bảo hiểm chỉ chuyển tổn thất tài chính, không giảm sự cố.',
          'C': 'Tin tưởng ngầm mạng nội bộ chính là mô hình chu vi mà assume breach và Zero Trust muốn thay thế.',
          'D': 'Cấm hoàn toàn truy cập từ xa và đám mây không khả thi với doanh nghiệp hiện đại và không phải hệ quả của nguyên tắc này.'}),
        ('M5 · Thiết kế lớp · Vận dụng',
         'Web công ty bị khai thác lỗi SQL injection, kẻ tấn công dò đọc cơ sở dữ liệu. Tổ hợp nào bổ sung **các lớp độc lập** hiệu quả nhất?',
         ['WAF ở biên, truy vấn tham số hoá, tài khoản DB quyền tối thiểu, mã hoá cột nhạy cảm, giám sát truy vấn',
          'Chỉ nâng cấp tường lửa biên lên bản mạnh hơn vì SQL injection là tấn công thuộc tầng mạng thuần tuý',
          'Chỉ bật mã hoá ổ đĩa máy chủ vì khi đó dữ liệu sẽ không thể bị đọc qua chính ứng dụng web',
          'Chỉ đào tạo lập trình viên về bảo mật rồi bỏ mọi biện pháp kỹ thuật khác để giảm chi phí'],
         0,
         {'ok': 'Nhiều lớp độc lập: WAF lọc ở rìa, truy vấn tham số hoá chặn tận gốc, tài khoản DB tối thiểu giới hạn dữ liệu đọc được, mã hoá cột và giám sát bù thêm. Lớp nào thủng thì lớp khác vẫn hạn chế thiệt hại.',
          'B': 'SQL injection là tấn công tầng ứng dụng chạy trên cổng 443 hợp lệ; tường lửa không đọc được ngữ nghĩa truy vấn nên nâng cấp biên không đủ.',
          'C': 'Mã hoá ổ đĩa chỉ bảo vệ khi mất ổ cứng; ứng dụng đã mở khoá nên truy vấn SQL vẫn đọc được dữ liệu bình thường.',
          'D': 'Đào tạo cần thiết nhưng một lớp duy nhất vẫn có thể thất bại. Phòng thủ nhiều lớp đòi hỏi biện pháp kỹ thuật bổ trợ.'}),
        ('M5 · Zero Trust luồng · Phân tích',
         'Nhật ký truy cập: `10:02 user=user01 device=compliant mfa=passkey app=hr-portal decision=ALLOW`; `10:07 user=user01 device=compliant mfa=passkey app=payroll-db decision=DENY reason=role`. Điều này cho thấy gì?',
         ['Mỗi yêu cầu được xét riêng theo tài nguyên: cùng người, cùng thiết bị vẫn bị từ chối nếu thiếu vai trò',
          'Hệ thống bị lỗi vì cùng một người dùng đã xác thực thành công nhưng lại bị từ chối ở yêu cầu tiếp theo',
          'Đây là mô hình chu vi truyền thống: sau khi đăng nhập thành công thì mọi ứng dụng đều được mở',
          'Thiết bị không tuân thủ chính sách nên mọi yêu cầu của người dùng này lẽ ra đều phải bị từ chối'],
         0,
         {'ok': 'Đúng tinh thần Zero Trust: xác thực mạnh và thiết bị tuân thủ chưa đủ, mỗi yêu cầu còn được xét quyền theo chính sách (reason=role). Người dùng vào được cổng nhân sự nhưng không được vào cơ sở dữ liệu lương.',
          'B': 'Không phải lỗi mà là hành vi mong muốn: ủy quyền được xét lại cho từng tài nguyên chứ không kế thừa từ lần đăng nhập đầu.',
          'C': 'Mô hình chu vi mới mở mọi thứ sau khi vào mạng. Nhật ký này có một yêu cầu bị chặn nên trái với mô tả đó.',
          'D': 'Nhật ký ghi device=compliant nên thiết bị đạt chuẩn. Lý do từ chối nêu rõ là role, không phải tình trạng thiết bị.'}),
    ]),
    ('Mục 6 – Quản lý lỗ hổng', [
        ('M5 · CVE và CWE · Nhận biết',
         'Sự khác nhau giữa **CVE** và **CWE** là gì?',
         ['CVE định danh một lỗ hổng cụ thể trong sản phẩm, còn CWE phân loại kiểu điểm yếu phần mềm chung',
          'CVE là điểm số mức nghiêm trọng, còn CWE là xác suất bị khai thác trong 30 ngày tới',
          'CVE là danh sách lỗ hổng đã bị khai thác, còn CWE là danh sách bản vá của nhà cung cấp',
          'CVE chỉ dành cho phần cứng, còn CWE chỉ dành cho ứng dụng web chạy trên trình duyệt'],
         0,
         {'ok': 'Ví dụ CVE-năm-số trỏ tới một lỗi trong một phiên bản sản phẩm, còn CWE-79 là lớp điểm yếu Cross-site Scripting mà nhiều CVE cùng thuộc về. Dùng CWE giúp nhà phát triển sửa gốc rễ thay vì từng lỗi lẻ.',
          'B': 'Điểm nghiêm trọng là CVSS và xác suất khai thác là EPSS, không phải CVE hay CWE. Đây là các hệ thống khác nhau.',
          'C': 'Danh sách đã bị khai thác là CISA KEV; CWE không phải danh sách bản vá mà là phân loại điểm yếu.',
          'D': 'CVE áp dụng cho phần mềm, phần sụn và cả phần cứng; CWE bao gồm cả phần cứng mà không giới hạn ở web.'}),
        ('M5 · CVSS vs EPSS · Nhận biết',
         '**EPSS** đo điều gì, khác với **CVSS**?',
         ['Xác suất một lỗ hổng bị khai thác ngoài thực tế trong khoảng 30 ngày tới, còn CVSS đo mức nghiêm trọng kỹ thuật',
          'Mức nghiêm trọng kỹ thuật của lỗ hổng trên thang 0 đến 10, giống CVSS nhưng do một tổ chức khác công bố',
          'Danh sách các lỗ hổng mà cơ quan liên bang bắt buộc phải vá trước một hạn cụ thể',
          'Tổng thiệt hại tài chính ước tính nếu lỗ hổng bị khai thác thành công trên tài sản'],
         0,
         {'ok': 'EPSS (FIRST) là mô hình dự đoán trả điểm từ 0 đến 1 về khả năng khai thác. CVSS mô tả độ nặng nội tại (tác động, độ khó khai thác), nên một lỗ hổng 9,8 có thể có EPSS rất thấp và ngược lại.',
          'B': 'Thang 0 đến 10 là của CVSS. EPSS dùng thang xác suất 0 đến 1, nên hai chỉ số đo hai điều khác nhau.',
          'C': 'Đó là mô tả của CISA KEV (cùng hạn khắc phục theo chỉ thị cho cơ quan liên bang), không phải EPSS.',
          'D': 'Thiệt hại tài chính do phân tích rủi ro (ALE) đánh giá. EPSS không tính tiền, chỉ ước lượng xác suất khai thác.'}),
        ('M5 · CVSS 3.1 vs 4.0 · Thông hiểu',
         'Điểm nào là **bổ sung của CVSS v4.0** so với v3.1?',
         ['Thêm chỉ số Attack Requirements, nhóm Supplemental và đặt tên điểm như CVSS-B, CVSS-BT, CVSS-BE, CVSS-BTE',
          'Bỏ hoàn toàn chỉ số Base và chỉ còn tính điểm theo xác suất khai thác của EPSS',
          'Thay thang điểm 0 đến 10 bằng thang chữ Thấp, Trung bình, Cao không còn số',
          'Chỉ áp dụng cho ứng dụng web và bỏ phần cứng, thiết bị IoT khỏi phạm vi chấm điểm'],
         0,
         {'ok': 'CVSS v4.0 (FIRST, 2023) giữ nhóm Base, đổi Temporal thành Threat, thêm Supplemental, tách Attack Requirements khỏi Attack Complexity, chia tương tác người dùng thành None/Passive/Active, và nhấn mạnh gọi rõ loại điểm (CVSS-B, BT, BE, BTE) để biết đã tính ngữ cảnh nào.',
          'B': 'Base vẫn là nền tảng của v4.0. EPSS là mô hình riêng, không được tích hợp vào cách tính CVSS.',
          'C': 'Thang 0 đến 10 vẫn giữ, kèm mức Low, Medium, High, Critical. Không có việc bỏ số.',
          'D': 'v4.0 mở rộng hơn: bổ sung chỉ số an toàn (Safety) và các hệ thống ngoài web như OT, IoT; không thu hẹp phạm vi.'}),
        ('M5 · Quét xác thực · Thông hiểu',
         'Vì sao **quét lỗ hổng có xác thực (credentialed scan)** thường cho kết quả đáng tin hơn quét không xác thực?',
         ['Công cụ đăng nhập vào host nên thấy phiên bản gói, bản vá và cấu hình thật, ít nhầm lẫn hơn',
          'Công cụ gửi gói tin nhanh hơn nên phát hiện được nhiều cổng đang mở hơn mà không cần đăng nhập',
          'Công cụ khai thác thật mọi lỗ hổng tìm thấy nên kết quả luôn luôn chính xác tuyệt đối',
          'Công cụ chỉ cần đọc banner của dịch vụ nên không phải tương tác sâu với hệ điều hành đích'],
         0,
         {'ok': 'Có tài khoản, trình quét đọc danh sách bản cập nhật, đăng ký và cấu hình cục bộ thay vì suy đoán từ banner. Quét không xác thực mô phỏng kẻ tấn công từ ngoài, tốt để thấy bề mặt phơi nhiễm nhưng dễ sai.',
          'B': 'Tốc độ gửi gói không liên quan đến xác thực. Số cổng mở phát hiện được phụ thuộc vào mạng chứ không vào việc đăng nhập.',
          'C': 'Quét lỗ hổng là kiểm tra chứ không khai thác thật; khai thác thật là kiểm thử xâm nhập. Quét xác thực vẫn có sai số.',
          'D': 'Đọc banner là cách quét không xác thực, dễ nhầm vì banner có thể giả hoặc bị che, khác với kiểm tra cục bộ.'}),
        ('M5 · Ưu tiên vá · Vận dụng',
         'Có hai lỗ hổng cùng cần xử lý: **X** CVSS 9,8, EPSS 0,02, không có trong KEV, chỉ ở máy thử nghiệm cô lập. **Y** CVSS 7,5, EPSS 0,93, **có trong CISA KEV**, trên máy chủ web ra Internet. Nên ưu tiên?',
         ['Vá Y trước vì đã bị khai thác thật và lộ ra Internet; X xử lý theo SLA thông thường',
          'Vá X trước vì điểm CVSS cao hơn nên chắc chắn nguy hiểm hơn trong mọi hoàn cảnh',
          'Vá cả hai cùng lúc vì không có cách nào phân biệt mức ưu tiên giữa hai lỗ hổng',
          'Hoãn cả hai tới kỳ vá hằng quý vì điểm CVSS đều dưới 10 nên chưa thực sự cấp bách'],
         0,
         {'ok': 'Ưu tiên kết hợp CVSS với EPSS, KEV và ngữ cảnh tài sản. Y đã bị khai thác ngoài thực tế, xác suất rất cao và nằm ở nơi kẻ tấn công với tới, nên phải vá gấp (KEV thường cần vá trong vài ngày); X có độ nặng cao nhưng ít khả năng và ít tiếp xúc.',
          'B': 'Chỉ dựa vào CVSS bỏ qua khả năng thực tế và vị trí tài sản. Nhiều tổ chức mất nhiều nguồn lực vá các điểm cao ít bị khai thác.',
          'C': 'Có thể phân biệt bằng dữ liệu EPSS, KEV và giá trị tài sản; ưu tiên chính là mục đích của bước đánh giá trong vòng đời.',
          'D': 'Lỗ hổng trong KEV bị khai thác thật nên không chờ kỳ vá hằng quý; điểm khác 10 không có nghĩa là an toàn.'}),
        ('M5 · Ngoại lệ vá · Phân tích',
         'Máy chủ PLC cũ không vá được lỗ hổng nghiêm trọng vì nhà cung cấp ngừng hỗ trợ. Hồ sơ ngoại lệ nào là **đầy đủ nhất**?',
         ['Ghi rủi ro, chủ sở hữu duyệt có thời hạn, bù trừ (cô lập VLAN, ACL, giám sát), có kế hoạch thay thế',
          'Chỉ ghi chú đã biết lỗ hổng rồi để nguyên máy chủ trong mạng sản xuất vì nhà cung cấp không có bản vá',
          'Tắt tính năng ghi log của máy chủ để tránh các cảnh báo lặp lại về lỗ hổng chưa được vá',
          'Đánh dấu lỗ hổng là dương tính giả trong công cụ quét để báo cáo hiển thị toàn mức xanh'],
         0,
         {'ok': 'Ngoại lệ hợp lệ cần ba phần: phê duyệt có thời hạn, biện pháp bù trừ giảm khả năng hay tác động, và kế hoạch dứt điểm (nâng cấp hoặc thay thế). Với hệ thống OT cũ, cô lập mạng và giới hạn truy cập là cách bù trừ điển hình.',
          'B': 'Chỉ ghi chú mà không bù trừ nghĩa là chấp nhận ngầm, không có phê duyệt, thời hạn hay kiểm soát nào giảm rủi ro.',
          'C': 'Tắt log làm mù khả năng phát hiện đúng lúc rủi ro cao nhất. Đó là làm tăng rủi ro chứ không phải biện pháp bù trừ.',
          'D': 'Gắn nhãn dương tính giả khi lỗ hổng là thật là sai sự thật báo cáo và che giấu rủi ro khỏi lãnh đạo.'}),
    ]),
    ('Mục 7 – IOC & Threat Intelligence', [
        ('M5 · IOC vs IOA · Nhận biết',
         'Đâu là sự khác nhau giữa **IOC** và **IOA/TTP**?',
         ['IOC là dấu vết cụ thể (hash, IP, domain), còn IOA/TTP mô tả hành vi, cách thức kẻ tấn công hành động',
          'IOC mô tả hành vi đang diễn ra của kẻ tấn công, còn IOA chỉ là danh sách hash tệp độc hại đã biết',
          'IOC chỉ dùng cho mã độc trên máy trạm, còn IOA chỉ dùng cho hạ tầng mạng và đám mây',
          'IOC và IOA là hai tên gọi của cùng một khái niệm do các hãng khác nhau đặt ra'],
         0,
         {'ok': 'IOC (Indicator of Compromise) là dấu hiệu tĩnh, có thể so khớp, như hash, IP, tên miền, mutex. IOA/TTP nhìn vào chuỗi hành vi (ví dụ tạo tiến trình lạ rồi dump LSASS), bền hơn vì kẻ tấn công khó đổi cách hành động.',
          'B': 'Hai định nghĩa bị đổi chỗ: hash tệp là IOC, còn hành vi mới là IOA/TTP.',
          'C': 'Cả hai khái niệm áp dụng cho mọi môi trường (máy trạm, mạng, đám mây). Không có ranh giới phân chia như vậy.',
          'D': 'Hai khái niệm khác nhau về bản chất (dấu vết tĩnh và hành vi), và dẫn tới cách phát hiện khác nhau (so khớp và phân tích hành vi).'}),
        ('M5 · Pyramid of Pain · Nhận biết',
         'Theo **Pyramid of Pain**, loại chỉ báo nào gây **khó khăn nhất** cho kẻ tấn công khi bị phát hiện và chặn?',
         ['**TTP** (chiến thuật, kỹ thuật, quy trình hành động)',
          '**Giá trị băm** của tệp độc hại như SHA-256',
          '**Địa chỉ IP** của máy chủ điều khiển',
          '**Tên miền** dùng cho tấn công'],
         0,
         {'ok': 'Pyramid of Pain của David Bianco xếp theo độ khó cho đối thủ: hash (tầm thường), IP (dễ), domain (đơn giản), dấu vết mạng/host (phiền toái), công cụ (khó), TTP (rất khó). Chặn TTP buộc họ phải thiết kế lại cách tấn công.',
          'B': 'Hash ở đáy kim tự tháp: chỉ cần biên dịch lại hoặc đổi một byte là có hash mới, nên chặn hash gây rất ít phiền cho kẻ tấn công.',
          'C': 'IP dễ đổi bằng cách thuê máy chủ khác, dùng proxy hay Tor, nên chặn IP chỉ gây phiền nhẹ.',
          'D': 'Tên miền tốn chút công đăng ký mới nhưng vẫn rẻ, nên chỉ cao hơn hash và IP một chút, thấp hơn nhiều so với TTP.'}),
        ('M5 · STIX/TAXII · Thông hiểu',
         'Trong chia sẻ Threat Intelligence, vai trò của **STIX 2.1** và **TAXII 2.1** là gì?',
         ['STIX là ngôn ngữ chuẩn mô tả thông tin đe doạ, TAXII là giao thức vận chuyển thông tin đó giữa các bên',
          'STIX là giao thức vận chuyển, còn TAXII là ngôn ngữ mô tả thông tin đe doạ dạng JSON',
          'STIX là hệ thống phân loại mức độ chia sẻ, còn TAXII là hệ thống chấm điểm mức nghiêm trọng',
          'STIX và TAXII đều là nền tảng phần mềm do một hãng bán sản phẩm duy nhất cung cấp'],
         0,
         {'ok': 'STIX (OASIS) định nghĩa đối tượng như indicator, malware, attack-pattern, campaign dạng JSON. TAXII là giao thức HTTPS để truyền và truy vấn chúng. MISP là nền tảng phổ biến có thể nhập xuất theo hai chuẩn này.',
          'B': 'Đảo vai trò. TAXII là giao thức trao đổi, STIX mới là ngôn ngữ mô tả nội dung.',
          'C': 'Phân loại mức chia sẻ là TLP, chấm điểm mức nghiêm trọng là CVSS. Đây không phải chức năng của STIX hay TAXII.',
          'D': 'Cả hai là tiêu chuẩn mở của OASIS, nhiều hãng và dự án mã nguồn mở cùng hỗ trợ, nên không gắn với một nhà cung cấp.'}),
        ('M5 · TLP · Thông hiểu',
         'Báo cáo intel được gắn nhãn **TLP:AMBER**. Có thể chia sẻ ở phạm vi nào?',
         ['Trong tổ chức người nhận và với những ai cần biết để xử lý, theo hướng dẫn của người gửi',
          'Công khai trên Internet vì nhãn này chỉ nhằm cảnh báo mức độ nghiêm trọng cao',
          'Chỉ riêng người nhận trực tiếp trong cuộc họp hoặc cuộc trao đổi, không chuyển cho bất kỳ ai khác',
          'Mọi tổ chức trong cùng cộng đồng ngành, kể cả đăng lên diễn đàn thành viên mở'],
         0,
         {'ok': 'TLP 2.0 (FIRST): AMBER cho phép chia sẻ trong tổ chức của người nhận và với khách hàng/đối tác khi cần biết để hành động; AMBER+STRICT hạn chế chỉ trong tổ chức. TLP là cách người gửi kiểm soát phạm vi lưu truyền.',
          'B': 'Công khai là TLP:CLEAR. Nhãn TLP không đo mức nghiêm trọng mà quy định phạm vi chia sẻ.',
          'C': 'Chỉ người nhận trực tiếp trong cuộc trao đổi là TLP:RED, mức hạn chế nhất của thang.',
          'D': 'Cộng đồng ngành rộng là TLP:GREEN (không đăng công khai). AMBER hẹp hơn GREEN.'}),
        ('M5 · Săn IOC · Vận dụng',
         'Cần kiểm tra file `hashes.txt` (mỗi dòng một SHA-256) có xuất hiện trong thư mục nghi vấn `/srv/share` trên Linux. Lệnh nào hợp lý?',
         ['`find /srv/share -type f -exec sha256sum {} + | grep -F -f hashes.txt`',
          '`grep -r hashes.txt /srv/share` để tìm tên tệp chứa trong nội dung thư mục',
          '`ls -l /srv/share | sort hashes.txt` để sắp xếp danh sách theo hash',
          '`md5sum /srv/share > hashes.txt` để ghi đè danh sách hash đã cho'],
         0,
         {'ok': 'Lệnh tính SHA-256 mọi tệp rồi dùng grep -F -f để so khớp chuỗi cố định với từng dòng của hashes.txt; kết quả liệt kê đường dẫn có hash trùng IOC. Cần đúng thuật toán băm trùng định dạng với danh sách IOC.',
          'B': 'grep -r tìm văn bản bên trong tệp, nhưng ở đây hashes.txt bị coi là mẫu tìm chứ không phải danh sách hash. Nó cũng không tính hash của tệp.',
          'C': 'sort chỉ sắp xếp dòng và không đối chiếu hash. ls không cho thấy hash của nội dung.',
          'D': 'Đây ghi đè danh sách IOC bằng MD5 của tệp (mất dữ liệu) và dùng thuật toán khác, nên không so khớp được.'}),
        ('M5 · Hạn chế IOC · Phân tích',
         'SOC chặn 40 IP trong báo cáo intel cách đây 6 tháng. Sau đó vẫn bị lây nhiễm cùng họ mã độc từ IP mới, và có 3 IP chặn nhầm là CDN của đối tác. Kết luận đúng?',
         ['IOC dạng IP mau hết hạn và dễ dương tính giả; cần thời hạn, độ tin cậy, kèm phát hiện theo hành vi (IOA/TTP)',
          'Báo cáo intel sai hoàn toàn nên cần ngừng dùng mọi IOC và chỉ dựa vào chữ ký antivirus',
          'Cần chặn thêm toàn bộ dải IP của nhà cung cấp hosting để chắc chắn không còn lây nhiễm',
          'Chặn nhầm là chấp nhận được vì mục tiêu an ninh luôn ưu tiên hơn tính sẵn sàng của đối tác'],
         0,
         {'ok': 'IP là tầng thấp của Pyramid of Pain: hạ tầng của kẻ tấn công xoay vòng, IP dùng chung (CDN, cloud) dễ chặn nhầm. IOC cần kèm ngữ cảnh, độ tin cậy và ngày hết hạn, và bổ sung bằng phát hiện hành vi như kỹ thuật ATT&CK.',
          'B': 'IOC vẫn hữu ích để chặn nhanh những gì đã biết; vấn đề là dùng một mình và không quản lý vòng đời. Antivirus cũng dựa chữ ký nên có hạn chế tương tự.',
          'C': 'Chặn cả dải hosting gây chặn nhầm hàng loạt dịch vụ hợp lệ và kẻ tấn công vẫn chuyển sang nhà cung cấp khác.',
          'D': 'An ninh phải cân bằng với sẵn sàng (CIA). Chặn nhầm đối tác có thể gây gián đoạn nghiệp vụ nên cần kiểm chứng trước khi chặn.'}),
    ]),
    ('Mục 8 – Incident Response (ứng phó sự cố)', [
        ('M5 · NIST 800-61 · Nhận biết',
         'Điểm nào đúng về **NIST SP 800-61 Rev 3** (công bố năm 2025)?',
         ['Thay thế Rev 2 và gắn ứng phó sự cố vào các chức năng của NIST CSF 2.0 như một phần quản trị rủi ro',
          'Là bản cập nhật nhỏ của Rev 2, vẫn giữ đúng bốn pha tuần tự và không nhắc tới CSF',
          'Là tiêu chuẩn chứng nhận bắt buộc mà tổ chức phải được đánh giá để nhận chứng chỉ',
          'Chỉ hướng dẫn phân tích pháp y bộ nhớ và không đề cập tới việc chuẩn bị hay cải tiến'],
         0,
         {'ok': 'Rev 3 (tháng 4/2025) thay Rev 2, được viết dưới dạng CSF 2.0 Community Profile: chuẩn bị và giảm rủi ro gắn với Govern, Identify, Protect; xử lý sự cố gắn với Detect, Respond, Recover; cải tiến diễn ra liên tục thay vì một vòng đời tuyến tính.',
          'B': 'Rev 3 thay đổi cách tiếp cận đáng kể: không còn chỉ là bốn pha tuần tự, mà tích hợp với CSF 2.0. Vòng đời Rev 2 vẫn là kiến thức nền hữu ích.',
          'C': 'SP 800-61 là hướng dẫn tự nguyện của NIST, không phải chuẩn chứng nhận. Chứng nhận kiểu đó là ISO/IEC 27001.',
          'D': 'Phạm vi rộng hơn pháp y rất nhiều: bao gồm chuẩn bị, phát hiện, ứng phó, khôi phục và cải tiến. Pháp y bộ nhớ chỉ là một kỹ thuật con.'}),
        ('M5 · Vòng đời Rev 2 · Nhận biết',
         'Theo vòng đời IR của **NIST SP 800-61 Rev 2**, nhóm bước nào gồm **ngăn chặn, diệt trừ và khôi phục**?',
         ['Pha thứ ba: Containment, Eradication & Recovery',
          'Pha thứ nhất: Preparation (chuẩn bị)',
          'Pha thứ hai: Detection & Analysis (phát hiện và phân tích)',
          'Pha thứ tư: Post-Incident Activity (hoạt động hậu sự cố)'],
         0,
         {'ok': 'Rev 2 có bốn pha: Preparation; Detection & Analysis; Containment, Eradication & Recovery; Post-Incident Activity. Pha thứ ba là lúc cô lập, xoá nguyên nhân gốc (mã độc, tài khoản, lỗ hổng) và đưa hệ thống về hoạt động.',
          'B': 'Chuẩn bị là lập chính sách, đội ứng phó, công cụ và huấn luyện trước khi có sự cố, chưa xử lý sự cố cụ thể nào.',
          'C': 'Pha phát hiện và phân tích xác nhận có sự cố, phân loại và đánh giá phạm vi, chưa phải hành động ngăn chặn.',
          'D': 'Hậu sự cố gồm họp rút kinh nghiệm, báo cáo, cải tiến, và diễn ra sau khi sự cố đã được xử lý.'}),
        ('M5 · Thứ tự thu thập · Thông hiểu',
         'Theo **RFC 3227**, vì sao phải thu thập **bộ nhớ/trạng thái hệ thống đang chạy trước khi sao chép đĩa**?',
         ['Dữ liệu biến động (RAM, kết nối, tiến trình) mất đi khi tắt hoặc khởi động lại, còn đĩa tồn tại lâu hơn',
          'Đĩa cứng luôn chứa ít thông tin hơn RAM nên không cần thu thập trong mọi sự cố',
          'RAM không thể bị kẻ tấn công thay đổi nên đáng tin hơn nội dung trên đĩa',
          'Quy định pháp lý ở mọi quốc gia bắt buộc bắt đầu từ RAM, không xét đặc điểm kỹ thuật'],
         0,
         {'ok': 'Nguyên tắc order of volatility: thu thập thứ biến động nhất trước. Thứ tự gồm thanh ghi và cache, bảng định tuyến/ARP/tiến trình/RAM, hệ thống tệp tạm, đĩa, log từ xa, cấu hình vật lý và phương tiện lưu trữ lâu dài.',
          'B': 'Đĩa vẫn chứa bằng chứng quan trọng (tệp, log, dấu thời gian) và vẫn phải được thu thập; chỉ là thứ tự thu thập khác.',
          'C': 'Kẻ tấn công có đặc quyền sửa được bộ nhớ, và tiến trình độc hại có thể ẩn trong RAM. Độ tin cậy không phải lý do của thứ tự này.',
          'D': 'Thứ tự xuất phát từ tính chất kỹ thuật của dữ liệu biến động. Pháp luật các nơi khác nhau và không áp đặt thứ tự này.'}),
        ('M5 · Chain of custody · Thông hiểu',
         '**Chain of custody** (chuỗi lưu giữ bằng chứng) nhằm bảo đảm điều gì?',
         ['Chứng minh bằng chứng số không bị thay đổi, ghi rõ ai thu thập, giữ, chuyển giao vào thời điểm nào',
          'Tăng tốc độ phân tích bằng cách sao chép bằng chứng gốc cho mọi thành viên của đội IR',
          'Tự động xoá bằng chứng sau khi sự cố đóng để tuân thủ chính sách lưu trữ tối thiểu',
          'Thay thế việc băm bằng chứng vì hồ sơ giấy đã đủ để chứng minh tính toàn vẹn'],
         0,
         {'ok': 'Hồ sơ gồm ai, cái gì, khi nào, ở đâu, vì sao, kèm hash của bản sao pháp y và niêm phong. Nhờ vậy bằng chứng chấp nhận được trước kỷ luật hay toà án; làm việc trên bản sao, giữ bản gốc ở trạng thái chỉ đọc.',
          'B': 'Chuỗi lưu giữ làm hạn chế người tiếp xúc bằng chứng gốc. Chia sẻ bản gốc cho nhiều người làm tăng rủi ro bị sửa.',
          'C': 'Bằng chứng phải được giữ theo thời hạn pháp lý hoặc chính sách; tự động xoá có thể huỷ hoại bằng chứng.',
          'D': 'Băm và hồ sơ bổ trợ nhau: hash chứng minh nội dung không đổi, còn hồ sơ chứng minh ai đã giữ. Không thay thế nhau.'}),
        ('M5 · Phân loại & ngăn chặn · Vận dụng',
         'Máy chủ tệp nghi nhiễm ransomware, đang mã hoá thêm thư mục. Hành động **ngăn chặn đầu tiên** hợp lý nhất?',
         ['Cô lập máy khỏi mạng (rút cáp hoặc cách ly bằng EDR), giữ máy bật để bảo toàn RAM, rồi thông báo đội IR',
          'Tắt nguồn đột ngột ngay lập tức để dừng mã hoá và không cần giữ lại trạng thái bộ nhớ',
          'Trả tiền chuộc ngay vì đó là cách nhanh nhất lấy lại khoá giải mã mà không phải điều tra',
          'Cài lại hệ điều hành ngay trên máy đó để xoá mã độc rồi mới xem xét phạm vi ảnh hưởng'],
         0,
         {'ok': 'Cô lập mạng chặn lây lan và mã hoá ổ chia sẻ nhưng vẫn giữ RAM (có thể chứa khoá hay tiến trình mã độc). Sau đó mới thu bằng chứng, diệt trừ và khôi phục từ sao lưu sạch theo playbook ransomware.',
          'B': 'Tắt nguồn đột ngột làm mất bằng chứng trong RAM và có thể làm hỏng tệp đang bị mã hoá; chỉ nên làm khi không có cách cô lập nào khác.',
          'C': 'Trả tiền không bảo đảm nhận được khoá, khuyến khích tấn công, có rủi ro pháp lý. Cần quyết định của lãnh đạo sau khi đánh giá, không phải phản xạ đầu tiên.',
          'D': 'Cài lại hệ điều hành huỷ bằng chứng, không biết phạm vi, và không xử lý nguyên nhân gốc; kẻ tấn công vẫn còn trong mạng.'}),
        ('M5 · Điều tra playbook · Phân tích',
         'Khi điều tra máy chủ web theo playbook, `ss -tnp` trả về: `ESTAB 10.0.5.20:51844 203.0.113.45:4444 users:(("php-fpm8.2",pid=2211))` và `x.php` mới nằm trong thư mục tải lên. Kết luận và bước tiếp theo đúng?',
         ['Khả năng cao là web shell; thu bằng chứng biến động và hash, chặn kết nối ra, diệt trừ, vá lỗi upload',
          'Đây là lưu lượng bình thường của PHP-FPM nên chỉ cần ghi nhận vào log và tiếp tục theo dõi thêm vài ngày',
          'Cần khởi động lại ngay máy chủ web để dịch vụ trở lại sạch, còn việc điều tra sẽ thực hiện sau trên log cũ',
          'Chỉ cần chặn IP 203.0.113.45 trên tường lửa biên vì đó chính là toàn bộ vấn đề của sự cố này'],
         0,
         {'ok': 'Tiến trình web giữ kết nối ra cổng 4444 tới IP lạ và tệp PHP mới trong thư mục upload là dấu hiệu web shell. Thứ tự: thu bằng chứng biến động và hash (chain of custody), ngăn chặn đầu ra, diệt trừ tệp và lỗ hổng upload, đổi khoá, khôi phục.',
          'B': 'PHP-FPM thường nhận kết nối vào, không chủ động mở kết nối ra cổng lạ. Bỏ qua dấu hiệu này sẽ để kẻ tấn công ở lại.',
          'C': 'Khởi động lại xoá RAM và kết nối đang có, mất bằng chứng, trong khi web shell trên đĩa vẫn còn và hoạt động lại sau đó.',
          'D': 'Chặn IP là ngăn chặn tạm thời; kẻ tấn công đổi IP và web shell vẫn còn. Phải diệt trừ nguyên nhân gốc.'}),
    ]),
    ('Mục 9 – Khung chuẩn (ISO 27001, NIST CSF, MITRE ATT&CK)', [
        ('M5 · ISO 27001 Annex A · Nhận biết',
         '**Annex A** của **ISO/IEC 27001:2022** gồm bao nhiêu biện pháp và chia thành mấy nhóm?',
         ['93 biện pháp, chia thành 4 nhóm: Tổ chức, Con người, Vật lý, Công nghệ',
          '114 biện pháp, chia thành 14 nhóm theo các lĩnh vực kiểm soát của phiên bản 2013',
          '93 biện pháp, chia thành 6 nhóm tương ứng sáu chức năng của NIST CSF 2.0',
          '108 biện pháp, chia thành 5 nhóm theo các giai đoạn của vòng đời ứng phó sự cố'],
         0,
         {'ok': 'Phiên bản 2022 (và ISO/IEC 27002:2022) có 93 biện pháp trong 4 chủ đề: Tổ chức (37), Con người (8), Vật lý (14), Công nghệ (34). Đây là bản gộp lại từ 114 biện pháp của bản 2013 và thêm 11 biện pháp mới.',
          'B': '114 biện pháp trong 14 nhóm là cấu trúc của ISO/IEC 27001:2013, đã được thay bằng phiên bản 2022.',
          'C': 'Số 93 đúng nhưng nhóm sai: phụ lục biện pháp (Annex) không chia theo chức năng của NIST CSF mà theo bốn chủ đề.',
          'D': 'Không có cấu trúc 108 biện pháp, và phụ lục biện pháp không chia theo vòng đời ứng phó sự cố.'}),
        ('M5 · Điều khoản ISMS · Nhận biết',
         'Phần **điều khoản bắt buộc** (yêu cầu để được chứng nhận) của **ISO/IEC 27001:2022** nằm ở các điều khoản nào?',
         ['Điều khoản 4 đến 10: bối cảnh, lãnh đạo, hoạch định, hỗ trợ, vận hành, đánh giá hiệu năng, cải tiến',
          'Điều khoản 1 đến 3: phạm vi, tài liệu viện dẫn, thuật ngữ và định nghĩa',
          'Điều khoản 11 đến 18: nhóm các biện pháp kiểm soát theo từng lĩnh vực an toàn',
          'Điều khoản 4 đến 6 duy nhất, còn lại chỉ là hướng dẫn tuỳ chọn cho tổ chức'],
         0,
         {'ok': 'Điều khoản 4 Bối cảnh, 5 Lãnh đạo, 6 Hoạch định (đánh giá và xử lý rủi ro, SoA), 7 Hỗ trợ, 8 Vận hành, 9 Đánh giá hiệu năng, 10 Cải tiến. Đây là yêu cầu có thể kiểm toán; mô hình PDCA bao quát chúng.',
          'B': 'Điều khoản 1 đến 3 là phần giới thiệu (phạm vi, viện dẫn, thuật ngữ), không chứa yêu cầu mà tổ chức phải đáp ứng.',
          'C': 'Không có điều khoản 11 đến 18 trong 27001:2022; các biện pháp nằm trong phụ lục Annex. Số điều khoản này gợi nhớ cấu trúc cũ của phụ lục Annex.',
          'D': 'Mọi điều khoản 4 đến 10 đều bắt buộc, và không loại trừ được; chỉ biện pháp trong phụ lục Annex mới có thể loại trừ với lý do trong SoA.'}),
        ('M5 · Vai trò khung · Thông hiểu',
         'Tổ chức muốn **được chứng nhận bên thứ ba** về hệ thống quản lý an toàn thông tin. Khung nào là đích tới?',
         ['**ISO/IEC 27001**: yêu cầu cho ISMS có thể đánh giá và cấp chứng nhận',
          '**ISO/IEC 27002**: hướng dẫn thực hành triển khai các biện pháp kiểm soát',
          '**NIST CSF 2.0**: khung tự nguyện mô tả kết quả an ninh mạng theo chức năng',
          '**MITRE ATT&CK**: cơ sở tri thức về chiến thuật và kỹ thuật của kẻ tấn công'],
         0,
         {'ok': 'Chỉ ISO/IEC 27001 chứa các yêu cầu (shall) để tổ chức chứng nhận cấp giấy chứng nhận ISMS, kèm SoA và chu kỳ đánh giá. Các khung khác hỗ trợ triển khai hoặc đánh giá nhưng không dùng để chứng nhận như vậy.',
          'B': 'ISO 27002 là hướng dẫn chi tiết cách triển khai các biện pháp của phụ lục Annex. Không cấp chứng nhận riêng cho 27002.',
          'C': 'NIST CSF 2.0 tự nguyện, không có chứng nhận chính thức; dùng để đánh giá mức trưởng thành và giao tiếp với lãnh đạo.',
          'D': 'ATT&CK dùng cho phân tích phát hiện, săn mối đe doạ, red team. Nó mô tả hành vi đối thủ chứ không phải khung quản trị.'}),
        ('M5 · CSF 2.0 · Thông hiểu',
         'Điểm mới quan trọng của **NIST CSF 2.0** (2024) so với CSF 1.1 là gì?',
         ['Thêm chức năng **Govern** nên có 6 chức năng: Govern, Identify, Protect, Detect, Respond, Recover',
          'Thêm chức năng **Audit** thành 6 chức năng, thay chức năng Identify của phiên bản trước',
          'Bỏ chức năng Recover vì khôi phục được chuyển hết sang tiêu chuẩn ISO 22301',
          'Giữ 5 chức năng nhưng bắt buộc chứng nhận bởi bên thứ ba cho mọi tổ chức'],
         0,
         {'ok': 'Govern (quản trị) tập trung vào chiến lược, vai trò, chính sách, quản lý rủi ro chuỗi cung ứng, và là chức năng bao trùm năm chức năng còn lại. CSF 2.0 cũng mở rộng đối tượng áp dụng ra mọi tổ chức, không chỉ hạ tầng trọng yếu.',
          'B': 'Không có chức năng Audit. Identify vẫn còn trong CSF 2.0 nên danh sách này sai tên và số lượng.',
          'C': 'Recover vẫn còn trong CSF 2.0. Khôi phục sau sự cố là một chức năng cốt lõi của khung.',
          'D': 'CSF 2.0 có 6 chức năng chứ không phải 5 và vẫn là khung tự nguyện, không có chứng nhận bắt buộc.'}),
        ('M5 · ATT&CK ánh xạ · Vận dụng',
         'SOC thấy tiến trình `winword.exe` sinh ra `powershell.exe -enc ...` sau khi người dùng mở tệp đính kèm email. Ánh xạ **tactic và technique ATT&CK** hợp lý nhất?',
         ['Initial Access qua T1566.001 Spearphishing Attachment, rồi Execution qua T1059.001 PowerShell',
          'Credential Access qua T1003.001 LSASS Memory, rồi Impact qua T1486 Data Encrypted for Impact',
          'Lateral Movement qua T1021.001 Remote Desktop Protocol, rồi Exfiltration qua T1041',
          'Persistence qua T1053 Scheduled Task/Job, rồi Defense Evasion qua việc tắt EDR bằng tiện ích'],
         0,
         {'ok': 'Tệp đính kèm email độc hại là Initial Access (T1566.001); Word sinh ra PowerShell mã hoá là Execution (T1059.001). Ánh xạ theo trình tự này giúp biết đã có phát hiện cho từng bước và dùng ATT&CK Navigator để thấy khoảng trống.',
          'B': 'Dump LSASS và mã hoá dữ liệu là các giai đoạn sau; chưa có bằng chứng nào trong cảnh báo hiện tại.',
          'C': 'RDP và đánh cắp dữ liệu qua kênh C2 là các bước sau khi đã có chỗ đứng, không khớp dấu hiệu Word sinh ra PowerShell.',
          'D': 'Tác vụ định kỳ và tắt EDR không xuất hiện trong dữ liệu quan sát. Cảnh báo này chưa cho thấy Persistence hay Defense Evasion.'}),
        ('M5 · SoA & PDCA · Phân tích',
         'Kiểm toán viên ISO 27001 thấy **SoA** ghi: `A.8.8 Quản lý lỗ hổng kỹ thuật: Loại trừ - Không cần thiết`, trong khi tổ chức vận hành máy chủ web ra Internet và kết quả đánh giá rủi ro nêu "lỗ hổng chưa vá: Cao". Nhận xét đúng?',
         ['Loại trừ thiếu lý do hợp lệ và mâu thuẫn với kết quả đánh giá rủi ro, vì vậy phát sinh điểm không phù hợp',
          'Hợp lệ, vì SoA có quyền loại trừ bất kỳ biện pháp nào mà không cần lý do hay đối chiếu rủi ro',
          'Chỉ là vấn đề định dạng tài liệu, không ảnh hưởng đến việc chứng nhận nếu có chính sách chung',
          'Hợp lệ, vì A.8.8 chỉ áp dụng cho tổ chức tài chính chứ không áp dụng cho máy chủ web'],
         0,
         {'ok': 'SoA phải nêu biện pháp nào áp dụng hay loại trừ cùng lý do, nhất quán với kế hoạch xử lý rủi ro. Loại trừ biện pháp mà chính đánh giá rủi ro cho thấy cần là mâu thuẫn, và vòng PDCA không khép kín nên kiểm toán viên ghi điểm không phù hợp.',
          'B': 'Biện pháp loại trừ cần có lý do và phù hợp kết quả đánh giá rủi ro, không loại tuỳ ý. Mọi biện pháp cần thiết để xử lý rủi ro phải được xác định.',
          'C': 'SoA là tài liệu cốt lõi của chứng nhận và có kiểm toán nội dung. Chính sách chung không bù được mâu thuẫn cụ thể.',
          'D': 'Biện pháp quản lý lỗ hổng kỹ thuật áp dụng cho mọi tổ chức dùng hệ thống thông tin, không giới hạn ở ngành tài chính.'}),
    ]),
]


def build():
    return jd_lib.assemble(
        'vcsm5', 'Ôn M5', 'Ôn Module 5 – Cyber Security (Kiến trúc Bảo mật & Ứng phó sự cố)',
        'Phạm vi: quản trị tài sản và rủi ro, IAM, mật mã học PKI/TLS, phòng thủ nhiều lớp và Zero Trust, '
        'quản lý lỗ hổng, IOC và Threat Intelligence, Incident Response theo ISO 27001, NIST và MITRE ATT&CK.',
        PARTS, theory=THEORY,
        intro_head='Bối cảnh: **Ôn theo khoá học – Module 5**. ')
