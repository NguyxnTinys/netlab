/* NETLAB – Dashboard: streak, heatmap hoạt động, thống kê & bảng tiến độ tự cập nhật.
 * Đọc tiến độ thật từ localStorage của từng phần; không bịa số.
 */
(function () {
  'use strict';

  var ACT_KEY = 'netlab_activity_v2';        // { 'YYYY-MM-DD': số-phút-hoạt-động } (v2: có điều tiết)
  var LAST_KEY = 'netlab_activity_last';     // mốc thời gian ping gần nhất (điều tiết 1 lần/phút)
  var LABS_KEY = 'netlab_labs_solved';       // bộ nhớ đệm số lab Docker đã giải
  var AGENT_URLS = ['http://127.0.0.1:7070', 'http://127.0.0.1:7000'];
  var THROTTLE = 60 * 1000;                  // tối đa +1 mỗi 60 giây
  var DAY_CAP = 300;                         // chặn số ngày phình bất thường

  function todayKey(d) { d = d || new Date(); return d.getFullYear() + '-' + pad(d.getMonth() + 1) + '-' + pad(d.getDate()); }
  function pad(n) { return (n < 10 ? '0' : '') + n; }
  function readJSON(k, def) { try { return JSON.parse(localStorage.getItem(k)) || def; } catch (e) { return def; } }
  function writeJSON(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} }

  // ---- bộ đếm hoạt động theo ngày ---------------------------------------
  // "Hoạt động" = số phút có tương tác thật (điều tiết tối đa 1 lần/phút).
  // KHÔNG đếm theo lần vẽ lại giao diện.
  var Activity = {
    ping: function () {
      var now = Date.now();
      var last = 0;
      try { last = parseInt(localStorage.getItem(LAST_KEY) || '0', 10) || 0; } catch (e) {}
      if (now - last < THROTTLE) return;            // điều tiết
      var m = readJSON(ACT_KEY, {});
      var t = todayKey();
      m[t] = Math.min(DAY_CAP, (m[t] || 0) + 1);
      writeJSON(ACT_KEY, m);
      try { localStorage.setItem(LAST_KEY, String(now)); } catch (e) {}
    },
    // gộp log phút hoạt động + log 'days' (số mục đã làm) của VCS practice
    merged: function () {
      var m = {};
      var a = readJSON(ACT_KEY, {});
      for (var k in a) m[k] = Math.min(DAY_CAP, (m[k] || 0) + (a[k] || 0));
      var vp = readJSON('vcs_practice_v2', {});
      if (vp && vp.days) for (var d in vp.days) {
        var n = Array.isArray(vp.days[d]) ? vp.days[d].length : (vp.days[d] || 0);
        m[d] = Math.min(DAY_CAP, (m[d] || 0) + n);
      }
      return m;
    },
  };
  window.NetlabActivity = Activity;

  function streaks(map) {
    // streak hiện tại (tính tới hôm nay/hôm qua) và dài nhất
    var cur = 0, best = 0, run = 0;
    var d = new Date();
    // hiện tại: lùi từ hôm nay
    if (!map[todayKey(d)]) d.setDate(d.getDate() - 1); // cho phép hôm nay chưa học
    while (map[todayKey(d)]) { cur++; d.setDate(d.getDate() - 1); }
    // dài nhất: quét 400 ngày gần đây
    var scan = new Date();
    for (var i = 0; i < 400; i++) {
      if (map[todayKey(scan)]) { run++; if (run > best) best = run; } else run = 0;
      scan.setDate(scan.getDate() - 1);
    }
    return { current: cur, best: best };
  }

  // ---- đọc tiến độ từng phần --------------------------------------------
  function countPracticeItems() {
    var n = 0;
    (function walk(o) {
      if (!o || typeof o !== 'object') return;
      if (Array.isArray(o)) { o.forEach(walk); return; }
      if (o.q != null && o.lv != null && o.type != null) n++;  // là một "mục" luyện tập
      for (var k in o) if (typeof o[k] === 'object') walk(o[k]);
    })(window.VCS_PRACTICE || {});
    return n;
  }

  function sectionStats() {
    var rows = [];
    // VCS Practice
    var vp = readJSON('vcs_practice_v2', {});
    var vpDone = vp.done ? Object.keys(vp.done).length : 0;
    var vpTotal = countPracticeItems() || 131;
    rows.push({ key: 'practice', icon: '🧠', name: 'Luyện tập lý thuyết (VCS)', done: vpDone, total: vpTotal, tab: 'tab-vcs' });

    // Quiz (theo môn đang chọn)
    var seen = 0, qTotal = 0;
    try {
      var user = (window.authManager && window.authManager.getCurrentUser && window.authManager.getCurrentUser()) ? window.authManager.getCurrentUser().username : 'guest';
      var subId = window.subjectsManager && window.subjectsManager.getActiveSubjectId ? window.subjectsManager.getActiveSubjectId() : 'mmt';
      var mem = readJSON('netlab_q_memory_' + user + '_' + subId, {});
      seen = Object.keys(mem).length;
      qTotal = (window.subjectsManager && window.subjectsManager.getQuestions) ? (window.subjectsManager.getQuestions() || []).length : 0;
    } catch (e) {}
    rows.push({ key: 'quiz', icon: '📝', name: 'Trắc nghiệm (môn hiện tại)', done: seen, total: qTotal || seen, tab: 'tab-quiz' });

    // CTF cổ điển
    var solved = readJSON('mmt_ctf_solved', []);
    rows.push({ key: 'ctf', icon: '🚩', name: 'CTF (kịch bản trong trình duyệt)', done: (solved || []).length, total: 23, tab: 'tab-ctf' });

    // Lab Docker (đệm; cập nhật khi agent bật)
    var labs = readJSON(LABS_KEY, { done: 0, total: 10 });
    rows.push({ key: 'labs', icon: '🐳', name: 'Lab Khai Thác (Docker)', done: labs.done || 0, total: labs.total || 10, tab: 'tab-ctf', note: 'cần lab agent' });
    return rows;
  }

  function refreshLabsFromAgent() {
    var i = 0;
    function next() {
      if (i >= AGENT_URLS.length) return Promise.resolve(false);
      return fetch(AGENT_URLS[i++] + '/status').then(function (r) {
        if (!r.ok) throw new Error('status ' + r.status);
        return r.json();
      }).then(function (s) {
        if (!s || s.agent !== 1) throw new Error('not netlab-agent');
        var done = 0, total = 0;
        (s.labs || []).forEach(function (l) { total += (l.flags || 0); done += (l.solved || []).length; });
        writeJSON(LABS_KEY, { done: done, total: total || 10 });
        return true;
      }).catch(next);
    }
    return next();
  }

  // ---- render ------------------------------------------------------------
  function el(tag, cls, html) { var e = document.createElement(tag); if (cls) e.className = cls; if (html != null) e.innerHTML = html; return e; }

  function render() {
    var root = document.getElementById('section-dashboard');
    if (!root) return;
    // KHÔNG ping ở đây: render có thể chạy lại mỗi 5s, ping sẽ làm số phình.
    var map = Activity.merged();
    var sk = streaks(map);
    var sections = sectionStats();
    var totalDone = sections.reduce(function (a, r) { return a + r.done; }, 0);
    var activeDays = Object.keys(map).length;

    root.innerHTML = '';
    root.appendChild(el('div', 'dash-head',
      '<h2>📊 Bảng điều khiển học tập</h2><p class="dash-sub">Tiến độ và thói quen học của bạn, tự cập nhật theo thời gian thực.</p>'));

    // stat tiles
    var tiles = el('div', 'dash-tiles');
    tiles.appendChild(tile('🔥', sk.current, 'Chuỗi ngày hiện tại', sk.current > 0 ? 'ngày liên tiếp' : 'học hôm nay để bắt đầu'));
    tiles.appendChild(tile('🏆', sk.best, 'Chuỗi dài nhất', 'ngày'));
    tiles.appendChild(tile('📅', activeDays, 'Số ngày đã học', 'tổng cộng'));
    tiles.appendChild(tile('✅', totalDone, 'Mục đã hoàn thành', 'trên mọi phần'));
    root.appendChild(tiles);

    // charts (biểu đồ)
    var charts = el('div', 'dash-charts');
    charts.appendChild(activityChart(map));
    charts.appendChild(donutChart(sections));
    root.appendChild(charts);

    // heatmap
    root.appendChild(heatmap(map));

    // per-section bars
    var secWrap = el('div', 'dash-card');
    secWrap.appendChild(el('div', 'dash-card-h', '📈 Tiến độ từng phần'));
    sections.forEach(function (r) { secWrap.appendChild(bar(r)); });
    root.appendChild(secWrap);

    // auto-check table
    var tbl = el('div', 'dash-card');
    tbl.appendChild(el('div', 'dash-card-h', '🧾 Bảng kiểm tiến độ <span class="dash-live">● tự cập nhật</span>'));
    var t = '<table class="dash-tbl"><thead><tr><th>Phần</th><th>Hoàn thành</th><th>Tỉ lệ</th><th>Trạng thái</th></tr></thead><tbody>';
    sections.forEach(function (r) {
      var pct = r.total ? Math.round(r.done / r.total * 100) : 0;
      var status = pct >= 100 ? '<span class="dash-ok">✔ Xong</span>' : pct > 0 ? '<span class="dash-prog">◐ Đang làm</span>' : '<span class="dash-none">○ Chưa bắt đầu</span>';
      t += '<tr><td>' + r.icon + ' ' + esc(r.name) + '</td><td>' + r.done + '/' + r.total + '</td><td>' + pct + '%</td><td>' + status + '</td></tr>';
    });
    t += '</tbody></table>';
    tbl.appendChild(el('div', '', t));
    root.appendChild(tbl);

    // refresh labs from agent in background, then re-render table numbers
    refreshLabsFromAgent().then(function (ok) { if (ok && isVisible()) softUpdate(); });
  }

  function softUpdate() {
    // chỉ cập nhật số liệu phần/bảng mà không dựng lại toàn trang (tránh giật)
    var root = document.getElementById('section-dashboard');
    if (!root || !root.querySelector('.dash-tbl')) { render(); return; }
    render();
  }

  function tile(icon, value, label, sub) {
    return el('div', 'dash-tile', '<div class="dash-tile-ic">' + icon + '</div><div class="dash-tile-v">' + value +
      '</div><div class="dash-tile-l">' + esc(label) + '</div><div class="dash-tile-s">' + esc(sub) + '</div>');
  }

  function bar(r) {
    var pct = r.total ? Math.min(100, Math.round(r.done / r.total * 100)) : 0;
    return el('div', 'dash-bar',
      '<div class="dash-bar-top"><span>' + r.icon + ' ' + esc(r.name) + (r.note ? ' <em class="dash-note">(' + esc(r.note) + ')</em>' : '') +
      '</span><span class="dash-bar-n">' + r.done + '/' + r.total + '</span></div>' +
      '<div class="dash-bar-track"><div class="dash-bar-fill" style="width:' + pct + '%"></div></div>');
  }

  // --- biểu đồ cột: hoạt động 14 ngày gần đây ---------------------------
  function activityChart(map) {
    var card = el('div', 'dash-card');
    card.appendChild(el('div', 'dash-card-h', '📊 Hoạt động 14 ngày gần đây'));
    var days = [];
    var d = new Date();
    for (var i = 13; i >= 0; i--) { var dd = new Date(d); dd.setDate(d.getDate() - i); days.push(dd); }
    var vals = days.map(function (x) { return map[todayKey(x)] || 0; });
    var max = Math.max(1, Math.max.apply(null, vals));
    var W = 520, H = 160, pad = 24, bw = (W - pad * 2) / days.length;
    var svg = '<svg viewBox="0 0 ' + W + ' ' + H + '" class="dash-svg" preserveAspectRatio="xMidYMid meet">';
    // trục
    svg += '<line x1="' + pad + '" y1="' + (H - 20) + '" x2="' + (W - pad) + '" y2="' + (H - 20) + '" stroke="#22304d"/>';
    days.forEach(function (x, i) {
      var v = vals[i];
      var bh = Math.round((v / max) * (H - 46));
      var bx = pad + i * bw + 2, by = H - 20 - bh;
      svg += '<rect x="' + bx + '" y="' + by + '" width="' + (bw - 4) + '" height="' + bh + '" rx="2" fill="url(#dg)"><title>' + todayKey(x) + ': ' + v + '</title></rect>';
      if (v > 0) svg += '<text x="' + (bx + (bw - 4) / 2) + '" y="' + (by - 3) + '" class="dash-svg-v">' + v + '</text>';
      if (i % 2 === 0) svg += '<text x="' + (bx + (bw - 4) / 2) + '" y="' + (H - 6) + '" class="dash-svg-x">' + (x.getMonth() + 1) + '/' + x.getDate() + '</text>';
    });
    svg += '<defs><linearGradient id="dg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#22d3ee"/><stop offset="1" stop-color="#2563eb"/></linearGradient></defs></svg>';
    card.appendChild(el('div', '', svg));
    return card;
  }

  // --- biểu đồ tròn: tổng tiến độ hoàn thành ----------------------------
  function donutChart(sections) {
    var done = 0, total = 0;
    sections.forEach(function (r) { done += r.done; total += r.total; });
    var pct = total ? Math.round(done / total * 100) : 0;
    var R = 52, C = 2 * Math.PI * R, off = C * (1 - pct / 100);
    var card = el('div', 'dash-card');
    card.appendChild(el('div', 'dash-card-h', '🎯 Tổng tiến độ'));
    var colors = ['#22d3ee', '#2563eb', '#a78bfa', '#f472b6'];
    var svg = '<div class="dash-donut-wrap"><svg viewBox="0 0 140 140" class="dash-donut">' +
      '<circle cx="70" cy="70" r="' + R + '" fill="none" stroke="#1f2d4a" stroke-width="14"/>' +
      '<circle cx="70" cy="70" r="' + R + '" fill="none" stroke="#22d3ee" stroke-width="14" stroke-linecap="round" ' +
      'stroke-dasharray="' + C.toFixed(1) + '" stroke-dashoffset="' + off.toFixed(1) + '" transform="rotate(-90 70 70)"/>' +
      '<text x="70" y="66" class="dash-donut-pct">' + pct + '%</text>' +
      '<text x="70" y="86" class="dash-donut-sub">' + done + '/' + total + '</text></svg>';
    svg += '<div class="dash-legend">' + sections.map(function (r, i) {
      var p = r.total ? Math.round(r.done / r.total * 100) : 0;
      return '<div class="dash-leg"><span class="dash-leg-d" style="background:' + colors[i % colors.length] + '"></span>' +
        esc(r.name.split('(')[0].trim()) + ' <b>' + p + '%</b></div>';
    }).join('') + '</div></div>';
    card.appendChild(el('div', '', svg));
    return card;
  }

  function heatmap(map) {
    var wrap = el('div', 'dash-card');
    wrap.appendChild(el('div', 'dash-card-h', '🗓️ Hoạt động 1 năm qua'));
    var WEEKS = 53;
    var grid = el('div', 'dash-heat');
    var end = new Date();
    // căn về Chủ Nhật gần nhất ở cuối
    var cells = [];
    var start = new Date(end);
    start.setDate(start.getDate() - (WEEKS * 7 - 1));
    // tạo cột theo tuần
    var cols = el('div', 'dash-heat-cols');
    var cur = new Date(start);
    var maxv = 1; for (var kk in map) if (map[kk] > maxv) maxv = map[kk];
    for (var w = 0; w < WEEKS; w++) {
      var col = el('div', 'dash-heat-col');
      for (var dow = 0; dow < 7; dow++) {
        var key = todayKey(cur);
        var v = map[key] || 0;
        var lvl = v === 0 ? 0 : v <= 2 ? 1 : v <= 5 ? 2 : v <= 9 ? 3 : 4;
        var future = cur > end;
        var cell = el('div', 'dash-heat-c l' + lvl + (future ? ' fut' : ''));
        cell.setAttribute('title', key + ': ' + v + ' hoạt động');
        col.appendChild(cell);
        cur.setDate(cur.getDate() + 1);
      }
      cols.appendChild(col);
    }
    grid.appendChild(cols);
    wrap.appendChild(grid);
    wrap.appendChild(el('div', 'dash-heat-legend', 'Ít <span class="dash-heat-c l0"></span><span class="dash-heat-c l1"></span><span class="dash-heat-c l2"></span><span class="dash-heat-c l3"></span><span class="dash-heat-c l4"></span> Nhiều'));
    return wrap;
  }

  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function isVisible() { var s = document.getElementById('section-dashboard'); return s && !s.classList.contains('hidden'); }

  // auto-refresh khi đang mở
  var timer = null;
  function startAuto() { stopAuto(); timer = setInterval(function () { if (isVisible()) render(); }, 5000); }
  function stopAuto() { if (timer) clearInterval(timer); timer = null; }

  window.Dashboard = { render: render, ping: Activity.ping, startAuto: startAuto };

  // ghi nhận hoạt động + tự render nếu Dashboard là tab mặc định
  function boot() {
    try { localStorage.removeItem('netlab_activity'); } catch (e) {}  // bỏ dữ liệu cũ bị phình
    Activity.ping();
    if (isVisible()) { setTimeout(function () { render(); startAuto(); }, 400); }
  }
  if (document.readyState !== 'loading') boot();
  else document.addEventListener('DOMContentLoaded', boot);
})();
