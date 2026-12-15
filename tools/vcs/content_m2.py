#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Ôn Module 2 – Linux For Security (Quản trị & Bảo mật hệ thống Linux).
Nguồn: man pages (sshd_config(5), nft(8), systemd.exec(5), sudoers(5), crontab(5), chmod(1), auditctl(8)),
CIS Benchmarks (Ubuntu/RHEL), Red Hat Enterprise Linux Security Hardening guide, Ubuntu Server documentation."""
import jd_lib

GLOSSARY_EXTRA = [
    (('suid',), 'SUID', 'Bit đặc biệt trên tệp thực thi: chạy với quyền của CHỦ tệp thay vì quyền người gọi (ví dụ `passwd` chạy với quyền root để ghi `/etc/shadow`).'),
    (('sticky bit',), 'Sticky bit', 'Bit trên thư mục: chỉ chủ tệp (hoặc chủ thư mục, root) mới được xoá/đổi tên tệp bên trong, dùng cho `/tmp`.'),
    (('umask',), 'umask', 'Mặt nạ quyền mặc định: các bit trong umask bị BỎ khỏi quyền tệp/thư mục mới tạo (umask 027 cho tệp 640, thư mục 750).'),
    (('visudo',), 'visudo', 'Trình soạn thảo an toàn cho sudoers: khoá tệp và kiểm tra cú pháp trước khi lưu, tránh làm hỏng sudo.'),
    (('pam_faillock',), 'pam_faillock', 'Module PAM đếm lần đăng nhập sai và khoá tài khoản tạm thời sau ngưỡng, chống dò mật khẩu.'),
    (('systemd',), 'systemd', 'Trình khởi tạo và quản lý dịch vụ của Linux hiện đại; điều khiển bằng `systemctl`, ghi log vào journal.'),
    (('journalctl',), 'journalctl', 'Công cụ đọc nhật ký nhị phân của systemd (journal), lọc theo dịch vụ, thời gian, mức ưu tiên.'),
    (('nftables',), 'nftables', 'Bộ lọc gói thế hệ mới của nhân Linux, thay thế iptables; cấu hình bằng lệnh `nft` với table/chain/rule/set.'),
    (('conntrack',), 'conntrack', 'Bảng theo dõi trạng thái kết nối của netfilter; cho phép luật stateful như ESTABLISHED, RELATED.'),
    (('firewalld',), 'firewalld', 'Dịch vụ quản lý firewall động trên họ RHEL, gán giao diện vào zone, cấu hình bằng `firewall-cmd`.'),
    (('auditd',), 'auditd', 'Daemon kiểm toán của nhân Linux, ghi sự kiện theo luật (`auditctl -w`) để điều tra sau sự cố.'),
    (('logrotate',), 'logrotate', 'Công cụ xoay vòng log: nén, giữ số bản nhất định và xoá log cũ để đĩa không đầy.'),
    (('fail2ban',), 'fail2ban', 'Dịch vụ đọc log, thấy IP đăng nhập sai nhiều lần thì tự thêm luật firewall chặn tạm thời.'),
    (('authorized_keys',), 'authorized_keys', 'Tệp trong `~/.ssh` liệt kê các khoá công khai được phép đăng nhập vào tài khoản đó.'),
    (('chattr',), 'chattr', 'Đặt thuộc tính tệp ở mức hệ thống tệp; `+i` làm tệp bất biến, kể cả root cũng không sửa/xoá được cho tới khi gỡ cờ.'),
    (('cron',), 'cron', 'Bộ lập lịch chạy lệnh định kỳ theo 5 trường thời gian (phút giờ ngày tháng thứ).'),
    (('sysctl',), 'sysctl', 'Công cụ đọc/ghi tham số nhân lúc chạy (`net.ipv4.*`, `kernel.*`); lưu bền trong `/etc/sysctl.d/`.'),
    (('pipefail',), 'pipefail', 'Tuỳ chọn bash: một đường ống trả về mã lỗi của lệnh lỗi đầu tiên chứ không chỉ lệnh cuối.'),
]

THEORY = r'''::note 🔑 Giải nghĩa nhanh (đọc 30 giây, không hàn lâm)
- **Quyền rwx** = ba chìa khoá (đọc, ghi, chạy) phát cho ba nhóm người: chủ, nhóm, người khác.
- **SUID** = "thẻ mượn quyền": chạy chương trình nhưng mang danh chủ tệp (thường là root) → rất nguy hiểm nếu gắn nhầm.
- **sudo** = "giấy uỷ quyền có chữ ký": người thường được làm một việc cụ thể với quyền root, và có ghi lại.
- **systemd unit** = "bản mô tả công việc" của một dịch vụ: chạy gì, bằng ai, sau cái gì, được phép đụng đến đâu.
- **SSH key** = ổ khoá và chìa: khoá công khai để trên máy chủ, khoá riêng giữ ở máy bạn.
- **Firewall** = bảo vệ cổng toà nhà: đọc danh sách luật từ trên xuống, khớp luật nào làm theo luật đó.
- **auditd** = camera giám sát của nhân: ghi ai đụng vào tệp/lệnh nhạy cảm.
- **Hardening** = siết ốc: tắt thứ không cần, giảm quyền, vá lỗi, theo tiêu chuẩn như CIS.
::

### Mục 1 – Linux CLI & hệ thống tệp

**FHS (Filesystem Hierarchy Standard)** quy định thư mục nào chứa gì. Khi rà soát bảo mật cần biết "nhìn ở đâu".

| Đường dẫn | Chứa gì | Vì sao quan trọng với bảo mật |
|---|---|---|
| `/etc` | Cấu hình hệ thống | Tệp `passwd`, `shadow`, `sudoers`, `ssh/sshd_config` |
| `/var/log` | Nhật ký | Bằng chứng đăng nhập, lỗi, tấn công |
| `/proc` | Hệ tệp ảo về tiến trình/nhân | Xem `/proc/PID/exe`, `cmdline`, `net/tcp` |
| `/tmp`, `/dev/shm` | Tạm, ai cũng ghi | Nơi kẻ tấn công thả mã độc |
| `/usr/bin`, `/usr/sbin` | Chương trình | Bị thay thế = rootkit mức người dùng |
| `/home`, `/root` | Dữ liệu người dùng | `.ssh`, `.bash_history`, crontab cá nhân |

**Pipe và redirect**: `cmd1 | cmd2` nối đầu ra thành đầu vào; `>` ghi đè, `>>` nối thêm, `2>` chuyển stderr, `2>&1` gộp stderr vào stdout, `&>/dev/null` bỏ hết.

**Tìm kiếm**: `find` duyệt cây thư mục theo điều kiện, `grep` lọc dòng theo mẫu, `xargs` biến danh sách thành đối số lệnh khác. Khi tên tệp có khoảng trắng phải dùng `-print0` với `xargs -0` (hoặc `-exec ... {} +`).

```term
title: srv01 — tìm tệp đáng ngờ và xử lý tiến trình lạ
prompt: admin@srv01:~$
> find /tmp /dev/shm /var/tmp -type f -perm -u+x -mtime -2 2>/dev/null
/tmp/.x/kworker
/dev/shm/.up.sh
!! Tệp **thực thi** trong thư mục ai cũng ghi, sửa trong 2 ngày gần đây, tên giả như tiến trình nhân (`kworker`) hoặc ẩn (bắt đầu bằng dấu chấm) → rất đáng ngờ.
> ps -eo pid,user,%cpu,cmd --sort=-%cpu | head -3
    PID USER     %CPU CMD
   2214 www-data 96.3 /tmp/.x/kworker -c cfg.json
~   988 root      0.1 /usr/sbin/sshd -D
!! Tiến trình chạy từ `/tmp`, dưới `www-data`, ngốn CPU: dấu hiệu miner hoặc webshell. Tiến trình nhân thật không có đường dẫn thế này.
> ls -l /proc/2214/exe
lrwxrwxrwx 1 www-data www-data 0 Dec 16 09:12 /proc/2214/exe -> /tmp/.x/kworker
> sudo kill -STOP 2214 && sha256sum /tmp/.x/kworker
9f2c0b5e1d7a44c8a3b6f0e1d2c3b4a5968778695a4b3c2d1e0f9a8b7c6d5e4f  /tmp/.x/kworker
!! Dừng (STOP) trước để giữ nguyên bằng chứng, tính hash để tra cứu, sau đó mới `kill -9` và cô lập máy.
= Rút ra: tìm tệp lạ (find) → đối chiếu tiến trình (ps, /proc) → giữ bằng chứng (hash) → mới xoá.
```

**Quản lý tiến trình**: `ps aux`, `top`/`htop`; `kill PID` gửi SIGTERM (15, cho phép dọn dẹp), `kill -9` gửi SIGKILL (không bắt được), `kill -STOP/-CONT` tạm dừng/tiếp tục; `nice -n 10 cmd` và `renice` đổi độ ưu tiên (số nice càng lớn càng "nhường").

**Gói phần mềm**: Debian/Ubuntu dùng `apt` (`apt update`, `apt upgrade`, `apt list --upgradable`, `dpkg -V`/`debsums` kiểm tra tệp bị sửa); họ RHEL dùng `dnf` (`dnf check-update`, `dnf updateinfo list security`, `rpm -V pkg` so với CSDL gói).

### Mục 2 – Người dùng, nhóm & phân quyền

| Tệp | Nội dung | Ghi chú |
|---|---|---|
| `/etc/passwd` | tên:x:UID:GID:mô tả:home:shell | Ai cũng đọc được; `x` nghĩa là mật khẩu ở shadow |
| `/etc/shadow` | tên:hash:ngày đổi:min:max:cảnh báo:... | Chỉ root đọc; `!` hoặc `*` = không đăng nhập bằng mật khẩu |
| `/etc/group` | tên nhóm:x:GID:thành viên | `usermod -aG` thêm nhóm phụ |

UID 0 = root. **Hai tài khoản cùng UID 0** là dấu hiệu backdoor kinh điển.

**chmod số ↔ ký hiệu**: r=4, w=2, x=1, cộng lại cho từng nhóm (chủ, nhóm, khác).

| Số | Ký hiệu | Dùng cho |
|---|---|---|
| `600` | `rw-------` | Khoá riêng SSH, tệp bí mật |
| `640` | `rw-r-----` | Tệp cấu hình đọc bởi nhóm dịch vụ |
| `644` | `rw-r--r--` | Tệp thường công khai |
| `700` | `rwx------` | Thư mục `~/.ssh`, thư mục riêng |
| `750` | `rwxr-x---` | Thư mục chia cho nhóm |
| `755` | `rwxr-xr-x` | Chương trình, thư mục công khai |
| `4755` | `rwsr-xr-x` | SUID (chữ `s` thay chỗ `x` của chủ) |
| `2755` | `rwxr-sr-x` | SGID |
| `1777` | `rwxrwxrwt` | Sticky bit như `/tmp` |

Ký hiệu: `chmod u+x,g-w,o-rwx file`, `chmod a=r file`, `chmod u-s file` (gỡ SUID). `chown user:group file`, `chown -R`.

**umask**: quyền mặc định = quyền gốc trừ các bit trong umask. Tệp gốc 666, thư mục gốc 777. umask 022 → tệp 644, thư mục 755; umask 027 → tệp 640, thư mục 750; umask 077 → tệp 600, thư mục 700.

**Bit đặc biệt**: SUID (4) chạy với quyền chủ tệp; SGID (2) chạy với quyền nhóm, trên thư mục thì tệp mới kế thừa nhóm của thư mục; sticky (1) trên thư mục chỉ chủ tệp được xoá.

**ACL**: cấp quyền chi tiết cho người/nhóm cụ thể mà không đổi chủ/nhóm: `setfacl -m u:alice:r-- report.txt`, `getfacl report.txt`; dấu `+` ở cuối `ls -l` báo có ACL. **chattr +i** làm tệp bất biến (kiểm tra bằng `lsattr`), `+a` chỉ cho nối thêm (hợp với log).

```term
title: srv01 — rà soát SUID / world-writable và sửa quyền
prompt: root@srv01:~#
> find / -xdev -perm -4000 -type f 2>/dev/null
/usr/bin/passwd
/usr/bin/sudo
/usr/bin/mount
~/usr/local/bin/backup-helper
!! `passwd`, `sudo`, `mount` là SUID hợp lệ của hệ điều hành. `/usr/local/bin/backup-helper` là bản cài tay, SUID → cần xem xét ngay.
> ls -l /usr/local/bin/backup-helper
-rwsr-xr-x 1 root root 18432 Nov 30 17:02 /usr/local/bin/backup-helper
> chmod u-s /usr/local/bin/backup-helper
> ls -l /usr/local/bin/backup-helper
-rwxr-xr-x 1 root root 18432 Nov 30 17:02 /usr/local/bin/backup-helper
!! Chữ `s` đã trở lại thành `x`: không còn chạy với quyền root.
> find / -xdev -type f -perm -0002 2>/dev/null | head -3
~/etc/cron.d/cleanup
/var/www/html/upload.php
!! Tệp **ai cũng ghi được**. `/etc/cron.d/cleanup` do root chạy mà ai cũng sửa được = leo thang đặc quyền dễ dàng.
> chmod o-w /etc/cron.d/cleanup && lsattr /etc/cron.d/cleanup
--------------e------- /etc/cron.d/cleanup
= Rút ra: find -perm -4000 / -0002 → xác minh nguồn gốc → gỡ bit hoặc quyền thừa → ghi lại thay đổi.
```

### Mục 3 – sudo & xác thực

`sudo` cho phép người dùng chạy lệnh với quyền khác theo `/etc/sudoers` và `/etc/sudoers.d/*`. **Luôn sửa bằng `visudo`** (hoặc `visudo -f`, kiểm tra `visudo -c`) vì lỗi cú pháp có thể khoá mất sudo.

```
Cmnd_Alias WEBOPS = /usr/bin/systemctl restart nginx, /usr/bin/systemctl reload nginx
%webadmin ALL=(root) WEBOPS
deploy ALL=(ALL) NOPASSWD: /usr/local/bin/deploy.sh
```

- **Cmnd_Alias** gom lệnh; luôn dùng đường dẫn tuyệt đối và nguyên tắc đặc quyền tối thiểu.
- **NOPASSWD** không hỏi mật khẩu: chỉ dùng cho lệnh cố định, tránh `NOPASSWD: ALL`.
- **Rủi ro leo thang**: cho `sudo vi`, `less`, `find`, `awk`, `man`, `nano`, `tar`... có thể thoát ra shell root (ví dụ trong vi gõ `:!sh`; `sudo find . -exec /bin/sh \;`). Dùng `sudoedit` thay vì `sudo vi`, hoặc hạn chế bằng `NOEXEC`. Danh mục kỹ thuật này có trong GTFOBins.
- Tham số: `sudo -l` liệt kê quyền; log ở `/var/log/auth.log` (Debian) hoặc `/var/log/secure` (RHEL).

**PAM** (Pluggable Authentication Modules) xếp các module theo thứ tự trong `/etc/pam.d/`. Bốn loại: `auth`, `account`, `password`, `session`. Cờ điều khiển: `required`, `requisite`, `sufficient`, `optional`.

| Module | Việc làm | Ví dụ |
|---|---|---|
| `pam_faillock` | Khoá tạm sau N lần sai | `deny=5 unlock_time=900` trong `/etc/security/faillock.conf` |
| `pam_pwquality` | Kiểm tra độ mạnh mật khẩu mới | `minlen=14`, `minclass=3`, `retry=3` |
| `pam_unix` | Xác thực qua passwd/shadow | Mặc định |
| `pam_wheel` | Chỉ nhóm wheel được `su` | Hạn chế `su` |

**chage** xem/đặt tuổi mật khẩu: `chage -l user`, `chage -M 90 -m 1 -W 7 user` (tối đa 90 ngày, tối thiểu 1, cảnh báo 7), `chage -E 0 user` hết hạn tài khoản ngay. Xem trạng thái khoá: `passwd -S user`, `faillock --user user`.

### Mục 4 – systemd & dịch vụ

**Unit** là tệp mô tả: `.service` (dịch vụ), `.timer` (hẹn giờ), `.socket`, `.target`. Vị trí: `/usr/lib/systemd/system/` (gói cài), `/etc/systemd/system/` (quản trị viên, ưu tiên cao hơn), `~/.config/systemd/user/` (người dùng).

| Lệnh | Tác dụng |
|---|---|
| `systemctl start/stop svc` | Chạy/dừng NGAY, không đổi trạng thái khi khởi động |
| `systemctl enable svc` | Tự chạy khi boot, không chạy ngay (trừ khi `--now`) |
| `systemctl disable svc` | Bỏ tự chạy khi boot |
| `systemctl mask svc` | Liên kết tới `/dev/null`: KHÔNG ai khởi động được, kể cả phụ thuộc |
| `systemctl daemon-reload` | Nạp lại tệp unit sau khi sửa |
| `systemctl status`, `is-enabled`, `list-unit-files` | Xem trạng thái |

**journalctl**: `-u ssh` theo dịch vụ, `--since "1 hour ago"`/`--until`, `-p err` theo mức ưu tiên (0 emerg … 7 debug), `-f` theo dõi trực tiếp, `-b` theo lần boot, `-k` log nhân, `_UID=1001` lọc theo trường.

**Hardening unit** (xem `systemd.exec(5)`): `User=`/`DynamicUser=` chạy không phải root; `NoNewPrivileges=true` cấm tiến trình lấy thêm quyền (SUID vô hiệu); `ProtectSystem=strict` (hoặc `full`) gắn `/usr`, `/boot`, `/etc` chỉ đọc; `ProtectHome=true`; `PrivateTmp=true` có `/tmp` riêng; `PrivateDevices=true`; `CapabilityBoundingSet=` giới hạn capability; `ReadWritePaths=` mở đúng thư mục cần ghi. Kiểm tra bằng `systemd-analyze security svc`.

**Timer thay cron**: `.timer` kích hoạt `.service` cùng tên, có `OnCalendar=`, `OnBootSec=`, `Persistent=true` (chạy bù khi máy tắt), log đi vào journal, xem bằng `systemctl list-timers`.

**Persistence** (kẻ tấn công cài chỗ đứng): unit lạ trong `/etc/systemd/system/`, timer lạ, `ExecStart` trỏ vào `/tmp`, `/dev/shm`, thư mục ẩn; ngoài systemd còn có cron, `~/.ssh/authorized_keys`, `~/.bashrc`, `/etc/rc.local`, `LD_PRELOAD` trong `/etc/ld.so.preload`.

```term
title: srv01 — truy vết dịch vụ lạ bằng systemctl và journalctl
prompt: root@srv01:~#
> systemctl list-unit-files --state=enabled --type=service | grep -v -E 'ssh|cron|rsyslog|systemd|network'
dbus-update.service       enabled
~sys-helper.service        enabled
!! `sys-helper.service` không thuộc bộ dịch vụ quen thuộc, tên "nghe giống hệ thống" để ngụy trang.
> systemctl cat sys-helper.service
# /etc/systemd/system/sys-helper.service
[Service]
~ExecStart=/dev/shm/.up.sh
Restart=always
User=root
!! Unit nằm ở `/etc/systemd/system` (do quản trị tạo, không phải gói cài), chạy script ẩn trong `/dev/shm` bằng root, tự khởi động lại: đúng mô típ persistence.
> journalctl -u sys-helper.service --since "2026-12-10" -p warning --no-pager | tail -2
Dec 14 02:11:09 srv01 .up.sh[1840]: connect to 203.0.113.50:4444 failed
Dec 14 02:11:39 srv01 .up.sh[1840]: connect to 203.0.113.50:4444 failed
!! Log cho thấy dịch vụ cố nối ra ngoài (203.0.113.50) mỗi 30 giây: nghi reverse shell/beacon.
> systemctl disable --now sys-helper.service && systemctl mask sys-helper.service
Removed "/etc/systemd/system/multi-user.target.wants/sys-helper.service".
Created symlink /etc/systemd/system/sys-helper.service → /dev/null.
= Rút ra: liệt kê unit đã enable → đọc nội dung → xem log → vô hiệu hoá (giữ bằng chứng trước khi xoá tệp).
```

### Mục 5 – SSH Hardening

Cấu hình máy chủ: `/etc/ssh/sshd_config` (và `/etc/ssh/sshd_config.d/*.conf`). Tuỳ chọn trọng yếu (xem `sshd_config(5)`):

| Tuỳ chọn | Giá trị an toàn | Ý nghĩa |
|---|---|---|
| `PermitRootLogin` | `no` (hoặc `prohibit-password`) | Cấm đăng nhập root trực tiếp |
| `PasswordAuthentication` | `no` | Chỉ cho khoá công khai |
| `PubkeyAuthentication` | `yes` | Bật xác thực bằng khoá |
| `AllowUsers` / `AllowGroups` | danh sách cụ thể | Chỉ người trong danh sách được vào |
| `MaxAuthTries` | `3`–`4` | Số lần thử xác thực mỗi kết nối |
| `LoginGraceTime` | `30` | Thời gian chờ đăng nhập |
| `X11Forwarding` | `no` | Giảm bề mặt tấn công |
| `AllowAgentForwarding`, `AllowTcpForwarding` | `no` nếu không cần | Chặn chuyển tiếp |
| `ClientAliveInterval`/`ClientAliveCountMax` | ví dụ 300/2 | Ngắt phiên rảnh |

Khoá: `ssh-keygen -t ed25519 -C "admin@example.com"`, khoá riêng `~/.ssh/id_ed25519` (quyền 600), khoá công khai thêm vào `~/.ssh/authorized_keys` (`ssh-copy-id`). Thư mục `~/.ssh` quyền 700. **Luôn chạy `sshd -t` trước khi reload**, giữ nguyên một phiên SSH đang mở khi thử.

**Forwarding**: `-L` (local) mở cổng cục bộ trỏ vào mạng đích qua máy chủ; `-R` (remote) mở cổng trên máy chủ trỏ về phía bạn (có thể tạo lối vào ngược); `-D` SOCKS proxy; **agent forwarding** (`-A`) cho máy trung gian dùng khoá của bạn trong lúc kết nối, nên dùng `ProxyJump` (`-J`) thay thế.

**fail2ban**: `jail.local` với `[sshd] enabled=true maxretry=5 findtime=10m bantime=1h`, kiểm tra `fail2ban-client status sshd`. **MFA cho SSH**: `pam_google_authenticator` kết hợp `KbdInteractiveAuthentication yes` và `AuthenticationMethods publickey,keyboard-interactive`.

```term
title: srv01 — siết sshd_config an toàn
prompt: root@srv01:~#
> grep -E '^(PermitRootLogin|PasswordAuthentication|MaxAuthTries|AllowUsers)' /etc/ssh/sshd_config
PermitRootLogin yes
PasswordAuthentication yes
!! Hai thiết lập yếu: cho root đăng nhập trực tiếp và cho mật khẩu → mục tiêu brute-force.
> sed -i -E 's/^PermitRootLogin.*/PermitRootLogin no/; s/^PasswordAuthentication.*/PasswordAuthentication no/' /etc/ssh/sshd_config
> echo 'AllowGroups sshusers' >> /etc/ssh/sshd_config
> echo 'MaxAuthTries 3' >> /etc/ssh/sshd_config
> sshd -t
!! Không in gì = cú pháp hợp lệ. Nếu có lỗi sẽ in dòng và số dòng sai. **Không reload khi `sshd -t` báo lỗi.**
> sshd -T | grep -E 'permitrootlogin|passwordauthentication|maxauthtries'
permitrootlogin no
passwordauthentication no
maxauthtries 3
!! `sshd -T` in cấu hình HIỆU LỰC sau khi gộp mọi tệp include, chữ thường.
> systemctl reload ssh
= Rút ra: sửa → `sshd -t` → `sshd -T` kiểm → reload, đồng thời giữ sẵn một phiên SSH cũ để cứu nếu sai.
```

### Mục 6 – Linux Firewall

**netfilter** là khung lọc gói trong nhân; `iptables`, `nftables` là công cụ cấu hình; `ufw` và `firewalld` là lớp quản lý tiện lợi phía trên.

| Tiêu chí | iptables | nftables | ufw | firewalld |
|---|---|---|---|---|
| Vai trò | Công cụ cổ điển (table/chain cố định) | Thế hệ mới, thay iptables | Giao diện đơn giản (Ubuntu) | Giao diện theo zone (RHEL) |
| Lệnh | `iptables -A/-I` | `nft add rule` | `ufw allow 22/tcp` | `firewall-cmd --add-service=ssh` |
| Cấu trúc | table filter/nat/mangle, chain INPUT/FORWARD/OUTPUT | tự tạo table/chain/set, hỗ trợ IPv4+IPv6 (`inet`) | luật đơn giản | zone gán cho giao diện |
| Lưu bền | `iptables-save`, gói persistent | `/etc/nftables.conf` | tự lưu | `--permanent` + `--reload` |
| Xem | `iptables -L -n -v` | `nft list ruleset` | `ufw status verbose` | `firewall-cmd --list-all` |

**Quy tắc vàng**: luật đọc **từ trên xuống, khớp đầu tiên thắng** (với ACCEPT/DROP). `-A` nối cuối chain, `-I` chèn đầu (hoặc vị trí). Đặt `policy DROP` cho INPUT nhưng **phải cho phép SSH và ESTABLISHED,RELATED trước**, kẻo tự khoá mình. Luật stateful: `-m conntrack --ctstate ESTABLISHED,RELATED -j ACCEPT`. **DROP** bỏ im lặng (kẻ quét thấy timeout), **REJECT** trả lời từ chối (lộ cổng tồn tại).

**firewalld zone**: `public` (mặc định, ít tin cậy), `internal`, `trusted`, `drop`, `dmz`... Luật tạm chỉ ở runtime; thêm `--permanent` mới lưu.

```term
title: srv01 — nftables: cho phép SSH/HTTP rồi DROP phần còn lại
prompt: root@srv01:~#
> nft add table inet filter
> nft add chain inet filter input '{ type filter hook input priority 0; policy accept; }'
> nft add rule inet filter input ct state established,related accept
> nft add rule inet filter input iif lo accept
> nft add rule inet filter input tcp dport { 22, 80, 443 } accept
> nft chain inet filter input '{ policy drop; }'
!! Chỉ chuyển policy sang `drop` SAU KHI đã có luật cho SSH và established, nếu không phiên SSH hiện tại sẽ đứt.
> nft list ruleset
table inet filter {
	chain input {
		type filter hook input priority filter; policy drop;
		ct state established,related accept
		iif "lo" accept
~		tcp dport { 22, 80, 443 } accept
	}
}
!! Policy mặc định `drop`, các luật `accept` đứng trước. Dùng set `{ 22, 80, 443 }` gọn hơn ba luật riêng.
> nft list ruleset > /etc/nftables.conf && systemctl enable --now nftables
= Rút ra: cho phép luồng cần thiết trước, đặt policy drop sau, lưu ruleset để còn sau khi khởi động lại.
```

### Mục 7 – Phân tích log & kiểm toán

| Mục đích | Debian/Ubuntu | RHEL/Rocky/Alma |
|---|---|---|
| Đăng nhập, sudo, SSH | `/var/log/auth.log` | `/var/log/secure` |
| Log chung | `/var/log/syslog` | `/var/log/messages` |
| Đăng nhập thành công | `last` đọc `/var/log/wtmp` | giống nhau |
| Đăng nhập thất bại | `lastb` đọc `/var/log/btmp` | giống nhau |
| Đang đăng nhập | `who`, `w` | giống nhau |

**auditd**: ghi sự kiện theo luật. `auditctl -w /etc/passwd -p wa -k identity` theo dõi ghi (w) và đổi thuộc tính (a) của tệp, gắn khoá `identity`; `auditctl -a always,exit -F arch=b64 -S execve -k exec` theo dõi lệnh chạy; tìm lại bằng `ausearch -k identity -i`, báo cáo `aureport`. Luật bền đặt trong `/etc/audit/rules.d/*.rules` rồi `augenrules --load`.

**logrotate** (`/etc/logrotate.conf`, `/etc/logrotate.d/`): `weekly`, `rotate 4`, `compress`, `missingok`, `notifempty`. Giữ đủ lâu theo chính sách lưu trữ và nên đẩy log về máy chủ log tập trung để kẻ tấn công không xoá được.

**Săn dấu hiệu bằng grep/awk/sort/uniq**:
- Brute-force SSH: `grep 'Failed password' /var/log/auth.log | awk '{print $(NF-3)}' | sort | uniq -c | sort -rn | head`
- Đăng nhập thành công sau chuỗi thất bại: tìm `Accepted` cùng IP với `Failed`.
- Tài khoản mới: `grep -E 'useradd|new user' /var/log/auth.log`; leo thang: `grep 'sudo:' ... | grep COMMAND`.

```term
title: srv01 — truy vết đăng nhập bất thường
prompt: root@srv01:~#
> grep 'Failed password' /var/log/auth.log | awk '{print $(NF-3)}' | sort | uniq -c | sort -rn | head -3
    842 198.51.100.77
     12 192.0.2.15
      3 10.0.0.8
!! IP `198.51.100.77` thử 842 lần: brute-force. Còn `10.0.0.8` 3 lần là gõ nhầm bình thường.
> grep 'Accepted' /var/log/auth.log | grep 198.51.100.77
~Dec 15 23:41:07 srv01 sshd[5120]: Accepted password for deploy from 198.51.100.77 port 50412 ssh2
!! Cùng IP đó đã **đăng nhập thành công** tài khoản `deploy` bằng mật khẩu → coi như tài khoản bị xâm phạm.
> ausearch -k identity -i -ts today | grep -E 'type=SYSCALL|name=' | head -2
type=PATH msg=audit(12/15/2026 23:43:12.101:771) : item=0 name=/etc/passwd inode=131078 ...
type=SYSCALL msg=audit(12/15/2026 23:43:12.101:771) : arch=x86_64 syscall=openat success=yes exe=/usr/sbin/useradd auid=deploy uid=root
!! `auid=deploy` là tài khoản đăng nhập ban đầu (không đổi khi sudo), `exe=useradd`: tài khoản `deploy` đã tạo user mới sau khi vào.
> last -n 3 -a
deploy   pts/0  Tue Dec 15 23:41   still logged in   198.51.100.77
= Rút ra: đếm thất bại → tìm thành công cùng IP → đối chiếu auditd (ai tạo user) → khoá tài khoản, đổi thông tin xác thực, cô lập.
```

### Mục 8 – Shell Script, tự động hoá & CIS

**Bash cơ bản**: biến `name="x"`, `$name`, `"${name}"`; điều kiện `if [[ -f "$f" ]]; then ... fi`; vòng lặp `for u in $(cut -d: -f1 /etc/passwd); do ...; done`, `while read -r line`; mã thoát `$?` (0 = thành công, khác 0 = lỗi), `exit 1`. Đầu script nên có `set -euo pipefail`: `-e` dừng khi lệnh lỗi, `-u` lỗi khi dùng biến chưa đặt, `pipefail` bắt lỗi trong đường ống.

**cron** (`crontab(5)`): 5 trường `phút giờ ngày-trong-tháng tháng thứ`, ví dụ `30 2 * * 1-5 /usr/local/bin/backup.sh` = 02:30 từ thứ Hai đến thứ Sáu. `crontab -e` sửa của mình, `crontab -l` liệt kê, `crontab -u user -l` (root). Tệp hệ thống `/etc/crontab` và `/etc/cron.d/*` có **thêm trường người dùng** thứ 6. Chống người lạ dùng cron: `/etc/cron.allow`, `/etc/cron.deny`. Môi trường cron có `PATH` ngắn, nên dùng đường dẫn tuyệt đối.

**Rủi ro bảo mật script**:
| Lỗi | Hậu quả | Cách khắc phục |
|---|---|---|
| Không bọc biến trong dấu nháy kép | Tách từ, globbing, tiêm lệnh | `"$var"` |
| `PATH` không kiểm soát | Chạy nhầm lệnh giả | Đường dẫn tuyệt đối, đặt `PATH` |
| Tệp tạm đoán được (`/tmp/x.$$`) | Tấn công symlink/race | `mktemp` |
| Script cron chạy root nhưng ai cũng ghi | Leo thang đặc quyền | Chủ root, quyền 700/750 |
| Mật khẩu viết trong script | Lộ khi đọc script/lịch sử | Biến môi trường hạn chế, vault, quyền 600 |

**CIS Benchmark** là bộ hướng dẫn cấu hình an toàn theo mức (Level 1 thực dụng, Level 2 chặt hơn). Ví dụ điểm kiểm: tắt dịch vụ thừa (telnet, rsh, cups nếu không cần), tắt chuyển tiếp IP, bật cập nhật bảo mật tự động, quyền các tệp trong `/etc`.

| sysctl | Giá trị | Tác dụng |
|---|---|---|
| `net.ipv4.ip_forward` | `0` | Không làm router nếu không cần |
| `net.ipv4.conf.all.accept_redirects` | `0` | Không nghe ICMP redirect giả |
| `net.ipv4.conf.all.send_redirects` | `0` | Không gửi redirect |
| `net.ipv4.conf.all.rp_filter` | `1` | Lọc địa chỉ nguồn giả |
| `net.ipv4.tcp_syncookies` | `1` | Giảm SYN flood |
| `net.ipv4.icmp_echo_ignore_broadcasts` | `1` | Chống smurf |

Đặt bền vào `/etc/sysctl.d/99-hardening.conf` rồi `sysctl --system`.

```term
title: srv01 — script kiểm tra cấu hình + cron
prompt: admin@srv01:~$
> cat /usr/local/bin/audit-ssh.sh
#!/usr/bin/env bash
set -euo pipefail
cfg=/etc/ssh/sshd_config
for key in PermitRootLogin PasswordAuthentication; do
  val=$(sshd -T | awk -v k="${key,,}" '$1==k{print $2}')
  [[ "$val" == "no" ]] && echo "OK   $key" || echo "FAIL $key=$val"
done
!! `set -euo pipefail` ở đầu; biến được bọc `"..."`; `sshd -T` lấy cấu hình hiệu lực thay vì grep thô.
> chmod 750 /usr/local/bin/audit-ssh.sh && sudo /usr/local/bin/audit-ssh.sh
OK   PermitRootLogin
~FAIL PasswordAuthentication=yes
!! Mục thứ hai chưa đạt chuẩn: cần đặt `PasswordAuthentication no`.
> echo '30 2 * * * root /usr/local/bin/audit-ssh.sh >> /var/log/audit-ssh.log 2>&1' | sudo tee /etc/cron.d/audit-ssh
> ls -l /etc/cron.d/audit-ssh
-rw-r--r-- 1 root root 88 Dec 16 10:00 /etc/cron.d/audit-ssh
!! Tệp trong `/etc/cron.d` có trường người dùng (`root`), chủ root và không ai khác ghi được: đúng.
= Rút ra: script an toàn (nháy kép, đường dẫn tuyệt đối, quyền chặt) + cron khoá quyền; đo lại đến khi mọi dòng OK.
```

### 🖥️ Xem giao diện & thực hành
- Ubuntu Server documentation: [documentation.ubuntu.com/server](https://documentation.ubuntu.com/server/) (SSH, ufw, auditd, bảo mật).
- Red Hat Enterprise Linux Security Hardening: [docs.redhat.com](https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/) (chọn phiên bản, mục Security hardening).
- CIS Benchmarks: [cisecurity.org/cis-benchmarks](https://www.cisecurity.org/cis-benchmarks) (Ubuntu Linux, RHEL).
- Man pages trực tuyến: [man7.org/linux/man-pages](https://man7.org/linux/man-pages/) (`sshd_config(5)`, `systemd.exec(5)`, `crontab(5)`).
- Thực hành an toàn: dựng máy ảo Ubuntu Server/Rocky Linux bằng VirtualBox hoặc multipass và thử từng lệnh trên máy lab.

> Nguồn: man pages (`sshd_config(5)`, `nft(8)`, `systemd.exec(5)`, `sudoers(5)`, `crontab(5)`, `auditctl(8)`), CIS Benchmarks Ubuntu/RHEL, Red Hat Security Hardening guide, Ubuntu Server documentation.
'''

PARTS = [
    ('Mục 1 – Linux CLI & hệ thống tệp', [
        ('M2 · FHS · Nhận biết',
         'Theo chuẩn **FHS**, thư mục nào chứa các tệp cấu hình toàn hệ thống như `sshd_config`, `passwd`, `sudoers`?',
         ['`/etc`, nơi đặt cấu hình hệ thống và dịch vụ',
          '`/var/log`, nơi đặt nhật ký của hệ thống và dịch vụ',
          '`/proc`, hệ tệp ảo phản ánh trạng thái tiến trình và nhân',
          '`/usr/bin`, nơi đặt các chương trình thực thi của người dùng'],
         0,
         {'ok': '`/etc` là nơi FHS dành cho cấu hình tĩnh của máy: `/etc/passwd`, `/etc/ssh/sshd_config`, `/etc/sudoers`. Khi rà soát bảo mật, đây là nơi đầu tiên cần xem quyền và nội dung.',
          'B': '`/var/log` chứa nhật ký (auth.log, syslog...), tức dữ liệu biến đổi do hệ thống ghi ra chứ không phải tệp cấu hình.',
          'C': '`/proc` là hệ tệp ảo do nhân tạo khi chạy, cho xem thông tin tiến trình (`/proc/PID/cmdline`) và nhân; không lưu cấu hình trên đĩa.',
          'D': '`/usr/bin` chứa tệp chương trình thực thi như `ls`, `find`, `ssh`; cấu hình của chúng nằm ở thư mục khác.'}),
        ('M2 · Pipe & redirect · Nhận biết',
         'Trong `cmd > out.txt 2>&1`, phần `2>&1` có tác dụng gì?',
         ['Chuyển luồng lỗi (stderr) về cùng nơi với luồng xuất chuẩn (stdout), nên cả hai vào `out.txt`',
          'Chuyển luồng xuất chuẩn (stdout) sang luồng lỗi để mọi thứ in ra màn hình cuối cùng',
          'Nối thêm kết quả vào cuối tệp `out.txt` thay vì ghi đè nội dung hiện có của tệp',
          'Nối đầu ra của lệnh vào đầu vào của lệnh kế tiếp như một đường ống giữa hai lệnh'],
         0,
         {'ok': 'Số 2 là stderr, số 1 là stdout; `2>&1` trỏ stderr vào đích hiện tại của stdout. Vì `> out.txt` đứng trước nên cả kết quả và lỗi đều vào tệp, hữu ích khi ghi log của script.',
          'B': 'Hướng đó ngược lại: `1>&2` mới đưa stdout sang stderr. Ở đây stderr được gộp vào stdout, không phải ngược lại.',
          'C': 'Thao tác nối thêm là toán tử `>>`, còn `>` ghi đè. `2>&1` không liên quan đến chế độ ghi đè hay nối thêm.',
          'D': 'Đó là việc của dấu `|` (pipe). `2>&1` chỉ chuyển hướng bộ mô tả tệp, không nối lệnh này với lệnh khác.'}),
        ('M2 · Tiến trình · Thông hiểu',
         'Khác biệt giữa `kill PID` (mặc định) và `kill -9 PID` là gì?',
         ['Mặc định gửi SIGTERM để tiến trình tự dọn dẹp rồi thoát; `-9` gửi SIGKILL, nhân kết thúc ngay và không thể bắt',
          'Mặc định gửi SIGKILL kết thúc ngay; `-9` gửi SIGTERM nhẹ nhàng hơn để cho phép dọn dẹp trước khi thoát',
          'Mặc định chỉ tạm dừng tiến trình bằng SIGSTOP; `-9` mới thực sự xoá tiến trình khỏi bảng tiến trình',
          'Hai lệnh giống nhau; `-9` chỉ khác ở chỗ ghi thêm một dòng cảnh báo vào nhật ký hệ thống'],
         0,
         {'ok': '`kill` không tham số gửi SIGTERM (15), tiến trình có thể bắt tín hiệu để đóng tệp, xoá khoá. SIGKILL (9) do nhân thực thi, không bắt/bỏ qua được nên có thể để lại tệp dở dang; dùng khi SIGTERM không hiệu quả.',
          'B': 'Nói ngược: SIGKILL mới là tín hiệu cưỡng bức (số 9), còn SIGTERM là yêu cầu kết thúc lịch sự.',
          'C': 'Tạm dừng là SIGSTOP (`kill -STOP`), tiếp tục là SIGCONT. Mặc định của `kill` là SIGTERM, không phải SIGSTOP.',
          'D': 'Hai lệnh khác hẳn về tín hiệu và hành vi; `-9` không hề ghi thêm cảnh báo nào, nó chỉ đổi tín hiệu gửi đi.'}),
        ('M2 · find/xargs · Thông hiểu',
         'Vì sao nên dùng `find ... -print0 | xargs -0 rm` thay cho `find ... | xargs rm` khi tên tệp có thể chứa khoảng trắng hoặc ký tự lạ?',
         ['Hai lệnh ngăn tên bằng ký tự NUL nên mọi tên tệp đều được truyền nguyên vẹn, không bị tách sai hay bị tiêm đối số',
          'Cặp `-print0` và `-0` giúp lệnh `rm` chạy nhanh hơn nhiều vì dùng nhiều tiến trình song song cùng lúc',
          'Cặp tuỳ chọn này tự xin quyền root cho `rm` khi tệp thuộc người dùng khác nên xoá được mọi tệp',
          'Cặp tuỳ chọn này chỉ cho `find` in tên tệp ẩn, vì mặc định `find` bỏ qua các tệp bắt đầu bằng dấu chấm'],
         0,
         {'ok': 'Mặc định `xargs` tách đối số theo khoảng trắng/xuống dòng, nên tên như `my file` bị tách thành hai tệp, thậm chí tên chứa `-` bị hiểu là tuỳ chọn. NUL là ký tự duy nhất không thể nằm trong tên tệp, nên `-print0` kết hợp `xargs -0` an toàn tuyệt đối.',
          'B': 'Tốc độ không phải mục đích; song song hoá là tuỳ chọn `-P` của `xargs`. Cặp NUL chỉ giải quyết việc phân tách tên đúng.',
          'C': 'Không tuỳ chọn nào tự nâng quyền; quyền xoá vẫn do người dùng chạy lệnh (hoặc `sudo`) quyết định.',
          'D': '`find` mặc định vẫn liệt kê tệp ẩn; vấn đề ở đây là cách phân tách tên, không phải việc ẩn hay hiện tệp.'}),
        ('M2 · Tìm tệp đáng ngờ · Vận dụng',
         'Cần tìm mọi **tệp thường** trong `/tmp` và `/var/tmp` có quyền thực thi, được sửa trong 3 ngày gần đây. Lệnh nào đúng?',
         ['`find /tmp /var/tmp -type f -perm -u+x -mtime -3`',
          '`find /tmp /var/tmp -type d -perm -u+x -mtime +3`',
          '`find /tmp /var/tmp -type f -perm 777 -mtime 3`',
          '`find /tmp /var/tmp -type l -perm -u+x -atime -3`'],
         0,
         {'ok': '`-type f` chọn tệp thường, `-perm -u+x` yêu cầu chủ có quyền chạy (dấu `-` nghĩa là "có ít nhất các bit này"), `-mtime -3` là sửa trong vòng dưới 3 ngày. Tệp thực thi trong thư mục tạm là dấu hiệu cần điều tra.',
          'B': '`-type d` chọn thư mục và `-mtime +3` chọn tệp CŨ hơn 3 ngày, ngược với yêu cầu tìm tệp mới sửa.',
          'C': '`-perm 777` chỉ khớp đúng quyền 777 chứ không phải mọi tệp thực thi, và `-mtime 3` khớp đúng ngày thứ ba, bỏ sót phần còn lại.',
          'D': '`-type l` chọn liên kết mềm, và `-atime` tính theo thời điểm truy cập chứ không phải thời điểm sửa nội dung.'}),
        ('M2 · Tiến trình đáng ngờ · Phân tích',
         'Kết quả sau cho thấy điều gì và nên làm gì trước tiên?\n\n```\n$ ps -eo pid,user,%cpu,cmd --sort=-%cpu | head -2\n  PID USER     %CPU CMD\n 2214 www-data 96.3 /tmp/.x/kworker -c cfg.json\n$ ls -l /proc/2214/exe\nlrwxrwxrwx 1 www-data www-data 0 Dec 16 09:12 /proc/2214/exe -> /tmp/.x/kworker\n```',
         ['Tiến trình giả danh tiến trình nhân, chạy từ `/tmp` và ngốn CPU; nên giữ bằng chứng (hash) rồi mới kết thúc và cô lập máy',
          'Đây là tiến trình nhân `kworker` bình thường đang bận xử lý I/O; chỉ cần dùng `renice` tăng độ ưu tiên để máy bớt chậm hơn',
          'Đây là dịch vụ web chính thức của hệ thống; chỉ cần cài lại gói `apache2` bằng `apt` để khôi phục lại trạng thái chuẩn',
          'Đây là tiến trình của root bị treo; nên chạy `chown root` lên tệp thực thi để tiến trình có đủ quyền hoạt động lại'],
         0,
         {'ok': 'Tiến trình nhân thật không có đường dẫn và không chạy dưới `www-data`. `/proc/PID/exe` trỏ vào `/tmp/.x/kworker`, tức tệp ẩn trong thư mục ai cũng ghi, CPU 96%: mô típ miner/backdoor sau khi khai thác web. Cần giữ bằng chứng (`sha256sum`, sao chép) trước khi `kill` và cô lập.',
          'B': '`kworker` thật hiển thị dạng `[kworker/0:1]` trong ngoặc vuông, không có tham số `-c cfg.json` và không chạy từ `/tmp`. `renice` chỉ đổi ưu tiên, không xử lý được mối đe doạ.',
          'C': 'Dịch vụ web hợp lệ chạy từ `/usr/sbin/apache2` hay `nginx`, không phải tệp ẩn ở `/tmp`. Cài lại gói không xoá được tệp mã độc đã thả.',
          'D': 'Chủ tiến trình là `www-data` chứ không phải root. Đổi chủ tệp sang root chỉ khiến mã lạ chạy với quyền cao hơn, làm tình hình tệ đi.'}),
    ]),
    ('Mục 2 – Người dùng, nhóm & phân quyền', [
        ('M2 · shadow · Nhận biết',
         'Vì sao mật khẩu băm được lưu ở `/etc/shadow` thay vì `/etc/passwd`?',
         ['`/etc/passwd` mọi người dùng đều đọc được, còn `/etc/shadow` chỉ root đọc, nên hash không bị lộ để dò ngoại tuyến',
          '`/etc/shadow` mã hoá cả tệp bằng khoá của TPM nên kẻ tấn công không thể đọc được kể cả khi đã có quyền root',
          '`/etc/passwd` không thể chứa chuỗi dài nên hash phải tách sang một tệp riêng cho đủ chỗ ghi',
          '`/etc/shadow` được hệ thống tự xoá mỗi lần khởi động, nên hash không tồn tại lâu trên đĩa cứng'],
         0,
         {'ok': '`/etc/passwd` phải đọc được bởi mọi tiến trình để đổi UID thành tên, nên không thể giữ hash ở đó (kẻ tấn công sao chép rồi dò bằng John/hashcat). `/etc/shadow` quyền 640 hoặc 600, chỉ root (và nhóm shadow) đọc; ký tự `x` trong passwd trỏ sang shadow.',
          'B': '`/etc/shadow` chỉ là tệp văn bản được bảo vệ bằng quyền; không có mã hoá bằng TPM, và root vẫn đọc được bình thường.',
          'C': 'Độ dài không phải lý do; trường mật khẩu trong passwd dài tuỳ ý. Lý do tách tệp là quyền truy cập khác nhau.',
          'D': 'Tệp tồn tại bền trên đĩa và không bị xoá khi khởi động; xoá nó sẽ làm mất toàn bộ mật khẩu người dùng.'}),
        ('M2 · Quyền tệp · Nhận biết',
         'Quyền `rwxr-x---` tương ứng với số nào, và nghĩa là gì?',
         ['`750`: chủ đọc/ghi/chạy, nhóm đọc và chạy, người khác không có quyền gì',
          '`705`: chủ đọc/ghi/chạy, nhóm không có quyền, người khác đọc và chạy được',
          '`570`: chủ đọc và chạy, nhóm đọc/ghi/chạy, người khác không có quyền gì',
          '`755`: chủ đọc/ghi/chạy, nhóm và người khác cùng được đọc và chạy được'],
         0,
         {'ok': 'Chia từng bộ ba: `rwx`=4+2+1=7, `r-x`=4+0+1=5, `---`=0, ra `750`. Thư mục dạng này phù hợp để chia sẻ cho một nhóm mà người ngoài không vào được.',
          'B': '`705` là `rwx---r-x`: bỏ nhóm nhưng mở cho người khác, thứ tự các bộ ba không khớp chuỗi đã cho.',
          'C': '`570` là `r-xrwx---`: chủ chỉ đọc/chạy còn nhóm lại có toàn quyền, đảo ngược vai trò chủ và nhóm.',
          'D': '`755` là `rwxr-xr-x`, người khác vẫn đọc và chạy được; chuỗi đề bài không cho người khác quyền nào.'}),
        ('M2 · Bit đặc biệt · Thông hiểu',
         'Vì sao một tệp thực thi thuộc root có bit **SUID** là rủi ro khi nó có lỗ hổng hoặc cho thoát ra shell?',
         ['Tiến trình chạy với quyền của chủ tệp (root) chứ không phải người gọi, nên khai thác nó là có ngay quyền root',
          'SUID làm tệp tự sao chép sang mọi thư mục khác, nên mã độc lan nhanh khắp hệ thống tệp',
          'SUID cho phép mọi người dùng ghi đè nội dung tệp, nên họ có thể thay chương trình bằng mã tuỳ ý',
          'SUID tắt toàn bộ nhật ký của tiến trình đó, nên hành vi khai thác không để lại dấu vết nào'],
         0,
         {'ok': 'Với SUID, effective UID của tiến trình là UID của chủ tệp. Nếu chủ là root và chương trình cho chạy lệnh tuỳ ý hoặc bị lỗi tràn bộ đệm, kẻ tấn công thừa hưởng quyền root. Vì vậy chỉ giữ SUID cho tệp hệ điều hành cần thiết như `passwd`, `sudo`.',
          'B': 'SUID chỉ đổi danh tính khi chạy; nó không sao chép hay lan tệp sang nơi khác.',
          'C': 'Quyền ghi tệp do bit `w` quyết định, không do SUID. Nguy hiểm của SUID nằm ở danh tính chạy, không phải việc ghi đè.',
          'D': 'SUID không ảnh hưởng đến ghi log; nhật ký auth và auditd vẫn ghi nhận bình thường.'}),
        ('M2 · Sticky bit & ACL · Thông hiểu',
         'Thư mục `/tmp` có quyền `drwxrwxrwt`. Chữ `t` ở cuối mang ý nghĩa gì?',
         ['Sticky bit: ai cũng tạo được tệp, nhưng chỉ chủ tệp, chủ thư mục hoặc root mới xoá hay đổi tên được tệp đó',
          'SGID: tệp mới tạo trong thư mục tự kế thừa nhóm sở hữu của thư mục thay vì nhóm chính của người tạo',
          'SUID: mọi chương trình trong thư mục chạy bằng danh tính chủ thư mục là root thay vì người gọi',
          'ACL: thư mục có danh sách quyền mở rộng mà lệnh `getfacl` mới xem được chi tiết đầy đủ'],
         0,
         {'ok': 'Thư mục cho mọi người ghi (777) nếu thiếu sticky bit thì người này xoá được tệp của người kia. Sticky bit (`1777`, hiện `t` ở vị trí quyền thực thi của người khác) chặn việc đó, nên `/tmp` vẫn dùng chung được an toàn.',
          'B': 'SGID trên thư mục hiện chữ `s` ở bộ quyền của nhóm (`rwxrwsr-x`) và lo việc kế thừa nhóm, không phải xoá/đổi tên.',
          'C': 'SUID hiện `s` ở bộ quyền của chủ và không áp dụng kiểu đó cho thư mục; chữ `t` ở cuối không phải SUID.',
          'D': 'Sự hiện diện của ACL được báo bằng dấu `+` ở cuối chuỗi quyền trong `ls -l`, không phải chữ `t`.'}),
        ('M2 · umask & ACL · Vận dụng',
         'Cần cấu hình để tệp mới tạo có quyền `640` và thư mục mới có `750` theo mặc định. Chọn umask nào?',
         ['`027`: bỏ ghi của nhóm và bỏ toàn bộ quyền của người khác',
          '`022`: bỏ ghi của nhóm và bỏ ghi của người khác trên mọi tệp',
          '`077`: bỏ toàn bộ quyền của nhóm và người khác trên mọi tệp',
          '`002`: chỉ bỏ ghi của người khác, nhóm vẫn giữ nguyên quyền ghi'],
         0,
         {'ok': 'Tệp gốc 666 và thư mục gốc 777 trừ umask. Với `027`: tệp 666 trừ bit của 027 ra `640`, thư mục 777 ra `750`. Đây là giá trị CIS khuyến nghị cho nhiều môi trường nhiều người dùng.',
          'B': 'umask `022` cho tệp `644` và thư mục `755`, người khác vẫn đọc được, chưa đạt yêu cầu `640`/`750`.',
          'C': 'umask `077` cho tệp `600` và thư mục `700`, chặt hơn yêu cầu vì nhóm cũng bị loại bỏ hoàn toàn.',
          'D': 'umask `002` cho tệp `664` và thư mục `775`, vẫn để nhóm ghi và người khác đọc, không khớp mục tiêu.'}),
        ('M2 · Tìm SUID/ACL · Phân tích',
         'Một lần rà soát cho kết quả:\n\n```\n# find / -xdev -perm -4000 -type f 2>/dev/null\n/usr/bin/passwd\n/usr/bin/sudo\n/usr/local/bin/backup-helper\n# ls -l /usr/local/bin/backup-helper\n-rwsr-xr-x 1 root root 18432 Nov 30 17:02 /usr/local/bin/backup-helper\n```\n\nKết luận và hành động hợp lý nhất?',
         ['`backup-helper` là SUID-root cài tay, ngoài gói hệ điều hành; cần xác minh rồi gỡ bit bằng `chmod u-s` nếu không cần',
          'Cả ba tệp đều là SUID bình thường của hệ điều hành; không cần làm gì thêm vì chủ tệp đều là root cả',
          'Tệp `backup-helper` bị lỗi quyền; cần thêm quyền ghi cho mọi người bằng `chmod 777` để chạy ổn định và đỡ lỗi hơn',
          'Chỉ cần thêm sticky bit bằng `chmod +t` cho tệp để chỉ chủ tệp mới xoá hoặc chạy được chương trình này'],
         0,
         {'ok': '`passwd` và `sudo` là SUID hợp lệ của hệ điều hành; `/usr/local/bin/backup-helper` do quản trị cài tay, SUID và thuộc root nên là ứng viên leo thang. Đối chiếu với gói (`dpkg -S`/`rpm -qf`), xem nó có cần SUID không, nếu không thì `chmod u-s`, cân nhắc dùng sudo cho đúng lệnh cần.',
          'B': 'Chủ là root chính là điều làm SUID nguy hiểm. Mỗi tệp SUID ngoài danh sách chuẩn của bản phân phối đều phải được giải thích.',
          'C': '`chmod 777` mở cho mọi người sửa một tệp SUID-root, cho phép thay bằng mã tuỳ ý chạy dưới root: cực kỳ nguy hiểm.',
          'D': 'Sticky bit chỉ có ý nghĩa với thư mục (và không ảnh hưởng quyền chạy của tệp), không xử lý được rủi ro SUID.'}),
    ]),
    ('Mục 3 – sudo & xác thực', [
        ('M2 · sudoers · Nhận biết',
         'Vì sao nên sửa `/etc/sudoers` bằng `visudo` thay vì mở trực tiếp bằng trình soạn thảo thường?',
         ['`visudo` khoá tệp để tránh sửa đồng thời và kiểm tra cú pháp trước khi lưu, tránh làm hỏng sudo',
          '`visudo` mã hoá nội dung sudoers để người dùng thường không đọc được danh sách quyền đã cấp',
          '`visudo` tự động thêm `NOPASSWD` cho tài khoản đang sửa để quản trị viên không bị khoá ngoài',
          '`visudo` đồng bộ nội dung sudoers sang mọi máy trong mạng thông qua dịch vụ thư mục LDAP'],
         0,
         {'ok': 'Một dòng sai cú pháp trong sudoers có thể làm `sudo` ngừng hoạt động hoàn toàn, mất đường lên root. `visudo` mở tệp tạm, khoá chống ghi chồng và kiểm tra cú pháp; có thể dùng `visudo -c` hoặc `visudo -f` cho tệp trong `/etc/sudoers.d/`.',
          'B': '`visudo` không mã hoá gì; tệp vẫn là văn bản thuần với quyền `440`.',
          'C': 'Công cụ không tự thêm quyền nào, và `NOPASSWD` là tuỳ chọn cấu hình của quản trị viên chứ không phải việc của `visudo`.',
          'D': 'Đồng bộ qua LDAP/SSSD là cơ chế khác; `visudo` chỉ làm việc với tệp cục bộ.'}),
        ('M2 · sudo leo thang · Nhận biết',
         'Cấp quyền `sudo` chạy `vi`, `less` hoặc `find` cho người dùng thường nguy hiểm vì lý do nào?',
         ['Các chương trình này cho thoát ra shell (ví dụ `:!sh`), nên người dùng có shell root đầy đủ',
          'Các chương trình này tiêu tốn nhiều bộ nhớ, nên có thể làm máy chủ treo vì cạn tài nguyên',
          'Các chương trình này tự xoá nhật ký sudo sau mỗi lần dùng, nên mất dấu vết hoạt động',
          'Các chương trình này không chạy được bằng sudo, nên cấu hình trên chỉ gây lỗi cú pháp'],
         0,
         {'ok': 'Nhiều công cụ có tính năng chạy lệnh ngoài: `vi` có `:!sh`, `less` có `!sh`, `find` có `-exec`. Chạy dưới sudo thì shell đó là root. Dùng `sudoedit`, hạn chế `NOEXEC`, hoặc cấp lệnh cụ thể thay vì trình soạn thảo/công cụ tổng quát (xem GTFOBins).',
          'B': 'Bộ nhớ không phải rủi ro chính; các chương trình này nhẹ. Vấn đề là khả năng thực thi lệnh tuỳ ý.',
          'C': 'sudo vẫn ghi log đầy đủ vào `auth.log`/`secure`; công cụ không xoá log của sudo.',
          'D': 'Cấu hình hoàn toàn hợp lệ về cú pháp và chạy được; chính vì chạy được nên mới có nguy cơ.'}),
        ('M2 · PAM · Thông hiểu',
         'Trong PAM, `pam_faillock` và `pam_pwquality` khác nhau thế nào?',
         ['`pam_faillock` đếm lần xác thực sai để khoá tạm tài khoản; `pam_pwquality` kiểm tra độ mạnh khi đặt mật khẩu mới',
          '`pam_faillock` kiểm tra độ dài và độ phức tạp mật khẩu; `pam_pwquality` đếm số lần đăng nhập sai để khoá',
          '`pam_faillock` giới hạn danh sách người được dùng `su`; `pam_pwquality` giới hạn các giờ được phép đăng nhập',
          '`pam_faillock` xác thực bằng khoá công khai SSH; `pam_pwquality` xác thực bằng mã dùng một lần theo thời gian'],
         0,
         {'ok': '`pam_faillock` (auth) chống dò mật khẩu: ví dụ `deny=5 unlock_time=900` khoá 15 phút sau 5 lần sai. `pam_pwquality` (password) từ chối mật khẩu yếu khi đổi, qua `minlen`, `minclass`, từ điển. Hai module phục vụ hai giai đoạn khác nhau.',
          'B': 'Hai vai trò bị đảo ngược. Độ mạnh mật khẩu là việc của `pam_pwquality`, đếm lần sai là của `pam_faillock`.',
          'C': 'Hạn chế `su` theo nhóm là `pam_wheel`, còn giới hạn giờ đăng nhập là `pam_time`; không phải hai module này.',
          'D': 'Khoá công khai SSH do sshd xử lý; mã dùng một lần là module như `pam_google_authenticator`. Cả hai không phải chức năng ở đây.'}),
        ('M2 · Chính sách mật khẩu · Thông hiểu',
         'Lệnh `chage -M 90 -m 1 -W 7 alice` đặt chính sách nào cho tài khoản `alice`?',
         ['Mật khẩu hết hạn sau 90 ngày, tối thiểu 1 ngày mới được đổi lại, cảnh báo trước 7 ngày',
          'Khoá tài khoản sau 90 lần sai, chờ 1 phút giữa các lần thử, cảnh báo sau mỗi 7 lần sai',
          'Mật khẩu phải dài tối thiểu 90 ký tự, 1 chữ số và 7 ký tự đặc biệt để đủ độ phức tạp',
          'Tài khoản bị vô hiệu 90 ngày sau lần đăng nhập đầu, mỗi phiên tối đa 1 giờ và cảnh báo 7 phút'],
         0,
         {'ok': '`chage` quản lý tuổi mật khẩu: `-M` max days, `-m` min days, `-W` warning days. Xem lại bằng `chage -l alice`. Tuổi tối thiểu 1 ngày ngăn người dùng đổi liên tục để quay lại mật khẩu cũ.',
          'B': 'Khoá sau số lần sai là việc của `pam_faillock`; `chage` không đếm lần đăng nhập sai.',
          'C': 'Độ dài và loại ký tự do `pam_pwquality` kiểm; `chage` chỉ lo thời gian sống của mật khẩu.',
          'D': 'Giới hạn thời lượng phiên không thuộc `chage`; vô hiệu tài khoản sau thời gian không dùng là `-I` (inactive), khác với các cờ đã cho.'}),
        ('M2 · sudoers cấu hình · Vận dụng',
         'Cần cho nhóm `webadmin` chỉ được khởi động lại `nginx` bằng sudo, không hơn. Dòng sudoers nào đúng nguyên tắc đặc quyền tối thiểu?',
         ['`%webadmin ALL=(root) /usr/bin/systemctl restart nginx`',
          '`%webadmin ALL=(ALL) NOPASSWD: ALL`',
          '`%webadmin ALL=(root) /usr/bin/systemctl *`',
          '`webadmin ALL=(root) /usr/bin/vi /etc/nginx/nginx.conf`'],
         0,
         {'ok': 'Dấu `%` chỉ nhóm; dòng cho phép đúng một lệnh với đúng đối số, đường dẫn tuyệt đối. Có thể gom thành `Cmnd_Alias` khi nhiều lệnh. Cần để mật khẩu như mặc định trừ khi có lý do chạy tự động.',
          'B': 'Cho toàn quyền root không cần mật khẩu, vượt xa nhu cầu và trái nguyên tắc đặc quyền tối thiểu.',
          'C': 'Dấu `*` cho phép mọi lệnh con của `systemctl` như `stop`, `edit`, hoặc dịch vụ khác; cũng có thể bị lợi dụng để leo thang.',
          'D': 'Thiếu dấu `%` nên đây là tên người dùng chứ không phải nhóm, và cấp `vi` chạy bằng root cho phép thoát ra shell.'}),
        ('M2 · Khoá tài khoản · Phân tích',
         'Người dùng báo không đăng nhập được dù đúng mật khẩu. Log:\n\n```\n$ faillock --user bob\nbob:\nWhen                Type  Source                                           Valid\n2026-12-16 08:01:12 RHOST 198.51.100.77                                        V\n2026-12-16 08:01:14 RHOST 198.51.100.77                                        V\n2026-12-16 08:01:16 RHOST 198.51.100.77                                        V\n2026-12-16 08:01:18 RHOST 198.51.100.77                                        V\n2026-12-16 08:01:20 RHOST 198.51.100.77                                        V\n```\n\nNguyên nhân và xử lý hợp lý?',
         ['`pam_faillock` khoá `bob` sau 5 lần sai từ IP lạ; nên chặn nguồn dò mật khẩu rồi mới `faillock --user bob --reset`',
          'Mật khẩu của `bob` đã hết hạn sử dụng; chỉ cần chạy `chage -E -1 bob` để gỡ ngày hết hạn của tài khoản',
          'Hệ thống bị hỏng PAM; nên xoá thư mục `/etc/pam.d` rồi cài lại gói `libpam` để khôi phục toàn bộ lại',
          'Sticky bit trên thư mục home của `bob` đang chặn việc đăng nhập; nên gỡ ngay bằng `chmod -t /home/bob`'],
         0,
         {'ok': 'Năm lần thất bại cách nhau 2 giây từ `198.51.100.77` là dò mật khẩu tự động, đạt ngưỡng `deny` nên tài khoản bị khoá tạm. Nên chặn IP (firewall/fail2ban), kiểm tra `Accepted` đáng ngờ, rồi mới `faillock --user bob --reset`; nếu reset trước, kẻ tấn công tiếp tục dò.',
          'B': 'Hết hạn mật khẩu hiện ra thông báo đổi mật khẩu, và `faillock` không liệt kê nó. Danh sách trên là các lần xác thực sai bị đếm.',
          'C': 'Xoá `/etc/pam.d` sẽ khiến mọi đăng nhập hỏng thật sự; ở đây PAM đang làm đúng việc bảo vệ.',
          'D': 'Sticky bit chỉ liên quan việc xoá tệp trong thư mục chung, không liên quan đến xác thực.'}),
    ]),
    ('Mục 4 – systemd & dịch vụ', [
        ('M2 · systemctl · Nhận biết',
         'Lệnh `systemctl enable nginx` làm gì?',
         ['Cấu hình để `nginx` tự chạy mỗi lần khởi động, nhưng không khởi chạy ngay lúc này trừ khi thêm `--now`',
          'Khởi chạy `nginx` ngay lập tức nhưng không đổi hành vi của dịch vụ ở các lần khởi động sau đó',
          'Chặn hoàn toàn `nginx` để không ai khởi động được, kể cả khi dịch vụ khác phụ thuộc vào nó',
          'Nạp lại cấu hình của `nginx` mà không làm đứt các kết nối đang mở của người dùng'],
         0,
         {'ok': '`enable` tạo liên kết trong `*.target.wants` để dịch vụ chạy khi boot. Việc chạy ngay là `start` (hoặc `enable --now`). Kiểm tra bằng `systemctl is-enabled nginx`.',
          'B': 'Chạy ngay là việc của `systemctl start`; nó không thay đổi trạng thái tự chạy khi boot.',
          'C': 'Chặn hoàn toàn là `systemctl mask`, trỏ unit vào `/dev/null` nên cả phụ thuộc cũng không khởi động được.',
          'D': 'Nạp lại cấu hình là `reload` (hoặc `restart` nếu dịch vụ không hỗ trợ reload), không phải `enable`.'}),
        ('M2 · journalctl · Nhận biết',
         'Muốn xem log của dịch vụ `ssh` trong 1 giờ qua, chỉ ở mức lỗi trở lên, dùng lệnh nào?',
         ['`journalctl -u ssh --since "1 hour ago" -p err`',
          '`journalctl -f ssh --until "1 hour" -p err`',
          '`journalctl -k ssh --since "1 hour ago" -b err`',
          '`journalctl -u ssh --follow -n 1h --level=all`'],
         0,
         {'ok': '`-u` lọc theo unit, `--since` giới hạn thời gian, `-p err` chỉ lấy mức ưu tiên err (3) trở lên nghiêm trọng. Thêm `-f` nếu muốn theo dõi trực tiếp.',
          'B': '`-f` là follow chứ không phải lọc theo dịch vụ, và `--until "1 hour"` không phải cú pháp thời gian hợp lệ cho yêu cầu này.',
          'C': '`-k` chỉ hiện log nhân, `-b` chọn lần khởi động; hai tuỳ chọn này không lọc theo dịch vụ `ssh`.',
          'D': '`-n` giới hạn số dòng chứ không phải thời gian, và `--level=all` không phải tuỳ chọn lọc theo mức lỗi.'}),
        ('M2 · mask vs disable · Thông hiểu',
         'Khác biệt giữa `systemctl disable svc` và `systemctl mask svc` là gì?',
         ['`disable` chỉ bỏ tự chạy khi boot nhưng vẫn start tay được; `mask` trỏ unit vào `/dev/null` nên không khởi động được bằng cách nào',
          '`disable` chặn vĩnh viễn mọi cách khởi động dịch vụ; `mask` chỉ tạm dừng dịch vụ đang chạy cho đến lần boot sau',
          '`disable` xoá hẳn tệp unit khỏi đĩa cứng; `mask` chỉ đổi tên tệp unit để người dùng thường không thấy',
          '`disable` và `mask` giống hệt nhau; `mask` chỉ khác ở chỗ ghi thêm một dòng vào nhật ký hệ thống'],
         0,
         {'ok': '`disable` gỡ liên kết autostart nhưng dịch vụ vẫn có thể được start tay hoặc kích hoạt bởi phụ thuộc/socket. `mask` tạo symlink `/etc/systemd/system/svc.service -> /dev/null` nên mọi kích hoạt đều thất bại; dùng khi muốn dứt điểm dịch vụ nguy hiểm.',
          'B': 'Vai trò bị đảo ngược. `mask` mới là chặn cứng; `disable` không ngăn start tay.',
          'C': 'Cả hai không xoá tệp unit; `mask` tạo liên kết trỏ `/dev/null` đè lên, còn `disable` chỉ gỡ liên kết autostart.',
          'D': 'Hai lệnh có hiệu ứng khác nhau rõ rệt về khả năng khởi động dịch vụ; không phải chỉ khác phần log.'}),
        ('M2 · Hardening unit · Thông hiểu',
         'Trong tệp unit, `NoNewPrivileges=true` bảo vệ điều gì?',
         ['Tiến trình và con của nó không thể lấy thêm đặc quyền qua `execve`, ví dụ bằng SUID hay file capabilities',
          'Tiến trình bị gắn `/usr` và `/etc` ở chế độ chỉ đọc nên không ghi được vào các thư mục hệ thống',
          'Tiến trình có thư mục `/tmp` riêng biệt, không nhìn thấy tệp tạm của các tiến trình khác trong máy',
          'Tiến trình bị chặn mọi kết nối mạng nên không thể liên lạc với máy chủ điều khiển bên ngoài'],
         0,
         {'ok': 'Thiết lập cờ `no_new_privs` của nhân: sau khi bật, `execve` của chương trình SUID hay có file capabilities không cộng thêm quyền. Nhờ vậy dù dịch vụ bị khai thác cũng khó leo thang qua tệp SUID.',
          'B': 'Gắn chỉ đọc `/usr`, `/etc` là việc của `ProtectSystem=full` hoặc `strict`.',
          'C': '`/tmp` riêng biệt là `PrivateTmp=true`; đây là một cơ chế cô lập khác.',
          'D': 'Hạn chế mạng làm bằng `PrivateNetwork=true` hoặc `RestrictAddressFamilies=`, không phải `NoNewPrivileges`.'}),
        ('M2 · Hardening cấu hình · Vận dụng',
         'Dịch vụ `myapp` chỉ cần ghi vào `/var/lib/myapp`. Tổ hợp nào trong `[Service]` hợp lý nhất để giam nó?',
         ['`User=myapp`, `NoNewPrivileges=true`, `ProtectSystem=strict`, `PrivateTmp=true`, `ReadWritePaths=/var/lib/myapp`',
          '`User=root`, `ProtectSystem=off`, `PrivateTmp=false`, `ReadWritePaths=/`, `NoNewPrivileges=false`',
          '`User=myapp`, `PermitRootLogin=no`, `PasswordAuthentication=no`, `AllowUsers=myapp`, `MaxAuthTries=3`',
          '`User=nobody`, `Restart=always`, `StartLimitBurst=0`, `TimeoutSec=infinity`, `ExecStartPre=/bin/sh`'],
         0,
         {'ok': 'Chạy bằng tài khoản riêng, cấm tăng đặc quyền, cho phép `strict` làm toàn bộ hệ tệp chỉ đọc rồi mở đúng một thư mục bằng `ReadWritePaths=`, cùng `/tmp` riêng. Đây là bố cục tối thiểu quyền; kiểm bằng `systemd-analyze security myapp`.',
          'B': 'Chạy bằng root và gỡ mọi bảo vệ, còn mở ghi toàn bộ gốc: ngược lại với hardening.',
          'C': 'Các tuỳ chọn `PermitRootLogin`, `PasswordAuthentication`... thuộc `sshd_config` chứ không phải tệp unit, nên không có tác dụng ở đây.',
          'D': 'Các tuỳ chọn này chỉ lo khởi động lại và thời gian chờ, không giới hạn quyền truy cập hệ tệp hay đặc quyền; còn cho phép shell trước khi chạy.'}),
        ('M2 · Persistence · Phân tích',
         'Sau sự cố, bạn thấy:\n\n```\n$ systemctl cat sys-helper.service\n# /etc/systemd/system/sys-helper.service\n[Service]\nExecStart=/dev/shm/.up.sh\nRestart=always\nUser=root\n$ journalctl -u sys-helper -n 2\nDec 14 02:11:09 srv01 .up.sh[1840]: connect to 203.0.113.50:4444 failed\nDec 14 02:11:39 srv01 .up.sh[1840]: connect to 203.0.113.50:4444 failed\n```\n\nĐánh giá nào đúng nhất?',
         ['Đây là persistence: unit tự tạo chạy script ẩn trong `/dev/shm` bằng root và nối ra ngoài; cần vô hiệu hoá, giữ bằng chứng, rà thêm',
          'Đây là dịch vụ cập nhật hệ thống hợp lệ; lỗi kết nối chỉ do mạng chập chờn nên cứ để nguyên `Restart=always` là ổn',
          'Đây là lỗi cấu hình `systemd`; chỉ cần chạy `daemon-reload` để các lần kết nối ra ngoài thành công trở lại bình thường',
          'Đây là hoạt động của cron; cần sửa `crontab -e` của root vì `sys-helper.service` không thể chạy được bằng systemd'],
         0,
         {'ok': 'Unit đặt ở `/etc/systemd/system` (do người tạo, không phải gói), `ExecStart` trỏ vào `/dev/shm` (bộ nhớ, ai cũng ghi, xoá khi reboot), tệp ẩn, chạy root, `Restart=always` và cứ 30 giây thử nối ra `203.0.113.50:4444`: dấu hiệu beacon. Cần `disable --now` + `mask`, lưu bản sao tệp, rà `cron`, `authorized_keys`, `ld.so.preload`.',
          'B': 'Dịch vụ cập nhật thật chạy từ đường dẫn của gói và kết nối tới kho chính thức qua 80/443, không dùng cổng 4444 và tệp ẩn trong `/dev/shm`.',
          'C': '`daemon-reload` chỉ nạp lại tệp unit. Vấn đề không phải lỗi cấu hình mà là dịch vụ độc hại đang chủ động gọi ra ngoài.',
          'D': 'Nhật ký đến từ `journalctl -u`, tức do đơn vị systemd chạy; không phải hoạt động của cron.'}),
    ]),
    ('Mục 5 – SSH Hardening', [
        ('M2 · sshd_config · Nhận biết',
         'Thiết lập `PasswordAuthentication no` trong `sshd_config` có tác dụng gì?',
         ['Máy chủ từ chối xác thực bằng mật khẩu, chỉ chấp nhận các phương thức khác như khoá công khai',
          'Máy chủ bỏ qua việc kiểm tra khoá công khai và chấp nhận mọi người dùng vào mà không cần chứng minh',
          'Máy chủ cấm riêng tài khoản root đăng nhập từ xa, còn người dùng thường vẫn dùng mật khẩu như bình thường',
          'Máy chủ giới hạn mỗi kết nối chỉ được thử xác thực tối đa một lần rồi tự ngắt phiên ngay'],
         0,
         {'ok': 'Tắt xác thực mật khẩu loại bỏ hẳn rủi ro brute-force/credential stuffing vào SSH, buộc dùng khoá (kèm `PubkeyAuthentication yes`). Phải bảo đảm khoá đã nạp trước khi áp dụng, kẻo tự khoá mình.',
          'B': 'Điều này sẽ là `PermitEmptyPasswords yes` hay cấu hình cực kỳ nguy hiểm; `PasswordAuthentication no` thì ngược lại, siết chặt hơn.',
          'C': 'Cấm root là `PermitRootLogin no`, một tuỳ chọn riêng; `PasswordAuthentication` áp dụng cho mọi người dùng.',
          'D': 'Giới hạn số lần thử là `MaxAuthTries`; không liên quan đến `PasswordAuthentication`.'}),
        ('M2 · Khoá SSH · Nhận biết',
         'Cặp khoá SSH hiện đại nên tạo bằng lệnh nào, và tệp nào phải giữ bí mật?',
         ['`ssh-keygen -t ed25519`; khoá riêng `~/.ssh/id_ed25519` phải giữ bí mật, khoá công khai `.pub` mới đem đi nơi khác',
          '`ssh-keygen -t ed25519`; khoá công khai `.pub` phải giữ bí mật, khoá riêng đem đặt lên máy chủ',
          '`ssh-keyscan -t ed25519`; lệnh này sinh cặp khoá, và cả hai tệp đều phải gửi cho quản trị viên',
          '`ssh-copy-id -t ed25519`; lệnh này sinh cặp khoá mới và đưa khoá riêng lên máy chủ đích luôn'],
         0,
         {'ok': '`ssh-keygen -t ed25519` sinh cặp khoá đường cong elliptic nhỏ, nhanh, khó cấu hình sai. Khoá riêng quyền `600`, tốt nhất có passphrase; khoá công khai thêm vào `~/.ssh/authorized_keys` của máy chủ.',
          'B': 'Ngược: khoá công khai có thể chia sẻ, khoá riêng mới là bí mật và không bao giờ rời máy của chủ nhân.',
          'C': '`ssh-keyscan` thu khoá HOST của máy chủ (cho `known_hosts`), không sinh cặp khoá người dùng.',
          'D': '`ssh-copy-id` chỉ sao chép khoá công khai sẵn có lên máy chủ, không tự sinh khoá và không gửi khoá riêng.'}),
        ('M2 · Forwarding · Thông hiểu',
         'Vì sao **agent forwarding** (`ssh -A`) bị coi là rủi ro hơn so với dùng `ProxyJump` (`-J`)?',
         ['Máy trung gian bị chiếm có thể dùng socket agent để xác thực như bạn khi phiên còn mở, còn `-J` thì không lộ ra máy trung gian',
          'Agent forwarding gửi khoá riêng thẳng lên máy trung gian và lưu lại ở đó, còn `-J` thì không bao giờ gửi khoá đi',
          'Agent forwarding làm tắt mã hoá của kết nối SSH để chạy nhanh hơn, còn `-J` thì luôn luôn bật mã hoá đầy đủ',
          'Agent forwarding mở cổng 22 cho cả Internet trên máy trung gian, còn `-J` chỉ mở các cổng nội bộ mà thôi'],
         0,
         {'ok': 'Với `-A`, máy trung gian có socket tới agent của bạn; ai có root ở đó có thể ra lệnh ký, đăng nhập sang máy khác bằng danh tính của bạn (khoá riêng không bị copy, nhưng quyền dùng thì bị mượn). `ProxyJump` chỉ chuyển tiếp luồng TCP, xác thực diễn ra đầu cuối từ máy bạn.',
          'B': 'Khoá riêng không rời khỏi máy bạn khi dùng agent; cái bị lạm dụng là khả năng ký thông qua socket.',
          'C': 'Agent forwarding không tắt mã hoá; kết nối SSH luôn được mã hoá cả hai trường hợp.',
          'D': 'Nó không mở cổng 22 ra Internet; nó tạo socket Unix cho agent trên máy trung gian.'}),
        ('M2 · fail2ban & MFA · Thông hiểu',
         'Vai trò của `fail2ban` đối với SSH và khác gì so với việc tắt `PasswordAuthentication`?',
         ['`fail2ban` đọc log và chặn tạm IP sai nhiều lần bằng firewall; tắt mật khẩu thì loại hẳn bề mặt dò mật khẩu',
          '`fail2ban` mã hoá lưu lượng SSH tốt hơn mặc định, còn tắt mật khẩu chỉ làm chậm đăng nhập hơn đôi chút thôi',
          '`fail2ban` thay thế hoàn toàn khoá công khai, nên khi bật nó thì không cần cấu hình thêm gì cho sshd nữa cả',
          '`fail2ban` chỉ có tác dụng với giao diện web, nên không liên quan đến SSH hay nhật ký xác thực'],
         0,
         {'ok': '`fail2ban` là biện pháp phản ứng: phân tích `auth.log`/journal, vượt `maxretry` trong `findtime` thì thêm luật chặn trong `bantime`. Nó giảm tải và nhiễu nhưng không thay được việc tắt mật khẩu, vì mật khẩu mạnh yếu vẫn còn là bề mặt tấn công; hai lớp bổ sung nhau.',
          'B': '`fail2ban` không mã hoá gì; mã hoá do chính giao thức SSH đảm nhận.',
          'C': '`fail2ban` không xác thực người dùng, không thay khoá công khai; nó chỉ chặn nguồn có hành vi sai.',
          'D': '`fail2ban` có jail cho nhiều dịch vụ, và `[sshd]` là jail phổ biến nhất, đọc log đăng nhập SSH.'}),
        ('M2 · sshd -t · Vận dụng',
         'Bạn vừa sửa `sshd_config` qua phiên SSH từ xa. Quy trình nào an toàn nhất để áp dụng?',
         ['Giữ nguyên một phiên SSH đang mở, chạy `sshd -t`, rồi `systemctl reload ssh`, và mở thử phiên mới trước khi đóng phiên cũ',
          'Đóng phiên SSH hiện tại, rồi chạy `systemctl restart ssh` trực tiếp từ console tại chỗ mà không kiểm tra gì thêm',
          'Chạy `systemctl restart ssh` ngay trong phiên hiện tại; nếu lỗi thì sẽ tự khôi phục cấu hình cũ cho bạn',
          'Xoá `sshd_config` cũ, đặt cấu hình mới vào đúng đường dẫn, rồi khởi động lại cả máy chủ để áp dụng'],
         0,
         {'ok': '`sshd -t` kiểm cú pháp (và `sshd -T` in cấu hình hiệu lực); `reload` giữ nguyên các phiên cũ. Giữ phiên hiện có làm "lối thoát" và kiểm tra bằng phiên mới giúp phát hiện sớm việc tự khoá mình.',
          'B': 'Bỏ bước kiểm cú pháp và đóng mất phiên đang có: nếu cấu hình sai thì mất đường vào từ xa.',
          'C': 'sshd không tự khôi phục cấu hình cũ; cấu hình lỗi khiến dịch vụ không lên, làm đứt phiên mới.',
          'D': 'Khởi động lại cả máy là quá mức, vẫn không kiểm cú pháp trước, và xoá cấu hình cũ làm mất đường lùi.'}),
        ('M2 · Log SSH · Phân tích',
         'Đọc `auth.log`:\n\n```\nDec 15 23:40:55 srv01 sshd[5100]: Failed password for deploy from 198.51.100.77 port 50410 ssh2\nDec 15 23:41:02 srv01 sshd[5110]: Failed password for deploy from 198.51.100.77 port 50411 ssh2\nDec 15 23:41:07 srv01 sshd[5120]: Accepted password for deploy from 198.51.100.77 port 50412 ssh2\n```\n\nKết luận phù hợp nhất?',
         ['Thất bại rồi thành công cùng IP ngoài cho thấy mật khẩu `deploy` có thể bị đoán ra; nên khoá tài khoản, rà hoạt động sau đăng nhập',
          'Đây là người dùng gõ nhầm hai lần rồi vào được, hoàn toàn bình thường; không cần xử lý hay điều tra thêm gì nữa cả',
          'Đây là tấn công từ chối dịch vụ; cần tăng `MaxAuthTries` lên thật cao để máy chủ chịu tải được nhiều kết nối hơn nữa',
          'Đây là lỗi của `pam_pwquality` khiến mật khẩu bị từ chối ban đầu; chỉ cần hạ `minlen` để người dùng đăng nhập mượt mà hơn'],
         0,
         {'ok': 'Địa chỉ `198.51.100.77` là IP ngoài, ba lần thử trong chưa đầy 15 giây với cổng nguồn tăng dần cho thấy tự động hoá, và `Accepted password` ngay sau đó là dấu hiệu thành công. Cần cô lập tài khoản, rà `last`, `auditd`, `authorized_keys`, rồi bỏ đăng nhập mật khẩu.',
          'B': 'Người dùng thật hiếm khi thử liên tiếp mỗi vài giây từ IP ngoài; cần đối chiếu với thói quen thật trước khi coi là bình thường.',
          'C': 'Đây không phải DoS mà là dò mật khẩu; tăng `MaxAuthTries` còn tạo thêm cơ hội đoán cho kẻ tấn công.',
          'D': '`pam_pwquality` chỉ kiểm tra mật khẩu khi ĐỔI, không từ chối khi đăng nhập; hạ `minlen` làm yếu thêm chính sách.'}),
    ]),
    ('Mục 6 – Linux Firewall', [
        ('M2 · netfilter · Nhận biết',
         'Mối quan hệ đúng giữa **netfilter**, **iptables**, **nftables** và **ufw** là gì?',
         ['netfilter là khung lọc gói trong nhân; iptables và nftables là công cụ cấu hình nó; ufw là giao diện đơn giản phía trên',
          'ufw là khung lọc trong nhân; netfilter là giao diện đơn giản cho người mới; iptables và nftables chỉ là tên khác nhau của cùng một thứ',
          'nftables là dịch vụ chạy ở không gian người dùng và hoàn toàn độc lập với nhân; iptables chỉ quản lý IPv6',
          'iptables là khung trong nhân Windows; nftables và ufw đều là các bản vá bảo mật chính thức cho nó'],
         0,
         {'ok': 'Việc lọc xảy ra trong nhân qua netfilter (các hook như prerouting, input, forward, output). `iptables` (cổ điển) và `nft` (mới, thống nhất IPv4/IPv6) là front-end; `ufw` (Ubuntu) và `firewalld` (RHEL) là lớp quản lý dễ dùng hơn tạo luật xuống tầng dưới.',
          'B': 'Đảo vai: ufw không nằm trong nhân. Nó dùng iptables hoặc nftables để tạo luật.',
          'C': 'nftables hoạt động với nhân thông qua netfilter, và hỗ trợ cả IPv4 lẫn IPv6 (họ `inet`); iptables không bó hẹp ở IPv6.',
          'D': 'Cả bộ này là cơ chế của nhân Linux; Windows dùng Windows Defender Firewall/WFP, hệ khác hẳn.'}),
        ('M2 · iptables chain · Nhận biết',
         'Gói tin có đích là chính máy chủ Linux (ví dụ kết nối SSH vào máy) đi qua chain nào của bảng `filter`?',
         ['`INPUT`, dành cho gói đi vào chính máy này',
          '`OUTPUT`, dành cho gói do chính máy này tạo ra gửi đi',
          '`FORWARD`, dành cho gói đi xuyên qua máy như một bộ định tuyến',
          '`POSTROUTING`, dành cho gói đã được định tuyến để dịch địa chỉ nguồn'],
         0,
         {'ok': 'Bảng `filter` có ba chain: INPUT (đích là máy này), OUTPUT (sinh ra từ máy này) và FORWARD (đi xuyên qua). SSH vào máy nên luật cho phép cổng 22 đặt ở INPUT.',
          'B': 'OUTPUT áp dụng cho gói máy này tự gửi ra, ví dụ kết nối ra ngoài; gói đi vào không qua đây.',
          'C': 'FORWARD chỉ dùng khi máy làm router chuyển gói giữa các giao diện, không phải gói gửi đến chính nó.',
          'D': 'POSTROUTING thuộc bảng `nat` (và mangle), dùng cho SNAT/MASQUERADE, không phải chain của bảng `filter`.'}),
        ('M2 · Thứ tự luật · Thông hiểu',
         'Vì sao đặt `iptables -P INPUT DROP` TRƯỚC khi có luật cho SSH có thể khiến quản trị viên mất kết nối?',
         ['Policy áp dụng cho mọi gói chưa khớp luật nào; chưa có luật ESTABLISHED và cổng 22 thì chính phiên SSH đang dùng bị bỏ',
          'Policy `DROP` xoá toàn bộ luật hiện có trong chain, nên sau lệnh đó chain trở nên trống rỗng và dịch vụ ngừng',
          'Policy `DROP` chỉ áp dụng cho gói IPv6, nên kết nối IPv4 đang dùng sẽ được giữ nguyên bình thường',
          'Policy `DROP` yêu cầu khởi động lại sshd để áp dụng, nên phiên cũ sẽ bị cắt ngay khi dịch vụ chạy lại'],
         0,
         {'ok': 'Luật được đọc từ trên xuống, nếu không khớp thì áp dụng policy của chain. Đặt policy `DROP` khi chưa có `-m conntrack --ctstate ESTABLISHED,RELATED -j ACCEPT` và `--dport 22 -j ACCEPT` thì gói của phiên đang mở không khớp luật nào, bị bỏ và bạn tự khoá mình.',
          'B': 'Đặt policy không hề xoá luật nào trong chain; muốn xoá luật phải dùng lệnh `iptables -F` (flush).',
          'C': 'Lệnh `iptables` chỉ áp dụng cho IPv4; IPv6 dùng `ip6tables`, nên phát biểu này hoàn toàn sai.',
          'D': 'Policy có hiệu lực ngay trong nhân, không liên quan gì đến việc khởi động lại sshd.'}),
        ('M2 · firewalld/ufw · Thông hiểu',
         'Trên máy RHEL, `firewall-cmd --add-service=https` (không có `--permanent`) có đặc điểm gì?',
         ['Luật có hiệu lực ngay ở runtime nhưng mất khi `--reload` hay khởi động lại, trừ khi lưu bằng `--permanent`',
          'Luật được ghi bền vào đĩa nhưng chỉ có hiệu lực sau khi khởi động lại toàn bộ máy chủ vật lý đó',
          'Luật áp dụng cho mọi zone cùng lúc và tự động chặn mọi dịch vụ khác không được liệt kê trong zone',
          'Luật chỉ ghi vào tệp nhật ký như một bản ghi nhớ và không tạo ra thay đổi nào trong nhân hệ thống'],
         0,
         {'ok': 'firewalld có hai lớp cấu hình: runtime (tức thời) và permanent (lưu đĩa). Lệnh không có `--permanent` chỉ đổi runtime, nên dễ "mất luật sau reload". Có thể dùng `--runtime-to-permanent` hoặc thêm `--permanent` rồi `--reload`.',
          'B': 'Nó ngược lại: không có `--permanent` thì luật KHÔNG được ghi bền, nhưng hiệu lực là ngay lập tức.',
          'C': 'Luật chỉ áp dụng cho zone đang chọn (mặc định zone mặc định, như `public`), không chặn các dịch vụ khác tự động.',
          'D': 'Luật tạo thay đổi thực sự trong nhân thông qua backend nftables; không phải ghi nhớ.'}),
        ('M2 · nftables · Vận dụng',
         'Cần cho phép TCP cổng 22 và 443 trên chain `input` thuộc bảng `inet filter` bằng nftables. Lệnh nào đúng?',
         ['`nft add rule inet filter input tcp dport { 22, 443 } accept`',
          '`nft add chain inet filter input tcp dport { 22, 443 } accept`',
          '`nft add table inet filter input tcp port 22,443 allow`',
          '`nft list rule inet filter input tcp dport { 22, 443 } accept`'],
         0,
         {'ok': '`nft add rule <họ> <bảng> <chain> <biểu thức> <hành động>`: họ `inet` gộp IPv4 và IPv6; `{ 22, 443 }` là tập (set) ẩn danh. Cổng 22 và 443 phải có luật `accept` trước khi chuyển policy sang `drop`.',
          'B': '`add chain` tạo chain, không thêm luật; phần biểu thức phía sau không hợp lệ cho lệnh đó.',
          'C': '`add table` chỉ tạo bảng; `allow` không phải hành động của nftables (đó là từ khoá của ufw).',
          'D': '`list` chỉ hiển thị, không thêm luật; lệnh này cũng sẽ báo lỗi cú pháp vì có biểu thức thừa.'}),
        ('M2 · Ruleset · Phân tích',
         'Đọc ruleset sau và cho biết hành vi thực tế:\n\n```\n# nft list ruleset\ntable inet filter {\n    chain input {\n        type filter hook input priority filter; policy accept;\n        tcp dport 22 accept\n        ip saddr 198.51.100.0/24 tcp dport 22 drop\n        tcp dport 3306 accept\n    }\n}\n```\n\nNhận định đúng nhất?',
         ['Policy `accept` nên mọi cổng khác mở; luật chặn `198.51.100.0/24` vô hiệu vì đứng sau luật `accept` cổng 22; 3306 mở cho tất cả',
          'Mạng `198.51.100.0/24` bị chặn SSH đúng như dự định, vì luật `drop` cụ thể luôn được ưu tiên hơn luật `accept` chung chung',
          'Máy chủ chặn toàn bộ lưu lượng trừ SSH và MySQL vì mọi cổng không nêu trong luật đều bị từ chối hết',
          'Cổng 3306 bị chặn vì cơ sở dữ liệu luôn cần thêm một luật `reject` riêng thì mới được bảo vệ an toàn'],
         0,
         {'ok': 'nftables đọc luật từ trên xuống, khớp luật `accept` đầu tiên là dừng, nên dòng `drop` cho `198.51.100.0/24` không bao giờ được chạm tới. Policy `accept` còn cho mọi cổng khác đi qua và 3306 được mở cho tất cả. Cần đảo thứ tự luật (đặt `drop` trước) và đặt `policy drop`.',
          'B': 'Không có cơ chế "cụ thể hơn thì thắng" trong netfilter; vị trí mới quyết định, nên luật chung đứng trước thắng.',
          'C': 'Policy `accept` có nghĩa gói không khớp luật nào sẽ được CHẤP NHẬN, không bị từ chối.',
          'D': 'Dòng `tcp dport 3306 accept` mở cổng 3306, không chặn nó; việc cần làm là giới hạn nguồn truy cập.'}),
    ]),
    ('Mục 7 – Phân tích log & kiểm toán', [
        ('M2 · Vị trí log · Nhận biết',
         'Log xác thực (đăng nhập SSH, sudo) nằm ở đâu trên Ubuntu và trên RHEL/Rocky?',
         ['Ubuntu/Debian là `/var/log/auth.log`; họ RHEL là `/var/log/secure`',
          'Ubuntu/Debian là `/var/log/secure`; họ RHEL là `/var/log/auth.log`',
          'Cả hai đều ghi ở `/var/log/dmesg` vì đây là log của nhân Linux dùng chung',
          'Cả hai đều ghi ở `/var/log/lastlog` dưới dạng văn bản có thể đọc bằng `cat`'],
         0,
         {'ok': 'Debian/Ubuntu lưu sự kiện xác thực ở `/var/log/auth.log`, còn họ RHEL ở `/var/log/secure`. Trên hệ dùng journal thì dùng `journalctl -u ssh` hoặc `journalctl _COMM=sshd`.',
          'B': 'Hai tên tệp này bị đảo vị trí giữa hai họ bản phân phối Debian và RHEL so với thực tế.',
          'C': '`dmesg` là bộ đệm vòng của nhân (thiết bị, driver), không ghi đăng nhập người dùng.',
          'D': '`lastlog` là tệp nhị phân ghi lần đăng nhập cuối, đọc bằng lệnh `lastlog`, không dùng `cat` được.'}),
        ('M2 · last/lastb · Nhận biết',
         'Lệnh `lastb` khác gì `last`?',
         ['`last` liệt kê đăng nhập thành công (từ `wtmp`), còn `lastb` liệt kê các lần đăng nhập thất bại (từ `btmp`)',
          '`last` liệt kê đăng nhập thất bại (từ `btmp`), còn `lastb` liệt kê đăng nhập thành công (từ `wtmp`)',
          '`last` liệt kê tiến trình đang chạy, còn `lastb` liệt kê các lần khởi động lại của máy chủ gần đây',
          '`last` hiện người đang đăng nhập ngay lúc này, còn `lastb` hiện lịch sử các lệnh bash đã gõ'],
         0,
         {'ok': '`last` đọc `/var/log/wtmp` (đăng nhập, đăng xuất, reboot); `lastb` đọc `/var/log/btmp` (đăng nhập sai) và thường cần root. Cả hai đều rất hợp để phát hiện dò mật khẩu và đăng nhập bất thường.',
          'B': 'Hai tệp nguồn bị đảo ngược: `btmp` mới chứa các lần thất bại.',
          'C': 'Tiến trình đang chạy do `ps` hiển thị; `last -x` mới liệt kê reboot; `lastb` không làm việc đó.',
          'D': 'Người đang đăng nhập hiện tại do `who`/`w` hiển thị; lịch sử lệnh nằm trong `.bash_history`, không phải `lastb`.'}),
        ('M2 · auditd · Thông hiểu',
         'Luật `auditctl -w /etc/passwd -p wa -k identity` nghĩa là gì?',
         ['Theo dõi tệp `/etc/passwd`, ghi sự kiện khi bị ghi (w) hoặc đổi thuộc tính (a), gắn khoá `identity` để `ausearch` tìm lại',
          'Ngăn mọi tiến trình ghi vào `/etc/passwd` bằng cách đặt quyền chỉ đọc, và gắn khoá `identity` cho người dùng root',
          'Sao lưu `/etc/passwd` mỗi khi tệp thay đổi vào thư mục có tên `identity` để khôi phục khi cần',
          'Quét `/etc/passwd` tìm mật khẩu yếu theo từ điển và ghi kết quả vào nhật ký với nhãn `identity`'],
         0,
         {'ok': '`-w` là đường dẫn cần theo dõi (watch), `-p wa` là các quyền cần ghi: w (write), a (attribute change), có thể thêm r và x, `-k` là khoá nhãn. Truy vấn lại bằng `ausearch -k identity -i`. Luật giám sát, không chặn.',
          'B': 'auditd chỉ ghi nhận sự kiện, không chặn; muốn ngăn sửa tệp cần quyền, `chattr +i` hay SELinux/AppArmor.',
          'C': 'auditd không sao lưu; `-k` chỉ là nhãn để lọc, không phải tên thư mục.',
          'D': 'Công cụ kiểm tra mật khẩu yếu là loại như John the Ripper; auditd không quét nội dung tệp.'}),
        ('M2 · logrotate · Thông hiểu',
         'Mục đích chính của `logrotate` trong vận hành và bảo mật?',
         ['Xoay vòng, nén và xoá log cũ theo chính sách để đĩa không đầy và log vẫn được giữ đủ thời gian cần điều tra',
          'Mã hoá log bằng khoá công khai để người dùng thường không thể đọc được nội dung trong thư mục log',
          'Gửi log theo thời gian thực sang máy chủ log tập trung bằng giao thức TLS để không bị mất dữ liệu',
          'Tự động phát hiện và chặn các địa chỉ IP đang dò mật khẩu dựa trên số lần đăng nhập sai'],
         0,
         {'ok': '`logrotate` chạy theo lịch, đổi tên log hiện tại, nén và giữ đúng số bản (`rotate 4`, `weekly`, `compress`). Cấu hình sai (giữ quá ngắn) làm mất bằng chứng; không xoay vòng làm đầy đĩa và có thể gây lỗi dịch vụ.',
          'B': '`logrotate` không mã hoá; quyền đọc log do quyền tệp (`create 640 root adm`) quyết định.',
          'C': 'Chuyển log tập trung là việc của `rsyslog` hoặc `journal-remote`; `logrotate` làm việc cục bộ theo lịch.',
          'D': 'Chặn IP là việc của `fail2ban`; `logrotate` không phân tích nội dung log.'}),
        ('M2 · Brute-force · Vận dụng',
         'Muốn thống kê các IP có nhiều lần `Failed password` nhất trong `auth.log` (IP là trường thứ 4 tính từ cuối dòng). Lệnh nào đúng?',
         ['`grep \'Failed password\' /var/log/auth.log | awk \'{print $(NF-3)}\' | sort | uniq -c | sort -rn | head`',
          '`grep \'Failed password\' /var/log/auth.log | uniq -c | sort | awk \'{print $1}\' | head`',
          '`awk \'Failed password\' /var/log/auth.log | sort -u | wc -l | head`',
          '`grep -c \'Failed password\' /var/log/auth.log | sort | uniq | awk \'{print $NF}\'`'],
         0,
         {'ok': 'Lọc dòng thất bại, `awk` lấy trường IP (`$(NF-3)`), `sort` đưa các dòng giống nhau cạnh nhau, `uniq -c` đếm, `sort -rn` xếp giảm dần. Phải `sort` trước `uniq`, vì `uniq` chỉ gộp các dòng liền kề.',
          'B': 'Dùng `uniq -c` trên cả dòng log (có thời gian khác nhau) thì không gộp được theo IP, và `awk` in số đếm thay vì địa chỉ.',
          'C': '`sort -u` loại trùng và `wc -l` chỉ đếm số dòng, không cho biết IP nào nhiều nhất.',
          'D': '`grep -c` chỉ in ra một con số tổng, nên mất hoàn toàn thông tin về từng địa chỉ IP riêng lẻ.'}),
        ('M2 · Điều tra · Phân tích',
         'Sau khi thấy `deploy` đăng nhập thành công từ IP lạ, bạn chạy:\n\n```\n$ ausearch -k identity -i -ts today\ntype=SYSCALL msg=audit(12/15/2026 23:43:12.101:771) : arch=x86_64 syscall=openat success=yes exe=/usr/sbin/useradd auid=deploy uid=root\n```\n\nKết luận đúng nhất?',
         ['`deploy` (auid là danh tính đăng nhập gốc) đã chạy `useradd` bằng quyền root và sửa `/etc/passwd`; tạo user mới sau xâm nhập, cần rà soát',
          'Chính hệ điều hành tự chạy `useradd` khi khởi động, nên hoàn toàn bình thường và hoàn toàn có thể bỏ qua',
          'Người dùng `root` đăng nhập trực tiếp bằng mật khẩu rồi sửa tệp, nên hãy dùng `chage` để đặt lại hạn mật khẩu root',
          'Tiến trình `useradd` bị lỗi quyền (`success=yes` nghĩa là bị từ chối), nên không có thay đổi nào xảy ra cả'],
         0,
         {'ok': '`auid` (audit UID) giữ nguyên danh tính lúc đăng nhập kể cả khi sau đó leo lên root bằng sudo/su, nên `auid=deploy uid=root exe=useradd` cho biết `deploy` đã tạo tài khoản. Kết hợp thời điểm 23:43, sau lần đăng nhập đáng ngờ 23:41, đây là bước duy trì truy cập. Cần khoá, xoá user lạ, kiểm tra `authorized_keys` và các sudoers.',
          'B': 'Khi hệ thống tự chạy, `auid` thường là `unset` (4294967295); ở đây `auid` là `deploy` do phiên đăng nhập thật.',
          'C': 'Giá trị `uid=root` là quyền hiện tại sau khi leo thang, còn `auid` mới cho biết ai đã đăng nhập; không có bằng chứng root đăng nhập trực tiếp.',
          'D': '`success=yes` nghĩa là lời gọi hệ thống thành công, nên `/etc/passwd` thực sự đã được mở và ghi.'}),
    ]),
    ('Mục 8 – Shell Script, tự động hoá & CIS', [
        ('M2 · Bash · Nhận biết',
         '`set -euo pipefail` ở đầu script bash có tác dụng gì?',
         ['Dừng khi một lệnh lỗi, báo lỗi khi dùng biến chưa đặt, và coi đường ống lỗi nếu bất kỳ lệnh nào trong đó lỗi',
          'Bật chế độ gỡ lỗi in từng lệnh trước khi chạy, và tắt hoàn toàn mọi thông báo lỗi để đầu ra gọn gàng',
          'Chạy script bằng quyền root, tự thêm `sudo` vào lệnh nhạy cảm và bỏ qua việc kiểm tra tệp tạm',
          'Cho phép script tiếp tục khi lệnh lỗi, đặt biến chưa khai báo thành chuỗi rỗng và bỏ qua mã thoát của ống'],
         0,
         {'ok': '`-e` thoát khi lệnh trả về khác 0; `-u` coi biến chưa đặt là lỗi (tránh `rm -rf "$DIR/"` khi `DIR` rỗng); `pipefail` làm đường ống trả mã lỗi của lệnh lỗi đầu tiên chứ không chỉ lệnh cuối. Đây là nền tảng của script an toàn.',
          'B': 'In từng lệnh là `set -x`; các tuỳ chọn trên không tắt thông báo lỗi mà làm lỗi dễ lộ ra hơn.',
          'C': '`set` không đổi người chạy; muốn quyền root phải chạy script bằng root hoặc sudo từ ngoài.',
          'D': 'Đây là hành vi mặc định (nguy hiểm) mà `-euo pipefail` sinh ra để loại bỏ, tức hoàn toàn ngược lại.'}),
        ('M2 · cron cú pháp · Nhận biết',
         'Dòng crontab `30 2 * * 1-5 /usr/local/bin/backup.sh` chạy khi nào?',
         ['02:30 mỗi ngày từ thứ Hai đến thứ Sáu',
          '02:30 vào ngày mùng 1 đến ngày mùng 5 mỗi tháng',
          '30 phút sau mỗi 2 giờ trong các ngày thứ Hai đến thứ Sáu',
          'Lúc 30 giây của giờ thứ 2 mỗi tuần, từ tháng 1 đến tháng 5'],
         0,
         {'ok': 'Năm trường là phút, giờ, ngày trong tháng, tháng, thứ trong tuần: phút 30, giờ 2, mọi ngày-tháng, thứ 1-5 (Hai đến Sáu). Dùng `crontab -l` kiểm tra, và dùng đường dẫn tuyệt đối vì môi trường cron có `PATH` ngắn.',
          'B': 'Ngày trong tháng là trường thứ ba (đang là `*`); `1-5` đứng ở trường thứ năm là thứ trong tuần.',
          'C': 'Để chạy mỗi 2 giờ cần `*/2` ở trường giờ; ở đây giờ là con số cố định `2`.',
          'D': 'Cron không có trường giây, và `1-5` là thứ trong tuần chứ không phải khoảng tháng.'}),
        ('M2 · Rủi ro script · Thông hiểu',
         'Vì sao phải viết `rm -- "$file"` với biến trong dấu nháy kép thay vì `rm $file` trong script chạy bằng quyền cao?',
         ['Nháy kép chặn việc tách từ và globbing; nếu không, tên có khoảng trắng hay ký tự `*` có thể xoá nhầm nhiều tệp ngoài ý muốn',
          'Nháy kép làm lệnh `rm` chạy nhanh hơn vì bash không cần phải phân tích biến bằng cách mở rộng chuỗi',
          'Nháy kép tự mã hoá nội dung biến để mật khẩu trong script không bị đọc được khi người khác mở xem',
          'Nháy kép buộc bash tìm lệnh `rm` ở thư mục hiện hành thay vì ở các thư mục trong biến `PATH`'],
         0,
         {'ok': 'Biến không bọc nháy sẽ bị shell tách theo khoảng trắng và mở rộng ký tự đại diện (word splitting, globbing), nên `file="a b"` biến thành hai đối số, hay `*` xoá cả thư mục. Dấu `--` còn chặn tên bắt đầu bằng `-` bị hiểu thành tuỳ chọn.',
          'B': 'Tốc độ không phải lý do; chênh lệch không đáng kể so với rủi ro an toàn.',
          'C': 'Dấu nháy không mã hoá gì; mật khẩu viết sẵn trong script vẫn đọc được.',
          'D': 'Dấu nháy không liên quan tìm lệnh; việc tìm lệnh theo `PATH`, và dùng đường dẫn tuyệt đối mới giảm rủi ro đó.'}),
        ('M2 · sysctl CIS · Thông hiểu',
         'Theo hướng dẫn CIS, vì sao nên đặt `net.ipv4.conf.all.accept_redirects = 0` và `net.ipv4.ip_forward = 0` trên máy chủ không làm router?',
         ['Máy chủ không nên chấp nhận ICMP redirect (có thể bị lừa đổi đường đi) và không nên chuyển tiếp gói giữa các mạng khi không cần',
          'Hai tham số này tăng băng thông đường truyền lên gấp đôi nên làm máy chủ phục vụ được nhiều người dùng hơn',
          'Hai tham số này bật mã hoá IPsec cho mọi gói tin để đảm bảo bí mật dữ liệu trên đường truyền',
          'Hai tham số này tắt giao thức IPv6 để tránh tấn công trong khi IPv4 vẫn được giữ nguyên hoạt động'],
         0,
         {'ok': 'Redirect giả có thể thay bảng định tuyến của máy (MITM), nên tắt `accept_redirects` (và `send_redirects` nếu không làm router). `ip_forward=0` khiến máy không bị dùng làm cầu nối vào mạng nội bộ. Đặt bền trong `/etc/sysctl.d/*.conf` và nạp bằng `sysctl --system`.',
          'B': 'Chúng không ảnh hưởng đến băng thông; mục tiêu thuần là giảm bề mặt tấn công.',
          'C': 'IPsec là cơ chế khác (strongSwan/libreswan), không do hai tham số này bật lên.',
          'D': 'Tham số `net.ipv4.*` chỉ liên quan IPv4; IPv6 dùng `net.ipv6.*`.'}),
        ('M2 · Cron an toàn · Vận dụng',
         'Cần tạo một tác vụ hệ thống chạy `/usr/local/bin/audit-ssh.sh` bằng root lúc 02:30 mỗi ngày trong `/etc/cron.d/`. Dòng và quyền nào đúng và an toàn?',
         ['`30 2 * * * root /usr/local/bin/audit-ssh.sh`, tệp thuộc root với quyền `644`, script thuộc root và không ai khác ghi được',
          '`30 2 * * * /usr/local/bin/audit-ssh.sh`, không có trường người dùng, tệp quyền `666` cho tiện sửa',
          '`2 30 * * * root audit-ssh.sh`, dùng tên lệnh ngắn và để `PATH` quyết định, script quyền `777`',
          '`30 2 * * * nobody /usr/local/bin/audit-ssh.sh`, script quyền `777` để mọi người đều chạy được'],
         0,
         {'ok': 'Tệp trong `/etc/cron.d/` cần trường người dùng (trường thứ sáu) sau 5 trường thời gian. Quyền chặt là yếu tố sống còn: tệp cron và script do root chạy mà người khác ghi được thì đó là đường leo lên root rất dễ.',
          'B': 'Thiếu trường người dùng nên dòng sẽ bị hiểu sai trong `/etc/cron.d/`, và quyền `666` cho mọi người sửa lịch của root.',
          'C': 'Giờ và phút bị đảo thành 02 phút 30 giờ (sai), dùng `PATH` ngắn dễ bị lừa lệnh, và `777` cho mọi người sửa script.',
          'D': 'Chạy bằng `nobody` không đúng yêu cầu root, và quyền `777` cho mọi người sửa nội dung script.'}),
        ('M2 · Rà soát cron · Phân tích',
         'Khi rà soát bạn thấy:\n\n```\n# ls -l /etc/cron.d/cleanup /usr/local/bin/cleanup.sh\n-rw-r--r-- 1 root root  58 Dec  1 /etc/cron.d/cleanup\n-rwxrwxrwx 1 root root 120 Dec  1 /usr/local/bin/cleanup.sh\n# cat /etc/cron.d/cleanup\n*/10 * * * * root /usr/local/bin/cleanup.sh\n```\n\nRủi ro và cách xử lý đúng?',
         ['Script root chạy mỗi 10 phút nhưng quyền `777`, nên user nào cũng chèn mã để lên root; đặt `chmod 750` rồi kiểm tra nội dung',
          'Không có rủi ro vì tệp cron thuộc root với quyền `644`; chỉ cần để nguyên cấu hình như hiện tại là đủ an toàn',
          'Rủi ro nằm ở khoảng thời gian 10 phút quá ngắn; chỉ cần đổi sang `*/30` là mọi vấn đề được giải quyết xong',
          'Rủi ro nằm ở việc dùng đường dẫn tuyệt đối; nên bỏ `/usr/local/bin/` để lệnh được tìm theo `PATH` linh hoạt hơn'],
         0,
         {'ok': 'Quyền của tệp cron chuẩn, nhưng script mà nó gọi thì ai cũng ghi được, nên một user chỉ cần thêm lệnh vào `cleanup.sh` là được root thực thi trong 10 phút tới. Sửa: chủ root, `chmod 750`; rà nội dung đã bị sửa chưa (so với bản sao hoặc `ls -l` thời gian sửa) và xem log cron.',
          'B': 'Bảo vệ tệp cron là chưa đủ: chuỗi tin cậy gồm cả chương trình mà nó gọi và thư mục chứa.',
          'C': 'Tần suất không phải gốc rễ; đổi `*/30` không bịt được lỗ hổng, chỉ làm cuộc tấn công chậm hơn chút.',
          'D': 'Dùng đường dẫn tuyệt đối là thực hành TỐT; bỏ nó mở đường cho tấn công giả lệnh qua `PATH`.'}),
    ]),
]


def build():
    return jd_lib.assemble(
        'vcsm2', 'Ôn M2', 'Ôn Module 2 – Linux For Security (Quản trị & Bảo mật hệ thống Linux)',
        'Phạm vi: thực hành Linux CLI, phân quyền, sudo/PAM, systemd, SSH hardening, firewall (iptables/nftables/ufw/firewalld), '
        'phân tích log và auditd, shell script, cron và rà soát gia cố theo CIS Benchmark.',
        PARTS, theory=THEORY,
        intro_head='Bối cảnh: **Ôn theo khoá học – Module 2**. ')
