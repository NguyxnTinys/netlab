/* NETLAB – Dashboard: streak, heatmap hoạt động, thống kê & bảng tiến độ tự cập nhật.
 * Đọc tiến độ thật từ localStorage của từng phần; không bịa số.
 */
(function () {
  'use strict';

  var ACT_KEY = 'netlab_activity_v2';        // { 'YYYY-MM-DD': số-phút-hoạt-động } (v2: có điều tiết)
  var WORK_KEY = 'netlab_daily_work_v1';     // { 'YYYY-MM-DD': { quiz, ctf, exam, logic } }
  var LAST_KEY = 'netlab_activity_last';     // mốc thời gian ping gần nhất (điều tiết 1 lần/phút)
  var LABS_KEY = 'netlab_labs_solved';       // bộ nhớ đệm số lab Docker đã giải
  var AGENT_URLS = ['http://127.0.0.1:7070', 'http://127.0.0.1:7000'];
  var THROTTLE = 60 * 1000;                  // tối đa +1 mỗi 60 giây
  var DAY_CAP = 300;                         // chặn số ngày phình bất thường
  var DOW_VI = ['Chủ Nhật', 'Thứ Hai', 'Thứ Ba', 'Thứ Tư', 'Thứ Năm', 'Thứ Sáu', 'Thứ Bảy'];
  var isHoveringHeat = false;
  var selectedHeatDay = null;

  function todayKey(d) { d = d || new Date(); return d.getFullYear() + '-' + pad(d.getMonth() + 1) + '-' + pad(d.getDate()); }
  function pad(n) { return (n < 10 ? '0' : '') + n; }
  function readJSON(k, def) { try { return JSON.parse(localStorage.getItem(k)) || def; } catch (e) { return def; } }
  function writeJSON(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} }
  function parseKey(key) {
    var p = String(key || '').split('-');
    return new Date(parseInt(p[0], 10), parseInt(p[1], 10) - 1, parseInt(p[2], 10));
  }
  function formatDateVi(key) {
    var d = parseKey(key);
    return DOW_VI[d.getDay()] + ', ' + pad(d.getDate()) + '/' + pad(d.getMonth() + 1) + '/' + d.getFullYear();
  }
  function ensureDay(map, k) {
    if (!map[k]) map[k] = { practice: 0, quiz: 0, ctf: 0, exam: 0, tasks: 0, mins: 0, total: 0 };
    return map[k];
  }

  // ---- bộ đếm hoạt động theo ngày ---------------------------------------
  // "Hoạt động" = số bài làm thực tế + số phút tương tác (điều tiết tối đa 1 lần/phút).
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
    // Ghi nhận bài làm thực tế theo ngày: type in ('quiz' | 'ctf' | 'exam' | 'logic')
    record: function (type, count) {
      var n = Math.max(1, parseInt(count, 10) || 1);
      var w = readJSON(WORK_KEY, {});
      var t = todayKey();
      if (!w[t] || typeof w[t] !== 'object') w[t] = {};
      w[t][type] = Math.min(DAY_CAP, (w[t][type] || 0) + n);
      writeJSON(WORK_KEY, w);
      Activity.ping();
    },
    // Chi tiết hoạt động theo từng ngày: tách bạch số bài làm và số phút tương tác
    details: function () {
      var out = {};
      // 1) Phút tương tác
      var a = readJSON(ACT_KEY, {});
      for (var k in a) {
        if (!a[k]) continue;
        ensureDay(out, k).mins = Math.min(DAY_CAP, a[k] || 0);
      }
      // 2) Luyện tập lý thuyết VCS (mảng ID đã làm từng ngày)
      var vp = readJSON('vcs_practice_v2', {});
      if (vp && vp.days) {
        for (var d in vp.days) {
          var pn = Array.isArray(vp.days[d]) ? vp.days[d].length : (vp.days[d] || 0);
          if (pn > 0) ensureDay(out, d).practice = Math.min(DAY_CAP, pn);
        }
      }
      // 3) Trắc nghiệm (hồi tố từ lastSeen trong netlab_q_memory_*)
      var quizRetro = {};
      try {
        for (var i = 0; i < localStorage.length; i++) {
          var lk = localStorage.key(i);
          if (!lk || lk.indexOf('netlab_q_memory_') !== 0) continue;
          var mem = readJSON(lk, {});
          for (var qid in mem) {
            var ts = mem[qid] && mem[qid].lastSeen;
            if (ts && ts > 0) {
              var qd = todayKey(new Date(ts));
              quizRetro[qd] = (quizRetro[qd] || 0) + 1;
            }
          }
        }
      } catch (e) {}
      for (var qk in quizRetro) ensureDay(out, qk).quiz = Math.min(DAY_CAP, quizRetro[qk]);
      // 4) Lịch sử đề thi VCS & Logic đã nộp
      var examByDay = {};
      var vcsHist = readJSON('vcs_exam_history_v1', []);
      if (Array.isArray(vcsHist)) {
        vcsHist.forEach(function (h) {
          if (h && h.submittedAt) {
            var ed = todayKey(new Date(h.submittedAt));
            examByDay[ed] = (examByDay[ed] || 0) + 1;
          }
        });
      }
      var logicHist = readJSON('netlab_logic_exam_hist_v1', []);
      if (Array.isArray(logicHist)) {
        logicHist.forEach(function (h) {
          if (!h) return;
          var ed = null;
          if (h.submittedAt) ed = todayKey(new Date(h.submittedAt));
          else if (h.date && /^\d{2}\/\d{2}/.test(h.date)) {
            var parts = h.date.slice(0, 5).split('/');
            ed = new Date().getFullYear() + '-' + parts[1] + '-' + parts[0];
          }
          if (ed) examByDay[ed] = (examByDay[ed] || 0) + 1;
        });
      }
      for (var ek in examByDay) ensureDay(out, ek).exam = Math.min(DAY_CAP, examByDay[ek]);
      // 5) Log bài làm theo ngày trực tiếp (quiz, ctf, exam, logic)
      var w = readJSON(WORK_KEY, {});
      for (var wk in w) {
        var r = w[wk] || {};
        var day = ensureDay(out, wk);
        if (r.quiz) day.quiz = Math.min(DAY_CAP, Math.max(day.quiz, r.quiz));
        if (r.ctf) day.ctf = Math.min(DAY_CAP, r.ctf);
        var wExam = (r.exam || 0) + (r.logic || 0);
        if (wExam) day.exam = Math.min(DAY_CAP, Math.max(day.exam, wExam));
      }
      // Tổng hợp tasks & cường độ hiển thị
      for (var dk in out) {
        var o = out[dk];
        o.tasks = o.practice + o.quiz + o.ctf + o.exam;
        o.total = Math.min(DAY_CAP, o.tasks > 0 ? o.tasks : o.mins);
      }
      return out;
    },
    // gộp thành map { 'YYYY-MM-DD': score } để tương thích streak & biểu đồ
    merged: function () {
      var det = Activity.details();
      var m = {};
      for (var k in det) if (det[k].total > 0) m[k] = det[k].total;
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
    var detailsMap = Activity.details();
    var map = {};
    for (var k in detailsMap) if (detailsMap[k].total > 0) map[k] = detailsMap[k].total;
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
    charts.appendChild(activityChart(detailsMap));
    charts.appendChild(donutChart(sections));
    root.appendChild(charts);

    // heatmap
    root.appendChild(heatmap(detailsMap));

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
    refreshLabsFromAgent().then(function (ok) { if (ok && isVisible() && !isHoveringHeat) softUpdate(); });
  }

  function softUpdate() {
    // chỉ cập nhật số liệu phần/bảng mà không dựng lại toàn trang khi đang hover
    if (isHoveringHeat) return;
    var root = document.getElementById('section-dashboard');
    if (!root || !root.querySelector('.dash-tbl')) { render(); return; }
    render();
  }

  // ---- floating tooltip dùng chung cho Heatmap & Biểu đồ 14 ngày ---------
  function getTooltip() {
    var tip = document.getElementById('dash-heat-tooltip');
    if (!tip) {
      tip = document.createElement('div');
      tip.id = 'dash-heat-tooltip';
      tip.className = 'dash-tip';
      tip.setAttribute('role', 'tooltip');
      document.body.appendChild(tip);
    }
    return tip;
  }

  function buildDayTooltipHTML(key, info, isToday) {
    info = info || { practice: 0, quiz: 0, ctf: 0, exam: 0, tasks: 0, mins: 0, total: 0 };
    var dateHtml = '<div class="dash-tip-date">' + esc(formatDateVi(key)) +
      (isToday ? ' <span class="dash-tip-today">Hôm nay</span>' : '') + '</div>';
    var mainHtml;
    if (info.tasks > 0) {
      mainHtml = '<div class="dash-tip-main has-work"><b>' + info.tasks + ' bài làm</b> trong ngày</div>';
    } else if (info.mins > 0) {
      mainHtml = '<div class="dash-tip-main has-min"><b>0 bài làm</b> · ' + info.mins + ' phút tương tác</div>';
    } else {
      mainHtml = '<div class="dash-tip-main empty">Chưa có bài làm</div>';
    }
    var rows = [];
    if (info.practice > 0) rows.push('<span>🧠 Lý thuyết VCS</span><b>' + info.practice + ' câu</b>');
    if (info.quiz > 0) rows.push('<span>📝 Trắc nghiệm</span><b>' + info.quiz + ' câu</b>');
    if (info.ctf > 0) rows.push('<span>🚩 CTF</span><b>' + info.ctf + ' bài</b>');
    if (info.exam > 0) rows.push('<span>📋 Đề thi đã nộp</span><b>' + info.exam + ' đề</b>');
    if (info.mins > 0 && info.tasks > 0) rows.push('<span>⏱ Thời gian học</span><b>' + info.mins + ' phút</b>');
    var listHtml = rows.length
      ? '<div class="dash-tip-list">' + rows.map(function (r) { return '<div class="dash-tip-row">' + r + '</div>'; }).join('') + '</div>'
      : '';
    return dateHtml + mainHtml + listHtml;
  }

  function buildDayInlineSummary(key, info, isToday) {
    info = info || { practice: 0, quiz: 0, ctf: 0, exam: 0, tasks: 0, mins: 0 };
    var parts = [];
    if (info.practice > 0) parts.push('🧠 ' + info.practice + ' VCS');
    if (info.quiz > 0) parts.push('📝 ' + info.quiz + ' Trắc nghiệm');
    if (info.ctf > 0) parts.push('🚩 ' + info.ctf + ' CTF');
    if (info.exam > 0) parts.push('📋 ' + info.exam + ' Đề thi');
    if (info.mins > 0) parts.push('⏱ ' + info.mins + ' phút');
    var head = '<b>' + esc(formatDateVi(key)) + (isToday ? ' (Hôm nay)' : '') + '</b>: ';
    if (info.tasks > 0) return head + '<span class="dash-heat-hl">' + info.tasks + ' bài làm</span>' + (parts.length ? ' · ' + parts.join(' · ') : '');
    if (info.mins > 0) return head + '0 bài làm · ⏱ ' + info.mins + ' phút tương tác';
    return head + '<span class="dash-heat-muted">Chưa có bài làm</span>';
  }

  function showTooltip(target, html) {
    var tip = getTooltip();
    tip.innerHTML = html;
    tip.classList.add('show');
    tip.classList.remove('below');
    var r = target.getBoundingClientRect();
    var tw = tip.offsetWidth;
    var th = tip.offsetHeight;
    var left = r.left + r.width / 2 - tw / 2;
    var padX = 10;
    if (left < padX) left = padX;
    if (left + tw > window.innerWidth - padX) left = window.innerWidth - padX - tw;
    var top = r.top - th - 10;
    if (top < 10) {
      top = r.bottom + 10;
      tip.classList.add('below');
    }
    tip.style.left = Math.round(left) + 'px';
    tip.style.top = Math.round(top) + 'px';
  }

  function hideTooltip() {
    var tip = document.getElementById('dash-heat-tooltip');
    if (tip) tip.classList.remove('show');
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
  function activityChart(detailsMap) {
    var card = el('div', 'dash-card');
    card.appendChild(el('div', 'dash-card-h', '📊 Hoạt động 14 ngày gần đây'));
    var days = [];
    var d = new Date();
    var tKey = todayKey(d);
    for (var i = 13; i >= 0; i--) { var dd = new Date(d); dd.setDate(d.getDate() - i); days.push(dd); }
    var vals = days.map(function (x) { var info = detailsMap[todayKey(x)]; return info ? info.total : 0; });
    var max = Math.max(1, Math.max.apply(null, vals));
    var W = 520, H = 160, pad = 24, bw = (W - pad * 2) / days.length;
    var svg = '<svg viewBox="0 0 ' + W + ' ' + H + '" class="dash-svg" preserveAspectRatio="xMidYMid meet">';
    // trục
    svg += '<line x1="' + pad + '" y1="' + (H - 20) + '" x2="' + (W - pad) + '" y2="' + (H - 20) + '" stroke="#22304d"/>';
    days.forEach(function (x, i) {
      var key = todayKey(x);
      var v = vals[i];
      var bh = v > 0 ? Math.max(4, Math.round((v / max) * (H - 46))) : 0;
      var bx = pad + i * bw + 2, by = H - 20 - bh;
      // vùng bắt chuột toàn cột (kể cả ngày = 0) để di chuột xem ngày nào cũng hiện tooltip
      svg += '<rect class="dash-bar-hit" data-date="' + key + '" x="' + bx + '" y="10" width="' + (bw - 4) + '" height="' + (H - 30) + '" fill="transparent"/>';
      if (bh > 0) svg += '<rect class="dash-bar-rect" data-date="' + key + '" x="' + bx + '" y="' + by + '" width="' + (bw - 4) + '" height="' + bh + '" rx="2" fill="url(#dg)"/>';
      if (v > 0) svg += '<text x="' + (bx + (bw - 4) / 2) + '" y="' + (by - 3) + '" class="dash-svg-v">' + v + '</text>';
      if (i % 2 === 0) svg += '<text x="' + (bx + (bw - 4) / 2) + '" y="' + (H - 6) + '" class="dash-svg-x">' + x.getDate() + '/' + (x.getMonth() + 1) + '</text>';
    });
    svg += '<defs><linearGradient id="dg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#22d3ee"/><stop offset="1" stop-color="#2563eb"/></linearGradient></defs></svg>';
    var box = el('div', '', svg);
    box.addEventListener('mouseover', function (e) {
      var rect = e.target.closest('[data-date]');
      if (!rect) return;
      isHoveringHeat = true;
      var k = rect.getAttribute('data-date');
      showTooltip(rect, buildDayTooltipHTML(k, detailsMap[k], k === tKey));
    });
    box.addEventListener('mouseleave', function () {
      isHoveringHeat = false;
      hideTooltip();
    });
    card.appendChild(box);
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

  function heatmap(detailsMap) {
    var wrap = el('div', 'dash-card');
    var end = new Date();
    end.setHours(23, 59, 59, 999);
    var todayStr = todayKey(end);

    // Căn chuẩn lịch GitHub: 53 cột tuần, mỗi cột bắt đầu từ Chủ Nhật (dow 0 -> 6)
    var WEEKS = 53;
    var start = new Date(end.getFullYear(), end.getMonth(), end.getDate());
    start.setDate(start.getDate() - end.getDay() - (WEEKS - 1) * 7);

    // Thống kê tổng trong khung 1 năm
    var yearTasks = 0, yearActiveDays = 0;
    var cur = new Date(start);
    var monthLabels = new Array(WEEKS);
    var lastMonth = -1;
    var lastLabelCol = -4;

    var cols = el('div', 'dash-heat-cols');
    for (var w = 0; w < WEEKS; w++) {
      var col = el('div', 'dash-heat-col');
      var colStartMonth = cur.getMonth();
      if (colStartMonth !== lastMonth) {
        if (w - lastLabelCol >= 3) {
          monthLabels[w] = 'Th' + (colStartMonth + 1);
          lastLabelCol = w;
        }
        lastMonth = colStartMonth;
      }
      for (var dow = 0; dow < 7; dow++) {
        var key = todayKey(cur);
        var future = cur > end;
        var info = detailsMap[key];
        var score = (!future && info) ? info.total : 0;
        if (!future && info) {
          yearTasks += info.tasks || 0;
          if (info.total > 0) yearActiveDays++;
        }
        var lvl = score === 0 ? 0 : score <= 2 ? 1 : score <= 5 ? 2 : score <= 11 ? 3 : 4;
        var cls = 'dash-heat-c l' + lvl + (future ? ' fut' : '') + (key === todayStr ? ' today' : '') + (key === selectedHeatDay ? ' sel' : '');
        var cell = el('div', cls);
        if (!future) {
          cell.setAttribute('data-date', key);
          cell.setAttribute('tabindex', '0');
          cell.setAttribute('aria-label', formatDateVi(key) + ': ' + (info ? info.tasks : 0) + ' bài làm');
        }
        col.appendChild(cell);
        cur.setDate(cur.getDate() + 1);
      }
      cols.appendChild(col);
    }

    // Header với tổng kết số bài làm & số ngày học trong 1 năm
    var head = el('div', 'dash-card-h dash-heat-head',
      '<span>🗓️ Hoạt động 1 năm qua</span>' +
      '<span class="dash-heat-sum"><b>' + yearTasks + '</b> bài làm · <b>' + yearActiveDays + '</b> ngày học</span>');
    wrap.appendChild(head);

    var grid = el('div', 'dash-heat');
    var inner = el('div', 'dash-heat-inner');

    // Hàng nhãn tháng phía trên
    var mRow = el('div', 'dash-heat-months');
    for (var mw = 0; mw < WEEKS; mw++) {
      var mCell = el('div', 'dash-heat-m', monthLabels[mw] || '');
      mRow.appendChild(mCell);
    }
    inner.appendChild(mRow);

    // Hàng thân: cột thứ bên trái + lưới 53 tuần bên phải
    var body = el('div', 'dash-heat-body');
    var dowCol = el('div', 'dash-heat-dows',
      '<span></span><span>T2</span><span></span><span>T4</span><span></span><span>T6</span><span></span>');
    body.appendChild(dowCol);
    body.appendChild(cols);
    inner.appendChild(body);
    grid.appendChild(inner);
    wrap.appendChild(grid);

    // Thanh chân: thông tin ngày đang chọn/di chuột + chú thích màu
    var initKey = selectedHeatDay || todayStr;
    var foot = el('div', 'dash-heat-foot');
    var infoBar = el('div', 'dash-heat-info', buildDayInlineSummary(initKey, detailsMap[initKey], initKey === todayStr));
    var legend = el('div', 'dash-heat-legend',
      'Ít <span class="dash-heat-c l0"></span><span class="dash-heat-c l1"></span><span class="dash-heat-c l2"></span><span class="dash-heat-c l3"></span><span class="dash-heat-c l4"></span> Nhiều');
    foot.appendChild(infoBar);
    foot.appendChild(legend);
    wrap.appendChild(foot);

    // Sự kiện di chuột / focus / click hiển thị tức thì (0ms delay)
    cols.addEventListener('mouseover', function (e) {
      var cell = e.target.closest('.dash-heat-c[data-date]');
      if (!cell) return;
      isHoveringHeat = true;
      var k = cell.getAttribute('data-date');
      showTooltip(cell, buildDayTooltipHTML(k, detailsMap[k], k === todayStr));
      infoBar.innerHTML = buildDayInlineSummary(k, detailsMap[k], k === todayStr);
    });
    cols.addEventListener('focusin', function (e) {
      var cell = e.target.closest('.dash-heat-c[data-date]');
      if (!cell) return;
      isHoveringHeat = true;
      var k = cell.getAttribute('data-date');
      showTooltip(cell, buildDayTooltipHTML(k, detailsMap[k], k === todayStr));
      infoBar.innerHTML = buildDayInlineSummary(k, detailsMap[k], k === todayStr);
    });
    cols.addEventListener('mouseleave', function () {
      isHoveringHeat = false;
      hideTooltip();
      var rk = selectedHeatDay || todayStr;
      infoBar.innerHTML = buildDayInlineSummary(rk, detailsMap[rk], rk === todayStr);
    });
    cols.addEventListener('focusout', function (e) {
      if (!cols.contains(e.relatedTarget)) {
        isHoveringHeat = false;
        hideTooltip();
      }
    });
    cols.addEventListener('click', function (e) {
      var cell = e.target.closest('.dash-heat-c[data-date]');
      if (!cell) return;
      var k = cell.getAttribute('data-date');
      selectedHeatDay = k;
      cols.querySelectorAll('.dash-heat-c.sel').forEach(function (n) { n.classList.remove('sel'); });
      cell.classList.add('sel');
      infoBar.innerHTML = buildDayInlineSummary(k, detailsMap[k], k === todayStr);
      showTooltip(cell, buildDayTooltipHTML(k, detailsMap[k], k === todayStr));
    });
    grid.addEventListener('scroll', hideTooltip, { passive: true });

    return wrap;
  }

  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function isVisible() { var s = document.getElementById('section-dashboard'); return s && !s.classList.contains('hidden'); }

  // auto-refresh khi đang mở (tạm hoãn nếu người dùng đang di chuột xem tooltip)
  var timer = null;
  function startAuto() { stopAuto(); timer = setInterval(function () { if (isVisible() && !isHoveringHeat) render(); }, 5000); }
  function stopAuto() { if (timer) clearInterval(timer); timer = null; }

  window.Dashboard = { render: render, ping: Activity.ping, record: Activity.record, startAuto: startAuto };

  // ghi nhận hoạt động + tự render nếu Dashboard là tab mặc định
  function boot() {
    try { localStorage.removeItem('netlab_activity'); } catch (e) {}  // bỏ dữ liệu cũ bị phình
    Activity.ping();
    if (isVisible()) { setTimeout(function () { render(); startAuto(); }, 400); }
  }
  if (document.readyState !== 'loading') boot();
  else document.addEventListener('DOMContentLoaded', boot);
})();
