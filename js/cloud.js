/* NETLAB — Firebase (Auth + Firestore): tài khoản thật & đồng bộ tiến độ theo tài khoản.
 * Expose window.netlabCloud, phát sự kiện 'netlab-cloud-ready'. auth.js dùng API này.
 * Config web Firebase là thông tin công khai; bảo mật nằm ở firestore.rules. */
import { initializeApp } from 'https://www.gstatic.com/firebasejs/10.14.1/firebase-app.js';
import {
    getAuth, onAuthStateChanged, signInWithEmailAndPassword, createUserWithEmailAndPassword, signInWithPopup,
    GoogleAuthProvider, signOut, sendPasswordResetEmail, sendEmailVerification, updateProfile, setPersistence,
    browserLocalPersistence,
} from 'https://www.gstatic.com/firebasejs/10.14.1/firebase-auth.js';
import {
    initializeFirestore, persistentLocalCache, doc, getDoc, setDoc, updateDoc, deleteDoc, collection, getDocs,
    onSnapshot, serverTimestamp, writeBatch,
} from 'https://www.gstatic.com/firebasejs/10.14.1/firebase-firestore.js';

const firebaseConfig = {
    apiKey: 'AIzaSyBaiTbk6BVMjyMwlQaA0_Mj7zI-aeF8S_8',
    authDomain: 'netlab-study-2026-4d03e.firebaseapp.com',
    projectId: 'netlab-study-2026-4d03e',
    storageBucket: 'netlab-study-2026-4d03e.firebasestorage.app',
    messagingSenderId: '209261342736',
    appId: '1:209261342736:web:0ebca7fca26efaf7565a95',
};
const MASTER_EMAIL = 'nvt5405@gmail.com';

const app = initializeApp(firebaseConfig);
const auth = getAuth(app);
let db;
try { db = initializeFirestore(app, { localCache: persistentLocalCache() }); } catch (e) { db = initializeFirestore(app, {}); }
setPersistence(auth, browserLocalPersistence).catch(() => {});

const isMasterUser = (u) => !!u && (u.email || '').toLowerCase() === MASTER_EMAIL && u.emailVerified;
const today = () => new Date().toISOString().split('T')[0];

// ------------------------------------------------------------------ hồ sơ
// Một lần tạo hồ sơ cho mỗi uid (onAuthStateChanged và signUp gọi song song → tránh ghi đè bị coi là "update").
const profileJobs = new Map();
let pendingName = '';
function ensureProfile(u, nameHint) {
    if (!profileJobs.has(u.uid)) {
        const job = doEnsureProfile(u, nameHint || pendingName).finally(() => setTimeout(() => profileJobs.delete(u.uid), 5000));
        profileJobs.set(u.uid, job);
    }
    return profileJobs.get(u.uid);
}
async function doEnsureProfile(u, nameHint) {
    const ref = doc(db, 'users', u.uid);
    const snap = await getDoc(ref);
    if (snap.exists()) {
        const d = snap.data();
        if (isMasterUser(u) && (d.role !== 'admin' || !d.isApproved)) {
            await updateDoc(ref, { role: 'admin', isApproved: true, updatedAt: serverTimestamp() });
        }
        return;
    }
    const email = (u.email || '').toLowerCase();
    const master = isMasterUser(u);
    await setDoc(ref, {
        name: (nameHint || u.displayName || email.split('@')[0] || 'Học viên').slice(0, 60),
        email: u.email || '',
        username: email,
        avatar: '',
        role: master ? 'admin' : 'student',
        isApproved: master,
        allowedSections: [],
        allowedSubjects: [],
        joinedAt: today(),
        createdAt: serverTimestamp(),
    });
}

function watchProfile(uid, cb) {
    // Bỏ qua bản "chưa được server xác nhận" (vd. một lần ghi sắp bị Rules từ chối).
    return onSnapshot(doc(db, 'users', uid), { includeMetadataChanges: true }, (s) => {
        if (s.metadata.hasPendingWrites) return;
        cb(s.exists() ? s.data() : null);
    }, (e) => console.warn('[cloud] profile', e.code));
}

