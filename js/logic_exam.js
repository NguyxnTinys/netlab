/**
 * NETLAB – Module Thi Logic / IQ Doanh Nghiệp (45 phút – 40 câu – Thang X/160)
 * Hỗ trợ:
 *  - Chế độ thi chuẩn 45 phút bấm giờ & chế độ Luyện tập tự do
 *  - Vẽ hình vector sắc nét qua SVG.js (LogicDraw) cho Ma trận Raven 3x3, Dãy hình, 3D & Odd One Out
 *  - Chấm điểm tự động, quy đổi thang IQ X/160 (SD=15), phân tích điểm 4 phần & lưu lịch sử localStorage
 */
(function () {
    'use strict';

    const STATE_KEY = 'netlab_logic_exam_state_v1';
    const HIST_KEY = 'netlab_logic_exam_hist_v1';
    const LETTERS = ['A', 'B', 'C', 'D'];

    let state = null;
    let timerId = null;
    let mounted = false;

    const $root = () => document.getElementById('logic-root');

    function esc(s) {
        return String(s == null ? '' : s)
            .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
            .replace(/"/g, '&quot;');
    }

    function fmtTime(sec) {
        const s = Math.max(0, Math.floor(sec));
        const m = Math.floor(s / 60);
        const r = s % 60;
        return `${String(m).padStart(2, '0')}:${String(r).padStart(2, '0')}`;
    }

    function loadState() {
        try { return JSON.parse(localStorage.getItem(STATE_KEY) || 'null'); } catch { return null; }
    }
    function saveState() {
        try {
            if (state) localStorage.setItem(STATE_KEY, JSON.stringify(state));
            else localStorage.removeItem(STATE_KEY);
        } catch {}
    }
    function loadHist() {
        try { return JSON.parse(localStorage.getItem(HIST_KEY) || '[]'); } catch { return []; }
    }
    function pushHist(rec) {
        const h = loadHist();
        h.unshift(rec);
        try { localStorage.setItem(HIST_KEY, JSON.stringify(h.slice(0, 20))); } catch {}
    }

    function stopTimer() {
        if (timerId) { clearInterval(timerId); timerId = null; }
    }

    function getData() {
        return window.LOGIC_EXAM_DATA;
    }

    function allItems() {
        return getData().EXAM.parts.flatMap((p) => p.items);
    }

    function computeResult(st) {
        const { EXAM, rawToIQ, getTier } = getData();
        const partStats = EXAM.parts.map((p) => {
            let correct = 0;
            let answered = 0;
            p.items.forEach((it) => {
                const pick = st.answers[it.id];
                if (pick !== undefined) {
                    answered++;
                    if (pick === it.ans) correct++;
                }
            });
            return { id: p.id, short: p.short, correct, answered, total: p.items.length };
        });
        const correct = partStats.reduce((s, p) => s + p.correct, 0);
        const answered = partStats.reduce((s, p) => s + p.answered, 0);
        const total = partStats.reduce((s, p) => s + p.total, 0);
        const iq = rawToIQ(correct, total);
        const tier = getTier(iq);
        return { partStats, correct, answered, total, iq, tier };
    }

    function levelBadge(lv) {
        const map = {
            'Dễ': 'bg-emerald-500/15 text-emerald-300 border-emerald-500/35',
            'Trung bình': 'bg-sky-500/15 text-sky-300 border-sky-500/35',
            'Khá': 'bg-cyan-500/15 text-cyan-300 border-cyan-500/35',
            'Khó': 'bg-amber-500/15 text-amber-300 border-amber-500/35',
            'Rất khó': 'bg-rose-500/15 text-rose-300 border-rose-500/35'
        };
        return `<span class="text-[11px] font-semibold px-2 py-0.5 rounded-md border ${map[lv] || map['Trung bình']}">${esc(lv)}</span>`;
    }

    function renderTiersTable(activeTier) {
        const { IQ_TIERS } = getData();
        const rows = IQ_TIERS.map((t) => {
            const isAct = activeTier && activeTier.min === t.min && activeTier.max === t.max;
            const rangeStr = t.min === 0 ? `< ${t.max + 1}` : `${t.min} – ${t.max}`;
            return `<tr class="${isAct ? 'bg-cyan-500/15' : ''}">
                <td class="font-mono font-bold whitespace-nowrap ${isAct ? 'text-cyan-300' : 'text-slate-200'}">${rangeStr} / 160${isAct ? ' ◀' : ''}</td>
                <td><span class="inline-block text-xs font-semibold px-2 py-0.5 rounded-md border ${t.badge}">${esc(t.label)}</span></td>
                <td class="font-mono text-xs text-slate-300 whitespace-nowrap">${esc(t.percentile)}</td>
                <td class="text-xs text-slate-300">${esc(t.desc)}</td>
            </tr>`;
        }).join('');
        return `<div class="overflow-x-auto"><table class="vcs-table w-full">
            <thead><tr><th>Khoảng X/160</th><th>Mức độ nhận biết</th><th>Bách phân vị</th><th>Đánh giá năng lực tuyển dụng</th></tr></thead>
            <tbody>${rows}</tbody>
        </table></div>`;
    }

    function renderLobby() {
        stopTimer();
        const root = $root();
        if (!root) return;
        const { EXAM } = getData();
        const saved = loadState();
        const hist = loadHist();

        const partRows = EXAM.parts.map((p, i) => `<tr>
            <td class="font-mono font-bold text-cyan-400">Phần ${i + 1}</td>
            <td class="font-semibold text-slate-100">${esc(p.short)}</td>
            <td class="text-xs text-slate-400">${esc(p.goal)}</td>
            <td class="font-mono text-center">${p.items.length} câu</td>
            <td class="font-mono text-center">${p.suggestMin}′</td>
        </tr>`).join('');

        const histRows = hist.map((h) => `<tr>
            <td class="text-xs text-slate-400 whitespace-nowrap">${esc(h.date)}</td>
            <td class="text-xs">${h.mode === 'exam' ? '⏱ Thi 45p' : '📖 Luyện tập'}</td>
            <td class="font-mono text-xs">${fmtTime(h.usedSec)}</td>
            <td class="font-mono font-semibold">${h.correct}/${h.total}</td>
            <td class="font-mono font-extrabold text-cyan-300">${h.iq}/160</td>
            <td class="text-xs"><span class="px-2 py-0.5 rounded border ${h.badge}">${esc(h.tierLabel)}</span></td>
        </tr>`).join('');

        root.innerHTML = `
        <div class="max-w-5xl mx-auto space-y-5 pb-10">
            <!-- Hero Header -->
            <div class="glass-card p-5 sm:p-7 border border-cyan-500/30 relative overflow-hidden">
                <div class="absolute -top-16 -right-16 w-56 h-56 bg-cyan-500/10 rounded-full blur-3xl pointer-events-none"></div>
                <div class="flex flex-col md:flex-row md:items-center md:justify-between gap-4 relative z-10">
                    <div class="space-y-2">
                        <div class="inline-flex items-center gap-2 text-[11px] font-mono uppercase tracking-wider px-2.5 py-1 rounded-full bg-cyan-500/15 text-cyan-300 border border-cyan-500/35">
                            <span>🧠 ${esc(EXAM.short)}</span>
                            <span>•</span>
                            <span>SVG.js Vector 2D & 3D</span>
                        </div>
                        <h2 class="text-xl sm:text-2xl font-extrabold text-slate-100">${esc(EXAM.title)}</h2>
                        <p class="text-sm text-slate-400 max-w-2xl">
                            Bộ đề đánh giá năng lực nhận thức chuẩn doanh nghiệp gồm <strong>40 câu / 45 phút</strong>, quy đổi sang thang điểm chuẩn hóa <strong>X/160</strong> (Wechsler SD = 15). Phần Hình ảnh &amp; Không gian 3D được vẽ bằng thư viện <strong>SVG.js</strong> rõ nét.
                        </p>
                    </div>
                    <div class="flex flex-col sm:flex-row md:flex-col gap-2.5 shrink-0">
                        <button class="btn-primary py-2.5 px-5 text-sm font-bold flex items-center justify-center gap-2" data-logic-act="start-exam">
                            <span>⏱ Bắt đầu thi chuẩn 45 phút</span>
                        </button>
                        <button class="btn-secondary py-2 px-5 text-xs font-semibold flex items-center justify-center gap-2" data-logic-act="start-free">
                            <span>📖 Chế độ Luyện tập tự do (xem giải thích)</span>
                        </button>
                    </div>
                </div>

                ${saved && !saved.submitted ? `
                <div class="mt-4 pt-4 border-t border-slate-800 flex flex-wrap items-center justify-between gap-3">
                    <div class="text-xs text-amber-300">
                        ⚡ Bạn có một phiên làm bài chưa nộp (${Object.keys(saved.answers || {}).length}/40 câu${saved.mode === 'exam' ? `, còn ${fmtTime(saved.remSec)}` : ''}).
                    </div>
                    <div class="flex items-center gap-2">
                        <button class="btn-primary text-xs py-1.5 px-3.5" data-logic-act="resume">Tiếp tục làm bài</button>
                        <button class="btn-secondary text-xs py-1.5 px-3" data-logic-act="discard">Hủy phiên cũ</button>
                    </div>
                </div>` : ''}
            </div>

            <!-- Cấu trúc đề 4 phần -->
            <div class="glass-card p-5 space-y-3">
                <div class="flex items-center justify-between">
                    <h3 class="text-sm sm:text-base font-bold text-slate-100">📋 Cấu trúc đề thi (40 câu – 45 phút)</h3>
                    <span class="text-xs font-mono text-slate-400">Không trừ điểm câu sai</span>
                </div>
                <div class="overflow-x-auto">
                    <table class="vcs-table w-full">
                        <thead><tr><th>Phần</th><th>Nhóm năng lực</th><th>Dạng bài trọng tâm</th><th class="text-center">Số câu</th><th class="text-center">Gợi ý</th></tr></thead>
                        <tbody>${partRows}</tbody>
                    </table>
                </div>
            </div>

            <!-- Bảng phân khoảng đánh giá X/160 -->
            <div class="glass-card p-5 space-y-3">
                <div class="flex flex-wrap items-center justify-between gap-2">
                    <h3 class="text-sm sm:text-base font-bold text-slate-100">📊 Bảng phân khoảng đánh giá ứng viên theo thang IQ (X/160)</h3>
                    <span class="text-[11px] font-mono text-cyan-300 bg-cyan-500/10 border border-cyan-500/30 px-2 py-0.5 rounded">Trung bình = 100 · SD = 15 · Trần = 160</span>
                </div>
                ${renderTiersTable(null)}
            </div>

            <!-- Lịch sử làm bài -->
            <div class="glass-card p-5 space-y-3">
                <div class="flex items-center justify-between">
                    <h3 class="text-sm sm:text-base font-bold text-slate-100">📈 Lịch sử thi Logic (${hist.length} lượt)</h3>
                    ${hist.length ? `<button class="text-xs text-slate-400 hover:text-rose-400" data-logic-act="clear-hist">Xóa lịch sử</button>` : ''}
                </div>
                ${hist.length
                    ? `<div class="overflow-x-auto"><table class="vcs-table w-full"><thead><tr><th>Thời gian</th><th>Chế độ</th><th>Đã dùng</th><th>Đúng</th><th>IQ (X/160)</th><th>Xếp loại</th></tr></thead><tbody>${histRows}</tbody></table></div>`
                    : `<p class="text-xs text-slate-500">Chưa có lượt nộp bài nào. Hãy bắt đầu bài thi 45 phút để nhận đánh giá X/160 chi tiết.</p>`
                }
            </div>
        </div>`;
    }

    function renderResultBanner(res) {
        const pctScale = Math.max(0, Math.min(100, ((res.iq - 65) / (160 - 65)) * 100));
        const usedSec = state.mode === 'exam' ? (state.durationSec - state.remSec) : Math.floor((Date.now() - state.startedAt) / 1000);
        const partCards = res.partStats.map((ps, i) => {
            const pct = Math.round((ps.correct / ps.total) * 100);
            const barCol = pct >= 80 ? 'bg-emerald-400' : pct >= 60 ? 'bg-cyan-400' : 'bg-amber-400';
            return `<div class="p-3 rounded-xl bg-slate-900/70 border border-slate-800 space-y-1.5">
                <div class="flex items-center justify-between text-xs">
                    <span class="font-bold text-slate-200">P${i + 1}: ${esc(ps.short)}</span>
                    <span class="font-mono font-bold text-cyan-300">${ps.correct}/${ps.total}</span>
                </div>
                <div class="h-1.5 rounded-full bg-slate-800 overflow-hidden">
                    <div class="h-full ${barCol}" style="width:${pct}%"></div>
                </div>
                <div class="text-[11px] text-slate-400">${pct >= 80 ? 'Rất mạnh' : pct >= 60 ? 'Tốt / Đạt chuẩn' : 'Cần rèn thêm'}</div>
            </div>`;
        }).join('');

        return `
        <div class="glass-card p-5 sm:p-6 border border-cyan-500/40 space-y-5">
            <div class="flex flex-col md:flex-row md:items-center justify-between gap-4">
                <div class="space-y-1.5">
                    <div class="text-xs font-mono uppercase tracking-wider text-cyan-400">KẾT QUẢ ĐÁNH GIÁ NĂNG LỰC NHẬN THỨC</div>
                    <div class="flex flex-wrap items-baseline gap-3">
                        <span class="text-4xl sm:text-5xl font-extrabold font-mono text-white">${res.iq}<span class="text-xl text-slate-400 font-semibold">/160</span></span>
                        <span class="text-xs sm:text-sm font-bold px-3 py-1 rounded-lg border ${res.tier.badge}">${esc(res.tier.label)}</span>
                        <span class="text-xs font-mono text-cyan-300">${esc(res.tier.percentile)}</span>
                    </div>
                    <p class="text-xs sm:text-sm text-slate-300 max-w-2xl">${esc(res.tier.desc)}</p>
                </div>
                <div class="flex items-center gap-4 shrink-0 bg-slate-900/70 border border-slate-800 rounded-xl px-4 py-3">
                    <div class="text-center">
                        <div class="text-[11px] text-slate-400">Số câu đúng</div>
                        <div class="text-lg font-mono font-extrabold text-emerald-400">${res.correct}/${res.total}</div>
                    </div>
                    <div class="w-px h-8 bg-slate-800"></div>
                    <div class="text-center">
                        <div class="text-[11px] text-slate-400">Thời gian</div>
                        <div class="text-lg font-mono font-extrabold text-slate-100">${fmtTime(usedSec)}</div>
                    </div>
                </div>
            </div>

            <!-- Thanh vị trí trên thang X/160 -->
            <div class="space-y-1.5">
                <div class="flex justify-between text-[10px] font-mono text-slate-400">
                    <span>65</span><span>85</span><span>100 (TB)</span><span>115</span><span>130 (Mensa)</span><span>145</span><span>160</span>
                </div>
                <div class="relative h-3 rounded-full bg-gradient-to-r from-rose-500/40 via-cyan-500/50 to-amber-400/70 border border-slate-700 overflow-visible">
                    <div class="absolute top-1/2 -translate-y-1/2 -translate-x-1/2 w-4 h-4 rounded-full bg-white border-2 border-cyan-400 shadow-lg shadow-cyan-400/50" style="left:${pctScale}%"></div>
                </div>
            </div>

            <!-- Điểm thành phần 4 phần -->
            <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">${partCards}</div>

            <!-- Chi tiết bảng khoảng đánh giá -->
            <details class="rounded-xl border border-slate-800 bg-slate-900/40 p-3">
                <summary class="cursor-pointer text-xs font-bold text-cyan-300 select-none">📊 Xem bảng phân khoảng đánh giá X/160 (vị trí của bạn được đánh dấu ◀)</summary>
                <div class="mt-3">${renderTiersTable(res.tier)}</div>
            </details>
        </div>`;
    }

    function renderQuestionCard(it) {
        const picked = state.answers[it.id];
        const flagged = !!(state.flags && state.flags[it.id]);
        const showExp = state.submitted || (state.mode === 'free' && state.revealed && state.revealed[it.id]);
        const hasVisualOpts = Array.isArray(it.visualOptions) && it.visualOptions.length > 0;

        let cardBorder = 'border-slate-800';
        if (state.submitted) {
            cardBorder = picked === it.ans ? 'border-emerald-500/45' : 'border-rose-500/45';
        }

        const passageHtml = it.passage
            ? `<div class="p-3.5 rounded-xl bg-slate-900/80 border-l-4 border-cyan-500/70 text-xs sm:text-sm text-slate-200 leading-relaxed">${esc(it.passage)}</div>` : '';

        const codeHtml = it.code
            ? `<div class="p-3 rounded-xl bg-slate-950/80 border border-slate-800 font-mono text-sm sm:text-base font-bold text-cyan-300 tracking-wide text-center">${esc(it.code)}</div>` : '';

        const tableHtml = it.table
            ? `<div class="overflow-x-auto"><table class="vcs-table w-auto mx-auto">
                <thead><tr>${it.table.headers.map((h) => `<th>${esc(h)}</th>`).join('')}</tr></thead>
                <tbody>${it.table.rows.map((r) => `<tr>${r.map((c) => `<td class="font-mono text-center">${esc(c)}</td>`).join('')}</tr>`).join('')}</tbody>
               </table></div>` : '';

        const visCls = it.visual && it.visual.type === 'sequence' ? 'logic-visual-canvas is-seq' : 'logic-visual-canvas';
        const visualBoxHtml = it.visual
            ? `<div class="logic-visual-wrap"><div class="${visCls}" data-logic-vis="${it.id}"></div></div>` : '';

        const optionsHtml = hasVisualOpts
            ? `<div class="grid grid-cols-2 sm:grid-cols-4 gap-3 pt-1">
                ${it.options.map((opt, idx) => {
                    let cls = 'logic-vopt';
                    if (picked === idx) cls += ' selected';
                    if (showExp) {
                        if (idx === it.ans) cls += ' correct';
                        else if (picked === idx && picked !== it.ans) cls += ' wrong';
                    }
                    return `<button type="button" class="${cls}" data-logic-pick="${it.id}" data-idx="${idx}" ${state.submitted ? 'disabled' : ''}>
                        <div class="flex items-center justify-between w-full mb-1.5">
                            <span class="logic-opt-letter">${LETTERS[idx]}</span>
                            <span class="text-[11px] text-slate-400">${esc(opt)}</span>
                        </div>
                        <div class="logic-opt-svg" data-logic-opt="${it.id}" data-opt-idx="${idx}"></div>
                    </button>`;
                }).join('')}
               </div>`
            : `<div class="grid grid-cols-1 sm:grid-cols-2 gap-2.5 pt-1">
                ${it.options.map((opt, idx) => {
                    let cls = 'logic-topt';
                    if (picked === idx) cls += ' selected';
                    if (showExp) {
                        if (idx === it.ans) cls += ' correct';
                        else if (picked === idx && picked !== it.ans) cls += ' wrong';
                    }
                    return `<button type="button" class="${cls}" data-logic-pick="${it.id}" data-idx="${idx}" ${state.submitted ? 'disabled' : ''}>
                        <span class="logic-opt-letter shrink-0">${LETTERS[idx]}</span>
                        <span class="text-left text-xs sm:text-sm leading-snug">${esc(opt)}</span>
                    </button>`;
                }).join('')}
               </div>`;

        const freeRevealBtn = (state.mode === 'free' && !state.submitted && !showExp)
            ? `<button type="button" class="text-xs text-cyan-300 hover:text-cyan-200 underline" data-logic-reveal="${it.id}">💡 Xem đáp án & giải thích</button>` : '';

        const expHtml = showExp
            ? `<div class="mt-2 p-3.5 rounded-xl bg-slate-900/80 border ${picked === it.ans ? 'border-emerald-500/40' : 'border-cyan-500/35'} text-xs sm:text-sm space-y-1">
                <div class="font-bold ${picked === it.ans ? 'text-emerald-300' : 'text-cyan-300'}">
                    ${picked === it.ans ? '✅ Chính xác!' : `💡 Đáp án đúng: ${LETTERS[it.ans]} (${esc(it.options[it.ans])})`}
                </div>
                <div class="text-slate-300 leading-relaxed">${esc(it.exp)}</div>
               </div>` : '';

        return `
        <article id="logic-${it.id}" class="glass-card p-4 sm:p-5 border ${cardBorder} space-y-3">
            <div class="flex flex-wrap items-center justify-between gap-2">
                <div class="flex flex-wrap items-center gap-2">
                    <span class="font-mono text-xs font-extrabold px-2.5 py-0.5 rounded-md bg-cyan-500/15 text-cyan-300 border border-cyan-500/30">Câu ${it.num}</span>
                    ${levelBadge(it.level)}
                    ${it.tag ? `<span class="text-[11px] font-medium px-2 py-0.5 rounded-md bg-slate-800/90 text-slate-300 border border-slate-700">${esc(it.tag)}</span>` : ''}
                </div>
                <div class="flex items-center gap-3">
                    ${freeRevealBtn}
                    <button type="button" class="text-xs px-2 py-0.5 rounded border ${flagged ? 'bg-amber-500/20 text-amber-300 border-amber-500/50' : 'bg-slate-900/60 text-slate-400 border-slate-800 hover:text-amber-300'}" data-logic-flag="${it.id}" title="Đánh dấu câu cần xem lại">
                        🚩 ${flagged ? 'Đã gắn cờ' : 'Gắn cờ'}
                    </button>
                </div>
            </div>
            ${passageHtml}
            <div class="text-sm sm:text-[15px] font-medium text-slate-100 whitespace-pre-line leading-relaxed">${esc(it.q).replace(/`([^`]+)`/g, '<code class="px-1.5 py-0.5 rounded bg-slate-800 text-cyan-300 font-mono text-xs">$1</code>')}</div>
            ${codeHtml}
            ${tableHtml}
            ${visualBoxHtml}
            ${optionsHtml}
            ${expHtml}
        </article>`;
    }

    function hydrateVisuals(part) {
        if (!window.LogicDraw) return;
        const root = $root();
        if (!root) return;
        part.items.forEach((it) => {
            if (it.visual) {
                const el = root.querySelector(`[data-logic-vis="${it.id}"]`);
                if (el) window.LogicDraw.render(el, it.visual);
            }
            if (Array.isArray(it.visualOptions)) {
                it.visualOptions.forEach((optSpec, idx) => {
                    const el = root.querySelector(`[data-logic-opt="${it.id}"][data-opt-idx="${idx}"]`);
                    if (el) window.LogicDraw.render(el, optSpec);
                });
            }
        });
    }

    function renderExam() {
        const root = $root();
        if (!root || !state) return;
        const { EXAM } = getData();
        const partIdx = Math.max(0, EXAM.parts.findIndex((p) => p.id === state.part));
        const part = EXAM.parts[partIdx];
        const res = computeResult(state);

        const partTabs = EXAM.parts.map((p, i) => {
            const ps = res.partStats[i];
            const pct = Math.round((ps.answered / ps.total) * 100);
            const rightLabel = state.submitted ? `${ps.correct}/${ps.total}` : `${ps.answered}/${ps.total}`;
            return `<button type="button" class="vcs-ptab ${p.id === part.id ? 'active' : ''}" data-logic-part="${p.id}">
                <span class="vcs-ptab-n">P${i + 1}</span>
                <span class="vcs-ptab-t">${esc(p.short)}</span>
                <span class="vcs-ptab-s">${rightLabel}</span>
                <span class="vcs-ptab-bar"><i style="width:${pct}%"></i></span>
            </button>`;
        }).join('');

        const qGrid = part.items.map((it) => {
            const ans = state.answers[it.id];
            const flg = state.flags && state.flags[it.id];
            let cls = 'logic-qdot';
            if (state.submitted) {
                cls += ans === it.ans ? ' ok' : ' bad';
            } else {
                if (ans !== undefined) cls += ' done';
                if (flg) cls += ' flag';
            }
            return `<button type="button" class="${cls}" data-logic-jump="logic-${it.id}">${it.num}</button>`;
        }).join('');

        const timerClass = state.remSec <= 60 ? 'text-rose-400 animate-pulse' : state.remSec <= 300 ? 'text-amber-300' : 'text-cyan-300';

        root.innerHTML = `
        <div class="max-w-[1400px] mx-auto pb-12 space-y-5">
            ${state.submitted ? renderResultBanner(res) : ''}

            <div class="grid grid-cols-1 lg:grid-cols-[270px_1fr] gap-5 items-start">
                <!-- Sidebar Sticky -->
                <aside class="glass-card p-4 space-y-4 lg:sticky lg:top-[116px]">
                    <div class="flex items-center justify-between gap-2 pb-3 border-b border-slate-800">
                        <div>
                            <div class="text-[10px] font-mono uppercase text-slate-400">${state.mode === 'exam' ? 'Thời gian còn lại' : 'Chế độ luyện tập'}</div>
                            <div id="logic-timer-val" class="text-2xl font-mono font-extrabold ${state.mode === 'exam' && !state.submitted ? timerClass : 'text-cyan-300'}">
                                ${state.mode === 'exam' ? fmtTime(state.remSec) : '∞ Tự do'}
                            </div>
                        </div>
                        <div class="text-right">
                            <div class="text-[10px] font-mono uppercase text-slate-400">Tiến độ</div>
                            <div class="text-sm font-mono font-bold text-slate-100">${res.answered}/${res.total}</div>
                        </div>
                    </div>

                    <div class="vcs-ptabs">${partTabs}</div>

                    <div class="space-y-2">
                        <div class="text-[11px] font-semibold text-slate-400">Điều hướng câu (${esc(part.short)})</div>
                        <div class="grid grid-cols-5 gap-1.5">${qGrid}</div>
                    </div>

                    <div class="pt-2 border-t border-slate-800 space-y-2">
                        ${!state.submitted
                            ? `<button type="button" class="btn-primary w-full py-2.5 text-xs font-bold" data-logic-act="submit">📤 Nộp bài &amp; Chấm điểm X/160</button>`
                            : `<button type="button" class="btn-primary w-full py-2 text-xs font-bold" data-logic-act="restart">🔄 Làm lại đề mới</button>`
                        }
                        <button type="button" class="btn-secondary w-full py-2 text-xs" data-logic-act="lobby">← Về trang tổng quan Logic</button>
                    </div>
                </aside>

                <!-- Questions Column -->
                <div class="space-y-4">
                    <div class="glass-card p-4 border-l-4 border-cyan-400 flex flex-wrap items-center justify-between gap-2">
                        <div>
                            <h2 class="text-base sm:text-lg font-extrabold text-slate-100">${esc(part.title)}</h2>
                            <p class="text-xs text-slate-400">🎯 ${esc(part.goal)} · Gợi ý ${part.suggestMin} phút</p>
                        </div>
                        <span class="text-xs font-mono px-2.5 py-1 rounded-lg bg-slate-900 border border-slate-800 text-cyan-300">
                            ${part.items[0].num} – ${part.items[part.items.length - 1].num} / 40
                        </span>
                    </div>

                    ${part.items.map(renderQuestionCard).join('')}

                    <div class="flex items-center justify-between pt-2">
                        ${partIdx > 0
                            ? `<button type="button" class="btn-secondary text-xs py-2 px-4" data-logic-part="${EXAM.parts[partIdx - 1].id}">← Phần ${partIdx}</button>`
                            : '<span></span>'}
                        ${partIdx < EXAM.parts.length - 1
                            ? `<button type="button" class="btn-primary text-xs py-2 px-4" data-logic-part="${EXAM.parts[partIdx + 1].id}">Phần ${partIdx + 2} →</button>`
                            : (!state.submitted ? `<button type="button" class="btn-primary text-xs py-2 px-5" data-logic-act="submit">📤 Nộp bài &amp; Xem điểm X/160</button>` : '<span></span>')}
                    </div>
                </div>
            </div>
        </div>`;

        hydrateVisuals(part);
    }

    function startTimer() {
        stopTimer();
        if (!state || state.mode !== 'exam' || state.submitted) return;
        timerId = setInterval(() => {
            if (!state || state.submitted) { stopTimer(); return; }
            state.remSec = Math.max(0, state.remSec - 1);
            saveState();
            const el = document.getElementById('logic-timer-val');
            if (el) {
                el.textContent = fmtTime(state.remSec);
                if (state.remSec <= 60) el.className = 'text-2xl font-mono font-extrabold text-rose-400 animate-pulse';
                else if (state.remSec <= 300) el.className = 'text-2xl font-mono font-extrabold text-amber-300';
            }
            if (state.remSec <= 0) {
                submitExam(true);
            }
        }, 1000);
    }

    function startNew(mode) {
        const { EXAM } = getData();
        state = {
            examId: EXAM.id,
            mode,
            durationSec: EXAM.durationMin * 60,
            remSec: EXAM.durationMin * 60,
            startedAt: Date.now(),
            part: 'p1',
            answers: {},
            flags: {},
            revealed: {},
            submitted: false
        };
        saveState();
        renderExam();
        startTimer();
        window.scrollTo({ top: 0, behavior: 'smooth' });
    }

    function submitExam(isAuto) {
        if (!state || state.submitted) return;
        const res = computeResult(state);
        if (!isAuto && res.answered < res.total) {
            const ok = window.confirm(`Bạn mới trả lời ${res.answered}/${res.total} câu. Bạn có chắc muốn nộp bài ngay bây giờ không?`);
            if (!ok) return;
        }
        state.submitted = true;
        stopTimer();
        saveState();

        const usedSec = state.mode === 'exam'
            ? (state.durationSec - state.remSec)
            : Math.floor((Date.now() - state.startedAt) / 1000);

        const now = new Date();
        const dateStr = `${String(now.getDate()).padStart(2, '0')}/${String(now.getMonth() + 1).padStart(2, '0')} ${String(now.getHours()).padStart(2, '0')}:${String(now.getMinutes()).padStart(2, '0')}`;
        pushHist({
            date: dateStr,
            submittedAt: now.getTime(),
            mode: state.mode,
            usedSec,
            correct: res.correct,
            total: res.total,
            iq: res.iq,
            tierLabel: res.tier.label,
            badge: res.tier.badge
        });
        if (window.NetlabActivity && window.NetlabActivity.record) {
            window.NetlabActivity.record('logic', 1);
        }

        renderExam();
        window.scrollTo({ top: 0, behavior: 'smooth' });
    }

    function bindEvents() {
        const root = $root();
        if (!root || root.dataset.logicBound) return;
        root.dataset.logicBound = '1';

        root.addEventListener('click', (e) => {
            const actEl = e.target.closest('[data-logic-act]');
            if (actEl) {
                const act = actEl.dataset.logicAct;
                if (window.soundManager) window.soundManager.playClick();
                if (act === 'start-exam') return startNew('exam');
                if (act === 'start-free') return startNew('free');
                if (act === 'resume') {
                    state = loadState();
                    if (state) { renderExam(); startTimer(); }
                    return;
                }
                if (act === 'discard') {
                    state = null; saveState(); renderLobby(); return;
                }
                if (act === 'clear-hist') {
                    try { localStorage.removeItem(HIST_KEY); } catch {}
                    renderLobby(); return;
                }
                if (act === 'submit') return submitExam(false);
                if (act === 'restart') return startNew(state ? state.mode : 'exam');
                if (act === 'lobby') {
                    stopTimer();
                    renderLobby();
                    window.scrollTo({ top: 0, behavior: 'smooth' });
                    return;
                }
            }

            const partEl = e.target.closest('[data-logic-part]');
            if (partEl && state) {
                if (window.soundManager) window.soundManager.playClick();
                state.part = partEl.dataset.logicPart;
                saveState();
                renderExam();
                window.scrollTo({ top: 0, behavior: 'smooth' });
                return;
            }

            const pickEl = e.target.closest('[data-logic-pick]');
            if (pickEl && state && !state.submitted) {
                if (window.soundManager) window.soundManager.playClick();
                const qid = pickEl.dataset.logicPick;
                const idx = Number(pickEl.dataset.idx);
                state.answers[qid] = idx;
                saveState();
                renderExam();
                return;
            }

            const flagEl = e.target.closest('[data-logic-flag]');
            if (flagEl && state) {
                const qid = flagEl.dataset.logicFlag;
                state.flags = state.flags || {};
                state.flags[qid] = !state.flags[qid];
                saveState();
                renderExam();
                return;
            }

            const revEl = e.target.closest('[data-logic-reveal]');
            if (revEl && state) {
                const qid = revEl.dataset.logicReveal;
                state.revealed = state.revealed || {};
                state.revealed[qid] = true;
                saveState();
                renderExam();
                return;
            }

            const jumpEl = e.target.closest('[data-logic-jump]');
            if (jumpEl) {
                const target = document.getElementById(jumpEl.dataset.logicJump);
                if (target) target.scrollIntoView({ behavior: 'smooth', block: 'center' });
            }
        });
    }

    function render() {
        bindEvents();
        if (!mounted) {
            mounted = true;
            renderLobby();
        } else if (state && !state.submitted) {
            renderExam();
            startTimer();
        } else {
            renderLobby();
        }
    }

    window.LogicExam = { render };
})();
