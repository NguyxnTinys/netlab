/* Bộ icon nét (SVG 24×24, stroke = currentColor) thay cho emoji màu trong module Thi VCS.
 * VcsIcons.svg(name) → chuỗi <svg>; VcsIcons.observe(el) tự đổi emoji trong text-node (kể cả nội dung đề). */
(function () {
    'use strict';
    const P = {
        check: '<circle cx="12" cy="12" r="9"/><path d="M8 12.5l2.8 2.8L16.5 9"/>',
        x: '<circle cx="12" cy="12" r="9"/><path d="M9 9l6 6M15 9l-6 6"/>',
        book: '<path d="M3 5h6a3 3 0 013 3v12a2 2 0 00-2-2H3zM21 5h-6a3 3 0 00-3 3v12a2 2 0 012-2h7z"/>',
        bulb: '<path d="M9 18h6M10 21h4M12 3a6 6 0 00-4 10.5c.7.7 1 1.5 1 2.5h6c0-1 .3-1.8 1-2.5A6 6 0 0012 3z"/>',
        clock: '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
        shield: '<path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z"/>',
        search: '<circle cx="11" cy="11" r="7"/><path d="M20 20l-4-4"/>',
        eye: '<path d="M2 12s4-7 10-7 10 7 10 7-4 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/>',
        refresh: '<path d="M20 12a8 8 0 11-2.3-5.7M20 4v5h-5"/>',
        file: '<path d="M14 3H6a1 1 0 00-1 1v16a1 1 0 001 1h12a1 1 0 001-1V8zM14 3v5h5M9 13h6M9 17h6"/>',
        pen: '<path d="M4 20h4L19 9l-4-4L4 16zM14 6l4 4"/>',
        image: '<rect x="3" y="4" width="18" height="16" rx="2"/><circle cx="9" cy="10" r="2"/><path d="M21 17l-5-5-9 8"/>',
        monitor: '<rect x="3" y="4" width="18" height="12" rx="1.5"/><path d="M8 20h8M12 16v4"/>',
        arrow: '<path d="M5 12h14M13 6l6 6-6 6"/>',
        up: '<path d="M12 19V5M6 11l6-6 6 6"/>',
        down: '<path d="M12 3v12M7 10l5 5 5-5M4 20h16"/>',
        play: '<path d="M8 5l11 7-11 7z"/>',
        ffwd: '<path d="M4 6l8 6-8 6zM12 6l8 6-8 6z"/>',
        pause: '<path d="M8 5v14M16 5v14"/>',
        box: '<path d="M3 7l9-4 9 4v10l-9 4-9-4zM3 7l9 4 9-4M12 11v10"/>',
        chart: '<path d="M3 21h18M7 17v-6M12 17V7M17 17v-3"/>',
        trend: '<path d="M3 17l6-6 4 4 8-8M15 7h6v6"/>',
        save: '<path d="M5 3h11l3 3v15H5zM8 3v5h7V3M8 21v-7h8v7"/>',
        upload: '<path d="M12 15V3M7 8l5-5 5 5M4 15v5h16v-5"/>',
        target: '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1"/>',
        warn: '<path d="M12 3l10 18H2zM12 10v4M12 17.5v.5"/>',
        flask: '<path d="M9 3h6M10 3v6L4 20h16L14 9V3M7 15h10"/>',
        key: '<circle cx="7.5" cy="15.5" r="4.5"/><path d="M10.7 12.3L20 3M16 7l3 3M14 9l2 2"/>',
        spark: '<path d="M12 3l1.8 5.2L19 10l-5.2 1.8L12 17l-1.8-5.2L5 10l5.2-1.8zM19 17l.7 1.8 1.8.7-1.8.7L19 22l-.7-1.8-1.8-.7 1.8-.7z"/>',
        globe: '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3a14 14 0 010 18M12 3a14 14 0 000 18"/>',
        db: '<ellipse cx="12" cy="5" rx="8" ry="3"/><path d="M4 5v14c0 1.7 3.6 3 8 3s8-1.3 8-3V5M4 12c0 1.7 3.6 3 8 3s8-1.3 8-3"/>',
        wave: '<path d="M2 10c2-2 4-2 6 0s4 2 6 0 4-2 6 0M2 16c2-2 4-2 6 0s4 2 6 0 4-2 6 0"/>',
        sliders: '<path d="M4 21v-7M4 10V3M12 21v-9M12 8V3M20 21v-5M20 12V3M2 14h4M10 8h4M18 16h4"/>',
        user: '<circle cx="12" cy="8" r="4"/><path d="M4 21c0-4 4-6 8-6s8 2 8 6"/>',
        users: '<circle cx="9" cy="8" r="3.5"/><path d="M2 20c0-3.5 3-5.5 7-5.5s7 2 7 5.5M16 4.5a3.5 3.5 0 010 7M18 14.5c2.5.6 4 2.5 4 5.5"/>',
        door: '<path d="M5 21V4a1 1 0 011-1h12a1 1 0 011 1v17M3 21h18M15 12h.01"/>',
        cpu: '<rect x="6" y="6" width="12" height="12" rx="1.5"/><path d="M10 10h4v4h-4zM9 2v4M15 2v4M9 18v4M15 18v4M2 9h4M2 15h4M18 9h4M18 15h4"/>',
        wall: '<rect x="3" y="5" width="18" height="14" rx="1"/><path d="M3 10h18M3 15h18M9 5v5M15 10v5M9 15v4"/>',
        cup: '<path d="M4 8h13v5a5 5 0 01-5 5H9a5 5 0 01-5-5zM17 10h1.5a2 2 0 010 4H17M8 3v2M12 3v2"/>',
        flame: '<path d="M12 3c1 4 5 5 5 10a5 5 0 01-10 0c0-3 2-4 2-6 1 1 2 2 3 2 0-2-1-4 0-6z"/>',
        chat: '<path d="M4 5h16v11H9l-5 4z"/>',
        link: '<path d="M10 14a4 4 0 006 0l3-3a4 4 0 00-6-6l-1 1M14 10a4 4 0 00-6 0l-3 3a4 4 0 006 6l1-1"/>',
        folder: '<path d="M3 6a1 1 0 011-1h5l2 2h9a1 1 0 011 1v10a1 1 0 01-1 1H4a1 1 0 01-1-1z"/>',
        clipboard: '<rect x="6" y="4" width="12" height="17" rx="1.5"/><path d="M9 4V3h6v1M9 10h6M9 14h6"/>',
        terminal: '<rect x="3" y="4" width="18" height="16" rx="1.5"/><path d="M7 9l3 3-3 3M12 15h5"/>',
        pin: '<path d="M12 21s-6-5.5-6-11a6 6 0 0112 0c0 5.5-6 11-6 11z"/><circle cx="12" cy="10" r="2"/>',
        lock: '<rect x="5" y="11" width="14" height="10" rx="1.5"/><path d="M8 11V7a4 4 0 018 0v4"/>',
        bell: '<path d="M6 16V11a6 6 0 0112 0v5l2 2H4zM10 21h4"/>',
        cloud: '<path d="M7 18a4 4 0 01-.5-8A6 6 0 0118 9a4.5 4.5 0 01-.5 9z"/>',
        server: '<rect x="4" y="3" width="16" height="7" rx="1"/><rect x="4" y="14" width="16" height="7" rx="1"/><path d="M8 6.5h.01M8 17.5h.01"/>',
        bug: '<rect x="8" y="7" width="8" height="12" rx="4"/><path d="M12 7V4M8 11H4M8 15H4M16 11h4M16 15h4M9 4l1.5 2M15 4l-1.5 2"/>',
        info: '<circle cx="12" cy="12" r="9"/><path d="M12 11v6M12 7.5v.5"/>',
        shuffle: '<path d="M3 7h4l10 10h4M3 17h4l3-3M14 10l3-3h4M18 4l3 3-3 3M18 14l3 3-3 3"/>',
        gear: '<path d="M12 15a3 3 0 100-6 3 3 0 000 6z"/><path d="M19.4 15a1.7 1.7 0 00.3 1.8l.1.1a2 2 0 11-2.8 2.8l-.1-.1a1.7 1.7 0 00-1.8-.3 1.7 1.7 0 00-1 1.5V21a2 2 0 11-4 0v-.1a1.7 1.7 0 00-1.1-1.5 1.7 1.7 0 00-1.8.3l-.1.1a2 2 0 11-2.8-2.8l.1-.1a1.7 1.7 0 00.3-1.8 1.7 1.7 0 00-1.5-1H3a2 2 0 110-4h.1a1.7 1.7 0 001.5-1.1 1.7 1.7 0 00-.3-1.8l-.1-.1a2 2 0 112.8-2.8l.1.1a1.7 1.7 0 001.8.3H9a1.7 1.7 0 001-1.5V3a2 2 0 114 0v.1a1.7 1.7 0 001 1.5 1.7 1.7 0 001.8-.3l.1-.1a2 2 0 112.8 2.8l-.1.1a1.7 1.7 0 00-.3 1.8V9a1.7 1.7 0 001.5 1H21a2 2 0 110 4h-.1a1.7 1.7 0 00-1.5 1z"/>',
        compass: '<circle cx="12" cy="12" r="9"/><path d="M15.5 8.5l-2 5-5 2 2-5z"/>',
        hash: '<path d="M5 9h15M4 15h15M10 3L8 21M16 3l-2 18"/>',
        route: '<circle cx="6" cy="19" r="2"/><circle cx="18" cy="5" r="2"/><path d="M8 19h7a3.5 3.5 0 000-7H9a3.5 3.5 0 010-7h7"/>',
        receipt: '<path d="M6 3h12v18l-3-2-3 2-3-2-3 2zM9 8h6M9 12h6M9 16h4"/>',
        swords: '<path d="M4 4l9 9M4 4v4M4 4h4M20 4l-9 9M20 4v4M20 4h-4M7 14l3 3M5 19l3-3M17 14l-3 3M19 19l-3-3"/>',
        satellite: '<path d="M5 13a6 6 0 006 6M5 9a10 10 0 0010 10M13 4l3-1 5 5-1 3-3-3-2 2-4-4 2-2z"/>',
        fin: '<path d="M2 18c4 0 7-1 10-4 2-2 3-6 3-10 3 3 5 7 5 11-3 0-6 1-8 3H2z"/>',
        scroll: '<path d="M7 3h11a2 2 0 012 2v2h-4M7 3a2 2 0 00-2 2v12M7 3a2 2 0 012 2v14a2 2 0 01-2 2H5a2 2 0 01-2-2v-2h6M12 8h4M12 12h4"/>',
        wrench: '<path d="M14.5 6.5a4 4 0 005 5L12 19a2.1 2.1 0 01-3-3l7.5-7.5a4 4 0 01-2-2zM14.5 6.5L17 4"/>',
        scale: '<path d="M12 3v18M7 21h10M5 7h14M5 7l-3 7a3 3 0 006 0zM19 7l-3 7a3 3 0 006 0z"/>',
        castle: '<path d="M4 21V9h3V6h3v3h4V6h3v3h3v12zM10 21v-5h4v5M4 9V5h2v2M18 9V5h2v2"/>',
        code: '<path d="M8 7l-5 5 5 5M16 7l5 5-5 5M14 4l-4 16"/>',
        grid: '<rect x="3" y="3" width="7" height="9" rx="1.5"/><rect x="14" y="3" width="7" height="5" rx="1.5"/><rect x="14" y="12" width="7" height="9" rx="1.5"/><rect x="3" y="16" width="7" height="5" rx="1.5"/>',
        gamepad: '<path d="M7 7h10a5 5 0 015 5v1a4 4 0 01-7 2.6L14 15h-4l-1 .6A4 4 0 012 13v-1a5 5 0 015-5zM7 10v4M5 12h4M15.5 11h.01M18 13h.01"/>',
        flag: '<path d="M5 21V4M5 4h11l-2 4 2 4H5"/>',
        zap: '<path d="M13 2L4 14h7l-1 8 9-12h-7z"/>',
        layers: '<path d="M12 3l9 5-9 5-9-5zM3 13l9 5 9-5M3 17.5l9 5 9-5"/>',
        volume: '<path d="M4 9h4l5-4v14l-5-4H4zM16.5 8.5a5 5 0 010 7M19 6a8.5 8.5 0 010 12"/>',
        mute: '<path d="M4 9h4l5-4v14l-5-4H4zM17 9l5 5M22 9l-5 5"/>',
        crown: '<path d="M3 8l4.5 4L12 5l4.5 7L21 8l-2 11H5zM5 19h14"/>',
        ruler: '<path d="M3 17L17 3l4 4L7 21zM7 13l2 2M10 10l2 2M13 7l2 2"/>',
        cap: '<path d="M2 9l10-5 10 5-10 5zM6 11v5c3 2.5 9 2.5 12 0v-5M22 9v6"/>',
    };
    // emoji → [icon, sắc thái màu]
    const MAP = {
        '✅': ['check', 'ok'], '✔': ['check', 'ok'], '☑': ['check', 'ok'], '✓': ['check', 'ok'],
        '❌': ['x', 'bad'], '✘': ['x', 'bad'], '✕': ['x', ''], '✖': ['x', 'bad'], '⛔': ['x', 'bad'], '🚫': ['x', 'bad'],
        '📖': ['book', 'info'], '📘': ['book', 'info'], '📚': ['book', 'info'], '📗': ['book', 'info'],
        '💡': ['bulb', 'warn'], '🔑': ['key', 'warn'], '⚠': ['warn', 'warn'], '🚨': ['bell', 'bad'], '🔔': ['bell', 'warn'],
        '⏱': ['clock', ''], '⏰': ['clock', 'warn'], '⏳': ['clock', ''], '⌛': ['clock', ''], '🍅': ['clock', 'bad'],
        '🛡': ['shield', 'info'], '🔒': ['lock', ''], '🔐': ['lock', ''], '🔓': ['lock', ''],
        '🔎': ['search', ''], '🔍': ['search', ''], '👀': ['eye', ''], '👁': ['eye', ''], '🔮': ['eye', ''],
        '🔁': ['refresh', ''], '🔄': ['refresh', ''], '📄': ['file', ''], '📝': ['pen', ''], '✍': ['pen', ''],
        '🖼': ['image', ''], '🖥': ['monitor', ''], '💻': ['terminal', ''], '⌨': ['terminal', ''],
        '👉': ['arrow', 'warn'], '➜': ['arrow', ''], '👆': ['up', ''], '⬇': ['down', ''],
        '▶': ['play', ''], '⏩': ['ffwd', ''], '⏸': ['pause', ''], '📦': ['box', ''], '🧩': ['box', ''],
        '📊': ['chart', ''], '📈': ['trend', ''], '💾': ['save', ''], '📤': ['upload', ''],
        '🎯': ['target', 'info'], '🧪': ['flask', ''], '🆕': ['spark', 'warn'], '✨': ['spark', 'warn'], '🎉': ['spark', 'ok'],
        '🌐': ['globe', ''], '🗄': ['db', ''], '🌊': ['wave', ''], '🧽': ['spark', ''], '🎛': ['sliders', ''],
        '🧑': ['user', ''], '👤': ['user', ''], '👥': ['users', ''], '🚪': ['door', ''], '🧠': ['cpu', ''], '🤖': ['cpu', ''],
        '🧱': ['wall', ''], '☕': ['cup', ''], '🔥': ['flame', 'bad'], '💬': ['chat', ''], '🔗': ['link', ''],
        '🗂': ['folder', ''], '📂': ['folder', ''], '📁': ['folder', ''], '📋': ['clipboard', ''], '📌': ['pin', 'bad'],
        '☁': ['cloud', ''], '🗃': ['server', ''], '🐛': ['bug', 'bad'], 'ℹ': ['info', 'info'],
        '🔀': ['shuffle', ''], '⚙': ['gear', ''], '🧭': ['compass', 'info'], '🔢': ['hash', ''], '🛣': ['route', ''],
        '🧾': ['receipt', ''], '⚔': ['swords', ''], '🛰': ['satellite', ''], '🦈': ['fin', 'info'], '📜': ['scroll', ''],
        '🛠': ['wrench', ''], '⚖': ['scale', ''], '🏰': ['castle', ''], '🐍': ['code', ''],
        '🔊': ['volume', ''], '🔇': ['mute', ''], '📐': ['ruler', ''], '⚡': ['zap', ''], '👑': ['crown', 'warn'], '🎓': ['cap', ''],
        '🎮': ['gamepad', ''], '🚩': ['flag', ''],
    };
    const keys = Object.keys(MAP).sort((a, b) => b.length - a.length).map((k) => k.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'));
    const RE = new RegExp(`(${keys.join('|')})\\uFE0F?`, 'gu');
    const svg = (name, tone = '') => `<svg class="vi${tone ? ' vi-' + tone : ''}" viewBox="0 0 24 24" aria-hidden="true">${P[name] || P.info}</svg>`;
    const SKIP = new Set(['TEXTAREA', 'INPUT', 'SCRIPT', 'STYLE', 'OPTION', 'SELECT', 'svg', 'SVG']);

    function iconize(el) {
        if (!el) return;
        if (el.nodeType === 3) { if (el.parentNode) iconize(el.parentNode); return; }
        const walker = document.createTreeWalker(el, NodeFilter.SHOW_TEXT, {
            acceptNode(n) {
                for (let p = n.parentNode; p && p !== el.parentNode; p = p.parentNode) if (SKIP.has(p.nodeName)) return NodeFilter.FILTER_REJECT;
                RE.lastIndex = 0;
                return RE.test(n.nodeValue) ? NodeFilter.FILTER_ACCEPT : NodeFilter.FILTER_SKIP;
            },
        });
        const nodes = [];
        while (walker.nextNode()) nodes.push(walker.currentNode);
        nodes.forEach((n) => {
            const span = document.createElement('span');
            span.innerHTML = n.nodeValue.replace(/[&<>]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c]))
                .replace(RE, (m, k) => svg(MAP[k][0], MAP[k][1]));
            n.replaceWith(...span.childNodes);
        });
    }

    // <i data-ic="name"> → SVG
    function hydrate(el) {
        if (!el || !el.querySelectorAll) return;
        const list = el.matches && el.matches('i[data-ic]') ? [el] : [...el.querySelectorAll('i[data-ic]')];
        list.forEach((i) => { if (!i.firstChild) i.outerHTML = svg(i.dataset.ic); });
    }

    function observe(el) {
        if (!el || el.__viObs) return;
        hydrate(el); iconize(el);
        const obs = new MutationObserver((muts) => {
            muts.forEach((m) => {
                if (m.type === 'characterData') iconize(m.target);
                else m.addedNodes.forEach((n) => { if (n.nodeType === 1) hydrate(n); if (n.nodeType === 1 || n.nodeType === 3) iconize(n); });
            });
        });
        obs.observe(el, { childList: true, subtree: true, characterData: true });
        el.__viObs = obs;
    }

    window.VcsIcons = { svg, iconize, observe, hydrate };
    const boot = () => { const h = document.querySelector('header.navbar'); if (h) observe(h); };
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot); else boot();
})();
