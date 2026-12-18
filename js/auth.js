/**
 * NetLab Authentication & Secure Role-Based Access Control (RBAC) System
 * Version 4.0 - Granular Lab Access Control & Zero-Redundancy Principle:
 * - Default Master Admin: nvt5405@ / nvt5405@123 (full administrative privileges)
 * - All other accounts deleted on init as per security policy
 * - Newly registered accounts default to ZERO PERMISSIONS (pending admin approval)
 * - Granular per-lab & per-subject access control:
 *   Only permitted tabs and subjects are visible; all other tabs/content are completely hidden.
 * - Anti-Tampering session tokens & SHA-256 salted password hashing
 */

// 1. Global XSS Sanitization Utilities
window.escapeHTML = function (str) {
    if (str === null || str === undefined) return '';
    return String(str)
        .split('&').join('&amp;')
        .split('<').join('&lt;')
        .split('>').join('&gt;')
        .split('"').join('&quot;')
        .split("'").join('&#39;');
};

window.formatQuestionText = function (str) {
    if (!str) return '';
    const raw = String(str);
    const codeBlocks = [];

    // Extract fenced code blocks ```lang\n...\n``` before inline formatting
    let text = raw.replace(/```([a-zA-Z0-9_-]*)\n?([\s\S]*?)```/g, (m, lang, code) => {
        const idx = codeBlocks.length;
        const safeCode = window.escapeHTML(code.replace(/\n$/, ''));
        codeBlocks.push(`<pre class="cyber-code-inline"><code>${safeCode}</code></pre>`);
        return `__NETLAB_CODE_BLOCK_${idx}__`;
    });

    text = window.escapeHTML(text);

    // Inline code `...`
    text = text.replace(/`([^`\n]+)`/g, '<code class="px-1.5 py-0.5 rounded bg-slate-800/90 text-cyan-300 font-mono text-[0.88em] border border-slate-700/70">$1</code>');

    // Markdown bold **text** and *italic*
    text = text.replace(/\*\*(.*?)\*\*/g, '<strong class="text-cyan-300 font-bold">$1</strong>');
    text = text.replace(/\*(.*?)\*/g, '<em class="text-slate-300">$1</em>');
    
    // KaTeX inline math if available: $...$
    if (window.katex) {
        try {
            text = text.replace(/\$([^\$\n]+)\$/g, (m, expr) => {
                const unescaped = expr
                    .replace(/&amp;/g, '&')
                    .replace(/&lt;/g, '<')
                    .replace(/&gt;/g, '>')
                    .replace(/&quot;/g, '"')
                    .replace(/&#39;/g, "'");
                return window.katex.renderToString(unescaped, { throwOnError: false });
            });
        } catch (e) {
            // Graceful fallback to plain text
        }
    }

    text = text.replace(/\n/g, '<br>');

    // Restore code blocks cleanly without <br> inside <pre>
    codeBlocks.forEach((html, idx) => {
        text = text.split(`__NETLAB_CODE_BLOCK_${idx}__`).join(html);
    });

    return text;
};

window.formatExplanation = function (str) {
    if (!str || !str.trim()) return '<span class="text-slate-500 italic">Không có giải thích chi tiết.</span>';
    return window.formatQuestionText(str);
};

// 2. Auth Manager — Firebase Auth + Firestore (js/cloud.js). Tài khoản & phân quyền nằm trên server;
//    tiến độ học đồng bộ theo tài khoản (users/{uid}/progress). Không còn mật khẩu/tài khoản cứng trong code.
const ALL_SUBJECTS = ['mmt', 'anm', 'gcyber', 'toan9', 'toan', 'hdo'];

class AuthManager {
    constructor() {
        this.STORAGE_KEY_CURRENT = 'netlab_current_user_v5';   // chỉ cache hiển thị, quyền thật do server quyết định
        this.STORAGE_KEY_HISTORY = 'netlab_exam_history_v4';

        this.currentUser = null;
        this.users = [];
        this.authListeners = [];
        this._unsubProfile = null;
        this._unsubUsers = null;
        this._fbUser = null;

        this.init();
    }

    init() {
        // Dọn dữ liệu tài khoản cục bộ kiểu cũ (mật khẩu băm lưu trong trình duyệt).
        ['netlab_users_v4', 'netlab_current_user_v4', 'netlab_secret_salt_v4', 'netlab_users_v3', 'netlab_current_user_v3',
            'netlab_users_v2', 'netlab_current_user_v2', 'netlab_users', 'netlab_current_user'].forEach((k) => {
            try { localStorage.removeItem(k); } catch (e) { /* ignore */ }
        });

        // Hiển thị nhanh từ cache trong lúc chờ Firebase khôi phục phiên.
        try {
            const c = JSON.parse(localStorage.getItem(this.STORAGE_KEY_CURRENT) || 'null');
            if (c && c.uid) this.currentUser = c;
        } catch (e) { this.currentUser = null; }

        this.syncState = '';
        window.addEventListener('netlab-sync', (e) => {
            this.syncState = e.detail;
            const el = document.getElementById('profile-username');
            if (el && this.profileModal && !this.profileModal.classList.contains('hidden')) el.textContent = this.syncText();
        });

        this.bindUI();
        this.updateHeaderUI();
        this.applyPermissionsToUI(this.currentUser);

        const hook = () => window.netlabCloud.onAuth((u) => this._onFirebaseUser(u));
        if (window.netlabCloudReady) hook(); else window.addEventListener('netlab-cloud-ready', hook, { once: true });
    }

    _toCurrent(u, d) {
        const master = window.netlabCloud && window.netlabCloud.isMasterUser(u);
        const email = (u.email || '').toLowerCase();
        return {
            uid: u.uid,
            username: email || u.uid,
            name: (d && d.name) || u.displayName || email.split('@')[0] || 'Học viên',
            role: master ? 'admin' : ((d && d.role) || 'student'),
            avatar: (d && d.avatar) || '',
            email: u.email || '',
            emailVerified: !!u.emailVerified,
            joinedAt: (d && d.joinedAt) || '',
            isApproved: master || !!(d && d.isApproved),
            allowedSections: (d && d.allowedSections) || [],
            allowedSubjects: (d && d.allowedSubjects) || [],
        };
    }

    _setCurrent(cu) {
        this.currentUser = cu;
        try {
            if (cu) localStorage.setItem(this.STORAGE_KEY_CURRENT, JSON.stringify(cu));
            else localStorage.removeItem(this.STORAGE_KEY_CURRENT);
        } catch (e) { /* ignore */ }
        this.notifyAuthChange();
    }

    async _onFirebaseUser(u) {
        const cloud = window.netlabCloud;
        if (this._unsubProfile) { this._unsubProfile(); this._unsubProfile = null; }
        if (this._unsubUsers) { this._unsubUsers(); this._unsubUsers = null; }
        this._fbUser = u;
        if (!u) { this.users = []; this._setCurrent(null); return; }
        try { await cloud.ensureProfile(u); } catch (e) { console.warn('[auth] ensureProfile', e.code || e); }
        this._unsubProfile = cloud.watchProfile(u.uid, (d) => {
            const cu = this._toCurrent(u, d);
            this._setCurrent(cu);
            if (cu.role === 'admin' && !this._unsubUsers) this._watchUsers();
            if (cu.role !== 'admin' && this._unsubUsers) { this._unsubUsers(); this._unsubUsers = null; this.users = []; }
        });
        cloud.startSync(u.uid, (u.email || '').toLowerCase() || u.uid);
    }

    _watchUsers() {
        this._unsubUsers = window.netlabCloud.watchUsers((list) => {
            this.users = list.map((d) => ({
                uid: d.uid,
                username: (d.email || d.username || d.uid).toLowerCase(),
                name: d.name || d.email || d.uid,
                role: d.role || 'student',
                avatar: d.avatar || '',
                email: d.email || '',
                joinedAt: d.joinedAt || '',
                isApproved: !!d.isApproved,
                allowedSections: d.allowedSections || [],
                allowedSubjects: d.allowedSubjects || [],
            }));
            const ad = window.adminDashboard;
            if (ad && typeof ad.renderUsers === 'function') { try { ad.renderUsers(); } catch (e) { /* admin UI chưa mở */ } }
        });
    }

    saveUsers() { /* dữ liệu người dùng nằm trên Firestore — giữ hàm để tương thích admin.js */ }

    getAllUsers() { return this.users; }

    getCurrentUser() { return this.currentUser; }

    isLoggedIn() { return this.currentUser !== null; }

    isAdmin() { return this.currentUser !== null && this.currentUser.role === 'admin'; }

    _cloud() {
        if (!window.netlabCloud) throw { code: 'cloud/not-ready', message: 'Đang kết nối máy chủ, thử lại sau vài giây.' };
        return window.netlabCloud;
    }

    async login(email, password) {
        const e = (email || '').trim();
        if (!e || !password) return { success: false, message: 'Vui lòng nhập email và mật khẩu!' };
        if (!e.includes('@') || e.endsWith('@')) return { success: false, message: 'Hãy đăng nhập bằng email (tài khoản cũ dạng tên đăng nhập đã ngừng dùng — vui lòng đăng ký lại bằng email).' };
        try {
            await this._cloud().signIn(e, password);
            return { success: true };
        } catch (err) {
            return { success: false, message: err.code === 'cloud/not-ready' ? err.message : window.netlabCloud.errVi(err) };
        }
    }

    async loginGoogle() {
        try {
            await this._cloud().signInGoogle();
            return { success: true };
        } catch (err) {
            return { success: false, message: err.code === 'cloud/not-ready' ? err.message : window.netlabCloud.errVi(err) };
        }
    }

    async register(name, email, password, confirmPassword) {
        const cleanName = (name || '').trim();
        const cleanEmail = (email || '').trim();
        if (cleanName.length < 2) return { success: false, message: 'Họ tên tối thiểu 2 ký tự!' };
        if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(cleanEmail)) return { success: false, message: 'Email không hợp lệ!' };
        if (!password || password.length < 6) return { success: false, message: 'Mật khẩu phải có tối thiểu 6 ký tự!' };
        if (password !== confirmPassword) return { success: false, message: 'Xác nhận mật khẩu không khớp!' };
        try {
            await this._cloud().signUp(cleanName, cleanEmail, password);
            return { success: true };
        } catch (err) {
            return { success: false, message: err.code === 'cloud/not-ready' ? err.message : window.netlabCloud.errVi(err) };
        }
    }

    async resetPassword(email) {
        const e = (email || '').trim();
        if (!e.includes('@')) return { success: false, message: 'Nhập email của bạn vào ô Email trước.' };
        try { await this._cloud().resetPassword(e); return { success: true }; } catch (err) { return { success: false, message: window.netlabCloud.errVi(err) }; }
    }

    async logout() {
        try { if (window.netlabCloud) await window.netlabCloud.signOut(); } catch (e) { console.warn('[auth] signOut', e); }
        this._setCurrent(null);
        location.reload();   // tải lại để các module đọc lại tiến độ (đã xoá khỏi máy)
    }

    _findUser(username) {
        const l = (username || '').toLowerCase();
        return this.users.find((u) => u.username === l || u.uid === username || (u.email || '').toLowerCase() === l);
    }

    updateUserPermissions(username, allowedSections, allowedSubjects, isApproved) {
        if (!this.isAdmin()) return { success: false, message: 'Chỉ quản trị viên được phân quyền!' };
        const u = this._findUser(username);
        if (!u) return { success: false, message: 'Không tìm thấy người dùng!' };
        u.allowedSections = allowedSections || [];
        u.allowedSubjects = allowedSubjects || [];
        u.isApproved = !!isApproved;
        window.netlabCloud.updateUser(u.uid, { allowedSections: u.allowedSections, allowedSubjects: u.allowedSubjects, isApproved: u.isApproved })
            .catch((e) => alert('Lưu phân quyền thất bại: ' + (e.code || e.message)));
        return { success: true };
    }

    deleteUser(username) {
        if (!this.isAdmin()) return { success: false, message: 'Chỉ quản trị viên được xoá tài khoản!' };
        const u = this._findUser(username);
        if (!u) return { success: false, message: 'Không tìm thấy người dùng!' };
        if (u.role === 'admin' || (u.email || '').toLowerCase() === window.netlabCloud.MASTER_EMAIL) {
            return { success: false, message: 'Không thể xoá tài khoản Quản trị viên!' };
        }
        window.netlabCloud.deleteUserDoc(u.uid).catch((e) => alert('Xoá thất bại: ' + (e.code || e.message)));
        this.users = this.users.filter((x) => x !== u);
        return { success: true };
    }

    /**
     * RBAC Permission Enforcement (giao diện). Dữ liệu tài khoản/tiến độ được bảo vệ bởi firestore.rules.
     */
    can(permission) {
        if (this.isAdmin()) return true;
        if (!this.isLoggedIn()) return false;
        const user = this.currentUser;
        if (!user || !user.isApproved || !user.allowedSections) return false;
        switch (permission) {
            case 'MANAGE_DATA': case 'CRUD_QUESTIONS': case 'CRUD_SUBJECTS': case 'EXPORT_IMPORT':
                return this.isAdmin();
            case 'QUIZ': case 'TAKE_FULL_EXAM': case 'CUSTOM_EXAM':
                return user.allowedSections.includes('tab-quiz');
            case 'RUNNER': case 'PLAY_RUNNER_BASIC': case 'PLAY_CYBER_GOD':
                return user.allowedSections.includes('tab-game');
            case 'BATTLE': case 'RANKED_1V1':
                return user.allowedSections.includes('tab-battle');
            case 'CTF':
                return user.allowedSections.includes('tab-ctf');
            case 'BANK': case 'VIEW_BANK':
                return user.allowedSections.includes('tab-bank');
            case 'FLASHCARD': case 'VIEW_FLASHCARD':
                return user.allowedSections.includes('tab-flashcard');
            case 'SAVE_HISTORY':
                return user.isApproved;
            default:
                return false;
        }
    }

    /**
     * Dynamic UI Filtering: Hides completely any unauthorized tabs or sections.
     * Leaves zero redundant elements on the screen.
     */
    applyPermissionsToUI(user) {
        const navTabsContainer = document.getElementById('main-nav-tabs');
        const tabs = document.querySelectorAll('.nav-tab');
        const sections = {
            'tab-quiz': document.getElementById('section-quiz'),
            'tab-game': document.getElementById('section-game'),
            'tab-battle': document.getElementById('section-battle'),
            'tab-ctf': document.getElementById('section-ctf'),
            'tab-vcs': document.getElementById('section-vcs'),
            'tab-logic': document.getElementById('section-logic'),
            'tab-bank': document.getElementById('section-bank'),
            'tab-flashcard': document.getElementById('section-flashcard')
        };
        const pendingView = document.getElementById('pending-permission-view');
        const subSelectorContainer = document.getElementById('global-subject-container');

        // Case 1: Master Admin (nvt5405@) -> Full Access
        if (user && user.role === 'admin') {
            if (pendingView) pendingView.classList.add('hidden');
            if (navTabsContainer) navTabsContainer.classList.remove('hidden');
            if (window.NetlabRouter) window.NetlabRouter.applyPermissions(null);
            else {
                if (subSelectorContainer) subSelectorContainer.classList.remove('hidden');
                tabs.forEach(t => t.classList.remove('hidden'));
            }
            if (window.subjectsManager) window.subjectsManager.filterAllowedSubjects(null);
            return;
        }

        // Case 2: Guest (Not logged in)
        if (!user) {
            if (pendingView) pendingView.classList.add('hidden');
            if (navTabsContainer) navTabsContainer.classList.remove('hidden');
            if (window.NetlabRouter) window.NetlabRouter.applyPermissions(null);
            else {
                if (subSelectorContainer) subSelectorContainer.classList.remove('hidden');
                tabs.forEach(t => t.classList.remove('hidden'));
            }
            if (window.subjectsManager) window.subjectsManager.filterAllowedSubjects(null);
            return;
        }

        // Case 3: Logged in Student / User
        const allowed = user.allowedSections || [];
        const isApproved = user.isApproved && allowed.length > 0;

        if (!isApproved) {
            // ZERO PERMISSIONS: Hide all nav tabs, subject selector, and all lab sections completely
            if (navTabsContainer) navTabsContainer.classList.add('hidden');
            if (subSelectorContainer) subSelectorContainer.classList.add('hidden');
            if (window.NetlabRouter) window.NetlabRouter.applyPermissions([]);
            Object.values(sections).forEach(s => {
                if (s) s.classList.add('hidden');
            });

            if (pendingView) {
                pendingView.classList.remove('hidden');
                const nameEl = document.getElementById('pending-user-name');
                if (nameEl) nameEl.textContent = user.name || user.username;

            }
            return;
        }

        // User has specific permissions: Show ONLY allowed tabs!
        if (pendingView) pendingView.classList.add('hidden');
        if (navTabsContainer) navTabsContainer.classList.remove('hidden');

        if (window.NetlabRouter) {
            window.NetlabRouter.applyPermissions(allowed);
        } else {
            if (subSelectorContainer) subSelectorContainer.classList.remove('hidden');
            let firstActiveTab = null;
            let currentActiveIsAllowed = false;

            tabs.forEach(t => {
                const target = t.dataset.target;
                const canAccess = allowed.includes(target);
                if (canAccess) {
                    t.classList.remove('hidden');
                    if (!firstActiveTab) firstActiveTab = t;
                    if (t.classList.contains('active')) currentActiveIsAllowed = true;
                } else {
                    t.classList.add('hidden');
                    t.classList.remove('active');
                    if (sections[target]) sections[target].classList.add('hidden');
                }
            });

            if (!currentActiveIsAllowed && firstActiveTab) {
                firstActiveTab.click();
            }
        }

        // Filter allowed subjects
        if (window.subjectsManager) {
            window.subjectsManager.filterAllowedSubjects(user.allowedSubjects);
        }
    }

    /**
     * Exam History Management for Logged in Users
     */
    saveExamResult(resultData) {
        if (!this.isLoggedIn()) return;

        const historyKey = `${this.STORAGE_KEY_HISTORY}_${this.currentUser.username}`;
        let history = [];
        try {
            const saved = localStorage.getItem(historyKey);
            if (saved) history = JSON.parse(saved);
        } catch (e) {
            history = [];
        }

        const entry = {
            id: Date.now(),
            date: new Date().toLocaleString('vi-VN'),
            subjectId: resultData.subjectId || (window.subjectsManager ? window.subjectsManager.getActiveSubjectId() : 'mmt'),
            subjectName: resultData.subjectName || (window.subjectsManager ? window.subjectsManager.getActiveSubject().name : 'Mạng Máy Tính'),
            score: resultData.score,
            totalScore: resultData.totalScore,
            percent: resultData.percent,
            correctCount: resultData.correctCount,
            totalCount: resultData.totalCount,
            timeSpent: resultData.timeSpent
        };

        history.unshift(entry);
        if (history.length > 50) history.pop();
        localStorage.setItem(historyKey, JSON.stringify(history));
    }

    getExamHistory() {
        if (!this.isLoggedIn()) return [];
        const historyKey = `${this.STORAGE_KEY_HISTORY}_${this.currentUser.username}`;
        try {
            const saved = localStorage.getItem(historyKey);
            return saved ? JSON.parse(saved) : [];
        } catch (e) {
            return [];
        }
    }

    onAuthChange(callback) {
        this.authListeners.push(callback);
    }

    notifyAuthChange() {
        this.updateHeaderUI();
        this.applyPermissionsToUI(this.currentUser);
        this.authListeners.forEach(cb => {
            try {
                cb(this.currentUser);
            } catch (e) {
                console.error('Auth listener error:', e);
            }
        });
    }

    // UI integration bindings
    bindUI() {
        // Elements in Header
        this.authBtn = document.getElementById('auth-action-btn');
        this.userBadge = document.getElementById('user-role-badge');
        this.adminBtn = document.getElementById('admin-panel-btn');

        // Modals
        this.authModal = document.getElementById('auth-modal');
        this.profileModal = document.getElementById('profile-modal');
        this.permissionModal = document.getElementById('permission-modal');
        this.adminModal = document.getElementById('admin-modal');

        // Tabs
        this.loginTab = document.getElementById('auth-tab-login');
        this.registerTab = document.getElementById('auth-tab-register');

        // Forms
        this.loginForm = document.getElementById('login-form');
        this.registerForm = document.getElementById('register-form');

        // Messages
        this.authMsg = document.getElementById('auth-error-msg');
        this.authSuccessMsg = document.getElementById('auth-success-msg');

        if (this.authBtn) {
            this.authBtn.addEventListener('click', () => {
                if (this.isLoggedIn()) {
                    this.openProfileModal();
                } else {
                    this.openAuthModal('login');
                }
            });
        }

        if (this.adminBtn) {
            this.adminBtn.addEventListener('click', () => {
                if (this.isAdmin()) {
                    this.openAdminModal();
                } else {
                    this.showPermissionGate('Yêu Cầu Quyền Quản Trị', 'Bạn phải đăng nhập bằng tài khoản Quản trị viên để truy cập chức năng này!');
                }
            });
        }

        // Tab switching in Auth Modal
        if (this.loginTab) {
            this.loginTab.addEventListener('click', () => this.switchAuthTab('login'));
        }
        if (this.registerTab) {
            this.registerTab.addEventListener('click', () => this.switchAuthTab('register'));
        }

        // Login Submit
        if (this.loginForm) {
            this.loginForm.addEventListener('submit', async (e) => {
                e.preventDefault();
                const u = document.getElementById('login-username').value;
                const p = document.getElementById('login-password').value;
                this.clearAuthError();
                
                const submitBtn = document.getElementById('login-submit-btn');
                if (submitBtn) {
                    submitBtn.disabled = true;
                    submitBtn.textContent = '⏳ Đang xác thực...';
                }

                try {
                    const res = await this.login(u, p);
                    if (res.success) {
                        this.closeAuthModal();
                        if (window.soundManager) window.soundManager.playCorrect();
                    } else {
                        this.showAuthError(res.message);
                        if (window.soundManager) window.soundManager.playWrong();
                    }
                } finally {
                    if (submitBtn) {
                        submitBtn.disabled = false;
                        submitBtn.textContent = '▶ Đăng Nhập';
                    }
                }
            });
        }

        // Register Submit
        if (this.registerForm) {
            this.registerForm.addEventListener('submit', async (e) => {
                e.preventDefault();
                const name = document.getElementById('reg-name').value;
                const p = document.getElementById('reg-password').value;
                const pConf = document.getElementById('reg-password-confirm') ? document.getElementById('reg-password-confirm').value : p;
                const email = document.getElementById('reg-email') ? document.getElementById('reg-email').value : '';
                this.clearAuthError();

                const submitBtn = document.getElementById('register-submit-btn');
                if (submitBtn) {
                    submitBtn.disabled = true;
                    submitBtn.textContent = '⏳ Đang tạo tài khoản...';
                }

                try {
                    const res = await this.register(name, email, p, pConf);
                    if (res.success) {
                        this.closeAuthModal();
                        if (window.soundManager) window.soundManager.playCorrect();
                    } else {
                        this.showAuthError(res.message);
                        if (window.soundManager) window.soundManager.playWrong();
                    }
                } finally {
                    if (submitBtn) {
                        submitBtn.disabled = false;
                        submitBtn.textContent = '✓ Đăng Ký Tài Khoản Mới';
                    }
                }
            });
        }

        // Logout in profile modal
        const logoutBtn = document.getElementById('profile-logout-btn');
        if (logoutBtn) {
            logoutBtn.addEventListener('click', () => {
                this.logout();
                this.closeProfileModal();
                if (window.soundManager) window.soundManager.playClick();
            });
        }

        // Logout in pending permission view
        const pendingLogoutBtn = document.getElementById('pending-logout-btn');
        if (pendingLogoutBtn) {
            pendingLogoutBtn.addEventListener('click', () => {
                this.logout();
                if (window.soundManager) window.soundManager.playClick();
            });
        }

        // Đăng nhập Google
        const gBtn = document.getElementById('auth-google-btn');
        if (gBtn) {
            gBtn.addEventListener('click', async () => {
                this.clearAuthError();
                gBtn.disabled = true;
                try {
                    const res = await this.loginGoogle();
                    if (res.success) { this.closeAuthModal(); if (window.soundManager) window.soundManager.playCorrect(); }
                    else this.showAuthError(res.message);
                } finally { gBtn.disabled = false; }
            });
        }

        // Quên mật khẩu
        const forgot = document.getElementById('auth-forgot-btn');
        if (forgot) {
            forgot.addEventListener('click', async () => {
                this.clearAuthError();
                const res = await this.resetPassword(document.getElementById('login-username').value);
                if (res.success) {
                    if (this.authSuccessMsg) { this.authSuccessMsg.textContent = 'Đã gửi email đặt lại mật khẩu — kiểm tra hộp thư (cả mục Spam).'; this.authSuccessMsg.classList.remove('hidden'); }
                } else this.showAuthError(res.message);
            });
        }

        // Close modal buttons
        document.querySelectorAll('.close-auth-modal').forEach(b => {
            b.addEventListener('click', () => this.closeAuthModal());
        });
        document.querySelectorAll('.close-profile-modal').forEach(b => {
            b.addEventListener('click', () => this.closeProfileModal());
        });
        document.querySelectorAll('.close-permission-modal').forEach(b => {
            b.addEventListener('click', () => this.closePermissionModal());
        });
        document.querySelectorAll('.close-admin-modal').forEach(b => {
            b.addEventListener('click', () => this.closeAdminModal());
        });

        // Permission modal CTA
        const permLoginBtn = document.getElementById('perm-login-cta-btn');
        if (permLoginBtn) {
            permLoginBtn.addEventListener('click', () => {
                this.closePermissionModal();
                this.openAuthModal('login');
            });
        }
    }

    updateHeaderUI() {
        if (!this.userBadge || !this.authBtn) return;

        if (this.currentUser) {
            const isAdm = this.currentUser.role === 'admin';
            // Header gọn: 1 nút tài khoản = chữ cái đầu + tên + vai trò (thay cho badge riêng).
            const firstName = (this.currentUser.name || '').split(' ')[0] || 'User';
            const role = isAdm ? ['Admin', 'nb-r-admin'] : (this.currentUser.isApproved ? ['Học viên', 'nb-r-ok'] : ['Chờ cấp quyền', 'nb-r-wait']);
            this.userBadge.className = 'hidden';
            this.authBtn.innerHTML = `
                <span class="nb-ava ${role[1]}">${window.escapeHTML(firstName.charAt(0).toUpperCase())}</span>
                <span class="hidden sm:flex flex-col items-start leading-tight"><span class="max-w-[110px] truncate font-bold text-slate-100">${window.escapeHTML(firstName)}</span><span class="nb-role ${role[1]}">${role[0]}</span></span>
            `;
            this.authBtn.className = 'nb-btn nb-acct';

            // Show admin button if admin
            if (this.adminBtn) {
                if (isAdm) {
                    this.adminBtn.classList.remove('hidden');
                } else {
                    this.adminBtn.classList.add('hidden');
                }
            }
        } else {
            // Guest mode
            this.userBadge.className = 'hidden';
            this.authBtn.innerHTML = `<i data-ic="user"></i><span class="hidden sm:inline font-semibold">Đăng nhập</span>`;
            this.authBtn.className = 'nb-btn nb-login';
            if (window.VcsIcons) window.VcsIcons.hydrate(this.authBtn);

            if (this.adminBtn) {
                this.adminBtn.classList.add('hidden');
            }
        }
    }

    openAuthModal(tab = 'login') {
        if (!this.authModal) return;
        this.clearAuthError();
        this.switchAuthTab(tab);
        this.authModal.classList.remove('hidden');
    }

    closeAuthModal() {
        if (this.authModal) this.authModal.classList.add('hidden');
    }

    switchAuthTab(tab) {
        const activeClass = 'flex-1 py-2 text-center text-xs font-bold border-b-2 border-cyan-400 text-cyan-400';
        const inactiveClass = 'flex-1 py-2 text-center text-xs font-semibold text-slate-400 hover:text-slate-200 border-b-2 border-transparent';

        if (this.loginTab) this.loginTab.className = (tab === 'login') ? activeClass : inactiveClass;
        if (this.registerTab) this.registerTab.className = (tab === 'register') ? activeClass : inactiveClass;

        if (this.loginForm) this.loginForm.classList.toggle('hidden', tab !== 'login');
        if (this.registerForm) this.registerForm.classList.toggle('hidden', tab !== 'register');

        this.clearAuthError();
    }

    showAuthError(msg) {
        if (this.authMsg) {
            this.authMsg.textContent = msg;
            this.authMsg.classList.remove('hidden');
        }
    }

    clearAuthError() {
        if (this.authMsg) {
            this.authMsg.textContent = '';
            this.authMsg.classList.add('hidden');
        }
        if (this.authSuccessMsg) {
            this.authSuccessMsg.textContent = '';
            this.authSuccessMsg.classList.add('hidden');
        }
    }

    syncText() {
        const m = { syncing: 'Đang đồng bộ tiến độ…', saving: 'Đang lưu lên tài khoản…', saved: 'Tiến độ đã đồng bộ theo tài khoản', error: 'Chưa đồng bộ được (mất mạng?) — sẽ thử lại' };
        return '☁ ' + (m[this.syncState] || 'Tiến độ đồng bộ theo tài khoản');
    }

    openProfileModal() {
        if (!this.profileModal || !this.currentUser) return;
        
        const avatarEl = document.getElementById('profile-avatar');
        const nameEl = document.getElementById('profile-name');
        const roleEl = document.getElementById('profile-role');
        const usernameEl = document.getElementById('profile-username');
        const emailEl = document.getElementById('profile-email');
        const joinedEl = document.getElementById('profile-joined');
        const historyList = document.getElementById('profile-history-list');

        if (avatarEl) avatarEl.textContent = (this.currentUser.name || '?').trim().charAt(0).toUpperCase();
        if (nameEl) nameEl.textContent = this.currentUser.name;
        if (usernameEl) usernameEl.textContent = this.syncText();
        if (emailEl) emailEl.textContent = this.currentUser.email || 'Chưa cập nhật';
        if (joinedEl) joinedEl.textContent = `Tham gia: ${this.currentUser.joinedAt || '2026'}`;
        if (roleEl) {
            if (this.currentUser.role === 'admin') {
                roleEl.textContent = '👑 Quản Trị Viên Toàn Quyền';
                roleEl.className = 'text-amber-400 font-bold';
            } else if (this.currentUser.isApproved) {
                const count = (this.currentUser.allowedSections || []).length;
                roleEl.textContent = `🎓 Học Viên Được Cấp Quyền (${count} mục)`;
                roleEl.className = 'text-emerald-400 font-bold';
            } else {
                roleEl.textContent = '🔒 Chưa Được Cấp Quyền (Chờ Phê Duyệt)';
                roleEl.className = 'text-rose-400 font-bold';
            }
        }

        // Render history with XSS escaping
        const history = this.getExamHistory();
        if (historyList) {
            if (history.length === 0) {
                historyList.innerHTML = `<div class="p-4 text-center text-xs text-slate-500">Chưa có bài thi nào được ghi lại.</div>`;
            } else {
                historyList.innerHTML = history.slice(0, 10).map(h => `
                    <div class="bg-slate-900/60 p-3 rounded-xl border border-slate-800 flex items-center justify-between text-xs">
                        <div>
                            <div class="font-bold text-slate-200">${window.escapeHTML(h.subjectName)}</div>
                            <div class="text-[11px] text-slate-400 font-mono">${window.escapeHTML(h.date)} • ${window.escapeHTML(h.timeSpent || '0m')}</div>
                        </div>
                        <div class="text-right">
                            <div class="text-sm font-black ${h.percent >= 80 ? 'text-emerald-400' : (h.percent >= 50 ? 'text-amber-400' : 'text-rose-400')}">${Number(h.percent) || 0}%</div>
                            <div class="text-[11px] text-slate-400">${Number(h.correctCount) || 0}/${Number(h.totalCount) || 0} câu</div>
                        </div>
                    </div>
                `).join('');
            }
        }

        this.profileModal.classList.remove('hidden');
    }

    closeProfileModal() {
        if (this.profileModal) this.profileModal.classList.add('hidden');
    }

    showPermissionGate(title, message) {
        if (!this.permissionModal) return;
        const tEl = document.getElementById('perm-modal-title');
        const mEl = document.getElementById('perm-modal-msg');
        if (tEl) tEl.textContent = title;
        if (mEl) mEl.textContent = message;
        this.permissionModal.classList.remove('hidden');
        if (window.soundManager) window.soundManager.playAlarm();
    }

    closePermissionModal() {
        if (this.permissionModal) this.permissionModal.classList.add('hidden');
    }

    openAdminModal() {
        if (!this.adminModal || !this.isAdmin()) return;
        this.adminModal.classList.remove('hidden');
        if (window.adminDashboard) {
            window.adminDashboard.render();
        }
    }

    closeAdminModal() {
        if (this.adminModal) this.adminModal.classList.add('hidden');
    }
}

window.authManager = new AuthManager();
