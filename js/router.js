/**
 * NETLAB Hash Router & 5-Pillar Contextual Navigation
 *
 * Cấu trúc Route (tương thích 100% GitHub Pages static hosting):
 *  - Tổng quan      : #/dashboard
 *  - Lý thuyết      : #/theory/crypto | #/theory/bank | #/theory/flashcards
 *  - Thực hành Lab  : #/lab/ctf
 *  - Thi thử        : #/exam/vcs | #/exam/logic | #/exam/quiz
 *  - Đấu trường     : #/arena/runner | #/arena/battle
 */
(function () {
    'use strict';

    const GROUPS = [
        { id: 'dashboard', label: 'Tổng quan', icon: 'grid', defaultPath: '/dashboard' },
        { id: 'theory', label: 'Lý thuyết', icon: 'book', defaultPath: '/theory/crypto' },
        { id: 'lab', label: 'Thực hành Lab', icon: 'flag', defaultPath: '/lab/ctf' },
        { id: 'exam', label: 'Thi thử', icon: 'shield', defaultPath: '/exam/vcs' },
        { id: 'arena', label: 'Đấu trường', icon: 'swords', defaultPath: '/arena/runner' },
        { id: 'plan', label: 'Plan', icon: 'grid', defaultPath: '/plan' }
    ];

    const ROUTES = [
        {
            path: '/dashboard',
            group: 'dashboard',
            tabId: 'tab-dashboard',
            sectionId: 'section-dashboard',
            label: 'Tổng quan',
            icon: 'grid',
            needsSubject: true
        },
        {
            path: '/plan',
            group: 'plan',
            tabId: 'tab-plan',
            sectionId: 'section-plan',
            label: 'Kế hoạch Nghiên cứu',
            icon: 'grid',
            needsSubject: false
        },
        {
            path: '/theory/crypto',
            group: 'theory',
            tabId: 'tab-crypto',
            sectionId: 'section-crypto',
            label: 'Lý thuyết Mật mã',
            icon: 'lock',
            needsSubject: false
        },
        {
            path: '/theory/bank',
            group: 'theory',
            tabId: 'tab-bank',
            sectionId: 'section-bank',
            label: 'Ngân Hàng',
            labelId: 'nav-bank-label',
            icon: 'layers',
            needsSubject: true
        },
        {
            path: '/theory/flashcards',
            group: 'theory',
            tabId: 'tab-flashcard',
            sectionId: 'section-flashcard',
            label: 'Flashcards',
            icon: 'zap',
            needsSubject: true
        },
        {
            path: '/lab/ctf',
            group: 'lab',
            tabId: 'tab-ctf',
            sectionId: 'section-ctf',
            label: 'CTF & Docker Lab',
            icon: 'flag',
            needsSubject: false
        },
        {
            path: '/exam/vcs',
            group: 'exam',
            tabId: 'tab-vcs',
            sectionId: 'section-vcs',
            label: 'Thi VCS',
            icon: 'shield',
            needsSubject: false
        },
        {
            path: '/exam/logic',
            group: 'exam',
            tabId: 'tab-logic',
            sectionId: 'section-logic',
            label: 'Thi Logic / IQ',
            icon: 'cpu',
            needsSubject: false
        },
        {
            path: '/exam/quiz',
            group: 'exam',
            tabId: 'tab-quiz',
            sectionId: 'section-quiz',
            label: 'Luyện Thi Trắc Nghiệm',
            icon: 'pen',
            needsSubject: true
        },
        {
            path: '/arena/runner',
            group: 'arena',
            tabId: 'tab-game',
            sectionId: 'section-game',
            label: 'Cyber Runner',
            icon: 'gamepad',
            needsSubject: true
        },
        {
            path: '/arena/battle',
            group: 'arena',
            tabId: 'tab-battle',
            sectionId: 'section-battle',
            label: 'Đấu 1v1',
            icon: 'swords',
            needsSubject: true
        }
    ];

    const byPath = Object.create(null);
    const byTab = Object.create(null);
    const byGroup = Object.create(null);
    GROUPS.forEach((g) => { byGroup[g.id] = []; });
    ROUTES.forEach((r) => {
        byPath[r.path] = r;
        byTab[r.tabId] = r;
        if (byGroup[r.group]) byGroup[r.group].push(r);
    });

    // Remember last visited sub-route per group for smooth navigation
    const lastByGroup = Object.create(null);
    let allowedTabs = null; // null = unrestricted (guest or admin)
    let currentRoute = null;
    let enterHandler = null;
    let bankLabelText = 'Ngân Hàng';
    let initialized = false;

    function normalizePath(raw) {
        if (!raw) return '';
        let p = String(raw).trim();
        if (p.startsWith('#')) p = p.slice(1);
        if (!p.startsWith('/')) p = '/' + p;
        p = p.replace(/\/+$/, '') || '/dashboard';
        return p;
    }

    function isAllowed(route) {
        if (!route) return false;
        if (allowedTabs === null) return true;
        return allowedTabs.includes(route.tabId);
    }

    function firstAllowedInGroup(groupId) {
        const list = byGroup[groupId] || [];
        const remembered = lastByGroup[groupId];
        if (remembered && isAllowed(remembered)) return remembered;
        return list.find(isAllowed) || null;
    }

    function firstAllowedOverall() {
        return ROUTES.find(isAllowed) || ROUTES[0];
    }

    function resolveTarget(input) {
        if (!input) return null;
        if (byTab[input]) return byTab[input];
        const norm = normalizePath(input);
        if (byPath[norm]) return byPath[norm];
        // Group shortcut e.g. /exam -> default exam route
        const groupId = norm.slice(1);
        if (byGroup[groupId]) return firstAllowedInGroup(groupId);
        return null;
    }

    function iconHtml(name) {
        if (window.VcsIcons && typeof window.VcsIcons.svg === 'function') {
            return window.VcsIcons.svg(name);
        }
        return `<i data-ic="${name}"></i>`;
    }

    function syncTopNav() {
        const nav = document.getElementById('main-nav-tabs');
        if (!nav) return;
        nav.querySelectorAll('.nav-group-btn').forEach((btn) => {
            const gid = btn.dataset.group;
            const visible = (byGroup[gid] || []).some(isAllowed);
            btn.classList.toggle('hidden', !visible);
            btn.classList.toggle('active', !!(currentRoute && currentRoute.group === gid));
        });
    }

    function renderSubBar() {
        const bar = document.getElementById('route-subnav');
        if (!bar || !currentRoute) return;

        // Preserve dynamic bank label text before re-rendering
        const existingBank = document.getElementById('nav-bank-label');
        if (existingBank && existingBank.textContent.trim()) {
            bankLabelText = existingBank.textContent.trim();
        }

        const group = GROUPS.find((g) => g.id === currentRoute.group);
        const siblings = (byGroup[currentRoute.group] || []).filter(isAllowed);

        if (siblings.length <= 1) {
            bar.classList.add('hidden');
            bar.innerHTML = '';
            return;
        }

        const pills = siblings.map((r) => {
            const active = r.path === currentRoute.path;
            const lbl = r.labelId === 'nav-bank-label' ? bankLabelText : r.label;
            const spanAttr = r.labelId ? ` id="${r.labelId}"` : '';
            return `<button type="button" class="nb-subtab${active ? ' active' : ''}" data-route="${r.path}" data-target="${r.tabId}">
                ${iconHtml(r.icon)}<span${spanAttr}>${lbl}</span>
            </button>`;
        }).join('');

        bar.innerHTML = `
            <div class="nb-subnav-pills no-scrollbar">${pills}</div>
            <div class="nb-breadcrumb" aria-label="Đường dẫn hiện tại">
                <span class="nb-bc-grp">${group ? group.label : ''}</span>
                <span class="nb-bc-sep">/</span>
                <span class="nb-bc-cur">${currentRoute.label}</span>
                <span class="nb-bc-hash">#${currentRoute.path}</span>
            </div>
        `;
        bar.classList.remove('hidden');
    }

    function syncSubjectVisibility() {
        const subWrap = document.getElementById('global-subject-container');
        if (!subWrap || !currentRoute) return;
        const pending = document.getElementById('pending-permission-view');
        if (pending && !pending.classList.contains('hidden')) {
            subWrap.classList.add('hidden');
            return;
        }
        subWrap.classList.toggle('hidden', !currentRoute.needsSubject);
    }

    function activateRoute(route, options) {
        const opts = options || {};
        if (!route) route = firstAllowedOverall();
        if (!isAllowed(route)) route = firstAllowedOverall();

        const targetHash = '#' + route.path;
        if (opts.updateHash !== false && window.location.hash !== targetHash) {
            if (opts.replace) {
                window.history.replaceState(null, '', targetHash);
            } else {
                window.location.hash = targetHash;
                // hashchange will call activateRoute again if we return here
                return;
            }
        }

        currentRoute = route;
        lastByGroup[route.group] = route;

        // Toggle section visibility
        ROUTES.forEach((r) => {
            const sec = document.getElementById(r.sectionId);
            if (!sec) return;
            if (r.sectionId === route.sectionId) sec.classList.remove('hidden');
            else sec.classList.add('hidden');
        });

        // Update nav UI, sub-bar, subject selector, and document title
        syncTopNav();
        renderSubBar();
        syncSubjectVisibility();
        document.title = `${route.label} – NETLAB`;

        // Trigger lazy module renders
        if (route.tabId === 'tab-vcs' && window.vcsExam && typeof window.vcsExam.init === 'function') {
            window.vcsExam.init();
        }
        if (typeof enterHandler === 'function') {
            enterHandler(route);
        }
    }

    function navigate(pathOrTab, opts) {
        const route = resolveTarget(pathOrTab) || firstAllowedOverall();
        activateRoute(route, Object.assign({ updateHash: true }, opts));
    }

    function onHashChange() {
        const raw = window.location.hash;
        const route = resolveTarget(raw);
        if (!route) {
            activateRoute(firstAllowedOverall(), { replace: true });
            return;
        }
        activateRoute(route, { updateHash: false });
    }

    function applyPermissions(allowed) {
        // allowed === null -> full access (admin or guest)
        // allowed === []   -> zero access (handled by auth pending view)
        allowedTabs = Array.isArray(allowed) ? allowed.slice() : null;
        if (allowedTabs && allowedTabs.length === 0) {
            const bar = document.getElementById('route-subnav');
            if (bar) bar.classList.add('hidden');
            return;
        }
        syncTopNav();
        if (currentRoute && !isAllowed(currentRoute)) {
            activateRoute(firstAllowedOverall(), { replace: true });
        } else if (currentRoute) {
            renderSubBar();
            syncSubjectVisibility();
        }
    }

    function bindEvents() {
        const nav = document.getElementById('main-nav-tabs');
        if (nav && !nav.dataset.routerBound) {
            nav.dataset.routerBound = '1';
            nav.addEventListener('click', (e) => {
                const btn = e.target.closest('.nav-group-btn');
                if (!btn) return;
                if (window.soundManager) window.soundManager.playClick();
                const gid = btn.dataset.group;
                const target = firstAllowedInGroup(gid);
                if (target) navigate(target.path);
            });
        }

        const sub = document.getElementById('route-subnav');
        if (sub && !sub.dataset.routerBound) {
            sub.dataset.routerBound = '1';
            sub.addEventListener('click', (e) => {
                const btn = e.target.closest('.nb-subtab');
                if (!btn) return;
                if (window.soundManager) window.soundManager.playClick();
                navigate(btn.dataset.route || btn.dataset.target);
            });
        }

        window.addEventListener('hashchange', onHashChange);
    }

    function init(onEnter) {
        enterHandler = onEnter || null;
        if (!initialized) {
            initialized = true;
            bindEvents();
        }
        const initial = resolveTarget(window.location.hash);
        if (initial) {
            activateRoute(initial, { updateHash: false });
        } else {
            activateRoute(firstAllowedOverall(), { replace: true });
        }
    }

    window.NetlabRouter = {
        GROUPS,
        ROUTES,
        init,
        navigate,
        applyPermissions,
        getCurrentRoute: () => currentRoute,
        getRouteByTab: (tabId) => byTab[tabId] || null,
        setBankLabel: (text) => {
            bankLabelText = text;
            const el = document.getElementById('nav-bank-label');
            if (el) el.textContent = text;
        }
    };
})();
