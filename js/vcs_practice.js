/**
 * Bộ luyện tập VCS theo lộ trình: Chặng → Module → Bài học (lý thuyết → ví dụ mẫu → bài tập VD/VDC).
 * Dữ liệu: window.VCS_PRACTICE (js/vcs_practice_data.js, sinh bởi tools/vcs/build_vcs_exam.py).
 * Dùng chung #vcs-root và tiện ích của js/vcs_exam.js (md, viewer, checkInput).
 */
(function () {
    'use strict';

    const LS = 'vcs_practice_v2';
    const PYODIDE = 'https://cdn.jsdelivr.net/pyodide/v0.26.4/full/';
    const X = () => window.vcsExam;
    const D = () => window.VCS_PRACTICE;
    const LV_CLS = { TH: 'bg-sky-900/60 text-sky-200 border-sky-600/50', VD: 'bg-violet-900/60 text-violet-200 border-violet-600/50', VDC: 'bg-rose-900/60 text-rose-200 border-rose-600/50' };
    const TYPE = { mcq: 'Trắc nghiệm', multi: 'Chọn nhiều đáp án', input: 'Điền đáp án', short: 'Tự luận', codebug: 'Tìm dòng lỗi', pycode: 'Lập trình Python' };
    let bound = false;
    let cur = null;
    let pyReady = null;
    let st = null;

    const S = () => {
        if (!st) { try { st = JSON.parse(localStorage.getItem(LS)) || {}; } catch { st = {}; } }
        ['done', 'ans', 'code', 'hint', 'shown', 'open'].forEach((k) => { st[k] = st[k] || {}; });
        return st;
    };
    const save = () => { try { localStorage.setItem(LS, JSON.stringify(S())); } catch { /* quota */ } };
    const strip = (h) => h.replace(/^<p class="my-1.5">|<\/p>$/g, '');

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

    // ------------------------------------------------------------ home
    function homeSection() {
        bind();
        if (!D() || !D().stages) return '';
        const esc = X().esc;
        const all = D().modules.flatMap(items);
        const totalDone = all.filter((it) => S().done[it.id]).length;
        const stages = Object.entries(D().stages).map(([sid, sg]) => {
            const mods = D().modules.filter((m) => String(m.stage) === sid);
            const its = mods.flatMap(items);
            const d = its.filter((it) => S().done[it.id]).length;
            const isOpen = S().open['stage' + sid] !== false;
            return `<details class="rounded-xl border border-slate-700/60 bg-slate-950/30" data-stage="${sid}" ${isOpen ? 'open' : ''}>
                <summary class="cursor-pointer px-3 py-2 flex flex-wrap items-center gap-2">
                    <span class="text-sm font-bold text-cyan-300">${esc(sg.title)}</span>
                    <span class="text-[11px] text-slate-400 flex-1 min-w-[200px]">${esc(sg.desc)}</span>
                    <span class="text-[11px] font-mono ${d === its.length ? 'text-emerald-300' : 'text-slate-400'}">${d}/${its.length}</span>
                </summary>
                <div class="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-2 p-3 pt-1">${mods.map((m) => {
                    const dn = doneCount(m), n = items(m).length;
                    const vdc = items(m).filter((it) => it.lv === 'VDC').length;
                    return `<button class="text-left rounded-xl border border-slate-700/70 bg-slate-950/50 hover:border-cyan-500/60 p-3 flex gap-3 items-start" data-action="p-open" data-mod="${m.id}">
                        <span class="text-xl">${m.icon}</span>
                        <span class="flex-1"><span class="block text-sm font-semibold text-slate-100 leading-snug">${esc(m.title)}</span>
                        <span class="block text-[11px] text-slate-400 mt-0.5">~${m.minutes}′ · ${m.lessons.length} bài học · ${n} bài tập (${n - vdc} VD, ${vdc} VDC) · <span class="${dn === n ? 'text-emerald-300' : dn ? 'text-amber-300' : ''}">${dn}/${n}</span></span>
                        <span class="block h-1 mt-1.5 rounded bg-slate-800 overflow-hidden"><span class="block h-full bg-cyan-500/70" style="width:${(dn / n) * 100}%"></span></span></span>
                    </button>`;
                }).join('')}</div></details>`;
        }).join('');
        return `<div class="glass-card p-5 mt-4 space-y-3">
            <div class="flex flex-wrap items-center gap-2">
                <h3 class="text-sm font-bold text-slate-100 flex-1">📚 Lộ trình ôn tập: từ CCNA tới Network Security (lý thuyết → ví dụ mẫu → bài tập VD/VDC)</h3>
                <span class="text-[11px] font-mono text-slate-400">Đã làm ${totalDone}/${all.length}</span>
                ${totalDone ? '<button class="btn-secondary text-[11px] py-1 px-2" data-action="p-reset-all">Xóa tiến độ</button>' : ''}
            </div>
            <div class="text-[11px] text-slate-400 leading-relaxed">Học <b>theo thứ tự</b>: mỗi module ghi rõ module tiên quyết; trong module, mỗi bài học trình bày lý thuyết và ví dụ mẫu trước, rồi mới tới bài tập dùng đúng kiến thức đó.
                ${lvBadge('VD')} vận dụng trực tiếp · ${lvBadge('VDC')} tình huống nhiều bước, có bẫy, kết hợp nhiều mảng. Sau khi kiểm tra sẽ hiện <b class="text-amber-300">🧠 tư duy giải</b>.</div>
            ${stages}</div>`;
    }

    // ------------------------------------------------------------ module view
    function open(id) {
        const m = findMod(id);
        if (!m) return;
        X().leave();
        cur = m;
        render();
        window.scrollTo({ top: 0 });
    }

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
            return `<section id="p-lesson-${li}" class="glass-card p-4 sm:p-6 mt-3 scroll-mt-24">
                <h3 class="text-base sm:text-lg font-extrabold text-slate-100">📖 Bài học ${li + 1}. ${esc(les.title)}</h3>
                <div class="text-sm text-slate-300 leading-relaxed mt-1">${md(les.body)}</div>
                ${les.example ? `<details class="mt-3 rounded-xl border border-emerald-700/40 bg-emerald-950/20 p-3" open>
                    <summary class="cursor-pointer text-sm font-bold text-emerald-300">📝 Ví dụ mẫu – giải từng bước</summary>
                    <div class="text-sm text-slate-200 leading-relaxed mt-1">${md(les.example)}</div></details>` : ''}
                ${its ? `<div class="mt-4 pt-3 border-t border-slate-800 space-y-4"><div class="text-sm font-bold text-slate-100">✍️ Vận dụng bài học ${li + 1}</div>${its}</div>` : ''}
            </section>`;
        }).join('');
        X().root().innerHTML = `
            <div class="sticky top-0 z-30 glass-card p-3 flex flex-wrap items-center gap-2 !rounded-2xl">
                <button class="btn-secondary text-xs py-1.5 px-2.5" data-action="home">← Trang luyện thi</button>
                <div class="flex-1 min-w-[200px] text-sm font-bold text-slate-100 truncate">${m.icon} ${esc(m.title)}</div>
                <span id="p-count" class="text-xs text-slate-400 font-mono">${doneCount(m)}/${items(m).length} xong</span>
                ${nav(i - 1, '← Trước')}${nav(i + 1, 'Sau →')}
            </div>
            <div class="glass-card p-4 sm:p-6 mt-3 grid gap-4 md:grid-cols-2">
                <div><div class="text-[11px] uppercase tracking-wider text-cyan-400 font-bold">${esc(D().stages[String(m.stage)].title)} · ~${m.minutes} phút</div>
                    <div class="text-sm font-bold text-slate-100 mt-1">🎯 Sau module này bạn làm được</div>
                    <ul class="list-disc pl-5 text-sm text-slate-300 mt-1 space-y-0.5">${m.goals.map((g) => `<li>${esc(g)}</li>`).join('')}</ul>
                    ${prereq ? `<div class="text-xs text-slate-400 mt-2">🔗 Nên học trước: ${prereq}</div>` : ''}</div>
                <div><div class="text-sm font-bold text-slate-100">🗂️ Nội dung</div>
                    <ol class="list-decimal pl-5 text-sm mt-1 space-y-0.5">${m.lessons.map((l, li) => `<li><a href="#" class="text-cyan-300 hover:underline" data-action="p-goto" data-idx="${li}">${esc(l.title)}</a>
                        <span class="text-[11px] text-slate-500">${l.items.map((it) => it.lv).join(' ')}</span></li>`).join('')}</ol></div>
            </div>
            ${lessons}
            ${m.summary ? `<div class="glass-card p-4 sm:p-6 mt-3 border border-amber-600/30"><div class="text-sm font-bold text-amber-300">🧩 Tóm tắt cần nhớ</div><div class="text-sm text-slate-200 mt-1">${md(m.summary)}</div></div>` : ''}
            <div class="flex justify-between mt-3">${nav(i - 1, '← Module trước')}<span></span>${nav(i + 1, 'Module sau →')}</div>`;
    }

    function rerender(it) {
        const box = document.getElementById('p-item-' + it.id);
        if (box) box.innerHTML = renderItem(it, items(cur).indexOf(it) + 1);
        const c = document.getElementById('p-count');
        if (c) c.textContent = `${doneCount(cur)}/${items(cur).length} xong`;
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
            body = `<div class="text-[11px] text-slate-400 mb-1">Chọn **tất cả** phương án đúng (có thể nhiều hơn một).</div>`.replace('**tất cả**', '<b>tất cả</b>')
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
        return `<div class="rounded-xl border ${done ? 'border-emerald-600/50' : 'border-slate-700/70'} bg-slate-950/40 p-3 sm:p-4">
            <div class="flex flex-wrap items-center gap-2 mb-1.5"><span class="text-[11px] font-bold text-cyan-300">Bài tập ${k}</span>${lvBadge(it.lv)}
                <span class="text-[10px] px-1.5 py-0.5 rounded bg-slate-800 text-slate-300">${TYPE[it.type]}</span>${done ? '<span class="text-emerald-300 text-xs">✔</span>' : ''}</div>
            <div class="text-sm text-slate-100 mb-2">${md(it.q)}</div>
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

    const verdict = (ok) => `<div class="mt-2 text-xs font-semibold ${ok ? 'text-emerald-300' : 'text-rose-300'}">${ok ? '✔ Chính xác!' : '✘ Chưa đúng – xem lại lý thuyết phía trên, mở gợi ý, hoặc xem tư duy giải.'}</div>`;

    function explain(it) {
        const md = X().md, esc = X().esc;
        let extra = '';
        if (it.type === 'short' || it.type === 'codebug') extra = `<div class="text-xs font-bold text-emerald-300">✅ Đáp án mẫu</div><div class="text-sm text-slate-300">${md(it.model)}</div>`;
        if (it.type === 'input') extra = `<div class="text-xs text-slate-300">✅ Đáp án: <code class="vcs-code">${esc(it.answerText)}</code></div>`;
        if (it.type === 'pycode') extra = `<details><summary class="cursor-pointer text-xs font-bold text-emerald-300">✅ Lời giải mẫu</summary><pre class="vcs-pre text-[11px]"><code>${esc(it.solution)}</code></pre></details>`;
        return `<div class="mt-3 rounded-lg border border-amber-600/40 bg-amber-950/20 p-3 space-y-1">${extra}
            <div class="text-xs font-bold text-amber-300">🧠 Tư duy giải</div><div class="text-sm text-slate-200 leading-relaxed">${md(it.think)}</div></div>`;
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
        if (pass === res.length) { S().done[it.id] = true; S().shown[it.id] = true; }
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
                const it = itemOf(e.target.dataset.pfield);
                if (it) check(it);
            }
        });
        root.addEventListener('toggle', (e) => {
            const d = e.target;
            if (d.dataset && d.dataset.stage) { S().open['stage' + d.dataset.stage] = d.open; save(); }
        }, true);
    }

    const itemOf = (id) => cur && items(cur).find((x) => x.id === id);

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
        if (act === 'p-open') return open(t.dataset.mod);
        if (act === 'p-goto') { e.preventDefault(); const el = document.getElementById('p-lesson-' + t.dataset.idx); if (el) el.scrollIntoView({ behavior: 'smooth' }); return; }
        if (act === 'p-part') {
            e.preventDefault();
            const m = D().modules.find((x) => x.part === t.dataset.part && x.stage >= 3) || D().modules.find((x) => x.part === t.dataset.part);
            return m && open(m.id);
        }
        if (act === 'p-reset-all') {
            if (confirm('Xóa toàn bộ tiến độ bộ luyện tập?')) { st = null; localStorage.removeItem(LS); X().home(); }
            return;
        }
        if (act === 'p-download') return X().download(window.vcsPractice._text(t.closest('.vcs-artifact').dataset.tk));
        const it = itemOf(t.dataset.item);
        if (!it) return;
        const s = S();
        switch (act) {
            case 'p-mcq':
                s.ans[it.id] = Number(t.dataset.opt);
                s.done[it.id] = true;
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
                if (it.type === 'short') s.done[it.id] = true;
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
        _text: (key) => {
            const id = key.replace(/^p:/, '');
            for (const m of D().modules) for (const it of items(m)) if (it.id === id && it.data) return it.data;
            return null;
        },
        _order: order,
    };
})();
