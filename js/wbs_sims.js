/**
 * NETLAB – Interactive Simulators for Stage 6 (WBS I & II)
 * 1. routing   (wbs1_net,  li=1): Static Route / OSPF Cost & Longest Prefix Match (LPM) Tracer
 * 2. owasp     (wbs1_ddos, li=1): OWASP SQLi / XSS / LFI Live Payload, Defense & WAF Log Lab
 * 3. hardening (wbs2_os,   li=0): Linux & Windows Server CIS Hardening Interactive Auditor
 * 4. protocols (wbs2_apps, li=0): DHCP (DORA) / DNS / HTTP / NTP Step-by-Step Packet Flow
 */
(function () {
    'use strict';

    function esc(s) {
        return String(s == null ? '' : s)
            .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
    }

    // =========================================================================
    // 1. ROUTING SIMULATOR (Longest Prefix Match + AD + OSPF Cost)
    // =========================================================================
    function ipToInt(ip) {
        const p = String(ip).trim().split('.').map(Number);
        if (p.length !== 4 || p.some((n) => isNaN(n) || n < 0 || n > 255)) return null;
        return (((p[0] << 24) >>> 0) + (p[1] << 16) + (p[2] << 8) + p[3]) >>> 0;
    }

    function cidrMatch(ipInt, netStr) {
        const [net, plenStr] = netStr.split('/');
        const plen = Number(plenStr);
        const netInt = ipToInt(net);
        if (netInt === null) return false;
        const mask = plen === 0 ? 0 : (0xffffffff << (32 - plen)) >>> 0;
        return (ipInt & mask) === (netInt & mask);
    }

    function mountRouting(container) {
        const state = {
            dstIp: '10.10.20.55',
            topLinkDown: false,
            topLinkBw: 1000 // Mbps (Cost = 100/BW or 1000/BW, here RefBW = 1000 Mbps -> 1G=1, 100M=10)
        };

        const PRESETS = [
            { ip: '10.10.20.55', hint: 'LPM /26 thắng /24' },
            { ip: '10.10.20.200', hint: 'Khớp /24 (OSPF)' },
            { ip: '10.10.99.5', hint: 'Khớp /16 (Static AD=1)' },
            { ip: '8.8.8.8', hint: 'Default Route 0.0.0.0/0' }
        ];

        function buildRoutes() {
            const topCost = state.topLinkBw === 1000 ? 1 : 10;
            const botCost = 10; // 100 Mbps link
            const routes = [
                { id: 'r1', code: 'C', net: '10.10.10.0/24', plen: 24, ad: 0, metric: 0, nh: 'Directly connected', iface: 'Gi0/0', path: 'local', active: true },
                { id: 'r2', code: 'S', net: '10.10.20.0/26', plen: 26, ad: 1, metric: 0, nh: '172.16.1.2 (R2)', iface: 'Gi0/1', path: 'top', active: !state.topLinkDown },
                { id: 'r3', code: 'O', net: '10.10.20.0/24', plen: 24, ad: 110, metric: topCost + 1, nh: '172.16.1.2 (R2)', iface: 'Gi0/1', path: 'top', active: !state.topLinkDown },
                { id: 'r4', code: 'O', net: '10.10.20.0/24', plen: 24, ad: 110, metric: botCost + 1, nh: '172.16.2.2 (R3)', iface: 'Gi0/2', path: 'bot', active: true },
                { id: 'r5', code: 'S', net: '10.10.0.0/16', plen: 16, ad: 1, metric: 0, nh: '172.16.2.2 (R3)', iface: 'Gi0/2', path: 'bot', active: true },
                { id: 'r6', code: 'S*', net: '0.0.0.0/0', plen: 0, ad: 1, metric: 0, nh: '203.0.113.1 (ISP)', iface: 'Gi0/3', path: 'isp', active: true }
            ];
            return routes;
        }

        function lookup(ipStr, routes) {
            const ipInt = ipToInt(ipStr);
            if (ipInt === null) return { error: 'Địa chỉ IPv4 không hợp lệ (vd: 10.10.20.55)' };
            const active = routes.filter((r) => r.active && cidrMatch(ipInt, r.net));
            if (!active.length) return { winner: null, matches: [] };
            active.sort((a, b) => (b.plen - a.plen) || (a.ad - b.ad) || (a.metric - b.metric));
            const winner = active[0];
            let reason = `Khớp tiền tố dài nhất (Longest Prefix Match: /${winner.plen})`;
            if (active.length > 1 && active[1].plen === winner.plen) {
                if (active[1].ad !== winner.ad) reason += ` → cùng /${winner.plen}, chọn AD nhỏ hơn (${winner.ad} < ${active[1].ad})`;
                else reason += ` → cùng /${winner.plen} & AD=${winner.ad}, chọn OSPF Cost nhỏ hơn (${winner.metric} < ${active[1].metric})`;
            }
            return { winner, matches: active, reason };
        }

        function render() {
            const routes = buildRoutes();
            const res = lookup(state.dstIp, routes);
            const win = res.winner;
            const p = win ? win.path : '';
            const topCost = state.topLinkBw === 1000 ? 1 : 10;

            const svg = `<svg viewBox="0 0 720 190" class="w-full h-auto block select-none">
                <!-- R1 -> R2 (Top) -->
                <line x1="130" y1="95" x2="295" y2="42" stroke="${state.topLinkDown ? '#f43f5e' : (p === 'top' ? '#22d3ee' : '#334155')}" stroke-width="${p === 'top' ? 3.5 : 2}" stroke-dasharray="${state.topLinkDown ? '5,5' : (p === 'top' ? '8,5' : '')}" class="${p === 'top' && !state.topLinkDown ? 'ddos-flow' : ''}"/>
                <text x="200" y="54" font-family="JetBrains Mono,monospace" font-size="10" fill="${state.topLinkDown ? '#fda4af' : '#94a3b8'}" text-anchor="middle">${state.topLinkDown ? '✕ LINK DOWN' : `${state.topLinkBw}Mbps (Cost ${topCost})`}</text>

                <!-- R2 -> Server -->
                <line x1="405" y1="42" x2="575" y2="95" stroke="${state.topLinkDown ? '#334155' : (p === 'top' ? '#22d3ee' : '#334155')}" stroke-width="${p === 'top' ? 3.5 : 2}" stroke-dasharray="${p === 'top' ? '8,5' : ''}" class="${p === 'top' ? 'ddos-flow' : ''}"/>

                <!-- R1 -> R3 (Bottom) -->
                <line x1="130" y1="95" x2="295" y2="148" stroke="${p === 'bot' ? '#10b981' : '#334155'}" stroke-width="${p === 'bot' ? 3.5 : 2}" stroke-dasharray="${p === 'bot' ? '8,5' : ''}" class="${p === 'bot' ? 'ddos-flow' : ''}"/>
                <text x="200" y="140" font-family="JetBrains Mono,monospace" font-size="10" fill="#94a3b8" text-anchor="middle">100Mbps (Cost 10)</text>

                <!-- R3 -> Server -->
                <line x1="405" y1="148" x2="575" y2="95" stroke="${p === 'bot' ? '#10b981' : '#334155'}" stroke-width="${p === 'bot' ? 3.5 : 2}" stroke-dasharray="${p === 'bot' ? '8,5' : ''}" class="${p === 'bot' ? 'ddos-flow' : ''}"/>

                <!-- R1 -> ISP (Default) -->
                <line x1="75" y1="130" x2="75" y2="165" stroke="${p === 'isp' ? '#f59e0b' : '#334155'}" stroke-width="${p === 'isp' ? 3.5 : 1.8}"/>
                <text x="128" y="175" font-family="JetBrains Mono,monospace" font-size="10" fill="${p === 'isp' ? '#fbbf24' : '#64748b'}">0.0.0.0/0 → ISP</text>

                <!-- Nodes -->
                <rect x="20" y="65" width="110" height="60" rx="10" fill="#111c33" stroke="#38bdf8" stroke-width="2"/>
                <text x="75" y="90" text-anchor="middle" font-size="12" font-weight="800" fill="#f1f5f9">R1 (Core)</text>
                <text x="75" y="108" text-anchor="middle" font-family="JetBrains Mono,monospace" font-size="9.5" fill="#38bdf8">Lookup Router</text>

                <rect x="295" y="16" width="110" height="52" rx="10" fill="#111c33" stroke="${p === 'top' ? '#22d3ee' : '#334155'}" stroke-width="1.8"/>
                <text x="350" y="39" text-anchor="middle" font-size="11.5" font-weight="700" fill="#f1f5f9">R2 (Nhánh trên)</text>
                <text x="350" y="55" text-anchor="middle" font-family="JetBrains Mono,monospace" font-size="9.5" fill="#94a3b8">172.16.1.2</text>

                <rect x="295" y="122" width="110" height="52" rx="10" fill="#111c33" stroke="${p === 'bot' ? '#10b981' : '#334155'}" stroke-width="1.8"/>
                <text x="350" y="145" text-anchor="middle" font-size="11.5" font-weight="700" fill="#f1f5f9">R3 (Nhánh dưới)</text>
                <text x="350" y="161" text-anchor="middle" font-family="JetBrains Mono,monospace" font-size="9.5" fill="#94a3b8">172.16.2.2</text>

                <rect x="575" y="65" width="125" height="60" rx="10" fill="#111c33" stroke="${win ? '#10b981' : '#334155'}" stroke-width="2"/>
                <text x="637" y="90" text-anchor="middle" font-size="11.5" font-weight="700" fill="#f1f5f9">Target Subnet</text>
                <text x="637" y="108" text-anchor="middle" font-family="JetBrains Mono,monospace" font-size="9.5" fill="#34d399">10.10.20.0/24</text>
            </svg>`;

            const rows = routes.map((r) => {
                const isWin = win && win.id === r.id;
                const isMatch = res.matches && res.matches.some((m) => m.id === r.id);
                return `<tr class="${!r.active ? 'opacity-40 line-through' : ''} ${isWin ? 'bg-cyan-500/20 text-cyan-100 font-bold' : isMatch ? 'bg-slate-800/40 text-slate-200' : 'text-slate-400'}">
                    <td class="font-mono font-bold text-cyan-300">${r.code}</td>
                    <td class="font-mono">${r.net}</td>
                    <td class="font-mono text-center">[${r.ad}/${r.metric}]</td>
                    <td class="font-mono">${r.nh}</td>
                    <td class="font-mono">${r.iface}</td>
                    <td class="text-xs">${!r.active ? 'DOWN' : isWin ? '✅ CHỌN' : isMatch ? 'Khớp (thua)' : '—'}</td>
                </tr>`;
            }).join('');

            container.innerHTML = `
            <div class="rounded-2xl border border-cyan-500/35 bg-slate-950/80 p-4 space-y-3">
                <div class="flex flex-wrap items-center justify-between gap-2">
                    <div>
                        <div class="text-xs font-mono uppercase tracking-wider text-cyan-400 font-bold">🧭 Interactive Simulator · Tra bảng định tuyến (LPM, AD &amp; OSPF Cost)</div>
                        <div class="text-xs text-slate-400">Nhập IP đích hoặc bấm giả lập đứt cáp nhánh trên để xem R1 quyết định đẩy gói tin đi đường nào.</div>
                    </div>
                    <div class="flex flex-wrap gap-1.5">
                        <button type="button" class="text-xs px-2.5 py-1 rounded-lg border font-semibold ${state.topLinkDown ? 'bg-rose-500/20 text-rose-300 border-rose-500/50' : 'bg-slate-900 text-slate-300 border-slate-700'}" data-rt-act="toggle-down">
                            ${state.topLinkDown ? '🔌 Khôi phục link R1–R2' : '✂️ Giả lập đứt link R1–R2'}
                        </button>
                        <button type="button" class="btn-secondary text-xs py-1 px-2.5" data-rt-act="toggle-bw">
                            ⚡ R1–R2: ${state.topLinkBw} Mbps
                        </button>
                    </div>
                </div>

                <div class="flex flex-wrap items-center gap-2">
                    <label class="text-xs text-slate-300 font-semibold">IP Đích:</label>
                    <input id="rt-ip-in" type="text" value="${esc(state.dstIp)}" class="w-40 bg-slate-900 border border-slate-700 rounded-lg px-2.5 py-1 text-xs font-mono text-cyan-200 focus:outline-none focus:border-cyan-400" />
                    <div class="flex flex-wrap gap-1.5">
                        ${PRESETS.map((pr) => `<button type="button" class="text-[11px] px-2 py-1 rounded-md border ${state.dstIp === pr.ip ? 'bg-cyan-500/20 text-cyan-200 border-cyan-500/50' : 'bg-slate-900 text-slate-400 border-slate-800 hover:text-slate-200'}" data-rt-ip="${pr.ip}">${pr.ip} <span class="opacity-70">(${pr.hint})</span></button>`).join('')}
                    </div>
                </div>

                <div class="rounded-xl bg-[#090f1d] border border-slate-800 p-2">${svg}</div>

                ${res.error
                    ? `<div class="text-xs text-rose-300 bg-rose-950/40 border border-rose-500/40 rounded-lg px-3 py-2">⚠️ ${esc(res.error)}</div>`
                    : win
                        ? `<div class="text-xs text-emerald-200 bg-emerald-950/35 border border-emerald-500/40 rounded-lg px-3 py-2">🎯 <b>Quyết định của R1 cho ${esc(state.dstIp)}:</b> đẩy qua <code>${win.nh}</code> (${win.iface}) theo route <code>${win.code} ${win.net}</code> — ${esc(res.reason)}.</div>`
                        : `<div class="text-xs text-amber-300">Không có route khớp → gói tin bị Drop (ICMP Network Unreachable).</div>`
                }

                <div class="overflow-x-auto rounded-xl border border-slate-800">
                    <table class="w-full text-xs ddos-pkt-tbl">
                        <thead class="bg-slate-900 text-slate-400 text-left"><tr><th>Code</th><th>Network / Prefix</th><th class="text-center">[AD/Metric]</th><th>Next-Hop</th><th>Out</th><th>Kết quả</th></tr></thead>
                        <tbody>${rows}</tbody>
                    </table>
                </div>
            </div>`;
        }

        if (!container.dataset.rtBound) {
            container.dataset.rtBound = '1';
            container.addEventListener('click', (e) => {
                const ipBtn = e.target.closest('[data-rt-ip]');
                if (ipBtn) { state.dstIp = ipBtn.dataset.rtIp; render(); return; }
                const act = e.target.closest('[data-rt-act]');
                if (act) {
                    if (act.dataset.rtAct === 'toggle-down') state.topLinkDown = !state.topLinkDown;
                    if (act.dataset.rtAct === 'toggle-bw') state.topLinkBw = state.topLinkBw === 1000 ? 100 : 1000;
                    render();
                }
            });
            container.addEventListener('input', (e) => {
                if (e.target && e.target.id === 'rt-ip-in') {
                    state.dstIp = e.target.value;
                    render();
                    const inp = document.getElementById('rt-ip-in');
                    if (inp) { inp.focus(); inp.setSelectionRange(inp.value.length, inp.value.length); }
                }
            });
        }
        render();
    }

    // =========================================================================
    // 2. OWASP TOP 10 SIMULATOR (Red-Team Black-Box Recon + Mini-Browser + Blue-Team Log)
    // =========================================================================
    function mountOwasp(container) {
        const MODES = {
            sqli: {
                label: '💉 SQL Injection',
                urlBase: 'https://shop.netlab.local/login',
                steps: [
                    { id: 's1', name: '1. Dò lỗi dấu nháy (\')', payload: "admin'", signal: 'Gửi 1 dấu nháy đơn → nếu trang báo HTTP 500 hoặc lộ "SQL syntax error", gần như chắc chắn đầu vào đang bị nối thẳng vào câu SQL.' },
                    { id: 's2', name: '2. Dò Time-based (SLEEP)', payload: "' AND SLEEP(5) --", signal: 'Khi web tắt thông báo lỗi (Blind SQLi), pentester thử SLEEP(5): nếu Response Time nhảy từ ~40ms lên ~5020ms ⇒ DB đã thực thi lệnh!' },
                    { id: 's3', name: '3. PoC Bypass Login', payload: "' OR 1=1 --", signal: 'Biến mệnh đề WHERE thành luôn đúng (TRUE) → trình duyệt tự động đăng nhập vào tài khoản đầu tiên (Admin) mà không cần mật khẩu.' }
                ],
                defenseName: 'Prepared Statements (Parameterized Query)',
                build(payload, safe) {
                    const isQuoteErr = /^[^']*'$/.test(payload.trim());
                    const isSleep = /sleep\s*\(/i.test(payload);
                    const isBypass = /('|--|\bor\b\s+1\s*=\s*1|union|select)/i.test(payload) && !isQuoteErr && !isSleep;
                    const isAtk = isQuoteErr || isSleep || isBypass;

                    let status = '200 OK', statusCls = 'ok', ms = 38;
                    let browserHtml = '';
                    let attackerNote = 'Đầu vào bình thường — không có dấu hiệu bất thường trong phản hồi.';

                    if (safe) {
                        status = isAtk ? '401 Unauthorized' : '401 Unauthorized';
                        statusCls = 'warn';
                        ms = 34;
                        browserHtml = `<div class="p-3 rounded-lg bg-slate-900 border border-slate-700 space-y-2">
                            <div class="text-xs font-bold text-slate-200">🛒 ShopNetLab — Đăng nhập</div>
                            <div class="text-xs px-2.5 py-1.5 rounded bg-slate-800 text-amber-300 border border-amber-500/30">Sai tên đăng nhập hoặc mật khẩu.</div>
                            <div class="text-[11px] text-slate-400">Không lộ lỗi SQL, không bị trễ thời gian, không bypass được.</div>
                        </div>`;
                        attackerNote = isAtk
                            ? '🛡️ Đã vá bằng Prepared Statement: ký tự đặc biệt chỉ được coi là chuỗi dữ liệu thuần → Attacker không thấy lỗi SQL, không trễ SLEEP, không thể khai thác.'
                            : attackerNote;
                    } else if (isQuoteErr) {
                        status = '500 Internal Server Error';
                        statusCls = 'bad';
                        ms = 49;
                        browserHtml = `<div class="p-3 rounded-lg bg-rose-950/40 border border-rose-500/50 space-y-1.5 font-mono text-[11.5px]">
                            <div class="text-rose-300 font-bold">⚠️ Fatal error: Uncaught mysqli_sql_exception</div>
                            <div class="text-rose-200">You have an error in your SQL syntax; check the manual that corresponds to your MySQL server version for the right syntax to use near <b>''' AND pass = '123''</b> at line 1</div>
                            <div class="text-slate-400">in /var/www/shop/api/login.php on line 24</div>
                        </div>`;
                        attackerNote = '🎯 DẤU HIỆU LỘ LỖI (Error-based): Chỉ cần thêm 1 dấu nháy đơn (\') mà trang vỡ HTTP 500 + lộ tên DBMS (MySQL) ⇒ xác nhận dính SQL Injection!';
                    } else if (isSleep) {
                        status = '200 OK (Delayed!)';
                        statusCls = 'bad';
                        ms = 5024;
                        browserHtml = `<div class="p-3 rounded-lg bg-amber-950/30 border border-amber-500/50 space-y-1.5">
                            <div class="text-xs font-bold text-amber-300">⏱️ Trang web phản hồi chậm bất thường: 5.024 ms!</div>
                            <div class="text-xs text-slate-300">Sai tên đăng nhập hoặc mật khẩu.</div>
                        </div>`;
                        attackerNote = '🎯 DẤU HIỆU THỜI GIAN (Time-based Blind): Dù giao diện không in lỗi SQL, thời gian phản hồi tăng đúng 5 giây khớp lệnh SLEEP(5) ⇒ xác nhận dính Blind SQLi!';
                    } else if (isBypass) {
                        status = '200 OK (Logged in!)';
                        statusCls = 'bad';
                        ms = 44;
                        browserHtml = `<div class="p-3 rounded-lg bg-rose-950/35 border border-rose-500/50 space-y-1.5">
                            <div class="flex items-center justify-between"><span class="text-xs font-bold text-rose-300">🚨 ShopNetLab — ADMIN DASHBOARD</span><span class="text-[10px] font-mono px-1.5 py-0.5 rounded bg-rose-500/25 text-rose-200">role: SUPERADMIN</span></div>
                            <div class="text-xs text-slate-200">Xin chào, <b>admin</b>! Tổng doanh thu: <b>4.280.000.000đ</b> · Danh sách 12.400 khách hàng...</div>
                        </div>`;
                        attackerNote = '🚨 KHAI THÁC THÀNH CÔNG: Đăng nhập thẳng vào tài khoản Admin đầu tiên trong bảng users mà không cần mật khẩu.';
                    } else {
                        browserHtml = `<div class="p-3 rounded-lg bg-slate-900 border border-slate-700 text-xs text-slate-300">🛒 ShopNetLab — Sai tên đăng nhập hoặc mật khẩu.</div>`;
                    }

                    const req = `POST /api/login HTTP/1.1\nHost: shop.netlab.local\nContent-Type: application/x-www-form-urlencoded\n\nusername=${payload}&password=123`;
                    const backend = safe
                        ? `// Prepared Statement (An toàn):\nSELECT id, role FROM users WHERE username = ? AND pass = ?\n  Bind[1] = "${payload}" → 0 rows`
                        : `// Ghép chuỗi trực tiếp (LỖI):\nSELECT id, role FROM users WHERE username = '${payload}' AND pass = '123'`;
                    const log = `198.51.100.22 - - "POST /api/login HTTP/1.1" ${status.split(' ')[0]} (${ms}ms)\n` +
                        (isAtk ? `[ModSecurity WAF] id "942100" SQLi Detected — Matched "${payload}" -> ${safe ? 'BLOCKED' : 'DETECT-ONLY (LEAKED!)'}` : '[ModSecurity WAF] Clean request.');
                    return { url: 'https://shop.netlab.local/login', status, statusCls, ms, browserHtml, attackerNote, req, backend, log, compromised: isAtk && !safe };
                }
            },
            xss: {
                label: '⚡ XSS (Cross-Site Scripting)',
                urlBase: 'https://portal.netlab.local/search?q=',
                steps: [
                    { id: 'x1', name: '1. Dò phản xạ (Canary)', payload: 'netlab_probe_123', signal: 'Nhập chuỗi duy nhất rồi View Source (Ctrl+U) xem nó có xuất hiện lại trong HTML hay không và nằm ở vị trí nào.' },
                    { id: 'x2', name: '2. Dò ký tự HTML (<b>)', payload: '<b>IN_DAM_TEST</b>', signal: 'Thử chèn thẻ HTML vô hại <b>...</b>: nếu chữ hiện IN ĐẬM trên web thay vì in nguyên văn "<b>..." ⇒ web KHÔNG mã hóa ký tự < >!' },
                    { id: 'x3', name: '3. PoC chạy JavaScript', payload: `<img src=x onerror="alert('XSS: '+document.cookie)">`, signal: 'Chèn sự kiện JS (onerror / <script>) → trình duyệt thực thi mã độc ngay trong phiên của người xem.' }
                ],
                defenseName: 'HTML Output Encoding + HttpOnly Cookie + CSP',
                build(payload, safe) {
                    const isHtml = /<[a-z!/]/i.test(payload);
                    const isJs = /(<script|onerror|onload|javascript:)/i.test(payload);
                    const isAtk = isHtml || isJs;
                    let status = '200 OK', statusCls = 'ok', ms = 29;
                    let browserHtml = '';
                    let attackerNote = '🔍 Bước dò phản xạ: chuỗi xuất hiện lại trong HTML tại <p>Kết quả cho: ... </p> → có thể thử tiếp thẻ HTML.';

                    if (safe) {
                        status = isJs ? '200 OK (Encoded)' : '200 OK';
                        browserHtml = `<div class="p-3 rounded-lg bg-slate-900 border border-slate-700 space-y-1.5 text-xs">
                            <div class="font-bold text-slate-200">🔎 Portal Search</div>
                            <div class="text-slate-300">Kết quả tìm kiếm cho: <code class="text-emerald-300">${esc(payload)}</code></div>
                            <div class="text-[11px] text-slate-400">View Source: <code>&amp;lt;...&amp;gt;</code> (Đã encode an toàn, không thực thi thẻ HTML/JS).</div>
                        </div>`;
                        attackerNote = isAtk
                            ? '🛡️ Đã vá: Trình duyệt in nguyên văn ký tự < > (đã chuyển thành &lt; &gt;), không render thẻ HTML và không chạy được JS.'
                            : attackerNote;
                    } else if (isJs) {
                        status = '200 OK (JS Executed!)';
                        statusCls = 'bad';
                        browserHtml = `<div class="p-3 rounded-lg bg-rose-950/35 border border-rose-500/50 space-y-2">
                            <div class="text-xs font-bold text-slate-200">🔎 Portal Search</div>
                            <div class="rounded-lg bg-slate-950 border border-amber-400/70 p-2.5 shadow-lg space-y-1">
                                <div class="text-[11px] font-bold text-amber-300">💬 Browser Alert Popup (JavaScript Executed!)</div>
                                <div class="text-xs font-mono text-rose-200">XSS: session=eyJhbGciOiJIUzI1NiJ9.admin_token</div>
                            </div>
                        </div>`;
                        attackerNote = '🚨 KHAI THÁC THÀNH CÔNG: Mã JavaScript chạy trực tiếp trong trình duyệt nạn nhân và đọc được document.cookie (vì thiếu HttpOnly + thiếu Output Encoding).';
                    } else if (isHtml) {
                        status = '200 OK (HTML Injected!)';
                        statusCls = 'bad';
                        browserHtml = `<div class="p-3 rounded-lg bg-amber-950/30 border border-amber-500/50 space-y-1.5 text-xs">
                            <div class="font-bold text-slate-200">🔎 Portal Search</div>
                            <div class="text-slate-200">Kết quả tìm kiếm cho: <b class="text-amber-300 underline">IN_DAM_TEST</b></div>
                            <div class="text-[11px] font-mono text-amber-200">View Source: &lt;p&gt;Kết quả cho: &lt;b&gt;IN_DAM_TEST&lt;/b&gt;&lt;/p&gt;</div>
                        </div>`;
                        attackerNote = '🎯 DẤU HIỆU NHẬN BIẾT: Thẻ <b> được trình duyệt render thành chữ in đậm thật (không bị escape thành &lt;b&gt;) ⇒ web chắc chắn dính HTML Injection / XSS!';
                    } else {
                        browserHtml = `<div class="p-3 rounded-lg bg-slate-900 border border-slate-700 space-y-1 text-xs">
                            <div class="font-bold text-slate-200">🔎 Portal Search</div>
                            <div class="text-slate-300">Kết quả tìm kiếm cho: <span class="text-cyan-300">${esc(payload)}</span></div>
                            <div class="text-[11px] font-mono text-slate-400">View Source: &lt;p&gt;Kết quả cho: ${esc(payload)}&lt;/p&gt; ← phản xạ trực tiếp!</div>
                        </div>`;
                    }

                    const req = `GET /search?q=${encodeURIComponent(payload)} HTTP/1.1\nHost: portal.netlab.local\nCookie: session=eyJhbGci...`;
                    const backend = safe
                        ? `// Output Encoded + HttpOnly + CSP:\n<p>Kết quả cho: ${esc(payload)}</p>`
                        : `// In thẳng vào HTML (LỖI):\n<p>Kết quả cho: ${payload}</p>`;
                    const log = `198.51.100.35 - - "GET /search?q=${encodeURIComponent(payload)} HTTP/1.1" 200\n` +
                        (isJs ? `[ModSecurity WAF] id "941100" XSS Detected -> ${safe ? 'BLOCKED' : 'BYPASSED!'}` : '[ModSecurity WAF] No XSS rule triggered.');
                    return { url: `https://portal.netlab.local/search?q=${payload}`, status, statusCls, ms, browserHtml, attackerNote, req, backend, log, compromised: isAtk && !safe };
                }
            },
            lfi: {
                label: '📂 LFI / Path Traversal',
                urlBase: 'https://docs.netlab.local/view?file=',
                steps: [
                    { id: 'f1', name: '1. Quan sát URL (?file=...)', payload: 'guide.pdf', signal: 'Recon bề mặt tấn công: thấy tham số truyền tên file trực tiếp (?file=, ?page=, ?doc=) → mục tiêu nghi vấn hàng đầu cho LFI/Path Traversal.' },
                    { id: 'f2', name: '2. Dò tên file không tồn tại', payload: 'khong_ton_tai_xyz', signal: 'Nhập tên file rác để xem server có lộ đường dẫn thư mục thật (/var/www/uploads/...) hay không.' },
                    { id: 'f3', name: '3. PoC leo thư mục (../)', payload: '../../../../etc/passwd', signal: 'Dùng chuỗi ../ thoát khỏi thư mục uploads để đọc file cấu hình hệ thống /etc/passwd.' }
                ],
                defenseName: 'Strict Allowlist + basename()',
                build(payload, safe) {
                    const isDotDot = /(\.\.\/|\.\.\\|\/etc\/passwd|win\.ini)/i.test(payload);
                    const isProbeBad = payload.trim() !== 'guide.pdf' && !isDotDot;
                    let status = '200 OK', statusCls = 'ok', ms = 31;
                    let browserHtml = '';
                    let attackerNote = '👀 Recon: Tham số ?file=guide.pdf rất có thể được ghép trực tiếp vào hàm mở file trên server. Hãy thử bước 2!';

                    if (safe) {
                        status = payload.trim() === 'guide.pdf' ? '200 OK' : '400 Bad Request';
                        statusCls = payload.trim() === 'guide.pdf' ? 'ok' : 'warn';
                        browserHtml = payload.trim() === 'guide.pdf'
                            ? `<div class="p-3 rounded-lg bg-slate-900 border border-slate-700 text-xs text-slate-200">📄 Đang hiển thị tài liệu hợp lệ: <b>guide.pdf</b></div>`
                            : `<div class="p-3 rounded-lg bg-slate-900 border border-slate-700 text-xs text-amber-300">400 Bad Request — Tài liệu không nằm trong danh sách cho phép (Allowlist).</div>`;
                        attackerNote = payload.trim() !== 'guide.pdf'
                            ? '🛡️ Đã vá bằng Allowlist: mọi đường dẫn lạ hoặc ../ đều bị chặn ngay, không lộ đường dẫn thật của server.'
                            : attackerNote;
                    } else if (isDotDot) {
                        status = '200 OK (File Leaked!)';
                        statusCls = 'bad';
                        browserHtml = `<div class="p-3 rounded-lg bg-rose-950/35 border border-rose-500/50 font-mono text-[11px] text-rose-200 space-y-0.5">
                            <div class="font-bold text-rose-300 mb-1">🚨 Nội dung file /etc/passwd hiển thị ngay trên trình duyệt:</div>
                            <div>root:x:0:0:root:/root:/bin/bash</div>
                            <div>daemon:x:1:1:daemon:/usr/sbin:/usr/sbin/nologin</div>
                            <div>www-data:x:33:33:www-data:/var/www:/usr/sbin/nologin</div>
                            <div>deploy:x:1000:1000:Deploy User:/home/deploy:/bin/bash</div>
                        </div>`;
                        attackerNote = '🚨 KHAI THÁC THÀNH CÔNG: Đọc được toàn bộ danh sách user hệ thống (/etc/passwd), từ đó có thể đọc tiếp .env, SSH key hoặc log để leo lên RCE!';
                    } else if (isProbeBad) {
                        status = '500 Internal Server Error';
                        statusCls = 'bad';
                        browserHtml = `<div class="p-3 rounded-lg bg-amber-950/35 border border-amber-500/50 font-mono text-[11px] text-amber-200">
                            ⚠️ Warning: file_get_contents(/var/www/html/uploads/${esc(payload)}): Failed to open stream: No such file or directory
                        </div>`;
                        attackerNote = '🎯 DẤU HIỆU NHẬN BIẾT: Lỗi trả về lộ nguyên đường dẫn tuyệt đối Linux (/var/www/html/uploads/ = sâu 4 cấp) ⇒ Attacker biết chính xác cần dùng 4 lần ../ để về gốc /!';
                    } else {
                        browserHtml = `<div class="p-3 rounded-lg bg-slate-900 border border-slate-700 text-xs text-slate-200">📄 <b>Docs Portal</b> — Đang xem: <code class="text-cyan-300">guide.pdf</code> (Hướng dẫn sử dụng nội bộ...)</div>`;
                    }

                    const req = `GET /view?file=${payload} HTTP/1.1\nHost: docs.netlab.local`;
                    const backend = safe
                        ? `// Allowlist (An toàn):\nconst ALLOWED = { 'guide.pdf': '/safe/guide.pdf' };\nif (!ALLOWED[file]) return 400;`
                        : `// Nối đường dẫn trực tiếp (LỖI):\nfile_get_contents('/var/www/html/uploads/' . '${payload}')`;
                    const log = `198.51.100.49 - - "GET /view?file=${payload} HTTP/1.1" ${status.split(' ')[0]}\n` +
                        (isDotDot ? `[ModSecurity WAF] id "930100" Path Traversal (/../) -> ${safe ? 'BLOCKED' : 'FILE LEAKED!'}` : '[ModSecurity WAF] No traversal alert.');
                    return { url: `https://docs.netlab.local/view?file=${payload}`, status, statusCls, ms, browserHtml, attackerNote, req, backend, log, compromised: (isDotDot || isProbeBad) && !safe };
                }
            }
        };

        const state = { mode: 'sqli', stepIdx: 0, payload: MODES.sqli.steps[0].payload, safe: false };

        function render() {
            const m = MODES[state.mode];
            const out = m.build(state.payload, state.safe);
            const stBadge = out.statusCls === 'bad'
                ? 'bg-rose-500/20 text-rose-300 border-rose-500/50'
                : out.statusCls === 'warn'
                    ? 'bg-amber-500/20 text-amber-300 border-amber-500/45'
                    : 'bg-emerald-500/20 text-emerald-300 border-emerald-500/45';

            container.innerHTML = `
            <div class="rounded-2xl border border-violet-500/35 bg-slate-950/80 p-4 space-y-3">
                <div class="flex flex-wrap items-center justify-between gap-2">
                    <div>
                        <div class="text-xs font-mono uppercase tracking-wider text-violet-300 font-bold">🧪 Interactive Lab · Góc nhìn Attacker (Trình duyệt thực tế) ↔ Blue Team</div>
                        <div class="text-xs text-slate-400">Đi theo 3 bước dò thực tế của Pentester để thấy dấu hiệu lộ lỗi trên trình duyệt, sau đó đối chiếu với tầng Backend &amp; WAF Log.</div>
                    </div>
                    <button type="button" class="text-xs py-1 px-3 rounded-lg font-bold border ${state.safe ? 'bg-emerald-500/20 text-emerald-300 border-emerald-500/50' : 'bg-rose-500/15 text-rose-300 border-rose-500/45'}" data-ow-act="toggle-safe">
                        ${state.safe ? '🛡️ Trạng thái: ĐÃ VÁ (' + m.defenseName.split(' ')[0] + ')' : '⚠️ Trạng thái: CHƯA VÁ (Vulnerable)'}
                    </button>
                </div>

                <!-- Vulnerability tabs -->
                <div class="flex flex-wrap gap-1.5">
                    ${Object.entries(MODES).map(([k, v]) => `<button type="button" class="ddos-sc-btn ${state.mode === k ? 'active' : ''}" data-ow-mode="${k}">${v.label}</button>`).join('')}
                </div>

                <!-- Real-world Black-box Probing Steps -->
                <div class="space-y-1.5">
                    <div class="text-[11px] font-mono uppercase text-rose-300 font-bold">🔴 Quy trình dò nhận biết ngoài thực tế (bấm từng bước):</div>
                    <div class="flex flex-wrap gap-1.5">
                        ${m.steps.map((s, idx) => `<button type="button" class="text-xs px-2.5 py-1.5 rounded-lg border font-semibold transition-all ${state.stepIdx === idx ? 'bg-rose-500/20 text-rose-200 border-rose-400/70' : 'bg-slate-900 text-slate-300 border-slate-800 hover:border-slate-600'}" data-ow-step="${idx}">${esc(s.name)}</button>`).join('')}
                    </div>
                </div>

                <!-- Editable payload input -->
                <div class="flex flex-wrap items-center gap-2">
                    <label class="text-xs font-semibold text-slate-300">Input / Payload:</label>
                    <input id="ow-payload-in" type="text" value="${esc(state.payload)}" class="flex-1 min-w-[220px] bg-slate-900 border border-slate-700 rounded-lg px-2.5 py-1.5 text-xs font-mono text-amber-200 focus:outline-none focus:border-cyan-400" />
                </div>

                <!-- REALISTIC MINI-BROWSER (What Attacker / User ACTUALLY sees) -->
                <div class="rounded-xl border border-slate-700/80 bg-[#0b1222] overflow-hidden">
                    <div class="flex flex-wrap items-center gap-2 px-3 py-2 bg-slate-900 border-b border-slate-800">
                        <div class="flex items-center gap-1.5 shrink-0">
                            <span class="w-2.5 h-2.5 rounded-full bg-rose-500/80"></span>
                            <span class="w-2.5 h-2.5 rounded-full bg-amber-400/80"></span>
                            <span class="w-2.5 h-2.5 rounded-full bg-emerald-400/80"></span>
                        </div>
                        <div class="flex-1 min-w-[180px] px-2.5 py-1 rounded-md bg-slate-950 border border-slate-800 font-mono text-[11px] text-slate-300 truncate">🔒 ${esc(out.url)}</div>
                        <span class="text-[11px] font-mono font-bold px-2 py-0.5 rounded border ${stBadge}">${esc(out.status)}</span>
                        <span class="text-[11px] font-mono ${out.ms > 2000 ? 'text-amber-300 font-bold' : 'text-slate-400'}">⏱ ${out.ms} ms</span>
                    </div>
                    <div class="p-3 space-y-2.5">
                        ${out.browserHtml}
                        <div class="text-xs rounded-lg px-3 py-2 border ${out.compromised ? 'bg-rose-950/30 border-rose-500/40 text-rose-100' : 'bg-slate-900/80 border-slate-800 text-slate-300'}">
                            ${esc(out.attackerNote)}
                        </div>
                    </div>
                </div>

                <!-- Blue Team Side-by-Side (Backend + WAF Log) -->
                <details class="rounded-xl border border-slate-800 bg-slate-900/40 p-3" open>
                    <summary class="cursor-pointer text-xs font-bold text-cyan-300 select-none">🔵 Góc nhìn Blue Team: HTTP Request, Backend Code &amp; ModSecurity WAF Log</summary>
                    <div class="grid grid-cols-1 lg:grid-cols-2 gap-2.5 mt-2.5">
                        <div class="rounded-lg border border-slate-800 bg-[#070d19] p-2.5 space-y-1">
                            <div class="text-[10.5px] font-mono uppercase text-cyan-400 font-bold">HTTP Request</div>
                            <pre class="text-[11px] font-mono text-slate-200 whitespace-pre-wrap break-all">${esc(out.req)}</pre>
                        </div>
                        <div class="rounded-lg border ${out.compromised ? 'border-rose-500/40 bg-rose-950/15' : 'border-emerald-500/35 bg-emerald-950/10'} p-2.5 space-y-1">
                            <div class="text-[10.5px] font-mono uppercase ${out.compromised ? 'text-rose-300' : 'text-emerald-300'} font-bold">Backend (${state.safe ? esc(m.defenseName) : 'Code dính lỗi'})</div>
                            <pre class="text-[11px] font-mono text-slate-100 whitespace-pre-wrap break-all">${esc(out.backend)}</pre>
                        </div>
                    </div>
                    <div class="rounded-lg border border-slate-800 bg-[#060b14] p-2.5 mt-2.5 space-y-1">
                        <div class="text-[10.5px] font-mono uppercase text-amber-300 font-bold">Nginx &amp; ModSecurity WAF Log</div>
                        <pre class="text-[11px] font-mono text-emerald-300 whitespace-pre-wrap break-all">${esc(out.log)}</pre>
                    </div>
                </details>
            </div>`;
        }

        if (!container.dataset.owBound) {
            container.dataset.owBound = '1';
            container.addEventListener('click', (e) => {
                const mBtn = e.target.closest('[data-ow-mode]');
                if (mBtn) {
                    state.mode = mBtn.dataset.owMode;
                    state.stepIdx = 0;
                    state.payload = MODES[state.mode].steps[0].payload;
                    render();
                    return;
                }
                const sBtn = e.target.closest('[data-ow-step]');
                if (sBtn) {
                    state.stepIdx = Number(sBtn.dataset.owStep);
                    state.payload = MODES[state.mode].steps[state.stepIdx].payload;
                    render();
                    return;
                }
                const act = e.target.closest('[data-ow-act]');
                if (act && act.dataset.owAct === 'toggle-safe') {
                    state.safe = !state.safe;
                    render();
                }
            });
            container.addEventListener('input', (e) => {
                if (e.target && e.target.id === 'ow-payload-in') {
                    state.payload = e.target.value;
                    state.stepIdx = -1;
                    render();
                    const inp = document.getElementById('ow-payload-in');
                    if (inp) { inp.focus(); inp.setSelectionRange(inp.value.length, inp.value.length); }
                }
            });
        }
        render();
    }

    // =========================================================================
    // 3. OS HARDENING AUDITOR (Linux & Windows Server CIS Checklist)
    // =========================================================================
    function mountHardening(container) {
        const CHECKS = {
            linux: [
                { id: 'l1', title: 'Cấm đăng nhập SSH trực tiếp bằng root', bad: 'PermitRootLogin yes', good: 'PermitRootLogin no', cmd: "sed -i 's/^PermitRootLogin.*/PermitRootLogin no/' /etc/ssh/sshd_config && systemctl reload sshd", risk: 'Critical' },
                { id: 'l2', title: 'Tắt mật khẩu SSH, chỉ dùng SSH Key', bad: 'PasswordAuthentication yes', good: 'PasswordAuthentication no', cmd: "sed -i 's/^PasswordAuthentication.*/PasswordAuthentication no/' /etc/ssh/sshd_config", risk: 'High' },
                { id: 'l3', title: 'Bật TCP SYN Cookies chống SYN Flood', bad: 'net.ipv4.tcp_syncookies = 0', good: 'net.ipv4.tcp_syncookies = 1', cmd: 'sysctl -w net.ipv4.tcp_syncookies=1', risk: 'High' },
                { id: 'l4', title: 'Bật Firewall mặc định chặn chiều vào (Default Deny)', bad: 'ufw status: inactive', good: 'ufw default deny incoming; allow 22,443/tcp', cmd: 'ufw default deny incoming && ufw allow 22/tcp && ufw allow 443/tcp && ufw --force enable', risk: 'Critical' }
            ],
            windows: [
                { id: 'w1', title: 'Tắt giao thức SMBv1 (chống WannaCry / EternalBlue)', bad: 'EnableSMB1Protocol : True', good: 'EnableSMB1Protocol : False', cmd: 'Set-SmbServerConfiguration -EnableSMB1Protocol $false -Force', risk: 'Critical' },
                { id: 'w2', title: 'Bắt buộc Network Level Authentication (NLA) cho RDP', bad: 'UserAuthentication = 0 (Off)', good: 'UserAuthentication = 1 (NLA Required)', cmd: 'Set-ItemProperty "HKLM:\\SYSTEM\\CurrentControlSet\\Control\\Terminal Server\\WinStations\\RDP-Tcp" -Name UserAuthentication -Value 1', risk: 'High' },
                { id: 'w3', title: 'Bật Windows Defender Firewall trên cả 3 Profile', bad: 'Domain/Private/Public: OFF', good: 'Domain/Private/Public: ON', cmd: 'Set-NetFirewallProfile -Profile Domain,Public,Private -Enabled True', risk: 'Critical' },
                { id: 'w4', title: 'Bật Audit Logon Events (Event ID 4624/4625)', bad: 'Audit Logon: No Auditing', good: 'Audit Logon: Success and Failure', cmd: 'auditpol /set /subcategory:"Logon" /success:enable /failure:enable', risk: 'Medium' }
            ]
        };

        const state = { os: 'linux', fixed: {} };

        function render() {
            const list = CHECKS[state.os];
            const done = list.filter((c) => state.fixed[c.id]).length;
            const score = Math.round((done / list.length) * 100);
            const scoreCls = score === 100 ? 'text-emerald-300' : score >= 50 ? 'text-amber-300' : 'text-rose-400';

            container.innerHTML = `
            <div class="rounded-2xl border border-emerald-500/35 bg-slate-950/80 p-4 space-y-3">
                <div class="flex flex-wrap items-center justify-between gap-2">
                    <div>
                        <div class="text-xs font-mono uppercase tracking-wider text-emerald-300 font-bold">🛡️ Interactive Auditor · CIS Hardening Linux &amp; Windows Server</div>
                        <div class="text-xs text-slate-400">Bấm "🔧 Vá cấu hình" trên từng mục lỗi để xem lệnh thực thi thực tế và nâng điểm an toàn máy chủ lên 100%.</div>
                    </div>
                    <div class="flex items-center gap-2">
                        <span class="font-mono text-sm font-extrabold ${scoreCls}">CIS Score: ${score}%</span>
                        <button type="button" class="btn-secondary text-xs py-1 px-2.5" data-hd-act="reset">↺ Reset</button>
                    </div>
                </div>

                <div class="flex items-center gap-1.5">
                    <button type="button" class="ddos-sc-btn ${state.os === 'linux' ? 'active' : ''}" data-hd-os="linux">🐧 Linux Server</button>
                    <button type="button" class="ddos-sc-btn ${state.os === 'windows' ? 'active' : ''}" data-hd-os="windows">🪟 Windows Server</button>
                </div>

                <div class="h-2 rounded-full bg-slate-800 overflow-hidden">
                    <div class="h-full ${score === 100 ? 'bg-emerald-400' : score >= 50 ? 'bg-amber-400' : 'bg-rose-500'} transition-all" style="width:${score}%"></div>
                </div>

                <div class="space-y-2">
                    ${list.map((c) => {
                        const ok = !!state.fixed[c.id];
                        return `<div class="rounded-xl border ${ok ? 'border-emerald-500/40 bg-emerald-950/15' : 'border-slate-800 bg-slate-900/60'} p-3 space-y-1.5">
                            <div class="flex flex-wrap items-center justify-between gap-2">
                                <div class="text-xs sm:text-sm font-bold text-slate-100">${ok ? '✅' : '⚠️'} ${esc(c.title)} <span class="text-[10px] font-mono px-1.5 py-0.5 rounded bg-slate-800 text-amber-300 ml-1">${c.risk}</span></div>
                                <button type="button" class="text-xs px-2.5 py-1 rounded-lg font-bold border ${ok ? 'bg-slate-800 text-slate-300 border-slate-700' : 'bg-cyan-500/20 text-cyan-200 border-cyan-500/50 hover:bg-cyan-500/30'}" data-hd-fix="${c.id}">
                                    ${ok ? 'Hoàn tác' : '🔧 Vá cấu hình'}
                                </button>
                            </div>
                            <div class="text-[11.5px] font-mono ${ok ? 'text-emerald-300' : 'text-rose-300'}">${ok ? '✓ Config: ' + esc(c.good) : '✗ Đang lỗi: ' + esc(c.bad)}</div>
                            ${ok ? `<div class="text-[11px] font-mono text-cyan-300 bg-slate-950/80 border border-slate-800 rounded px-2 py-1">$ ${esc(c.cmd)}</div>` : ''}
                        </div>`;
                    }).join('')}
                </div>
            </div>`;
        }

        if (!container.dataset.hdBound) {
            container.dataset.hdBound = '1';
            container.addEventListener('click', (e) => {
                const osEl = e.target.closest('[data-hd-os]');
                if (osEl) { state.os = osEl.dataset.hdOs; render(); return; }
                const fixEl = e.target.closest('[data-hd-fix]');
                if (fixEl) { const id = fixEl.dataset.hdFix; state.fixed[id] = !state.fixed[id]; render(); return; }
                const act = e.target.closest('[data-hd-act]');
                if (act && act.dataset.hdAct === 'reset') { state.fixed = {}; render(); }
            });
        }
        render();
    }

    // =========================================================================
    // 4. PROTOCOL FLOW SIMULATOR (DHCP DORA / DNS / HTTP / NTP)
    // =========================================================================
    function mountProtocols(container) {
        const PROTOS = {
            dhcp: {
                label: '📡 DHCP (DORA · UDP 67/68)',
                left: 'Client (0.0.0.0)', right: 'DHCP Server (10.0.0.1)',
                steps: [
                    { dir: 'R', name: '1. DHCP Discover', detail: 'Broadcast 255.255.255.255 · UDP 68 → 67 — "Có DHCP server nào ở đây không?"', tshark: '0.0000 0.0.0.0 -> 255.255.255.255 DHCP 342 DHCP Discover - Transaction ID 0x1a2b' },
                    { dir: 'L', name: '2. DHCP Offer', detail: 'UDP 67 → 68 — Server đề nghị IP 10.0.0.50/24, GW 10.0.0.1, DNS 8.8.8.8, Lease 24h', tshark: '0.0021 10.0.0.1 -> 255.255.255.255 DHCP 342 DHCP Offer (Your IP: 10.0.0.50)' },
                    { dir: 'R', name: '3. DHCP Request', detail: 'Broadcast UDP 68 → 67 — Client xác nhận chọn IP 10.0.0.50 từ server 10.0.0.1', tshark: '0.0034 0.0.0.0 -> 255.255.255.255 DHCP 342 DHCP Request (Requested IP: 10.0.0.50)' },
                    { dir: 'L', name: '4. DHCP ACK', detail: 'UDP 67 → 68 — Server chốt cấp phát chính thức; Client gắn IP vào card mạng!', tshark: '0.0052 10.0.0.1 -> 10.0.0.50       DHCP 342 DHCP ACK (Lease Time: 86400s)' }
                ]
            },
            dns: {
                label: '🌐 DNS (UDP/TCP 53)',
                left: 'Client (10.0.0.50)', right: 'DNS Resolver (8.8.8.8)',
                steps: [
                    { dir: 'R', name: '1. DNS Standard Query', detail: 'UDP 54120 → 53 — Hỏi bản ghi A của netlab.edu.vn (RD=1: Recursive Desired)', tshark: '0.0000 10.0.0.50 -> 8.8.8.8 DNS 76 Standard query 0x9f12 A netlab.edu.vn' },
                    { dir: 'L', name: '2. DNS Query Response', detail: 'UDP 53 → 54120 — Trả IP 185.199.108.153 kèm TTL=300s (Cache trong 5 phút)', tshark: '0.0148 8.8.8.8 -> 10.0.0.50 DNS 92 Standard query response 0x9f12 A 185.199.108.153' }
                ]
            },
            http: {
                label: '🌍 HTTP (TCP 80/443)',
                left: 'Browser (10.0.0.50)', right: 'Nginx Web (10.10.20.10:80)',
                steps: [
                    { dir: 'R', name: '1. TCP SYN', detail: 'TCP 51200 → 80 [SYN] Seq=0 — Mở kết nối 3 bước', tshark: '0.0000 10.0.0.50 -> 10.10.20.10 TCP 60 51200 -> 80 [SYN] Seq=0 Win=64240' },
                    { dir: 'L', name: '2. TCP SYN, ACK', detail: 'TCP 80 → 51200 [SYN, ACK] Seq=0 Ack=1 — Server đồng ý mở phiên', tshark: '0.0012 10.10.20.10 -> 10.0.0.50 TCP 60 80 -> 51200 [SYN, ACK] Seq=0 Ack=1' },
                    { dir: 'R', name: '3. TCP ACK + HTTP GET', detail: 'Hoàn tất bắt tay 3 bước & gửi GET /index.html HTTP/1.1', tshark: '0.0020 10.0.0.50 -> 10.10.20.10 HTTP 164 GET /index.html HTTP/1.1' },
                    { dir: 'L', name: '4. HTTP 200 OK', detail: 'Server trả mã 200 OK kèm Content-Type: text/html và nội dung trang', tshark: '0.0065 10.10.20.10 -> 10.0.0.50 HTTP 1420 HTTP/1.1 200 OK (text/html)' }
                ]
            },
            ntp: {
                label: '⏰ NTP (UDP 123)',
                left: 'Linux Host (10.0.0.50)', right: 'NTP Stratum 1 (pool.ntp.org)',
                steps: [
                    { dir: 'R', name: '1. NTP Client Request (Mode 3)', detail: 'UDP 123 → 123 — Ghi nhãn thời gian gửi t1 (Originate Timestamp)', tshark: '0.0000 10.0.0.50 -> 162.159.200.1 NTP 90 NTP Version 4, client (t1)' },
                    { dir: 'L', name: '2. NTP Server Reply (Mode 4)', detail: 'UDP 123 → 123 — Trả về t2 (nhận) & t3 (gửi); Client đo t4 → tính offset đồng hồ chính xác mức ms!', tshark: '0.0182 162.159.200.1 -> 10.0.0.50 NTP 90 NTP Version 4, server (Stratum 1, offset=+0.002s)' }
                ]
            }
        };

        const state = { proto: 'dhcp', step: 0 };

        function render() {
            const p = PROTOS[state.proto];
            const cur = p.steps[state.step] || p.steps[0];
            const stepsHtml = p.steps.map((s, i) => {
                const act = i === state.step;
                const arrow = s.dir === 'R' ? '━━━━━━━━━━▶' : '◀━━━━━━━━━━';
                return `<button type="button" class="w-full text-left rounded-xl border p-2.5 transition-all ${act ? 'border-cyan-400 bg-cyan-500/15' : 'border-slate-800 bg-slate-900/50 hover:border-slate-700'}" data-pr-step="${i}">
                    <div class="grid grid-cols-[1fr_auto_1fr] items-center gap-2 text-xs">
                        <span class="font-mono ${s.dir === 'R' ? 'text-cyan-300 font-bold' : 'text-slate-400'}">${esc(p.left)}</span>
                        <span class="font-mono text-[11px] px-2 py-0.5 rounded ${act ? 'bg-cyan-500/25 text-cyan-200' : 'bg-slate-800 text-slate-300'}">${arrow} ${esc(s.name)}</span>
                        <span class="font-mono text-right ${s.dir === 'L' ? 'text-amber-300 font-bold' : 'text-slate-400'}">${esc(p.right)}</span>
                    </div>
                    ${act ? `<div class="text-xs text-slate-200 mt-1.5">${esc(s.detail)}</div>` : ''}
                </button>`;
            }).join('');

            container.innerHTML = `
            <div class="rounded-2xl border border-sky-500/35 bg-slate-950/80 p-4 space-y-3">
                <div class="flex flex-wrap items-center justify-between gap-2">
                    <div>
                        <div class="text-xs font-mono uppercase tracking-wider text-sky-300 font-bold">🔄 Interactive Sequence · Luồng gói tin DHCP / DNS / HTTP / NTP</div>
                        <div class="text-xs text-slate-400">Bấm từng bước để xem chiều gói tin, cổng nguồn/đích và dòng bắt gói <code>tshark</code> tương ứng.</div>
                    </div>
                    <div class="flex items-center gap-1.5">
                        <button type="button" class="btn-secondary text-xs py-1 px-2.5" data-pr-nav="-1" ${state.step === 0 ? 'disabled' : ''}>◀ Bước trước</button>
                        <button type="button" class="btn-primary text-xs py-1 px-2.5" data-pr-nav="1" ${state.step >= p.steps.length - 1 ? 'disabled' : ''}>Bước tiếp ▶</button>
                    </div>
                </div>

                <div class="flex flex-wrap gap-1.5">
                    ${Object.entries(PROTOS).map(([k, v]) => `<button type="button" class="ddos-sc-btn ${state.proto === k ? 'active' : ''}" data-pr-proto="${k}">${v.label}</button>`).join('')}
                </div>

                <div class="space-y-2">${stepsHtml}</div>

                <div class="rounded-xl border border-slate-800 bg-[#060b14] p-3 font-mono text-[11.5px] text-emerald-300">
                    <span class="text-slate-500"># tshark capture (Bước ${state.step + 1}/${p.steps.length}):</span><br/>
                    ${esc(cur.tshark)}
                </div>
            </div>`;
        }

        if (!container.dataset.prBound) {
            container.dataset.prBound = '1';
            container.addEventListener('click', (e) => {
                const pBtn = e.target.closest('[data-pr-proto]');
                if (pBtn) { state.proto = pBtn.dataset.prProto; state.step = 0; render(); return; }
                const sBtn = e.target.closest('[data-pr-step]');
                if (sBtn) { state.step = Number(sBtn.dataset.prStep); render(); return; }
                const nBtn = e.target.closest('[data-pr-nav]');
                if (nBtn) {
                    const max = PROTOS[state.proto].steps.length - 1;
                    state.step = Math.max(0, Math.min(max, state.step + Number(nBtn.dataset.prNav)));
                    render();
                }
            });
        }
        render();
    }

    // Registry mapping (moduleId, lessonIndex) -> simulator key
    const MAP = {
        'wbs1_net:1': mountRouting,
        'wbs1_ddos:1': mountOwasp,
        'wbs2_os:0': mountHardening,
        'wbs2_apps:0': mountProtocols
    };

    function has(modId, li) {
        return !!MAP[`${modId}:${li}`];
    }

    function mountAll(root) {
        if (!root) return;
        root.querySelectorAll('[data-wbs-sim]').forEach((el) => {
            const fn = MAP[el.dataset.wbsSim];
            if (fn) fn(el);
        });
    }

    window.WbsSims = { has, mountAll };
})();
