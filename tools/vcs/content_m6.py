#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Ôn Module 6 – Bảo đảm An toàn thông tin theo Cấp độ 3, 4 của Chính phủ.
Nguồn: Nghị định 85/2016/NĐ-CP (văn bản gốc, đối chiếu từng điều); Luật An ninh mạng 116/2025/QH15 (Điều 8, 44, 45);
Nghị định 331/2026/NĐ-CP (Công báo số 499, congbao.chinhphu.vn; tóm tắt điều khoản tại luatvietnam.vn);
Thông tư 12/2022/TT-BTTTT (tài liệu giới thiệu của Cục An toàn thông tin, Bộ TT&TT, 17/5/2023); TCVN 11930:2017;
ISO/IEC 27001:2022 (iso.org). Chi tiết chưa xác minh được từ văn bản gốc đã bị loại khỏi câu hỏi."""
import jd_lib

GLOSSARY_EXTRA = [
    (('chủ quản hệ thống thông tin', 'chủ quản'), 'Chủ quản hệ thống thông tin',
     'Cơ quan, tổ chức có thẩm quyền quản lý trực tiếp hệ thống; người đứng đầu là người chịu trách nhiệm chính và phê duyệt hồ sơ cấp độ (cấp 3, 4).'),
    (('đơn vị vận hành',), 'Đơn vị vận hành',
     'Đơn vị trực tiếp chạy hệ thống hằng ngày; lập hồ sơ đề xuất cấp độ và báo cáo chủ quản.'),
    (('đơn vị chuyên trách',), 'Đơn vị chuyên trách',
     'Bộ phận lo an toàn/an ninh mạng của chủ quản; thẩm định (và với cấp 1–2 còn phê duyệt) hồ sơ cấp độ, cho ý kiến chuyên môn với cấp 4–5.'),
    (('hồ sơ đề xuất cấp độ', 'hsđxcđ'), 'Hồ sơ đề xuất cấp độ',
     'Bộ tài liệu gồm mô tả hệ thống, thiết kế, thuyết minh cấp độ, thuyết minh phương án bảo đảm (và ý kiến chuyên môn với cấp 4–5).'),
    (('dmz',), 'DMZ',
     'Vùng đệm đặt các máy chủ phải tiếp xúc Internet (web, mail, proxy); nằm giữa hai lớp kiểm soát để nếu bị chiếm cũng khó đi sâu vào mạng nội bộ.'),
    (('waf', 'web application firewall'), 'WAF',
     'Tường lửa ứng dụng web: đọc nội dung HTTP/HTTPS để chặn SQL injection, XSS... mà tường lửa mạng thường (lọc IP/cổng) không thấy.'),
    (('siem',), 'SIEM',
     'Hệ thống thu nhật ký từ nhiều nguồn về một nơi, chuẩn hoá, tương quan sự kiện và cảnh báo; nền tảng cho giám sát và điều tra.'),
    (('pam', 'pim'), 'PAM / PIM',
     'Quản lý truy cập/định danh đặc quyền: kho mật khẩu quản trị, cấp quyền có thời hạn, ghi lại phiên làm việc của tài khoản quản trị.'),
]

THEORY = (
    '::note 🔑 Giải nghĩa nhanh (đọc 30 giây, không hàn lâm)\n'
    '- **Cấp độ** = mức "quan trọng" của hệ thống (1 thấp nhất, 5 cao nhất); cấp càng cao thì yêu cầu bảo vệ càng nặng, hồ sơ càng phải qua cửa cao.\n'
    '- **Chủ quản** = "ông chủ" hệ thống (người đứng đầu cơ quan); **đơn vị vận hành** = người chạy hệ thống hằng ngày; **đơn vị chuyên trách** = bộ phận ATTT/an ninh mạng của ông chủ.\n'
    '- **Hồ sơ đề xuất cấp độ** = "hồ sơ xin xếp hạng" hệ thống kèm cam kết sẽ bảo vệ ra sao.\n'
    '- **Phân vùng mạng** = chia toà nhà thành các phòng có cửa khoá riêng: khách vào sảnh (DMZ), kho tiền (CSDL) nằm sâu trong cùng.\n'
    '- **WAF / IPS / SIEM** = bảo vệ riêng cho web / phát hiện-chặn tấn công trên đường truyền / "phòng camera" gom log để soi.\n'
    '- **ANTT → an ninh mạng**: từ 01/7/2026 thuật ngữ pháp lý đã chuyển từ "an toàn thông tin mạng" sang "an ninh mạng" (cùng nội dung bảo vệ hệ thống).\n'
    '::\n'
    '\n'
    '::warn ⚠️ Hiệu lực pháp luật đã thay đổi năm 2025–2026 (đọc trước)\n'
    '- **Luật An ninh mạng số 116/2025/QH15** (Quốc hội thông qua 10/12/2025) **có hiệu lực từ 01/7/2026** (Điều 44). Luật An toàn thông tin mạng 86/2015/QH13 và Luật An ninh mạng 24/2018/QH14 hết hiệu lực từ ngày này (Điều 44 khoản 2). **Điều 8** của luật mới quy định 5 cấp độ hệ thống thông tin; **Điều 45**: hệ thống đã được xác định cấp độ theo luật cũ **giữ nguyên cấp độ**, nhưng trong **12 tháng** kể từ ngày luật có hiệu lực phải bảo đảm điều kiện, tiêu chuẩn, biện pháp tương ứng cấp độ.\n'
    '- **Nghị định 331/2026/NĐ-CP** (ban hành và có hiệu lực **19/8/2026**, Công báo số 499) quy định chi tiết tiêu chí cấp độ, thẩm quyền, trình tự, biện pháp. Các nguồn thứ cấp **chưa thống nhất** việc Nghị định này có ghi rõ "thay thế/bãi bỏ" Nghị định 85/2016 hay không; Điều 39 vẫn nhắc Nghị định 85/2016 trong quy định chuyển tiếp. Cần đối chiếu toàn văn trên Công báo.\n'
    '- Với kiến thức **"theo Nghị định 85/2016/NĐ-CP"** (đề thi lâu nay vẫn dùng), thẩm quyền cấp 4–5 là Bộ TT&TT; **theo Nghị định 331/2026** là Bộ Công an chủ trì. Bộ TT&TT từ 2025 đã hợp nhất vào Bộ Khoa học và Công nghệ (Nghị định 55/2025/NĐ-CP, sau đó được thay bằng Nghị định 225/2026/NĐ-CP theo nguồn thứ cấp).\n'
    '- Trong bài này mỗi câu pháp lý đều ghi rõ "theo NĐ 85/2016" hay "theo NĐ 331/2026". Khi đi thi, hãy đọc kỹ đề dùng văn bản nào.\n'
    '::\n'
    '\n'
    '### Mục 1 – Khung pháp lý & nguyên tắc\n'
    '| Văn bản | Vai trò | Ghi chú hiệu lực |\n'
    '|---|---|---|\n'
    '| Luật ATTT mạng 86/2015/QH13 | Luật gốc: nền tảng pháp lý bảo vệ hệ thống thông tin theo cấp độ (NĐ 85/2016 Điều 20 viện dẫn Điều 25, 26, 27 của luật) | Hết hiệu lực 01/7/2026 (Luật 116/2025, Điều 44) |\n'
    '| Luật An ninh mạng 116/2025/QH15 | Luật mới hợp nhất: Điều 8 (5 cấp độ), Điều 45 (chuyển tiếp) | Hiệu lực 01/7/2026 |\n'
    '| NĐ 85/2016/NĐ-CP | Quy định chi tiết: nguyên tắc, tiêu chí 5 cấp, thẩm quyền, hồ sơ, trách nhiệm | Hiệu lực từ 01/7/2016; còn được viện dẫn ở quy định chuyển tiếp của NĐ 331/2026 |\n'
    '| NĐ 331/2026/NĐ-CP | Hướng dẫn Luật ANM 2025 về cấp độ, thẩm quyền (cấp 4–5 do Bộ Công an chủ trì), biện pháp | Hiệu lực 19/8/2026 |\n'
    '| TT 12/2022/TT-BTTTT | Hướng dẫn NĐ 85/2016 (thay TT 03/2017): thuyết minh cấp độ, kiểm tra đánh giá, báo cáo, Phụ lục biện pháp theo cấp | Hiệu lực 01/10/2022; cần kiểm tra còn áp dụng đến đâu sau NĐ 331 |\n'
    '| TCVN 11930:2017 | Tiêu chuẩn "yêu cầu cơ bản" về ATTT hệ thống thông tin theo cấp độ (quản lý + kỹ thuật) | Nguồn thứ cấp cho biết **TCVN 14423:2026** (QĐ 3243/QĐ-BKHCN, 24/7/2026) thay thế; chưa xác minh được từ nguồn chính thức |\n'
    '| Chỉ thị 14/CT-TTg (7/6/2019) | Thủ tướng yêu cầu tăng cường an toàn, an ninh mạng, cải thiện chỉ số xếp hạng; là căn cứ thúc đẩy mô hình bảo vệ nhiều lớp (4 lớp: tại chỗ, giám sát chuyên nghiệp, kiểm tra đánh giá độc lập, kết nối giám sát quốc gia) | Chỉ thị hành chính, không phải văn bản quy phạm |\n'
    '\n'
    '**Nguyên tắc (NĐ 85/2016 Điều 4)**: (1) bảo đảm **thường xuyên, liên tục** từ thiết kế, xây dựng, vận hành đến khi hủy bỏ; tuân thủ tiêu chuẩn, quy chuẩn; (2) **tổng thể, đồng bộ, tập trung**, dùng chung tài nguyên, tránh đầu tư thừa trùng lặp; (3) phân bổ nguồn lực **ưu tiên từ cấp cao xuống cấp thấp**. NĐ 331/2026 (Điều 6) giữ cùng tinh thần.\n'
    '\n'
    '**Trách nhiệm**: người đứng đầu cơ quan/tổ chức là **chủ quản**, trực tiếp chỉ đạo và phụ trách (NĐ 85 Điều 20; NĐ 331 Điều 31). Chưa có đơn vị chuyên trách ATTT độc lập thì chỉ định đơn vị CNTT làm nhiệm vụ này. **Đơn vị vận hành** lập hồ sơ, bảo vệ hệ thống, báo cáo định kỳ (NĐ 85 Điều 22).\n'
    '\n'
    '### Mục 2 – Phân loại hệ thống & 5 cấp độ\n'
    '**Thông tin** (NĐ 85 Điều 6.1) phân theo thuộc tính bí mật: công cộng; riêng; cá nhân; bí mật nhà nước (Mật, Tối mật, Tuyệt mật). **Hệ thống** (Điều 6.2) phân theo chức năng: nội bộ; phục vụ người dân, doanh nghiệp; hạ tầng thông tin; điều khiển công nghiệp; khác. Hệ thống gồm nhiều thành phần mức khác nhau thì lấy **cấp cao nhất** (Điều 5.2). NĐ 331/2026 Điều 8: đáp ứng nhiều cấp thì áp **cấp cao nhất**; cấm tách hoặc gộp hình thức để hạ cấp.\n'
    '\n'
    '| Cấp | Tiêu chí theo NĐ 85/2016 (Điều 7–11) | Mức tổn hại theo Luật ANM 2025 Điều 8 |\n'
    '|---|---|---|\n'
    '| 1 | Nội bộ, chỉ xử lý thông tin **công cộng** | Tổn hại quyền, lợi ích hợp pháp của tổ chức, cá nhân |\n'
    '| 2 | Nội bộ có thông tin riêng/cá nhân (không bí mật nhà nước); dịch vụ công trực tuyến mức 2 trở xuống; dịch vụ trực tuyến không thuộc ngành nghề có điều kiện; xử lý thông tin của **dưới 10.000** người dùng; hạ tầng phục vụ một cơ quan | Tổn hại nghiêm trọng quyền, lợi ích hợp pháp, hoặc tổn hại lợi ích công cộng |\n'
    '| 3 | Bí mật nhà nước/quốc phòng, an ninh (phá hoại gây tổn hại); dịch vụ công trực tuyến **mức 3 trở lên**; dịch vụ thuộc danh mục kinh doanh **có điều kiện**; **từ 10.000** người dùng; hạ tầng dùng chung cấp ngành/tỉnh; điều khiển công nghiệp công trình **cấp II, III, IV** | Tổn hại đặc biệt nghiêm trọng quyền lợi cá nhân/tổ chức; nghiêm trọng lợi ích công cộng; tổn hại trật tự an toàn xã hội hoặc an ninh quốc gia |\n'
    '| 4 | Bí mật nhà nước, tổn hại **nghiêm trọng** quốc phòng, an ninh; hệ thống quốc gia phục vụ Chính phủ điện tử, vận hành **24/7**; hạ tầng dùng chung **toàn quốc** 24/7; điều khiển công trình **cấp I** | Tổn hại đặc biệt nghiêm trọng lợi ích công cộng/trật tự an toàn xã hội, hoặc nghiêm trọng an ninh quốc gia |\n'
    '| 5 | Tổn hại **đặc biệt nghiêm trọng** quốc phòng, an ninh; lưu trữ tập trung dữ liệu đặc biệt quan trọng quốc gia; hạ tầng kết nối quốc tế; công trình cấp đặc biệt; hệ thống khác theo Thủ tướng | Tổn hại đặc biệt nghiêm trọng an ninh quốc gia |\n'
    '\n'
    '- **NĐ 331/2026** (Điều 11–15) giữ khung 5 cấp nhưng đổi ngưỡng dữ liệu: cấp 2 khi dữ liệu cá nhân cơ bản dưới 100.000 chủ thể hoặc dữ liệu nhạy cảm dưới 10.000 chủ thể; vượt ngưỡng thì lên cấp 3; hệ thống giải quyết thủ tục hành chính và dịch vụ kinh doanh có điều kiện thuộc cấp 3; Bộ Công an cập nhật danh mục loại hệ thống hằng năm (Điều 9).\n'
    '- **Ví dụ**: website tin tức công khai của doanh nghiệp nhỏ → thường cấp 1–2; cổng dịch vụ công trực tuyến mức 3–4 của tỉnh → cấp 3; hạ tầng điện toán đám mây/trung tâm dữ liệu dùng chung của một tỉnh → cấp 3; hệ thống điều khiển công nghiệp của công trình cấp I → cấp 4; nền tảng quốc gia vận hành 24/7 phục vụ Chính phủ điện tử → cấp 4.\n'
    '\n'
    '### Mục 3 – Hồ sơ đề xuất cấp độ & thẩm quyền\n'
    '**Hồ sơ (NĐ 85 Điều 15; NĐ 331 Điều 21)** gồm: (1) mô tả, thuyết minh tổng quan; (2) tài liệu thiết kế (thiết kế sơ bộ với dự án mới; thiết kế thi công với hệ thống đang chạy); (3) thuyết minh đề xuất cấp độ theo tiêu chí; (4) thuyết minh phương án bảo đảm; (5) **ý kiến chuyên môn của đơn vị chuyên trách** — chỉ bắt buộc với cấp **4 hoặc 5**.\n'
    '\n'
    '| Cấp | NĐ 85/2016 Điều 12 | NĐ 331/2026 Điều 18 |\n'
    '|---|---|---|\n'
    '| 1–2 | Đơn vị chuyên trách của chủ quản **thẩm định và phê duyệt** | Như vậy |\n'
    '| 3 | Đơn vị chuyên trách **thẩm định**; **chủ quản phê duyệt** | Như vậy |\n'
    '| 4 | **Bộ TT&TT** chủ trì thẩm định (phối hợp Bộ Quốc phòng, Bộ Công an…); chủ quản **phê duyệt** hồ sơ | **Bộ Công an** chủ trì thẩm định; chủ quản phê duyệt |\n'
    '| 5 | Như cấp 4 về thẩm định; chủ quản phê duyệt **phương án bảo đảm**; **Thủ tướng** phê duyệt Danh mục cấp 5 | Như vậy; Bộ Quốc phòng/Ban Cơ yếu Chính phủ thẩm định hệ thống thuộc phạm vi của mình |\n'
    '\n'
    '**Thời hạn**: NĐ 85 Điều 16–17: thẩm định cấp 3 tối đa **15 ngày**, cấp 4–5 tối đa **30 ngày** kể từ khi nhận đủ hồ sơ hợp lệ; phê duyệt tối đa **07 ngày làm việc**. NĐ 331 Điều 23–24: phản hồi hồ sơ chưa hợp lệ tối đa 5 ngày làm việc; thẩm định cấp 3 tối đa 15 ngày làm việc, cấp 4–5 tối đa **25 ngày làm việc**; phê duyệt tối đa 7 ngày làm việc. **Xác định lại cấp độ** (NĐ 85 Điều 18; NĐ 331 Điều 25) làm theo trình tự như lần đầu.\n'
    '\n'
    '```steps\n'
    '# Quy trình xác định & phê duyệt cấp độ (hệ thống đang vận hành, theo NĐ 85/2016 Điều 14)\n'
    'Đơn vị vận hành lập hồ sơ đề xuất cấp độ (5 thành phần, Điều 15)\n'
    'Cấp 1–2: gửi đơn vị chuyên trách thẩm định + phê duyệt || Cấp 3: đơn vị chuyên trách thẩm định, trình chủ quản phê duyệt || Cấp 4–5: xin ý kiến chuyên môn của đơn vị chuyên trách rồi chủ quản gửi cơ quan trung ương thẩm định\n'
    'Thẩm định: sự phù hợp của cấp độ đề xuất và của phương án bảo đảm (Điều 16)\n'
    'Phê duyệt: chủ quản phê duyệt (cấp 3, 4) || Cấp 5: chủ quản duyệt phương án; Thủ tướng duyệt Danh mục cấp 5\n'
    'Triển khai phương án; kiểm tra, đánh giá định kỳ; thay đổi lớn thì xác định lại cấp độ\n'
    '```\n'
    '\n'
    '### Mục 4 – Yêu cầu bảo đảm theo cấp độ (quản lý & kỹ thuật)\n'
    '**Phương án bảo đảm gồm 7 nội dung** (NĐ 85 Điều 19.2; NĐ 331 Điều 29): thiết kế, xây dựng; vận hành; kiểm tra, đánh giá; quản lý rủi ro; giám sát; dự phòng, ứng cứu sự cố, khôi phục sau thảm họa; kết thúc vận hành, thanh lý, hủy bỏ. Yêu cầu cơ bản là **mức tối thiểu** (NĐ 331 Điều 30.2) và chia hai nhóm:\n'
    '\n'
    '| Nhóm | Nội dung (NĐ 331 Điều 30.3, 30.4; TCVN 11930:2017) |\n'
    '|---|---|\n'
    '| Quản lý | Chính sách; tổ chức bảo đảm; nguồn nhân lực; quản lý thiết kế, xây dựng; quản lý vận hành; quản lý rủi ro; kết thúc và hủy bỏ |\n'
    '| Kỹ thuật | An toàn **mạng**, **máy chủ**, **ứng dụng**, **dữ liệu** |\n'
    '\n'
    '**Cấp 3 khác cấp 4 ở đâu (các điểm đã có trong văn bản)**\n'
    '- Hồ sơ: cấp 4 cần **ý kiến chuyên môn** của đơn vị chuyên trách; thẩm định bởi **cơ quan trung ương**, không phải đơn vị nội bộ.\n'
    '- Kiểm tra, đánh giá định kỳ (NĐ 85 Điều 20.2.c): tổng thể **2 năm/lần**; hệ thống cấp 3 và 4 **hằng năm**; cấp 5 **6 tháng/lần**; từ cấp 3 trở lên do **tổ chức chuyên môn được cấp phép hoặc chỉ định** thực hiện.\n'
    '- NĐ 331 Theo nghị định: cấp 1–3 xem xét **dùng chung** giải pháp; cấp 4–5 phải bảo đảm **sẵn sàng, phân tách, hạn chế lây lan** khi một thành phần mất an ninh. Điều 30.8: cấp 3 và 4 thuê trung tâm dữ liệu/đám mây phải **tách lô-gic** hệ thống, vùng mạng, vùng lưu trữ và có kiểm soát truy cập giữa các vùng; cấp 5 phải **tách vật lý**.\n'
    '- Tài liệu giới thiệu TT 12/2022 của Cục ATTT: cấp 3 và 4 đều có **VPN, WAF, tường lửa CSDL, SIEM, chống DDoS, giám sát bởi SOC**; cấp 4 có thêm quản lý truy cập đặc quyền (**PIM/PAM**); cấp 5 thêm trung tâm dự phòng cách trung tâm chính tối thiểu 30 km. (Cần đối chiếu Phụ lục TT 12/2022 trước khi dùng con số.)\n'
    '\n'
    '### Mục 5 – Thiết kế phân vùng mạng cho cấp 3–4\n'
    'Nguyên tắc: **tách vùng theo mức tin cậy**, mọi luồng giữa các vùng đi qua thiết bị kiểm soát; vùng dữ liệu nằm sâu nhất; vùng quản trị tách riêng và đi qua kiểm soát đặc quyền; mọi vùng gửi nhật ký về nơi tập trung. NĐ 331 Điều 30.8 yêu cầu rõ với cấp 3–4 thuê hạ tầng: các **vùng mạng tách lô-gic và có kiểm soát truy cập giữa các vùng**.\n'
    '\n'
    '```topo\n'
    '# Mô hình phân vùng tham khảo cho hệ thống cấp độ 3–4 (minh hoạ khái niệm)\n'
    '🌐 Internet ; vùng không tin cậy\n'
    '🛡️ FW biên + Anti-DDoS ; lớp kiểm soát 1\n'
    '🧱 DMZ ; web, reverse proxy, mail relay (có WAF)\n'
    '🛡️ FW nội bộ + IPS ; lớp kiểm soát 2\n'
    '🖥️ Vùng máy chủ ứng dụng ; app server nội bộ\n'
    '🗄️ Vùng CSDL ; DB, tường lửa CSDL, mã hoá\n'
    '👥 Vùng người dùng ; PC nhân viên, VPN truy cập từ xa\n'
    '🔑 Vùng quản trị ; bastion/PAM, tài khoản đặc quyền\n'
    '📊 SIEM / Log tập trung ; thu log mọi vùng, giám sát SOC\n'
    '-- HTTPS | Internet | FW biên + Anti-DDoS\n'
    '-- chỉ cổng cần thiết | FW biên + Anti-DDoS | DMZ\n'
    '-- chỉ luồng ứng dụng | DMZ | FW nội bộ + IPS\n'
    '-- chỉ cổng ứng dụng | FW nội bộ + IPS | Vùng máy chủ ứng dụng\n'
    '-- truy vấn SQL | Vùng máy chủ ứng dụng | Vùng CSDL\n'
    '-- truy cập qua kiểm soát | Vùng người dùng | FW nội bộ + IPS\n'
    '-- SSH/RDP qua bastion | Vùng quản trị | Vùng máy chủ ứng dụng\n'
    '-- syslog/agent | Vùng CSDL | SIEM / Log tập trung\n'
    '= Không có đường đi thẳng từ Internet hoặc DMZ tới CSDL; quản trị và log đi kênh riêng.\n'
    '```\n'
    '\n'
    '| Vùng | Thiết bị/biện pháp thường gặp | Ghi chú |\n'
    '|---|---|---|\n'
    '| Biên/Internet | Tường lửa, chống DDoS, VPN | Điểm vào duy nhất, có dự phòng |\n'
    '| DMZ | WAF, reverse proxy | Chỉ đặt dịch vụ phải ra Internet |\n'
    '| Máy chủ nội bộ | Tường lửa/IPS giữa vùng, EDR | Chỉ mở cổng cần thiết |\n'
    '| CSDL | Tường lửa CSDL, mã hoá, sao lưu | Chỉ ứng dụng được truy vấn |\n'
    '| Quản trị | Bastion/PAM, xác thực mạnh | Cấp 4: PIM/PAM theo tài liệu Cục ATTT |\n'
    '| Người dùng | NAC/VPN, chống mã độc | Không đi thẳng vào CSDL |\n'
    '\n'
    '- **Dự phòng**: hệ thống cấp 3–4 cần phương án dự phòng, ứng cứu sự cố, khôi phục sau thảm họa là một trong 7 nội dung của phương án (Điều 19.2e NĐ 85; Điều 29 NĐ 331).\n'
    '- **Mô hình 4 lớp** (Cục ATTT): lực lượng tại chỗ; giám sát bởi SOC/doanh nghiệp chuyên nghiệp; kiểm tra, đánh giá độc lập; kết nối với hệ thống giám sát quốc gia.\n'
    '\n'
    '### Mục 6 – Ánh xạ kiểm soát, kiểm tra đánh giá, so với ISO 27001\n'
    '| Yêu cầu (nhóm) | Biện pháp kỹ thuật cụ thể | Bằng chứng khi đánh giá |\n'
    '|---|---|---|\n'
    '| An toàn mạng | Chính sách tường lửa mặc định chặn (default deny), IPS, VLAN/vùng, VPN | Bảng rule, sơ đồ vùng |\n'
    '| An toàn máy chủ | Quản lý bản vá, hardening, chống mã độc/EDR, tắt dịch vụ thừa | Báo cáo quét, lịch vá |\n'
    '| An toàn ứng dụng | WAF, kiểm thử bảo mật, xác thực mạnh (MFA), phân quyền | Báo cáo pentest, cấu hình MFA |\n'
    '| An toàn dữ liệu | Mã hoá, sao lưu định kỳ có kiểm tra khôi phục, kiểm soát truy cập | Nhật ký sao lưu, kết quả restore |\n'
    '| Giám sát | SIEM, log tập trung, SOC, đồng bộ giờ | Cảnh báo, báo cáo giám sát |\n'
    '\n'
    '**Kiểm tra, đánh giá** (TT 12/2022; tài liệu Cục ATTT): kiểm tra tuân thủ pháp luật về bảo đảm theo cấp độ; kiểm tra hiệu quả biện pháp theo phương án đã duyệt; phát hiện mã độc, lỗ hổng, điểm yếu, thử nghiệm xâm nhập (có thể gồm đánh giá mã nguồn). Hình thức: hộp đen, hộp xám, hộp trắng (NĐ 331 Điều 27 cũng nêu ba hình thức). Báo cáo hằng năm: chốt số liệu từ 15/12 năm trước đến 14/12, đơn vị gửi chủ quản trước 20/12, chủ quản gửi cơ quan quản lý trước 25/12 (TT 12/2022; NĐ 331 Điều 35–36 giữ mốc 15/12–14/12, 20/12, 25/12, nơi nhận là Bộ Công an).\n'
    '\n'
    '| ISO/IEC 27001:2022 | Quy định theo cấp độ (VN) |\n'
    '|---|---|\n'
    '| Chứng nhận tự nguyện, hệ thống quản lý (ISMS), 93 biện pháp Annex A (4 nhóm) | Bắt buộc pháp lý với hệ thống thuộc phạm vi áp dụng, kèm hồ sơ cấp độ được phê duyệt |\n'
    '| Phạm vi do tổ chức tự xác định, dựa trên rủi ro | Cấp độ do tiêu chí pháp luật quyết định, yêu cầu cơ bản là mức tối thiểu |\n'
    '| Đánh giá bởi tổ chức chứng nhận | Thẩm định bởi cơ quan có thẩm quyền; đánh giá định kỳ bởi tổ chức được cấp phép/chỉ định |\n'
    '\n'
    '- Hai khung **bổ trợ**: có ISO 27001 không thay thế hồ sơ cấp độ, nhưng chính sách, quản lý rủi ro, kiểm toán nội bộ trong ISMS có thể dùng làm bằng chứng cho nhóm yêu cầu quản lý.\n'
    '\n'
    '### 🖥️ Xem giao diện & thực hành\n'
    '- [Cổng văn bản Chính phủ](https://vanban.chinhphu.vn) và [Công báo](https://congbao.chinhphu.vn) để đọc toàn văn NĐ 331/2026, Luật 116/2025.\n'
    '- [Cục An toàn thông tin](https://ais.gov.vn) (tài liệu TT 12/2022) và [ISO 27001](https://www.iso.org/standard/27001).\n'
    '\n'
    '> Nguồn: Nghị định 85/2016/NĐ-CP; Luật An ninh mạng 116/2025/QH15; Nghị định 331/2026/NĐ-CP; Thông tư 12/2022/TT-BTTTT; TCVN 11930:2017; ISO/IEC 27001:2022.\n'
)

PARTS = [
    ('Mục 1 – Khung pháp lý & nguyên tắc bảo đảm theo cấp độ', [
        ('M6 · Hiệu lực Luật ANM 2025 · Nhận biết',
         'Về khung pháp lý hiện hành, Luật An ninh mạng số **116/2025/QH15** (hợp nhất và thay thế Luật An toàn thông tin mạng 2015 cùng Luật An ninh mạng 2018) **có hiệu lực thi hành từ ngày nào**?',
         ['Ngày 01 tháng 7 năm 2026, theo Điều 44 của chính luật này',
          'Ngày 19 tháng 8 năm 2026, cùng ngày Nghị định hướng dẫn cấp độ có hiệu lực',
          'Ngày 01 tháng 7 năm 2016, cùng ngày Nghị định 85/2016/NĐ-CP có hiệu lực',
          'Ngày 01 tháng 10 năm 2022, cùng ngày Thông tư 12/2022/TT-BTTTT có hiệu lực'],
         0,
         {'ok': 'Điều 44 Luật 116/2025/QH15 quy định hiệu lực từ 01/7/2026 và đồng thời làm hai luật trước (Luật ATTT mạng 86/2015/QH13, Luật ANM 24/2018/QH14) hết hiệu lực. Từ mốc này thuật ngữ pháp lý chuyển sang gọi là an ninh mạng.',
          'B': 'Ngày 19/8/2026 là hiệu lực của Nghị định 331/2026/NĐ-CP, văn bản hướng dẫn chi tiết sau luật. Nghị định ra sau luật nên có mốc riêng, không trùng với hiệu lực của luật.',
          'C': 'Ngày 01/7/2016 là hiệu lực của Nghị định 85/2016/NĐ-CP (và của Luật ATTT mạng 2015), tức khung cũ đã được thay thế ở mức luật; nó không phải mốc của luật mới.',
          'D': 'Mốc 01/10/2022 gắn với Thông tư 12/2022/TT-BTTTT, một văn bản hướng dẫn cấp bộ về hồ sơ cấp độ. Thông tư không thể là mốc hiệu lực của một đạo luật do Quốc hội ban hành.'}),
        ('M6 · Nguyên tắc nguồn lực · Nhận biết',
         'Theo **Điều 4 Nghị định 85/2016/NĐ-CP**, việc **phân bổ, bố trí nguồn lực** để bảo đảm an toàn hệ thống thông tin được thực hiện theo thứ tự nào?',
         ['Ưu tiên từ hệ thống cấp độ cao xuống hệ thống cấp độ thấp',
          'Ưu tiên hệ thống cấp độ thấp trước để nhanh có kết quả diện rộng',
          'Chia đều nguồn lực cho mọi hệ thống bất kể cấp độ của từng hệ thống',
          'Ưu tiên hệ thống có nhiều người dùng nhất, không xét đến cấp độ'],
         0,
         {'ok': 'Điều 4 khoản 3 yêu cầu phân bổ nguồn lực theo thứ tự ưu tiên từ cấp độ cao xuống cấp độ thấp, vì hệ thống càng quan trọng thì hậu quả mất an toàn càng lớn. NĐ 331/2026 (Điều 6) giữ cùng nguyên tắc.',
          'B': 'Làm ngược lại sẽ để hệ thống cấp 4, cấp 5 (quan trọng nhất) thiếu nguồn lực. Đây là cách sắp xếp trái với nguyên tắc ưu tiên cấp cao trước của Điều 4.',
          'C': 'Chia đều bỏ qua việc cấp độ phản ánh mức tổn hại khi sự cố. Văn bản không đặt nguyên tắc chia đều mà đặt thứ tự ưu tiên theo cấp độ.',
          'D': 'Số người dùng chỉ là một tiêu chí khi xác định cấp độ (ví dụ ngưỡng 10.000 người dùng ở cấp 2/3), còn việc phân bổ nguồn lực căn cứ vào cấp độ đã xác định, không phải riêng số người dùng.'}),
        ('M6 · Vai trò TCVN 11930 · Thông hiểu',
         'Trong bộ văn bản bảo đảm an toàn hệ thống thông tin theo cấp độ, **TCVN 11930:2017** đóng vai trò gì, phân biệt với Nghị định 85/2016 và Thông tư 12/2022?',
         ['Là tiêu chuẩn quốc gia nêu yêu cầu cơ bản về quản lý và kỹ thuật cho từng cấp độ',
          'Là văn bản quy định thẩm quyền thẩm định và phê duyệt cấp độ của từng cơ quan',
          'Là văn bản quy định mẫu báo cáo định kỳ hằng năm và thời điểm chốt số liệu',
          'Là chỉ thị của Thủ tướng yêu cầu các bộ, ngành triển khai mô hình bảo vệ 4 lớp'],
         0,
         {'ok': 'TCVN 11930:2017 là tiêu chuẩn kỹ thuật: liệt kê yêu cầu cơ bản (nhóm quản lý và nhóm kỹ thuật: mạng, máy chủ, ứng dụng, dữ liệu) theo từng cấp độ để phương án bảo đảm đối chiếu (NĐ 85 Điều 19.1). Nguồn thứ cấp cho biết TCVN 14423:2026 đã thay thế, cần kiểm tra khi thi.',
          'B': 'Thẩm quyền thẩm định, phê duyệt do Nghị định quy định (NĐ 85/2016 Điều 12; NĐ 331/2026 Điều 18). Tiêu chuẩn kỹ thuật không phân chia thẩm quyền hành chính.',
          'C': 'Mẫu báo cáo định kỳ và mốc 15/12–14/12 thuộc nội dung hướng dẫn của Thông tư 12/2022/TT-BTTTT, không phải của một tiêu chuẩn quốc gia về yêu cầu kỹ thuật.',
          'D': 'Yêu cầu triển khai mô hình bảo vệ nhiều lớp là chỉ đạo hành chính của Thủ tướng (Chỉ thị 14/CT-TTg năm 2019 và các chỉ thị sau). Tiêu chuẩn TCVN không phải chỉ thị và không giao nhiệm vụ cho bộ, ngành.'}),
        ('M6 · Chuyển tiếp Điều 45 · Thông hiểu',
         'Một hệ thống thông tin đã được phê duyệt **cấp độ 3** theo quy định cũ. Theo **Điều 45 Luật An ninh mạng 116/2025/QH15**, khi luật mới có hiệu lực thì hệ thống này được xử lý thế nào?',
         ['Giữ nguyên cấp độ, và trong 12 tháng phải bảo đảm điều kiện, biện pháp tương ứng cấp độ đó',
          'Mất hiệu lực cấp độ ngay, chủ quản phải lập lại toàn bộ hồ sơ rồi mới được vận hành',
          'Tự động hạ xuống cấp độ 2 vì tiêu chí luật mới nới lỏng so với văn bản trước đây',
          'Giữ nguyên cấp độ và được miễn mọi yêu cầu mới vì đã có phê duyệt từ trước'],
         0,
         {'ok': 'Điều 45 khoản 1: hệ thống đã được xác định cấp độ theo Luật ATTT mạng 2015 được giữ nguyên cấp độ; trong 12 tháng kể từ ngày luật có hiệu lực, chủ quản phải bảo đảm điều kiện, tiêu chuẩn, biện pháp bảo vệ an ninh mạng tương ứng cấp độ. Cần đọc điều này cùng quy định chuyển tiếp của NĐ 331/2026.',
          'B': 'Luật không làm mất hiệu lực các cấp độ đã phê duyệt; ngược lại điều chuyển tiếp được viết ra để bảo toàn cấp độ cũ và chỉ đặt thời hạn bổ sung biện pháp.',
          'C': 'Luật không tự động hạ cấp. Cấp độ chỉ thay đổi khi chủ quản xác định lại theo trình tự lần đầu (NĐ 85 Điều 18, NĐ 331 Điều 25), ví dụ khi tiêu chí hay phạm vi hệ thống thay đổi.',
          'D': 'Giữ cấp độ không có nghĩa được miễn yêu cầu mới: Điều 45 đặt thời hạn 12 tháng chính là để hệ thống đáp ứng điều kiện, tiêu chuẩn, biện pháp theo luật mới.'}),
        ('M6 · Đơn vị chuyên trách · Vận dụng',
         'Một sở có hệ thống cấp độ 3 nhưng **chưa có đơn vị chuyên trách về an toàn thông tin độc lập**. Theo **Điều 20 khoản 1 NĐ 85/2016**, người đứng đầu (chủ quản) xử lý ra sao?',
         ['Chỉ định đơn vị CNTT làm nhiệm vụ chuyên trách, hoặc lập bộ phận chuyên trách thuộc đơn vị đó',
          'Giao nhà cung cấp dịch vụ bên ngoài làm chủ quản hệ thống thay cho cơ quan',
          'Hoãn xác định cấp độ cho tới khi cơ quan có biên chế đơn vị chuyên trách độc lập',
          'Giao đơn vị vận hành tự thẩm định và tự phê duyệt hồ sơ cấp độ của chính mình'],
         0,
         {'ok': 'Điều 20.1.b NĐ 85/2016 cho phép chỉ định đơn vị CNTT làm nhiệm vụ đơn vị chuyên trách ATTT, hoặc thành lập/chỉ định bộ phận chuyên trách trực thuộc đơn vị CNTT. NĐ 331/2026 Điều 31 cũng cho chỉ định đơn vị CNTT/chuyển đổi số đảm nhiệm vai trò này.',
          'B': 'Chủ quản là cơ quan, tổ chức quản lý trực tiếp hệ thống và không thể chuyển cho nhà cung cấp dịch vụ; thuê dịch vụ chỉ ảnh hưởng đến việc xác định đơn vị vận hành.',
          'C': 'Không có quy định cho hoãn xác định cấp độ vì thiếu biên chế; thiếu đơn vị chuyên trách thì phải chỉ định phương án thay thế để vẫn thực hiện thẩm định, phê duyệt đúng hạn.',
          'D': 'Đơn vị vận hành là bên lập hồ sơ nên không được tự thẩm định hồ sơ của mình; việc thẩm định thuộc đơn vị chuyên trách, và tách vai trò để bảo đảm tính khách quan.'}),
        ('M6 · Rà soát căn cứ pháp lý · Phân tích',
         'Biên bản rà soát căn cứ pháp lý của một hồ sơ cấp độ **lập tháng 10/2026** ghi như sau. **Điểm nào cần sửa nhất** để hồ sơ không viện dẫn văn bản đã hết hiệu lực?\n\n'
         '```\n'
         'Căn cứ pháp lý của hồ sơ đề xuất cấp độ (10/2026)\n'
         '1. Luật An toàn thông tin mạng 86/2015/QH13   (nền tảng phân loại cấp độ)\n'
         '2. Nghị định 85/2016/NĐ-CP                    (tiêu chí 5 cấp độ)\n'
         '3. Thông tư 12/2022/TT-BTTTT                  (hướng dẫn thuyết minh, kiểm tra đánh giá)\n'
         '```',
         ['Mục 1: luật ATTT mạng 2015 đã hết hiệu lực từ 01/7/2026, cần dẫn Luật An ninh mạng 116/2025',
          'Mục 2: nghị định không được quy định tiêu chí cấp độ, chỉ luật mới có quyền này',
          'Mục 3: thông tư chỉ do Bộ Công an ban hành nên không thể dùng làm căn cứ hồ sơ',
          'Không có điểm nào cần sửa vì cả luật cũ lẫn mới cùng tồn tại song song đến 2027'],
         0,
         {'ok': 'Luật 116/2025/QH15 có hiệu lực 01/7/2026 và làm Luật ATTT mạng 2015 hết hiệu lực (Điều 44 khoản 2), trong khi Điều 8 của luật mới quy định 5 cấp độ. Hồ sơ lập sau mốc này phải dẫn luật mới; các nghị định, thông tư cũng cần đối chiếu tình trạng hiệu lực với NĐ 331/2026.',
          'B': 'Luật 116/2025 (Điều 8 khoản 2) chính là giao Chính phủ quy định chi tiết tiêu chí cấp độ bằng nghị định, nên nghị định có quyền này và không phải điểm sai.',
          'C': 'Thông tư 12/2022/TT-BTTTT do Bộ Thông tin và Truyền thông ban hành, không phải Bộ Công an; nêu như vậy là sai sự thật, nên đây không phải điểm cần sửa của biên bản.',
          'D': 'Điều 44 quy định luật cũ hết hiệu lực từ 01/7/2026; Điều 45 chỉ bảo toàn các cấp độ đã phê duyệt và cho thời gian bổ sung biện pháp, không giữ luật cũ tồn tại song song.'}),
    ]),
    ('Mục 2 – Phân loại hệ thống thông tin & tiêu chí 5 cấp độ', [
        ('M6 · Tiêu chí cấp độ 1 · Nhận biết',
         'Theo **Điều 7 Nghị định 85/2016/NĐ-CP**, hệ thống thông tin **cấp độ 1** là hệ thống có tiêu chí nào?',
         ['Phục vụ hoạt động nội bộ của cơ quan, tổ chức và chỉ xử lý thông tin công cộng',
          'Phục vụ nội bộ, có xử lý thông tin riêng hoặc thông tin cá nhân của người sử dụng',
          'Cung cấp dịch vụ công trực tuyến mức độ 2 trở xuống cho người dân, doanh nghiệp',
          'Là hạ tầng thông tin phục vụ hoạt động của một cơ quan, tổ chức duy nhất'],
         0,
         {'ok': 'Cấp độ 1 là mức thấp nhất: hệ thống chỉ phục vụ nội bộ và chỉ chứa thông tin công cộng (công khai cho mọi đối tượng, không cần xác định danh tính), nên tổn hại khi sự cố chỉ ở mức quyền lợi hợp pháp của tổ chức, cá nhân.',
          'B': 'Nội bộ nhưng có thông tin riêng hoặc thông tin cá nhân là tiêu chí của cấp độ 2 (Điều 8 khoản 1): chỉ cần có thêm một loại thông tin không công khai là hệ thống đã lên cấp.',
          'C': 'Dịch vụ công trực tuyến mức độ 2 trở xuống phục vụ người dân là tiêu chí cấp độ 2 (Điều 8 khoản 2a), vì có đối tượng sử dụng bên ngoài cơ quan.',
          'D': 'Hạ tầng thông tin phục vụ một cơ quan, tổ chức cũng là tiêu chí cấp độ 2 (Điều 8 khoản 3). Cấp 3 mới là hạ tầng dùng chung phạm vi ngành hoặc tỉnh.'}),
        ('M6 · Phân loại thông tin · Nhận biết',
         'Theo **Điều 6 Nghị định 85/2016/NĐ-CP**, **thông tin bí mật nhà nước** gồm các mức nào?',
         ['Mật, Tối mật, Tuyệt mật theo pháp luật về bảo vệ bí mật nhà nước',
          'Công khai, Hạn chế, Nội bộ theo quy định của từng cơ quan',
          'Thông tin công cộng, thông tin riêng, thông tin cá nhân theo thuộc tính chủ thể',
          'Mức tổn hại thấp, trung bình, cao theo khung quản lý rủi ro của hệ thống'],
         0,
         {'ok': 'Điều 6 khoản 1 điểm d định nghĩa thông tin bí mật nhà nước là thông tin ở mức Mật, Tối mật, Tuyệt mật theo luật bảo vệ bí mật nhà nước. Hệ thống xử lý loại thông tin này thuộc nhóm cấp độ 3 trở lên (Điều 9–11).',
          'B': 'Công khai, Hạn chế, Nội bộ là cách gắn nhãn tài liệu tuỳ tổ chức (như phân loại thông tin ISO 27001), không phải thang bí mật nhà nước do luật quy định.',
          'C': 'Thông tin công cộng, riêng, cá nhân là ba nhóm khác trong cùng Điều 6; bí mật nhà nước là nhóm thứ tư, tách riêng chứ không phải tên chung của ba nhóm này.',
          'D': 'Thấp, trung bình, cao là thang đánh giá rủi ro hoặc tác động, không phải mức bí mật; mức bí mật là phân loại thông tin do pháp luật chuyên ngành quy định.'}),
        ('M6 · Cổng dịch vụ công · Thông hiểu',
         'Cổng **dịch vụ công trực tuyến mức độ 3** của một tỉnh xử lý thông tin cá nhân của người dân. **Theo NĐ 85/2016**, hệ thống này được xác định cấp độ mấy và vì sao?',
         ['Cấp độ 3, vì cung cấp dịch vụ công trực tuyến mức độ 3 trở lên (Điều 9 khoản 2a)',
          'Cấp độ 2, vì chỉ có thông tin cá nhân và không xử lý bí mật nhà nước',
          'Cấp độ 4, vì phạm vi phục vụ cả tỉnh nên phải thuộc nhóm hệ thống quốc gia',
          'Cấp độ 1, vì thông tin trên cổng đều đã công khai trên mạng Internet'],
         0,
         {'ok': 'Điều 9 khoản 2a xếp vào cấp 3 hệ thống cung cấp thông tin và dịch vụ công trực tuyến từ mức độ 3 trở lên. Chỉ cần thoả một trong các tiêu chí là đủ, và ví dụ này còn có thể thoả tiêu chí dữ liệu người dùng.',
          'B': 'Xử lý thông tin cá nhân mà không có bí mật nhà nước là cấp 2 cho hệ thống nội bộ, nhưng với hệ thống phục vụ người dân thì mức dịch vụ công trực tuyến từ 3 đã kéo lên cấp 3.',
          'C': 'Cấp 4 dành cho hệ thống quốc gia phục vụ Chính phủ điện tử vận hành 24/7 hoặc hạ tầng toàn quốc; phạm vi một tỉnh chưa đủ để lên cấp 4.',
          'D': 'Cổng có tiếp nhận và xử lý hồ sơ của người dân nên không chỉ có thông tin công cộng; cấp 1 chỉ dành cho hệ thống nội bộ chỉ chứa thông tin công khai.'}),
        ('M6 · Hệ thống nhiều thành phần · Thông hiểu',
         'Một hệ thống thông tin gồm ba phân hệ có cấp độ lần lượt là **cấp 2, cấp 2 và cấp 3**. **Theo Điều 5 khoản 2 Nghị định 85/2016**, cấp độ của toàn hệ thống được xác định thế nào?',
         ['Là cấp cao nhất trong các thành phần, tức cấp độ 3',
          'Là cấp phổ biến nhất trong các thành phần, tức cấp độ 2',
          'Là cấp trung bình cộng của các thành phần, làm tròn thành cấp độ 2',
          'Là tổng các cấp thành phần, nên hệ thống thuộc cấp độ cao hơn nữa'],
         0,
         {'ok': 'Điều 5 khoản 2 quy định hệ thống gồm nhiều thành phần với cấp khác nhau thì cấp của hệ thống là cấp cao nhất. NĐ 331/2026 (Điều 8) tiếp tục áp cấp cao nhất và cấm tách hoặc gộp hình thức để hạ cấp.',
          'B': 'Chọn theo số đông sẽ khiến phân hệ cấp 3 (quan trọng hơn) được bảo vệ ở mức thấp. Văn bản không dùng nguyên tắc đa số mà lấy cấp cao nhất để không có điểm yếu.',
          'C': 'Trung bình cộng làm giảm cấp của thành phần quan trọng nhất; văn bản không dùng cách tính trung bình cho cấp độ.',
          'D': 'Cấp độ là thang phân loại 1–5, không cộng dồn. Cộng các cấp độ không có ý nghĩa pháp lý và không có trong văn bản.'}),
        ('M6 · Ngưỡng người dùng · Vận dụng',
         'Một hệ thống cung cấp **dịch vụ trực tuyến khác** (không thuộc danh mục kinh doanh có điều kiện), xử lý thông tin riêng và cá nhân của **12.000 người sử dụng**. **Theo NĐ 85/2016**, cấp độ tối thiểu là mấy?',
         ['Cấp độ 3, vì từ 10.000 người sử dụng trở lên (Điều 9 khoản 2c)',
          'Cấp độ 2, vì dịch vụ không thuộc danh mục kinh doanh có điều kiện',
          'Cấp độ 2, vì chỉ riêng dưới 100.000 người dùng thì chưa phải cấp 3',
          'Cấp độ 4, vì số người dùng vượt mười nghìn là hệ thống quy mô quốc gia'],
         0,
         {'ok': 'Điều 8 khoản 2c đặt cấp 2 cho dịch vụ xử lý thông tin của dưới 10.000 người; Điều 9 khoản 2c đặt cấp 3 từ 10.000 người trở lên. 12.000 vượt ngưỡng nên tối thiểu cấp 3. Lưu ý NĐ 331/2026 đổi ngưỡng sang số chủ thể dữ liệu (100.000 dữ liệu cơ bản, 10.000 dữ liệu nhạy cảm).',
          'B': 'Không thuộc danh mục có điều kiện chỉ loại trừ tiêu chí cấp 3 theo ngành nghề; tiêu chí số người dùng vẫn là điều kiện độc lập, chỉ cần thoả một tiêu chí là đủ lên cấp cao hơn.',
          'C': 'Ngưỡng 100.000 chủ thể là của NĐ 331/2026 cho dữ liệu cơ bản, không phải NĐ 85/2016. Câu hỏi nêu rõ theo NĐ 85 nên ngưỡng áp dụng là 10.000 người sử dụng.',
          'D': 'Cấp 4 gắn với bí mật nhà nước tổn hại nghiêm trọng, hệ thống quốc gia Chính phủ điện tử 24/7, hạ tầng toàn quốc hoặc điều khiển công trình cấp I; số người dùng không đưa lên cấp 4.'}),
        ('M6 · Xếp cấp danh mục hệ thống · Phân tích',
         'Bảng kiểm kê của một sở có ba hệ thống. **Theo NĐ 85/2016**, bộ cấp độ nào dưới đây là **đúng** cho (HT-1, HT-2, HT-3)?\n\n'
         '```\n'
         'HT-1  Trang tin nội bộ, chỉ đăng thông tin công khai, người dùng là cán bộ sở\n'
         'HT-2  Cổng dịch vụ công trực tuyến mức độ 4 của tỉnh, có xử lý hồ sơ cá nhân\n'
         'HT-3  SCADA điều khiển, vận hành công trình xây dựng cấp I\n'
         '```',
         ['HT-1 cấp 1, HT-2 cấp 3, HT-3 cấp 4',
          'HT-1 cấp 2, HT-2 cấp 3, HT-3 cấp 5',
          'HT-1 cấp 1, HT-2 cấp 4, HT-3 cấp 4',
          'HT-1 cấp 1, HT-2 cấp 2, HT-3 cấp 3'],
         0,
         {'ok': 'HT-1 nội bộ và chỉ thông tin công cộng là cấp 1 (Điều 7). HT-2 là dịch vụ công trực tuyến mức độ 3 trở lên nên cấp 3 (Điều 9 khoản 2a). HT-3 điều khiển công nghiệp cho công trình cấp I là cấp 4 (Điều 10 khoản 4); công trình cấp II–IV mới là cấp 3.',
          'B': 'HT-1 không có thông tin riêng hay cá nhân nên chưa lên cấp 2, và HT-3 chỉ lên cấp 5 khi là công trình cấp đặc biệt hoặc liên quan an ninh quốc gia (Điều 11 khoản 4).',
          'C': 'HT-2 chỉ ở cấp 4 nếu là hệ thống quốc gia vận hành 24/7 hoặc hạ tầng toàn quốc; cổng dịch vụ công của một tỉnh thuộc cấp 3 theo tiêu chí mức độ dịch vụ.',
          'D': 'HT-2 mức độ 4 vượt xa ngưỡng cấp 2 (mức độ 2 trở xuống) và HT-3 điều khiển công trình cấp I thuộc cấp 4 chứ không phải cấp 3; đây là cách xếp thấp hơn quy định.'}),
    ]),
    ('Mục 3 – Hồ sơ đề xuất cấp độ & thẩm quyền thẩm định, phê duyệt', [
        ('M6 · Thành phần hồ sơ · Nhận biết',
         'Theo **Điều 15 Nghị định 85/2016/NĐ-CP**, thành phần nào của hồ sơ đề xuất cấp độ **chỉ bắt buộc** với hệ thống đề xuất **cấp độ 4 hoặc cấp độ 5**?',
         ['Ý kiến về mặt chuyên môn của đơn vị chuyên trách về an toàn thông tin của chủ quản',
          'Tài liệu mô tả, thuyết minh tổng quan về hệ thống thông tin được đề xuất',
          'Tài liệu thiết kế sơ bộ hoặc thiết kế thi công của hệ thống thông tin',
          'Tài liệu thuyết minh phương án bảo đảm an toàn thông tin theo cấp độ'],
         0,
         {'ok': 'Hồ sơ có 5 thành phần; bốn thành phần đầu (mô tả tổng quan, thiết kế, thuyết minh cấp độ, thuyết minh phương án) áp dụng cho mọi cấp, còn thành phần thứ năm là ý kiến chuyên môn của đơn vị chuyên trách chỉ bắt buộc với cấp 4 hoặc 5.',
          'B': 'Tài liệu mô tả, thuyết minh tổng quan là thành phần thứ nhất và luôn phải có, kể cả hệ thống cấp 1; nó không phải điểm riêng của cấp 4, 5.',
          'C': 'Tài liệu thiết kế luôn bắt buộc: thiết kế sơ bộ với dự án mới, thiết kế thi công đã phê duyệt với hệ thống đang vận hành, nên không chỉ dành cho cấp cao.',
          'D': 'Thuyết minh phương án bảo đảm là thành phần phải có ở mọi cấp, vì nó là cơ sở để thẩm định sự phù hợp giữa cấp độ và biện pháp bảo vệ.'}),
        ('M6 · Thẩm quyền cấp độ 3 · Nhận biết',
         'Theo **Điều 12 khoản 2 Nghị định 85/2016/NĐ-CP**, với hệ thống đề xuất **cấp độ 3**, ai **thẩm định** và ai **phê duyệt** hồ sơ?',
         ['Đơn vị chuyên trách của chủ quản thẩm định; chủ quản phê duyệt',
          'Đơn vị chuyên trách của chủ quản vừa thẩm định vừa phê duyệt hồ sơ',
          'Bộ Thông tin và Truyền thông thẩm định; chủ quản phê duyệt hồ sơ',
          'Bộ Thông tin và Truyền thông thẩm định; Thủ tướng phê duyệt hồ sơ'],
         0,
         {'ok': 'Với cấp 3, việc thẩm định vẫn nằm ở đơn vị chuyên trách của chủ quản nhưng phê duyệt nâng lên người đứng đầu là chủ quản, để tách người thẩm định và người quyết định. NĐ 331/2026 Điều 18 giữ cách phân công này.',
          'B': 'Vừa thẩm định vừa phê duyệt bởi đơn vị chuyên trách là mô hình dành cho cấp 1 và cấp 2 (Điều 12 khoản 1); lên cấp 3 thì chủ quản phải phê duyệt.',
          'C': 'Thẩm định ở cơ quan trung ương là quy định cho cấp 4 và cấp 5 (Điều 12 khoản 3); hồ sơ cấp 3 không phải gửi lên Bộ.',
          'D': 'Thủ tướng chỉ phê duyệt Danh mục hệ thống cấp độ 5 (danh mục hệ thống quan trọng quốc gia), không phê duyệt từng hồ sơ cấp 3.'}),
        ('M6 · Thẩm quyền cấp độ 4 theo NĐ 331 · Thông hiểu',
         'Theo **Nghị định 331/2026/NĐ-CP**, cơ quan nào **chủ trì thẩm định** hồ sơ đề xuất cấp độ 4 của một hệ thống dân sự (không thuộc quân sự, cơ yếu)?',
         ['Bộ Công an chủ trì, phối hợp chủ quản và các bộ, ngành liên quan',
          'Bộ Thông tin và Truyền thông chủ trì, như quy định của Nghị định 85/2016',
          'Đơn vị chuyên trách của chủ quản, giống như đối với hệ thống cấp độ 3',
          'Thủ tướng Chính phủ trực tiếp thẩm định rồi phê duyệt hồ sơ cấp độ 4'],
         0,
         {'ok': 'NĐ 331/2026 chuyển đầu mối thẩm định cấp 4, 5 sang Bộ Công an (Bộ Quốc phòng với hệ thống quân sự, Ban Cơ yếu Chính phủ với hệ thống cơ yếu); chủ quản phê duyệt hồ sơ cấp 4. Cần phân biệt với NĐ 85/2016 vốn giao Bộ TT&TT.',
          'B': 'Bộ TT&TT là đầu mối theo Nghị định 85/2016 (Điều 12 khoản 3a). Với Nghị định 331/2026 thì đầu mối là Bộ Công an; chọn phương án này là áp dụng nhầm văn bản cũ.',
          'C': 'Đơn vị chuyên trách chỉ thẩm định cấp 3 và cho ý kiến chuyên môn với cấp 4, 5; việc thẩm định cấp 4 do cơ quan trung ương chủ trì.',
          'D': 'Thủ tướng chỉ phê duyệt Danh mục hệ thống cấp 5; hồ sơ cấp 4 do chủ quản phê duyệt sau khi có ý kiến thẩm định của cơ quan chủ trì.'}),
        ('M6 · Thời hạn phê duyệt · Thông hiểu',
         'Theo **Điều 17 khoản 2 Nghị định 85/2016/NĐ-CP**, **thời gian xử lý hồ sơ phê duyệt** cấp độ tối đa là bao lâu kể từ ngày nhận đủ hồ sơ hợp lệ?',
         ['07 ngày làm việc',
          '15 ngày kể từ ngày nhận đủ hồ sơ hợp lệ',
          '30 ngày kể từ ngày nhận đủ hồ sơ hợp lệ',
          '05 ngày làm việc kể từ ngày nhận hồ sơ'],
         0,
         {'ok': 'Điều 17 khoản 2: thời gian xử lý hồ sơ phê duyệt tối đa 07 ngày làm việc; NĐ 331/2026 Điều 24 giữ nguyên mức 07 ngày làm việc. Đây là thời hạn của bước phê duyệt, tách khỏi thời hạn thẩm định ở bước trước.',
          'B': 'Mười lăm ngày là thời hạn thẩm định tối đa cho hệ thống đề xuất cấp độ 3 (Điều 16 khoản 2a NĐ 85), không phải thời hạn phê duyệt.',
          'C': 'Ba mươi ngày là thời hạn thẩm định tối đa cho cấp 4, 5 theo NĐ 85/2016 (Điều 16 khoản 2b); NĐ 331/2026 rút còn 25 ngày làm việc, và vẫn thuộc bước thẩm định.',
          'D': 'Năm ngày làm việc là thời hạn phản hồi, hướng dẫn bổ sung khi hồ sơ chưa hợp lệ theo NĐ 331/2026 (Điều 23), không phải thời gian phê duyệt.'}),
        ('M6 · Dự án mới · Vận dụng',
         'Chủ đầu tư chuẩn bị **dự án xây dựng mới** một hệ thống thông tin. Theo **Điều 13 Nghị định 85/2016/NĐ-CP**, **thuyết minh đề xuất cấp độ** được lập ở đâu?',
         ['Lồng ghép vào báo cáo nghiên cứu khả thi, dự án khả thi ứng dụng CNTT hoặc báo cáo đầu tư',
          'Lập riêng sau khi nghiệm thu hệ thống, trước lúc đưa vào vận hành chính thức',
          'Đưa vào hợp đồng của nhà thầu thi công, do nhà thầu tự xác định cấp độ',
          'Chờ hệ thống chạy ổn định sáu tháng rồi mới làm hồ sơ cấp độ'],
         0,
         {'ok': 'Điều 13 khoản 1: chủ đầu tư xây dựng thuyết minh đề xuất cấp độ và lồng ghép vào báo cáo nghiên cứu khả thi, dự án khả thi ứng dụng CNTT hoặc báo cáo đầu tư để cơ quan chức năng thẩm định cùng dự án; nhờ vậy chi phí bảo đảm an toàn được tính ngay từ đầu.',
          'B': 'Lập hồ sơ sau nghiệm thu khiến phương án bảo vệ không nằm trong thiết kế và chi phí dự án, làm trái nguyên tắc bảo đảm từ khâu thiết kế, xây dựng (Điều 4).',
          'C': 'Cấp độ do chủ quản xác định và phê duyệt theo thẩm quyền; nhà thầu thi công không có thẩm quyền tự xác định cấp độ thay cho chủ đầu tư và chủ quản.',
          'D': 'Hệ thống đang vận hành cũng phải được xác định cấp độ theo Điều 14; chờ vận hành sáu tháng là không có cơ sở và để hệ thống chạy khi chưa có phương án bảo vệ.'}),
        ('M6 · Đánh giá quy trình cấp 4 · Phân tích',
         'Nhật ký xử lý hồ sơ của hệ thống **đề xuất cấp độ 4** (đang vận hành, áp dụng NĐ 85/2016). **Thiếu sót chính** trong quy trình là gì?\n\n'
         '```\n'
         'B1  Đơn vị vận hành lập hồ sơ: mô tả tổng quan, thiết kế thi công, thuyết minh cấp độ, thuyết minh phương án\n'
         'B2  Đơn vị vận hành gửi hồ sơ thẳng tới Bộ TT&TT để thẩm định\n'
         'B3  Chủ quản phê duyệt hồ sơ cấp độ 4\n'
         '```',
         ['Thiếu ý kiến chuyên môn của đơn vị chuyên trách; hồ sơ phải do chủ quản trình sau bước đó',
          'Thiếu bước Thủ tướng phê duyệt, vì mọi hệ thống từ cấp 4 trở lên đều cần Thủ tướng',
          'Thiếu bước thẩm định nội bộ của đơn vị vận hành, vì đơn vị này phải tự thẩm định trước',
          'Thiếu bước Bộ TT&TT phê duyệt thay chủ quản, vì cấp 4 do Bộ phê duyệt'],
         0,
         {'ok': 'Điều 14 khoản 1d và Điều 15 khoản 5 yêu cầu với cấp 4, 5: đơn vị vận hành xin ý kiến chuyên môn của đơn vị chuyên trách, rồi trình chủ quản để chủ quản gửi cơ quan thẩm định. Quy trình trên bỏ bước ý kiến chuyên môn (thành phần thứ năm) và cho đơn vị vận hành gửi thẳng.',
          'B': 'Thủ tướng chỉ phê duyệt Danh mục hệ thống cấp 5. Với cấp 4 thẩm quyền phê duyệt là chủ quản (Điều 12 khoản 3d), nên bước B3 đã đúng.',
          'C': 'Đơn vị vận hành là bên lập hồ sơ, không có vai trò thẩm định; tự thẩm định hồ sơ của mình không phải là bước theo quy định và không thay được ý kiến chuyên môn.',
          'D': 'Với cấp 4 Bộ chỉ chủ trì thẩm định chứ không phê duyệt; chủ quản mới là bên phê duyệt hồ sơ, vì vậy B3 không sai.'}),
    ]),
    ('Mục 4 – Yêu cầu bảo đảm ATTT theo cấp độ (quản lý & kỹ thuật)', [
        ('M6 · Nội dung phương án bảo đảm · Nhận biết',
         'Phương án bảo đảm an toàn hệ thống thông tin theo **Điều 19 khoản 2 Nghị định 85/2016/NĐ-CP** gồm 7 nội dung. Nội dung nào dưới đây **không** nằm trong số đó?',
         ['Cấp chứng nhận ISO/IEC 27001 cho toàn bộ tổ chức bởi tổ chức quốc tế',
          'Giám sát an toàn thông tin đối với hệ thống đang vận hành thực tế',
          'Quản lý rủi ro an toàn thông tin của hệ thống theo cấp độ đề xuất',
          'Kết thúc vận hành, khai thác, thanh lý, hủy bỏ hệ thống thông tin'],
         0,
         {'ok': 'Bảy nội dung gồm: thiết kế xây dựng; vận hành; kiểm tra đánh giá; quản lý rủi ro; giám sát; dự phòng, ứng cứu sự cố, khôi phục sau thảm họa; kết thúc vận hành, thanh lý, hủy bỏ. Chứng nhận ISO 27001 là cơ chế tự nguyện của tổ chức, không phải một nội dung bắt buộc của phương án.',
          'B': 'Giám sát an toàn thông tin là nội dung thứ năm của phương án (điểm đ), nên đây là nội dung có trong danh sách chứ không phải đáp án.',
          'C': 'Quản lý rủi ro là nội dung thứ tư (điểm d), được TT 12/2022 bổ sung hướng dẫn riêng; nó thuộc phương án nên không phải đáp án cần chọn.',
          'D': 'Kết thúc vận hành, khai thác, thanh lý, hủy bỏ là nội dung cuối (điểm g), bảo đảm dữ liệu được xử lý an toàn khi ngừng hệ thống, nên có trong danh sách.'}),
        ('M6 · Nhóm yêu cầu kỹ thuật · Nhận biết',
         'Theo **Nghị định 331/2026/NĐ-CP**, nhóm **yêu cầu kỹ thuật** trong yêu cầu cơ bản về bảo đảm an ninh mạng theo cấp độ gồm những nội dung nào?',
         ['Bảo đảm an toàn mạng, máy chủ, ứng dụng và dữ liệu',
          'Chính sách, tổ chức, nguồn nhân lực và quản lý vận hành',
          'Bảo đảm an ninh vật lý, phòng cháy, chống sét và nguồn điện',
          'Pháp lý, hợp đồng, bảo hiểm an ninh mạng và truyền thông nội bộ'],
         0,
         {'ok': 'Yêu cầu cơ bản chia hai nhóm: quản lý (chính sách, tổ chức, nhân sự, thiết kế xây dựng, vận hành, rủi ro, kết thúc và hủy bỏ) và kỹ thuật (an toàn mạng, máy chủ, ứng dụng, dữ liệu), cùng là mức tối thiểu. Cách chia này kế thừa từ TCVN 11930:2017.',
          'B': 'Chính sách, tổ chức, nhân sự và quản lý vận hành thuộc nhóm yêu cầu quản lý, không phải nhóm kỹ thuật dù cả hai nhóm cùng nằm trong yêu cầu cơ bản.',
          'C': 'Nhóm yêu cầu kỹ thuật cơ bản không bao gồm an ninh vật lý; phần vật lý được đặt trong tiêu chuẩn riêng (phụ lục về an toàn vật lý), nên không thuộc nhóm kỹ thuật này.',
          'D': 'Hợp đồng, bảo hiểm và truyền thông nội bộ là biện pháp hỗ trợ tuỳ tổ chức, không nằm trong bốn lớp kỹ thuật của yêu cầu cơ bản do văn bản quy định.'}),
        ('M6 · Chu kỳ kiểm tra đánh giá · Thông hiểu',
         'Theo **Điều 20 khoản 2c Nghị định 85/2016/NĐ-CP**, chủ quản phải tổ chức kiểm tra, đánh giá an toàn thông tin và quản lý rủi ro đối với hệ thống **cấp độ 3 và cấp độ 4** với **chu kỳ** nào?',
         ['Định kỳ hằng năm',
          'Định kỳ sáu tháng một lần cho mọi hệ thống',
          'Định kỳ hai năm một lần, cùng đợt đánh giá tổng thể',
          'Chỉ khi có sự cố nghiêm trọng hoặc khi cơ quan chức năng yêu cầu'],
         0,
         {'ok': 'Điều 20.2c: tổng thể cơ quan mỗi 2 năm; hệ thống cấp 3 và 4 mỗi năm; hệ thống cấp 5 mỗi 6 tháng (hoặc đột xuất theo yêu cầu, cảnh báo). Chu kỳ ngắn dần khi cấp độ tăng vì rủi ro và tác động lớn hơn.',
          'B': 'Sáu tháng là chu kỳ của hệ thống cấp 5, cấp quan trọng nhất; áp dụng cho cấp 3, 4 là nhầm sang cấp cao hơn.',
          'C': 'Hai năm là chu kỳ kiểm tra, đánh giá và quản lý rủi ro tổng thể của toàn cơ quan, tổ chức, không phải chu kỳ riêng của từng hệ thống cấp 3, 4.',
          'D': 'Kiểm tra đột xuất là bổ sung bên cạnh lịch định kỳ chứ không thay thế; hệ thống cấp 3, 4 vẫn phải được kiểm tra theo chu kỳ cố định hằng năm.'}),
        ('M6 · Khác biệt cấp 3 và cấp 4 · Thông hiểu',
         'Theo **Nghị định 331/2026/NĐ-CP**, phương án bảo đảm của hệ thống **cấp 4** khác với **cấp 1–3** ở điểm nổi bật nào?',
         ['Cấp 4 phải bảo đảm sẵn sàng, phân tách và hạn chế lây lan khi một thành phần mất an ninh',
          'Cấp 4 được ưu tiên dùng chung giải pháp và tài nguyên với mọi hệ thống khác',
          'Cấp 4 chỉ cần tuân thủ yêu cầu quản lý còn phần kỹ thuật do nhà cung cấp lo',
          'Cấp 4 không phải kiểm tra, đánh giá định kỳ vì đã được cơ quan trung ương thẩm định'],
         0,
         {'ok': 'Theo nghị định: cấp 1–3 phương án cần xem xét dùng chung giải pháp, tài nguyên để tránh đầu tư trùng lặp; cấp 4–5 phải bảo đảm tính sẵn sàng, phân tách và hạn chế ảnh hưởng lan truyền khi một thành phần bị mất an ninh mạng. Ngoài ra cấp 4 còn khác ở hồ sơ (có ý kiến chuyên môn) và thẩm quyền thẩm định.',
          'B': 'Dùng chung tài nguyên là hướng khuyến khích cho cấp 1–3 để tiết kiệm; cấp 4 thiên về phân tách, sẵn sàng cao, nên mô tả này đảo ngược ý chính của khoản 5.',
          'C': 'Yêu cầu cơ bản của mọi cấp gồm cả quản lý lẫn kỹ thuật (mạng, máy chủ, ứng dụng, dữ liệu); không có quy định cho cấp 4 bỏ phần kỹ thuật.',
          'D': 'Thẩm định hồ sơ không thay cho kiểm tra định kỳ; hệ thống cấp 3, 4 vẫn phải kiểm tra, đánh giá hằng năm và do tổ chức chuyên môn được cấp phép hoặc chỉ định thực hiện.'}),
        ('M6 · Thuê dịch vụ đám mây · Vận dụng',
         'Một hệ thống **cấp độ 4** của cơ quan nhà nước được triển khai trên **dịch vụ điện toán đám mây thuê ngoài**. Sự cố lộ dữ liệu xảy ra do cấu hình sai phía nhà cung cấp. Theo **NĐ 331/2026/NĐ-CP**, ai chịu **trách nhiệm trực tiếp trước pháp luật** về bảo đảm an ninh mạng cho hệ thống này?',
         ['Người đứng đầu cơ quan chủ quản hệ thống; hợp đồng thuê chỉ phân chia nghĩa vụ kỹ thuật',
          'Riêng nhà cung cấp đám mây, vì sự cố phát sinh từ hạ tầng và cấu hình do họ quản lý',
          'Đơn vị chuyên trách an ninh mạng của chủ quản, người đứng đầu chỉ chịu trách nhiệm liên đới',
          'Bộ Công an, vì là cơ quan thẩm định hồ sơ đề xuất cấp độ 4 cho hệ thống dân sự này'],
         0,
         {'ok': 'NĐ 331/2026 quy định người đứng đầu cơ quan, tổ chức chủ quản hệ thống thông tin chịu trách nhiệm trực tiếp trước pháp luật về bảo đảm an ninh mạng của hệ thống. Thuê hạ tầng hay dịch vụ không chuyển giao trách nhiệm pháp lý đó; hợp đồng chỉ quy định nghĩa vụ kỹ thuật, cam kết chất lượng và phối hợp xử lý sự cố của nhà cung cấp.',
          'B': 'Nhà cung cấp có nghĩa vụ theo hợp đồng và có thể bị xử lý theo quy định riêng, nhưng không thay chủ quản gánh trách nhiệm bảo đảm an ninh mạng cho hệ thống của chủ quản. Vì vậy hợp đồng thuê phải nêu rõ yêu cầu bảo mật và quyền kiểm tra.',
          'C': 'Đơn vị chuyên trách tham mưu và trực tiếp vận hành biện pháp bảo vệ, nhưng trách nhiệm trực tiếp trước pháp luật được quy định cho người đứng đầu cơ quan chủ quản, không phải cấp tham mưu.',
          'D': 'Cơ quan thẩm định xem xét hồ sơ đề xuất cấp độ; việc thẩm định không biến cơ quan này thành bên chịu trách nhiệm vận hành an toàn hằng ngày của hệ thống thuộc chủ quản khác.'}),
        ('M6 · Đánh giá lịch sử kiểm tra · Phân tích',
         'Lịch sử kiểm tra an toàn thông tin của **hệ thống cấp độ 3**. **Áp dụng Điều 20 khoản 2c NĐ 85/2016**, nhận xét nào đúng?\n\n'
         '```\n'
         'HT-X (cấp độ 3) — lịch sử kiểm tra, đánh giá ATTT\n'
         '2024-03  Đơn vị vận hành tự rà soát cấu hình (nội bộ)\n'
         '2025-03  Đơn vị vận hành tự rà soát cấu hình (nội bộ)\n'
         '2026-03  Đơn vị vận hành tự rà soát cấu hình (nội bộ)\n'
         '```',
         ['Tần suất đủ, nhưng chưa đạt vì từ cấp 3 phải do tổ chức chuyên môn được cấp phép hoặc chỉ định',
          'Chưa đạt vì cấp 3 phải kiểm tra sáu tháng một lần giống hệ thống cấp 5',
          'Đạt vì tự rà soát hằng năm bởi đơn vị vận hành đã đủ cho hệ thống cấp 3',
          'Chưa đạt vì phải kiểm tra hai năm một lần và đợt đầu cần Thủ tướng phê duyệt'],
         0,
         {'ok': 'Điều 20.2c quy định hệ thống cấp 3 và 4 kiểm tra hằng năm (nhật ký đạt về tần suất) và việc kiểm tra, đánh giá, đánh giá rủi ro với hệ thống từ cấp 3 trở lên phải do tổ chức chuyên môn được cấp phép, tổ chức sự nghiệp nhà nước phù hợp hoặc tổ chức được chỉ định thực hiện; tự rà soát nội bộ không thay được.',
          'B': 'Sáu tháng một lần là chu kỳ của hệ thống cấp 5; hệ thống cấp 3 hằng năm là đủ về tần suất, nên không thể kết luận thiếu theo lý do này.',
          'C': 'Tự rà soát nội bộ là hoạt động tốt nhưng không thoả quy định về chủ thể đánh giá độc lập, nên kết luận đạt là sai ở điểm đơn vị thực hiện.',
          'D': 'Hai năm là chu kỳ đánh giá tổng thể toàn cơ quan, và Thủ tướng không tham gia phê duyệt đợt kiểm tra; phương án này nhầm cả chu kỳ lẫn thẩm quyền.'}),
    ]),
    ('Mục 5 – Thiết kế phân vùng mạng cho hệ thống cấp độ 3–4', [
        ('M6 · Vùng DMZ · Nhận biết',
         'Trong thiết kế phân vùng mạng, **DMZ** (vùng phi quân sự) dùng để làm gì?',
         ['Đặt các máy chủ phải tiếp xúc Internet như web, proxy, thư, nằm giữa hai lớp kiểm soát',
          'Lưu cơ sở dữ liệu lõi và khoá mã hoá của hệ thống, tách xa hoàn toàn khỏi Internet',
          'Chạy các máy trạm của cán bộ và dịch vụ VPN cho nhân viên làm việc từ xa',
          'Chứa bastion, kho mật khẩu và công cụ dành riêng cho tài khoản quản trị viên'],
         0,
         {'ok': 'DMZ là vùng đệm cho dịch vụ công khai (web, reverse proxy, mail relay). Nếu máy trong DMZ bị chiếm, kẻ tấn công vẫn còn phải vượt lớp tường lửa thứ hai mới vào vùng nội bộ. NĐ 331/2026 Điều 30.8 yêu cầu cấp 3, 4 có các vùng mạng tách biệt và có kiểm soát truy cập giữa các vùng.',
          'B': 'Cơ sở dữ liệu lõi nằm ở vùng CSDL sâu bên trong, không đặt ở vùng tiếp xúc Internet; đặt vào DMZ làm tăng khả năng bị truy cập trực tiếp từ bên ngoài.',
          'C': 'Máy trạm cán bộ thuộc vùng người dùng, còn VPN là kênh vào có xác thực; đặt chúng trong DMZ trộn lẫn đối tượng tin cậy với dịch vụ công khai.',
          'D': 'Bastion và công cụ cho tài khoản đặc quyền nằm ở vùng quản trị tách riêng để hạn chế lộ diện; không nên cùng vùng với dịch vụ công khai.'}),
        ('M6 · Vùng quản trị · Nhận biết',
         'Vì sao hệ thống cấp 3, 4 thường **tách riêng một vùng quản trị** thay vì cho quản trị viên truy cập từ vùng người dùng thông thường?',
         ['Để luồng quản trị qua kênh kiểm soát riêng, được ghi phiên, giảm nguy cơ lộ tài khoản đặc quyền',
          'Để quản trị viên được bỏ qua tường lửa và đi thẳng tới máy chủ cho nhanh',
          'Để máy chủ không cần nhật ký vì mọi thao tác quản trị đều đã tin cậy',
          'Để có thể dùng chung một mật khẩu quản trị cho tất cả các vùng của hệ thống'],
         0,
         {'ok': 'Tài khoản đặc quyền là mục tiêu số một. Tách vùng quản trị, kết hợp bastion hoặc quản lý truy cập đặc quyền (PIM/PAM), xác thực mạnh và ghi phiên giúp kiểm soát và truy vết. Tài liệu giới thiệu TT 12/2022 của Cục ATTT liệt kê PIM/PAM trong biện pháp ở mức cấp 4.',
          'B': 'Mục đích là ngược lại: luồng quản trị phải đi qua thiết bị kiểm soát và được ghi nhận; bỏ qua tường lửa phá vỡ nguyên tắc phân vùng.',
          'C': 'Thao tác quản trị cần ghi nhật ký nhiều nhất vì rủi ro cao; coi là tin cậy nên không ghi là cách làm sai ở mọi cấp độ.',
          'D': 'Dùng chung một mật khẩu cho mọi vùng làm lộ một vùng thì lộ tất cả, ngược với mục tiêu phân vùng và hạn chế lây lan.'}),
        ('M6 · WAF và tường lửa · Thông hiểu',
         'Thiết bị nào phân tích **nội dung HTTP/HTTPS** để chặn SQL injection và XSS nhắm vào cổng thông tin, mà tường lửa mạng chỉ lọc IP và cổng thường không thấy?',
         ['WAF (tường lửa ứng dụng web), thường đặt trước máy chủ web trong DMZ',
          'Tường lửa mạng lọc theo địa chỉ IP và số cổng ở biên của hệ thống',
          'Tường lửa CSDL, chuyên giám sát truy vấn SQL gửi tới máy chủ cơ sở dữ liệu',
          'Thiết bị chống DDoS, chuyên hấp thụ lưu lượng tràn băng thông ở biên'],
         0,
         {'ok': 'WAF hiểu giao thức ứng dụng (lớp 7): đọc tham số, cookie, nội dung yêu cầu để phát hiện mẫu tấn công web như SQLi, XSS. Cổng thông tin và dịch vụ công trực tuyến cấp 3, 4 thường đặt WAF phía trước web server.',
          'B': 'Tường lửa mạng cho phép cổng 443 là qua, không xem nội dung bên trong yêu cầu; một yêu cầu chứa SQL injection vẫn đi qua nếu cổng được mở.',
          'C': 'Tường lửa CSDL (DB firewall) đứng ở phía cơ sở dữ liệu, giám sát truy vấn SQL; nó bổ sung cho WAF chứ không đọc luồng HTTP của người dùng ngoài.',
          'D': 'Chống DDoS xử lý tấn công từ chối dịch vụ khối lượng lớn, không phân tích nội dung để phát hiện lỗi ứng dụng như SQLi, XSS.'}),
        ('M6 · Vị trí cơ sở dữ liệu · Thông hiểu',
         'Vì sao **không đặt máy chủ cơ sở dữ liệu trong DMZ** và không cho DMZ truy vấn thẳng vào vùng CSDL?',
         ['Máy trong DMZ dễ bị chiếm; nếu có đường trực tiếp tới CSDL thì kẻ tấn công lấy dữ liệu ngay',
          'Vì cơ sở dữ liệu không dùng được giao thức TCP khi nằm sau tường lửa',
          'Vì DMZ có băng thông nhỏ hơn vùng nội bộ nên truy vấn SQL sẽ bị chậm',
          'Vì pháp luật cấm lưu cơ sở dữ liệu trên bất kỳ máy chủ nào có địa chỉ IP công khai'],
         0,
         {'ok': 'DMZ tiếp xúc Internet nên có khả năng bị tấn công cao. Thiết kế đúng cho DMZ chỉ nói chuyện với vùng máy chủ ứng dụng qua cổng cần thiết, và chỉ vùng ứng dụng được truy vấn vùng CSDL, nên một lần xâm nhập DMZ chưa đủ để lấy dữ liệu.',
          'B': 'Cơ sở dữ liệu vẫn dùng TCP bình thường qua tường lửa (ví dụ cổng 3306 hoặc 5432) khi chính sách cho phép; lý do là an ninh chứ không phải kỹ thuật giao thức.',
          'C': 'Băng thông không phải lý do thiết kế; phân vùng quyết định theo mức tin cậy và khả năng bị tấn công, không theo hiệu năng.',
          'D': 'Không có điều khoản cấm tuyệt đối như vậy; văn bản yêu cầu tách vùng có kiểm soát truy cập, còn lựa chọn cụ thể là quyết định thiết kế theo phương án bảo đảm.'}),
        ('M6 · Chính sách tường lửa · Vận dụng',
         'Cổng thông tin cấp độ 3 cần cho người dùng Internet truy cập qua HTTPS. Web đặt ở DMZ, ứng dụng ở vùng máy chủ, cơ sở dữ liệu ở vùng CSDL. **Bộ quy tắc nào đúng** nguyên tắc phân vùng?',
         ['Internet tới web DMZ cổng 443; DMZ tới ứng dụng đúng cổng; ứng dụng tới CSDL; còn lại chặn, ghi log',
          'Internet tới web DMZ cổng 443; DMZ tới CSDL cổng 3306 trực tiếp; còn lại cho phép',
          'Internet tới ứng dụng nội bộ mở thẳng; ứng dụng tới CSDL; các luồng khác cho phép',
          'Mọi vùng trao đổi tự do với nhau trong nội bộ; chỉ chặn luồng đi từ Internet vào'],
         0,
         {'ok': 'Chuỗi luồng một chiều Internet, DMZ, vùng ứng dụng, vùng CSDL qua từng lớp kiểm soát, kèm chính sách mặc định chặn (default deny) và ghi log, vừa tối thiểu hoá bề mặt tấn công vừa cung cấp dữ liệu cho giám sát tập trung.',
          'B': 'Cho DMZ truy vấn CSDL trực tiếp và mặc định cho phép phần còn lại tạo đường ngắn từ vùng dễ bị tấn công tới dữ liệu và bỏ default deny.',
          'C': 'Mở Internet thẳng vào ứng dụng nội bộ bỏ qua DMZ và WAF, làm máy chủ ứng dụng thành điểm tiếp xúc ngoài; mặc định cho phép cũng sai nguyên tắc.',
          'D': 'Cho phép mọi vùng trao đổi tự do làm mất tác dụng phân vùng: một máy bị chiếm có thể đi ngang tới mọi vùng khác (lateral movement).'}),
        ('M6 · Phát hiện rule vi phạm phân vùng · Phân tích',
         'Trích chính sách trên **tường lửa nội bộ** của hệ thống cấp 3 (xử lý từ trên xuống). **Dòng nào vi phạm** nguyên tắc phân vùng và cần sửa?\n\n'
         '```\n'
         '1 permit tcp 203.0.113.0/24 -> 10.10.1.10/32 eq 443     ; Internet -> web DMZ\n'
         '2 permit tcp 10.10.1.0/24   -> 10.10.3.0/24  eq 3306    ; DMZ -> vùng CSDL\n'
         '3 permit tcp 10.10.2.0/24   -> 10.10.3.0/24  eq 3306    ; vùng ứng dụng -> vùng CSDL\n'
         '4 deny   ip  any            -> any           log\n'
         '```',
         ['Dòng 2: cho DMZ truy vấn thẳng CSDL, trong khi chỉ vùng ứng dụng được phép',
          'Dòng 1: mở cổng 443 tới máy chủ web, vì Internet không được truy cập hệ thống',
          'Dòng 3: cho vùng ứng dụng truy vấn CSDL, vì mọi truy vấn CSDL phải bị cấm',
          'Dòng 4: chặn mặc định và ghi log, vì chính sách nên cho phép phần còn lại'],
         0,
         {'ok': 'Dòng 2 tạo đường từ vùng tiếp xúc Internet tới dữ liệu: nếu máy web bị chiếm, kẻ tấn công truy vấn thẳng CSDL. Chỉ vùng ứng dụng (dòng 3) mới được truy cập CSDL; dòng 1 là dịch vụ công khai hợp lệ và dòng 4 là default deny kèm log phục vụ giám sát.',
          'B': 'Dòng 1 là luồng bắt buộc để người dân truy cập cổng thông tin, chỉ mở một IP và cổng 443 duy nhất nên là rule hợp lệ chứ không vi phạm.',
          'C': 'Dòng 3 là đường truy cập dữ liệu hợp pháp duy nhất, từ máy chủ ứng dụng; chặn nó sẽ làm hệ thống ngừng hoạt động.',
          'D': 'Dòng 4 là nguyên tắc mặc định từ chối và ghi log, đúng thực hành tốt; cho phép phần còn lại sẽ làm mọi rule cấm phía trên mất ý nghĩa.'}),
    ]),
    ('Mục 6 – Ánh xạ kiểm soát, kiểm tra đánh giá & đối chiếu ISO 27001', [
        ('M6 · Vai trò SIEM · Nhận biết',
         'Trong ánh xạ yêu cầu **giám sát an toàn thông tin** sang biện pháp kỹ thuật, **SIEM** đảm nhiệm vai trò nào?',
         ['Thu nhật ký từ nhiều nguồn về một nơi, chuẩn hoá, tương quan sự kiện và phát cảnh báo',
          'Chặn gói tin độc hại ngay trên đường truyền bằng cách thả gói theo chữ ký',
          'Mã hoá dữ liệu nghỉ trong cơ sở dữ liệu và quản lý vòng đời khoá mã',
          'Sao lưu bản chụp máy chủ định kỳ để phục vụ khôi phục sau thảm họa'],
         0,
         {'ok': 'SIEM gom log từ tường lửa, máy chủ, ứng dụng, CSDL về nơi tập trung, tương quan để phát hiện chuỗi hành vi bất thường và cảnh báo cho SOC; đây là lớp giám sát trong phương án bảo đảm (nội dung giám sát an toàn thông tin).',
          'B': 'Chặn gói tin theo chữ ký là chức năng của IPS (phòng chống xâm nhập) trên đường truyền; SIEM không chặn trực tiếp mà phát hiện và cảnh báo từ log.',
          'C': 'Mã hoá dữ liệu nghỉ và quản lý khoá thuộc nhóm bảo đảm an toàn dữ liệu, không phải chức năng của hệ thống thu thập, tương quan log.',
          'D': 'Sao lưu phục vụ khôi phục là biện pháp thuộc nội dung dự phòng, ứng cứu sự cố, khôi phục sau thảm họa, không phải nhiệm vụ của SIEM.'}),
        ('M6 · Hình thức kiểm tra đánh giá · Nhận biết',
         'Nghị định 331/2026 và Thông tư 12/2022 nêu ba hình thức kiểm tra, đánh giá an ninh mạng. Kiểm tra **hộp xám (gray box)** là gì?',
         ['Đánh giá khi người kiểm tra được cung cấp một phần thông tin về hệ thống, ví dụ tài khoản người dùng thường',
          'Đánh giá khi người kiểm tra không biết gì về hệ thống, đóng vai kẻ tấn công từ bên ngoài',
          'Đánh giá khi người kiểm tra có đầy đủ tài liệu thiết kế, mã nguồn và cấu hình hệ thống',
          'Đánh giá chỉ bằng cách đối chiếu hồ sơ, không tác động lên hệ thống đang chạy'],
         0,
         {'ok': 'Hộp xám nằm giữa hai cực: người kiểm tra có thông tin một phần (tài khoản, sơ đồ khái quát) nên tìm được lỗ hổng sau xác thực mà vẫn mô phỏng được kẻ tấn công có hiểu biết hạn chế. Nội dung kiểm tra gồm cả phát hiện mã độc, lỗ hổng, điểm yếu và thử nghiệm xâm nhập.',
          'B': 'Không biết gì về hệ thống và tấn công từ bên ngoài là kiểm tra hộp đen (black box), mô phỏng kẻ tấn công thực thụ chưa có thông tin nội bộ.',
          'C': 'Có đầy đủ tài liệu, mã nguồn và cấu hình là hộp trắng (white box), cho phép đánh giá sâu, kể cả đánh giá mã nguồn.',
          'D': 'Đối chiếu hồ sơ là kiểm tra tuân thủ giấy tờ; ba hình thức hộp đen, xám, trắng đều có thao tác kỹ thuật trên hệ thống, không chỉ đọc hồ sơ.'}),
        ('M6 · Ánh xạ yêu cầu dữ liệu · Thông hiểu',
         'Yêu cầu kỹ thuật **bảo đảm an toàn dữ liệu, có khả năng khôi phục sau sự cố** nên được ánh xạ sang biện pháp cụ thể nào để có bằng chứng khi đánh giá?',
         ['Sao lưu định kỳ kèm kiểm tra khôi phục (restore test) và lưu bản sao ở nơi tách biệt',
          'Triển khai WAF phía trước ứng dụng web và bật bộ luật chặn SQL injection',
          'Bật SIEM thu log từ mọi máy chủ để phát cảnh báo khi có đăng nhập lạ',
          'Cấu hình tường lửa mặc định chặn và chỉ mở các cổng dịch vụ cần thiết'],
         0,
         {'ok': 'Khả năng khôi phục được chứng minh bằng chu kỳ sao lưu, bản sao tách biệt (và với cấp cao có trung tâm dự phòng) cùng kết quả thử khôi phục định kỳ. Sao lưu chưa từng thử khôi phục chỉ là giả định, không phải bằng chứng.',
          'B': 'WAF bảo vệ ứng dụng web khỏi tấn công lớp 7 (ánh xạ vào nhóm an toàn ứng dụng), không giúp khôi phục dữ liệu khi bị xoá hay mã hoá tống tiền.',
          'C': 'SIEM thuộc nhóm giám sát, giúp phát hiện sớm nhưng không tạo ra bản sao dữ liệu để khôi phục; cần biện pháp riêng cho khả năng phục hồi.',
          'D': 'Chính sách tường lửa thuộc nhóm an toàn mạng, hạn chế truy cập trái phép; không cung cấp bản sao dữ liệu hay khả năng phục hồi.'}),
        ('M6 · So sánh với ISO 27001 · Thông hiểu',
         'So sánh **ISO/IEC 27001:2022** với việc **bảo đảm an toàn theo cấp độ** của Việt Nam, nhận định nào **đúng**?',
         ['ISO 27001 do tổ chức tự chọn áp dụng; cấp độ là nghĩa vụ pháp lý với yêu cầu cơ bản tối thiểu',
          'Có chứng nhận ISO 27001 thì được miễn lập hồ sơ đề xuất cấp độ và miễn thẩm định',
          'Cấp độ do tổ chức tự xác định theo rủi ro nội bộ, còn ISO 27001 do cơ quan nhà nước quy định',
          'ISO 27001 chỉ gồm yêu cầu kỹ thuật, còn cấp độ chỉ gồm yêu cầu về quản lý'],
         0,
         {'ok': 'ISO 27001:2022 (93 biện pháp kiểm soát, 4 nhóm) là chuẩn hệ thống quản lý, phạm vi do tổ chức xác định, chứng nhận tự nguyện. Cấp độ do tiêu chí pháp luật quyết định và phương án phải đáp ứng yêu cầu cơ bản; hai khung bổ trợ, ISMS có thể làm bằng chứng cho phần quản lý.',
          'B': 'Chứng nhận ISO không thay hồ sơ cấp độ: pháp luật vẫn yêu cầu thẩm định, phê duyệt theo thẩm quyền riêng; ISO chỉ hỗ trợ chứng minh một số biện pháp.',
          'C': 'Đảo ngược thực tế: cấp độ do tiêu chí trong văn bản pháp luật quyết định (không tự chọn theo ý muốn), còn ISO 27001 là tiêu chuẩn quốc tế do tổ chức tiêu chuẩn ban hành.',
          'D': 'Cả hai đều gồm quản lý và kỹ thuật: cấp độ có nhóm quản lý và nhóm kỹ thuật, còn danh mục biện pháp của ISO có nhóm tổ chức, con người, vật lý và công nghệ.'}),
        ('M6 · Báo cáo định kỳ · Vận dụng',
         'Theo hướng dẫn báo cáo định kỳ hằng năm (Thông tư 12/2022/TT-BTTTT), **đơn vị vận hành** phải báo cáo chủ quản **muộn nhất ngày nào** và số liệu **chốt đến ngày nào**?',
         ['Trước ngày 20/12; số liệu tính từ 15/12 năm trước đến hết ngày 14/12',
          'Trước ngày 25/12; số liệu tính từ 01/01 đến hết ngày 31/12',
          'Trước ngày 31/12; số liệu tính từ 15/12 năm trước đến hết ngày 14/12',
          'Trước ngày 20/12; số liệu tính từ 01/01 đến hết ngày 31/12'],
         0,
         {'ok': 'Kỳ báo cáo chốt từ 15/12 năm trước đến 14/12; đơn vị chuyên trách và đơn vị vận hành báo cáo chủ quản trước 20/12, chủ quản gửi cơ quan quản lý nhà nước trước 25/12. Chốt trước nên đơn vị còn vài ngày tổng hợp.',
          'B': 'Ngày 25/12 là hạn của chủ quản gửi cơ quan quản lý, không phải hạn của đơn vị vận hành; kỳ báo cáo cũng không theo năm dương lịch 01/01 đến 31/12.',
          'C': 'Kỳ số liệu 15/12 đến 14/12 đúng, nhưng hạn 31/12 không có trong quy định; hai hạn của chuỗi báo cáo là 20/12 (đơn vị) và 25/12 (chủ quản).',
          'D': 'Hạn 20/12 đúng nhưng kỳ chốt theo năm dương lịch là sai; văn bản chốt số liệu từ 15/12 năm trước đến 14/12 để kịp tổng hợp trước hạn.'}),
        ('M6 · Điểm mù giám sát · Phân tích',
         'Danh sách nguồn log đang kết nối vào SIEM của **hệ thống cấp 3**. **Kết luận và hành động ưu tiên** là gì?\n\n'
         '```\n'
         'SIEM > Log sources (HT-X, cấp độ 3)\n'
         'fw-int       syslog  last_seen 3 s ago      OK\n'
         'web-dmz-01   syslog  last_seen 12 s ago     OK\n'
         'app-01       syslog  last_seen 30 s ago     OK\n'
         'db-01        agent   last_seen 41 days ago   STALE\n'
         '```',
         ['Vùng CSDL mù 41 ngày: khôi phục agent, rà soát db-01 trong khoảng mất log, ghi nhận rủi ro',
          'Không đáng lo vì CSDL nằm sâu trong mạng nên không cần giám sát như vùng DMZ',
          'Nên tắt cảnh báo STALE vì nguồn log cũ làm nhiễu bảng điều khiển của SOC',
          'Chỉ cần tăng dung lượng lưu trữ SIEM vì nguồn log ngừng do đầy ổ đĩa'],
         0,
         {'ok': 'db-01 là nơi chứa dữ liệu quan trọng nhất nhưng đã 41 ngày không gửi log: mọi truy cập trái phép trong thời gian này không được phát hiện. Cần khôi phục thu thập, rà soát nguồn khác (tường lửa, ứng dụng) cho giai đoạn đó và ghi vào quản lý rủi ro; giám sát là một trong 7 nội dung của phương án bảo đảm.',
          'B': 'Vùng CSDL càng nhạy cảm càng cần giám sát; kẻ tấn công thường ở trong mạng nhiều tuần để lấy dữ liệu, nên điểm mù ở CSDL là rủi ro lớn nhất.',
          'C': 'Cảnh báo STALE chính là tín hiệu phát hiện mất nguồn log; tắt nó che giấu điểm mù thay vì xử lý nguyên nhân.',
          'D': 'Dung lượng SIEM không liên quan: các nguồn khác vẫn gửi log bình thường và chỉ riêng db-01 dừng, nên nguyên nhân nằm ở agent hoặc kết nối của máy này.'}),
    ]),
]


def build():
    return jd_lib.assemble(
        'vcsm6', 'Ôn M6', 'Ôn Module 6 – Bảo đảm An toàn thông tin theo Cấp độ 3, 4 của Chính phủ',
        'Phạm vi: khung pháp lý (Luật, Nghị định 85/2016 và 331/2026, Thông tư 12/2022, TCVN 11930), phân loại 5 cấp độ, '
        'hồ sơ và thẩm quyền, yêu cầu quản lý và kỹ thuật theo cấp, phân vùng mạng cấp 3–4, ánh xạ kiểm soát và đối chiếu ISO 27001.',
        PARTS, theory=THEORY,
        intro_head='Bối cảnh: **Ôn theo khoá học – Module 6**. ')