function watchUsers(cb) {
    return onSnapshot(collection(db, 'users'), (qs) => cb(qs.docs.map((d) => ({ uid: d.id, ...d.data() }))),
        (e) => console.warn('[cloud] users', e.code));
}

const updateUser = (uid, patch) => updateDoc(doc(db, 'users', uid), { ...patch, updatedAt: serverTimestamp() });
const deleteUserDoc = (uid) => deleteDoc(doc(db, 'users', uid));

// ------------------------------------------------------------------ đồng bộ tiến độ
const H = window.netlabSync;   // từ js/sync_hook.js
const UID_KEY = 'netlab_sync_uid';
const enc = (k) => encodeURIComponent(k).replace(/\./g, '%2E');
let syncUid = null, unsubProg = null, dirty = new Set(), timer = null, flushing = null;
const status = (s) => window.dispatchEvent(new CustomEvent('netlab-sync', { detail: s }));

function applyRemote(k, v, t) {
    H.applying = true;
    try { if (v === null || v === undefined) H.rawRemove(k); else H.rawSet(k, v); } finally { H.applying = false; }
    H.stamp(k, t);
}

function clearLocalProgress() {
    H.applying = true;
    try { H.keys().forEach((k) => H.rawRemove(k)); } finally { H.applying = false; }
    H.rawRemove('netlab_sync_meta');
}

async function flush() {
    if (!syncUid || !dirty.size) return;
    const uid = syncUid, keys = [...dirty];
    dirty = new Set();
    const meta = H.meta();
    const batch = writeBatch(db);
    keys.forEach((k) => {
        const ref = doc(db, 'users', uid, 'progress', enc(k));
        const v = localStorage.getItem(k);
        if (v === null) batch.delete(ref);
        else if (v.length < 900000) batch.set(ref, { k, v, t: meta[k] || Date.now() });
        else console.warn('[cloud] bỏ qua key quá lớn:', k, v.length);
    });
    status('saving');
    flushing = batch.commit().then(() => status('saved')).catch((e) => {
        console.warn('[cloud] push lỗi', e.code); keys.forEach((k) => dirty.add(k)); status('error');
    });
    await flushing;
    flushing = null;
}

function markDirty(k) {
    if (!syncUid) return;
    dirty.add(k);
    clearTimeout(timer);
    timer = setTimeout(flush, 1500);
}

async function startSync(uid) {
    if (syncUid === uid) return;
    stopListen();
    const prev = localStorage.getItem(UID_KEY);
    if (prev && prev !== uid) clearLocalProgress();          // tiến độ của tài khoản khác trên cùng máy
    H.rawSet(UID_KEY, uid);
    syncUid = uid;
    H.onDirty = markDirty;
    status('syncing');
    let changed = false;
    try {
        const qs = await getDocs(collection(db, 'users', uid, 'progress'));
        const meta = H.meta(), cloud = {};
        qs.forEach((d) => { const x = d.data(); if (x && x.k) cloud[x.k] = x; });
        Object.values(cloud).forEach((x) => {
            const lt = meta[x.k] || 0, local = localStorage.getItem(x.k);
            if (x.t > lt && local !== x.v) { applyRemote(x.k, x.v, x.t); changed = true; }
        });
        new Set([...H.keys(), ...Object.keys(meta)]).forEach((k) => {
            const c = cloud[k], lt = meta[k] || 0;
            if (!c ? localStorage.getItem(k) !== null : lt > c.t) dirty.add(k);
        });
        await flush();
        status('saved');
    } catch (e) {
        console.warn('[cloud] sync lỗi', e.code || e); status('error');
    }
    // Nghe thay đổi từ thiết bị khác.
    unsubProg = onSnapshot(collection(db, 'users', uid, 'progress'), (qs) => {
        qs.docChanges().forEach((ch) => {
            if (ch.doc.metadata.hasPendingWrites) return;
            const x = ch.doc.data();
            if (!x || !x.k) return;
            const lt = H.meta()[x.k] || 0;
            if (ch.type === 'removed') { if (localStorage.getItem(x.k) !== null && x.t >= lt) applyRemote(x.k, null, Date.now()); return; }
            if (x.t > lt && localStorage.getItem(x.k) !== x.v) { applyRemote(x.k, x.v, x.t); window.dispatchEvent(new CustomEvent('netlab-progress-remote', { detail: x.k })); }
        });
    });
    if (changed && sessionStorage.getItem('netlab_sync_reloaded') !== uid) {
        sessionStorage.setItem('netlab_sync_reloaded', uid);
        location.reload();
    }
}

