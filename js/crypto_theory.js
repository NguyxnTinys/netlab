/* NETLAB · Lý thuyết Mật mã (Toán → Mã hoá) — trình đọc tài liệu học thuật.
 * Nội dung ở window.CRYPTO_THEORY (js/crypto_theory_data.js).
 * Hỗ trợ: markdown gọn + công thức KaTeX ($…$, $$…$$), hộp học thuật
 * (::def/::thm/::proof/::ex/::note/::algo), sơ đồ ```svg, bảng, link nguồn.
 */
(function () {
  'use strict';
  var LS = 'netlab_crypto_pos_v1';
  var LSP = 'netlab_crypto_seen_v1';

  // ---------- tiện ích ----------
  function esc(s) {
    return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;')
      .replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  }
  function katex(expr, display) {
    if (window.katex) {
      try { return window.katex.renderToString(expr, { throwOnError: false, displayMode: !!display }); }
      catch (e) { /* fallback */ }
    }
    return '<code>' + esc(expr) + '</code>';
  }

  // ---------- inline ----------
  function inlineMd(t) {
    var store = [];
    var s = String(t);
    // 1) bảo vệ math $...$ và code `...` trước khi esc
    s = s.replace(/\$([^$\n]+)\$/g, function (_, e) { store.push(katex(e, false)); return '\u0000' + (store.length - 1) + '\u0000'; });
    s = s.replace(/`([^`]+)`/g, function (_, c) { store.push('<code class="ct-code">' + esc(c) + '</code>'); return '\u0000' + (store.length - 1) + '\u0000'; });
    s = esc(s);
    // 2) ảnh ![alt](url) rồi link [text](url)
    s = s.replace(/!\[([^\]]*)\]\((https?:\/\/[^\s)]+)\)/g, '<img src="$2" alt="$1" loading="lazy" class="ct-img">');
    s = s.replace(/\[([^\]]+)\]\((https?:\/\/[^\s)]+)\)/g, '<a href="$2" target="_blank" rel="noopener noreferrer" class="ct-link">$1 ↗</a>');
    // 3) đậm/nghiêng
    s = s.replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>');
    s = s.replace(/(^|[\s(])\*([^*\s][^*]*?)\*(?=[\s.,;:)!?]|$)/g, '$1<em>$2</em>');
    // 4) khôi phục placeholder
    s = s.replace(/\u0000(\d+)\u0000/g, function (_, n) { return store[+n]; });
    return s;
  }

  var CALLOUT = {
    def: ['📘', 'Định nghĩa', 'ct-def'], thm: ['📐', 'Định lý', 'ct-thm'],
    lemma: ['📐', 'Bổ đề', 'ct-thm'], proof: ['✍️', 'Chứng minh', 'ct-proof'],
    ex: ['🧮', 'Ví dụ', 'ct-ex'], note: ['💡', 'Lưu ý', 'ct-note'],
    algo: ['⚙️', 'Thuật toán', 'ct-algo'], warn: ['⚠️', 'Cảnh báo', 'ct-warn']
  };

  // ---------- block ----------
  function render(src) {
    var lines = String(src || '').replace(/\r/g, '').split('\n');
    var out = [];
    var i = 0;
    function listBlock(ordered) {
      var items = [];
      var re = ordered ? /^\s*\d+\.\s/ : /^\s*[-*]\s/;
      while (i < lines.length && re.test(lines[i])) {
        var t = lines[i].replace(/^\s*(\d+\.|[-*])\s/, '');
        var sub = [];
        while (i + 1 < lines.length && /^\s{2,}[-*]\s/.test(lines[i + 1])) { sub.push(lines[++i].replace(/^\s*[-*]\s/, '')); }
        items.push('<li>' + inlineMd(t) + (sub.length ? '<ul class="ct-ul">' + sub.map(function (u) { return '<li>' + inlineMd(u) + '</li>'; }).join('') + '</ul>' : '') + '</li>');
        i++;
      }
      var tag = ordered ? 'ol' : 'ul';
      out.push('<' + tag + ' class="' + (ordered ? 'ct-ol' : 'ct-ul') + '">' + items.join('') + '</' + tag + '>');
    }
    while (i < lines.length) {
      var line = lines[i];
      // fenced ```lang
      if (/^```/.test(line)) {
        var lang = line.slice(3).trim();
        var buf = [];
        i++;
        while (i < lines.length && !/^```/.test(lines[i])) { buf.push(lines[i]); i++; }
        i++;
        if (lang === 'svg') out.push('<figure class="ct-fig">' + buf.join('\n') + '</figure>');
        else out.push('<pre class="ct-pre"><code>' + esc(buf.join('\n')) + '</code></pre>');
        continue;
      }
      // callout ::type Tiêu đề  …  ::
      var cm = line.match(/^::(\w+)\s*(.*)$/);
      if (cm && CALLOUT[cm[1]]) {
        var meta = CALLOUT[cm[1]];
        var title = cm[2].trim();
        var inner = [];
        i++;
        while (i < lines.length && !/^::$/.test(lines[i])) { inner.push(lines[i]); i++; }
        i++;
        out.push('<div class="ct-callout ' + meta[2] + '"><div class="ct-callout-h">' + meta[0] + ' <b>' + meta[1] + (title ? ' — ' + inlineMd(title) : '') + '</b></div><div class="ct-callout-b">' + render(inner.join('\n')) + '</div></div>');
        continue;
      }
      // display math $$ … $$
      if (/^\$\$/.test(line)) {
        var m1 = line.replace(/^\$\$/, '');
        var mbuf = [];
        if (/\$\$\s*$/.test(m1) && m1.replace(/\$\$\s*$/, '').trim()) { out.push('<div class="ct-math">' + katex(m1.replace(/\$\$\s*$/, '').trim(), true) + '</div>'); i++; continue; }
        if (m1.trim()) mbuf.push(m1);
        i++;
        while (i < lines.length && !/\$\$/.test(lines[i])) { mbuf.push(lines[i]); i++; }
        if (i < lines.length) { mbuf.push(lines[i].replace(/\$\$.*$/, '')); i++; }
        out.push('<div class="ct-math">' + katex(mbuf.join(' ').trim(), true) + '</div>');
        continue;
      }
      // headings
      var h = line.match(/^(#{1,4})\s+(.*)$/);
      if (h) { var lv = h[1].length + 2; out.push('<h' + lv + ' class="ct-h ct-h' + h[1].length + '">' + inlineMd(h[2]) + '</h' + lv + '>'); i++; continue; }
      // table
      if (/^\|/.test(line)) {
        var rows = [];
        while (i < lines.length && /^\|/.test(lines[i])) { rows.push(lines[i]); i++; }
        var body = rows.filter(function (r) { return !/^\|[\s:|-]+\|?$/.test(r.replace(/\s/g, '')) || /[a-z0-9À-ỹ]/i.test(r.replace(/[|:\s-]/g, '')); });
        out.push('<div class="ct-tablewrap"><table class="ct-table">' + body.map(function (r, ri) {
          var cells = r.trim().replace(/^\|/, '').replace(/\|$/, '').split('|');
          return '<tr>' + cells.map(function (c) { return (ri === 0 ? '<th>' + inlineMd(c.trim()) + '</th>' : '<td>' + inlineMd(c.trim()) + '</td>'); }).join('') + '</tr>';
        }).join('') + '</table></div>');
        continue;
      }
      // blockquote
      if (/^>\s?/.test(line)) {
        var q = [];
        while (i < lines.length && /^>\s?/.test(lines[i])) { q.push(lines[i].replace(/^>\s?/, '')); i++; }
        out.push('<blockquote class="ct-quote">' + q.map(inlineMd).join('<br>') + '</blockquote>');
        continue;
      }
      // list
      if (/^\s*\d+\.\s/.test(line)) { listBlock(true); continue; }
      if (/^\s*[-*]\s/.test(line)) { listBlock(false); continue; }
      // blank
      if (!line.trim()) { i++; continue; }
      // paragraph
      var p = [];
      while (i < lines.length && lines[i].trim() && !/^(```|::\w|\$\$|#{1,4}\s|\||>\s?|\s*[-*]\s|\s*\d+\.\s)/.test(lines[i])) { p.push(lines[i]); i++; }
      out.push('<p class="ct-p">' + p.map(inlineMd).join(' ') + '</p>');
    }
    return out.join('\n');
  }

  // ---------- trạng thái + điều hướng ----------
  var D = function () { return window.CRYPTO_THEORY || { chapters: [], sources: [] }; };
  function flat() { var a = []; D().chapters.forEach(function (c) { (c.sections || []).forEach(function (s) { a.push({ c: c, s: s }); }); }); return a; }
  function seen() { try { return JSON.parse(localStorage.getItem(LSP) || '{}'); } catch (e) { return {}; } }
  function markSeen(id) { var o = seen(); o[id] = 1; try { localStorage.setItem(LSP, JSON.stringify(o)); } catch (e) {} }
  function curId() { return localStorage.getItem(LS) || (flat()[0] && flat()[0].s.id); }
  function setCur(id) { try { localStorage.setItem(LS, id); } catch (e) {} }

  var mounted = false;
  function mount() {
    var root = document.getElementById('crypto-root');
    if (!root) return;
    root.innerHTML =
      '<div class="ct-wrap">' +
      '<aside class="ct-side" id="ct-side"></aside>' +
      '<div class="ct-main">' +
      '<div class="ct-toolbar"><input id="ct-search" class="ct-search" placeholder="🔎 Tìm trong mục lục…"><button class="ct-side-toggle" id="ct-side-toggle">☰ Mục lục</button></div>' +
      '<article id="ct-article" class="ct-article"></article>' +
      '<div class="ct-nav" id="ct-nav"></div>' +
      '<div class="ct-sources" id="ct-sources"></div>' +
      '</div></div>';
    root.querySelector('#ct-side-toggle').addEventListener('click', function () { root.querySelector('#ct-side').classList.toggle('open'); });
    root.querySelector('#ct-search').addEventListener('input', function (e) { buildSide(e.target.value.trim().toLowerCase()); });
    root.addEventListener('click', function (e) {
      var a = e.target.closest('[data-sec]'); if (a) { e.preventDefault(); go(a.dataset.sec); root.querySelector('#ct-side').classList.remove('open'); }
    });
    mounted = true;
  }

  function buildSide(filter) {
    var side = document.getElementById('ct-side'); if (!side) return;
    var sn = seen();
    var html = '<div class="ct-side-title">🔐 Lý thuyết Mật mã</div><div class="ct-side-sub">Toán → Mã hoá · học thuật</div>';
    D().chapters.forEach(function (c, ci) {
      var secs = (c.sections || []).filter(function (s) { return !filter || (c.title + ' ' + s.title).toLowerCase().indexOf(filter) >= 0; });
      if (!secs.length) return;
      html += '<div class="ct-chap"><div class="ct-chap-h">' + (c.icon || '') + ' <b>Chương ' + (ci + 1) + '.</b> ' + esc(c.title) + '</div>';
      html += secs.map(function (s) {
        return '<a href="#" data-sec="' + s.id + '" class="ct-sec-link ' + (s.id === curId() ? 'active' : '') + '">' + (sn[s.id] ? '✓ ' : '') + esc(s.title) + '</a>';
      }).join('');
      html += '</div>';
    });
    var done = Object.keys(sn).length, tot = flat().length;
    html += '<div class="ct-progress">Đã đọc ' + done + '/' + tot + ' mục</div>';
    side.innerHTML = html;
  }

  function go(id) {
    var list = flat();
    var idx = list.findIndex(function (x) { return x.s.id === id; });
    if (idx < 0) idx = 0;
    var it = list[idx];
    setCur(it.s.id); markSeen(it.s.id);
    var art = document.getElementById('ct-article');
    var ci = D().chapters.indexOf(it.c);
    art.innerHTML = '<div class="ct-crumb">' + (it.c.icon || '') + ' Chương ' + (ci + 1) + ' · ' + esc(it.c.title) + '</div>' +
      '<h2 class="ct-title">' + esc(it.s.title) + '</h2>' + render(it.s.md || '');
    // điều hướng trước/sau
    var nav = document.getElementById('ct-nav');
    var prev = list[idx - 1], next = list[idx + 1];
    nav.innerHTML =
      (prev ? '<a href="#" data-sec="' + prev.s.id + '" class="ct-navbtn">← ' + esc(prev.s.title) + '</a>' : '<span></span>') +
      (next ? '<a href="#" data-sec="' + next.s.id + '" class="ct-navbtn ct-next">' + esc(next.s.title) + ' →</a>' : '<span></span>');
    buildSide(document.getElementById('ct-search') ? document.getElementById('ct-search').value.trim().toLowerCase() : '');
    var sources = document.getElementById('ct-sources');
    if (D().sources && D().sources.length) {
      sources.innerHTML = '<div class="ct-src-h">📚 Nguồn tham khảo chính thống</div><ul class="ct-ul">' +
        D().sources.map(function (s) { return '<li>' + inlineMd('[' + s.label + '](' + s.url + ')') + (s.note ? ' — ' + esc(s.note) : '') + '</li>'; }).join('') + '</ul>';
    }
    art.scrollIntoView({ behavior: 'smooth', block: 'start' });
  }

  function doRender() {
    if (!window.CRYPTO_THEORY) return;
    if (!mounted) mount();
    buildSide('');
    go(curId());
  }

  window.CryptoTheory = { render: doRender };
})();
