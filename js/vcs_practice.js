/**
 * Bộ luyện tập VCS theo lộ trình: Chặng → Module → Bài học (lý thuyết → ví dụ mẫu → bài tập VD/VDC).
 * Dữ liệu: window.VCS_PRACTICE (js/vcs_practice_data.js, sinh bởi tools/vcs/build_vcs_exam.py).
 * Dùng chung #vcs-root và tiện ích của js/vcs_exam.js (md, viewer, checkInput).
 *
 * Thiết kế dựa trên tâm lý học học tập:
 *  - Retrieval practice + spaced repetition (Leitner 1-3-7-16-35 ngày) + interleaving trong phiên ôn.
 *  - Pretesting: đoán trước câu hỏi đầu bài học trước khi đọc lý thuyết.
 *  - Cognitive load (Mayer): chế độ tập trung bỏ nền chuyển động/điều hướng, cột đọc ~70 ký tự, làm mờ phần không đọc.
 *  - Free recall cuối module trước khi xem tóm tắt; "bước tiếp theo" rõ ràng, mục tiêu ngày & chuỗi ngày nhẹ nhàng.
 */
(function () {
    'use strict';

    const LS = 'vcs_practice_v2';
    const PYODIDE = 'https://cdn.jsdelivr.net/pyodide/v0.26.4/full/';
    const X = () => window.vcsExam;
    const D = () => window.VCS_PRACTICE;
    const LV_CLS = { TH: 'bg-sky-900/60 text-sky-200 border-sky-600/50', VD: 'bg-violet-900/60 text-violet-200 border-violet-600/50', VDC: 'bg-rose-900/60 text-rose-200 border-rose-600/50' };
    const TYPE = { mcq: 'Trắc nghiệm', multi: 'Chọn nhiều đáp án', input: 'Điền đáp án', short: 'Tự luận', codebug: 'Tìm dòng lỗi', pycode: 'Lập trình Python' };
    const REVIEWABLE = new Set(['mcq', 'multi', 'input', 'codebug']);
    const BOX_DAYS = [0, 1, 3, 7, 16, 35];
    const DAILY_GOAL = 10;
    const REVIEW_MAX = 15;
    const POMO_FOCUS = 25 * 60e3;
    const POMO_BREAK = 5 * 60e3;
    let bound = false;
    let cur = null;
    let pyReady = null;
    let st = null;
    let IDX = null;
    let observer = null;
    let pomoTimer = null;
    let pomoRingTimer = null;
    let pomoTitleTimer = null;
    let pomoOrigTitle = null;

    const S = () => {
        if (!st) { try { st = JSON.parse(localStorage.getItem(LS)) || {}; } catch { st = {}; } }
        ['done', 'ans', 'code', 'hint', 'shown', 'open', 'srs', 'days'].forEach((k) => { st[k] = st[k] || {}; });
        return st;
    };
    const save = () => { try { localStorage.setItem(LS, JSON.stringify(S())); } catch { /* quota */ } };
    const strip = (h) => h.replace(/^<p class="my-1.5">|<\/p>$/g, '');
    const dayKey = (d = new Date()) => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;

    // xáo phương án cố định theo id (đáp án gốc ở các index đầu)
    function order(it) {
        let h = 2166136261;
        for (const c of it.id + it.q.length) h = Math.imul(h ^ c.charCodeAt(0), 16777619);
        const idx = it.options.map((_, i) => i);
        for (let i = idx.length - 1; i > 0; i--) {
            h = Math.imul(h ^ (h >>> 15), 2246822507) >>> 0;
            const j = h % (i + 1);
            [idx[i], idx[j]] = [idx[j], idx[i]];
        }
        return idx;
    }

    const findMod = (id) => D().modules.find((m) => m.id === id);
    const items = (m) => m.lessons.flatMap((l) => l.items);
    const doneCount = (m) => items(m).filter((it) => S().done[it.id]).length;
    const lvBadge = (lv) => `<span class="text-[10px] font-bold px-1.5 py-0.5 rounded border ${LV_CLS[lv]}" title="${X().esc(D().levels[lv])}">${lv}</span>`;
    const lookup = (id) => {
        if (!IDX) {
            IDX = {};
            D().modules.forEach((m) => m.lessons.forEach((l, li) => l.items.forEach((it) => { IDX[it.id] = { it, m, li }; })));
        }
        return IDX[id];
    };
    const itemOf = (id) => { const x = lookup(id); return x && x.it; };
    const readMin = (les) => Math.max(1, Math.round((les.body + ' ' + (les.example || '')).split(/\s+/).length / 180));

    // ------------------------------------------------------------ học tập: lặp lại ngắt quãng, nhật ký ngày
    function logDay(it) {
        const d = S().days[dayKey()] || (S().days[dayKey()] = []);
        if (!d.includes(it.id)) d.push(it.id);
    }
    function grade(it, ok) {
        logDay(it);
        if (!REVIEWABLE.has(it.type)) return;
        const r = S().srs[it.id] || { box: 0 };
        if (ok) { r.box = Math.min(r.box + 1, BOX_DAYS.length - 1); r.due = Date.now() + BOX_DAYS[r.box] * 864e5; } else { r.box = 0; r.due = Date.now() + 10 * 60e3; r.lapses = (r.lapses || 0) + 1; }
        S().srs[it.id] = r;
    }
    const dueList = () => {
        const now = Date.now();
        return Object.entries(S().srs).filter(([id, r]) => r.due <= now && lookup(id)).sort((a, b) => a[1].due - b[1].due).map(([id]) => lookup(id));
    };
    function interleave(list) { // trộn xoay vòng giữa các module
        const groups = new Map();
        list.forEach((x) => { if (!groups.has(x.m.id)) groups.set(x.m.id, []); groups.get(x.m.id).push(x); });
        const qs = [...groups.values()], out = [];
        while (qs.some((q) => q.length)) qs.forEach((q) => { if (q.length) out.push(q.shift()); });
        return out;
    }
    function streak() {
        const d = new Date();
        if (!S().days[dayKey(d)]) d.setDate(d.getDate() - 1);
        let n = 0;
        while (S().days[dayKey(d)]) { n++; d.setDate(d.getDate() - 1); }
        return n;
    }
    function nextUp() {
        for (const m of D().modules) {
            for (let li = 0; li < m.lessons.length; li++) {
                const it = m.lessons[li].items.find((x) => !S().done[x.id]);
                if (it) return { m, li, it };
            }
        }
        return null;
    }

    // ------------------------------------------------------------ chế độ tập trung & pomodoro
    function setFocus(on) {
        document.body.classList.toggle('vcs-focus', !!on);
        const b = document.getElementById('p-focus-btn');
        if (b) b.innerHTML = on ? '✕ Thoát tập trung' : '🎯 Tập trung';
    }
    const fmt = (ms) => { const s = Math.max(0, Math.ceil(ms / 1000)); return `${String(Math.floor(s / 60)).padStart(2, '0')}:${String(s % 60).padStart(2, '0')}`; };
    function stopPomoAlarm() {
        if (pomoRingTimer) { clearInterval(pomoRingTimer); pomoRingTimer = null; }
        if (pomoTitleTimer) { clearInterval(pomoTitleTimer); pomoTitleTimer = null; }
        if (pomoOrigTitle !== null) { document.title = pomoOrigTitle; pomoOrigTitle = null; }
        const old = document.getElementById('p-pomo-alert');
        if (old) old.remove();
    }
    function startTitleFlash(flashText) {
        if (pomoTitleTimer) clearInterval(pomoTitleTimer);
        if (pomoOrigTitle === null) pomoOrigTitle = document.title;
        let on = true;
        document.title = flashText;
        pomoTitleTimer = setInterval(() => {
            on = !on;
            document.title = on ? flashText : pomoOrigTitle;
        }, 1000);
    }
    function playPomoSound(kind) {
        try {
            if (window.soundManager) {
                if (kind === 'break-end' && typeof window.soundManager.playBreakEnd === 'function') {
                    window.soundManager.playBreakEnd();
                } else if (kind === 'break-start' && typeof window.soundManager.playBreakStart === 'function') {
                    window.soundManager.playBreakStart();
                } else if (typeof window.soundManager.playAlarm === 'function') {
                    window.soundManager.playAlarm();
                }
            }
        } catch {}
    }
    function showPomoModal(kind) {
        stopPomoAlarm();
        const isEnd = kind === 'break-end';
        const title = isEnd ? '⏰ Hết 5 phút giải lao!' : '☕ Hết 25 phút tập trung!';
        const desc = isEnd
            ? 'Đã đến lúc quay lại phiên học tiếp theo. Hãy thử tự nhớ lại 1–2 ý chính vừa học trước khi đọc tiếp.'
            : 'Bộ đếm nghỉ giải lao 05:00 đã tự động bắt đầu. Hãy đứng dậy, uống nước, nhìn ra xa — hết 5 phút hệ thống sẽ đổ chuông gọi bạn quay lại.';
        const flashTitle = isEnd ? '⏰ HẾT 5P GIẢI LAO! • NETLAB' : '☕ NGHỈ 5 PHÚT! • NETLAB';
        const mutedNote = (window.soundManager && window.soundManager.muted)
            ? '<div class="text-[11px] text-amber-300/90 mt-2">🔇 Âm thanh đang tắt (Mute) — bật lại loa trên thanh điều hướng nếu muốn nghe chuông.</div>'
            : '';

        // 1) Phát tiếng kêu chuông báo (hết 5p giải lao lặp tối đa 4 hồi đến khi tắt)
        playPomoSound(kind);
        if (isEnd) {
            let rings = 1;
            pomoRingTimer = setInterval(() => {
                if (rings >= 4) { clearInterval(pomoRingTimer); pomoRingTimer = null; return; }
                rings++;
                playPomoSound('break-end');
            }, 3500);
        }

        // 2) Nhấp nháy tiêu đề tab
        startTitleFlash(flashTitle);

        // 3) Thông báo hệ thống (Desktop Notification) khi đã được cấp quyền
        try {
            if ('Notification' in window && Notification.permission === 'granted') {
                const n = new Notification(title, {
                    body: desc,
                    icon: 'assets/favicon-32.png',
                    tag: 'netlab-pomodoro',
                    requireInteraction: isEnd,
                });
                n.onclick = () => { window.focus(); n.close(); };
            }
        } catch {}

        // 4) Hộp thông báo nổi bật trên màn hình (không tự biến mất)
        const box = document.createElement('div');
        box.id = 'p-pomo-alert';
        box.setAttribute('role', 'alertdialog');
        box.setAttribute('aria-live', 'assertive');
        box.className = 'fixed inset-0 z-[9998] flex items-center justify-center p-4 bg-slate-950/75 backdrop-blur-sm';
        box.innerHTML = `<div class="w-full max-w-md rounded-2xl border ${isEnd ? 'border-amber-400/60 shadow-[0_0_40px_rgba(251,191,36,0.28)]' : 'border-emerald-400/50 shadow-[0_0_35px_rgba(52,211,153,0.22)]'} bg-slate-900/95 p-5 text-slate-100">
            <div class="flex items-start gap-3">
                <div class="text-3xl leading-none select-none animate-bounce">${isEnd ? '⏰' : '☕'}</div>
                <div class="flex-1 min-w-0">
                    <h3 class="text-base font-extrabold ${isEnd ? 'text-amber-300' : 'text-emerald-300'}">${title}</h3>
                    <p class="text-xs leading-relaxed text-slate-300 mt-1.5">${desc}</p>
                    ${mutedNote}
                </div>
            </div>
            <div class="mt-4 flex flex-wrap items-center justify-end gap-2">
                ${isEnd
                    ? `<button type="button" data-pomo-act="start-focus" class="px-3.5 py-2 rounded-lg text-xs font-bold bg-cyan-500 hover:bg-cyan-400 text-slate-950 transition">🍅 Bắt đầu 25p mới</button>
                       <button type="button" data-pomo-act="start-break" class="px-3 py-2 rounded-lg text-xs font-semibold bg-emerald-500/20 hover:bg-emerald-500/30 text-emerald-300 border border-emerald-500/40 transition">☕ Nghỉ thêm 5p</button>
                       <button type="button" data-pomo-act="dismiss" class="px-3 py-2 rounded-lg text-xs font-semibold bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700 transition">🔕 Tắt chuông & Đóng</button>`
                    : `<button type="button" data-pomo-act="dismiss" class="px-3.5 py-2 rounded-lg text-xs font-bold bg-emerald-500 hover:bg-emerald-400 text-slate-950 transition">✓ Đã hiểu (đang đếm 5p)</button>
                       <button type="button" data-pomo-act="start-focus" class="px-3 py-2 rounded-lg text-xs font-semibold bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700 transition">⏭ Học tiếp 25p</button>`}
            </div>
        </div>`;
        box.addEventListener('click', (ev) => {
            const btn = ev.target.closest('[data-pomo-act]');
            if (!btn) {
                if (ev.target === box) stopPomoAlarm();
                return;
            }
            const a = btn.getAttribute('data-pomo-act');
            stopPomoAlarm();
            if (a === 'start-focus') startPomoPhase('focus');
            else if (a === 'start-break') startPomoPhase('break');
        });
        document.body.appendChild(box);
    }
    function startPomoPhase(phase) {
        if (window.soundManager) window.soundManager.init();
        S().pomo = { phase, endAt: Date.now() + (phase === 'break' ? POMO_BREAK : POMO_FOCUS) };
        save();
        if (!pomoTimer) pomoTimer = setInterval(pomoTick, 1000);
        pomoTick();
    }
    function pomoTick() {
        const p = S().pomo;
        const el = document.getElementById('p-pomo');
        if (!p) {
            if (el) {
                el.textContent = '🍅 25:00';
                el.classList.remove('border-emerald-500/60', 'text-emerald-300', 'border-amber-500/60', 'text-amber-300');
            }
            clearInterval(pomoTimer); pomoTimer = null;
            return;
        }
        const left = p.endAt - Date.now();
        if (left <= 0) {
            if (p.phase === 'focus') {
                S().pomo = { phase: 'break', endAt: Date.now() + POMO_BREAK };
                X().toast('🍅 Hết 25 phút tập trung — bắt đầu nghỉ giải lao 5 phút!', 'ok');
                save();
                showPomoModal('break-start');
            } else {
                S().pomo = null;
                X().toast('⏰ Hết 5 phút giải lao — quay lại học thôi!', 'info');
                save();
                showPomoModal('break-end');
            }
            return pomoTick();
        }
        if (el) {
            el.textContent = `${p.phase === 'focus' ? '🍅' : '☕'} ${fmt(left)}`;
            el.classList.toggle('border-emerald-500/60', p.phase === 'break');
            el.classList.toggle('text-emerald-300', p.phase === 'break');
            el.classList.toggle('border-amber-500/60', p.phase === 'focus');
            el.classList.toggle('text-amber-300', p.phase === 'focus');
        }
    }
    function pomoToggle() {
        stopPomoAlarm();
        if (S().pomo) {
            S().pomo = null;
            save();
            pomoTick();
            return;
        }
        // Mở khóa AudioContext & xin quyền Desktop Notification ngay lúc người dùng bấm bắt đầu
        if (window.soundManager) window.soundManager.init();
        try {
            if ('Notification' in window && Notification.permission === 'default') {
                Notification.requestPermission().catch(() => {});
            }
        } catch {}
        startPomoPhase('focus');
    }
    function headerTools() {
        return `<button id="p-pomo" class="btn-secondary text-xs py-1.5 px-2.5 font-mono" data-action="p-pomo" title="Pomodoro: 25 phút tập trung / 5 phút giải lao (có chuông & thông báo khi hết giờ)">🍅 25:00</button>
            <button id="p-focus-btn" class="btn-secondary text-xs py-1.5 px-2.5" data-action="p-focus" title="Ẩn điều hướng & nền chuyển động, làm mờ phần không đọc (Esc để thoát)">${S().focus ? '✕ Thoát tập trung' : '🎯 Tập trung'}</button>`;
    }
    function spotlight() {
        if (observer) observer.disconnect();
        const secs = [...document.querySelectorAll('section.p-lesson')];
        if (!secs.length || !('IntersectionObserver' in window)) return;
        observer = new IntersectionObserver((ents) => {
            ents.forEach((e) => { if (e.isIntersecting) { secs.forEach((s) => s.classList.remove('p-active')); e.target.classList.add('p-active'); } });
        }, { rootMargin: '-30% 0px -60% 0px' });
        secs.forEach((s) => observer.observe(s));
        secs[0].classList.add('p-active');
    }

    // ------------------------------------------------------------ home
    function homeSection() {
        bind();
        setFocus(false);
        if (!D() || !D().stages) return '';
        const esc = X().esc;
        const all = D().modules.flatMap(items);
        const totalDone = all.filter((it) => S().done[it.id]).length;
        const today = (S().days[dayKey()] || []).length;
        const due = dueList().length;
        const nx = nextUp();
        const pct = Math.min(1, today / DAILY_GOAL);
        const ring = `<svg viewBox="0 0 36 36" class="w-14 h-14 -rotate-90"><circle cx="18" cy="18" r="15.5" fill="none" stroke="#1e293b" stroke-width="4"/>
            <circle cx="18" cy="18" r="15.5" fill="none" stroke="${pct >= 1 ? '#34d399' : '#22d3ee'}" stroke-width="4" stroke-linecap="round" stroke-dasharray="${(pct * 97.4).toFixed(1)} 97.4"/></svg>`;
        const dash = `<div class="grid gap-3 md:grid-cols-3">
            <div class="rounded-xl border border-cyan-500/50 bg-gradient-to-br from-cyan-950/60 to-indigo-950/40 p-4 flex flex-col gap-2">
                <div class="text-[11px] uppercase tracking-wider text-cyan-300 font-bold">▶ Bước tiếp theo</div>
                ${nx ? `<div class="text-sm text-slate-100 font-semibold leading-snug">${nx.m.icon} ${esc(nx.m.title)}</div>
                    <div class="text-xs text-slate-400">Bài học ${nx.li + 1}: ${esc(nx.m.lessons[nx.li].title)}</div>
                    <button class="btn-primary text-sm py-2 px-3 mt-auto" data-action="p-continue">${totalDone ? 'Tiếp tục học' : 'Bắt đầu từ bài đầu tiên'}</button>`
                : '<div class="text-sm text-emerald-300">🎉 Bạn đã làm hết lộ trình. Hãy duy trì bằng phiên ôn tập ngắt quãng.</div>'}
            </div>
            <div class="rounded-xl border ${due ? 'border-amber-500/60 bg-amber-950/30' : 'border-slate-700/60 bg-slate-950/30'} p-4 flex flex-col gap-2">
                <div class="text-[11px] uppercase tracking-wider text-amber-300 font-bold">🔁 Ôn tập ngắt quãng</div>
                <div class="text-sm text-slate-200">${due ? `<b class="text-amber-200 text-lg">${due}</b> bài đến hạn ôn` : 'Chưa có bài đến hạn'}</div>
                <div class="text-[11px] text-slate-400 leading-snug">Bài đã làm sẽ quay lại sau 1 → 3 → 7 → 16 → 35 ngày (làm sai thì quay lại sớm). Các chủ đề được trộn lẫn để rèn khả năng tự nhận ra cần dùng kiến thức nào.</div>
                ${due ? `<button class="btn-primary text-sm py-2 px-3 mt-auto" data-action="p-review">Ôn ${Math.min(due, REVIEW_MAX)} bài (~${Math.max(3, Math.min(due, REVIEW_MAX))} phút)</button>` : ''}
            </div>
            <div class="rounded-xl border border-slate-700/60 bg-slate-950/30 p-4 flex items-center gap-3">
                <div class="relative">${ring}<div class="absolute inset-0 flex items-center justify-center text-xs font-bold text-slate-100">${today}/${DAILY_GOAL}</div></div>
                <div class="text-xs text-slate-300 leading-relaxed"><div class="text-[11px] uppercase tracking-wider text-slate-400 font-bold">Hôm nay</div>
                    ${today >= DAILY_GOAL ? '✅ Đạt mục tiêu ngày!' : `Còn ${DAILY_GOAL - today} bài để đạt mục tiêu ngày`}<br>🔥 Chuỗi ${streak()} ngày học liên tiếp<br>
                    <span class="text-slate-500">Học đều mỗi ngày một ít hiệu quả hơn học dồn.</span></div>
            </div></div>`;
        const stages = Object.entries(D().stages).map(([sid, sg]) => {
            const mods = D().modules.filter((m) => String(m.stage) === sid);
            const its = mods.flatMap(items);
            const d = its.filter((it) => S().done[it.id]).length;
            const isOpen = S().open['stage' + sid] !== undefined ? S().open['stage' + sid] : (d < its.length);
            return `<details class="rounded-xl border border-slate-700/60 bg-slate-950/30" data-stage="${sid}" ${isOpen ? 'open' : ''}>
                <summary class="cursor-pointer px-3 py-2 flex flex-wrap items-center gap-2">
                    <span class="text-sm font-bold text-cyan-300">${esc(sg.title)}</span>
                    <span class="text-[11px] text-slate-400 flex-1 min-w-[200px]">${esc(sg.desc)}</span>
                    <span class="text-[11px] font-mono ${d === its.length ? 'text-emerald-300' : 'text-slate-400'}">${d}/${its.length}</span>
                </summary>
                <div class="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-2 p-3 pt-1">${mods.map((m) => {
                    const dn = doneCount(m), n = items(m).length;
                    const vdc = items(m).filter((it) => it.lv === 'VDC').length;
                    return `<button class="text-left rounded-xl border ${nx && nx.m === m ? 'border-cyan-400/80 ring-1 ring-cyan-400/40' : 'border-slate-700/70'} bg-slate-950/50 hover:border-cyan-500/60 p-3 flex gap-3 items-start" data-action="p-open" data-mod="${m.id}">
                        <span class="text-xl">${m.icon}</span>
                        <span class="flex-1"><span class="block text-sm font-semibold text-slate-100 leading-snug">${esc(m.title)}</span>
                        <span class="block text-[11px] text-slate-400 mt-0.5">~${m.minutes}′ · ${m.lessons.length} bài học · ${n} bài tập (${n - vdc} VD, ${vdc} VDC) · <span class="${dn === n ? 'text-emerald-300' : dn ? 'text-amber-300' : ''}">${dn}/${n}</span></span>
                        <span class="block h-1 mt-1.5 rounded bg-slate-800 overflow-hidden"><span class="block h-full ${dn === n ? 'bg-emerald-500/80' : 'bg-cyan-500/70'}" style="width:${(dn / n) * 100}%"></span></span></span>
                    </button>`;
                }).join('')}</div></details>`;
        }).join('');
        return `<div class="glass-card p-5 mt-4 space-y-3">
            <div class="flex flex-wrap items-center gap-2">
                <h3 class="text-sm font-bold text-slate-100 flex-1">📚 Lộ trình ôn tập: từ CCNA tới Network Security</h3>
                <span class="text-[11px] font-mono text-slate-400">Đã làm ${totalDone}/${all.length}</span>
                ${totalDone ? '<button class="btn-secondary text-[11px] py-1 px-2" data-action="p-reset-all">Xóa tiến độ</button>' : ''}
            </div>
            ${dash}
            <div class="text-[11px] text-slate-400 leading-relaxed">Cách học hiệu quả: <b>đoán trước</b> câu hỏi đầu bài → đọc lý thuyết & ví dụ mẫu → <b>tự làm</b> bài tập trước khi xem gợi ý → đọc <b class="text-amber-300">🧠 tư duy giải</b> → cuối module <b>tự nhớ lại</b> rồi mới xem tóm tắt → quay lại <b>ôn ngắt quãng</b>.
                ${lvBadge('VD')} vận dụng trực tiếp · ${lvBadge('VDC')} nhiều bước, có bẫy.</div>
            ${stages}</div>`;
    }

    // ------------------------------------------------------------ module view
    function open(id, lessonIdx, itemId) {
        const m = findMod(id);
        if (!m) return;
        X().leave();
        cur = m;
        render();
        const el = (itemId && document.getElementById('p-item-' + itemId)) || (lessonIdx !== undefined && document.getElementById('p-lesson-' + lessonIdx));
        if (el) el.scrollIntoView({ block: itemId ? 'center' : 'start' }); else window.scrollTo({ top: 0 });
    }

    function pretest(les) {
        const first = les.items.find((it) => it.type !== 'pycode');
        if (!first || S().done[first.id]) return '';
        const g = S().ans[first.id + ':guess'] || '';
        return `<div class="mt-2 mb-3 rounded-xl border border-fuchsia-600/40 bg-fuchsia-950/20 p-3">
            <div class="text-xs font-bold text-fuchsia-300">🔮 Đoán trước khi đọc <span class="font-normal text-slate-400">– đoán sai cũng giúp bạn nhớ lâu hơn khi đọc đáp án</span></div>
            <div class="text-sm text-slate-200 mt-1">${md1(first.q)}</div>
            <input type="text" class="vcs-in w-full mt-2 text-sm" data-pfield="${first.id}:guess" value="${X().esc(g)}" placeholder="Dự đoán nhanh của bạn (vài chữ là đủ)…">
        </div>`;
    }
    const md1 = (t) => X().md(t.split('\n```')[0]); // chỉ phần đề, bỏ khối dữ liệu dài

    function render() {
        const m = cur, esc = X().esc, md = X().md;
        const mods = D().modules, i = mods.indexOf(m);
        const nav = (j, label) => (mods[j] ? `<button class="btn-secondary text-xs py-1.5 px-2.5" data-action="p-open" data-mod="${mods[j].id}">${label}</button>` : '');
        const prereq = m.prereq.map((p) => {
            const pm = findMod(p);
            const ok = pm && doneCount(pm) === items(pm).length;
            return pm ? `<button class="underline ${ok ? 'text-emerald-300' : 'text-amber-300'}" data-action="p-open" data-mod="${p}">${pm.icon} ${esc(pm.title)}${ok ? ' ✔' : ''}</button>` : '';
        }).join(' · ');
        let k = 0;
        const lessons = m.lessons.map((les, li) => {
            const its = les.items.map((it) => `<div id="p-item-${it.id}">${renderItem(it, ++k)}</div>`).join('');
            return `<section id="p-lesson-${li}" class="p-lesson glass-card p-4 sm:p-6 mt-3 scroll-mt-24">
                <div class="flex flex-wrap items-baseline gap-2"><h3 class="text-base sm:text-lg font-extrabold text-slate-100 flex-1">📖 Bài học ${li + 1}. ${esc(les.title)}</h3>
                <span class="text-[11px] text-slate-500">⏱ ~${readMin(les)} phút đọc · ${les.items.length} bài tập</span></div>
                ${pretest(les)}
                ${les.plain ? `<div class="p-plain p-read"><div class="p-plain-h">💬 Nói nôm na</div>${md(les.plain)}</div>` : ''}
                <div class="p-read text-sm text-slate-300 mt-1">${md(les.body)}</div>
                ${m.id === 'wbs1_ddos' && li === 0 ? '<div id="ddos-sim-mount" class="mt-4"></div>' : ''}
                ${window.WbsSims && window.WbsSims.has(m.id, li) ? `<div class="mt-4" data-wbs-sim="${m.id}:${li}"></div>` : ''}
                ${les.example ? `<details class="mt-3 rounded-xl border border-emerald-700/40 bg-emerald-950/20 p-3" open>
                    <summary class="cursor-pointer text-sm font-bold text-emerald-300">📝 Ví dụ mẫu – giải từng bước</summary>
                    <div class="p-read text-sm text-slate-200 mt-1">${md(les.example)}</div></details>` : ''}
                ${its ? `<div class="mt-4 pt-3 border-t border-slate-800 space-y-4"><div class="text-sm font-bold text-slate-100">✍️ Vận dụng bài học ${li + 1} <span class="text-[11px] font-normal text-slate-400">– tự làm trước, chỉ mở gợi ý khi thật sự bí</span></div>${its}</div>` : ''}
            </section>`;
        }).join('');
        const recalled = S().shown['sum:' + m.id];
        X().root().innerHTML = `
            <div class="sticky top-0 z-30 glass-card p-3 !rounded-2xl">
                <div class="flex flex-wrap items-center gap-2">
                    <button class="btn-secondary text-xs py-1.5 px-2.5" data-action="home">← Trang luyện thi</button>
                    <div class="flex-1 min-w-[180px] text-sm font-bold text-slate-100 truncate">${m.icon} ${esc(m.title)}</div>
                    <span id="p-count" class="text-xs text-slate-400 font-mono">${doneCount(m)}/${items(m).length} xong</span>
                    ${headerTools()}${nav(i - 1, '←')}${nav(i + 1, '→')}
                </div>
                <div class="h-1 mt-2 rounded bg-slate-800 overflow-hidden"><div id="p-bar" class="h-full bg-gradient-to-r from-cyan-500 to-emerald-400 transition-all" style="width:${(doneCount(m) / items(m).length) * 100}%"></div></div>
            </div>
            <div class="glass-card p-4 sm:p-6 mt-3 grid gap-4 md:grid-cols-2">
                <div><div class="text-[11px] uppercase tracking-wider text-cyan-400 font-bold">${esc(D().stages[String(m.stage)].title)} · ~${m.minutes} phút</div>
                    <div class="text-sm font-bold text-slate-100 mt-1">🎯 Sau module này bạn làm được</div>
                    <ul class="list-disc pl-5 text-sm text-slate-300 mt-1 space-y-0.5">${m.goals.map((g) => `<li>${esc(g)}</li>`).join('')}</ul>
                    ${prereq ? `<div class="text-xs text-slate-400 mt-2">🔗 Nên học trước: ${prereq}</div>` : ''}</div>
                <div><div class="text-sm font-bold text-slate-100">🗂️ Nội dung</div>
                    <ol class="list-decimal pl-5 text-sm mt-1 space-y-0.5">${m.lessons.map((l, li) => `<li><a href="#" class="text-cyan-300 hover:underline" data-action="p-goto" data-idx="${li}">${esc(l.title)}</a>
                        <span class="text-[11px] text-slate-500">${l.items.map((it) => (S().done[it.id] ? '✔' : it.lv)).join(' ')}</span></li>`).join('')}</ol>
                    <div class="text-[11px] text-slate-500 mt-2">Mẹo: bật <b>🎯 Tập trung</b> + <b>🍅</b> để học 25 phút liền mạch, chỉ bài học đang đọc được làm nổi bật.</div></div>
            </div>
            ${lessons}
            ${m.summary ? `<div class="glass-card p-4 sm:p-6 mt-3 border border-amber-600/30">
                <div class="text-sm font-bold text-amber-300">🧩 Tự nhớ lại trước khi xem tóm tắt</div>
                <div class="text-xs text-slate-400 mt-0.5">Không cuộn lên trên – viết ra 3–5 ý quan trọng nhất bạn còn nhớ. Việc tự lấy lại kiến thức từ trí nhớ giúp nhớ lâu hơn nhiều so với đọc lại.</div>
                <textarea class="vcs-ta w-full h-24 mt-2" data-pfield="sum:${m.id}" placeholder="1. …&#10;2. …&#10;3. …">${esc(S().ans['sum:' + m.id] || '')}</textarea>
                ${recalled ? '' : `<button class="btn-primary text-xs py-1.5 px-3 mt-2" data-action="p-recall" data-mod="${m.id}">So với tóm tắt</button>`}
                <div class="text-sm text-slate-200 mt-2 ${recalled ? '' : 'p-blur'}" id="p-summary" aria-hidden="${recalled ? 'false' : 'true'}">${md(m.summary)}</div></div>` : ''}
            <div class="flex justify-between mt-3">${nav(i - 1, '← Module trước')}<span></span>${nav(i + 1, 'Module sau →')}</div>`;
        setFocus(S().focus);
        pomoTick();
        spotlight();
        const simEl = document.getElementById('ddos-sim-mount');
        if (simEl && window.DdosSimulator) window.DdosSimulator.mount(simEl);
        else if (window.DdosSimulator) window.DdosSimulator.stop();
        if (window.WbsSims) window.WbsSims.mountAll(X().root());
    }

    // ------------------------------------------------------------ phiên ôn tập ngắt quãng (trộn chủ đề)
    function startReview() {
        const due = interleave(dueList()).slice(0, REVIEW_MAX);
        if (!due.length) { X().toast('Chưa có bài nào đến hạn ôn.', 'ok'); return; }
        const s = S();
        due.forEach(({ it }) => { ['', ':r'].forEach((k) => delete s.ans[it.id + k]); delete s.hint[it.id]; delete s.shown[it.id]; });
        save();
        X().leave();
        cur = { id: 'review', review: true, icon: '🔁', title: 'Ôn tập ngắt quãng – trộn chủ đề', lessons: [{ title: '', items: due.map((x) => x.it) }] };
        const esc = X().esc;
        X().root().innerHTML = `
            <div class="sticky top-0 z-30 glass-card p-3 !rounded-2xl"><div class="flex flex-wrap items-center gap-2">
                <button class="btn-secondary text-xs py-1.5 px-2.5" data-action="home">← Trang luyện thi</button>
                <div class="flex-1 min-w-[180px] text-sm font-bold text-slate-100">🔁 Ôn tập ngắt quãng (${due.length} bài)</div>
                <span id="p-count" class="text-xs text-slate-400 font-mono"></span>${headerTools()}</div>
                <div class="h-1 mt-2 rounded bg-slate-800 overflow-hidden"><div id="p-bar" class="h-full bg-gradient-to-r from-amber-500 to-emerald-400 transition-all" style="width:0%"></div></div></div>
            <div class="glass-card p-4 mt-3 text-sm text-slate-300 p-read">Các bài được <b>trộn từ nhiều chủ đề</b>: trước khi trả lời, hãy tự hỏi "bài này cần kiến thức nào?". Trả lời đúng ⇒ bài sẽ quay lại sau khoảng thời gian dài hơn; sai ⇒ quay lại sớm. Không xem lại lý thuyết trước khi trả lời.</div>
            <section class="p-lesson p-active glass-card p-4 sm:p-6 mt-3 space-y-4">${due.map((x, n) => `<div>
                <div class="text-[11px] text-slate-500 mb-1">📂 ${x.m.icon} ${esc(x.m.title)} · <a href="#" class="underline hover:text-cyan-300" data-action="p-open" data-mod="${x.m.id}" data-idx="${x.li}">xem lại bài học ${x.li + 1}</a></div>
                <div id="p-item-${x.it.id}">${renderItem(x.it, n + 1)}</div></div>`).join('')}</section>`;
        updateCount();
        setFocus(S().focus);
        pomoTick();
        window.scrollTo({ top: 0 });
    }

    function answered(it) {
        const s = S();
        return it.type === 'mcq' ? s.ans[it.id] !== undefined : s.ans[it.id + ':r'] !== undefined;
    }
    function updateCount() {
        const c = document.getElementById('p-count'), bar = document.getElementById('p-bar');
        const list = items(cur);
        const n = cur.review ? list.filter(answered).length : doneCount(cur);
        if (c) c.textContent = `${n}/${list.length} ${cur.review ? 'đã ôn' : 'xong'}`;
        if (bar) bar.style.width = `${(n / list.length) * 100}%`;
        if (cur.review && n === list.length) X().toast('✅ Xong phiên ôn tập! Lặp lại ngắt quãng giúp kiến thức vào trí nhớ dài hạn.', 'ok');
    }

    function rerender(it) {
        const box = document.getElementById('p-item-' + it.id);
        if (box) box.innerHTML = renderItem(it, items(cur).indexOf(it) + 1);
        updateCount();
    }

    function optionList(it, kind, isSel, clsOf) {
        const md = X().md;
        return order(it).map((oi, pos) => `<label class="flex gap-2 items-start p-2 rounded-lg border ${clsOf(oi)} cursor-pointer text-sm">
            <input type="${kind}" class="mt-1" name="p-${it.id}" data-action="p-${it.type}" data-item="${it.id}" data-opt="${oi}" ${isSel(oi) ? 'checked' : ''}>
            <span><b class="text-slate-400">${'ABCDEF'[pos]}.</b> ${strip(md(it.options[oi]))}</span></label>`).join('');
    }

    function renderItem(it, k) {
        const s = S(), esc = X().esc, md = X().md;
        const done = s.done[it.id], shown = s.shown[it.id];
        const res = s.ans[it.id + ':r'];
        let body = '';
        if (it.type === 'mcq') {
            const pick = s.ans[it.id];
            body = optionList(it, 'radio', (oi) => pick === oi, (oi) => (pick === undefined ? 'border-slate-700 hover:border-cyan-500/60'
                : oi === it.answer ? 'border-emerald-500/70 bg-emerald-950/30' : oi === pick ? 'border-rose-500/70 bg-rose-950/30' : 'border-slate-800 opacity-70'));
            if (pick !== undefined) body += verdict(pick === it.answer);
        } else if (it.type === 'multi') {
            const sel = s.ans[it.id] || [];
            const graded = res !== undefined;
            body = '<div class="text-[11px] text-slate-400 mb-1">Chọn <b>tất cả</b> phương án đúng (có thể nhiều hơn một).</div>'
                + optionList(it, 'checkbox', (oi) => sel.includes(oi), (oi) => (!graded ? (sel.includes(oi) ? 'border-cyan-500/70 bg-cyan-950/30' : 'border-slate-700 hover:border-cyan-500/60')
                    : it.answers.includes(oi) ? 'border-emerald-500/70 bg-emerald-950/30' : sel.includes(oi) ? 'border-rose-500/70 bg-rose-950/30' : 'border-slate-800 opacity-70'))
                + `<button class="btn-primary text-xs py-1.5 px-3 mt-2" data-action="p-check" data-item="${it.id}">Kiểm tra</button>${graded ? verdict(res) : ''}`;
        } else if (it.type === 'input') {
            body = `<div class="flex flex-wrap gap-2"><input type="text" class="vcs-in flex-1 min-w-[220px] font-mono" data-pfield="${it.id}" value="${esc(s.ans[it.id] || '')}" placeholder="${esc(it.placeholder || '')}">
                <button class="btn-primary text-xs py-1.5 px-3" data-action="p-check" data-item="${it.id}">Kiểm tra</button></div>
                ${res !== undefined ? verdict(res) : ''}`;
        } else if (it.type === 'short') {
            body = `<textarea class="vcs-ta w-full h-36" data-pfield="${it.id}" placeholder="Tự viết câu trả lời trước, rồi mới so với đáp án mẫu…">${esc(s.ans[it.id] || '')}</textarea>`;
        } else if (it.type === 'codebug') {
            const sel = s.ans[it.id] || [];
            const graded = res !== undefined;
            body = `<div class="text-[11px] text-slate-400 mb-1">Bấm vào dòng để chọn/bỏ chọn.</div><div class="vcs-pre !p-0 overflow-x-auto">${it.code.split('\n').map((l, j) => {
                const n = j + 1;
                let cls = sel.includes(n) ? 'vcs-sel' : '';
                if (graded) cls = it.bugLines.includes(n) ? (sel.includes(n) ? 'vcs-good' : 'vcs-miss') : (sel.includes(n) && !it.okLines.includes(n) ? 'vcs-bad' : cls);
                return `<div class="vcs-codeline ${cls}" data-action="p-line" data-item="${it.id}" data-line="${n}"><span class="vcs-ln">${n}</span>${esc(l) || ' '}</div>`;
            }).join('')}</div>
            <button class="btn-primary text-xs py-1.5 px-3 mt-2" data-action="p-check" data-item="${it.id}">Kiểm tra</button>${graded ? verdict(res) : ''}`;
        } else if (it.type === 'pycode') {
            body = `<textarea class="vcs-ta vcs-codearea w-full h-72 font-mono text-[12px]" spellcheck="false" data-pfield="${it.id}" data-code="1">${esc(s.code[it.id] ?? it.starter)}</textarea>
                <div class="flex flex-wrap gap-2 mt-1.5">
                    <button class="btn-primary text-xs py-1.5 px-3" data-action="p-run" data-item="${it.id}">▶ Chạy kiểm thử</button>
                    <button class="btn-secondary text-xs py-1.5 px-2.5" data-action="p-reset" data-item="${it.id}">↺ Mã khởi đầu</button>
                    <button class="btn-secondary text-xs py-1.5 px-2.5" data-action="p-copytests" data-item="${it.id}">📋 Chép bộ test (chạy local)</button>
                </div>
                <pre class="vcs-pre text-[11px] mt-2 ${s.ans[it.id + ':out'] ? '' : 'hidden'}" id="p-out-${it.id}">${esc(s.ans[it.id + ':out'] || '')}</pre>`;
        }
        const hints = it.hints || [];
        const hn = s.hint[it.id] || 0;
        const reveal = shown || (it.type === 'mcq' && s.ans[it.id] !== undefined) || ((it.type === 'codebug' || it.type === 'multi') && res !== undefined) || (it.type === 'input' && res === true);
        const label = it.type === 'pycode' ? '👁 Lời giải mẫu & tư duy' : it.type === 'short' ? '👁 So với đáp án mẫu' : '👁 Xem đáp án & tư duy';
        const guess = s.ans[it.id + ':guess'];
        return `<div class="rounded-xl border ${done ? 'border-emerald-600/50' : 'border-slate-700/70'} bg-slate-950/40 p-3 sm:p-4">
            <div class="flex flex-wrap items-center gap-2 mb-1.5"><span class="text-[11px] font-bold text-cyan-300">Bài tập ${k}</span>${lvBadge(it.lv)}
                <span class="text-[10px] px-1.5 py-0.5 rounded bg-slate-800 text-slate-300">${TYPE[it.type]}</span>${done ? '<span class="text-emerald-300 text-xs">✔</span>' : ''}</div>
            <div class="text-sm text-slate-100 mb-2">${md(it.q)}</div>
            ${guess && !cur.review ? `<div class="text-[11px] text-fuchsia-300 mb-2">🔮 Dự đoán ban đầu của bạn: <i>${esc(guess)}</i> – sau khi đọc lý thuyết, bạn có đổi ý không?</div>` : ''}
            ${it.data ? X().viewerHtml('p:' + it.id, it.data) : ''}
            ${body}
            <div class="flex flex-wrap gap-2 mt-2">
                ${hints.length ? `<button class="btn-secondary text-[11px] py-1 px-2" data-action="p-hint" data-item="${it.id}" ${hn >= hints.length ? 'disabled' : ''}>💡 Gợi ý (${hn}/${hints.length})</button>` : ''}
                ${!reveal ? `<button class="btn-secondary text-[11px] py-1 px-2" data-action="p-show" data-item="${it.id}">${label}</button>` : ''}
            </div>
            ${hn ? `<div class="mt-2 space-y-1">${hints.slice(0, hn).map((h, j) => `<div class="text-xs text-sky-200 bg-sky-950/30 border border-sky-800/50 rounded-lg px-2.5 py-1.5">💡 <b>Gợi ý ${j + 1}:</b> ${strip(md(h))}</div>`).join('')}</div>` : ''}
            ${reveal ? explain(it) : ''}
        </div>`;
    }

    const verdict = (ok) => `<div class="mt-2 text-xs font-semibold ${ok ? 'text-emerald-300' : 'text-rose-300'}">${ok ? '✔ Chính xác!' : '✘ Chưa đúng – không sao, lỗi sai được sửa ngay giúp nhớ lâu hơn. Đọc kỹ phần tư duy giải bên dưới.'}</div>`;

    function explain(it) {
        const md = X().md, esc = X().esc;
        let extra = '';
        if (it.type === 'short' || it.type === 'codebug') extra = `<div class="text-xs font-bold text-emerald-300">✅ Đáp án mẫu</div><div class="text-sm text-slate-300">${md(it.model)}</div>`;
        if (it.type === 'input') extra = `<div class="text-xs text-slate-300">✅ Đáp án: <code class="vcs-code">${esc(it.answerText)}</code></div>`;
        if (it.type === 'pycode') extra = `<details><summary class="cursor-pointer text-xs font-bold text-emerald-300">✅ Lời giải mẫu</summary><pre class="vcs-pre text-[11px]"><code>${esc(it.solution)}</code></pre></details>`;
        return `<div class="mt-3 rounded-lg border border-amber-600/40 bg-amber-950/20 p-3 space-y-1">${extra}
            <div class="text-xs font-bold text-amber-300">🧠 Tư duy giải</div><div class="text-xs leading-relaxed text-slate-200">${md(it.think)}</div></div>`;
    }

    // ------------------------------------------------------------ pyodide
    function loadPy(out) {
        if (pyReady) return pyReady;
        out.textContent = '⏳ Đang tải Python (Pyodide ~10 MB, chỉ lần đầu)…';
        pyReady = new Promise((res, rej) => {
            const go = () => window.loadPyodide({ indexURL: PYODIDE }).then(res, rej);
            if (window.loadPyodide) return go();
            const sc = document.createElement('script');
            sc.src = PYODIDE + 'pyodide.js';
            sc.onload = go;
            sc.onerror = () => rej(new Error('Không tải được Pyodide (cần Internet).'));
            document.head.appendChild(sc);
        });
        pyReady.catch(() => { pyReady = null; });
        return pyReady;
    }

    const HARNESS = `
import json, traceback
_R = []
def _eq(a, b):
    assert a == b, f"kỳ vọng {b!r}, nhận {a!r}"
def check(name, fn):
    try:
        fn(); _R.append([True, name, ""])
    except Exception as e:
        _R.append([False, name, f"{type(e).__name__}: {e}"])
try:
    exec(compile(__USER__, "<bai_lam>", "exec"), globals())
    exec(compile(__TESTS__, "<tests>", "exec"), globals())
except Exception:
    _R.append([False, "Code lỗi khi chạy", traceback.format_exc(limit=3)])
_OUT = json.dumps(_R, ensure_ascii=False)
`;

    async function runPy(it) {
        const out = document.getElementById('p-out-' + it.id);
        out.classList.remove('hidden');
        const code = S().code[it.id] ?? it.starter;
        let py;
        try { py = await loadPy(out); } catch (e) { out.textContent = '✘ ' + e.message + '\nMẹo: bấm "Chép bộ test" và chạy bằng python3 trên máy.'; return; }
        out.textContent = '⏳ Đang chạy…';
        await new Promise((r) => setTimeout(r, 20));
        const printed = [];
        py.setStdout({ batched: (x) => printed.push(x) });
        const ns = py.toPy({});
        ns.set('__USER__', code);
        ns.set('__TESTS__', it.tests);
        let res;
        try {
            py.runPython(HARNESS, { globals: ns });
            res = JSON.parse(ns.get('_OUT'));
        } catch (e) {
            res = [[false, 'Lỗi trình chạy', String(e.message || e)]];
        } finally { ns.destroy(); }
        const pass = res.filter((r) => r[0]).length;
        const txt = res.map((r) => `${r[0] ? '✔' : '✘'} ${r[1]}${r[0] ? '' : '\n    → ' + r[2].trim().split('\n').join('\n      ')}`).join('\n')
            + `\n\n${pass === res.length ? '🎉' : '•'} Đạt ${pass}/${res.length} kiểm thử` + (printed.length ? '\n\n--- print() ---\n' + printed.slice(0, 50).join('\n') : '');
        S().ans[it.id + ':out'] = txt;
        if (pass === res.length) { S().done[it.id] = true; S().shown[it.id] = true; logDay(it); }
        save();
        if (pass === res.length) rerender(it); else out.textContent = txt;
    }

    function testScript(it) {
        return `# Lưu thành test_${it.id}.py rồi chạy: python3 test_${it.id}.py\n` +
            `__USER__ = r'''\n${(S().code[it.id] ?? it.starter).replace(/'''/g, '"""')}\n'''\n__TESTS__ = r'''\n${it.tests}\n'''\n` +
            HARNESS + '\nfor ok, n, d in _R:\n    print(("✔ " if ok else "✘ ") + n + ("" if ok else "\\n    → " + d))\n';
    }

    // ------------------------------------------------------------ events
    function bind() {
        if (bound || !X() || !X().root()) return;
        bound = true;
        const root = X().root();
        root.addEventListener('click', onClick);
        root.addEventListener('input', (e) => {
            const id = e.target.dataset && e.target.dataset.pfield;
            if (!id) return;
            if (e.target.dataset.code) S().code[id] = e.target.value; else S().ans[id] = e.target.value;
            save();
        });
        root.addEventListener('keydown', (e) => {
            if (e.key === 'Enter' && e.target.tagName === 'INPUT' && e.target.dataset.pfield) {
                e.preventDefault();
                const it = cur && itemOf(e.target.dataset.pfield);
                if (it) check(it);
            }
        });
        root.addEventListener('toggle', (e) => {
            const d = e.target;
            if (d.dataset && d.dataset.stage) { S().open['stage' + d.dataset.stage] = d.open; save(); }
        }, true);
        document.addEventListener('keydown', (e) => {
            if (e.key === 'Escape') {
                if (document.getElementById('p-pomo-alert')) { stopPomoAlarm(); return; }
                if (document.body.classList.contains('vcs-focus')) { S().focus = false; save(); setFocus(false); }
            }
        });
        if (S().pomo) pomoTimer = setInterval(pomoTick, 1000);
    }

    function check(it) {
        const s = S();
        let ok = null;
        if (it.type === 'input') ok = X().checkInput(it, s.ans[it.id] || '');
        else if (it.type === 'codebug') {
            const sel = s.ans[it.id] || [];
            ok = it.bugLines.every((l) => sel.includes(l)) && sel.every((l) => it.okLines.includes(l));
        } else if (it.type === 'multi') {
            const sel = s.ans[it.id] || [];
            ok = sel.length === it.answers.length && it.answers.every((a) => sel.includes(a));
        }
        if (ok === null) return;
        s.ans[it.id + ':r'] = ok;
        if (ok || it.type !== 'input') s.done[it.id] = true;
        grade(it, ok);
        save();
        rerender(it);
        if (it.type === 'input' && !ok) {
            const inp = document.querySelector(`#p-item-${it.id} input[data-pfield]`);
            if (inp) inp.focus();
        }
    }

    function onClick(e) {
        const t = e.target.closest('[data-action^="p-"]');
        if (!t) return;
        const act = t.dataset.action;
        if (act === 'p-open') { e.preventDefault(); return open(t.dataset.mod, t.dataset.idx !== undefined ? Number(t.dataset.idx) : undefined); }
        if (act === 'p-continue') { const nx = nextUp(); return nx && open(nx.m.id, nx.li, nx.li === 0 && nx.m.lessons[0].items[0] === nx.it ? undefined : nx.it.id); }
        if (act === 'p-review') return startReview();
        if (act === 'p-focus') { S().focus = !S().focus; save(); setFocus(S().focus); if (S().focus) spotlight(); return; }
        if (act === 'p-pomo') return pomoToggle();
        if (act === 'p-recall') {
            S().shown['sum:' + t.dataset.mod] = true; save();
            const sum = document.getElementById('p-summary');
            if (sum) { sum.classList.remove('p-blur'); sum.setAttribute('aria-hidden', 'false'); }
            t.remove();
            return;
        }
        if (act === 'p-goto') { e.preventDefault(); const el = document.getElementById('p-lesson-' + t.dataset.idx); if (el) el.scrollIntoView({ behavior: 'smooth' }); return; }
        if (act === 'p-part') {
            e.preventDefault();
            const m = D().modules.find((x) => x.part === t.dataset.part && x.stage >= 3) || D().modules.find((x) => x.part === t.dataset.part);
            return m && open(m.id);
        }
        if (act === 'p-reset-all') {
            if (confirm('Xóa toàn bộ tiến độ bộ luyện tập (kể cả lịch ôn tập)?')) { st = null; localStorage.removeItem(LS); X().home(); }
            return;
        }
        if (act === 'p-download') return X().download(window.vcsPractice._text(t.closest('.vcs-artifact').dataset.tk));
        const it = itemOf(t.dataset.item);
        if (!it || !cur) return;
        const s = S();
        switch (act) {
            case 'p-mcq':
                if (s.ans[it.id] !== undefined) return undefined;
                s.ans[it.id] = Number(t.dataset.opt);
                s.done[it.id] = true;
                grade(it, s.ans[it.id] === it.answer);
                save(); return rerender(it);
            case 'p-multi': {
                delete s.ans[it.id + ':r'];
                const n = Number(t.dataset.opt);
                const v = s.ans[it.id] || [];
                s.ans[it.id] = v.includes(n) ? v.filter((x) => x !== n) : v.concat(n);
                save(); return rerender(it);
            }
            case 'p-check': return check(it);
            case 'p-line': {
                delete s.ans[it.id + ':r'];
                const n = Number(t.dataset.line);
                const v = s.ans[it.id] || [];
                s.ans[it.id] = v.includes(n) ? v.filter((x) => x !== n) : v.concat(n).sort((a, b) => a - b);
                save(); return rerender(it);
            }
            case 'p-hint': s.hint[it.id] = Math.min((s.hint[it.id] || 0) + 1, it.hints.length); save(); return rerender(it);
            case 'p-show':
                s.shown[it.id] = true;
                if (it.type === 'short') { s.done[it.id] = true; logDay(it); }
                save(); return rerender(it);
            case 'p-run': return runPy(it);
            case 'p-reset':
                if (!confirm('Khôi phục mã khởi đầu? Bài làm hiện tại sẽ mất.')) return undefined;
                delete s.code[it.id]; delete s.ans[it.id + ':out']; save(); return rerender(it);
            case 'p-copytests': {
                const txt = testScript(it);
                (navigator.clipboard ? navigator.clipboard.writeText(txt) : Promise.reject()).then(
                    () => X().toast('Đã chép script kiểm thử – lưu thành .py và chạy python3', 'ok'),
                    () => X().download({ filename: `test_${it.id}.py`, mime: 'text/x-python', text: txt }));
                return undefined;
            }
            default: return undefined;
        }
    }

    window.vcsPractice = {
        homeSection,
        open,
        _text: (key) => { const x = lookup(key.replace(/^p:/, '')); return x && x.it.data ? x.it.data : null; },
        _order: order,
        _state: S,
    };
})();
