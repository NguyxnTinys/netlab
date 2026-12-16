/* NETLAB — móc localStorage để đồng bộ tiến độ theo tài khoản (nạp TRƯỚC mọi script khác).
 * Ghi nhận thời điểm sửa của các key tiến độ vào `netlab_sync_meta`; cloud.js đọc meta để so bản nào mới hơn
 * và đẩy thay đổi lên Firestore (users/{uid}/progress). Không đổi hành vi localStorage của các module. */
(function () {
    'use strict';
    var EXACT = ['vcs_exam_history_v1', 'vcs_home_collapsed', 'vcs_practice_v2', 'netlab_crypto_pos_v1', 'netlab_crypto_seen_v1',
        'mmt_ctf_solved', 'netlab_labs_solved', 'netlab_activity_v2'];
    var PREFIX = ['vcs_exam_state_v1:', 'netlab_q_memory_', 'netlab_exam_history_v4_'];
    var META = 'netlab_sync_meta';
    var S = window.Storage && Storage.prototype;
    if (!S || S.__netlabHooked) return;
    var origSet = S.setItem, origRemove = S.removeItem, origGet = S.getItem;

    function tracked(k) {
        k = String(k);
        if (EXACT.indexOf(k) !== -1) return true;
        for (var i = 0; i < PREFIX.length; i++) if (k.indexOf(PREFIX[i]) === 0) return true;
        return false;
    }
    function readMeta() { try { return JSON.parse(origGet.call(localStorage, META)) || {}; } catch (e) { return {}; } }
    function writeMeta(m) { try { origSet.call(localStorage, META, JSON.stringify(m)); } catch (e) { /* quota */ } }
    function stamp(k, t) { var m = readMeta(); if (t === null) delete m[k]; else m[k] = t; writeMeta(m); }

    var api = {
        applying: false,           // true khi cloud.js đang ghi bản từ server (không đánh dấu dirty)
        onDirty: null,             // cloud.js gán: function(key)
        tracked: tracked,
        meta: readMeta,
        stamp: stamp,
        keys: function () {
            var out = [];
            for (var i = 0; i < localStorage.length; i++) { var k = localStorage.key(i); if (tracked(k)) out.push(k); }
            return out;
        },
        rawSet: function (k, v) { origSet.call(localStorage, k, v); },
        rawRemove: function (k) { origRemove.call(localStorage, k); },
    };

    S.setItem = function (k, v) {
        var prev = this === localStorage && tracked(k) ? origGet.call(this, k) : null;
        origSet.call(this, k, v);
        if (this !== localStorage || api.applying || !tracked(k) || prev === String(v)) return;
        stamp(String(k), Date.now());
        if (api.onDirty) api.onDirty(String(k));
    };
    S.removeItem = function (k) {
        var had = this === localStorage && tracked(k) && origGet.call(this, k) !== null;
        origRemove.call(this, k);
        if (!had || api.applying) return;
        stamp(String(k), Date.now());
        if (api.onDirty) api.onDirty(String(k));
    };
    S.__netlabHooked = true;
    window.netlabSync = api;
})();