function stopListen() { if (unsubProg) { unsubProg(); unsubProg = null; } }

async function stopSync() {
    clearTimeout(timer);
    await flush();
    if (flushing) await flushing;
    stopListen();
    H.onDirty = null;
    syncUid = null;
    clearLocalProgress();
    H.rawRemove(UID_KEY);
    sessionStorage.removeItem('netlab_sync_reloaded');
}

window.addEventListener('beforeunload', () => { if (dirty.size) flush(); });
document.addEventListener('visibilitychange', () => { if (document.visibilityState === 'hidden' && dirty.size) flush(); });

// ------------------------------------------------------------------ API
const errVi = (e) => ({
    'auth/invalid-credential': 'Sai email hoặc mật khẩu!',
    'auth/wrong-password': 'Sai email hoặc mật khẩu!',
    'auth/user-not-found': 'Sai email hoặc mật khẩu!',
    'auth/invalid-email': 'Email không hợp lệ!',
    'auth/email-already-in-use': 'Email này đã được đăng ký. Hãy đăng nhập hoặc dùng "Quên mật khẩu".',
    'auth/weak-password': 'Mật khẩu quá yếu (tối thiểu 6 ký tự).',
    'auth/too-many-requests': 'Thử sai quá nhiều lần. Vui lòng đợi ít phút rồi thử lại.',
    'auth/popup-closed-by-user': 'Bạn đã đóng cửa sổ đăng nhập Google.',
    'auth/popup-blocked': 'Trình duyệt chặn cửa sổ đăng nhập Google — hãy cho phép popup.',
    'auth/network-request-failed': 'Lỗi mạng — kiểm tra kết nối Internet.',
    'auth/operation-not-allowed': 'Phương thức đăng nhập này chưa được bật.',
}[e && e.code] || ('Lỗi: ' + ((e && (e.code || e.message)) || e)));

window.netlabCloud = {
    MASTER_EMAIL,
    auth, db,
    isMasterUser,
    onAuth: (cb) => onAuthStateChanged(auth, cb),
    async signIn(email, pw) { const c = await signInWithEmailAndPassword(auth, email, pw); await ensureProfile(c.user); return c.user; },
    async signUp(name, email, pw) {
        pendingName = name;
        const c = await createUserWithEmailAndPassword(auth, email, pw);
        try { await updateProfile(c.user, { displayName: name }); } catch (e) { /* ignore */ }
        await ensureProfile(c.user, name);
        sendEmailVerification(c.user).catch(() => {});
        return c.user;
    },
    async signInGoogle() {
        const p = new GoogleAuthProvider();
        p.setCustomParameters({ prompt: 'select_account' });
        const c = await signInWithPopup(auth, p);
        await ensureProfile(c.user);
        return c.user;
    },
    async signOut() { await stopSync(); await signOut(auth); },
    resetPassword: (email) => sendPasswordResetEmail(auth, email),
    ensureProfile, watchProfile, watchUsers, updateUser, deleteUserDoc,
    startSync, flush,
    errVi,
};
window.netlabCloudReady = true;
window.dispatchEvent(new Event('netlab-cloud-ready'));
