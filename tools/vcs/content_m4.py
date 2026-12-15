#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Ôn Module 4 – Network Security Infrastructure (Hạ tầng Bảo mật mạng).
Nguồn: NIST SP 800-41r1 (Firewall), NIST SP 800-77r1 (IPsec VPN), RFC 7296 (IKEv2), RFC 4303 (ESP),
RFC 3948 (UDP encapsulation of ESP / NAT-T), NIST SP 800-94 (IDPS), tài liệu Suricata, Snort 3,
strongSwan, hướng dẫn xử lý sự cố VPN của Cisco."""
import jd_lib

GLOSSARY_EXTRA = [
    (('stateful', 'bảng trạng thái'), 'Stateful inspection', 'Firewall nhớ các kết nối đang mở trong một bảng trạng thái; gói trả lời của kết nối đã được phép sẽ tự động đi qua mà không cần luật riêng.'),
    (('ngfw',), 'NGFW', 'Firewall thế hệ mới: ngoài lọc IP/port còn nhận biết ứng dụng, người dùng và có thể giải mã TLS để kiểm tra.'),
    (('dmz',), 'DMZ', 'Vùng đệm đặt các máy chủ phải phục vụ Internet (web, mail); nếu bị chiếm cũng không đi thẳng được vào mạng nội bộ.'),
    (('nat-t',), 'NAT-T', 'Cơ chế bọc gói ESP trong UDP cổng 4500 để IPsec đi xuyên qua thiết bị NAT.'),
    (('pfs',), 'PFS', 'Perfect Forward Secrecy: mỗi lần tạo khoá phiên mới đều trao đổi Diffie-Hellman lại, lộ khoá cũ không làm lộ dữ liệu quá khứ.'),
    (('proxy id', 'traffic selector', 'crypto acl'), 'Traffic selector / Proxy ID', 'Cặp mạng nguồn–đích mà hai đầu tunnel thoả thuận sẽ được mã hoá; hai bên phải khớp nhau (đối xứng) thì tunnel mới dựng được.'),
    (('hairpin',), 'Hairpin NAT', 'Máy nội bộ truy cập máy chủ nội bộ khác bằng địa chỉ công khai; gói đi ra rồi quay lại cùng interface nên cần NAT riêng.'),
    (('suricata', 'snort'), 'Suricata / Snort', 'Hai engine IDS/IPS mã nguồn mở đọc gói tin và so khớp với luật chữ ký để sinh cảnh báo hoặc chặn gói.'),
]

THEORY = (
    '::note 🔑 Giải nghĩa nhanh (đọc 30 giây, không hàn lâm)\n'
    '- **Firewall** = bảo vệ cổng khu chung cư: kiểm tra ai vào/ra theo danh sách quy định.\n'
    '- **Stateful** = bảo vệ nhớ mặt: khách đã được mời vào thì lúc ra về không phải kiểm tra lại từ đầu.\n'
    '- **NAT** = tổng đài nội bộ: bên ngoài chỉ biết một số điện thoại chung, tổng đài chuyển cuộc gọi tới đúng phòng.\n'
    '- **DMZ** = phòng khách trước cổng nhà: người lạ chỉ vào được phòng khách, không đi thẳng vào phòng ngủ.\n'
    '- **IPsec VPN** = đường hầm kín nối hai chi nhánh qua Internet: dữ liệu bị bọc và khoá trong phong bì trước khi đi.\n'
    '- **IKE** = cuộc họp hai bên thống nhất mật khẩu, thuật ngữ và độ dài phiên làm việc trước khi gửi hàng.\n'
    '- **IDS/IPS** = camera an ninh có bộ nhận diện: IDS chỉ báo động, IPS đứng ngay lối đi và chặn luôn.\n'
    '::\n'
    '\n'
    '### Mục 1 – Firewall nền tảng\n'
    'Firewall là điểm kiểm soát giữa các vùng tin cậy khác nhau (NIST SP 800-41r1). Điều quan trọng là phân biệt các thế hệ:\n'
    '\n'
    '| Loại | Nhìn vào | Nhớ kết nối? | Ví dụ / hạn chế |\n'
    '|---|---|---|---|\n'
    '| Packet filter (ACL) | IP, port, cờ giao thức từng gói | Không | ACL router; phải viết luật chiều đi và chiều về |\n'
    '| Stateful | Như trên + bảng trạng thái phiên | Có | Mặc định của firewall hiện đại; gói trả lời tự được phép |\n'
    '| Proxy / ALG | Nội dung lớp ứng dụng, tự mở kết nối thứ hai | Có | Kiểm tra sâu, nhưng chậm, mỗi giao thức cần một proxy |\n'
    '| NGFW | Ứng dụng (App-ID), người dùng (User-ID), giải mã TLS, IPS tích hợp | Có | Cần giải mã TLS mới thấy bên trong HTTPS; tốn tài nguyên |\n'
    '\n'
    '- **Bảng trạng thái** lưu 5-tuple (IP nguồn/đích, port nguồn/đích, giao thức), trạng thái TCP và bộ đếm timeout. Bảng đầy (ví dụ bị SYN flood) làm firewall từ chối kết nối mới.\n'
    '- **Zone / security level**: interface được gom vào vùng (inside, outside, dmz). Quy tắc thường gặp: lưu lượng từ vùng tin cậy cao tới thấp được phép mặc định, chiều ngược lại bị chặn trừ khi có luật.\n'
    '- **Chế độ triển khai**: *routed* (firewall có IP, là hop L3, hỗ trợ NAT/định tuyến) và *transparent* (bridge L2, chèn vào mà không đổi địa chỉ).\n'
    '- **HA active-passive**: hai thiết bị, một thiết bị xử lý, thiết bị còn lại đồng bộ cấu hình và bảng trạng thái, tiếp quản khi lỗi. Active-active chia tải nhưng thiết kế phức tạp hơn.\n'
    '\n'
    '### Mục 2 – Thiết kế policy / rule base\n'
    '- Luật được duyệt **từ trên xuống, khớp luật đầu tiên là dừng** (first match). Cuối danh sách luôn có **implicit deny** (mặc định chặn).\n'
    '- **Least privilege**: chỉ mở đúng nguồn, đích, dịch vụ cần thiết, tránh `any any any`.\n'
    '- **Object/group** giúp luật dễ đọc và sửa một chỗ áp dụng nhiều nơi.\n'
    '- **Rule shadowing**: luật rộng đặt phía trên che khuất luật hẹp phía dưới nên luật dưới không bao giờ được dùng. **Redundant**: luật trùng lặp, thừa.\n'
    '- **Logging**: bật log cho luật deny quan trọng và luật cho phép nhạy cảm; log phải gửi về SIEM/syslog.\n'
    '- **Egress filtering**: lọc cả chiều ra (chỉ cho DNS/HTTP(S)/NTP cần thiết) để hạn chế malware gọi về C2, hạn chế giả mạo IP nguồn.\n'
    '- **Quy trình**: mọi thay đổi qua change request, có người duyệt, có rollback, và rà soát rule định kỳ (ví dụ mỗi quý) để xoá luật hết hạn hoặc không còn hit.\n'
    '\n'
    '```term\n'
    'title: FW1 — rule base và log deny (minh hoạ dạng chung, không phụ thuộc hãng)\n'
    'prompt: FW1>\n'
    '> show rulebase\n'
    'ID  Src zone   Src          Dst zone  Dst            Service    Action  Log\n'
    '10  inside     10.1.0.0/24  outside   any            dns,https  permit  no\n'
    '20  outside    any          dmz       198.51.100.10  https      permit  yes\n'
    '30  any        any          any       any            any        permit  yes\n'
    '40  outside    any          dmz       198.51.100.10  ssh        deny    yes\n'
    '99  any        any          any       any            any        deny    yes (implicit)\n'
    '~Luật 40 không bao giờ có hit vì luật 30 phía trên đã cho phép mọi thứ\n'
    '!! 👉 **Luật 30 (`any any any permit`) che khuất luật 40 và luật 99** (rule shadowing). SSH từ Internet vào DMZ thực ra đang được phép. Cách sửa: xoá luật 30, đưa luật deny cụ thể lên trước luật permit rộng.\n'
    '> show log deny last 2\n'
    '16:02:11 DENY  outside 203.0.113.50:51222 -> dmz 198.51.100.10:3389 tcp rule=99\n'
    '16:02:14 DENY  outside 203.0.113.50:51223 -> dmz 198.51.100.10:3389 tcp rule=99\n'
    '!! 👉 Log deny cho thấy ai thử dịch vụ nào: dò cổng RDP từ một IP ngoài. Đây là dữ liệu đầu vào cho SIEM và cho việc chặn nguồn lặp lại.\n'
    '= Rút ra: luật cụ thể đặt trên luật rộng; implicit deny ở cuối; bật log để nhìn thấy cả luật deny.\n'
    '```\n'
    '\n'
    '### Mục 3 – NAT trên firewall\n'
    '| Kiểu NAT | Chức năng | Dùng khi |\n'
    '|---|---|---|\n'
    '| SNAT / PAT (overload) | Nhiều IP nội bộ dùng chung một IP công khai, phân biệt bằng port | Người dùng nội bộ ra Internet |\n'
    '| DNAT / port forwarding | Đổi IP/port đích của gói từ ngoài vào | Xuất bản web server ở DMZ |\n'
    '| Static NAT 1:1 | Ánh xạ cố định một IP trong sang một IP ngoài, cả hai chiều | Máy chủ cần địa chỉ công khai riêng |\n'
    '| Hairpin NAT | Máy nội bộ gọi máy chủ nội bộ bằng IP công khai, gói vào-ra cùng interface | Người dùng LAN truy cập web nội bộ qua tên miền công khai |\n'
    '| NAT exemption (no-NAT) | Bỏ qua NAT cho lưu lượng đi vào VPN | Site-to-Site VPN, để traffic selector khớp IP thật |\n'
    '\n'
    '- **Thứ tự xử lý**: ở Linux netfilter, DNAT làm ở `PREROUTING` (trước quyết định định tuyến và lọc `FORWARD`), SNAT làm ở `POSTROUTING` (sau lọc). Vì vậy luật `FORWARD` thấy IP đích **sau DNAT** và IP nguồn **trước SNAT**.\n'
    '- Mỗi hãng khác nhau về việc luật policy tham chiếu IP trước hay sau NAT (ví dụ Cisco ASA từ 8.3 trở đi dùng IP thật của máy chủ trong ACL, các bản cũ hơn dùng IP đã dịch). Luôn đọc tài liệu đúng phiên bản của hãng, đừng giả định.\n'
    '- **NAT exemption** đặt trước luật PAT chung; nếu thiếu, lưu lượng sang chi nhánh bị dịch thành IP công khai và không còn khớp mạng được bảo vệ trong tunnel.\n'
    '\n'
    '### Mục 4 – Kiến trúc vùng biên\n'
    '```topo\n'
    '# Vùng biên: DMZ và VPN Site-to-Site\n'
    '🖥️ Web-DMZ ; web server 198.51.100.10 trong DMZ\n'
    '-- dmz | cổng 443 từ Internet | chỉ tới DMZ\n'
    '🛡️ FW-HQ ; firewall biên trụ sở, 3 zone: outside / dmz / inside (LAN-HQ 10.1.0.0/24)\n'
    '-- outside | IPsec ESP / UDP 4500 | tunnel mã hoá\n'
    '🌐 Internet ; môi trường không tin cậy\n'
    '-- outside | IPsec ESP / UDP 4500 | tunnel mã hoá\n'
    '🛡️ FW-BR ; firewall chi nhánh, đầu kia của VPN\n'
    '-- inside | LAN chi nhánh | NAT exemption\n'
    '🖥️ LAN-BR ; 10.2.0.0/24\n'
    '= Rút ra: Internet chỉ chạm DMZ; từ DMZ vào inside phải qua luật cụ thể; chi nhánh nối vào qua tunnel mã hoá.\n'
    '```\n'
    '\n'
    '- **DMZ một firewall (three-legged)**: một firewall ba interface; rẻ, nhưng một điểm lỗi duy nhất. **DMZ hai firewall**: firewall ngoài và trong khác hãng/khác lỗ hổng, DMZ ở giữa; an toàn hơn, tốn kém hơn.\n'
    '- **Phân vùng nội bộ** (server, người dùng, quản trị, IoT, khách) hạn chế lan ngang (lateral movement) khi một vùng bị chiếm.\n'
    '- **Jump host / bastion**: máy duy nhất được phép quản trị vào vùng nhạy cảm; có MFA, ghi log phiên, không mở SSH/RDP trực tiếp từ Internet.\n'
    '- **Reverse proxy** đứng trước web server: kết thúc TLS, lọc (có thể kèm WAF), ẩn địa chỉ server thật.\n'
    '- NIST SP 800-41r1 nêu các nguyên tắc: đặt firewall ở ranh giới vùng tin cậy khác nhau, mặc định từ chối, tách máy chủ truy cập công cộng ra khỏi mạng nội bộ.\n'
    '\n'
    '### Mục 5 – IPsec: khái niệm\n'
    '- IPsec gồm hai tầng: **IKE** (thương lượng, xác thực, sinh khoá) và **ESP/AH** (bảo vệ dữ liệu).\n'
    '- **IKEv1**: Phase 1 (Main Mode 6 bản tin hoặc Aggressive Mode 3 bản tin) tạo ISAKMP SA, Phase 2 (Quick Mode 3 bản tin) tạo IPsec SA. **IKEv2** (RFC 7296) gọn hơn: 4 bản tin cho cặp IKE SA + Child SA đầu tiên, hỗ trợ EAP, MOBIKE, phát hiện dead-peer chuẩn.\n'
    '\n'
    '| Khái niệm | Ý nghĩa |\n'
    '|---|---|\n'
    '| IKE SA (Phase 1) | Kênh điều khiển được bảo vệ giữa hai gateway |\n'
    '| Child SA / IPsec SA (Phase 2) | SA một chiều mang dữ liệu thực, mỗi chiều có SPI riêng |\n'
    '| ESP (proto 50) | Mã hoá và xác thực toàn vẹn; là lựa chọn thực tế |\n'
    '| AH (proto 51) | Chỉ xác thực toàn vẹn, không mã hoá, không đi qua NAT được |\n'
    '| Tunnel mode | Bọc cả gói IP gốc trong IP header mới; dùng cho gateway-gateway |\n'
    '| Transport mode | Giữ IP header gốc, chỉ bảo vệ payload; dùng host-host |\n'
    '| PSK / chứng chỉ | PSK đơn giản nhưng khó quản lý và dễ lộ; chứng chỉ (PKI) mở rộng tốt hơn |\n'
    '| PFS | Trao đổi DH mới ở Child SA, bảo vệ dữ liệu cũ nếu khoá dài hạn bị lộ |\n'
    '| NAT-T | Bọc ESP trong UDP 4500 (RFC 3948) khi giữa hai đầu có NAT |\n'
    '\n'
    '- **Thuật toán nên dùng** (theo hướng dẫn NIST SP 800-77r1 và thực hành hiện nay): mã hoá AES-GCM (AES-128/256), toàn vẹn SHA-256 trở lên (hoặc AEAD đã có sẵn), DH group 14 (MODP 2048) trở lên, hoặc ECDH group 19/20 (P-256/P-384). Tránh DES/3DES, MD5, SHA-1, DH group 1/2/5.\n'
    '- **Lifetime**: IKE SA sống lâu (ví dụ 24 giờ), Child SA ngắn hơn (ví dụ 1 giờ); hai bên không cần bằng nhau, tunnel dùng giá trị nhỏ hơn khi rekey.\n'
    '\n'
    '```seq\n'
    '# IKEv2: IKE_SA_INIT và IKE_AUTH (RFC 7296)\n'
    'actors: A=Initiator (FW-HQ) | B=Responder (FW-BR)\n'
    'A -> B : IKE_SA_INIT: SAi1, KEi, Ni\n'
    'B --> A : IKE_SA_INIT: SAr1, KEr, Nr, [CERTREQ]\n'
    'why: Hai bên thống nhất thuật toán, trao đổi giá trị DH và nonce; từ đây có khoá để mã hoá các bản tin sau.\n'
    'A -> B : IKE_AUTH (mã hoá): IDi, AUTH, SAi2, TSi, TSr\n'
    'B --> A : IKE_AUTH (mã hoá): IDr, AUTH, SAr2, TSi, TSr\n'
    'why: Xác thực lẫn nhau (PSK/chứng chỉ), đồng thời tạo Child SA đầu tiên với traffic selector TSi/TSr. Không khớp TS thì Child SA không dựng được.\n'
    '= Rút ra: hai cặp bản tin dựng cả IKE SA và Child SA; sau đó có thể CREATE_CHILD_SA để rekey.\n'
    '```\n'
    '\n'
    '### Mục 6 – VPN IPsec Site-to-Site: triển khai và xử lý sự cố\n'
    '- **Checklist hai đầu phải khớp**: IP đối tác, phương thức xác thực/PSK, proposal IKE (mã hoá, hash/PRF, DH), proposal Child SA, traffic selector (crypto ACL/proxy ID) phải đối xứng.\n'
    '- **Route-based (VTI)**: tunnel là một interface ảo, định tuyến quyết định lưu lượng nào vào tunnel, selector thường là 0.0.0.0/0, linh hoạt và hợp với định tuyến động. **Policy-based**: crypto ACL/selector chọn lưu lượng; đơn giản nhưng khó mở rộng nhiều mạng.\n'
    '\n'
    '| Triệu chứng | Nguyên nhân thường gặp | Kiểm tra |\n'
    '|---|---|---|\n'
    '| IKE SA không lên, báo NO_PROPOSAL_CHOSEN | Proposal IKE hai bên khác nhau | So lại mã hoá/hash/DH |\n'
    '| IKE SA lên, Child SA không lên (TS_UNACCEPTABLE) | Traffic selector / proxy ID / crypto ACL không đối xứng | Đối chiếu mạng local/remote hai đầu |\n'
    '| Tunnel lên, encaps tăng, decaps = 0 | Đường về bị chặn, thiếu route hoặc ESP bị chặn | Route tới mạng đối tác, ESP proto 50 / UDP 4500 |\n'
    '| Tunnel lên nhưng không ping được LAN | Thiếu NAT exemption hoặc firewall nội bộ chặn | Thứ tự NAT, ACL |\n'
    '| Không thấy bản tin IKE | UDP 500/4500 bị chặn hoặc sai IP peer | Capture, log firewall |\n'
    '\n'
    '```term\n'
    'title: RTR-HQ — Cisco IOS (IPsec Site-to-Site không lên)\n'
    'prompt: RTR-HQ#\n'
    '> show crypto isakmp sa\n'
    'IPv4 Crypto ISAKMP SA\n'
    'dst             src             state          conn-id status\n'
    '198.51.100.2    203.0.113.2     MM_NO_STATE          0 ACTIVE (deleted)\n'
    '!! 👉 `MM_NO_STATE` = Main Mode (Phase 1) **không hoàn tất**. Phase 1 chưa xong thì chưa bao giờ có Phase 2. Nghi: proposal IKE khác nhau, PSK sai, hoặc UDP 500 bị chặn.\n'
    '> debug crypto isakmp\n'
    '~ISAKMP:(0): no offers accepted!\n'
    '~ISAKMP-ERROR: (0):phase 1 SA policy not acceptable!\n'
    '!! 👉 Đối tác đưa proposal mà mình không chấp nhận: so sánh `crypto isakmp policy` hai đầu (encryption, hash, group, authentication).\n'
    '= Rút ra: MM_NO_STATE rồi lỗi policy not acceptable thì chỉnh lại proposal Phase 1 cho khớp.\n'
    '```\n'
    '\n'
    '```term\n'
    'title: GW-A — strongSwan (tunnel đã lên, nhưng một chiều)\n'
    'prompt: root@gw-a:~#\n'
    '> swanctl --list-sas\n'
    'site2site: #1, ESTABLISHED, IKEv2, 1a2b3c4d5e6f7a8b_i* 9f8e7d6c5b4a3910_r\n'
    "  local  'gw-a.example.com' @ 203.0.113.2[4500]\n"
    "  remote 'gw-b.example.com' @ 198.51.100.2[4500]\n"
    '  AES_CBC-256/HMAC_SHA2_256_128/PRF_HMAC_SHA2_256/MODP_2048\n'
    '  site2site: #1, reqid 1, INSTALLED, TUNNEL, ESP:AES_GCM_16-256\n'
    '    local  10.1.0.0/24\n'
    '    remote 10.2.0.0/24\n'
    '~    in  c1a2b3c4,      0 bytes,     0 packets\n'
    '~    out c4b3a2c1,   6100 bytes,    44 packets\n'
    '!! 👉 Cổng `[4500]` ở hai đầu cho thấy **NAT-T đang dùng**. IKE SA và Child SA đều `INSTALLED`, nhưng `in` = 0 gói trong khi `out` = 44: mình gửi được, gói trả lời không về. Hướng xử lý: kiểm tra route/firewall bên đối tác và việc ESP/UDP 4500 chiều về có bị chặn không.\n'
    '> ipsec statusall\n'
    'Security Associations (1 up, 0 connecting):\n'
    '  site2site[1]: ESTABLISHED 21 minutes ago\n'
    '!! 👉 Lệnh `ipsec statusall` (cách cũ) và `swanctl --list-sas` (cách mới) cho cùng thông tin SA.\n'
    '= Rút ra: tunnel ESTABLISHED chưa có nghĩa là có lưu lượng; luôn xem bộ đếm in/out.\n'
    '```\n'
    '\n'
    '### Mục 7 – IDS/IPS\n'
    '| Tiêu chí | IDS | IPS |\n'
    '|---|---|---|\n'
    '| Vị trí | Passive: nhận bản sao từ SPAN/TAP | Inline: lưu lượng chạy qua thiết bị |\n'
    '| Hành động | Cảnh báo, ghi log | Cảnh báo và chặn/drop |\n'
    '| Rủi ro | Không ảnh hưởng đường truyền | Nếu hỏng hoặc quá tải có thể làm đứt mạng |\n'
    '\n'
    '- **NIDS** theo dõi lưu lượng mạng, **HIDS** chạy trên máy chủ (log, tệp, tiến trình). **Signature-based** bắt mẫu đã biết (ít báo nhầm, bỏ sót tấn công mới); **anomaly-based** học hành vi bình thường (bắt được cái mới nhưng dễ báo nhầm).\n'
    '- **False positive**: cảnh báo sai trên lưu lượng lành tính; **false negative**: bỏ sót tấn công thật. Tinh chỉnh: `threshold` (chỉ báo khi vượt ngưỡng số lần trong khoảng thời gian), `suppress` (bỏ qua một nguồn/đích cụ thể), tắt hoặc sửa luật quá ồn.\n'
    '- **Cấu trúc luật Snort/Suricata**: `action proto src_ip src_port -> dst_ip dst_port (options)`; options gồm `msg`, `flow`, `content`, `classtype`, `sid`, `rev`. `flow:to_server,established` nghĩa là chỉ xét gói của kết nối đã thiết lập, chiều tới server.\n'
    '- **Vị trí cảm biến**: trước firewall (thấy mọi thứ, rất ồn), sau firewall (chỉ thấy lưu lượng đã qua), trong DMZ, trước các vùng nhạy cảm. **Fail-open** (hỏng thì cho đi qua, ưu tiên sẵn sàng) và **fail-closed** (hỏng thì chặn, ưu tiên an toàn).\n'
    '\n'
    '```term\n'
    'title: IDS-1 — Suricata fast.log và chỉnh luật\n'
    'prompt: root@ids-1:~#\n'
    '> tail -n 3 /var/log/suricata/fast.log\n'
    '12/16/2026-10:15:32.123456  [**] [1:1000001:1] LOCAL SQLi union select in URI [**] [Classification: Web Application Attack] [Priority: 1] {TCP} 203.0.113.50:51222 -> 198.51.100.10:80\n'
    '~12/16/2026-10:15:33.004211  [**] [1:2013028:5] ET POLICY curl User-Agent Outbound [**] [Classification: Attempted Information Leak] [Priority: 2] {TCP} 10.1.0.15:44100 -> 192.0.2.80:80\n'
    '!! 👉 Dòng đầu là tấn công thật tới web server DMZ (luật tự viết sid 1000001). Dòng thứ hai là cảnh báo chính sách do công cụ giám sát nội bộ gọi curl: nhiều khả năng false positive.\n'
    '> echo \'suppress gen_id 1, sig_id 2013028, track by_src, ip 10.1.0.15\' >> /etc/suricata/threshold.config\n'
    '!! 👉 `suppress` bỏ cảnh báo cho đúng một nguồn đã biết là lành tính, vẫn giữ luật cho các nguồn khác. Không nên tắt hẳn luật.\n'
    '> grep 1000001 /etc/suricata/rules/local.rules\n'
    'alert http any any -> $HOME_NET any (msg:"LOCAL SQLi union select in URI"; flow:to_server,established; http.uri; content:"union"; nocase; content:"select"; nocase; classtype:web-application-attack; sid:1000001; rev:1;)\n'
    '= Rút ra: đọc fast.log (sid, classification, hướng), xác định thật/giả, rồi tinh chỉnh bằng suppress/threshold thay vì tắt luật.\n'
    '```\n'
    '\n'
    '### 🖥️ Xem giao diện & thực hành\n'
    '- [Suricata – tài liệu chính thức (luật, threshold)](https://docs.suricata.io/)\n'
    '- [Snort 3 – tài liệu](https://docs.snort.org/)\n'
    '- [strongSwan – tài liệu cấu hình swanctl](https://docs.strongswan.org/)\n'
    '- [NIST SP 800-41r1 – Guidelines on Firewalls and Firewall Policy](https://csrc.nist.gov/pubs/sp/800/41/r1/final)\n'
    '- [NIST SP 800-77r1 – Guide to IPsec VPNs](https://csrc.nist.gov/pubs/sp/800/77/r1/final)\n'
    '- [NIST SP 800-94 – Guide to IDPS](https://csrc.nist.gov/pubs/sp/800/94/final)\n'
    '\n'
    '> Nguồn: NIST SP 800-41r1, SP 800-77r1, SP 800-94; RFC 7296, RFC 4303, RFC 3948; tài liệu Suricata, Snort 3, strongSwan; hướng dẫn xử lý sự cố VPN của Cisco.\n'
)

PARTS = [
    ('Mục 1 – Firewall nền tảng', [
        ('M4 · Loại firewall · Nhận biết',
         'Điểm khác biệt cốt lõi giữa firewall **stateful** và bộ lọc gói (**packet filter**) thuần tuý là gì?',
         ['Stateful ghi nhớ kết nối trong bảng trạng thái nên gói trả lời hợp lệ tự được phép',
          'Stateful luôn giải mã TLS để đọc nội dung HTTPS rồi mới quyết định cho đi qua',
          'Stateful chỉ lọc theo địa chỉ MAC của khung thay vì theo địa chỉ IP của gói',
          'Stateful tự mở kết nối riêng tới server thay cho client như một proxy lớp ứng dụng'],
         0,
         {'ok': 'Firewall stateful lưu từng phiên (5-tuple, trạng thái TCP, timeout) trong bảng trạng thái; gói trả lời thuộc kết nối đã được phép sẽ đi qua mà không cần luật chiều ngược. Packet filter như ACL xét từng gói riêng lẻ nên phải viết luật cả hai chiều.',
          'B': 'Giải mã TLS là tính năng của NGFW hoặc proxy có TLS inspection, không phải đặc trưng của stateful. Stateful thông thường chỉ theo dõi phiên ở lớp 3-4 mà không đọc nội dung mã hoá.',
          'C': 'Lọc theo MAC là việc của switch (port security, ACL L2). Firewall stateful vẫn dựa chủ yếu vào IP, port và giao thức, nên mô tả này sai về bản chất.',
          'D': 'Tự mở kết nối thứ hai thay client là hành vi của proxy hoặc ALG ở lớp ứng dụng. Stateful chỉ chuyển tiếp gói và nhớ trạng thái chứ không dựng lại kết nối.'}),
        ('M4 · NGFW · Nhận biết',
         'Ở góc độ thiết kế vùng biên, tính năng nào giúp **NGFW** viết luật theo tên ứng dụng thay vì chỉ theo cổng, ví dụ cho phép một ứng dụng chạy qua cổng 443?',
         ['**App-ID** nhận diện ứng dụng bằng dấu hiệu lưu lượng, không dựa vào số cổng',
          '**User-ID** gắn địa chỉ IP với danh tính người dùng lấy từ thư mục xác thực',
          '**NAT exemption** loại một số lưu lượng khỏi việc dịch địa chỉ trước khi vào tunnel',
          '**Security level** so sánh mức tin cậy số học giữa các interface của firewall'],
         0,
         {'ok': 'App-ID (tên tính năng nhận diện ứng dụng của NGFW) phân tích mẫu giao thức, header và hành vi để biết đó là ứng dụng nào, kể cả khi đi qua cổng 443 chung. Nhờ vậy luật nói được cho ứng dụng này và chặn ứng dụng kia dù cùng cổng.',
          'B': 'User-ID ánh xạ IP sang tên người dùng hoặc nhóm (qua AD, RADIUS...) để luật theo người. Nó trả lời câu hỏi ai chứ không phải ứng dụng nào.',
          'C': 'NAT exemption chỉ bỏ qua NAT cho lưu lượng VPN. Nó không liên quan tới việc nhận diện ứng dụng hay nội dung lưu lượng.',
          'D': 'Security level là số thể hiện độ tin cậy của interface, quyết định lưu lượng đi từ cao xuống thấp có mặc định được phép không. Nó không nhìn vào ứng dụng.'}),
        ('M4 · Zone và triển khai · Thông hiểu',
         'Vì sao thường đặt các **máy chủ công cộng** vào vùng riêng (DMZ) mà không để chung vùng với **mạng nội bộ**? (chọn một đáp án)',
         ['Máy chủ bị chiếm vẫn bị firewall chặn khi đi tiếp sang vùng nội bộ nhạy cảm',
          'Để mọi lưu lượng giữa các vùng không còn cần bất kỳ luật firewall nào nữa',
          'Để máy chủ công cộng không cần địa chỉ IP và chỉ dùng địa chỉ broadcast',
          'Để người dùng nội bộ mất khả năng truy cập các dịch vụ do máy chủ cung cấp'],
         0,
         {'ok': 'Khi mỗi vùng là một zone riêng, lưu lượng giữa chúng buộc phải qua firewall và luật. Nếu web server ở DMZ bị khai thác, kẻ tấn công vẫn phải vượt luật firewall để chạm tới mạng nội bộ nên thiệt hại bị khoanh lại.',
          'B': 'Ngược lại, chia zone làm tăng số điểm kiểm soát; mọi lưu lượng giữa các vùng đều cần luật tường minh hoặc dựa trên mặc định deny. Không có chuyện bỏ luật.',
          'C': 'Máy chủ trong DMZ vẫn cần địa chỉ IP bình thường (thường kèm NAT). Broadcast không phải cách phục vụ dịch vụ qua Internet.',
          'D': 'Người dùng nội bộ vẫn truy cập được dịch vụ ở DMZ nếu có luật cho phép. Mục đích của DMZ là hạn chế chiều ngược lại, từ DMZ vào nội bộ.'}),
        ('M4 · Chế độ triển khai · Thông hiểu',
         'Khác biệt chính giữa firewall chạy **routed mode** và **transparent mode** là gì? (chọn một đáp án)',
         ['Routed là hop lớp 3 có IP từng interface; transparent hoạt động như bridge lớp 2',
          'Routed chỉ chạy được trên phần cứng; transparent chỉ chạy được trên máy ảo',
          'Routed không hỗ trợ lọc theo trạng thái; transparent thì luôn có bảng trạng thái',
          'Routed dùng riêng cho IPv6; transparent dùng riêng cho các mạng IPv4 cũ'],
         0,
         {'ok': 'Routed mode: firewall là một router, mỗi interface một mạng con, hỗ trợ NAT và định tuyến. Transparent mode: chèn vào giữa như bridge L2 nên không phải đổi địa chỉ hay cấu trúc mạng, nhưng thường hạn chế NAT/định tuyến động.',
          'B': 'Cả hai chế độ đều có ở cả phần cứng và ảo hoá; đây không phải tiêu chí phân biệt. Chế độ phụ thuộc vào thiết kế mạng, không phụ thuộc loại thiết bị.',
          'C': 'Cả hai chế độ đều là stateful trên firewall hiện đại. Chế độ triển khai không quyết định có theo dõi trạng thái hay không.',
          'D': 'Hai chế độ này không phân theo phiên bản IP. Cả routed và transparent đều xử lý IPv4 và IPv6 trên thiết bị hỗ trợ.'}),
        ('M4 · HA và chuyển vùng · Vận dụng',
         'Trong vận hành tường lửa doanh nghiệp, công ty cần firewall biên **luôn sẵn sàng** và khi một thiết bị lỗi thì **phiên đang chạy không bị đứt**. Thiết kế phù hợp nhất?',
         ['Cặp **active-passive** có đường đồng bộ trạng thái, thiết bị phụ tiếp quản khi lỗi',
          'Hai firewall độc lập, mỗi cái cấu hình riêng, người dùng tự đổi cổng khi có sự cố',
          'Một firewall duy nhất với nguồn điện kép và cấu hình sao lưu thủ công hằng tuần',
          'Hai firewall cùng đặt song song, mỗi thiết bị giữ một nửa luật của rule base'],
         0,
         {'ok': 'Active-passive: thiết bị chính xử lý lưu lượng, thiết bị dự phòng nhận đồng bộ cấu hình và bảng trạng thái qua link HA. Khi chính lỗi, thiết bị phụ tiếp quản cùng IP ảo, các phiên đã mở vẫn được nhận biết nên không bị ngắt.',
          'B': 'Hai thiết bị độc lập không đồng bộ bảng trạng thái, nên khi chuyển sang thiết bị kia mọi phiên cũ bị đứt. Người dùng tự đổi cổng cũng không phải HA.',
          'C': 'Nguồn kép chỉ chống lỗi nguồn, vẫn là điểm lỗi duy nhất về thiết bị. Sao lưu cấu hình thủ công không giúp tiếp quản tức thời.',
          'D': 'Chia luật mỗi thiết bị một nửa làm lưu lượng bị lọc thiếu và khó vận hành. HA yêu cầu hai thiết bị giữ cùng cấu hình và trạng thái.'}),
        ('M4 · Bảng trạng thái · Phân tích',
         'Ở góc độ thiết kế vùng biên, firewall báo `connection table: 99% full`, người dùng hợp lệ không mở được kết nối mới, trong khi băng thông gần như rảnh. Log cho thấy hàng chục nghìn nửa kết nối `SYN` tới web server DMZ từ nhiều nguồn. Kết luận và hành động hợp lý?',
         ['Có thể là **SYN flood** làm đầy bảng trạng thái: bật SYN cookie/giới hạn kết nối nửa mở theo nguồn',
          'Đây là lỗi băng thông đường truyền, cần thuê thêm dung lượng đường truyền Internet ngay',
          'Đây là lỗi bảng định tuyến, cần thêm route mặc định mới trên firewall cho các gói SYN',
          'Đây là rule shadowing, cần xoá toàn bộ luật deny để firewall mở lại kết nối mới'],
         0,
         {'ok': 'Băng thông rảnh nhưng bảng trạng thái gần đầy cùng hàng loạt SYN chưa hoàn tất là dấu hiệu SYN flood: mỗi SYN chiếm một ô bảng. Biện pháp: bật SYN cookie hoặc SYN proxy, đặt giới hạn kết nối nửa mở theo nguồn/đích, rút ngắn timeout nửa mở.',
          'B': 'Triệu chứng nói rõ băng thông rảnh, nên tăng dung lượng đường truyền không giải quyết gốc rễ là bảng trạng thái cạn.',
          'C': 'Route mặc định không liên quan tới việc bảng kết nối đầy. Gói vẫn tới được firewall, vấn đề nằm ở tài nguyên theo dõi kết nối.',
          'D': 'Rule shadowing là luật rộng che luật hẹp, không làm đầy bảng kết nối. Xoá luật deny còn khiến firewall dễ bị tấn công hơn.'}),
    ]),
    ('Mục 2 – Thiết kế policy / rule base', [
        ('M4 · Thứ tự luật · Nhận biết',
         'Firewall xử lý rule base theo nguyên tắc nào khi một gói khớp nhiều luật? (chọn một đáp án)',
         ['Duyệt từ trên xuống và áp dụng luật khớp đầu tiên (first match)',
          'Duyệt toàn bộ danh sách và áp dụng luật có số thứ tự lớn nhất',
          'Duyệt từ dưới lên và áp dụng luật khớp cuối cùng trong danh sách',
          'Áp dụng đồng thời mọi luật khớp rồi cộng điểm để ra kết quả chung'],
         0,
         {'ok': 'Với đa số firewall, rule base được duyệt từ trên xuống và dừng ở luật đầu tiên khớp; các luật dưới không được xét. Vì vậy thứ tự luật quyết định hành vi: luật cụ thể phải đặt trước luật rộng.',
          'B': 'Không có cơ chế chọn luật có số lớn nhất; thứ tự đứng đầu mới quan trọng. Một số hãng đánh số để sắp xếp, nhưng vẫn xử lý theo thứ tự từ trên xuống.',
          'C': 'Duyệt từ dưới lên, lấy luật cuối cùng khớp, không phải cách các firewall phổ biến vận hành. Cách đó làm luật cụ thể ở trên bị bỏ qua.',
          'D': 'Cộng điểm nhiều luật là cách chấm của WAF anomaly scoring (như OWASP CRS), không phải cách xử lý rule base firewall mạng.'}),
        ('M4 · Implicit deny · Nhận biết',
         'Vì sao cuối rule base nên có (hoặc ngầm hiểu) luật **implicit deny**?',
         ['Gói không khớp luật cho phép nào sẽ bị loại, theo nguyên tắc mặc định từ chối',
          'Gói không khớp luật nào sẽ được chuyển tiếp để ứng dụng phía sau tự quyết định',
          'Gói không khớp luật nào sẽ được ghi log nhưng vẫn đi qua vì ưu tiên tính sẵn sàng',
          'Gói không khớp luật nào sẽ bị chuyển hướng sang một vùng cách ly cho người dùng'],
         0,
         {'ok': 'Mặc định từ chối (default deny) nghĩa là chỉ lưu lượng được cho phép tường minh mới đi qua. Nhờ vậy việc quên mở hoặc mở thiếu sẽ an toàn hơn việc quên chặn; đây là nguyên tắc nền tảng của chính sách firewall.',
          'B': 'Chuyển tiếp để ứng dụng tự quyết là mô hình default allow, trái với nguyên tắc an toàn: bất cứ thứ gì chưa được nghĩ tới đều đi qua.',
          'C': 'Ghi log nhưng vẫn cho đi qua là hành vi của luật permit có log, không phải implicit deny. Mục đích deny là chặn, không phải chỉ quan sát.',
          'D': 'Chuyển hướng gói tới vùng cách ly (sinkhole/quarantine) là kỹ thuật riêng, không phải ý nghĩa của implicit deny mặc định.'}),
        ('M4 · Shadowing · Thông hiểu',
         'Thế nào là **rule shadowing** và vì sao nó nguy hiểm trong quản trị rule base?',
         ['Luật rộng đứng trên che khuất luật hẹp phía dưới nên luật dưới không bao giờ có hit',
          'Luật cùng tồn tại ở hai firewall dự phòng và gây xung đột đồng bộ cấu hình giữa chúng',
          'Luật bị ghi đè bởi bản sao lưu cũ sau khi khôi phục cấu hình từ ổ lưu trữ',
          'Luật chỉ áp dụng cho lưu lượng mã hoá và vì vậy bị lọc nhầm khi xử lý lưu lượng thường'],
         0,
         {'ok': 'Shadowing xảy ra khi luật phía trên khớp rộng hơn nên mọi gói đáng lẽ khớp luật phía dưới đã bị xử lý trước. Hệ quả: ý định của luật dưới (ví dụ deny SSH) không còn tác dụng mà quản trị viên không hay biết.',
          'B': 'Xung đột đồng bộ giữa hai firewall là vấn đề HA, không phải shadowing. Shadowing chỉ là quan hệ giữa các luật trong cùng một rule base.',
          'C': 'Ghi đè bằng bản sao lưu cũ là sự cố quản lý cấu hình. Shadowing có thể xảy ra ngay trong cấu hình đang chạy bình thường.',
          'D': 'Luật chỉ áp dụng cho lưu lượng mã hoá không phải định nghĩa của shadowing. Shadowing chỉ phụ thuộc điều kiện khớp của luật.'}),
        ('M4 · Egress filtering · Thông hiểu',
         'Mục đích chính của **egress filtering** (lọc lưu lượng đi ra) trên firewall biên là gì?',
         ['Hạn chế mã độc gọi về máy chủ điều khiển và chặn lưu lượng giả mạo nguồn',
          'Tăng tốc độ tải trang web cho người dùng bằng cách lưu bản sao nội dung',
          'Mã hoá toàn bộ lưu lượng đi ra Internet bằng một tunnel IPsec cố định',
          'Cho phép máy chủ nội bộ nhận kết nối từ Internet trên mọi cổng dịch vụ'],
         0,
         {'ok': 'Chỉ cho phép chiều ra các dịch vụ cần thiết (DNS, HTTP(S), NTP...) làm mã độc khó kết nối tới C2 qua cổng lạ, và chặn gói có IP nguồn không thuộc dải nội bộ (chống giả mạo). Đây là lớp phòng thủ cho lưu lượng ra, hay bị bỏ quên.',
          'B': 'Lưu bản sao nội dung để tăng tốc là việc của web cache/proxy cache. Egress filtering nhằm kiểm soát chứ không để tối ưu hiệu năng.',
          'C': 'Tunnel IPsec cố định là kỹ thuật VPN để mã hoá, không phải lọc. Egress filtering quyết định gói nào được đi ra theo luật.',
          'D': 'Cho phép nhận kết nối từ Internet trên mọi cổng là điều ngược lại, mở rộng bề mặt tấn công. Egress là chiều ra, và nên hẹp chứ không mở rộng.'}),
        ('M4 · Viết luật · Vận dụng',
         'Cần cho web server `198.51.100.10` (DMZ) nhận HTTPS từ Internet nhưng **chỉ** máy quản trị `10.1.0.5` được SSH vào. Bộ luật nào đúng thứ tự và nguyên tắc tối thiểu?',
         ['Permit any tới 198.51.100.10 tcp/443; permit 10.1.0.5 tới 198.51.100.10 tcp/22; cuối cùng deny any log',
          'Permit any tới 198.51.100.10 mọi dịch vụ; sau đó deny SSH; cuối cùng permit any log',
          'Permit 10.1.0.5 tới any mọi cổng; permit any tới 198.51.100.10 tcp/443; cuối cùng deny any',
          'Deny any any ở đầu danh sách; sau đó permit tcp/443 và tcp/22 tới 198.51.100.10 cho mọi nguồn'],
         0,
         {'ok': 'Mỗi dịch vụ được mở đúng nguồn, đích, cổng: HTTPS mở cho mọi nguồn, SSH chỉ cho IP quản trị; luật deny any ở cuối chặn phần còn lại (và có log). Đúng least privilege và đúng thứ tự cụ thể trước mặc định.',
          'B': 'Cho phép mọi dịch vụ trước rồi deny SSH phía sau là sai: luật rộng ở trên che luật deny nên SSH vẫn mở. Cũng phá nguyên tắc tối thiểu.',
          'C': 'Cho 10.1.0.5 truy cập mọi cổng tới mọi đích là quá rộng so với yêu cầu, và không có luật SSH cụ thể tới server DMZ theo yêu cầu.',
          'D': 'Đặt deny any any ở đầu danh sách khiến mọi luật permit sau đó không bao giờ được xét, dịch vụ ngừng hoàn toàn. Mở SSH cho mọi nguồn cũng sai yêu cầu.'}),
        ('M4 · Rà soát luật · Phân tích',
         'Báo cáo hit-count: luật 12 `permit 10.1.0.0/24 -> 192.0.2.50 tcp/8080` có 0 hit sau 12 tháng; luật 20 `permit any -> dmz any` có hàng triệu hit; luật 25 `deny any -> dmz tcp/3389` có 0 hit. Nhận định đúng?',
         ['Luật 25 bị luật 20 che khuất; cần sắp xếp lại, thu hẹp luật 20 và xem xét xoá luật 12',
          'Luật 25 không có hit vì không ai thử RDP; mọi luật đều ổn và nên giữ nguyên cấu hình',
          'Luật 20 là luật chặt chẽ nhất vì có nhiều hit; nên nhân bản mẫu này cho các vùng khác',
          'Luật 12 có 0 hit nên là luật quan trọng nhất; cần đưa lên đầu rule base để tăng hiệu năng'],
         0,
         {'ok': 'Luật 20 cho phép mọi thứ tới DMZ nên chặn RDP ở luật 25 không bao giờ chạm tới: đây là shadowing và RDP thực ra đang mở. Luật 12 không có hit 12 tháng là ứng viên xoá sau khi xác nhận với chủ dịch vụ.',
          'B': 'Hit bằng 0 ở luật deny đặt dưới luật permit rộng không chứng tỏ không ai thử RDP, mà do bị che. Cần kiểm tra thứ tự thay vì coi là ổn.',
          'C': 'Nhiều hit chỉ cho thấy nhiều lưu lượng, không phải chặt chẽ. Luật any tới any dịch vụ vi phạm least privilege nên không nên nhân bản.',
          'D': 'Hit bằng 0 không làm luật quan trọng, thường là luật thừa hoặc hết hạn. Đưa lên đầu không tăng hiệu năng và có thể làm thay đổi hành vi.'}),
    ]),
    ('Mục 3 – NAT trên firewall', [
        ('M4 · PAT · Nhận biết',
         'Nhiều máy trong LAN `192.168.10.0/24` cùng ra Internet bằng **một** địa chỉ công khai. Kiểu NAT nào được dùng?',
         ['**PAT / NAT overload**: dịch IP nguồn và phân biệt các phiên bằng số port nguồn',
          '**Static NAT 1:1**: ánh xạ cố định mỗi IP nội bộ sang đúng một IP công khai riêng',
          '**DNAT / port forwarding**: đổi IP và port đích cho lưu lượng từ Internet đi vào',
          '**NAT exemption**: bỏ qua mọi phép dịch cho lưu lượng nhắm vào tunnel VPN'],
         0,
         {'ok': 'PAT (còn gọi NAT overload) dịch IP nguồn nội bộ sang một IP công khai chung và dùng port nguồn khác nhau để phân biệt từng phiên. Nhờ đó hàng trăm máy dùng chung một địa chỉ công khai khi ra Internet.',
          'B': 'Static NAT 1:1 cần một IP công khai cho mỗi máy nội bộ, nên không giải quyết việc dùng chung một địa chỉ. Nó hợp với máy chủ cần địa chỉ công khai riêng.',
          'C': 'DNAT/port forwarding xử lý lưu lượng đi vào để xuất bản dịch vụ, không phải lưu lượng người dùng nội bộ đi ra Internet.',
          'D': 'NAT exemption chỉ tránh dịch địa chỉ cho lưu lượng vào VPN. Nó không giúp nhiều máy dùng chung địa chỉ công khai.'}),
        ('M4 · DNAT · Nhận biết',
         'Cần xuất bản web server nội bộ ở DMZ ra Internet qua IP công khai của firewall, cổng 443. Cấu hình NAT nào phù hợp?',
         ['**DNAT / port forwarding** đổi IP đích công khai của gói thành IP thật của server',
          '**Hairpin NAT** đổi nguồn cho gói đi vào và ra cùng một interface của firewall',
          '**PAT overload** dịch nguồn của các máy trong DMZ chung vào một địa chỉ công khai',
          '**Identity NAT** giữ nguyên mọi địa chỉ để gói không bị thay đổi khi qua firewall'],
         0,
         {'ok': 'DNAT (port forwarding) ánh xạ cặp IP công khai:443 sang IP thật của web server (ví dụ 198.51.100.10:443) khi gói đi từ Internet vào. Phải kèm luật policy cho phép tcp/443 tới server đó.',
          'B': 'Hairpin NAT dành cho máy nội bộ truy cập server bằng IP công khai (vào và ra cùng interface). Không phải cấu hình cơ bản để xuất bản dịch vụ ra Internet.',
          'C': 'PAT overload là dịch nguồn cho chiều ra, không xuất bản dịch vụ chiều vào. Nó không giúp Internet tìm được web server.',
          'D': 'Identity NAT không thay đổi địa chỉ nên không thể ánh xạ IP công khai về IP thật. Nó dùng để loại trừ lưu lượng khỏi phép dịch.'}),
        ('M4 · Hairpin · Thông hiểu',
         'Người dùng LAN không vào được `https://www.example.com` (đã trỏ về IP công khai của firewall được DNAT vào server nội bộ), nhưng từ Internet vẫn truy cập được. Nguyên nhân khái niệm?',
         ['Cần **hairpin NAT**: gói đi ra IP công khai rồi quay lại cùng interface nội bộ',
          'Cần **AH** thay cho ESP vì gói bị NAT không mã hoá được bằng IPsec',
          'Cần bật **transparent mode** để firewall không đổi địa chỉ của gói đi qua',
          'Cần **NAT-T** trên UDP 4500 để gói TCP đi xuyên qua thiết bị NAT biên'],
         0,
         {'ok': 'Khi máy LAN dùng IP công khai, gói đi vào firewall rồi bị DNAT trở lại mạng nội bộ qua cùng interface. Nếu không dịch cả nguồn (hairpin NAT) server sẽ trả lời thẳng cho client trong LAN, bỏ qua firewall, nên kết nối đứt.',
          'B': 'AH, ESP là thành phần IPsec, không liên quan tới việc client LAN truy cập IP công khai qua DNAT. Hơn nữa AH không đi qua NAT được.',
          'C': 'Transparent mode là cách chèn firewall như bridge L2, không giải quyết định tuyến vòng của gói dịch vụ nội bộ qua IP công khai.',
          'D': 'NAT-T chỉ dành cho IPsec/ESP đi qua NAT. Truy cập HTTPS (TCP) không dùng NAT-T.'}),
        ('M4 · Thứ tự NAT và policy · Thông hiểu',
         'Trên firewall dùng Linux netfilter, khi DNAT xuất bản server nội bộ thì luật lọc `FORWARD` nên khớp địa chỉ đích nào?',
         ['IP thật của server nội bộ, vì DNAT ở PREROUTING chạy trước khi lọc FORWARD',
          'IP công khai gốc của gói, vì DNAT chỉ chạy sau khi lọc FORWARD xong',
          'IP của interface ra, vì chính nó được dùng làm đích sau khi dịch xong',
          'Địa chỉ broadcast của mạng con, vì gói được nhân bản trước khi lọc'],
         0,
         {'ok': 'Netfilter áp dụng DNAT ở PREROUTING, trước quyết định định tuyến, nên đến lượt chain FORWARD thì đích đã là IP thật của server. SNAT thì ngược lại, ở POSTROUTING sau lọc, nên luật FORWARD thấy IP nguồn trước SNAT. Hãng khác có thể khác, cần đọc tài liệu từng hãng.',
          'B': 'Nếu DNAT chạy sau FORWARD thì luật phải ghi IP công khai, nhưng với netfilter thứ tự là PREROUTING (DNAT) trước FORWARD. Mô tả này đảo ngược thứ tự thật.',
          'C': 'IP interface ra không phải là đích của gói sau DNAT. Đích sau DNAT là địa chỉ máy chủ nội bộ đã cấu hình.',
          'D': 'Broadcast không liên quan; DNAT đổi đích sang một IP unicast cụ thể của server, gói không bị nhân bản.'}),
        ('M4 · NAT exemption · Vận dụng',
         'Tunnel IPsec nối `10.1.0.0/24` với `10.2.0.0/24`. Firewall HQ có luật PAT chung cho mọi lưu lượng ra Internet. Cấu hình nào đảm bảo lưu lượng sang chi nhánh vào tunnel đúng mạng?',
         ['Thêm luật NAT exemption (no-NAT) 10.1.0.0/24 tới 10.2.0.0/24 đặt trước luật PAT chung',
          'Thêm luật PAT riêng đổi 10.1.0.0/24 sang IP công khai cho lưu lượng tới 10.2.0.0/24',
          'Xoá luật PAT chung của firewall để lưu lượng nào cũng giữ nguyên địa chỉ nguồn',
          'Đổi traffic selector thành IP công khai của firewall để khớp với địa chỉ sau khi dịch'],
         0,
         {'ok': 'Lưu lượng sang chi nhánh phải giữ IP thật 10.1.0.0/24 để khớp traffic selector/crypto ACL. NAT exemption bỏ qua dịch cho cặp mạng đó và phải nằm trước luật PAT chung, vì NAT cũng áp dụng first match.',
          'B': 'PAT đổi nguồn thành IP công khai khiến gói không còn khớp mạng 10.1.0.0/24 trong selector nên bị loại khỏi tunnel hoặc gửi ra Internet thường.',
          'C': 'Xoá PAT làm người dùng nội bộ mất khả năng ra Internet, trong khi chỉ cần loại trừ riêng lưu lượng VPN.',
          'D': 'Selector là mạng nội bộ hai đầu thoả thuận, không phải IP công khai gateway. Đổi như vậy tunnel không bảo vệ đúng mạng LAN.'}),
        ('M4 · Cấu hình NAT · Phân tích',
         'Sau khi thêm luật mới, VPN tới chi nhánh ngừng truyền dữ liệu. Bảng NAT hiện:\n`1) nat (inside,outside) source dynamic any interface` (PAT cho mọi nguồn)\n`2) nat (inside,outside) source static LAN-HQ LAN-HQ destination static LAN-BR LAN-BR` (no-NAT)\nVấn đề và cách sửa?',
         ['Luật PAT chung đứng trước luật no-NAT nên bị khớp trước; đưa luật no-NAT lên đầu',
          'Luật no-NAT sai vì không được dùng static trong NAT; cần đổi sang dynamic',
          'Hai luật chỉ khác interface nên giống nhau; cần xoá luật no-NAT cho gọn',
          'Chỉ cần đổi interface thành `dmz` ở luật PAT để tách riêng khỏi lưu lượng VPN'],
         0,
         {'ok': 'Bảng NAT cũng xử lý theo thứ tự, luật khớp đầu tiên thắng. Luật PAT tổng quát đứng trước nên lưu lượng sang chi nhánh bị dịch thành IP công khai, không khớp traffic selector. Đưa luật no-NAT (identity) lên trước luật PAT là cách sửa.',
          'B': 'No-NAT chính là static identity NAT (địa chỉ giữ nguyên); đổi sang dynamic sẽ dịch địa chỉ và phá tunnel.',
          'C': 'Hai luật khác nhau: một dịch nguồn, một giữ nguyên cho cặp nguồn-đích cụ thể. Xoá no-NAT làm lỗi nặng hơn.',
          'D': 'Đổi interface của luật PAT sang vùng khác không loại trừ lưu lượng VPN và còn làm người dùng mất NAT khi ra Internet.'}),
    ]),
    ('Mục 4 – Kiến trúc vùng biên', [
        ('M4 · DMZ · Nhận biết',
         '**DMZ** (vùng phi quân sự) trong kiến trúc mạng biên dùng để làm gì?',
         ['Đặt các máy chủ phục vụ Internet vào vùng đệm tách khỏi mạng nội bộ',
          'Lưu trữ bản sao lưu cấu hình thiết bị mạng trong vùng không có firewall nào',
          'Cho phép toàn bộ người dùng nội bộ truy cập trực tiếp vào Internet không qua kiểm soát',
          'Thay thế hoàn toàn firewall bằng thiết bị chuyển mạch lớp 2 có VLAN riêng'],
         0,
         {'ok': 'DMZ là vùng trung gian giữa Internet và mạng nội bộ, chứa web, mail, DNS công cộng... Truy cập từ Internet chỉ tới DMZ; từ DMZ vào nội bộ phải qua luật firewall chặt, nên máy chủ bị chiếm khó tiến sâu hơn.',
          'B': 'Nơi lưu cấu hình thiết bị thuộc về hệ thống quản trị/sao lưu nội bộ, được bảo vệ chặt chứ không đặt ở vùng tiếp xúc Internet.',
          'C': 'Cho người dùng ra Internet không qua kiểm soát đi ngược mục đích kiểm soát vùng biên; DMZ không phải đường tắt ra Internet.',
          'D': 'DMZ cần firewall để thực thi luật giữa các vùng; chỉ dùng VLAN lớp 2 không áp luật lọc theo trạng thái giữa các vùng.'}),
        ('M4 · Bastion · Nhận biết',
         'Vai trò của **jump host / bastion host** khi quản trị máy chủ trong vùng nhạy cảm?',
         ['Là điểm trung gian duy nhất được phép quản trị, có xác thực mạnh và ghi log phiên',
          'Là máy chủ web công khai dùng để phục vụ trang chủ cho người dùng Internet',
          'Là thiết bị cân bằng tải phân chia lưu lượng web giữa nhiều server phía sau',
          'Là máy chủ DNS đệ quy dùng cho toàn bộ máy trạm trong mạng nội bộ'],
         0,
         {'ok': 'Bastion/jump host là cửa quản trị duy nhất tới vùng nhạy cảm: SSH/RDP chỉ được phép từ máy này, có MFA, hạn chế người dùng và ghi lại phiên. Nhờ vậy giảm số đường vào và dễ truy vết khi có sự cố.',
          'B': 'Máy chủ web công khai là mục tiêu tấn công chính nên đặt ở DMZ, không đóng vai trò quản trị.',
          'C': 'Cân bằng tải phân phối lưu lượng dịch vụ, không dùng để kiểm soát truy cập quản trị.',
          'D': 'DNS đệ quy phục vụ phân giải tên, không liên quan tới việc kiểm soát đường quản trị vào server.'}),
        ('M4 · Reverse proxy · Thông hiểu',
         'Đặt **reverse proxy** trước web server ở DMZ mang lại lợi ích bảo mật nào so với để server tiếp xúc trực tiếp Internet?',
         ['Ẩn địa chỉ server thật, kết thúc TLS và có thể kèm lọc WAF trước khi chuyển tiếp',
          'Cho phép server thật không cần cập nhật bản vá vì proxy tự vá lỗi bên trong',
          'Mã hoá thiết bị đầu cuối của người dùng bằng một tunnel IPsec đến tận proxy',
          'Chuyển toàn bộ nhật ký truy cập sang hệ thống bên ngoài và tắt log của server'],
         0,
         {'ok': 'Reverse proxy nhận kết nối từ client, kết thúc TLS, kiểm tra/lọc (thường tích hợp WAF) rồi mới chuyển tiếp tới server. Server thật không lộ địa chỉ và không tiếp xúc trực tiếp với Internet.',
          'B': 'Proxy không thay thế việc vá lỗi; lỗ hổng ứng dụng ở server vẫn tồn tại nếu proxy không chặn đúng mẫu tấn công.',
          'C': 'Reverse proxy làm việc ở lớp ứng dụng (HTTP/TLS), không dựng tunnel IPsec tới thiết bị đầu cuối của người dùng.',
          'D': 'Reverse proxy không có nhiệm vụ tắt log của server; ngược lại log tập trung thường được khuyến khích.'}),
        ('M4 · Thiết kế DMZ · Thông hiểu',
         'So sánh DMZ **một firewall (three-legged)** và **hai firewall (dual)**, điểm khác biệt về bảo mật là gì?',
         ['Hai firewall tách riêng lớp ngoài và lớp trong nên không còn một điểm lỗi duy nhất',
          'Một firewall luôn an toàn hơn vì có ít thiết bị hơn để cấu hình sai và bị tấn công',
          'Hai firewall bắt buộc phải cùng hãng, cùng phiên bản phần mềm để hoạt động được',
          'Một firewall với ba interface không thể áp luật khác nhau cho từng vùng'],
         0,
         {'ok': 'Với dual firewall, firewall ngoài bảo vệ DMZ khỏi Internet và firewall trong bảo vệ nội bộ khỏi DMZ. Kẻ tấn công phải vượt hai lớp, và nếu dùng sản phẩm khác nhau thì một lỗ hổng không đủ phá cả hai. Đổi lại chi phí và vận hành phức tạp hơn.',
          'B': 'Ít thiết bị đơn giản hơn nhưng là một điểm lỗi duy nhất; nếu bị chiếm hoặc cấu hình sai thì cả ba vùng đều lộ. Đơn giản không đồng nghĩa an toàn hơn.',
          'C': 'Không bắt buộc cùng hãng; ngược lại, dùng hai hãng khác nhau thường được khuyến khích để giảm rủi ro cùng lỗ hổng.',
          'D': 'Firewall ba interface vẫn áp luật riêng cho từng cặp vùng; đó là mô hình three-legged phổ biến.'}),
        ('M4 · Phân vùng nội bộ · Vận dụng',
         'Công ty có máy chủ ứng dụng, máy trạm, camera IP và Wi-Fi khách đều trong một mạng phẳng. Bước thiết kế nào làm giảm **lateral movement** hiệu quả nhất?',
         ['Tách thành các VLAN/zone riêng và đặt firewall giữa chúng với luật mặc định deny',
          'Gộp thêm nhiều thiết bị vào một mạng con lớn để quản lý đơn giản hơn nữa',
          'Chỉ đổi mật khẩu quản trị switch hằng năm mà giữ nguyên cấu trúc mạng phẳng',
          'Cho phép mọi vùng truy cập SMB lẫn nhau để thuận tiện chia sẻ tập tin'],
         0,
         {'ok': 'Phân vùng nội bộ (segmentation) giới hạn tầm với của kẻ tấn công: một máy bị chiếm chỉ chạm được vùng của nó và các luật cho phép tối thiểu sang vùng khác. Firewall giữa vùng còn cho phép ghi log và phát hiện di chuyển ngang.',
          'B': 'Gộp thành mạng lớn hơn làm bề mặt di chuyển ngang rộng hơn, ngược với mục tiêu giảm lateral movement.',
          'C': 'Đổi mật khẩu quản trị là biện pháp tốt nhưng không thay đổi thực tế mạng phẳng cho phép máy bị chiếm chạm tới mọi nơi.',
          'D': 'Mở SMB giữa các vùng là cách mã độc lây lan quen thuộc, làm lateral movement dễ hơn.'}),
        ('M4 · Phân tích kiến trúc · Phân tích',
         'Sơ đồ: Internet — FW — DMZ(web) và FW — LAN. Luật hiện có: `permit any -> web tcp/443`; `permit web -> LAN any` (để web truy cập CSDL); `permit LAN -> any any`. Web server bị khai thác. Điểm yếu thiết kế lớn nhất?',
         ['Luật `web -> LAN any` quá rộng, cho phép kẻ chiếm web server đi thẳng vào toàn bộ LAN',
          'Luật cho phép 443 từ Internet tới web là sai vì DMZ không được nhận HTTPS',
          'Luật `LAN -> any any` là lỗi vì người dùng nội bộ không bao giờ được ra Internet',
          'Việc dùng chung một firewall là lỗi vì hệ thống chưa dùng đủ ba interface khác nhau'],
         0,
         {'ok': 'Cho web server truy cập mọi dịch vụ ở LAN làm DMZ mất ý nghĩa: khi web bị chiếm, kẻ tấn công dùng ngay quyền này để tiếp cận LAN. Cần thu hẹp thành chỉ đúng IP và cổng CSDL cần thiết (ví dụ tcp/5432 tới một server cụ thể).',
          'B': 'Cho HTTPS từ Internet tới web server DMZ là chức năng đúng của DMZ, không phải lỗi thiết kế.',
          'C': 'Cho người dùng ra Internet là nhu cầu bình thường (nên lọc egress), không phải điểm yếu lớn nhất trong tình huống này.',
          'D': 'Sơ đồ đã đủ vùng; ba interface là mô hình three-legged hợp lệ, chỉ cần luật hợp lý. Số firewall không phải nguyên nhân khiến web chiếm được LAN.'}),
    ]),
    ('Mục 5 – IPsec: khái niệm', [
        ('M4 · Phase 1 và 2 · Nhận biết',
         'Trong IPsec, **IKE SA (Phase 1)** và **Child SA / IPsec SA (Phase 2)** khác nhau thế nào?',
         ['IKE SA là kênh điều khiển được bảo vệ; Child SA mang dữ liệu người dùng bằng ESP',
          'IKE SA mang dữ liệu người dùng bằng ESP; Child SA chỉ dùng để xác thực thiết bị',
          'IKE SA chỉ có ở IKEv2 và Child SA chỉ có ở IKEv1, hai thứ không dùng chung',
          'IKE SA dùng cho giao thức AH còn Child SA dùng cho giao thức TLS ở lớp ứng dụng'],
         0,
         {'ok': 'IKE SA (ISAKMP SA) là kênh quản lý giữa hai gateway: xác thực, thương lượng và sinh khoá. Child SA (IPsec SA) là các SA một chiều thực sự mang gói dữ liệu bằng ESP, mỗi chiều có SPI riêng; có thể tạo, rekey nhiều Child SA dưới một IKE SA.',
          'B': 'Đảo ngược vai trò: dữ liệu người dùng đi trong Child SA, còn IKE SA chỉ dùng để thương lượng và bảo vệ bản tin điều khiển.',
          'C': 'Cả hai phiên bản đều có hai tầng SA, chỉ khác cách gọi (Phase 1/2 ở IKEv1; IKE SA/Child SA ở IKEv2).',
          'D': 'Child SA không liên quan tới TLS; TLS là giao thức khác ở lớp ứng dụng. SA của IPsec bảo vệ ở lớp mạng bằng ESP hoặc AH.'}),
        ('M4 · ESP và AH · Nhận biết',
         'Giao thức nào trong IPsec cung cấp **mã hoá** dữ liệu và (cùng với xác thực) thường được dùng cho VPN, đi bằng giao thức IP số 50?',
         ['**ESP** (Encapsulating Security Payload)',
          '**AH** (Authentication Header)',
          '**GRE** (Generic Routing Encapsulation)',
          '**IKE** (Internet Key Exchange)'],
         0,
         {'ok': 'ESP (RFC 4303) là giao thức IP số 50, cung cấp mã hoá, xác thực nguồn và toàn vẹn (hoặc AEAD như AES-GCM). Đây là lựa chọn thực tế cho VPN vì dữ liệu cần được giữ bí mật.',
          'B': 'AH (giao thức IP số 51) chỉ bảo đảm toàn vẹn và xác thực nguồn, không mã hoá nội dung, và hỏng khi qua NAT vì xác thực cả IP header.',
          'C': 'GRE (giao thức IP số 47) chỉ đóng gói để tạo tunnel, không có mã hoá hay xác thực; thường kết hợp với IPsec để có mã hoá.',
          'D': 'IKE là giao thức thương lượng chạy trên UDP 500/4500 để dựng SA, không phải là giao thức mang dữ liệu có số IP 50.'}),
        ('M4 · IKEv1 và IKEv2 · Thông hiểu',
         'Vì sao **IKEv2** (RFC 7296) được ưu tiên hơn **IKEv1** trong triển khai mới?',
         ['Gọn hơn (4 bản tin dựng IKE SA và Child SA đầu), hỗ trợ EAP, MOBIKE và DPD chuẩn',
          'Dùng AH thay ESP nên dữ liệu được mã hoá mạnh hơn mà không cần thêm cấu hình nào',
          'Bỏ hoàn toàn bước xác thực nên tunnel dựng nhanh hơn, ít xung đột cấu hình hơn',
          'Chạy trên TCP cổng 443 nên không bao giờ bị chặn bởi bất kỳ firewall nào'],
         0,
         {'ok': 'IKEv2 giảm số bản tin (IKE_SA_INIT và IKE_AUTH dựng cả IKE SA lẫn Child SA đầu tiên), tích hợp NAT-T, DPD, hỗ trợ EAP (người dùng từ xa) và MOBIKE (đổi địa chỉ khi di chuyển), ít lỗi tương thích hơn Main/Aggressive Mode của IKEv1.',
          'B': 'IKEv2 không chuyển sang AH; ESP vẫn là giao thức mang dữ liệu. AH không mã hoá nên không "mã hoá mạnh hơn".',
          'C': 'Xác thực vẫn bắt buộc ở IKEv2 (bản tin IKE_AUTH); bỏ xác thực sẽ phá toàn bộ mô hình bảo mật.',
          'D': 'IKE chạy trên UDP 500/4500, không phải TCP 443, nên vẫn có thể bị firewall chặn nếu không mở cổng.'}),
        ('M4 · NAT-T · Thông hiểu',
         'Hai gateway IPsec nằm sau thiết bị NAT. Vì sao cần **NAT-T** và nó hoạt động ra sao?',
         ['ESP không có port nên khó qua NAT; NAT-T bọc ESP trong UDP cổng 4500',
          'IKE không chạy được qua NAT nên NAT-T chuyển IKE sang TCP cổng 443',
          'NAT-T thay thế thuật toán DH bằng khoá cố định để NAT khỏi làm hỏng nó',
          'NAT-T chuyển IPsec sang transport mode để giữ nguyên IP header của gói gốc'],
         0,
         {'ok': 'ESP là giao thức IP 50 không có số port nên PAT không theo dõi được nhiều phiên. NAT-T (RFC 3948) bọc ESP trong UDP 4500, nên NAT xử lý như lưu lượng UDP thông thường; các bên phát hiện NAT bằng bản tin NAT_DETECTION trong lúc thương lượng IKE.',
          'B': 'IKE vẫn dùng UDP (500 rồi chuyển sang 4500 khi có NAT), không chuyển sang TCP 443.',
          'C': 'NAT-T không đụng tới trao đổi khoá; DH vẫn được thực hiện bình thường để sinh khoá phiên.',
          'D': 'NAT-T vẫn dùng được cho cả tunnel mode lẫn transport mode, không có nhiệm vụ đổi chế độ.'}),
        ('M4 · Chọn thuật toán · Vận dụng',
         'Cần chuẩn hoá cấu hình IPsec cho VPN site-to-site mới. Bộ tham số nào đáp ứng khuyến nghị an toàn hiện nay?',
         ['IKEv2, AES-256-GCM, SHA-256 hoặc cao hơn cho PRF/hash, DH group 14 hoặc ECDH group 19/20',
          'IKEv1 Aggressive Mode, 3DES, MD5, DH group 2 và PSK chung ngắn cho mọi chi nhánh',
          'IKEv1, DES, SHA-1, DH group 1 để tương thích tối đa với các thiết bị đời cũ',
          'IKEv2, AES-128-CBC, MD5, DH group 5 và không dùng PFS để tăng tốc độ xử lý'],
         0,
         {'ok': 'Khuyến nghị (NIST SP 800-77r1 và thực hành hiện nay): IKEv2, mã hoá AEAD AES-GCM, SHA-256 trở lên, DH group 14 (MODP 2048) hoặc nhóm đường cong elliptic 19/20 (P-256/P-384), bật PFS. Tránh DES/3DES, MD5, SHA-1 và nhóm DH 1/2/5.',
          'B': 'Aggressive Mode lộ định danh và có thể bị dò PSK, 3DES và MD5 đã lỗi thời, DH group 2 (1024 bit) quá yếu, PSK chung cho mọi chi nhánh rủi ro cao.',
          'C': 'DES, SHA-1 và DH group 1 (768 bit) đều không còn an toàn; tương thích đời cũ không phải lý do chấp nhận mức bảo mật đó.',
          'D': 'MD5 và DH group 5 (1536 bit) không còn khuyến nghị; tắt PFS làm lộ khoá dài hạn kéo theo lộ dữ liệu quá khứ.'}),
        ('M4 · PFS và lifetime · Phân tích',
         'Một gateway ghi nhận lỗi rekey định kỳ: IKE SA lifetime 24 giờ, Child SA 1 giờ bên mình, đối tác cấu hình 8 giờ. Có bật PFS (DH group 14) một đầu nhưng đầu kia tắt. Đánh giá nào đúng?',
         ['Lifetime lệch thường tự dùng giá trị nhỏ hơn, nhưng PFS bật/tắt không khớp có thể làm rekey lỗi',
          'Lifetime lệch luôn làm tunnel không dựng được, còn PFS chỉ là tuỳ chọn cho đẹp',
          'PFS chỉ ảnh hưởng tới tốc độ tải, không liên quan tới thương lượng Child SA',
          'Lifetime Child SA luôn phải lớn hơn lifetime IKE SA, nếu không tunnel sẽ không lên'],
         0,
         {'ok': 'Lifetime hai đầu không cần bằng nhau: mỗi bên đề xuất và dùng giá trị nhỏ hơn sau thương lượng. Nhưng PFS (group DH cho Child SA) phải khớp: một bên đòi, bên kia không có thì thương lượng Child SA/rekey thất bại (thường NO_PROPOSAL_CHOSEN).',
          'B': 'Lifetime khác nhau thường vẫn thương lượng được, không làm tunnel hỏng ngay; PFS là một phần của đề xuất Child SA nên không chỉ là tuỳ chọn trang trí.',
          'C': 'PFS ảnh hưởng đến việc trao đổi DH khi tạo Child SA, nên liên quan trực tiếp tới thương lượng chứ không chỉ tốc độ.',
          'D': 'Thông lệ ngược lại: Child SA ngắn hơn IKE SA (giờ so với ngày). Không có quy tắc bắt buộc Child SA lớn hơn.'}),
    ]),
    ('Mục 6 – VPN IPsec Site-to-Site: triển khai và xử lý sự cố', [
        ('M4 · Cổng và giao thức · Nhận biết',
         'Để IPsec Site-to-Site có NAT-T hoạt động qua firewall ở giữa, cần cho phép những gì?',
         ['UDP 500 và UDP 4500 cho IKE/NAT-T, cùng ESP (giao thức IP số 50) khi không có NAT',
          'Chỉ TCP 443, vì mọi lưu lượng VPN đều được bọc trong phiên HTTPS thông thường',
          'Chỉ ICMP echo, vì tunnel được dựng dựa trên các bản tin ping giữa hai đầu',
          'TCP 22 và TCP 23, vì hai gateway thương lượng khoá bằng các phiên SSH và telnet'],
         0,
         {'ok': 'IKE dùng UDP 500; khi phát hiện NAT, IKE và ESP chuyển sang UDP 4500 (NAT-T). Khi giữa hai đầu không có NAT, ESP đi trực tiếp bằng giao thức IP 50 nên cần cho phép. Chặn một trong các thành phần này là nguyên nhân phổ biến khiến tunnel không lên.',
          'B': 'IPsec không chạy trong HTTPS; TCP 443 là cổng của TLS VPN (như SSL VPN) chứ không phải của IPsec Site-to-Site.',
          'C': 'Ping không tham gia dựng tunnel; ICMP chỉ dùng để thử nghiệm lưu lượng sau khi tunnel lên.',
          'D': 'SSH và telnet là giao thức quản trị, không dùng để thương lượng khoá IPsec.'}),
        ('M4 · Lệnh kiểm tra · Nhận biết',
         'Trên **Cisco IOS**, lệnh nào cho biết trạng thái **IKE SA (Phase 1)** của VPN?',
         ['`show crypto isakmp sa`',
          '`show crypto ipsec sa`',
          '`show ip route vrf`',
          '`show ip nat translations`'],
         0,
         {'ok': '`show crypto isakmp sa` liệt kê các IKE (ISAKMP) SA với trạng thái như QM_IDLE (Phase 1 xong, sẵn sàng Phase 2) hoặc MM_NO_STATE (chưa hoàn tất). Với IKEv2 có lệnh tương ứng `show crypto ikev2 sa`.',
          'B': '`show crypto ipsec sa` cho thông tin IPsec SA (Phase 2) như traffic selector, bộ đếm gói encaps/decaps; đây là Phase 2 chứ không phải trạng thái IKE SA.',
          'C': '`show ip route vrf` hiển thị bảng định tuyến theo VRF, không cho biết trạng thái SA.',
          'D': '`show ip nat translations` hiển thị bảng dịch NAT, hữu ích khi kiểm tra NAT exemption nhưng không liệt kê SA của IPsec.'}),
        ('M4 · Route-based và policy-based · Thông hiểu',
         'Vì sao **route-based VPN (VTI)** linh hoạt hơn **policy-based** khi chi nhánh có nhiều mạng và dùng định tuyến động?',
         ['Tunnel là interface ảo, định tuyến quyết định lưu lượng vào tunnel, selector thường là any',
          'Route-based không dùng IPsec mà dùng giao thức định tuyến để tự mã hoá dữ liệu',
          'Route-based luôn nhanh hơn vì không cần thương lượng IKE khi khởi tạo tunnel',
          'Route-based chỉ cần một khoá chung toàn mạng nên không cần quản lý nhiều SA'],
         0,
         {'ok': 'Với VTI, tunnel là một interface định tuyến; thêm mạng chỉ cần thêm route (tĩnh hoặc OSPF/BGP) mà không sửa crypto ACL/selector. Policy-based dùng danh sách mạng cụ thể nên mỗi lần thêm mạng phải sửa selector hai đầu.',
          'B': 'Route-based vẫn dùng IPsec (IKE và ESP) để mã hoá; định tuyến chỉ chọn lưu lượng vào interface tunnel.',
          'C': 'Route-based vẫn thương lượng IKE như bình thường; không có cơ chế bỏ qua thương lượng.',
          'D': 'Số SA phụ thuộc vào cấu hình, không phải do route-based dùng chung một khoá cho cả mạng.'}),
        ('M4 · Lỗi traffic selector · Thông hiểu',
         'Log strongSwan: `received TS_UNACCEPTABLE notify, no CHILD_SA built`. IKE SA vẫn `ESTABLISHED`. Nguyên nhân khái niệm?',
         ['Traffic selector hai đầu không khớp nhau (mạng local/remote lệch) nên Child SA bị từ chối',
          'Chứng chỉ hoặc PSK sai nên hai bên không xác thực được lẫn nhau ở bước đầu',
          'Cổng UDP 500 bị chặn nên bản tin đầu tiên của IKE_SA_INIT không bao giờ tới nơi',
          'Hai đầu chọn khác thuật toán DH nên không dựng được kênh bảo vệ của IKE SA'],
         0,
         {'ok': 'TS_UNACCEPTABLE xuất hiện ở bước tạo Child SA (trong IKE_AUTH): đối tác không chấp nhận cặp mạng TSi/TSr đề xuất. IKE SA đã lên (xác thực và DH thành công) nhưng selector phải đối xứng, ví dụ local 10.1.0.0/24 phải khớp với remote bên kia.',
          'B': 'Sai PSK/chứng chỉ gây lỗi AUTHENTICATION_FAILED khiến IKE SA không lên, trong khi ở đây IKE SA đã ESTABLISHED.',
          'C': 'Chặn UDP 500 khiến không có phản hồi IKE_SA_INIT (timeout); log sẽ không có bản tin notify nhận được từ đối tác.',
          'D': 'Khác DH/thuật toán gây NO_PROPOSAL_CHOSEN ở IKE_SA_INIT, trước khi IKE SA có thể ESTABLISHED.'}),
        ('M4 · Xử lý sự cố · Vận dụng',
         'Tunnel lên, `show crypto ipsec sa` hiện `#pkts encaps: 120` nhưng `#pkts decaps: 0`. Hành động kiểm tra hợp lý nhất?',
         ['Kiểm tra route và ACL ở đầu bên kia, xem ESP hoặc UDP 4500 chiều về có bị chặn không',
          'Đổi cổng quản trị của router để các bản tin IKE đi theo hướng mới tới đối tác',
          'Xoá toàn bộ cấu hình crypto và dựng lại từ đầu trước khi xem log ở hai đầu',
          'Tăng MTU của giao diện lên 9000 để mỗi gói mang nhiều dữ liệu hơn qua tunnel'],
         0,
         {'ok': 'encaps tăng nghĩa là mình mã hoá và gửi đi; decaps bằng 0 nghĩa là chưa nhận lại gì. Tunnel đã lên nên không phải lỗi proposal; cần xem đối tác có route về mạng của mình không, firewall giữa đường có chặn ESP/UDP 4500 chiều về không, và đối tác có nhận được gói không.',
          'B': 'Cổng quản trị không liên quan tới IKE/ESP; đổi nó không làm gói trả lời về được.',
          'C': 'Xoá cấu hình khi chưa có chẩn đoán gây gián đoạn thêm và có thể mất cả bằng chứng; nên đọc bộ đếm và log hai đầu trước.',
          'D': 'Tăng MTU quá lớn có thể gây phân mảnh, và không làm decaps khác 0 khi vấn đề là gói không về.'}),
        ('M4 · Đọc trạng thái SA · Phân tích',
         'Output:\n`IPv4 Crypto ISAKMP SA`\n`dst 198.51.100.2 src 203.0.113.2 state MM_NO_STATE conn-id 0 status ACTIVE (deleted)`\nKết luận và bước tiếp theo?',
         ['Phase 1 chưa hoàn tất; so lại proposal/PSK hai đầu và kiểm tra UDP 500 bị chặn không',
          'Phase 1 và Phase 2 đều đã hoàn tất; chỉ cần kiểm tra bộ đếm gói trong ipsec sa',
          'Tunnel hoạt động bình thường; trạng thái này nghĩa là đang truyền dữ liệu hai chiều',
          'Lỗi nằm ở NAT exemption nên cần sửa luật no-NAT trước khi làm bất cứ việc nào khác'],
         0,
         {'ok': 'MM_NO_STATE (Main Mode chưa có trạng thái) cùng trạng thái deleted cho thấy Phase 1 không hoàn tất. Nguyên nhân thường là proposal IKE lệch, PSK sai hoặc gói IKE không tới được (UDP 500 bị chặn). Dùng debug crypto isakmp để xem lỗi cụ thể.',
          'B': 'Trạng thái bình thường khi Phase 1 xong là QM_IDLE; chưa có Phase 1 thì chưa có Phase 2 để đọc bộ đếm.',
          'C': 'MM_NO_STATE không phải trạng thái hoạt động; dữ liệu truyền hai chiều cần SA đã hoàn tất và bộ đếm tăng.',
          'D': 'Thiếu NAT exemption là lỗi khi tunnel đã lên mà lưu lượng không đi đúng; ở đây Phase 1 còn chưa xong nên chưa thể là nguyên nhân.'}),
    ]),
    ('Mục 7 – IDS/IPS', [
        ('M4 · IDS và IPS · Nhận biết',
         'Điểm khác nhau cơ bản giữa **IDS** và **IPS** về cách đặt và hành động là gì?',
         ['IDS nhận bản sao lưu lượng và cảnh báo; IPS nằm inline và có thể chặn gói',
          'IDS nằm inline và chặn gói; IPS chỉ nhận bản sao từ cổng SPAN để ghi log',
          'IDS chỉ bảo vệ máy chủ; IPS chỉ bảo vệ thiết bị đầu cuối của người dùng',
          'IDS dùng cho IPv4; IPS dùng cho IPv6 vì khác nhau về cấu trúc gói tin'],
         0,
         {'ok': 'IDS (passive) nhận bản sao lưu lượng qua SPAN/TAP, phát hiện và cảnh báo mà không ảnh hưởng đường truyền. IPS (inline) nằm trên đường đi của lưu lượng nên có thể drop hoặc reset gói độc hại, đổi lại nếu hỏng thì có thể ảnh hưởng mạng.',
          'B': 'Đảo ngược vai trò: chính IDS là bên chỉ nhận bản sao để cảnh báo, còn IPS mới là bên inline.',
          'C': 'Không phân theo đối tượng bảo vệ theo cách này; HIDS bảo vệ máy chủ, NIDS giám sát mạng, và cả IDS lẫn IPS đều có thể ở hai dạng.',
          'D': 'Không phân theo phiên bản IP; cả IDS và IPS đều xử lý IPv4 và IPv6.'}),
        ('M4 · NIDS và HIDS · Nhận biết',
         '**HIDS** khác **NIDS** ở điểm nào?',
         ['HIDS chạy trên máy chủ, theo dõi log, tệp và tiến trình; NIDS theo dõi lưu lượng mạng',
          'HIDS chạy trên switch, đọc bảng MAC; NIDS chạy trên máy trạm để quét virus',
          'HIDS chỉ phát hiện tấn công từ xa; NIDS chỉ phát hiện thay đổi cấu hình cục bộ',
          'HIDS dùng riêng cho mạng không dây; NIDS dùng riêng cho mạng có dây'],
         0,
         {'ok': 'HIDS (Host-based) cài trên từng máy chủ để giám sát log, tính toàn vẹn tệp, tiến trình, thấy được cả hoạt động sau khi giải mã. NIDS (Network-based) đặt trên đường mạng, phân tích gói; hai loại bổ sung nhau.',
          'B': 'Switch và bảng MAC không phải nơi chạy HIDS; hơn nữa NIDS không phải là phần mềm quét virus trên máy trạm.',
          'C': 'Đảo lẫn: HIDS thấy thay đổi cục bộ trên máy chủ, NIDS thấy lưu lượng mạng; cả hai đều có thể phát hiện nhiều loại hoạt động.',
          'D': 'Không phân theo môi trường có dây hay không dây; sự khác biệt là vị trí quan sát (host hay mạng).'}),
        ('M4 · Signature và anomaly · Thông hiểu',
         'So sánh phát hiện theo **signature** và theo **anomaly**, nhận định nào đúng?',
         ['Signature ít báo nhầm nhưng bỏ sót tấn công mới; anomaly bắt được cái lạ nhưng dễ báo nhầm',
          'Signature bắt được mọi tấn công chưa từng biết; anomaly chỉ bắt được mẫu đã có trong cơ sở dữ liệu',
          'Signature cần học hành vi bình thường từ trước; anomaly chỉ cần danh sách mẫu tải sẵn',
          'Signature và anomaly giống nhau về cơ chế, chỉ khác tên gọi theo từng hãng sản xuất'],
         0,
         {'ok': 'Signature so khớp mẫu đã biết nên chính xác với tấn công đã có luật nhưng không thấy tấn công mới (zero-day). Anomaly xây dựng mức cơ sở hành vi bình thường rồi báo độ lệch nên có thể bắt cái chưa biết, đổi lại tỷ lệ false positive cao hơn và cần giai đoạn học.',
          'B': 'Ngược lại: signature chỉ biết mẫu đã có sẵn, còn anomaly mới có khả năng thấy hành vi lạ.',
          'C': 'Đảo cơ chế: anomaly mới cần mô hình cơ sở hành vi, còn signature cần danh sách mẫu.',
          'D': 'Hai phương pháp có nguyên lý khác hẳn nhau (so khớp mẫu và so lệch hành vi), không chỉ là cách gọi.'}),
        ('M4 · Fail-open và fail-closed · Thông hiểu',
         'Một IPS đặt **inline** tại cửa mạng bị treo. Chọn **fail-open** hay **fail-closed** là đánh đổi gì?',
         ['Fail-open giữ mạng thông nhưng tạm thời không được bảo vệ; fail-closed an toàn hơn nhưng gây gián đoạn',
          'Fail-open luôn chặn mọi lưu lượng; fail-closed luôn cho mọi lưu lượng đi qua tự do',
          'Hai chế độ chỉ khác nhau ở độ sáng đèn trạng thái trên thiết bị khi bị lỗi phần cứng',
          'Fail-open chỉ áp dụng cho IDS; fail-closed chỉ áp dụng cho firewall thông thường'],
         0,
         {'ok': 'Fail-open: khi cảm biến hỏng, lưu lượng vẫn được chuyển tiếp (ưu tiên sẵn sàng) nên mạng tạm thời không có IPS bảo vệ. Fail-closed: lưu lượng bị chặn (ưu tiên an toàn) nên có thể gây đứt dịch vụ. Chọn theo mức quan trọng của dịch vụ và rủi ro, thường dùng bypass/HA.',
          'B': 'Đảo nghĩa: fail-open thực ra cho lưu lượng đi qua khi thiết bị hỏng, còn fail-closed mới là chế độ chặn lại.',
          'C': 'Hai chế độ khác nhau về hành vi lưu lượng khi hỏng, không phải về đèn trạng thái.',
          'D': 'Khái niệm áp dụng cho mọi thiết bị inline như IPS và firewall; IDS ở chế độ passive không nằm trên đường đi nên không có vấn đề này.'}),
        ('M4 · Viết luật · Vận dụng',
         'Cần viết luật Suricata cảnh báo khi client gửi request HTTP chứa chuỗi `/etc/passwd` tới server nội bộ trong kết nối đã thiết lập. Luật nào hợp lý?',
         ['`alert http any any -> $HOME_NET any (msg:"LFI etc passwd"; flow:to_server,established; http.uri; content:"/etc/passwd"; sid:1000010; rev:1;)`',
          '`alert http $HOME_NET any -> any any (msg:"LFI etc passwd"; flow:to_client,established; http.uri; content:"/etc/passwd"; sid:1000010; rev:1;)`',
          '`pass tcp any any -> $HOME_NET 80 (msg:"LFI etc passwd"; content:"/etc/passwd"; sid:1000010; rev:1;)`',
          '`alert udp any any -> $HOME_NET 53 (msg:"LFI etc passwd"; flow:to_server; content:"/etc/passwd"; sid:1000010;)`'],
         0,
         {'ok': 'Luật đúng hướng client tới $HOME_NET, flow:to_server,established giới hạn ở chiều yêu cầu của phiên đã thiết lập, http.uri chỉ xét URI, content khớp chuỗi, có sid trong dải local (từ 1000000) và rev. Action alert để cảnh báo.',
          'B': 'Hướng và flow đảo (từ nội bộ ra, to_client) nên chỉ khớp phản hồi, không khớp request tới server nội bộ.',
          'C': 'Action pass nghĩa là bỏ qua gói, không cảnh báo; luật này còn không có flow nên không giới hạn ở kết nối đã thiết lập.',
          'D': 'Giao thức UDP cổng 53 là DNS, không phải HTTP; nên không khớp lưu lượng web cần phát hiện.'}),
        ('M4 · Cảnh báo và tinh chỉnh · Phân tích',
         'Log: `[1:2013028:5] ET POLICY curl User-Agent Outbound ... 10.1.0.15 -> 192.0.2.80:80` xuất hiện hàng nghìn lần/ngày từ một máy giám sát nội bộ đã biết, trong khi cảnh báo SQLi tới web server DMZ chỉ vài lần. Cách xử lý đúng?',
         ['Dùng suppress hoặc threshold cho đúng nguồn lành tính và giữ nguyên luật cho nguồn khác',
          'Tắt vĩnh viễn toàn bộ luật ET POLICY trên mọi cảm biến để giảm lượng cảnh báo xuống',
          'Tắt luôn cả cảnh báo SQLi vì số lượng ít nên không đáng để lưu giữ trong hệ thống',
          'Chuyển cảm biến sang chế độ fail-open để các cảnh báo không còn xuất hiện trong log'],
         0,
         {'ok': 'Cảnh báo lặp từ một nguồn đã biết lành tính là false positive. Dùng suppress (bỏ qua theo nguồn/đích) hoặc threshold (giới hạn tần suất) loại bỏ nhiễu mà vẫn bắt được hoạt động tương tự từ nguồn lạ; cảnh báo SQLi ít nhưng quan trọng phải giữ.',
          'B': 'Tắt cả nhóm luật làm mất khả năng phát hiện vi phạm chính sách thật ở các nơi khác; nên chỉnh theo phạm vi hẹp.',
          'C': 'Tần suất thấp không có nghĩa là không quan trọng; cảnh báo SQLi tới DMZ là tín hiệu giá trị cao cần giữ và điều tra.',
          'D': 'Fail-open là hành vi khi cảm biến lỗi, không liên quan tới số lượng cảnh báo; thay đổi này không giảm false positive mà còn làm giảm bảo vệ.'}),
    ]),
]


def build():
    return jd_lib.assemble(
        'vcsm4', 'Ôn M4', 'Ôn Module 4 – Network Security Infrastructure (Hạ tầng Bảo mật mạng)',
        'Phạm vi: triển khai Firewall không phụ thuộc hãng, cấu hình NAT và policy, thiết lập VPN IPsec Site-to-Site '
        'và hệ thống phát hiện/ngăn chặn xâm nhập IDS/IPS để bảo vệ vùng biên, mã hoá kết nối và giám sát cảnh báo.',
        PARTS, theory=THEORY,
        intro_head='Bối cảnh: **Ôn theo khoá học – Module 4**. ')
