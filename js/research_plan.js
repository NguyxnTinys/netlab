/* NETLAB – Tab Plan: Interactive Flowcharts & Visual Metrics Roadmap (IR / SOAR & CIS Compliance)
 * Thiết kế dạng Flow / Sơ đồ tương tác + Biểu đồ so sánh (thay vì các card xếp dọc).
 * Lưu tiến độ checklist cục bộ qua localStorage (netlab_research_plan_v1).
 */
(function () {
    'use strict';

    const STORAGE_KEY = 'netlab_research_plan_v1';
    let activeStepIdx = 0;

    const STEPS = [
        {
            id: 'step-1', num: '01', short: 'NETLAB Chặng 7', time: 'Tuần 1–2',
            title: 'Rèn tư duy thuật toán & Lab Docker',
            goal: 'Nắm chắc NIST SP 800-61, Suricata eve.json, 4 xung đột ACL (Al-Shaer), CIS Benchmark & Closed-Loop Verification.',
            deliverable: '4 hàm Python lõi trên Pyodide + 4 Lab Docker (auto-01..04).',
            actions: [
                { label: 'Chặng 7 (Pyodide)', hash: '#/exam/vcs' },
                { label: 'Lab Docker (auto)', hash: '#/lab/ctf' }
            ],
            tasks: [
                { id: 's1-t1', text: 'M7.1 (Mini-SOAR & Suricata eve.json) + Lab auto-01', modId: 'netauto-01', labId: 'auto-01' },
                { id: 's1-t2', text: 'M7.2 (Conflict-Aware ACL: Shadowing/Lockout) + Lab auto-02', modId: 'netauto-02', labId: 'auto-02' },
                { id: 's1-t3', text: 'M7.3 (CIS Benchmarks & Config Drift) + Lab auto-03', modId: 'netauto-03', labId: 'auto-03' },
                { id: 's1-t4', text: 'M7.4 (Closed-Loop Verification & Rollback) + Lab auto-04', modId: 'netauto-04', labId: 'auto-04' }
            ]
        },
        {
            id: 'step-2', num: '02', short: '5 Bài báo arXiv', time: 'Tuần 2–3',
            title: 'Đọc chọn lọc & Chốt Research Gap',
            goal: 'Đọc 5 bài báo arXiv (2024–2026) theo 3 lượt (Abstract → Method → Metrics) để lập bảng Related Work.',
            deliverable: 'Bảng so sánh 5 bài báo + chốt 1 trong 2 tên đề tài với giảng viên.',
            tasks: [
                { id: 's2-t1', text: 'IR/SOAR: IRCopilot (2505.20945) & Autonomous IR (2602.13156)' },
                { id: 's2-t2', text: 'Dynamic ACL: AI-Driven Dynamic Firewall RL (2506.05356)' },
                { id: 's2-t3', text: 'Compliance/Repair: LLM-NetCFG (2408.13298) & Cornetto (2604.22513)' },
                { id: 's2-t4', text: 'Lập bảng Related Work & chốt đề tài cùng giảng viên' }
            ]
        },
        {
            id: 'step-3', num: '03', short: 'Testbed EVE-NG', time: 'Tuần 3–4',
            title: 'Nâng cấp Topology EVE-NG doanh nghiệp',
            goal: 'Gắn SPAN + Suricata, máy Attacker (Kali) và Controller Netmiko/Paramiko song song vào topology cũ.',
            deliverable: 'Suricata xuất eve.json thật & Netmiko SSH được toàn bộ thiết bị EVE-NG.',
            tasks: [
                { id: 's3-t1', text: 'Cấu hình SPAN (Port Mirroring) đẩy lưu lượng lõi sang Suricata' },
                { id: 's3-t2', text: 'Dựng Attacker (Kali) chạy Nmap, Hydra SSH Brute-force, IP Spoofing' },
                { id: 's3-t3', text: 'Dựng Controller Python + Netmiko/Paramiko (ThreadPoolExecutor)' }
            ]
        },
        {
            id: 'step-4', num: '04', short: 'Thực nghiệm', time: 'Tuần 5–7',
            title: 'Tích hợp lõi & Đo đạc 3 Baseline',
            goal: 'Chạy thực nghiệm so sánh: Thủ công vs. Netmiko thuần vs. Hệ thống đề xuất trên cùng kịch bản tấn công & tiêm lỗi.',
            deliverable: 'Bộ số liệu MTTR, Compliance Score, Conflict Detection & 0% Regression.',
            tasks: [
                { id: 's4-t1', text: 'Đo MTTR (Detection → Netmiko Containment) qua 5 kịch bản tấn công' },
                { id: 's4-t2', text: 'Đo Compliance Score (%) trước & sau Auto-Hardening chuẩn CIS' },
                { id: 's4-t3', text: 'Chạy Fault Injection chứng minh Auto-Rollback < 5s & 0% Regression' }
            ]
        },
        {
            id: 'step-5', num: '05', short: 'Bài báo KH', time: 'Tuần 8+',
            title: 'Viết bài báo chuẩn IEEE / Springer',
            goal: 'Hoàn thiện 6 phần: Abstract, Introduction, Related Work, Proposed Method, Evaluation, Conclusion.',
            deliverable: 'Bản thảo bài báo đầy đủ sơ đồ kiến trúc, giả mã & biểu đồ thực nghiệm.',
            tasks: [
                { id: 's5-t1', text: 'Vẽ sơ đồ kiến trúc 4 tầng & giả mã Auto-Sequence / Closed-Loop' },
                { id: 's5-t2', text: 'Vẽ biểu đồ so sánh MTTR, Compliance Score & Regression Rate' },
                { id: 's5-t3', text: 'Hoàn thiện bản thảo và gửi giảng viên phản biện' }
            ]
        }
    ];

    const METRICS = [
        {
            name: 'MTTR – Thời gian phản ứng (giây, thấp hơn là tốt hơn)',
            unit: 's',
            bars: [
                { label: 'Thủ công', val: 600, pct: 100, color: '#64748b' },
                { label: 'Netmiko thuần', val: 3.0, pct: 6, color: '#f59e0b' },
                { label: 'Đề xuất (Verified)', val: 3.4, pct: 7, color: '#10b981' }
            ]
        },
        {
            name: 'Compliance Score – Điểm tuân thủ CIS (%, cao hơn là tốt hơn)',
            unit: '%',
            bars: [
                { label: 'Thủ công', val: 45, pct: 45, color: '#64748b' },
                { label: 'Netmiko thuần', val: 80, pct: 80, color: '#f59e0b' },
                { label: 'Đề xuất (Closed-Loop)', val: 100, pct: 100, color: '#10b981' }
            ]
        },
        {
            name: 'Conflict & Lockout Detection (%, cao hơn là tốt hơn)',
            unit: '%',
            bars: [
                { label: 'Thủ công', val: 35, pct: 35, color: '#64748b' },
                { label: 'Netmiko thuần', val: 0, pct: 2, color: '#ef4444' },
                { label: 'Đề xuất (Guard)', val: 100, pct: 100, color: '#06b6d4' }
            ]
        },
        {
            name: 'Service Regression Rate – Tỷ lệ đứt dịch vụ lõi (%, 0% là tối ưu)',
            unit: '%',
            bars: [
                { label: 'Thủ công', val: 15, pct: 38, color: '#64748b' },
                { label: 'Netmiko thuần', val: 35, pct: 88, color: '#ef4444' },
                { label: 'Đề xuất (Rollback)', val: 0, pct: 2, color: '#10b981' }
            ]
        }
    ];

    function loadState() {
        try { return JSON.parse(localStorage.getItem(STORAGE_KEY) || '{}'); }
        catch (e) { return {}; }
    }

    function saveState(st) {
        try { localStorage.setItem(STORAGE_KEY, JSON.stringify(st)); }
        catch (e) { }
    }

    function openVcsModule(modId) {
        window.location.hash = '#/exam/vcs';
        let tries = 0;
        const timer = setInterval(() => {
            tries++;
            if (window.VCS_PRACTICE && window.vcsPractice && typeof window.vcsPractice.open === 'function') {
                clearInterval(timer);
                window.vcsPractice.open(modId, 0);
            } else if (tries > 40) {
                clearInterval(timer);
            }
        }, 100);
    }

    function openDockerLab(labId) {
        window.location.hash = '#/lab/ctf';
        setTimeout(() => {
            if (window.CTFLabs && typeof window.CTFLabs.openLab === 'function') {
                window.CTFLabs.openLab(labId);
            }
        }, 120);
    }

    function renderArchitectureSVG() {
        return `
        <svg viewBox="0 0 980 300" class="w-full h-auto select-none" role="img" aria-label="Sơ đồ luồng kiến trúc Mini-SOAR và Closed-Loop Hardening">
            <defs>
                <marker id="arr-cyan" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
                    <path d="M 0 1 L 10 5 L 0 9 z" fill="#22d3ee"/>
                </marker>
                <marker id="arr-emerald" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
                    <path d="M 0 1 L 10 5 L 0 9 z" fill="#34d399"/>
                </marker>
                <marker id="arr-rose" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
                    <path d="M 0 1 L 10 5 L 0 9 z" fill="#fb7185"/>
                </marker>
            </defs>

            <!-- Track 1: IR / Mini-SOAR -->
            <text x="16" y="24" fill="#22d3ee" font-size="11" font-weight="700" font-family="monospace">HƯỚNG 1 · IR / MINI-SOAR FLOW (arXiv:2505.20945, 2602.13156, 2506.05356)</text>
            <rect x="16" y="36" width="150" height="58" rx="10" fill="#082f49" stroke="#22d3ee" stroke-width="1.5"/>
            <text x="91" y="60" text-anchor="middle" fill="#e0f2fe" font-size="12" font-weight="700">SPAN + Suricata</text>
            <text x="91" y="78" text-anchor="middle" fill="#7dd3fc" font-size="10">Xuất log eve.json</text>

            <line x1="166" y1="65" x2="206" y2="65" stroke="#22d3ee" stroke-width="2" marker-end="url(#arr-cyan)"/>

            <rect x="210" y="36" width="170" height="58" rx="10" fill="#082f49" stroke="#22d3ee" stroke-width="1.5"/>
            <text x="295" y="60" text-anchor="middle" fill="#e0f2fe" font-size="12" font-weight="700">Filter &amp; Allowlist</text>
            <text x="295" y="78" text-anchor="middle" fill="#7dd3fc" font-size="10">Sliding Window · Chống DoS</text>

            <line x1="380" y1="65" x2="420" y2="65" stroke="#22d3ee" stroke-width="2" marker-end="url(#arr-cyan)"/>

            <rect x="424" y="36" width="176" height="58" rx="10" fill="#164e63" stroke="#38bdf8" stroke-width="2"/>
            <text x="512" y="60" text-anchor="middle" fill="#ffffff" font-size="12" font-weight="700">Conflict-Aware ACL</text>
            <text x="512" y="78" text-anchor="middle" fill="#bae6fd" font-size="10">Shadowing · Lockout · Seq</text>

            <!-- Track 2: CIS Compliance -->
            <text x="16" y="138" fill="#34d399" font-size="11" font-weight="700" font-family="monospace">HƯỚNG 2 · CIS COMPLIANCE &amp; HARDENING FLOW (arXiv:2408.13298, 2604.22513)</text>
            <rect x="16" y="150" width="150" height="58" rx="10" fill="#022c22" stroke="#34d399" stroke-width="1.5"/>
            <text x="91" y="174" text-anchor="middle" fill="#d1fae5" font-size="12" font-weight="700">Netmiko Collect</text>
            <text x="91" y="192" text-anchor="middle" fill="#6ee7b7" font-size="10">show running-config</text>

            <line x1="166" y1="179" x2="206" y2="179" stroke="#34d399" stroke-width="2" marker-end="url(#arr-emerald)"/>

            <rect x="210" y="150" width="170" height="58" rx="10" fill="#022c22" stroke="#34d399" stroke-width="1.5"/>
            <text x="295" y="174" text-anchor="middle" fill="#d1fae5" font-size="12" font-weight="700">CIS &amp; Drift Auditor</text>
            <text x="295" y="192" text-anchor="middle" fill="#6ee7b7" font-size="10">Score % · Policy-as-Code</text>

            <line x1="380" y1="179" x2="420" y2="179" stroke="#34d399" stroke-width="2" marker-end="url(#arr-emerald)"/>

            <rect x="424" y="150" width="176" height="58" rx="10" fill="#064e3b" stroke="#34d399" stroke-width="2"/>
            <text x="512" y="174" text-anchor="middle" fill="#ffffff" font-size="12" font-weight="700">Batfish / BFS Check</text>
            <text x="512" y="192" text-anchor="middle" fill="#a7f3d0" font-size="10">Reachability Invariants</text>

            <!-- Merge into Closed-Loop Execution -->
            <path d="M 600 65 L 635 65 L 635 122 L 664 122" fill="none" stroke="#22d3ee" stroke-width="2" marker-end="url(#arr-cyan)"/>
            <path d="M 600 179 L 635 179 L 635 122 L 664 122" fill="none" stroke="#34d399" stroke-width="2" marker-end="url(#arr-emerald)"/>

            <rect x="668" y="88" width="145" height="68" rx="12" fill="#1e1b4b" stroke="#a78bfa" stroke-width="2"/>
            <text x="740" y="114" text-anchor="middle" fill="#ffffff" font-size="12" font-weight="700">Atomic Deploy</text>
            <text x="740" y="132" text-anchor="middle" fill="#c4b5fd" font-size="10">Netmiko + Revert Timer</text>
            <text x="740" y="146" text-anchor="middle" fill="#a78bfa" font-size="9">EVE-NG Multi-Vendor</text>

            <line x1="813" y1="122" x2="844" y2="122" stroke="#34d399" stroke-width="2" marker-end="url(#arr-emerald)"/>

            <rect x="848" y="88" width="118" height="68" rx="12" fill="#0f172a" stroke="#34d399" stroke-width="2"/>
            <text x="907" y="116" text-anchor="middle" fill="#34d399" font-size="12" font-weight="700">Post-Check</text>
            <text x="907" y="134" text-anchor="middle" fill="#cbd5e1" font-size="10">Pos + Neg Test</text>

            <!-- Feedback Loop: Auto-Rollback -->
            <path d="M 907 156 L 907 255 L 740 255 L 740 162" fill="none" stroke="#fb7185" stroke-width="2" stroke-dasharray="6 4" marker-end="url(#arr-rose)"/>
            <rect x="758" y="236" width="132" height="32" rx="8" fill="#4c0519" stroke="#fb7185" stroke-width="1.5"/>
            <text x="824" y="256" text-anchor="middle" fill="#fecdd3" font-size="11" font-weight="700">Auto-Rollback &lt; 5s</text>
            <text x="824" y="282" text-anchor="middle" fill="#fda4af" font-size="10">Nếu lỗi dịch vụ lõi → 0% Regression</text>
        </svg>`;
    }

    function render() {
        const root = document.getElementById('section-plan');
        if (!root) return;

        const state = loadState();
        const allTasks = STEPS.flatMap(s => s.tasks);
        const doneCount = allTasks.filter(t => state[t.id]).length;
        const pct = allTasks.length ? Math.round((doneCount / allTasks.length) * 100) : 0;
        const cur = STEPS[activeStepIdx] || STEPS[0];

        root.innerHTML = `
            <div class="max-w-6xl mx-auto space-y-6 pb-10">
                <!-- Slim Progress Bar Header -->
                <div class="flex flex-wrap items-center justify-between gap-4 border-b border-slate-800 pb-4">
                    <div>
                        <div class="text-[11px] font-mono uppercase tracking-wider text-cyan-400">NETLAB Research Flow · EVE-NG + Netmiko/Paramiko</div>
                        <h1 class="text-xl sm:text-2xl font-black text-white">Sơ Đồ Lộ Trình Nghiên Cứu IR &amp; Tuân Thủ Bảo Mật</h1>
                    </div>
                    <div class="flex items-center gap-4">
                        <div class="flex items-center gap-2.5">
                            <div class="w-36 h-2 bg-slate-900 rounded-full overflow-hidden border border-slate-800">
                                <div class="h-full bg-gradient-to-r from-cyan-400 to-emerald-400 transition-all duration-300" style="width:${pct}%"></div>
                            </div>
                            <span class="text-sm font-mono font-bold text-cyan-300">${pct}% (${doneCount}/${allTasks.length})</span>
                        </div>
                        <button type="button" id="plan-reset-btn" class="px-2.5 py-1 rounded-lg text-xs text-slate-400 hover:text-white border border-slate-800 hover:border-slate-600">
                            Đặt lại
                        </button>
                    </div>
                </div>

                <!-- 1. INTERACTIVE 5-NODE HORIZONTAL PIPELINE FLOW -->
                <div class="space-y-3">
                    <div class="text-xs font-mono uppercase text-slate-400">1. Luồng tiến trình 5 bước (bấm vào từng nút để mở checklist &amp; thực hành)</div>
                    <div class="relative flex flex-col md:flex-row items-stretch md:items-center justify-between gap-2 py-2">
                        ${STEPS.map((st, idx) => {
            const d = st.tasks.filter(t => state[t.id]).length;
            const full = d === st.tasks.length;
            const active = idx === activeStepIdx;
            const ring = full
                ? 'border-emerald-400 bg-emerald-950/60 text-emerald-200'
                : active
                    ? 'border-cyan-400 bg-cyan-950/60 text-white shadow-lg shadow-cyan-500/20'
                    : 'border-slate-700 bg-slate-900/70 text-slate-300 hover:border-slate-500';
            const arrow = idx < STEPS.length - 1
                ? `<div class="hidden md:flex items-center text-slate-600 font-mono text-lg px-0.5 select-none">${full ? '<span class="text-emerald-400">━━▶</span>' : '──▶'}</div>`
                : '';
            return `
                                <button type="button" class="plan-node-btn flex-1 text-left px-3.5 py-3 rounded-xl border-2 transition ${ring}" data-idx="${idx}">
                                    <div class="flex items-center justify-between text-[11px] font-mono">
                                        <span class="${full ? 'text-emerald-300' : 'text-cyan-400'} font-bold">BƯỚC ${st.num}</span>
                                        <span class="text-slate-400">${d}/${st.tasks.length}</span>
                                    </div>
                                    <div class="font-bold text-sm mt-0.5 truncate">${st.short}</div>
                                    <div class="text-[11px] text-slate-400">${st.time}</div>
                                </button>
                                ${arrow}
                            `;
        }).join('')}
                    </div>

                    <!-- Active Node Inspector Strip (không xếp nhiều card) -->
                    <div class="rounded-xl bg-slate-900/80 border border-cyan-500/30 p-4 sm:p-5 space-y-3">
                        <div class="flex flex-wrap items-center justify-between gap-2">
                            <div>
                                <span class="text-xs font-mono text-cyan-400 font-bold">BƯỚC ${cur.num} · ${cur.time}</span>
                                <h2 class="text-lg font-bold text-white">${cur.title}</h2>
                            </div>
                            ${cur.actions ? `
                                <div class="flex flex-wrap gap-2">
                                    ${cur.actions.map(a => `
                                        <button type="button" class="plan-nav-btn px-3 py-1.5 rounded-lg text-xs font-bold bg-cyan-500/20 hover:bg-cyan-500/30 text-cyan-200 border border-cyan-500/40" data-hash="${a.hash}">
                                            ${a.label} →
                                        </button>
                                    `).join('')}
                                </div>
                            ` : ''}
                        </div>
                        <p class="text-xs sm:text-sm text-slate-300">${cur.goal} <span class="text-emerald-300 font-medium">→ Đầu ra: ${cur.deliverable}</span></p>
                        <div class="grid grid-cols-1 sm:grid-cols-2 gap-2 pt-1">
                            ${cur.tasks.map(t => `
                                <div class="plan-task-row flex items-center justify-between gap-2 p-2.5 rounded-lg bg-slate-950/60 border border-slate-800/80 ${t.modId || t.labId ? 'hover:border-cyan-500/60 hover:bg-slate-900/90 cursor-pointer' : 'hover:border-slate-700'} transition" ${t.modId ? `data-open-mod="${t.modId}"` : ''}>
                                    <label class="flex items-start gap-2.5 cursor-pointer flex-1 min-w-0">
                                        <input type="checkbox" class="plan-task-cb mt-0.5 w-4 h-4 rounded border-slate-600 bg-slate-900 text-cyan-400 shrink-0" data-task-id="${t.id}" ${state[t.id] ? 'checked' : ''}>
                                        <span class="text-xs sm:text-sm ${state[t.id] ? 'line-through text-slate-500' : 'text-slate-200'}">${t.text}</span>
                                    </label>
                                    ${(t.modId || t.labId) ? `
                                        <div class="flex items-center gap-1.5 shrink-0">
                                            ${t.modId ? `<button type="button" class="plan-open-mod px-2 py-1 rounded text-[11px] font-bold bg-cyan-500/20 hover:bg-cyan-500/35 text-cyan-200 border border-cyan-500/40" data-mod-id="${t.modId}" title="Mở bài lý thuyết & Pyodide">Bài học ↗</button>` : ''}
                                            ${t.labId ? `<button type="button" class="plan-open-lab px-2 py-1 rounded text-[11px] font-bold bg-emerald-500/20 hover:bg-emerald-500/35 text-emerald-200 border border-emerald-500/40" data-lab-id="${t.labId}" title="Mở Lab Docker ${t.labId}">Lab ↗</button>` : ''}
                                        </div>
                                    ` : ''}
                                </div>
                            `).join('')}
                        </div>
                    </div>
                </div>

                <!-- 2. ARCHITECTURE FLOWCHART (SVG) -->
                <div class="space-y-2">
                    <div class="text-xs font-mono uppercase text-slate-400">2. Sơ đồ luồng kiến trúc hệ thống (IR / Mini-SOAR + CIS Closed-Loop Hardening)</div>
                    <div class="rounded-xl bg-slate-950/90 border border-slate-800 p-3 sm:p-4 overflow-x-auto">
                        ${renderArchitectureSVG()}
                    </div>
                </div>

                <!-- 3. VISUAL COMPARISON CHARTS (Baseline vs. Đề xuất) -->
                <div class="space-y-3">
                    <div class="text-xs font-mono uppercase text-slate-400">3. Biểu đồ mục tiêu chỉ số đánh giá bài báo (Thủ công vs. Netmiko thuần vs. Đề xuất)</div>
                    <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
                        ${METRICS.map(m => `
                            <div class="rounded-xl bg-slate-950/80 border border-slate-800 p-4 space-y-2.5">
                                <div class="text-xs font-bold text-slate-200">${m.name}</div>
                                <div class="space-y-2">
                                    ${m.bars.map(b => `
                                        <div class="grid grid-cols-[120px_1fr_52px] items-center gap-2 text-xs">
                                            <span class="text-slate-400 truncate">${b.label}</span>
                                            <div class="h-3 bg-slate-900 rounded-full overflow-hidden">
                                                <div class="h-full rounded-full transition-all duration-500" style="width:${b.pct}%;background:${b.color}"></div>
                                            </div>
                                            <span class="font-mono font-bold text-right" style="color:${b.color}">${b.val}${m.unit}</span>
                                        </div>
                                    `).join('')}
                                </div>
                            </div>
                        `).join('')}
                    </div>
                </div>
            </div>
        `;

        root.querySelectorAll('.plan-node-btn').forEach(btn => {
            btn.addEventListener('click', () => {
                activeStepIdx = Number(btn.dataset.idx) || 0;
                render();
            });
        });

        root.querySelectorAll('.plan-task-cb').forEach(cb => {
            cb.addEventListener('click', (e) => e.stopPropagation());
            cb.addEventListener('change', () => {
                const st = loadState();
                st[cb.dataset.taskId] = cb.checked;
                saveState(st);
                render();
            });
        });

        root.querySelectorAll('.plan-open-mod').forEach(btn => {
            btn.addEventListener('click', (e) => {
                e.stopPropagation();
                openVcsModule(btn.dataset.modId);
            });
        });

        root.querySelectorAll('.plan-open-lab').forEach(btn => {
            btn.addEventListener('click', (e) => {
                e.stopPropagation();
                openDockerLab(btn.dataset.labId);
            });
        });

        root.querySelectorAll('.plan-task-row[data-open-mod]').forEach(row => {
            row.addEventListener('click', (e) => {
                if (e.target.closest('input, label, button')) return;
                openVcsModule(row.dataset.openMod);
            });
        });

        root.querySelectorAll('.plan-nav-btn').forEach(btn => {
            btn.addEventListener('click', () => {
                window.location.hash = btn.dataset.hash;
            });
        });

        const resetBtn = root.querySelector('#plan-reset-btn');
        if (resetBtn) {
            resetBtn.addEventListener('click', () => {
                saveState({});
                render();
            });
        }
    }

    window.ResearchPlan = { render };
})();
