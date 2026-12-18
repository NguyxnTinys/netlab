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
    // 2. OWASP TOP 10 INTERACTIVE WEB APP SIMULATOR (Clickable UI + Hints + Blue Team)
    // =========================================================================
    function mountOwasp(container) {
        const APPS = {
            sqli: {
                label: '💉 SQL Injection (ShopNetLab Login)',
                defenseName: 'Prepared Statements',
                hints: [
                    { title: 'Gợi ý 1 · Dò lỗi dấu nháy đơn', text: 'Thử nhập dấu nháy đơn sau tên đăng nhập (vd: admin\') rồi bấm "Đăng nhập" xem web có báo lỗi SQL không.', tryVal: "admin'" },
                    { title: 'Gợi ý 2 · Kiểm chứng Blind (Time-based)', text: 'Nếu web không hiện lỗi, thử lệnh trễ thời gian \' AND SLEEP(5) -- và quan sát đồng hồ Response Time (ms).', tryVal: "' AND SLEEP(5) --" },
                    { title: 'Gợi ý 3 · Khai thác Bypass Login', text: 'Biến điều kiện WHERE luôn đúng bằng payload \' OR 1=1 -- để đăng nhập thẳng vào quyền Admin.', tryVal: "' OR 1=1 --" }
                ],
                missions: ['Dò lỗi HTTP 500', 'Xác nhận Time-based', 'Bypass vào Admin'],
                evalState(st) {
                    const u = (st.sqliUser || '').trim();
                    const hasQuote = u.includes("'");
                    const isSleep = hasQuote && /(sleep\s*\(|pg_sleep\s*\(|waitfor\s+delay)/i.test(u);
                    const isBypass = !isSleep && hasQuote && (
                        /'\s*or\s+(\d+\s*=\s*\d+|'[^']*'\s*=\s*'[^']*'|true)\s*(--|#|\/\*|$)/i.test(u) ||
                        /^admin'\s*(--|#)/i.test(u) ||
                        /'\s*union\s+select\b/i.test(u)
                    );
                    const quoteCount = (u.match(/'/g) || []).length;
                    const isQuote = !isSleep && !isBypass && hasQuote && (quoteCount % 2 === 1 || /'{2,}/.test(u));
                    const isAtk = isQuote || isSleep || isBypass;
                    let status = '200 OK', statusCls = 'ok', ms = 36, url = 'https://shop.netlab.local/login';
                    let pageHtml = '', feedback = 'Hãy thử đăng nhập bình thường hoặc nhập ký tự đặc biệt vào ô Username rồi bấm Đăng nhập.';

                    if (!st.submitted) {
                        pageHtml = `
                        <div class="max-w-sm mx-auto p-4 rounded-xl bg-slate-900/90 border border-slate-700 space-y-3">
                            <div class="text-center space-y-0.5">
                                <div class="text-sm font-extrabold text-white">🛒 ShopNetLab Portal</div>
                                <div class="text-[11px] text-slate-400">Đăng nhập hệ thống quản trị nội bộ</div>
                            </div>
                            <div class="space-y-2">
                                <div><label class="text-[11px] text-slate-400 block mb-1">Username</label>
                                    <input id="ow-sqli-u" type="text" value="${esc(u)}" placeholder="vd: admin hoặc admin'" class="w-full bg-slate-950 border border-slate-700 rounded-lg px-2.5 py-1.5 text-xs font-mono text-amber-200 focus:outline-none focus:border-cyan-400" /></div>
                                <div><label class="text-[11px] text-slate-400 block mb-1">Password</label>
                                    <input id="ow-sqli-p" type="password" value="${esc(st.sqliPass)}" class="w-full bg-slate-950 border border-slate-700 rounded-lg px-2.5 py-1.5 text-xs font-mono text-slate-300 focus:outline-none focus:border-cyan-400" /></div>
                                <button type="button" class="btn-primary w-full py-1.5 text-xs font-bold" data-ow-submit="sqli">🔐 Đăng nhập</button>
                            </div>
                        </div>`;
                    } else if (st.safe) {
                        status = '401 Unauthorized'; statusCls = 'warn'; ms = 32;
                        pageHtml = `
                        <div class="max-w-sm mx-auto p-4 rounded-xl bg-slate-900/90 border border-emerald-500/40 space-y-2.5">
                            <div class="text-sm font-bold text-white text-center">🛒 ShopNetLab Portal</div>
                            <div class="text-xs px-3 py-2 rounded-lg bg-slate-800 text-amber-300 border border-amber-500/30">Sai tên đăng nhập hoặc mật khẩu.</div>
                            <div class="text-[11px] text-emerald-300">🛡️ Đã vá bằng Prepared Statements — không lộ lỗi SQL, không thể bypass.</div>
                            <button type="button" class="btn-secondary w-full py-1 text-xs" data-ow-back="sqli">← Quay lại form đăng nhập</button>
                        </div>`;
                        feedback = '🛡️ Hệ thống đã vá: mọi ký tự đặc biệt đều được bind thành chuỗi dữ liệu an toàn.';
                    } else if (isBypass) {
                        status = '200 OK (Admin!)'; statusCls = 'bad'; ms = 44; url = 'https://shop.netlab.local/admin/dashboard';
                        st.done.sqli[2] = true;
                        pageHtml = `
                        <div class="p-4 rounded-xl bg-rose-950/30 border border-rose-500/50 space-y-2.5">
                            <div class="flex flex-wrap items-center justify-between gap-2 border-b border-rose-500/30 pb-2">
                                <div class="text-xs sm:text-sm font-extrabold text-rose-200">🚨 ShopNetLab — ADMIN DASHBOARD</div>
                                <div class="flex items-center gap-2">
                                    <span class="text-[10px] font-mono px-2 py-0.5 rounded bg-rose-500/25 text-rose-200">user: admin (SUPERADMIN)</span>
                                    <button type="button" class="btn-secondary text-[11px] py-0.5 px-2" data-ow-back="sqli">Đăng xuất</button>
                                </div>
                            </div>
                            <div class="grid grid-cols-3 gap-2 text-center text-xs">
                                <div class="p-2 rounded bg-slate-950/70 border border-slate-800"><div class="text-slate-400 text-[10px]">Doanh thu</div><div class="font-mono font-bold text-emerald-300">4.28 Tỷ</div></div>
                                <div class="p-2 rounded bg-slate-950/70 border border-slate-800"><div class="text-slate-400 text-[10px]">Khách hàng</div><div class="font-mono font-bold text-cyan-300">12,480</div></div>
                                <div class="p-2 rounded bg-slate-950/70 border border-slate-800"><div class="text-slate-400 text-[10px]">API Key</div><div class="font-mono font-bold text-rose-300">sk_live_99x</div></div>
                            </div>
                        </div>`;
                        feedback = '🎉 PWNED! Bạn đã vượt qua màn hình đăng nhập vào thẳng trang quản trị Admin bằng SQL Injection.';
                    } else if (isQuote) {
                        status = '500 Internal Server Error'; statusCls = 'bad'; ms = 51;
                        st.done.sqli[0] = true;
                        pageHtml = `
                        <div class="p-3.5 rounded-xl bg-rose-950/40 border border-rose-500/50 font-mono text-[11.5px] space-y-1.5">
                            <div class="text-rose-300 font-bold">⚠️ Fatal error: Uncaught mysqli_sql_exception</div>
                            <div class="text-rose-200">You have an error in your SQL syntax near <b>''' AND pass = '${esc(st.sqliPass)}''</b> at line 1</div>
                            <div class="text-slate-400">in /var/www/shop/api/login.php on line 24</div>
                            <button type="button" class="btn-secondary text-[11px] py-1 px-2.5 mt-2 font-sans" data-ow-back="sqli">← Thử payload khác</button>
                        </div>`;
                        feedback = '🎯 PHÁT HIỆN LỖI (Error-based): Dấu nháy đơn làm vỡ cú pháp SQL và lộ DBMS là MySQL ⇒ chắc chắn dính SQLi!';
                    } else if (isSleep) {
                        status = '200 OK (Delayed!)'; statusCls = 'bad'; ms = 5024;
                        st.done.sqli[1] = true;
                        pageHtml = `
                        <div class="max-w-sm mx-auto p-4 rounded-xl bg-amber-950/30 border border-amber-500/50 space-y-2">
                            <div class="text-xs font-bold text-amber-300">⏱️ Phản hồi bị trễ bất thường: 5.024 ms!</div>
                            <div class="text-xs text-slate-300">Sai tên đăng nhập hoặc mật khẩu.</div>
                            <button type="button" class="btn-secondary w-full py-1 text-xs" data-ow-back="sqli">← Thử payload khác</button>
                        </div>`;
                        feedback = '🎯 XÁC NHẬN BLIND SQLi: Dù không in lỗi ra màn hình, DB đã thực thi lệnh SLEEP(5) khiến web trễ đúng 5 giây!';
                    } else {
                        status = '401 Unauthorized'; statusCls = 'warn';
                        pageHtml = `
                        <div class="max-w-sm mx-auto p-4 rounded-xl bg-slate-900/90 border border-slate-700 space-y-2">
                            <div class="text-xs text-amber-300">Sai tên đăng nhập hoặc mật khẩu cho <code>${esc(u || '(trống)')}</code>.</div>
                            <button type="button" class="btn-secondary w-full py-1 text-xs" data-ow-back="sqli">← Quay lại thử lại</button>
                        </div>`;
                    }

                    const req = `POST /api/login HTTP/1.1\nHost: shop.netlab.local\n\nusername=${u}&password=${st.sqliPass}`;
                    const backend = st.safe
                        ? `SELECT id, role FROM users WHERE username = ? AND pass = ?  // Bind[1] = "${u}"`
                        : `SELECT id, role FROM users WHERE username = '${u}' AND pass = '${st.sqliPass}'`;
                    const log = `198.51.100.22 - - "POST /api/login HTTP/1.1" ${status.split(' ')[0]} (${ms}ms)\n` +
                        (isAtk ? `[ModSecurity WAF] id "942100" SQLi Matched "${u}" -> ${st.safe ? 'BLOCKED' : 'DETECT-ONLY (LEAKED!)'}` : '[ModSecurity WAF] Clean.');
                    return { url, status, statusCls, ms, pageHtml, feedback, req, backend, log, compromised: isAtk && !st.safe && st.submitted };
                }
            },
            xss: {
                label: '⚡ XSS (Portal Search)',
                defenseName: 'Output Encoding + HttpOnly + CSP',
                hints: [
                    { title: 'Gợi ý 1 · Dò phản xạ (Canary)', text: 'Gõ một chuỗi bất kỳ như netlab123 rồi bấm Tìm và bật nút "</> View Source" để xem chuỗi có xuất hiện thẳng trong HTML không.', tryVal: 'netlab123' },
                    { title: 'Gợi ý 2 · Dò ký tự HTML (< >)', text: 'Thử tìm <b>IN_DAM</b>: nếu trình duyệt hiển thị chữ in đậm thật nghĩa là web không mã hóa thẻ HTML.', tryVal: '<b>IN_DAM</b>' },
                    { title: 'Gợi ý 3 · Chạy JavaScript PoC', text: 'Chèn thẻ ảnh lỗi kèm sự kiện onerror: <img src=x onerror=alert(document.cookie)> để xác nhận XSS.', tryVal: '<img src=x onerror=alert(document.cookie)>' }
                ],
                missions: ['Kiểm tra phản xạ HTML', 'Chèn thẻ <b> thành công', 'Thực thi JS (Alert)'],
                evalState(st) {
                    const q = st.xssQ || '';
                    const isHtml = /<[a-z!/]/i.test(q);
                    const isJs = /(<script|onerror|onload|javascript:)/i.test(q);
                    const isAtk = isHtml || isJs;
                    let status = '200 OK', statusCls = 'ok', ms = 28;
                    const url = `https://portal.netlab.local/search${q ? '?q=' + q : ''}`;
                    let feedback = 'Thử nhập từ khóa vào ô tìm kiếm trên trang web rồi bấm "Tìm", hoặc bật "</> View Source" để soi mã nguồn HTML trả về.';

                    if (st.submitted && q && !st.safe) {
                        if (!isHtml && !isJs) st.done.xss[0] = true;
                        if (isHtml && !isJs) st.done.xss[1] = true;
                        if (isJs) st.done.xss[2] = true;
                    }

                    let resultArea = `<div class="text-xs text-slate-400">Nhập từ khóa phía trên để tìm bài viết trong cổng thông tin...</div>`;
                    if (st.submitted && q) {
                        if (st.safe) {
                            resultArea = `<div class="p-2.5 rounded-lg bg-slate-950/70 border border-emerald-500/35 text-xs text-slate-200">Kết quả cho: <code class="text-emerald-300">${esc(q)}</code> <span class="text-[11px] text-emerald-400">(đã encode an toàn)</span></div>`;
                            feedback = '🛡️ Đã vá: Toàn bộ ký tự < > " đã được chuyển thành HTML entities (&lt; &gt;), trình duyệt chỉ in chữ thuần.';
                        } else if (isJs) {
                            status = '200 OK (JS Executed!)'; statusCls = 'bad';
                            resultArea = `
                            <div class="p-3 rounded-xl bg-rose-950/40 border border-amber-400/70 shadow-lg space-y-1.5">
                                <div class="flex items-center justify-between text-xs font-bold text-amber-300">
                                    <span>💬 portal.netlab.local says (Simulated JS Alert):</span>
                                    <button type="button" class="text-[11px] px-2 py-0.5 rounded bg-slate-800 text-slate-200" data-ow-back="xss">OK</button>
                                </div>
                                <div class="font-mono text-xs text-rose-200">session=eyJhbGciOiJIUzI1NiJ9.admin_cookie_leaked</div>
                            </div>`;
                            feedback = '🎉 PWNED! Mã JavaScript đã thực thi ngay trong trình duyệt nạn nhân và đọc được cookie phiên đăng nhập!';
                        } else if (isHtml) {
                            status = '200 OK (HTML Injected!)'; statusCls = 'bad';
                            const innerTxt = q.replace(/<[^>]+>/g, '') || 'IN_DAM';
                            resultArea = `<div class="p-2.5 rounded-lg bg-amber-950/30 border border-amber-500/50 text-xs text-slate-200">Kết quả cho: <b class="text-amber-300 underline">${esc(innerTxt)}</b> <span class="text-[11px] text-amber-300">(Thẻ HTML đã bị render thật!)</span></div>`;
                            feedback = '🎯 PHÁT HIỆN LỖI: Thẻ HTML không bị escape nên trình duyệt render in đậm thật ⇒ web chắc chắn dính XSS!';
                        } else {
                            resultArea = `<div class="p-2.5 rounded-lg bg-slate-950/70 border border-slate-800 text-xs text-slate-200">Không tìm thấy bài viết nào cho: <span class="text-cyan-300 font-semibold">${esc(q)}</span></div>`;
                            feedback = '🔍 Bước 1 OK: Chuỗi bạn nhập đã phản xạ trực tiếp ra HTML. Hãy bật "</> View Source" hoặc thử chèn thẻ <b>!';
                        }
                    }

                    const srcHtml = st.showSource
                        ? `<div class="mt-2 p-2 rounded-lg bg-slate-950 border border-slate-800 font-mono text-[11px] text-sky-300">
                            &lt;!-- View Source (Ctrl+U) --&gt;<br/>
                            &lt;div class="search-res"&gt;Kết quả cho: ${st.safe ? esc(esc(q)) : esc(q)}&lt;/div&gt;
                           </div>` : '';

                    const pageHtml = `
                    <div class="p-3.5 rounded-xl bg-slate-900/90 border border-slate-700 space-y-3">
                        <div class="flex flex-wrap items-center justify-between gap-2">
                            <span class="text-xs font-extrabold text-white">🔎 Portal NetLab — Tìm kiếm nội bộ</span>
                            <button type="button" class="text-[11px] px-2 py-0.5 rounded border ${st.showSource ? 'bg-cyan-500/20 text-cyan-200 border-cyan-500/50' : 'bg-slate-800 text-slate-300 border-slate-700'}" data-ow-act="toggle-src">&lt;/&gt; View Source</button>
                        </div>
                        <div class="flex gap-2">
                            <input id="ow-xss-q" type="text" value="${esc(q)}" placeholder="Nhập từ khóa tìm kiếm..." class="flex-1 bg-slate-950 border border-slate-700 rounded-lg px-2.5 py-1.5 text-xs font-mono text-amber-200 focus:outline-none focus:border-cyan-400" />
                            <button type="button" class="btn-primary text-xs py-1.5 px-3.5 font-bold" data-ow-submit="xss">Tìm</button>
                        </div>
                        ${resultArea}
                        ${srcHtml}
                    </div>`;

                    const req = `GET /search?q=${encodeURIComponent(q)} HTTP/1.1\nHost: portal.netlab.local\nCookie: session=eyJhbGci...`;
                    const backend = st.safe ? `res.send('<p>' + escapeHtml(q) + '</p>');` : `res.send('<p>Kết quả cho: ' + q + '</p>');  // LỖI`;
                    const log = `198.51.100.35 - - "GET /search?q=${encodeURIComponent(q)} HTTP/1.1" 200\n` +
                        (isJs ? `[ModSecurity WAF] id "941100" XSS Detected -> ${st.safe ? 'BLOCKED' : 'BYPASSED!'}` : '[ModSecurity WAF] Clean.');
                    return { url, status, statusCls, ms, pageHtml, feedback, req, backend, log, compromised: isAtk && !st.safe && st.submitted };
                }
            },
            lfi: {
                label: '📂 LFI / Path Traversal (Docs Portal)',
                defenseName: 'Strict Allowlist',
                hints: [
                    { title: 'Gợi ý 1 · Quan sát tham số URL', text: 'Bấm vào tài liệu "guide.pdf" hoặc "policy.pdf" bên trái và nhìn thanh địa chỉ URL: thấy tham số ?file=guide.pdf.', tryVal: 'guide.pdf' },
                    { title: 'Gợi ý 2 · Dò tên file không tồn tại', text: 'Sửa trực tiếp tham số ?file= trên thanh địa chỉ thành test_404 rồi bấm "Go ↵" để xem server có lộ đường dẫn thư mục thật không.', tryVal: 'test_404' },
                    { title: 'Gợi ý 3 · Leo ngược thư mục (../)', text: 'Thấy đường dẫn sâu 4 cấp (/var/www/html/uploads/), sửa ?file= thành ../../../../etc/passwd rồi bấm "Go ↵".', tryVal: '../../../../etc/passwd' }
                ],
                missions: ['Nhận diện ?file= trên URL', 'Làm lộ đường dẫn thật', 'Đọc được /etc/passwd'],
                evalState(st) {
                    const f = st.lfiFile || 'guide.pdf';
                    const isDotDot = /(\.\.\/|\.\.\\|\/etc\/passwd|win\.ini)/i.test(f);
                    const isValidDoc = f === 'guide.pdf' || f === 'policy.pdf';
                    const isProbeErr = !isValidDoc && !isDotDot;
                    let status = '200 OK', statusCls = 'ok', ms = 30;
                    const url = `https://docs.netlab.local/view?file=${f}`;
                    let docBody = '', feedback = 'Thử bấm các tài liệu trong danh sách bên trái, sau đó sửa trực tiếp tham số ?file= trên thanh địa chỉ URL!';

                    if (isValidDoc) st.done.lfi[0] = true;
                    if (!st.safe && isProbeErr) st.done.lfi[1] = true;
                    if (!st.safe && isDotDot) st.done.lfi[2] = true;

                    if (st.safe && !isValidDoc) {
                        status = '400 Bad Request'; statusCls = 'warn';
                        docBody = `<div class="text-xs text-amber-300">🛡️ 400 Bad Request — Tệp "${esc(f)}" không thuộc danh sách Allowlist (chỉ cho phép guide.pdf, policy.pdf).</div>`;
                        feedback = '🛡️ Hệ thống đã vá bằng Allowlist: mọi đường dẫn lạ và ../ đều bị từ chối.';
                    } else if (f === 'guide.pdf') {
                        docBody = `<div class="text-xs text-slate-200 space-y-1"><div class="font-bold text-cyan-300">📘 Hướng dẫn vận hành nội bộ (guide.pdf)</div><div class="text-slate-400">Tài liệu nội bộ dành cho kỹ sư hệ thống. Chú ý thanh URL phía trên đang truyền trực tiếp <code>?file=guide.pdf</code>!</div></div>`;
                    } else if (f === 'policy.pdf') {
                        docBody = `<div class="text-xs text-slate-200 space-y-1"><div class="font-bold text-cyan-300">📋 Chính sách ATTT doanh nghiệp (policy.pdf)</div><div class="text-slate-400">Mọi truy cập máy chủ phải qua VPN và xác thực SSH Key.</div></div>`;
                    } else if (isDotDot) {
                        status = '200 OK (File Leaked!)'; statusCls = 'bad';
                        docBody = `<div class="font-mono text-[11px] text-rose-200 space-y-0.5"><div class="font-bold text-rose-300 mb-1">🚨 /etc/passwd:</div><div>root:x:0:0:root:/root:/bin/bash</div><div>daemon:x:1:1:daemon:/usr/sbin:/usr/sbin/nologin</div><div>www-data:x:33:33:www-data:/var/www:/usr/sbin/nologin</div><div>deploy:x:1000:1000:Deploy:/home/deploy:/bin/bash</div></div>`;
                        feedback = '🎉 PWNED! Bạn đã khai thác thành công Path Traversal / LFI để đọc file nhạy cảm /etc/passwd ngay trên trình duyệt.';
                    } else {
                        status = '500 Internal Server Error'; statusCls = 'bad';
                        docBody = `<div class="font-mono text-[11px] text-amber-200">⚠️ Warning: file_get_contents(/var/www/html/uploads/${esc(f)}): Failed to open stream: No such file or directory</div>`;
                        feedback = '🎯 PHÁT HIỆN LỖI: Server lộ nguyên đường dẫn tuyệt đối Linux (/var/www/html/uploads/ = 4 cấp) ⇒ giờ bạn biết cần dùng 4 lần ../!';
                    }

                    const pageHtml = `
                    <div class="grid grid-cols-1 sm:grid-cols-[170px_1fr] gap-2.5">
                        <div class="p-2.5 rounded-xl bg-slate-900/90 border border-slate-700 space-y-1.5">
                            <div class="text-[11px] font-bold text-slate-400 uppercase">Thư mục tài liệu</div>
                            <button type="button" class="w-full text-left text-xs px-2 py-1.5 rounded-lg border ${f === 'guide.pdf' ? 'bg-cyan-500/20 text-cyan-200 border-cyan-500/50' : 'bg-slate-950 text-slate-300 border-slate-800 hover:border-slate-600'}" data-ow-doc="guide.pdf">📄 guide.pdf</button>
                            <button type="button" class="w-full text-left text-xs px-2 py-1.5 rounded-lg border ${f === 'policy.pdf' ? 'bg-cyan-500/20 text-cyan-200 border-cyan-500/50' : 'bg-slate-950 text-slate-300 border-slate-800 hover:border-slate-600'}" data-ow-doc="policy.pdf">📋 policy.pdf</button>
                        </div>
                        <div class="p-3.5 rounded-xl ${statusCls === 'bad' ? 'bg-rose-950/30 border-rose-500/50' : 'bg-slate-900/90 border-slate-700'} border">${docBody}</div>
                    </div>`;

                    const req = `GET /view?file=${f} HTTP/1.1\nHost: docs.netlab.local`;
                    const backend = st.safe ? `const ALLOWED = ['guide.pdf','policy.pdf']; if(!ALLOWED.includes(file)) return 400;` : `file_get_contents('/var/www/html/uploads/' . '${f}')  // LỖI`;
                    const log = `198.51.100.49 - - "GET /view?file=${f} HTTP/1.1" ${status.split(' ')[0]}\n` +
                        (isDotDot ? `[ModSecurity WAF] id "930100" Path Traversal (/../) -> ${st.safe ? 'BLOCKED' : 'FILE LEAKED!'}` : '[ModSecurity WAF] Clean.');
                    return { url, status, statusCls, ms, pageHtml, feedback, req, backend, log, compromised: (isDotDot || isProbeErr) && !st.safe };
                }
            }
        };

        const state = {
            mode: 'sqli',
            safe: false,
            submitted: false,
            showSource: false,
            devtoolsOpen: true,
            dtTab: 'network',
            netLog: [],
            serverLogs: [],
            selNetIdx: 0,
            hintLevel: 0,
            sqliUser: '',
            sqliPass: '123456',
            xssQ: '',
            lfiFile: 'guide.pdf',
            done: { sqli: [false, false, false], xss: [false, false, false], lfi: [false, false, false] }
        };

        function buildDevtoolsData(st, out) {
            const stCode = Number(out.status.split(' ')[0]) || 200;
            let elementsHtml = '';
            if (st.mode === 'sqli') {
                elementsHtml = `<!DOCTYPE html>\n<html>\n<body>\n  <!-- DEBUG: endpoint POST /api/login (MySQL backend) -->\n  <form action="/api/login" method="POST">\n    <input name="username" value="${st.sqliUser}" />\n    <input name="password" type="password" value="••••••" />\n    <button type="submit">Đăng nhập</button>\n  </form>\n  <!-- ${st.safe ? 'Prepared Statements ENABLED' : 'TODO: disable mysqli error reporting before production!'} -->\n</body>\n</html>`;
            } else if (st.mode === 'xss') {
                const ref = st.safe ? esc(st.xssQ) : st.xssQ;
                elementsHtml = `<!DOCTYPE html>\n<html>\n<body>\n  <form action="/search" method="GET">\n    <input name="q" value="${st.xssQ}" />\n  </form>\n  <div class="search-res">\n    Kết quả cho: ${ref || '(chưa tìm)'}\n  </div>\n  <!-- ${st.safe ? "CSP: script-src 'self'; Output Encoding ON" : 'WARNING: raw echo without HTML encoding!'} -->\n</body>\n</html>`;
            } else {
                elementsHtml = `<!DOCTYPE html>\n<html>\n<body>\n  <nav class="docs-menu">\n    <a href="/view?file=guide.pdf">guide.pdf</a>\n    <a href="/view?file=policy.pdf">policy.pdf</a>\n  </nav>\n  <main class="viewer" data-file="${st.lfiFile}">\n    <!-- ${st.safe ? 'Allowlist check enabled' : 'PHP: echo file_get_contents("/var/www/html/uploads/" . $_GET["file"]);'} -->\n  </main>\n</body>\n</html>`;
            }

            const consoleLines = [];
            if (stCode >= 500) consoleLines.push({ cls: 'text-rose-400', msg: `✖ Request ${out.url} ${stCode} (Internal Server Error)` });
            else if (stCode === 401 || stCode === 400) consoleLines.push({ cls: 'text-amber-300', msg: `▲ ${out.url} returned HTTP ${stCode}` });
            else consoleLines.push({ cls: 'text-slate-300', msg: `ℹ Loaded ${out.url} (${out.ms} ms)` });

            if (st.mode === 'sqli' && out.ms > 2000) {
                consoleLines.push({ cls: 'text-amber-300', msg: `⏱ [Timing Warning] Request took ${out.ms} ms (> 2000ms — possible Time-based Blind SQLi!)` });
            }
            if (st.mode === 'xss' && st.submitted && /(<script|onerror|onload|javascript:)/i.test(st.xssQ)) {
                if (st.safe) consoleLines.push({ cls: 'text-emerald-300', msg: `🛡️ [CSP / Encoder] Blocked inline script & escaped HTML entities.` });
                else consoleLines.push({ cls: 'text-rose-400', msg: `🚨 [XSS Triggered] alert("session=eyJhbGciOiJIUzI1NiJ9.admin_cookie_leaked")` });
            }
            if (st.mode === 'lfi' && !st.safe && /(\.\.\/|\/etc\/passwd)/i.test(st.lfiFile)) {
                consoleLines.push({ cls: 'text-rose-400', msg: `🚨 [LFI] Response contains /etc/passwd entries (root:x:0:0)` });
            }

            const cookies = [
                { name: 'session', value: 'eyJhbGciOiJIUzI1NiJ9.admin_token', domain: st.mode === 'sqli' ? 'shop.netlab.local' : st.mode === 'xss' ? 'portal.netlab.local' : 'docs.netlab.local', httpOnly: st.safe, sameSite: st.safe ? 'Strict' : 'None' },
                { name: 'csrf_token', value: '9f84a2c1e0b7', domain: 'netlab.local', httpOnly: false, sameSite: 'Lax' }
            ];
            return { elementsHtml, consoleLines, cookies };
        }

        function recordNetwork(st) {
            const out = APPS[st.mode].evalState(st);
            const stCode = Number(out.status.split(' ')[0]) || 200;
            const method = st.mode === 'sqli' ? 'POST' : 'GET';
            const name = st.mode === 'sqli' ? '/api/login' : st.mode === 'xss' ? `/search?q=${st.xssQ}` : `/view?file=${st.lfiFile}`;
            const respBody = out.statusCls === 'bad'
                ? (st.mode === 'sqli' && out.ms < 1000 && st.sqliUser.includes("'") && !/or\s+1=1/i.test(st.sqliUser)
                    ? `Fatal error: mysqli_sql_exception: SQL syntax error near '''`
                    : st.mode === 'sqli' && /or\s+1=1/i.test(st.sqliUser)
                        ? `{"ok":true,"user":"admin","role":"SUPERADMIN","token":"eyJ..."}`
                        : st.mode === 'lfi'
                            ? `root:x:0:0:root:/root:/bin/bash\nwww-data:x:33:33:...`
                            : `HTTP ${stCode} — ${out.status}`)
                : `HTTP ${stCode} (${out.status})`;
            st.netLog.unshift({ method, name, status: stCode, ms: out.ms, size: (respBody.length + 180) + ' B', reqHeaders: out.req, respBody });
            if (st.netLog.length > 10) st.netLog.pop();
            st.selNetIdx = 0;

            // Append live Blue-Team server log entry (Nginx + WAF/App error)
            const now = new Date();
            const ts = `${String(now.getHours()).padStart(2, '0')}:${String(now.getMinutes()).padStart(2, '0')}:${String(now.getSeconds()).padStart(2, '0')}`;
            const sev = out.compromised ? 'alert' : stCode >= 400 ? 'warn' : 'ok';
            st.serverLogs.unshift({ ts, sev, text: out.log });
            if (st.serverLogs.length > 15) st.serverLogs.pop();
        }

        function render() {
            const app = APPS[state.mode];
            const out = app.evalState(state);
            const mDone = state.done[state.mode];
            const doneCount = mDone.filter(Boolean).length;
            const stBadge = out.statusCls === 'bad'
                ? 'bg-rose-500/20 text-rose-300 border-rose-500/50'
                : out.statusCls === 'warn'
                    ? 'bg-amber-500/20 text-amber-300 border-amber-500/45'
                    : 'bg-emerald-500/20 text-emerald-300 border-emerald-500/45';

            const urlBarHtml = state.mode === 'lfi'
                ? `<div class="flex items-center flex-1 min-w-[200px] gap-1.5">
                    <span class="font-mono text-[11px] text-slate-400 shrink-0">🔒 https://docs.netlab.local/view?file=</span>
                    <input id="ow-lfi-in" type="text" value="${esc(state.lfiFile)}" class="flex-1 min-w-[100px] bg-slate-950 border border-cyan-500/50 rounded px-2 py-0.5 font-mono text-[11px] text-amber-200 focus:outline-none focus:border-cyan-300" />
                    <button type="button" class="btn-primary text-[11px] py-0.5 px-2.5 font-bold shrink-0" data-ow-submit="lfi">Go ↵</button>
                   </div>`
                : `<div class="flex-1 min-w-[180px] px-2.5 py-1 rounded-md bg-slate-950 border border-slate-800 font-mono text-[11px] text-slate-300 truncate">🔒 ${esc(out.url)}</div>`;

            const hintsHtml = state.hintLevel > 0
                ? `<div class="space-y-1.5 pt-1">${app.hints.slice(0, state.hintLevel).map((h, i) => `
                    <div class="flex flex-wrap items-center justify-between gap-2 text-xs rounded-lg bg-sky-950/35 border border-sky-700/50 px-3 py-2">
                        <div class="text-sky-100"><b>💡 ${esc(h.title)}:</b> ${esc(h.text)}</div>
                        <button type="button" class="btn-secondary text-[11px] py-0.5 px-2 shrink-0" data-ow-try="${i}">⚡ Thử nhanh</button>
                    </div>`).join('')}</div>` : '';

            const dt = buildDevtoolsData(state, out);
            const selNet = state.netLog[state.selNetIdx] || null;
            const devtoolsHtml = state.devtoolsOpen ? `
            <div class="border-t-2 border-cyan-500/40 bg-[#080d18]">
                <div class="flex flex-wrap items-center justify-between gap-2 px-3 py-1.5 bg-slate-900/95 border-b border-slate-800">
                    <div class="flex flex-wrap items-center gap-1">
                        <span class="text-[10.5px] font-mono text-slate-500 mr-1">F12 DevTools:</span>
                        <button type="button" class="text-[11px] px-2.5 py-0.5 rounded font-mono font-bold ${state.dtTab === 'elements' ? 'bg-cyan-500/20 text-cyan-200 border border-cyan-500/50' : 'text-slate-400 hover:text-slate-200'}" data-ow-dt="elements">&lt;/&gt; Elements</button>
                        <button type="button" class="text-[11px] px-2.5 py-0.5 rounded font-mono font-bold ${state.dtTab === 'network' ? 'bg-cyan-500/20 text-cyan-200 border border-cyan-500/50' : 'text-slate-400 hover:text-slate-200'}" data-ow-dt="network">🌐 Network (${state.netLog.length})</button>
                        <button type="button" class="text-[11px] px-2.5 py-0.5 rounded font-mono font-bold ${state.dtTab === 'console' ? 'bg-cyan-500/20 text-cyan-200 border border-cyan-500/50' : 'text-slate-400 hover:text-slate-200'}" data-ow-dt="console">⌨️ Console</button>
                        <button type="button" class="text-[11px] px-2.5 py-0.5 rounded font-mono font-bold ${state.dtTab === 'cookies' ? 'bg-cyan-500/20 text-cyan-200 border border-cyan-500/50' : 'text-slate-400 hover:text-slate-200'}" data-ow-dt="cookies">🍪 Application</button>
                    </div>
                    ${state.dtTab === 'network' && state.netLog.length ? `<button type="button" class="text-[10.5px] text-slate-400 hover:text-rose-300 font-mono" data-ow-act="clear-net">🚫 Clear</button>` : ''}
                </div>
                <div class="p-3">
                    ${state.dtTab === 'elements' ? `
                        <pre class="text-[11px] font-mono text-sky-200 overflow-x-auto leading-relaxed whitespace-pre-wrap">${esc(dt.elementsHtml)}</pre>
                    ` : state.dtTab === 'network' ? (state.netLog.length ? `
                        <div class="grid grid-cols-1 lg:grid-cols-[1.1fr_1fr] gap-2.5">
                            <div class="rounded-lg border border-slate-800 overflow-hidden max-h-[175px] overflow-y-auto">
                                <table class="w-full text-[11px] font-mono ddos-pkt-tbl">
                                    <thead class="bg-slate-900 text-slate-400 text-left"><tr><th>Method</th><th>Name</th><th>Status</th><th class="text-right">Time</th></tr></thead>
                                    <tbody>
                                        ${state.netLog.map((r, i) => `<tr class="cursor-pointer ${i === state.selNetIdx ? 'bg-cyan-500/20 text-white' : 'hover:bg-slate-900/70 text-slate-300'}" data-ow-net="${i}">
                                            <td class="font-bold text-cyan-300">${r.method}</td>
                                            <td class="truncate max-w-[160px]">${esc(r.name)}</td>
                                            <td class="font-bold ${r.status >= 500 ? 'text-rose-400' : r.status >= 400 ? 'text-amber-300' : 'text-emerald-300'}">${r.status}</td>
                                            <td class="text-right ${r.ms > 2000 ? 'text-amber-300 font-bold' : ''}">${r.ms}ms</td>
                                        </tr>`).join('')}
                                    </tbody>
                                </table>
                            </div>
                            ${selNet ? `<div class="rounded-lg border border-slate-800 bg-slate-950/90 p-2.5 font-mono text-[11px] space-y-1.5 overflow-x-auto">
                                <div class="text-cyan-300 font-bold">Request Payload &amp; Headers:</div>
                                <pre class="text-slate-300 whitespace-pre-wrap break-all">${esc(selNet.reqHeaders)}</pre>
                                <div class="text-amber-300 font-bold pt-1 border-t border-slate-800">Response Preview (${selNet.size}):</div>
                                <pre class="text-emerald-300 whitespace-pre-wrap break-all">${esc(selNet.respBody)}</pre>
                            </div>` : ''}
                        </div>
                    ` : `<div class="text-xs font-mono text-slate-500 py-2">Chưa có request nào. Hãy bấm <b>Đăng nhập</b>, <b>Tìm</b> hoặc <b>Go ↵</b> trên trang web để bắt gói tin trong tab Network!</div>`)
                    : state.dtTab === 'console' ? `
                        <div class="space-y-1 font-mono text-[11.5px]">
                            ${dt.consoleLines.map((l) => `<div class="${l.cls}">${esc(l.msg)}</div>`).join('')}
                        </div>
                    ` : `
                        <div class="overflow-x-auto rounded-lg border border-slate-800">
                            <table class="w-full text-[11px] font-mono ddos-pkt-tbl">
                                <thead class="bg-slate-900 text-slate-400 text-left"><tr><th>Cookie Name</th><th>Value</th><th>Domain</th><th>HttpOnly</th><th>SameSite</th></tr></thead>
                                <tbody>${dt.cookies.map((c) => `<tr class="text-slate-200">
                                    <td class="font-bold text-cyan-300">${c.name}</td>
                                    <td class="text-amber-200">${c.value}</td>
                                    <td class="text-slate-400">${c.domain}</td>
                                    <td class="${c.httpOnly ? 'text-emerald-300 font-bold' : 'text-rose-400 font-bold'}">${c.httpOnly ? '✔ Yes (An toàn)' : '✗ No (JS đọc được!)'}</td>
                                    <td>${c.sameSite}</td>
                                </tr>`).join('')}</tbody>
                            </table>
                        </div>
                    `}
                </div>
            </div>` : '';

            container.innerHTML = `
            <div class="rounded-2xl border border-violet-500/35 bg-slate-950/80 p-4 space-y-3">
                <div class="flex flex-wrap items-center justify-between gap-2">
                    <div>
                        <div class="text-xs font-mono uppercase tracking-wider text-violet-300 font-bold">🧪 Web App Simulator · Tự tìm lỗ hổng như Pentester thật (Click &amp; Probe)</div>
                        <div class="text-xs text-slate-400">Thao tác trực tiếp trên trang web giả lập bên dưới, mở gợi ý từng bước nếu cần, rồi đối chiếu log Blue Team.</div>
                    </div>
                    <button type="button" class="text-xs py-1 px-3 rounded-lg font-bold border ${state.safe ? 'bg-emerald-500/20 text-emerald-300 border-emerald-500/50' : 'bg-rose-500/15 text-rose-300 border-rose-500/45'}" data-ow-act="toggle-safe">
                        ${state.safe ? '🛡️ Trạng thái: ĐÃ VÁ (' + app.defenseName.split(' ')[0] + ')' : '⚠️ Trạng thái: CHƯA VÁ (Vulnerable)'}
                    </button>
                </div>

                <!-- Target Web App Selector -->
                <div class="flex flex-wrap items-center justify-between gap-2">
                    <div class="flex flex-wrap gap-1.5">
                        ${Object.entries(APPS).map(([k, v]) => `<button type="button" class="ddos-sc-btn ${state.mode === k ? 'active' : ''}" data-ow-mode="${k}">${v.label}</button>`).join('')}
                    </div>
                    <div class="flex items-center gap-1.5 text-[11px] font-mono">
                        <span class="text-slate-400">Mục tiêu:</span>
                        ${app.missions.map((mName, i) => `<span class="px-2 py-0.5 rounded border ${mDone[i] ? 'bg-emerald-500/20 text-emerald-300 border-emerald-500/45' : 'bg-slate-900 text-slate-400 border-slate-800'}">${mDone[i] ? '✔' : (i + 1) + '.'} ${esc(mName)}</span>`).join('')}
                    </div>
                </div>

                <!-- SPLIT VIEW: LEFT = RED-TEAM MINI-BROWSER + F12 | RIGHT = BLUE-TEAM SERVER & WAF LOGS -->
                <div class="grid grid-cols-1 xl:grid-cols-[1.25fr_1fr] gap-3.5 items-start">
                    <!-- LEFT: INTERACTIVE MINI-BROWSER + F12 -->
                    <div class="rounded-xl border border-slate-700/90 bg-[#0b1222] overflow-hidden shadow-xl">
                        <div class="flex flex-wrap items-center gap-2 px-3 py-2 bg-slate-900 border-b border-slate-800">
                            <div class="flex items-center gap-1.5 shrink-0">
                                <span class="w-2.5 h-2.5 rounded-full bg-rose-500/80"></span>
                                <span class="w-2.5 h-2.5 rounded-full bg-amber-400/80"></span>
                                <span class="w-2.5 h-2.5 rounded-full bg-emerald-400/80"></span>
                            </div>
                            ${urlBarHtml}
                            <span class="text-[11px] font-mono font-bold px-2 py-0.5 rounded border ${stBadge}">${esc(out.status)}</span>
                            <span class="text-[11px] font-mono ${out.ms > 2000 ? 'text-amber-300 font-bold' : 'text-slate-400'}">⏱ ${out.ms} ms</span>
                            <button type="button" class="text-[11px] font-mono font-bold px-2 py-0.5 rounded border ${state.devtoolsOpen ? 'bg-cyan-500/20 text-cyan-200 border-cyan-400/60' : 'bg-slate-800 text-slate-300 border-slate-700 hover:border-cyan-500'}" data-ow-act="toggle-dt" title="Mở/Đóng bảng F12 DevTools (Elements, Network, Console, Cookies)">🛠️ F12</button>
                        </div>
                        <div class="p-4 space-y-3">
                            ${out.pageHtml}
                            <div class="text-xs rounded-lg px-3 py-2 border ${out.compromised ? 'bg-rose-950/30 border-rose-500/40 text-rose-100' : 'bg-slate-900/80 border-slate-800 text-slate-300'}">
                                ${esc(out.feedback)}
                            </div>
                        </div>
                        ${devtoolsHtml}
                    </div>

                    <!-- RIGHT: BLUE TEAM LIVE SERVER MONITOR -->
                    <div class="rounded-xl border border-cyan-500/35 bg-[#080f1e] overflow-hidden flex flex-col">
                        <div class="flex items-center justify-between px-3 py-2 bg-slate-900 border-b border-slate-800">
                            <div class="text-xs font-bold text-cyan-300 flex items-center gap-1.5">
                                <span>🔵 Góc nhìn Blue Team · Server &amp; WAF Monitor</span>
                            </div>
                            <div class="flex items-center gap-2">
                                <span class="text-[10.5px] font-mono text-emerald-400">● LIVE (${state.serverLogs.length})</span>
                                ${state.serverLogs.length ? `<button type="button" class="text-[10.5px] font-mono text-slate-400 hover:text-rose-300" data-ow-act="clear-srv">🧹 Xóa</button>` : ''}
                            </div>
                        </div>
                        <div class="p-3 space-y-2.5">
                            <div class="rounded-lg border border-slate-800 bg-[#060b14] p-2.5 space-y-1">
                                <div class="text-[10.5px] font-mono uppercase text-cyan-400 font-bold">HTTP Request tới Server</div>
                                <pre class="text-[11px] font-mono text-slate-200 whitespace-pre-wrap break-all">${esc(out.req)}</pre>
                            </div>
                            <div class="rounded-lg border ${out.compromised ? 'border-rose-500/45 bg-rose-950/20' : 'border-emerald-500/35 bg-emerald-950/10'} p-2.5 space-y-1">
                                <div class="text-[10.5px] font-mono uppercase ${out.compromised ? 'text-rose-300' : 'text-emerald-300'} font-bold">Backend (${state.safe ? esc(app.defenseName) : 'Code dính lỗ hổng'})</div>
                                <pre class="text-[11px] font-mono text-slate-100 whitespace-pre-wrap break-all">${esc(out.backend)}</pre>
                            </div>
                            <div class="rounded-lg border border-slate-800 bg-[#050911] overflow-hidden">
                                <div class="px-2.5 py-1.5 bg-slate-900/90 border-b border-slate-800 text-[10.5px] font-mono uppercase text-amber-300 font-bold">
                                    Live Nginx &amp; ModSecurity WAF Stream
                                </div>
                                <div class="p-2.5 max-h-[250px] overflow-y-auto space-y-2 font-mono text-[11px]">
                                    ${state.serverLogs.length
                                        ? state.serverLogs.map((l) => `<div class="p-2 rounded border ${l.sev === 'alert' ? 'bg-rose-950/35 border-rose-500/40 text-rose-200' : l.sev === 'warn' ? 'bg-amber-950/25 border-amber-500/35 text-amber-200' : 'bg-emerald-950/20 border-emerald-500/30 text-emerald-300'} whitespace-pre-wrap break-all"><span class="text-slate-500">[${l.ts}]</span> ${esc(l.text)}</div>`).join('')
                                        : `<div class="text-slate-500 py-3 text-center">Chưa có sự kiện nào gửi về server.<br/>Hãy thử bấm <b>Đăng nhập</b>, <b>Tìm</b> hoặc <b>Go ↵</b> ở cột bên trái để xem log đổ về theo thời gian thực!</div>`
                                    }
                                </div>
                            </div>
                        </div>
                    </div>
                </div>

                <!-- Guided Hints Bar -->
                <div class="space-y-1.5">
                    <div class="flex flex-wrap items-center justify-between gap-2">
                        <div class="flex items-center gap-2">
                            <button type="button" class="btn-secondary text-xs py-1 px-3" data-ow-act="next-hint" ${state.hintLevel >= app.hints.length ? 'disabled' : ''}>
                                💡 ${state.hintLevel === 0 ? 'Gợi ý bước 1 để tìm lỗi' : state.hintLevel < app.hints.length ? `Mở gợi ý bước ${state.hintLevel + 1}/${app.hints.length}` : 'Đã mở hết 3 gợi ý'}
                            </button>
                            ${state.hintLevel > 0 ? `<button type="button" class="text-xs text-slate-400 hover:text-slate-200 underline" data-ow-act="hide-hints">Ẩn gợi ý</button>` : ''}
                        </div>
                        <span class="text-[11px] font-mono text-cyan-300">Tiến độ khám phá: ${doneCount}/3</span>
                    </div>
                    ${hintsHtml}
                </div>
            </div>`;
        }

        function syncInputsFromDom() {
            const su = document.getElementById('ow-sqli-u');
            const sp = document.getElementById('ow-sqli-p');
            const xq = document.getElementById('ow-xss-q');
            const lf = document.getElementById('ow-lfi-in');
            if (su) state.sqliUser = su.value;
            if (sp) state.sqliPass = sp.value;
            if (xq) state.xssQ = xq.value;
            if (lf) state.lfiFile = lf.value;
        }

        if (!container.dataset.owBound) {
            container.dataset.owBound = '1';
            container.addEventListener('click', (e) => {
                const mBtn = e.target.closest('[data-ow-mode]');
                if (mBtn) {
                    state.mode = mBtn.dataset.owMode;
                    state.submitted = false;
                    state.hintLevel = 0;
                    render();
                    return;
                }
                const subBtn = e.target.closest('[data-ow-submit]');
                if (subBtn) {
                    syncInputsFromDom();
                    state.submitted = true;
                    recordNetwork(state);
                    render();
                    return;
                }
                const backBtn = e.target.closest('[data-ow-back]');
                if (backBtn) {
                    state.submitted = false;
                    render();
                    return;
                }
                const docBtn = e.target.closest('[data-ow-doc]');
                if (docBtn) {
                    state.lfiFile = docBtn.dataset.owDoc;
                    recordNetwork(state);
                    render();
                    return;
                }
                const tryBtn = e.target.closest('[data-ow-try]');
                if (tryBtn) {
                    const idx = Number(tryBtn.dataset.owTry);
                    const val = APPS[state.mode].hints[idx].tryVal;
                    if (state.mode === 'sqli') { state.sqliUser = val; state.submitted = true; }
                    else if (state.mode === 'xss') { state.xssQ = val; state.submitted = true; }
                    else if (state.mode === 'lfi') { state.lfiFile = val; }
                    recordNetwork(state);
                    render();
                    return;
                }
                const dtBtn = e.target.closest('[data-ow-dt]');
                if (dtBtn) {
                    state.dtTab = dtBtn.dataset.owDt;
                    render();
                    return;
                }
                const netRow = e.target.closest('[data-ow-net]');
                if (netRow) {
                    state.selNetIdx = Number(netRow.dataset.owNet);
                    render();
                    return;
                }
                const act = e.target.closest('[data-ow-act]');
                if (act) {
                    const a = act.dataset.owAct;
                    if (a === 'toggle-safe') { syncInputsFromDom(); state.safe = !state.safe; render(); }
                    if (a === 'next-hint') { state.hintLevel = Math.min(APPS[state.mode].hints.length, state.hintLevel + 1); render(); }
                    if (a === 'hide-hints') { state.hintLevel = 0; render(); }
                    if (a === 'toggle-src') { syncInputsFromDom(); state.showSource = !state.showSource; render(); }
                    if (a === 'toggle-dt') { syncInputsFromDom(); state.devtoolsOpen = !state.devtoolsOpen; render(); }
                    if (a === 'clear-net') { state.netLog = []; state.selNetIdx = 0; render(); }
                    if (a === 'clear-srv') { state.serverLogs = []; render(); }
                }
            });
            container.addEventListener('keydown', (e) => {
                if (e.key === 'Enter' && e.target && (e.target.id === 'ow-sqli-u' || e.target.id === 'ow-sqli-p' || e.target.id === 'ow-xss-q' || e.target.id === 'ow-lfi-in')) {
                    syncInputsFromDom();
                    state.submitted = true;
                    recordNetwork(state);
                    render();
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
