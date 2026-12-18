/**
 * VCS Mock Exam (120 phút – 100 điểm, 4 phần) – thi thử chuyên viên An ninh mạng / Network Security.
 * Dữ liệu (đề, pcap, log, đáp án) nằm trong js/vcs_exam_data.js, được nạp lười khi mở tab.
 * Sinh lại dữ liệu: python3 tools/vcs/build_vcs_exam.py
 */
(function () {
    'use strict';

    const DATA_SRC = 'js/vcs_exam_data.js?v=20261216_exp2';
    const PRACTICE_SRC = 'js/vcs_practice_data.js?v=20261218_netauto1';
    const TEXTS = {}; // văn bản cho trình xem/lọc ngoài đề (bộ luyện tập)
    const LS_STATE = 'vcs_exam_state_v1:';
    const LS_HIST = 'vcs_exam_history_v1';
    const LETTERS = 'ABCDEFGH';

    let root = null;
    let exam = null;
    let state = null;
    let timerId = null;
    let saveTimer = null;

    // ---------------------------------------------------------------- utils
    const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
    const fmtPts = (n) => (Math.round(n * 100) / 100).toString().replace('.', ',');
    const pad = (n) => String(n).padStart(2, '0');
    const fmtClock = (sec) => {
        sec = Math.max(0, Math.floor(sec));
        return `${pad(Math.floor(sec / 3600))}:${pad(Math.floor((sec % 3600) / 60))}:${pad(sec % 60)}`;
    };
    const fmtDate = (ts) => {
        const d = new Date(ts);
        return `${pad(d.getDate())}/${pad(d.getMonth() + 1)}/${d.getFullYear()} ${pad(d.getHours())}:${pad(d.getMinutes())}`;
    };
    const readJSON = (k, def) => {
        try { const v = JSON.parse(localStorage.getItem(k)); return v ?? def; } catch { return def; }
    };
    const writeJSON = (k, v) => {
        try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) { console.warn('VCS exam: không lưu được localStorage', e); }
    };

    function inlineMd(t) {
        // tách `code` ra placeholder trước để **đậm** có thể bao quanh code
        const codes = [];
        const body = String(t).replace(/`([^`]+)`/g, (_, c) => { codes.push(c); return `\u0000${codes.length - 1}\u0000`; });
        return esc(body)
            .replace(/\*\*([^*]+)\*\*/g, '<strong class="text-slate-100">$1</strong>')
            .replace(/(^|[\s(])\*([^*\s][^*]*?)\*(?=[\s.,;:)!?]|$)/g, '$1<em>$2</em>')
            .replace(/\[([^\]]+)\]\((https?:\/\/[^\s)]+)\)/g, '<a href="$2" target="_blank" rel="noopener noreferrer" class="text-cyan-300 underline hover:text-cyan-200">$1 ↗</a>')
            .replace(/\u0000(\d+)\u0000/g, (_, n) => `<code class="vcs-code">${esc(codes[n])}</code>`);
    }

    // ------------------------------------------------------------ hình minh họa trong bài học (HTML co giãn theo khung)
    // Dòng "= …" trong mọi khối là chú thích dưới hình; ";" trong nhãn = xuống dòng.
    const figLab = (t) => (t || '').split(';').map((x) => inlineMd(x.trim())).join('<br>');
    // Dòng "# …" = tiêu đề hình, "? …" = hướng dẫn cách đọc, "= …" = kết luận rút ra từ hình.
    const figure = (cls, inner, cap, legend = []) => {
        const t = cap.title ? `<div class="vcs-fig-title">🖼️ ${inlineMd(cap.title)}</div>` : '';
        const g = cap.guide.length ? `<div class="vcs-fig-guide">👀 <b>Cách đọc:</b> ${cap.guide.map(inlineMd).join(' ')}</div>` : '';
        const lg = legend.length ? `<div class="vcs-fig-legend">${legend.join('')}</div>` : '';
        const c = cap.notes.length ? `<figcaption>💡 <b>Rút ra:</b> ${cap.notes.map(inlineMd).join('<br>')}</figcaption>` : '';
        return `<figure class="vcs-fig ${cls}">${t}${g}${lg}${inner}${c}</figure>`;
    };
    const splitCap = (rows) => {
        const cap = { title: '', guide: [], notes: [] }, body = [];
        rows.forEach((r) => {
            const x = r.trim();
            if (/^=\s/.test(x)) cap.notes.push(x.slice(2));
            else if (/^#\s/.test(x)) cap.title = x.slice(2);
            else if (/^\?\s/.test(x)) cap.guide.push(x.slice(2));
            else if (x) body.push(r);
        });
        return [body, cap];
    };
    const legendItem = (sw, txt) => `<span class="vcs-fig-li">${sw}${txt}</span>`;

    // topo: thiết bị "💻 Tên ; ghi chú" xen kẽ đường nối "-- tên ; subnet | đầu trái | đầu phải"
    function topo(rows) {
        const [body, cap] = splitCap(rows);
        const parts = body.map((r) => {
            if (/^--/.test(r)) {
                const [mid, l, rt] = r.replace(/^--\s*/, '').split('|');
                return `<div class="vcs-topo-link"><div class="vcs-topo-net">${figLab(mid)}</div><div class="vcs-topo-wire"></div>
                    <div class="vcs-topo-ends"><span>${figLab(l)}</span><span class="text-right">${figLab(rt)}</span></div></div>`;
            }
            const [head, ...rest] = r.trim().split(';');
            const m = head.trim().match(/^(\S+)\s+(.*)$/) || [null, '', head];
            return `<div class="vcs-topo-node"><div class="vcs-topo-ico">${m[1]}</div><div class="font-bold text-slate-100">${inlineMd(m[2])}</div>${rest.length ? `<div class="vcs-topo-sub">${figLab(rest.join(';'))}</div>` : ''}</div>`;
        });
        return figure('vcs-topo', `<div class="vcs-topo-row">${parts.join('')}</div>`, cap,
            [legendItem('<i class="sw-node"></i>', 'thiết bị'), legendItem('<i class="sw-wire"></i>', 'đường nối: chữ trên dây = tên đoạn / subnet, chữ dưới dây = cổng, IP, MAC ở đúng đầu dây đó')]);
    }

    // seq: "actors: A=Tên | B=Tên", "A -> B : nhãn" (-> gửi, --> trả lời, -x bị bỏ tại đích), "note: …"
    function seq(rows) {
        const [body, cap] = splitCap(rows);
        let actors = [];
        const ix = {};
        const out = [];
        const used = new Set();
        let step = 0;
        body.forEach((r) => {
            const t = r.trim();
            let m;
            if ((m = t.match(/^actors:\s*(.*)$/i))) {
                actors = m[1].split('|').map((x) => { const [id, ...nm] = x.split('='); return { id: id.trim(), name: (nm.join('=') || id).trim() }; });
                actors.forEach((a, i) => { ix[a.id] = i; });
            } else if ((m = t.match(/^note:\s*(.*)$/i))) {
                out.push(`<div class="vcs-seq-note">${inlineMd(m[1])}</div>`);
            } else if ((m = t.match(/^why:\s*(.*)$/i))) {
                const last = [...out].reverse().find((o) => typeof o === 'object');
                if (last) last.tips.push(inlineMd(m[1]));
            } else if ((m = t.match(/^(\S+)\s*(-->|->|-x)\s*(\S+)\s*:\s*(.*)$/)) && m[1] in ix && m[3] in ix) {
                const a = ix[m[1]], b = ix[m[3]], n = actors.length;
                const lo = Math.min(a, b), span = Math.abs(a - b);
                const kind = m[2] === '-->' ? 'reply' : m[2] === '-x' ? 'drop' : 'send';
                used.add(kind);
                step++;
                out.push({ cls: `${kind} ${b > a ? 'to-r' : 'to-l'}`, style: `margin-left:${((lo + 0.5) / n) * 100}%;width:${(span / n) * 100}%`, step, lbl: inlineMd(m[4]), tips: [] });
            }
        });
        const n = actors.length || 1;
        const lifelines = actors.map((_, i) => `<div class="vcs-seq-life" style="left:${((i + 0.5) / n) * 100}%"></div>`).join('');
        return figure('vcs-seq', `<div class="vcs-seq-head" style="grid-template-columns:repeat(${n},minmax(0,1fr))">${actors.map((a) => `<div><span>${figLab(a.name)}</span></div>`).join('')}</div>
            <div class="vcs-seq-body">${lifelines}${out.map((o) => (typeof o === 'string' ? o : `<div class="vcs-seq-msg ${o.cls}${o.tips.length ? ' has-tip" tabindex="0' : ''}" style="${o.style}">
                <div class="vcs-seq-lbl"><span class="vcs-seq-no">${o.step}</span> ${o.lbl}${o.tips.length ? ' <span class="vcs-tip-i">ⓘ</span>' : ''}</div><div class="vcs-seq-arrow"></div>
                ${o.tips.length ? `<div class="vcs-tip" role="tooltip">${o.tips.join('<br>')}</div>` : ''}</div>`)).join('')}</div>`, cap, [
            out.some((o) => o.tips && o.tips.length) ? legendItem('<i class="vcs-tip-i">ⓘ</i>', 'rê chuột (hoặc chạm) vào mũi tên để xem giải thích') : '',
            legendItem('<i class="sw-actor"></i>', 'các bên tham gia, đường đứt dọc = dòng thời gian (đọc từ trên xuống)'),
            used.has('send') ? legendItem('<i class="sw-send"></i>', 'gói được gửi đi') : '',
            used.has('reply') ? legendItem('<i class="sw-reply"></i>', 'gói trả lời') : '',
            used.has('drop') ? legendItem('<i class="sw-drop">✕</i>', 'gói dừng / bị hủy tại đó') : ''].filter(Boolean));
    }

    // packet: "Nhãn hàng :: Trường @ 20 B | …"; "_ @ n" = ô trống để canh cột. Độ rộng ∝ kích thước (byte > 40 co theo log).
    const FIELD_CLR = [[/^_$/, 'gap'], [/dữ liệu|http|host|payload|lỗi/i, 'data'], [/ethernet|mac|fcs|type|frame/i, 'l2'],
        [/tcp|udp|icmp|port|seq|ack|offset|window|checksum|urgent/i, 'l4'], [/\bip\b|mạng|\/2[4-9]|\/3/i, 'l3']];
    function packet(rows) {
        const [body, cap] = splitCap(rows);
        const used = new Set();
        let hasTip = false;
        const html = body.map((r) => {
            const pp = r.split('::');
            const [label, segs, note] = pp.length > 1 ? pp : ['', r];
            const cells = segs.split('|').map((sg) => {
                const [txt, size = ''] = sg.split('@').map((x) => x.trim());
                const nums = size.match(/\d+(?:[.,]\d+)?/g);
                const v = nums ? parseFloat(nums[nums.length - 1].replace(',', '.')) : 40;
                const w = /\bB$/.test(size) && v > 40 ? 40 + 10 * Math.log2(v / 40) : v;
                const cls = (FIELD_CLR.find(([re]) => re.test(txt)) || [0, 'misc'])[1];
                used.add(cls);
                return cls === 'gap' ? `<div class="vcs-pkt-cell gap" style="flex-grow:${w}"></div>`
                    : `<div class="vcs-pkt-cell ${cls}" style="flex-grow:${w}"><b>${inlineMd(txt)}</b>${size ? `<small>${esc(size)}</small>` : ''}</div>`;
            }).join('');
            if (note) hasTip = true;
            return `<div class="vcs-pkt-row${note ? ' has-tip" tabindex="0' : ''}">${label.trim() || note ? `<div class="vcs-pkt-label">${figLab(label)}${note ? ' <span class="vcs-tip-i">ⓘ</span>' : ''}</div>` : ''}<div class="vcs-pkt-cells">${cells}</div>${note ? `<div class="vcs-tip" role="tooltip">${inlineMd(note.trim())}</div>` : ''}</div>`;
        }).join('');
        const LG = { l2: 'header tầng 2 (Ethernet, MAC)', l3: 'header / địa chỉ tầng 3 (IP)', l4: 'header tầng 4 (TCP, UDP)', data: 'dữ liệu', misc: 'phần cần chú ý', gap: 'ô trống: trường này không có hoặc đã bị bóc ra' };
        const legend = ['l2', 'l3', 'l4', 'data', 'misc', 'gap'].filter((k) => used.has(k)).map((k) => legendItem(`<i class="vcs-pkt-cell ${k} sw"></i>`, LG[k]));
        legend.push(legendItem('', '· số nhỏ dưới tên = kích thước; ô càng rộng, trường càng lớn'));
        if (hasTip) legend.unshift(legendItem('<i class="vcs-tip-i">ⓘ</i>', 'rê chuột (hoặc chạm) vào một hàng để xem giải thích'));
        return figure('vcs-pkt', html, cap, legend);
    }

    // steps: mỗi dòng một bước, "a || b" = hai nhánh
    function steps(rows) {
        const [body, cap] = splitCap(rows);
        const html = body.map((r, i) => `<div class="vcs-step"><span class="vcs-step-n">${i + 1}</span><div class="vcs-step-body">${r.split('||').map((x) => `<div>${inlineMd(x.trim())}</div>`).join('')}</div></div>`).join('');
        return figure('vcs-steps', `<div class="vcs-steps-row">${html}</div>`, cap,
            [legendItem('<i class="sw-num">1</i>', 'làm lần lượt theo số thứ tự, mũi tên ➜ là bước kế tiếp'), ...(body.some((r) => r.includes('||')) ? [legendItem('<i class="sw-branch"></i>', 'ô chia đôi bằng nét đứt = hai trường hợp rẽ nhánh, chỉ xảy ra một')] : [])]);
    }
    // term: terminal/log giả lập. "title: …", "prompt: SW1#", "> lệnh" (bước mới), "~ dòng" (tô sáng), "!! chú thích", "= rút ra", còn lại = output
    const termSev = (s) => {
        const m = s.match(/%[A-Z0-9_]+-(\d)-/);
        if (m) return +m[1] <= 2 ? ' vt-bad' : +m[1] <= 4 ? ' vt-warn' : '';
        if (/\[(error|crit|alert|emerg)\]|Access denied|Failed password|\bDROP\b|\bBan\b|\bBLOCK|err-disabled|FAIL/i.test(s)) return ' vt-bad';
        if (/\[warn(ing)?\]|WARN|Violation Count\s*:\s*[1-9]/i.test(s)) return ' vt-warn';
        if (/\bsuccessful\b|\[OK\]|\bok\b$/i.test(s)) return ' vt-ok';
        return '';
    };
    function term(rows) {
        const cap = { title: '', notes: [] };
        let prompt = '$', title = 'Terminal';
        const steps = [];
        let cur = null;
        rows.forEach((r) => {
            let m;
            if ((m = r.match(/^title:\s*(.*)$/))) title = m[1];
            else if ((m = r.match(/^prompt:\s*(.*)$/))) prompt = m[1];
            else if ((m = r.match(/^=\s(.*)$/))) cap.notes.push(m[1]);
            else if ((m = r.match(/^>\s?(.*)$/))) { cur = { prompt, cmd: m[1], out: [] }; steps.push(cur); }
            else {
                if (!cur) { cur = { prompt: '', cmd: null, out: [] }; steps.push(cur); }
                if ((m = r.match(/^!!\s?(.*)$/))) cur.out.push(`<div class="vt-ann">👉 ${inlineMd(m[1])}</div>`);
                else if ((m = r.match(/^~\s?(.*)$/))) cur.out.push(`<div class="vt-line vt-hl${termSev(m[1])}">${esc(m[1]) || ' '}</div>`);
                else cur.out.push(`<div class="vt-line${termSev(r)}">${esc(r) || ' '}</div>`);
            }
        });
        const n = steps.filter((s) => s.cmd !== null).length;
        let k = 0;
        const body = steps.map((s, i) => {
            const isCmd = s.cmd !== null;
            if (isCmd) k++;
            const hide = i > 0 && !(i === 1 && steps[0].cmd === null) ? ' vt-hidden' : '';
            return `<div class="vt-step${hide}" data-k="${isCmd ? k : 0}">${isCmd ? `<div class="vt-cmdline"><span class="vt-prompt">${esc(s.prompt)}</span> <span class="vt-cmd" data-full="${esc(s.cmd)}">${esc(s.cmd)}</span></div>` : ''}<div class="vt-out">${s.out.join('')}</div></div>`;
        }).join('');
        const first = steps.filter((s, i) => i === 0 || (i === 1 && steps[0].cmd === null)).filter((s) => s.cmd !== null).length;
        const c = cap.notes.length ? `<figcaption>💡 <b>Rút ra:</b> ${cap.notes.map(inlineMd).join('<br>')}</figcaption>` : '';
        return `<figure class="vcs-fig vt-wrap"><div class="vt-term" data-n="${n}" data-shown="${first}">
            <div class="vt-bar"><i></i><i></i><i></i><span>${esc(title)}</span></div>
            <div class="vt-body">${body}<div class="vt-cursor-line"><span class="vt-cursor">▌</span></div></div>
            <div class="vt-ctl"><button type="button" class="vt-btn vt-next" data-action="term-next">▶ Gõ lệnh tiếp theo <b class="vt-count">(${first}/${n})</b></button>
            <button type="button" class="vt-btn" data-action="term-all">⏩ Hiện tất cả</button>
            <button type="button" class="vt-btn" data-action="term-reset">↺ Chạy lại</button></div></div>${c}</figure>`;
    }
    const FIGS = { topo, seq, packet, steps, term, svg: (rows) => `<figure class="vcs-fig vcs-svg">${rows.join('\n')}</figure>` };

    // Điều khiển terminal giả lập
    function termUpdate(el) {
        const n = +el.dataset.n, s = +el.dataset.shown;
        el.querySelector('.vt-count').textContent = `(${s}/${n})`;
        const nx = el.querySelector('.vt-next');
        nx.disabled = s >= n;
        nx.classList.toggle('opacity-40', s >= n);
        const b = el.querySelector('.vt-body');
        b.scrollTop = b.scrollHeight;
    }
    function termNext(el) {
        if (el._typing) return;
        const next = el.querySelector('.vt-step.vt-hidden');
        if (!next) return;
        next.classList.remove('vt-hidden');
        const cmd = next.querySelector('.vt-cmd'), out = next.querySelector('.vt-out');
        if (+next.dataset.k) el.dataset.shown = next.dataset.k;
        if (!cmd) { termUpdate(el); return; }
        const full = cmd.dataset.full;
        out.classList.add('vt-hidden');
        cmd.textContent = '';
        let i = 0;
        el._typing = setInterval(() => {
            i = Math.min(full.length, i + 2);
            cmd.textContent = full.slice(0, i);
            if (i >= full.length) {
                clearInterval(el._typing); el._typing = null;
                setTimeout(() => { out.classList.remove('vt-hidden'); termUpdate(el); }, 220);
            }
        }, 18);
        termUpdate(el);
    }
    function termAll(el, show) {
        if (el._typing) { clearInterval(el._typing); el._typing = null; }
        const st = [...el.querySelectorAll('.vt-step')];
        st.forEach((s, i) => {
            const c = s.querySelector('.vt-cmd');
            if (c) c.textContent = c.dataset.full;
            s.querySelector('.vt-out').classList.remove('vt-hidden');
            const keep = i === 0 || (i === 1 && !st[0].querySelector('.vt-cmd'));
            s.classList.toggle('vt-hidden', !show && !keep);
        });
        el.dataset.shown = show ? el.dataset.n : String(st.filter((s, i) => (i === 0 || (i === 1 && !st[0].querySelector('.vt-cmd'))) && s.querySelector('.vt-cmd')).length);
        termUpdate(el);
    }

    function md(src) {
        const lines = String(src || '').split('\n');
        let html = '';
        let para = [];
        const flush = () => { if (para.length) { html += `<p class="my-1.5">${para.map(inlineMd).join('<br>')}</p>`; para = []; } };
        for (let i = 0; i < lines.length; i++) {
            const line = lines[i];
            if (/^```/.test(line)) {
                flush();
                const buf = [];
                const lang = line.slice(3).trim();
                for (i++; i < lines.length && !/^```/.test(lines[i]); i++) buf.push(lines[i]);
                html += FIGS[lang] ? FIGS[lang](buf) : `<pre class="vcs-pre"><code>${esc(buf.join('\n'))}</code></pre>`;
            } else if (/^::[a-z]+/.test(line)) {
                flush();
                const head = line.match(/^::([a-z]+)\s*(.*)$/);
                const buf = [];
                for (i++; i < lines.length && !/^::\s*$/.test(lines[i]); i++) buf.push(lines[i]);
                html += `<div class="vcs-callout vcs-co-${head[1]}">${head[2] ? `<div class="vcs-co-h">${inlineMd(head[2])}</div>` : ''}${md(buf.join('\n'))}</div>`;
            } else if (/^>\s?/.test(line)) {
                flush();
                const buf = [];
                for (; i < lines.length && /^>\s?/.test(lines[i]); i++) buf.push(lines[i].replace(/^>\s?/, ''));
                i--;
                html += `<div class="my-2 px-3 py-2 rounded-lg border-l-4 border-amber-400/70 bg-amber-950/30 text-amber-100">💡 ${buf.map(inlineMd).join('<br>')}</div>`;
            } else if (/^###\s/.test(line)) {
                flush();
                html += `<h4 class="text-sm font-bold text-cyan-300 mt-3 mb-1">${inlineMd(line.replace(/^###\s/, ''))}</h4>`;
            } else if (/^\|/.test(line)) {
                flush();
                const rows = [];
                for (; i < lines.length && /^\|/.test(lines[i]); i++) rows.push(lines[i]);
                i--;
                const cells = (r) => { // tách ô, bỏ qua | nằm trong `code` hoặc được escape \|
                    const src = r.trim().replace(/^\|/, '').replace(/\|$/, '');
                    const out = []; let cur = '', code = false;
                    for (let k = 0; k < src.length; k++) {
                        const ch = src[k];
                        if (ch === '\\' && src[k + 1] === '|') { cur += '|'; k++; continue; }
                        if (ch === '`') code = !code;
                        if (ch === '|' && !code) { out.push(cur.trim()); cur = ''; } else cur += ch;
                    }
                    out.push(cur.trim());
                    return out;
                };
                const body = rows.filter((r) => !/^\|[\s:-]+\|/.test(r) || /[a-z0-9]/i.test(r.replace(/[|:\s-]/g, '')));
                html += '<div class="overflow-x-auto my-2"><table class="vcs-table">' + body.map((r, ri) =>
                    `<tr>${cells(r).map((c) => (ri === 0 ? `<th>${inlineMd(c)}</th>` : `<td>${inlineMd(c)}</td>`)).join('')}</tr>`).join('') + '</table></div>';
            } else if (/^\s*(-|\d+\.)\s/.test(line)) {
                flush();
                const ordered = /^\s*\d+\./.test(line);
                const items = []; // mục con thụt lề (≥2 dấu cách) lồng vào mục cha gần nhất
                for (; i < lines.length && /^\s*(-|\d+\.)\s/.test(lines[i]); i++) {
                    const t = lines[i].replace(/^\s*(-|\d+\.)\s/, '');
                    if (/^\s{2,}/.test(lines[i]) && items.length) items[items.length - 1].sub.push(t);
                    else items.push({ t, sub: [] });
                }
                i--;
                html += `<${ordered ? 'ol' : 'ul'} class="${ordered ? 'list-decimal' : 'list-disc'} pl-5 my-1.5 space-y-0.5">${items.map((x) => `<li>${inlineMd(x.t)}${x.sub.length
                    ? `<ul class="list-[circle] pl-5 mt-0.5 space-y-0.5">${x.sub.map((u) => `<li>${inlineMd(u)}</li>`).join('')}</ul>` : ''}</li>`).join('')}</${ordered ? 'ol' : 'ul'}>`;
            } else if (!line.trim()) {
                flush();
            } else {
                para.push(line);
            }
        }
        flush();
        return html;
    }

    function toast(msg, kind = 'info') {
        const el = document.createElement('div');
        const color = kind === 'warn' ? 'border-amber-500/60 text-amber-200' : kind === 'ok' ? 'border-emerald-500/60 text-emerald-200' : 'border-cyan-500/60 text-cyan-200';
        el.className = `fixed bottom-5 right-5 z-[9999] max-w-sm px-4 py-3 rounded-xl bg-slate-900/95 border ${color} text-sm shadow-2xl`;
        el.textContent = msg;
        document.body.appendChild(el);
        if (window.VcsIcons) window.VcsIcons.iconize(el);
        setTimeout(() => el.remove(), 3800);
    }

    // ---------------------------------------------------------------- data
    function loadData(cb) {
        if (window.VCS_EXAM_DATA) return cb();
        const p = document.createElement('script');
        p.src = PRACTICE_SRC; // bộ luyện tập (nhỏ) – lỗi nạp không chặn đề thi
        document.body.appendChild(p);
        root.innerHTML = '<div class="glass-card p-8 text-center text-slate-300">⏳ Đang nạp bộ đề VCS (pcap, log, đáp án)…</div>';
        const s = document.createElement('script');
        s.src = DATA_SRC;
        s.onload = cb;
        s.onerror = () => {
            root.innerHTML = '<div class="glass-card p-8 text-center text-rose-300">Không nạp được <code>js/vcs_exam_data.js</code>. Hãy chạy <code>python3 tools/vcs/build_vcs_exam.py</code>.</div>';
        };
        document.body.appendChild(s);
    }

    const exams = () => (window.VCS_EXAM_DATA ? window.VCS_EXAM_DATA.exams : []);
    const findExam = (id) => exams().find((e) => e.id === id);
    const gradable = (it) => it.type !== 'section';
    const allItems = (ex) => ex.parts.flatMap((p) => p.items);

    function loadState(id) { return readJSON(LS_STATE + id, null); }
    function saveState(now = false) {
        if (!state) return;
        clearTimeout(saveTimer);
        const go = () => writeJSON(LS_STATE + state.examId, state);
        if (now) go(); else saveTimer = setTimeout(go, 350);
    }

    function newState(ex, mode) {
        const order = {};
        allItems(ex).forEach((it) => {
            if (it.type === 'mcq') {
                const idx = it.options.map((_, i) => i);
                for (let i = idx.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [idx[i], idx[j]] = [idx[j], idx[i]]; }
                order[it.id] = idx;
            }
        });
        return {
            attemptId: `${ex.id}-${Date.now()}`, examId: ex.id, mode, startedAt: Date.now(),
            durationSec: ex.durationMin * 60, answers: {}, self: {}, order, notes: '', part: 'p1',
            submitted: false, submittedAt: null, savedToHistory: false,
        };
    }

    // ---------------------------------------------------------------- grading
    const norm = (s) => String(s ?? '').trim().toLowerCase().replace(/^["'`]+|["'`]+$/g, '').replace(/\s+/g, ' ');

    function checkInput(it, raw) {
        const v = norm(raw);
        if (!v) return false;
        return it.accept.some((a) => {
            if (a.t === 'exact') return v === norm(a.v);
            if (a.t === 'contains') return v.includes(norm(a.v));
            if (a.t === 'regex') { try { return new RegExp(a.v, 'i').test(String(raw).trim()); } catch { return false; } }
            if (a.t === 'set') {
                const toks = v.split(/[^0-9a-z._-]+/).filter(Boolean);
                const want = a.v.map(norm);
                return toks.length === want.length && new Set(toks).size === toks.length && want.every((w) => toks.includes(w));
            }
            return false;
        });
    }

    function lineScore(it, sel) {
        sel = sel || [];
        if (!sel.length || sel.some((l) => !it.okLines.includes(l))) return 0;
        const hit = it.bugLines.filter((l) => sel.includes(l)).length;
        return it.linePoints * hit / it.bugLines.length;
    }

    function rubricScore(it) {
        const ticks = state.self[it.id] || {};
        return (it.rubric || []).reduce((s, r, i) => s + (ticks[i] ? r.p : 0), 0);
    }

    function itemScore(it) {
        const a = state.answers[it.id];
        switch (it.type) {
            case 'mcq': return a === it.answer ? it.points : 0;
            case 'input': return checkInput(it, a) ? it.points : 0;
            case 'codebug': return lineScore(it, a && a.lines) + rubricScore(it);
            case 'short': case 'script': return rubricScore(it);
            default: return 0;
        }
    }

    function isAnswered(it) {
        const a = state.answers[it.id];
        if (a === undefined || a === null) return false;
        if (it.type === 'codebug') return !!(a.lines && a.lines.length) || !!(a.payload || a.fix);
        if (it.type === 'script') return !!(a.code && a.code.trim());
        return String(a).trim() !== '';
    }

    function scoreSummary() {
        const parts = exam.parts.map((p) => {
            const items = p.items.filter(gradable);
            return {
                id: p.id, title: p.title, max: p.points,
                score: items.reduce((s, it) => s + itemScore(it), 0),
                selfPending: items.filter((it) => (it.rubric && it.rubric.length) && !Object.values(state.self[it.id] || {}).some(Boolean)).length,
            };
        });
        return { parts, total: parts.reduce((s, p) => s + p.score, 0), max: parts.reduce((s, p) => s + p.max, 0) };
    }

    // ---------------------------------------------------------------- artifacts
    function artifactBlob(art) {
        if (art.b64) {
            const bin = atob(art.b64);
            const u8 = new Uint8Array(bin.length);
            for (let i = 0; i < bin.length; i++) u8[i] = bin.charCodeAt(i);
            return new Blob([u8], { type: art.mime });
        }
        return new Blob([art.text], { type: art.mime + ';charset=utf-8' });
    }

    function download(art) {
        const url = URL.createObjectURL(artifactBlob(art));
        const a = document.createElement('a');
        a.href = url;
        a.download = art.filename;
        document.body.appendChild(a);
        a.click();
        a.remove();
        setTimeout(() => URL.revokeObjectURL(url), 2000);
    }

    function artifactSize(art) {
        const n = art.b64 ? Math.floor(art.b64.length * 3 / 4) : new Blob([art.text]).size;
        return n > 1048576 ? `${(n / 1048576).toFixed(1)} MB` : `${Math.ceil(n / 1024)} KB`;
    }

    function renderArtifact(key) {
        const art = exam.artifacts[key];
        if (!art) return '';
        const lines = art.text ? art.text.split('\n').length - 1 : 0;
        return `<div class="vcs-artifact rounded-xl border border-slate-700/70 bg-slate-950/60 my-2" data-art="${key}">
            <div class="flex flex-wrap items-center gap-2 px-3 py-2">
                <span class="text-lg">${art.b64 ? '📦' : '📄'}</span>
                <div class="flex-1 min-w-[180px]"><div class="text-sm font-semibold text-slate-100">${esc(art.title)}</div>
                <div class="text-[11px] text-slate-400 font-mono">${esc(art.filename)} · ${artifactSize(art)}${lines ? ` · ${lines} dòng` : ''}</div></div>
                ${art.text ? '<button class="btn-secondary text-xs py-1 px-2.5" data-action="toggle-viewer">🔎 Xem & lọc</button>' : ''}
                <button class="btn-primary text-xs py-1 px-2.5" data-action="download" data-art="${key}">⬇️ Tải về</button>
            </div>
            ${art.b64 ? '<div class="px-3 pb-2 text-[11px] text-slate-400">Mở bằng Wireshark (View → Time Display Format → UTC) hoặc <code class="vcs-code">tcpdump -nn -r ' + esc(art.filename) + '</code>.</div>' : ''}
            ${art.text ? `<div class="vcs-viewer hidden border-t border-slate-800 p-2">
                <div class="flex flex-wrap gap-2 items-center mb-2">
                    <input type="text" class="vcs-filter flex-1 min-w-[200px] bg-slate-900 border border-slate-700 rounded-lg px-2 py-1 text-xs font-mono text-slate-100" placeholder="Lọc bằng regex (không phân biệt hoa thường), vd: 45\\.137|sqlmap|\\s(404|500)\\s">
                    <label class="text-[11px] text-slate-400 flex items-center gap-1"><input type="checkbox" class="vcs-invert"> loại trừ (grep -v)</label>
                    <span class="vcs-count text-[11px] text-cyan-300 font-mono"></span>
                </div>
                <pre class="vcs-pre vcs-log max-h-[420px] overflow-auto text-[11px] leading-[1.45]"></pre>
            </div>` : ''}
        </div>`;
    }

    function refreshViewer(box) {
        const art = box.dataset.tk ? TEXTS[box.dataset.tk] : exam.artifacts[box.dataset.art];
        const q = box.querySelector('.vcs-filter').value;
        const inv = box.querySelector('.vcs-invert').checked;
        const out = box.querySelector('.vcs-log');
        const cnt = box.querySelector('.vcs-count');
        let re = null;
        if (q) {
            try { re = new RegExp(q, 'i'); } catch { cnt.textContent = 'regex lỗi'; return; }
        }
        const lines = art.text.split('\n');
        if (lines[lines.length - 1] === '') lines.pop();
        const LIMIT = 1500;
        let shown = 0, matched = 0, html = '';
        lines.forEach((l, i) => {
            const ok = re ? (re.test(l) !== inv) : true;
            if (!ok) return;
            matched++;
            if (shown < LIMIT) {
                html += `<span class="vcs-ln">${i + 1}</span>${esc(l)}\n`;
                shown++;
            }
        });
        out.innerHTML = html || '<span class="text-slate-500">(không có dòng khớp)</span>';
        cnt.textContent = `${matched}/${lines.length} dòng${matched > LIMIT ? ` · hiển thị ${LIMIT} dòng đầu` : ''}`;
    }

    // ---------------------------------------------------------------- report checker
    function checkReport(it, text) {
        const exp = exam.expectedReport;
        let got;
        try { got = JSON.parse(text); } catch (e) { return `<div class="text-rose-300">JSON không hợp lệ: ${esc(e.message)}</div>`; }
        const reveal = state.submitted;
        const rows = [];
        const ok = (cond, label, detail) => rows.push(`<li class="${cond ? 'text-emerald-300' : 'text-rose-300'}">${cond ? '✔' : '✘'} ${label}${!cond && detail ? ` <span class="text-slate-400">– ${detail}</span>` : ''}</li>`);
        const gs = got.summary || {};
        ok(gs.malformed === exp.summary.malformed, 'Số dòng malformed', reveal ? `kỳ vọng ${exp.summary.malformed}, bạn ${gs.malformed}` : 'chưa khớp');
        ok(gs.total_lines === exp.summary.total_lines, 'Tổng số dòng', reveal ? `kỳ vọng ${exp.summary.total_lines}, bạn ${gs.total_lines}` : 'chưa khớp');
        const gf = new Map((got.flagged_ips || []).map((x) => [x.ip, x]));
        const ef = new Map(exp.flagged_ips.map((x) => [x.ip, x]));
        const missing = [...ef.keys()].filter((k) => !gf.has(k));
        const extra = [...gf.keys()].filter((k) => !ef.has(k));
        ok(!missing.length && !extra.length, `Danh sách IP bị gắn cờ (${ef.size} IP)`,
            reveal ? `thiếu: ${missing.join(', ') || '–'}; thừa: ${extra.join(', ') || '–'}` : `thiếu ${missing.length}, thừa ${extra.length}`);
        const wrongCnt = [...ef.keys()].filter((k) => gf.has(k) && gf.get(k).max_errors_in_window !== ef.get(k).max_errors_in_window);
        ok(!wrongCnt.length, 'Giá trị max_errors_in_window', reveal ? wrongCnt.map((k) => `${k}: kỳ vọng ${ef.get(k).max_errors_in_window}, bạn ${gf.get(k).max_errors_in_window}`).join('; ') : `${wrongCnt.length} IP lệch`);
        const ge = new Set((got.suspicious_endpoints || []).map((x) => x.path));
        const ee = new Set(exp.suspicious_endpoints.map((x) => x.path));
        const em = [...ee].filter((p) => !ge.has(p));
        const ex = [...ge].filter((p) => !ee.has(p));
        ok(!em.length && !ex.length, `Endpoint bất thường (${ee.size})`, reveal ? `thiếu: ${em.join(', ') || '–'}; thừa: ${ex.join(', ') || '–'}` : `thiếu ${em.length}, thừa ${ex.length}`);
        if (exp.blocklist) {
            const gb = new Set(got.blocklist || []);
            ok(exp.blocklist.length === gb.size && exp.blocklist.every((x) => gb.has(x)), 'Khóa "blocklist"', reveal ? '' : 'chưa khớp');
        }
        const pass = rows.filter((r) => r.includes('✔')).length;
        return `<div class="text-xs"><div class="mb-1 font-semibold ${pass === rows.length ? 'text-emerald-300' : 'text-amber-300'}">Khớp ${pass}/${rows.length} tiêu chí</div><ul class="space-y-0.5">${rows.join('')}</ul>
            ${reveal ? '' : '<div class="text-slate-500 mt-1">Chi tiết sai lệch sẽ hiện sau khi nộp bài.</div>'}</div>`;
    }

    // ---------------------------------------------------------------- render: home
    function renderHome() {
        stopTimer();
        exam = null;
        state = null;
        const hist = readJSON(LS_HIST, []);
        const isMod = (ex) => /^vcsm\d/.test(ex.id);
        const card = (ex) => {
            const st = loadState(ex.id);
            const inProgress = st && !st.submitted;
            const done = st && st.submitted;
            const left = inProgress && st.mode === 'timed' ? st.durationSec - (Date.now() - st.startedAt) / 1000 : null;
            return `<div class="glass-card p-5 flex flex-col gap-3">
                <div class="flex items-start gap-3">
                    <div class="w-11 h-11 rounded-2xl bg-cyan-950/70 border border-cyan-500/40 flex items-center justify-center text-xl text-cyan-300">${isMod(ex) ? '📚' : '🛡️'}</div>
                    <div class="flex-1"><div class="text-[11px] uppercase tracking-wider text-cyan-400 font-bold">${esc(ex.short)} · ${ex.durationMin}′ · ${ex.parts.reduce((t, p) => t + p.points, 0)} điểm${isMod(ex) ? ` · ${ex.parts.length} mục` : ''}</div>
                    <h3 class="text-base font-bold text-slate-100 leading-snug">${esc(ex.title.replace(/^Đề \d+ – /, ''))}</h3></div>
                </div>
                <div class="text-xs text-slate-400 leading-relaxed">${md(ex.intro.split('\n\n')[0])}</div>
                ${inProgress ? `<div class="text-xs text-amber-300">⏸️ Đang làm dở (${st.mode === 'timed' ? (left > 0 ? 'còn ' + fmtClock(left) : 'đã hết giờ') : 'luyện tự do'})</div>` : ''}
                ${done ? '<div class="text-xs text-emerald-300">✅ Đã nộp – có thể xem lại & tự chấm rubric</div>' : ''}
                <div class="flex flex-wrap gap-2 mt-auto">
                    ${inProgress ? `<button class="btn-primary text-xs py-2 px-3" data-action="resume" data-exam="${ex.id}">▶️ Tiếp tục</button>` : ''}
                    ${done ? `<button class="btn-primary text-xs py-2 px-3" data-action="resume" data-exam="${ex.id}">📊 Xem kết quả</button>` : ''}
                    <button class="${st ? 'btn-secondary' : 'btn-primary'} text-xs py-2 px-3" data-action="start" data-mode="timed" data-exam="${ex.id}">⏱️ Thi thử ${ex.durationMin}′</button>
                    <button class="btn-secondary text-xs py-2 px-3" data-action="start" data-mode="free" data-exam="${ex.id}">📖 Luyện tự do</button>
                </div>
            </div>`;
        };
        const cards = exams().filter((ex) => !isMod(ex)).map(card).join('');
        const modCards = exams().filter(isMod).map(card).join('');
        const p0 = exams()[0];
        const structure = p0 ? p0.parts.map((p, i) => `<tr><td>Phần ${i + 1}</td><td>${esc(p.title.replace(/^Phần \d – /, ''))}</td><td>${p.suggestMin}′</td><td>${p.points}</td></tr>`).join('') : '';
        const histRows = hist.slice().reverse().slice(0, 15).map((h) => `<tr>
            <td>${fmtDate(h.submittedAt)}</td><td>${esc(h.short || h.examId)}</td><td>${h.mode === 'timed' ? '⏱️ Thi thử' : '📖 Tự do'}</td>
            <td class="font-mono">${fmtClock(h.usedSec)}</td>
            <td>${h.parts.map((p) => `<span class="font-mono">${fmtPts(p.score)}/${p.max}</span>`).join(' · ')}</td>
            <td class="font-bold ${h.score >= 70 ? 'text-emerald-300' : h.score >= 50 ? 'text-amber-300' : 'text-rose-300'}">${fmtPts(h.score)}</td></tr>`).join('');
        const nEx = exams().filter((ex) => !isMod(ex)).length, nMod = exams().filter(isMod).length;
        const sec = (key, icon, title, meta, body, extra = '') => `<section class="vcs-sec" id="vcs-sec-${key}" data-sec="${key}">
            <div class="vcs-sec-h" data-action="sec-toggle" data-sec="${key}">
                <span class="vcs-sec-ic">${icon}</span>
                <h3 class="vcs-sec-t">${title}</h3>
                <span class="vcs-sec-m">${meta}</span>${extra}
                <span class="vcs-sec-chev" aria-hidden="true"></span>
            </div>
            <div class="vcs-sec-b">${body}</div></section>`;
        const toc = [['intro', 'Giới thiệu', '🛡️'], ['path', 'Lộ trình ôn tập', '🧭'], ['exams', 'Đề thi thử', '📄'], ['mods', 'Ôn theo Module', '📚'], ['hist', 'Lịch sử', '📈']]
            .filter(([k]) => (k !== 'path' || window.vcsPractice) && (k !== 'mods' || nMod))
            .map(([k, t, ic]) => `<button class="vcs-toc-a" data-action="sec-goto" data-sec="${k}"><span class="vcs-toc-ic">${ic}</span><span>${t}</span></button>`).join('');
        root.innerHTML = `<div class="vcs-homegrid max-w-7xl mx-auto">
            <aside class="vcs-toc">
                <span class="vcs-toc-l">Mục lục</span>
                <nav class="vcs-toc-list">${toc}</nav>
                <div class="vcs-toc-all">
                    <button class="vcs-toc-b" data-action="sec-all" data-open="0">Thu gọn tất cả</button>
                    <button class="vcs-toc-b" data-action="sec-all" data-open="1">Mở tất cả</button>
                </div>
            </aside>
            <div class="vcs-home">
            ${sec('intro', '🛡️', 'Luyện thi VCS – Chuyên viên An ninh mạng / Network Security', `${exams().length} đề · cấu trúc & cách làm bài`, `
                <p class="text-xs text-slate-400 mb-3">Mô phỏng bài kiểm tra chuyên môn: kiến thức nền, phân tích PCAP & log thật, code review, scripting. Đáp án & rubric chấm chi tiết.</p>
                <div class="overflow-x-auto"><table class="vcs-table"><tr><th>Phần</th><th>Nội dung</th><th>Thời gian gợi ý</th><th>Điểm</th></tr>${structure}</table></div>
                <div class="text-xs text-slate-400 leading-relaxed mt-3">${md(p0 ? p0.intro.split('\n\n').slice(1).join('\n\n') : '')}</div>`)}
            ${window.vcsPractice ? `<section class="vcs-sec vcs-sec-ext" id="vcs-sec-path" data-sec="path">
                <div class="flex flex-wrap items-center gap-2 mb-3">
                    <button class="btn-primary text-xs py-1.5 px-3.5" data-action="vcs-path-mode" data-mode="theory">📖 Mode Lý thuyết (Lộ trình)</button>
                    <button class="btn-secondary text-xs py-1.5 px-3.5" data-action="vcs-path-mode" data-mode="labs">🐳 Mode Thực hành (3 Lab Docker WBS)</button>
                </div>
                <div id="vcs-path-theory-wrap">${window.vcsPractice.homeSection()}</div>
                <div id="vcs-wbs-labs-view" class="hidden"></div>
            </section>` : ''}
            ${sec('exams', '📄', 'Đề thi thử theo vị trí tuyển dụng', `${nEx} đề`, `<div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">${cards}</div>`)}
            ${nMod ? sec('mods', '📚', 'Ôn theo Module khoá học', `${nMod} đề · mỗi phần là một mục nhỏ 5–7 câu`, `<div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">${modCards}</div>`) : ''}
            ${sec('hist', '📈', 'Lịch sử thi thử', `${hist.length} lượt`, hist.length ? `<div class="overflow-x-auto"><table class="vcs-table"><tr><th>Ngày nộp</th><th>Đề</th><th>Chế độ</th><th>Thời gian</th><th>Điểm từng phần</th><th>Tổng</th></tr>${histRows}</table></div>`
                : '<div class="text-xs text-slate-500">Chưa có lượt thi nào được lưu. Sau khi nộp bài và tự chấm rubric, bấm “Lưu kết quả”.</div>',
                hist.length ? '<button class="btn-secondary text-[11px] py-1 px-2" data-action="clear-history">Xóa lịch sử</button>' : '')}
            </div></div>`;
        const ext = root.querySelector('.vcs-sec-ext');
        if (ext) {
            const h = ext.querySelector('.glass-card > div');
            if (h) { h.classList.add('vcs-sec-h', 'vcs-sec-h-ext'); h.dataset.action = 'sec-toggle'; h.dataset.sec = 'path'; h.insertAdjacentHTML('beforeend', '<span class="vcs-sec-chev" aria-hidden="true"></span>'); }
        }
        applySecState();
        setTopVar();
        scrollSpy();
    }

    // Tô sáng mục đang xem trong thanh Mục lục.
    let spyObs = null;
    function scrollSpy() {
        if (spyObs) spyObs.disconnect();
        if (!('IntersectionObserver' in window)) return;
        const vis = new Map();
        spyObs = new IntersectionObserver((ents) => {
            ents.forEach((e) => vis.set(e.target.dataset.sec, e.isIntersecting ? e.boundingClientRect.top : null));
            let best = null, bt = Infinity;
            vis.forEach((top, k) => { if (top !== null && Math.abs(top) < bt) { bt = Math.abs(top); best = k; } });
            if (best) root.querySelectorAll('.vcs-toc-a').forEach((b) => b.classList.toggle('active', b.dataset.sec === best));
        }, { rootMargin: '-15% 0px -55% 0px' });
        root.querySelectorAll('.vcs-sec').forEach((el) => spyObs.observe(el));
    }

    function setTopVar() {
        const hd = document.querySelector('header.navbar');
        const hs = hd ? getComputedStyle(hd) : null;
        root.style.setProperty('--vcs-top', (hs && /sticky|fixed/.test(hs.position) ? hd.offsetHeight : 0) + 10 + 'px');
    }

    const LS_SEC = 'vcs_home_collapsed';
    function applySecState() {
        const c = readJSON(LS_SEC, {});
        root.querySelectorAll('.vcs-sec').forEach((el) => el.classList.toggle('collapsed', !!c[el.dataset.sec]));
    }
    function setSec(key, collapsed) {
        const c = readJSON(LS_SEC, {});
        if (key === '*') root.querySelectorAll('.vcs-sec').forEach((el) => { c[el.dataset.sec] = collapsed; });
        else c[key] = collapsed;
        writeJSON(LS_SEC, c);
        applySecState();
    }

    // ---------------------------------------------------------------- render: exam
    function startExam(id, mode) {
        const ex = findExam(id);
        const prev = loadState(id);
        if (prev && !prev.submitted && !confirm('Bạn đang làm dở đề này. Bắt đầu lượt mới sẽ xóa bài đang làm. Tiếp tục?')) return;
        exam = ex;
        state = newState(ex, mode);
        saveState(true);
        renderExam();
    }

    function resumeExam(id) {
        exam = findExam(id);
        state = loadState(id);
        if (!state) return renderHome();
        renderExam();
    }

    function remaining() { return state.durationSec - (Date.now() - state.startedAt) / 1000; }
    function usedSec() { return ((state.submittedAt || Date.now()) - state.startedAt) / 1000; }

    function renderExam() {
        const part = exam.parts.find((p) => p.id === state.part) || exam.parts[0];
        const sum = state.submitted ? scoreSummary() : null;
        const tabs = exam.parts.map((p, i) => {
            const items = p.items.filter(gradable);
            const done = items.filter(isAnswered).length;
            const ps = sum ? sum.parts[i] : null;
            const pct = ps ? (ps.score / ps.max) * 100 : (done / Math.max(1, items.length)) * 100;
            return `<button class="vcs-ptab ${p.id === part.id ? 'active' : ''}" data-action="part" data-part="${p.id}" title="${esc(p.title)}">
                <span class="vcs-ptab-n">P${i + 1}</span>
                <span class="vcs-ptab-t">${esc(p.title.replace(/^(Phần|Mục) \d+\s*[–-]\s*/, ''))}</span>
                <span class="vcs-ptab-s">${ps ? fmtPts(ps.score) + '/' + ps.max + 'đ' : done + '/' + items.length}</span>
                <span class="vcs-ptab-bar"><i style="width:${pct}%"></i></span></button>`;
        }).join('');
        const qnav = part.items.filter(gradable).map((it, k) => {
            const a = state.answers[it.id];
            let st = isAnswered(it) ? 'ans' : '';
            if (it.type === 'mcq' && a !== undefined && (state.submitted || state.mode === 'free')) st = a === it.answer ? 'ok' : 'bad';
            else if (state.submitted && it.type !== 'mcq') { const sc = itemScore(it); st = sc === null ? st : sc >= it.points - 1e-9 ? 'ok' : sc > 0 ? 'part' : 'bad'; }
            return `<button class="vcs-qn ${st}" data-action="goto" data-item="${it.id}" title="${esc(it.id.toUpperCase())}">${k + 1}</button>`;
        }).join('');
        let acc = 0;
        const segs = exam.parts.map((p, i) => {
            const w = (p.suggestMin / exam.durationMin) * 100;
            const s = `<div class="h-full border-r border-slate-950 ${['bg-cyan-700/60', 'bg-violet-700/60', 'bg-rose-700/60', 'bg-emerald-700/60'][i % 4]}" style="width:${w}%" title="P${i + 1}: ${acc}′–${acc + p.suggestMin}′"></div>`;
            acc += p.suggestMin;
            return s;
        }).join('');
        const actions = state.submitted
            ? `<button class="btn-secondary text-xs py-2 px-3" data-action="restart">🔁 Làm lại</button>
               <button class="btn-primary text-xs py-2 px-3" data-action="save-history">💾 ${state.savedToHistory ? 'Cập nhật lịch sử' : 'Lưu kết quả'}</button>`
            : '<button class="btn-primary text-xs py-2 px-3" data-action="submit">📤 Nộp bài</button>';
        root.innerHTML = `<div class="vcs-exam max-w-6xl mx-auto lg:grid lg:grid-cols-[272px_minmax(0,1fr)] lg:gap-5 lg:items-start">
            <aside class="vcs-side glass-card !rounded-2xl p-3 lg:p-4 lg:sticky z-30">
                <div class="flex items-center gap-2">
                    <button class="btn-secondary text-xs py-1.5 px-2.5" data-action="home" title="Danh sách đề">←</button>
                    <div class="flex-1 min-w-0 text-[13px] font-bold text-slate-100 leading-snug line-clamp-2">${esc(exam.title)}</div>
                </div>
                <div class="flex lg:flex-col items-center lg:items-stretch gap-2 mt-2 lg:mt-3">
                    <div class="vcs-clockbox"><span class="text-[10px] uppercase tracking-wider text-slate-400">${state.submitted ? 'Đã làm' : state.mode === 'timed' ? 'Còn lại' : 'Thời gian'}</span>
                        <span class="font-mono text-lg font-extrabold text-slate-100" id="vcs-clock">--:--:--</span></div>
                    ${state.mode === 'timed' && !state.submitted ? `<div class="hidden lg:flex relative h-1.5 rounded-full overflow-hidden bg-slate-900">${segs}<div id="vcs-now" class="absolute top-0 bottom-0 w-0.5 bg-amber-300"></div></div>` : ''}
                    <div class="flex lg:grid lg:grid-cols-2 gap-1.5 ml-auto lg:ml-0">
                        <button class="btn-secondary text-xs py-2 px-3" data-action="toggle-notes">📝 Ghi chú</button>${actions}</div>
                </div>
                <div id="vcs-notes" class="${state.notesOpen ? '' : 'hidden'} mt-2">
                    <textarea class="vcs-ta w-full h-28" data-field="notes" placeholder="Chỗ nào bí: ghi lại ở đây rồi chuyển câu – cuối giờ xem lại để tự học.">${esc(state.notes)}</textarea>
                </div>
                <div class="vcs-ptabs mt-2 lg:mt-4">${tabs}</div>
                <div class="hidden lg:block mt-4">
                    <div class="text-[10px] uppercase tracking-wider text-slate-500 mb-1.5">Câu trong phần này</div>
                    <div class="grid grid-cols-6 gap-1.5">${qnav}</div>
                </div>
            </aside>
            <main class="min-w-0 max-w-[54rem]">
            ${sum ? renderScoreboard(sum) : ''}
            ${exam.theory && (state.mode === 'free' || state.submitted) ? `<details class="glass-card p-4 sm:p-5 mt-3 lg:mt-0 !rounded-2xl border border-sky-700/50 bg-sky-950/15">
                <summary class="cursor-pointer text-sm sm:text-base font-extrabold text-sky-300">📚 Lý thuyết tổng hợp cả đề <span class="text-[11px] font-normal text-slate-400">— tóm tắt từ tài liệu chính thống (bấm để mở)</span></summary>
                <div class="text-sm text-slate-200 leading-relaxed mt-3 vcs-theory">${md(exam.theory)}</div></details>` : ''}
            <div class="glass-card px-3 py-4 sm:p-6 mt-3 space-y-5 sm:space-y-4">
                <div><h2 class="text-base sm:text-lg font-extrabold text-slate-100">${esc(part.title)}</h2>
                <div class="text-xs text-slate-400">🎯 ${esc(part.goal)} · Gợi ý ${part.suggestMin} phút · ${part.points} điểm
                ${window.vcsPractice && (state.mode === 'free' || state.submitted) ? ` · <a href="#" class="text-cyan-300 underline" data-action="p-part" data-part="${part.id}">📖 Ôn lý thuyết & luyện phần này</a>` : ''}</div></div>
                ${state.mode === 'free' && !state.submitted ? '<div class="text-xs text-emerald-300/90 bg-emerald-950/20 border border-emerald-700/40 rounded-lg px-3 py-2">📖 Chế độ luyện tự do: chọn đáp án là <b>lộ đúng/sai và giải thích ngay</b> (mỗi câu chỉ chọn một lần). Bấm “🔁 Làm lại” để luyện lại từ đầu.</div>' : ''}
                ${part.items.map(renderItem).join('')}
                <div class="flex justify-between pt-2">
                    ${navBtn(part, -1)}${navBtn(part, 1)}
                </div>
            </div></main></div>`;
        setTopVar();
        if (spyObs) { spyObs.disconnect(); spyObs = null; }
        tick();
        startTimer();
    }

    function navBtn(part, dir) {
        const i = exam.parts.findIndex((p) => p.id === part.id) + dir;
        if (i < 0 || i >= exam.parts.length) return '<span></span>';
        return `<button class="btn-secondary text-xs py-2 px-3" data-action="part" data-part="${exam.parts[i].id}">${dir < 0 ? '← ' : ''}Phần ${i + 1}${dir > 0 ? ' →' : ''}</button>`;
    }

    function renderScoreboard(sum) {
        const pending = sum.parts.reduce((s, p) => s + p.selfPending, 0);
        return `<div class="glass-card p-4 mt-3">
            <div class="flex flex-wrap items-center gap-4">
                <div><div class="text-[11px] uppercase text-slate-400">Tổng điểm</div>
                <div class="text-3xl font-extrabold ${sum.total >= 70 ? 'text-emerald-300' : sum.total >= 50 ? 'text-amber-300' : 'text-rose-300'}">${fmtPts(sum.total)}<span class="text-base text-slate-400">/${sum.max}</span></div></div>
                ${sum.parts.map((p, i) => `<div class="min-w-[120px]"><div class="text-[11px] text-slate-400">Phần ${i + 1}</div>
                    <div class="font-mono text-sm text-slate-100">${fmtPts(p.score)}/${p.max}</div>
                    <div class="h-1.5 rounded bg-slate-800 mt-1"><div class="h-full rounded bg-cyan-400" style="width:${(p.score / p.max) * 100}%"></div></div></div>`).join('')}
                <div class="text-xs text-slate-400">⏱️ ${fmtClock(usedSec())}${state.mode === 'timed' ? ' / ' + fmtClock(exam.durationMin * 60) : ''}</div>
            </div>
            ${pending ? `<div class="text-xs text-amber-300 mt-2">⚠️ Còn ${pending} câu tự luận/script chưa tự chấm – đối chiếu đáp án mẫu và tick rubric để điểm chính xác.</div>` : ''}
        </div>`;
    }

    function pointsBadge(it) {
        const s = state.submitted ? itemScore(it) : null;
        const cls = s === null ? 'text-slate-400 border-slate-700' : s >= it.points - 1e-9 ? 'text-emerald-300 border-emerald-600/60' : s > 0 ? 'text-amber-300 border-amber-600/60' : 'text-rose-300 border-rose-600/60';
        return `<span class="text-[11px] font-mono px-2 py-0.5 rounded-full border ${cls}">${s === null ? '' : fmtPts(s) + '/'}${fmtPts(it.points)}đ</span>`;
    }

    function itemHead(it) {
        return `<div class="flex items-start gap-2 mb-2">
            <span class="text-[11px] font-bold text-cyan-300 bg-cyan-950/60 border border-cyan-800/60 rounded px-1.5 py-0.5 mt-0.5">${esc(it.id.toUpperCase())}</span>
            <span class="text-[11px] text-slate-500 mt-1">${esc(it.topic || '')}</span><span class="flex-1"></span>${pointsBadge(it)}</div>`;
    }

    function renderRubric(it) {
        if (!state.submitted || !it.rubric) return '';
        const ticks = state.self[it.id] || {};
        return `<div class="mt-3 rounded-xl border border-violet-700/50 bg-violet-950/20 p-3">
            <div class="text-xs font-bold text-violet-300 mb-1.5">✍️ Tự chấm theo rubric (so với đáp án mẫu)</div>
            ${it.rubric.map((r, i) => `<label class="flex items-start gap-2 text-xs text-slate-300 py-0.5 cursor-pointer">
                <input type="checkbox" class="mt-0.5" data-action="tick" data-item="${it.id}" data-idx="${i}" ${ticks[i] ? 'checked' : ''}>
                <span class="flex-1">${inlineMd(r.t)}</span><span class="font-mono text-violet-300">+${fmtPts(r.p)}</span></label>`).join('')}
        </div>`;
    }

    const modelBox = (title, body, open = true) => `<details class="vcs-exp-box mt-3" ${open ? 'open' : ''}>
        <summary class="vcs-exp-sum">${title}</summary><div class="vcs-exp-body text-[13px] text-slate-200 leading-relaxed">${md(body)}</div></details>`;

    const mcqVerdict = (it, a) => `<div class="mt-2.5 text-xs font-semibold ${a === it.answer ? 'text-emerald-300' : 'text-rose-300'}">${a === it.answer ? '✔ Chính xác!' : '✘ Chưa đúng — đáp án đúng được tô xanh ở trên. Đọc kỹ giải thích từng phương án bên dưới.'}</div>`;

    // Lời giải có cấu trúc rõ ràng: (1) Đáp án đúng + cơ chế, (2) Phân tích từng phương án sai theo đúng thứ tự hiển thị, (3) Thuật ngữ.
    function splitExplainLines(src) {
        return String(src || '').split('\n').map((line) => {
            const t = line.trim();
            if (!t || t.length < 85 || /^(```|\||::|>|#|- |\d+\. )/.test(t)) return line;
            const out = [];
            let buf = '', inCode = false, paren = 0;
            for (let i = 0; i < line.length; i++) {
                const ch = line[i];
                if (ch === '`') inCode = !inCode;
                else if (!inCode) {
                    if (ch === '(') paren++;
                    else if (ch === ')' && paren > 0) paren--;
                }
                buf += ch;
                if (!inCode && paren === 0 && ch === '.' && line[i + 1] === ' ') {
                    const next = line[i + 2] || '';
                    const isStart = /[A-ZÀÁÂÃÈÉÊÌÍÒÓÔÕÙÚĂĐĨŨƠƯẠ-Ỹ`*]/.test(next);
                    const abbr = /(?:^|[\s(])(?:v\.d|vd|e\.g|i\.e|etc|tp|st|no|vs|[a-zA-Z0-9])$/i.test(buf.slice(0, -1));
                    if (isStart && !abbr && buf.trim().length >= 25 && line.length - i > 20) {
                        out.push(buf.trim());
                        buf = '';
                        i++; // bỏ qua dấu cách sau dấu chấm
                    }
                }
            }
            if (buf.trim()) out.push(buf.trim());
            return out.join('\n\n');
        }).join('\n');
    }

    function renderMcqExplain(it, order, a) {
        const letterOf = {};
        order.forEach((oi, k) => { letterOf[oi] = LETTERS[k]; });
        const fix = (s) => String(s || '').replace(/\[\[(\d)\]\]/g, (_, k) => letterOf[+k] || '?');
        const plain = (s) => String(s).replace(/\*/g, '');
        const [rawCore, ...gl] = String(it.explain || '').split('\n\n📖');

        // Nếu chưa có why[], tách đoạn "**Vì sao các phương án khác sai:**" (nếu có) cho gọn
        const hasWhy = Array.isArray(it.why);
        const coreParts = rawCore.split(/\n+\*\*Vì sao các phương án khác sai:\*\*\s*/i);
        const coreText = coreParts[0] || '';
        const legacyWrongText = !hasWhy && coreParts[1] ? coreParts[1] : '';

        const correctHtml = `<div class="vcs-exp-correct">
            <div class="vcs-exp-ans">
                <span class="vcs-exp-badge-ok">✅ Đáp án đúng: ${letterOf[it.answer]}</span>
                <span class="font-semibold text-emerald-100">${inlineMd(plain(it.options[it.answer]))}</span>
            </div>
            <div class="vcs-exp-core">${md(splitExplainLines(fix(coreText)))}</div>
        </div>`;

        let wrongHtml = '';
        if (hasWhy) {
            const wrongCards = order.filter((oi) => oi !== it.answer).map((oi) => {
                const picked = a === oi;
                const whyText = it.why[oi] ? fix(it.why[oi]) : 'Phương án này không phù hợp với yêu cầu/ngữ cảnh của câu hỏi.';
                return `<div class="vcs-exp-opt${picked ? ' picked' : ''}">
                    <div class="vcs-exp-opt-h">
                        <span class="vcs-exp-opt-lbl">❌ ${letterOf[oi]}.</span>
                        <span class="vcs-exp-opt-txt">${inlineMd(plain(it.options[oi]))}</span>
                        ${picked ? '<span class="vcs-exp-picked-tag">Bạn đã chọn</span>' : ''}
                    </div>
                    <div class="vcs-exp-opt-why">${md(splitExplainLines(whyText))}</div>
                </div>`;
            }).join('');
            wrongHtml = `<div class="vcs-exp-wrong-wrap">
                <div class="vcs-exp-subh">🔍 Phân tích các phương án còn lại:</div>
                <div class="space-y-2">${wrongCards}</div>
            </div>`;
        } else if (legacyWrongText) {
            wrongHtml = `<div class="vcs-exp-wrong-wrap">
                <div class="vcs-exp-subh">🔍 Vì sao các phương án khác sai:</div>
                <div class="text-[12.5px] text-slate-300 leading-relaxed">${md(splitExplainLines(fix(legacyWrongText)))}</div>
            </div>`;
        }

        const glHtml = gl.length
            ? `<div class="vcs-exp-gl">${md('📖 ' + gl.map((g) => splitExplainLines(g)).join('\n\n📖 '))}</div>`
            : '';

        return `<details class="vcs-exp-box mt-3.5" open>
            <summary class="vcs-exp-sum">💡 Giải thích chi tiết</summary>
            <div class="vcs-exp-body space-y-3.5">${correctHtml}${wrongHtml}${glHtml}</div>
        </details>`;
    }

    function renderItem(it) {
        const dis = state.submitted ? 'disabled' : '';
        const a = state.answers[it.id];
        if (it.type === 'section') {
            return `<div class="pt-2 border-t border-slate-800/80"><h3 class="text-sm font-extrabold text-violet-300">${esc(it.title)}</h3>
                ${it.md ? `<div class="text-xs text-slate-300 leading-relaxed">${md(it.md)}</div>` : ''}
                ${(it.artifacts || []).map(renderArtifact).join('')}</div>`;
        }
        let body = '';
        if (it.type === 'mcq') {
            // Luyện tự do: lộ đáp án + giải thích ngay khi chọn; thi thử: chỉ lộ sau khi nộp.
            const liveFree = state.mode === 'free' && !state.submitted && a !== undefined;
            const reveal = state.submitted || liveFree;
            const order = state.order[it.id] || it.options.map((_, i) => i);
            const short = it.options.every((o) => String(o).replace(/[*`]/g, '').length <= 42);
            body = `<div class="${short ? 'grid grid-cols-1 sm:grid-cols-2 gap-2' : 'space-y-2'}">${order.map((oi, k) => {
                let cls = 'border-slate-700 hover:border-cyan-600/60';
                if (reveal) cls = oi === it.answer ? 'border-emerald-500/80 bg-emerald-950/30' : a === oi ? 'border-rose-500/80 bg-rose-950/30' : 'border-slate-800 opacity-70';
                else if (a === oi) cls = 'border-cyan-500 bg-cyan-950/30';
                return `<label class="vcs-opt flex items-start gap-3 px-3.5 py-3 sm:px-3 sm:py-2.5 rounded-xl border ${cls} ${reveal ? 'cursor-default' : 'cursor-pointer'} text-sm text-slate-200">
                    <input type="radio" name="vcs-${it.id}" class="mt-1" data-action="mcq" data-item="${it.id}" data-opt="${oi}" ${a === oi ? 'checked' : ''} ${reveal ? 'disabled' : ''}>
                    <span><b class="text-cyan-300 mr-1">${LETTERS[k]}.</b>${inlineMd(it.options[oi])}</span></label>`;
            }).join('')}</div>${liveFree ? mcqVerdict(it, a) : ''}${reveal ? renderMcqExplain(it, order, a) : ''}`;
        } else if (it.type === 'input') {
            const ok = state.submitted ? checkInput(it, a) : null;
            body = `<input type="text" class="vcs-in w-full ${ok === null ? '' : ok ? '!border-emerald-500' : '!border-rose-500'}" data-field="answer" data-item="${it.id}" value="${esc(a || '')}" placeholder="${esc(it.placeholder || 'Nhập đáp án')}" ${dis}>
                ${state.submitted ? modelBox(`${ok ? '✅' : '❌'} Đáp án: ${esc(it.answerText)}`, it.explain) : ''}`;
        } else if (it.type === 'short') {
            body = `${!state.submitted && it.template ? `<button class="btn-secondary text-[11px] py-1 px-2 mb-1.5" data-action="template" data-item="${it.id}">↳ Chèn khung: Kết luận → Bằng chứng → Khắc phục</button>` : ''}
                <textarea class="vcs-ta w-full h-48" data-field="answer" data-item="${it.id}" placeholder="Trả lời như phỏng vấn: ngắn gọn, có bằng chứng, có khắc phục." ${dis}>${esc(a || '')}</textarea>
                ${state.submitted ? modelBox('📘 Đáp án mẫu', it.model) + renderRubric(it) : ''}`;
        } else if (it.type === 'codebug') {
            const v = a || {};
            const sel = v.lines || [];
            const code = it.code.split('\n').map((l, i) => {
                const n = i + 1;
                let cls = sel.includes(n) ? 'vcs-sel' : '';
                if (state.submitted) {
                    if (it.bugLines.includes(n)) cls = sel.includes(n) ? 'vcs-good' : 'vcs-miss';
                    else if (sel.includes(n)) cls = it.okLines.includes(n) ? 'vcs-sel' : 'vcs-bad';
                }
                return `<div class="vcs-codeline ${cls}" ${state.submitted ? '' : `data-action="line" data-item="${it.id}" data-line="${n}"`}><span class="vcs-ln">${n}</span>${esc(l) || ' '}</div>`;
            }).join('');
            body = `<div class="text-sm font-semibold text-slate-100 mb-1">${esc(it.title)}</div>
                <div class="text-[11px] text-slate-400 mb-1">👆 Bấm vào số dòng/dòng code để chọn dòng gây lỗi (${it.linePoints}đ tự động).${state.submitted ? ' Xanh = đúng, vàng = bỏ sót, đỏ = chọn sai.' : ''}</div>
                <div class="vcs-pre vcs-codebox">${code}</div>
                <div class="grid grid-cols-1 lg:grid-cols-2 gap-2 mt-2">
                    <textarea class="vcs-ta vcs-codearea h-36" data-field="payload" data-item="${it.id}" placeholder="Payload khai thác minh họa + giải thích" ${dis}>${esc(v.payload || '')}</textarea>
                    <textarea class="vcs-ta vcs-codearea h-36" data-field="fix" data-item="${it.id}" placeholder="Viết lại đoạn code đã vá" ${dis}>${esc(v.fix || '')}</textarea>
                </div>
                ${state.submitted ? modelBox('📘 Root cause · Payload · Bản vá mẫu', it.model) + renderRubric(it) : ''}`;
        } else if (it.type === 'script') {
            const v = a || {};
            body = `<textarea class="vcs-ta vcs-codearea w-full h-80" data-field="code" data-item="${it.id}" spellcheck="false" placeholder="#!/usr/bin/env python3&#10;# Viết script của bạn ở đây (Tab = 4 dấu cách)" ${dis}>${esc(v.code || '')}</textarea>
                <div class="mt-3 rounded-xl border border-slate-700 p-3 bg-slate-950/50">
                    <div class="text-xs font-bold text-slate-200 mb-1">🧪 Kiểm tra report.json (chạy script trên máy rồi dán kết quả)</div>
                    <textarea class="vcs-ta vcs-codearea w-full h-32" data-field="report" data-item="${it.id}" spellcheck="false" placeholder='{"summary": {...}, "flagged_ips": [...], ...}'>${esc(v.report || '')}</textarea>
                    <button class="btn-secondary text-xs py-1 px-2.5 mt-1.5" data-action="check-report" data-item="${it.id}">Đối chiếu với đáp án</button>
                    <div class="vcs-report-out mt-2"></div>
                </div>
                ${state.submitted ? modelBox('📘 Lời giải tham khảo & kết quả kỳ vọng', it.model, false) + renderRubric(it) : ''}`;
        }
        return `<div class="rounded-2xl border border-slate-800 bg-slate-900/40 p-3.5 sm:p-4" id="vcs-item-${it.id}">
            ${itemHead(it)}<div class="text-sm text-slate-200 leading-relaxed mb-3">${md(it.q)}</div>${body}</div>`;
    }

    // ---------------------------------------------------------------- timer
    function tick() {
        if (!state || !root) return;
        const clock = document.getElementById('vcs-clock');
        if (!clock) return;
        if (state.submitted) {
            clock.textContent = fmtClock(usedSec());
            clock.className = clock.className.replace(/text-\S+/g, '') + ' text-emerald-300';
            return;
        }
        if (state.mode === 'timed') {
            const left = remaining();
            clock.textContent = fmtClock(left);
            clock.classList.toggle('text-rose-400', left <= 600);
            clock.classList.toggle('animate-pulse', left <= 300);
            clock.classList.toggle('text-slate-100', left > 600);
            const now = document.getElementById('vcs-now');
            if (now) now.style.left = `${Math.min(100, ((Date.now() - state.startedAt) / 1000 / state.durationSec) * 100)}%`;
            if (left <= 0) {
                toast(`⏰ Hết ${exam.durationMin} phút – bài đã được tự động nộp.`, 'warn');
                submit(true);
            }
        } else {
            clock.textContent = fmtClock((Date.now() - state.startedAt) / 1000);
        }
    }

    function startTimer() { stopTimer(); if (!state.submitted) timerId = setInterval(tick, 1000); }
    function stopTimer() { if (timerId) clearInterval(timerId); timerId = null; }

    function submit(force) {
        if (!force) {
            const unanswered = allItems(exam).filter(gradable).filter((it) => !isAnswered(it)).length;
            if (!confirm(`Nộp bài?${unanswered ? `\nCòn ${unanswered} câu chưa trả lời.` : ''}\nSau khi nộp bạn sẽ xem đáp án và tự chấm phần tự luận.`)) return;
        }
        state.submitted = true;
        state.submittedAt = state.mode === 'timed' ? Math.min(Date.now(), state.startedAt + state.durationSec * 1000) : Date.now();
        saveState(true);
        stopTimer();
        renderExam();
        window.scrollTo({ top: 0, behavior: 'smooth' });
    }

    function saveHistory() {
        const sum = scoreSummary();
        const hist = readJSON(LS_HIST, []);
        const entry = {
            attemptId: state.attemptId, examId: exam.id, short: exam.short, mode: state.mode, submittedAt: state.submittedAt,
            usedSec: usedSec(), score: sum.total, parts: sum.parts.map((p) => ({ id: p.id, score: p.score, max: p.max })),
        };
        const i = hist.findIndex((h) => h.attemptId === state.attemptId);
        if (i >= 0) hist[i] = entry; else hist.push(entry);
        writeJSON(LS_HIST, hist.slice(-100));
        state.savedToHistory = true;
        saveState(true);
        toast(`Đã lưu: ${fmtPts(sum.total)}/100 điểm`, 'ok');
        renderExam();
    }

    // ---------------------------------------------------------------- events
    function onClick(e) {
        const t = e.target.closest('[data-action]');
        if (!t || !root.contains(t)) return;
        const act = t.dataset.action;
        const id = t.dataset.item;
        switch (act) {
            case 'start': return startExam(t.dataset.exam, t.dataset.mode);
            case 'resume': return resumeExam(t.dataset.exam);
            case 'home': saveState(true); return renderHome();
            case 'clear-history':
                if (confirm('Xóa toàn bộ lịch sử thi thử VCS?')) { writeJSON(LS_HIST, []); renderHome(); }
                return;
            case 'part':
                state.part = t.dataset.part; saveState(); renderExam(); window.scrollTo({ top: 0 }); return;
            case 'sec-toggle': {
                const el = t.closest('.vcs-sec');
                if (el) setSec(el.dataset.sec, !el.classList.contains('collapsed'));
                return;
            }
            case 'vcs-path-mode': {
                const mode = t.dataset.mode;
                const tw = document.getElementById('vcs-path-theory-wrap');
                const lv = document.getElementById('vcs-wbs-labs-view');
                if (tw) tw.classList.toggle('hidden', mode !== 'theory');
                if (lv) lv.classList.toggle('hidden', mode !== 'labs');
                root.querySelectorAll('[data-action="vcs-path-mode"]').forEach((b) => {
                    const active = b.dataset.mode === mode;
                    b.classList.toggle('btn-primary', active);
                    b.classList.toggle('btn-secondary', !active);
                });
                if (mode === 'labs' && lv && window.CTFLabs && window.CTFLabs.mountVcsLabs) {
                    window.CTFLabs.mountVcsLabs(lv);
                }
                return;
            }
            case 'sec-all': return setSec('*', t.dataset.open !== '1');
            case 'sec-goto': {
                setSec(t.dataset.sec, false);
                const el = document.getElementById('vcs-sec-' + t.dataset.sec);
                if (el) el.scrollIntoView({ behavior: 'smooth', block: 'start' });
                return;
            }
            case 'goto': {
                const box = document.getElementById('vcs-item-' + t.dataset.item);
                if (box) box.scrollIntoView({ behavior: 'smooth', block: 'start' });
                return;
            }
            case 'submit': return submit(false);
            case 'restart':
                if (confirm('Bắt đầu lượt làm mới cho đề này? (Kết quả hiện tại sẽ mất nếu chưa lưu)')) { state = newState(exam, state.mode); saveState(true); renderExam(); }
                return;
            case 'save-history': return saveHistory();
            case 'toggle-notes':
                state.notesOpen = !state.notesOpen; document.getElementById('vcs-notes').classList.toggle('hidden', !state.notesOpen); saveState(); return;
            case 'download': return download(exam.artifacts[t.dataset.art]);
            case 'toggle-viewer': {
                const box = t.closest('.vcs-artifact');
                const v = box.querySelector('.vcs-viewer');
                v.classList.toggle('hidden');
                if (!v.classList.contains('hidden') && !v.dataset.ready) { v.dataset.ready = '1'; refreshViewer(box); }
                return;
            }
            case 'term-next': termNext(t.closest('.vt-term')); break;
            case 'term-all': termAll(t.closest('.vt-term'), true); break;
            case 'term-reset': termAll(t.closest('.vt-term'), false); break;
            case 'template': {
                const ta = root.querySelector(`textarea[data-item="${id}"][data-field="answer"]`);
                const it = allItems(exam).find((x) => x.id === id);
                ta.value = (ta.value ? ta.value + '\n\n' : '') + it.template;
                state.answers[id] = ta.value; saveState(); ta.focus();
                return;
            }
            case 'line': {
                if (state.submitted) return;
                const n = Number(t.dataset.line);
                const v = state.answers[id] || (state.answers[id] = {});
                v.lines = v.lines || [];
                v.lines = v.lines.includes(n) ? v.lines.filter((x) => x !== n) : v.lines.concat(n).sort((x, y) => x - y);
                t.classList.toggle('vcs-sel');
                saveState();
                return;
            }
            case 'check-report': {
                const it = allItems(exam).find((x) => x.id === id);
                const ta = root.querySelector(`textarea[data-item="${id}"][data-field="report"]`);
                t.parentElement.querySelector('.vcs-report-out').innerHTML = ta.value.trim() ? checkReport(it, ta.value) : '<div class="text-xs text-slate-400">Dán nội dung report.json trước.</div>';
                return;
            }
            default:
        }
    }

    function onChange(e) {
        const t = e.target;
        if (t.dataset.action === 'mcq' && !state.submitted) {
            state.answers[t.dataset.item] = Number(t.dataset.opt);
            saveState();
            const box = document.getElementById('vcs-item-' + t.dataset.item);
            const it = allItems(exam).find((x) => x.id === t.dataset.item);
            if (box) box.outerHTML = renderItem(it);
            const qn = root.querySelector(`.vcs-qn[data-item="${t.dataset.item}"]`);
            const pi = exam.parts.findIndex((p) => p.items.includes(it));
            const tab = root.querySelectorAll('.vcs-ptab')[pi];
            if (tab) {
                const its = exam.parts[pi].items.filter(gradable), dn = its.filter(isAnswered).length;
                tab.querySelector('.vcs-ptab-s').textContent = dn + '/' + its.length;
                tab.querySelector('.vcs-ptab-bar i').style.width = (dn / its.length) * 100 + '%';
            }
            if (qn) qn.className = 'vcs-qn ' + (state.mode === 'free' ? (state.answers[it.id] === it.answer ? 'ok' : 'bad') : 'ans');
        } else if (t.dataset.action === 'tick') {
            const s = state.self[t.dataset.item] || (state.self[t.dataset.item] = {});
            s[t.dataset.idx] = t.checked;
            saveState(true);
            renderExamKeepScroll();
        }
    }

    function renderExamKeepScroll() {
        const y = window.scrollY;
        const open = [...root.querySelectorAll('details')].map((d) => d.open);
        renderExam();
        root.querySelectorAll('details').forEach((d, i) => { if (open[i] !== undefined) d.open = open[i]; });
        window.scrollTo({ top: y });
    }

    function onInput(e) {
        const t = e.target;
        if (t.classList.contains('vcs-filter')) return refreshViewer(t.closest('.vcs-artifact'));
        if (!state || !t.dataset.field) return;
        const f = t.dataset.field;
        if (f === 'notes') { state.notes = t.value; return saveState(); }
        const id = t.dataset.item;
        if (f === 'answer') state.answers[id] = t.value;
        else {
            const v = state.answers[id] && typeof state.answers[id] === 'object' ? state.answers[id] : (state.answers[id] = {});
            v[f] = t.value;
        }
        saveState();
    }

    function onKeyDown(e) {
        const t = e.target;
        if (e.key === 'Tab' && !e.shiftKey && t.classList && t.classList.contains('vcs-codearea') && !t.disabled) {
            e.preventDefault();
            const s = t.selectionStart;
            t.setRangeText('    ', s, t.selectionEnd, 'end');
            t.dispatchEvent(new Event('input', { bubbles: true }));
        }
    }

    // ---------------------------------------------------------------- boot
    function init() {
        if (root) return;
        root = document.getElementById('vcs-root');
        if (!root) return;
        root.addEventListener('click', onClick);
        root.addEventListener('change', onChange);
        root.addEventListener('input', (e) => (e.target.classList.contains('vcs-invert') ? refreshViewer(e.target.closest('.vcs-artifact')) : onInput(e)));
        root.addEventListener('keydown', onKeyDown);
        if (window.VcsIcons) window.VcsIcons.observe(document.getElementById('section-vcs') || root);
        loadData(renderHome);
    }

    document.addEventListener('DOMContentLoaded', () => {
        const tab = document.querySelector('.nav-tab[data-target="tab-vcs"]');
        if (tab) tab.addEventListener('click', init);
        const sec = document.getElementById('section-vcs');
        if (sec && !sec.classList.contains('hidden')) init();
    });

    function viewerHtml(key, art) {
        TEXTS[key] = art;
        const n = art.text.split('\n').length - 1;
        return `<div class="vcs-artifact rounded-xl border border-slate-700/70 bg-slate-950/60 my-2" data-tk="${esc(key)}">
            <div class="flex flex-wrap items-center gap-2 px-3 py-2"><span class="text-lg">📄</span>
                <div class="flex-1 min-w-[180px]"><div class="text-sm font-semibold text-slate-100">${esc(art.title)}</div>
                <div class="text-[11px] text-slate-400 font-mono">${esc(art.filename)} · ${n} dòng</div></div>
                <button class="btn-secondary text-xs py-1 px-2.5" data-action="toggle-viewer">🔎 Xem & lọc regex</button>
                <button class="btn-secondary text-xs py-1 px-2.5" data-action="p-download" data-tk="${esc(key)}">⬇️ Tải</button></div>
            <div class="vcs-viewer hidden border-t border-slate-800 p-2">
                <div class="flex flex-wrap gap-2 items-center mb-2">
                    <input type="text" class="vcs-filter flex-1 min-w-[200px] bg-slate-900 border border-slate-700 rounded-lg px-2 py-1 text-xs font-mono text-slate-100" placeholder="Regex, vd: \\[SYN, ACK\\]|RST">
                    <label class="text-[11px] text-slate-400 flex items-center gap-1"><input type="checkbox" class="vcs-invert"> loại trừ (grep -v)</label>
                    <span class="vcs-count text-[11px] text-cyan-300 font-mono"></span></div>
                <pre class="vcs-pre vcs-log max-h-[420px] overflow-auto text-[11px] leading-[1.45]"></pre></div></div>`;
    }

    // rời màn hình đề (lưu bài, dừng đồng hồ) – dùng bởi bộ luyện tập
    function leave() { saveState(true); stopTimer(); exam = null; state = null; }

    window.vcsExam = {
        init, _md: md, _checkInput: checkInput, md, esc, toast, viewerHtml, leave, download,
        home: () => { leave(); renderHome(); }, checkInput, root: () => root,
    };
})();
