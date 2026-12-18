/**
 * Main Application Controller
 * Handles Multi-Subject Routing, Navigation, Question Bank, Flashcards, and Auth Integration
 */

document.addEventListener('DOMContentLoaded', () => {
    // Shared state variables
    let flashcardIdx = 0;
    let flashcardList = [];

    // 1. Initialize Interactive Network Background
    if (document.getElementById('network-canvas')) {
        new NetworkBackground('network-canvas');
    }

    // 2. Multi-Subject Setup
    const subSelector = document.getElementById('global-subject-selector');
    const headerIcon = document.getElementById('header-subject-icon');
    const headerTitle = document.getElementById('header-subject-title');
    const headerCode = document.getElementById('header-subject-code');
    const navBankLabel = document.getElementById('nav-bank-label');

    // Stateful Question Bank state (prevents stale closures & 2000+ DOM node freeze)
    const bankState = {
        questions: [],
        subject: null,
        filtered: [],
        page: 1,
        pageSize: 30,
        searchTimer: null
    };

    function populateSubjectSelector() {
        if (!subSelector || !window.subjectsManager) return;
        const subs = window.subjectsManager.getAllSubjects();
        const activeId = window.subjectsManager.getActiveSubjectId();

        subSelector.innerHTML = subs.map(s => {
            const count = window.subjectsManager.getQuestions(s.id).length;
            return `
                <option value="${s.id}" ${s.id === activeId ? 'selected' : ''}>
                    ${s.shortName || s.name} (${count})
                </option>
            `;
        }).join('');
    }

    function syncActiveSubject(sub, questions) {
        if (!sub) return;

        // Update Header Branding (concise)
        if (headerIcon) headerIcon.textContent = sub.icon || '🌐';
        if (headerTitle) headerTitle.textContent = `NETLAB • ${(sub.shortName || sub.name).toUpperCase()}`;
        if (headerCode) headerCode.textContent = sub.code || 'SUB101';
        if (navBankLabel) navBankLabel.textContent = `Ngân Hàng (${questions.length})`;

        const bankTitle = document.getElementById('bank-subject-title');
        if (bankTitle) bankTitle.textContent = `NGÂN HÀNG ${questions.length} CÂU HỎI • ${sub.name.toUpperCase()}`;

        const fcTitle = document.getElementById('fc-subject-title');
        if (fcTitle) fcTitle.textContent = `FLASHCARDS • ${(sub.shortName || sub.name).toUpperCase()}`;

        // Pass questions to all engines
        if (window.quizEngine) {
            window.quizEngine.setQuestions(questions, sub);
        }
        if (window.cyberRunnerGame) {
            window.cyberRunnerGame.setQuestions(questions);
        }
        if (window.battleEngine) {
            window.battleEngine.setQuestions(questions);
        }

        // Update bank & flashcards state (reset bank page to 1)
        bankState.page = 1;
        renderQuestionBank(questions, sub);
        initFlashcards(questions, sub);
    }

    populateSubjectSelector();

    if (subSelector) {
        subSelector.addEventListener('change', (e) => {
            const newSubId = e.target.value;
            window.soundManager.playClick();
            window.subjectsManager.setActiveSubject(newSubId);
        });
    }

    // Listen to subject changes
    if (window.subjectsManager) {
        window.subjectsManager.onSubjectChange((sub, questions) => {
            populateSubjectSelector();
            syncActiveSubject(sub, questions);
        });

        // Initial sync
        const activeSub = window.subjectsManager.getActiveSubject();
        const initialQuestions = window.subjectsManager.getQuestions();
        syncActiveSubject(activeSub, initialQuestions);
    }

    // Listen to Auth state changes
    if (window.authManager) {
        window.authManager.onAuthChange((user) => {
            const guestHint = document.getElementById('guest-count-hint');
            if (guestHint) {
                guestHint.classList.toggle('hidden', !!user);
            }
            // Apply granular permissions to UI
            window.authManager.applyPermissionsToUI(user);

            // Re-render bank to toggle admin edit buttons if applicable
            const activeQuestions = window.subjectsManager ? window.subjectsManager.getQuestions() : [];
            const activeSub = window.subjectsManager ? window.subjectsManager.getActiveSubject() : null;
            renderQuestionBank(activeQuestions, activeSub);
        });

        // Initial permissions sync
        window.authManager.applyPermissionsToUI(window.authManager.getCurrentUser());
    }

    // 3. Navigation Tabs
    const tabs = document.querySelectorAll('.nav-tab');
    const sections = {
        'tab-dashboard': document.getElementById('section-dashboard'),
        'tab-quiz': document.getElementById('section-quiz'),
        'tab-game': document.getElementById('section-game'),
        'tab-battle': document.getElementById('section-battle'),
        'tab-ctf': document.getElementById('section-ctf'),
        'tab-vcs': document.getElementById('section-vcs'),
        'tab-logic': document.getElementById('section-logic'),
        'tab-crypto': document.getElementById('section-crypto'),
        'tab-bank': document.getElementById('section-bank'),
        'tab-flashcard': document.getElementById('section-flashcard')
    };

    tabs.forEach(tab => {
        tab.addEventListener('click', () => {
            const targetId = tab.dataset.target;
            window.soundManager.playClick();

            tabs.forEach(t => t.classList.remove('active'));
            tab.classList.add('active');

            // Dashboard: render + ghi nhận hoạt động + bật tự cập nhật
            if (window.NetlabActivity) window.NetlabActivity.ping();
            if (targetId === 'tab-dashboard' && window.Dashboard) {
                window.Dashboard.render();
                window.Dashboard.startAuto();
            }
            if (targetId === 'tab-crypto' && window.CryptoTheory) {
                window.CryptoTheory.render();
            }
            if (targetId === 'tab-logic' && window.LogicExam) {
                window.LogicExam.render();
            }

            Object.keys(sections).forEach(key => {
                if (sections[key]) {
                    if (key === targetId) sections[key].classList.remove('hidden');
                    else sections[key].classList.add('hidden');
                }
            });

            // If switching to game, enable full-width mode and trigger resize
            if (targetId === 'tab-game') {
                document.body.classList.add('game-view-active');
                if (window.cyberRunnerGame) {
                    window.cyberRunnerGame.resize();
                }
            } else {
                document.body.classList.remove('game-view-active');
                if (window.cyberRunnerGame && window.cyberRunnerGame.state === 'running') {
                    window.cyberRunnerGame.pauseGame();
                }
            }

            // If switching to bank or flashcards, ensure synced
            const activeQ = window.subjectsManager ? window.subjectsManager.getQuestions() : [];
            const activeSub = window.subjectsManager ? window.subjectsManager.getActiveSubject() : null;
            if (targetId === 'tab-bank') {
                renderQuestionBank(activeQ, activeSub);
            }
            if (targetId === 'tab-flashcard') {
                initFlashcards(activeQ, activeSub);
            }
        });
    });

    // 4. Sound Mute Toggle Button (Always compact icon-only)
    const soundToggleBtn = document.getElementById('sound-toggle-btn');
    const updateSoundIcon = () => {
        if (!soundToggleBtn) return;
        const isMuted = window.soundManager.muted;
        soundToggleBtn.textContent = isMuted ? '🔇' : '🔊';
        soundToggleBtn.title = isMuted ? 'Âm thanh: Đang tắt (bấm để bật)' : 'Âm thanh: Đang bật (bấm để tắt)';
        soundToggleBtn.classList.toggle('opacity-60', isMuted);
    };
    updateSoundIcon();

    if (soundToggleBtn) {
        soundToggleBtn.addEventListener('click', () => {
            window.soundManager.toggleMute();
            updateSoundIcon();
            if (!window.soundManager.muted) window.soundManager.playClick();
        });
    }

    // 5. Question Bank Explorer (Paginated, Debounced, Multi-Subject Safe)
    function renderPaginationBar(container, totalItems, totalPages) {
        if (!container) return;
        if (totalItems <= bankState.pageSize) {
            container.classList.add('hidden');
            container.innerHTML = '';
            return;
        }
        container.classList.remove('hidden');
        const start = (bankState.page - 1) * bankState.pageSize + 1;
        const end = Math.min(bankState.page * bankState.pageSize, totalItems);
        container.innerHTML = `
            <span class="text-slate-400">Hiển thị <strong class="text-slate-200">${start}–${end}</strong> / ${totalItems} câu</span>
            <div class="flex items-center gap-1.5">
                <button type="button" class="bank-prev-page btn-secondary py-1 px-2.5 text-xs rounded-lg ${bankState.page <= 1 ? 'opacity-40 pointer-events-none' : ''}">← Trước</button>
                <span class="px-2.5 py-1 rounded-lg bg-slate-900 border border-slate-800 font-mono text-cyan-300 font-bold">${bankState.page} / ${totalPages}</span>
                <button type="button" class="bank-next-page btn-secondary py-1 px-2.5 text-xs rounded-lg ${bankState.page >= totalPages ? 'opacity-40 pointer-events-none' : ''}">Tiếp →</button>
            </div>
        `;
        const prevBtn = container.querySelector('.bank-prev-page');
        const nextBtn = container.querySelector('.bank-next-page');
        if (prevBtn) {
            prevBtn.addEventListener('click', () => {
                if (bankState.page > 1) {
                    bankState.page--;
                    renderBankPage();
                    document.getElementById('section-bank')?.scrollIntoView({ behavior: 'smooth', block: 'start' });
                }
            });
        }
        if (nextBtn) {
            nextBtn.addEventListener('click', () => {
                if (bankState.page < totalPages) {
                    bankState.page++;
                    renderBankPage();
                    document.getElementById('section-bank')?.scrollIntoView({ behavior: 'smooth', block: 'start' });
                }
            });
        }
    }

    function renderBankPage() {
        const bankList = document.getElementById('bank-list');
        const showAnswersCheck = document.getElementById('bank-show-answers');
        const countBadge = document.getElementById('bank-count-badge');
        const topPag = document.getElementById('bank-pagination-top');
        const botPag = document.getElementById('bank-pagination-bottom');
        if (!bankList) return;

        const filtered = bankState.filtered;
        const total = bankState.questions.length;
        if (countBadge) countBadge.textContent = `${filtered.length} / ${total} câu`;

        const showAnswers = showAnswersCheck ? showAnswersCheck.checked : true;
        const totalPages = Math.max(1, Math.ceil(filtered.length / bankState.pageSize));
        if (bankState.page > totalPages) bankState.page = totalPages;

        renderPaginationBar(topPag, filtered.length, totalPages);
        renderPaginationBar(botPag, filtered.length, totalPages);

        bankList.innerHTML = '';

        if (filtered.length === 0) {
            bankList.innerHTML = `<div class="p-8 text-center text-slate-500 glass-card">Không có câu hỏi nào khớp với tìm kiếm.</div>`;
            return;
        }

        const startIdx = (bankState.page - 1) * bankState.pageSize;
        const pageItems = filtered.slice(startIdx, startIdx + bankState.pageSize);
        const isAdmin = window.authManager && window.authManager.isAdmin();

        const frag = document.createDocumentFragment();
        pageItems.forEach((q) => {
            const card = document.createElement('div');
            card.className = 'glass-card p-3.5 sm:p-4 hover:border-cyan-500/40 transition duration-200 border-slate-800';

            const correctStr = q.type === 'fill' ? (q.correctAnswers || []).join('; ') : (q.correctAnswers || []).join(', ');
            let optionsHtml = '';
            if (q.type === 'fill') {
                optionsHtml = `<div class="text-xs text-amber-300/80 mb-2 font-mono">Dạng câu hỏi: Điền thông số (${(q.correctAnswers || []).length} mục)</div>`;
            } else if (q.options && q.options.length > 0) {
                optionsHtml = `<div class="grid grid-cols-1 md:grid-cols-2 gap-2 my-2 text-xs sm:text-sm text-slate-300">
                    ${q.options.map(opt => {
                        const isCorrect = (q.correctAnswers || []).some(a => opt.startsWith(a));
                        const highlight = (showAnswers && isCorrect) ? 'text-emerald-400 font-bold bg-emerald-950/30 border border-emerald-500/40' : 'bg-slate-900/40 border border-slate-800';
                        const formattedOpt = window.formatQuestionText ? window.formatQuestionText(opt) : window.escapeHTML(opt);
                        return `<div class="p-2.5 rounded-lg overflow-x-auto ${highlight}">${formattedOpt}</div>`;
                    }).join('')}
                </div>`;
            }

            card.innerHTML = `
                <div class="flex flex-wrap justify-between items-center gap-2 mb-2">
                    <div class="flex flex-wrap items-center gap-1.5">
                        <span class="px-2 py-0.5 rounded text-[11px] font-mono font-bold bg-cyan-950/80 text-cyan-300 border border-cyan-800/60">#${q.id}</span>
                        <span class="px-2 py-0.5 rounded text-[11px] bg-slate-800 text-slate-300">Chương ${q.chapterId}</span>
                        <span class="text-xs font-semibold text-indigo-300">${window.escapeHTML(q.topic || '')}</span>
                        <span class="px-2 py-0.5 rounded text-[11px] bg-slate-800 text-slate-400">${window.escapeHTML(q.level || 'Thông hiểu')}</span>
                    </div>
                    <div class="flex items-center gap-1.5">
                        <span class="px-2 py-0.5 rounded text-[11px] bg-slate-800 text-slate-400">${q.score || 1}đ</span>
                        ${isAdmin ? `
                            <button class="admin-bank-edit-btn px-2 py-0.5 text-xs rounded bg-slate-800 hover:bg-slate-700 text-cyan-300 border border-slate-700" data-id="${q.id}">✏️</button>
                            <button class="admin-bank-delete-btn px-2 py-0.5 text-xs rounded bg-rose-950/60 hover:bg-rose-900 text-rose-300 border border-rose-800/60" data-id="${q.id}">🗑️</button>
                        ` : ''}
                    </div>
                </div>
                <div class="font-medium text-sm sm:text-base text-slate-100 my-2">${window.formatQuestionText(q.question)}</div>
                ${optionsHtml}
                ${showAnswers ? `
                    <div class="mt-2.5 pt-2.5 border-t border-slate-800 text-xs space-y-1.5">
                        <div><strong class="text-emerald-400">Đáp án đúng:</strong> <span class="font-bold text-cyan-300">${window.escapeHTML(correctStr)}</span></div>
                        <div class="text-slate-300 p-2.5 rounded-lg bg-slate-900/70 border border-slate-800/80 leading-relaxed">
                            💡 <strong class="text-amber-400">Giải thích:</strong><br>${window.formatExplanation ? window.formatExplanation(q.explanation) : window.escapeHTML(q.explanation || '')}
                        </div>
                    </div>
                ` : ''}
            `;

            if (isAdmin) {
                const editBtn = card.querySelector('.admin-bank-edit-btn');
                const delBtn = card.querySelector('.admin-bank-delete-btn');
                if (editBtn) {
                    editBtn.addEventListener('click', () => {
                        if (window.adminDashboard) {
                            window.authManager.openAdminModal();
                            window.adminDashboard.openQuestionForm(q.id);
                        }
                    });
                }
                if (delBtn) {
                    delBtn.addEventListener('click', () => {
                        if (confirm(`Bạn có chắc chắn muốn xóa câu hỏi #${q.id}?`)) {
                            const subId = window.subjectsManager.getActiveSubjectId();
                            window.subjectsManager.deleteQuestion(subId, q.id);
                            if (window.soundManager) window.soundManager.playWrong();
                        }
                    });
                }
            }

            frag.appendChild(card);
        });
        bankList.appendChild(frag);
    }

    function applyBankFilter(resetPage = true) {
        const searchInput = document.getElementById('bank-search');
        const chapterFilter = document.getElementById('bank-chapter-filter');
        const levelFilter = document.getElementById('bank-level-filter');

        const term = (searchInput ? searchInput.value : '').toLowerCase().trim();
        const chVal = chapterFilter ? chapterFilter.value : 'all';
        const lvlVal = levelFilter ? levelFilter.value : 'all';

        bankState.filtered = bankState.questions.filter(q => {
            if (chVal !== 'all' && q.chapterId !== parseInt(chVal)) return false;
            if (lvlVal !== 'all' && q.level !== lvlVal) return false;
            if (term) {
                const matchQ = (q.question || '').toLowerCase().includes(term);
                const matchTopic = q.topic ? q.topic.toLowerCase().includes(term) : false;
                const matchOpts = q.options ? q.options.some(o => o.toLowerCase().includes(term)) : false;
                if (!matchQ && !matchTopic && !matchOpts) return false;
            }
            return true;
        });

        if (resetPage) bankState.page = 1;
        renderBankPage();
    }

    function renderQuestionBank(questions, currentSubject) {
        bankState.questions = questions || [];
        bankState.subject = currentSubject;

        const searchInput = document.getElementById('bank-search');
        const chapterFilter = document.getElementById('bank-chapter-filter');
        const levelFilter = document.getElementById('bank-level-filter');
        const showAnswersCheck = document.getElementById('bank-show-answers');
        const sectionBank = document.getElementById('section-bank');

        // Populate chapter filter based on current subject
        if (chapterFilter && currentSubject && currentSubject.chapters) {
            const currentVal = chapterFilter.value;
            let html = '<option value="all">Tất cả các chương</option>';
            currentSubject.chapters.forEach(c => {
                html += `<option value="${c.id}" ${currentVal === String(c.id) ? 'selected' : ''}>Chương ${c.id}: ${(c.name.split(':')[1] || c.name).trim()}</option>`;
            });
            chapterFilter.innerHTML = html;
        }

        if (searchInput && !searchInput.dataset.bound) {
            searchInput.dataset.bound = 'true';
            searchInput.addEventListener('input', () => {
                clearTimeout(bankState.searchTimer);
                bankState.searchTimer = setTimeout(() => applyBankFilter(true), 200);
            });
        }
        if (chapterFilter && !chapterFilter.dataset.bound) {
            chapterFilter.dataset.bound = 'true';
            chapterFilter.addEventListener('change', () => applyBankFilter(true));
        }
        if (levelFilter && !levelFilter.dataset.bound) {
            levelFilter.dataset.bound = 'true';
            levelFilter.addEventListener('change', () => applyBankFilter(true));
        }
        if (showAnswersCheck && !showAnswersCheck.dataset.bound) {
            showAnswersCheck.dataset.bound = 'true';
            showAnswersCheck.addEventListener('change', () => renderBankPage());
        }

        // Lazy-render only when Question Bank tab is currently visible
        if (sectionBank && !sectionBank.classList.contains('hidden')) {
            applyBankFilter(false);
        } else {
            const countBadge = document.getElementById('bank-count-badge');
            if (countBadge) countBadge.textContent = `${bankState.questions.length} / ${bankState.questions.length} câu`;
        }
    }

    // 6. Flashcard System (Dynamic Subject & Chapter Support)
    function initFlashcards(questions, currentSubject) {
        const fcCard = document.getElementById('fc-card');
        const fcQ = document.getElementById('fc-question');
        const fcA = document.getElementById('fc-answer');
        const fcTopic = document.getElementById('fc-topic');
        const fcChapter = document.getElementById('fc-chapter');
        const fcPrev = document.getElementById('fc-prev-btn');
        const fcNext = document.getElementById('fc-next-btn');
        const fcFlip = document.getElementById('fc-flip-btn');
        const fcCounter = document.getElementById('fc-counter');
        const fcChSelect = document.getElementById('fc-chapter-select');

        if (!fcCard) return;

        // Update chapters dropdown
        if (fcChSelect && currentSubject && currentSubject.chapters) {
            const currentVal = fcChSelect.value;
            let html = '<option value="all">Tất cả các chương</option>';
            currentSubject.chapters.forEach(c => {
                html += `<option value="${c.id}" ${currentVal === String(c.id) ? 'selected' : ''}>Chương ${c.id}: ${(c.name.split(':')[1] || c.name).trim()}</option>`;
            });
            fcChSelect.innerHTML = html;
        }

        const updateList = () => {
            const ch = fcChSelect ? fcChSelect.value : 'all';
            flashcardList = questions.filter(q => ch === 'all' || q.chapterId === parseInt(ch));
            flashcardIdx = 0;
            renderCard();
        };

        const renderCard = () => {
            if (flashcardList.length === 0) {
                if (fcCounter) fcCounter.textContent = '0 / 0';
                if (fcQ) fcQ.textContent = 'Không có thẻ ghi nhớ nào trong chương này.';
                if (fcA) fcA.innerHTML = '';
                return;
            }

            const q = flashcardList[flashcardIdx];
            if (fcCard) fcCard.classList.remove('flipped');

            if (fcCounter) fcCounter.textContent = `${flashcardIdx + 1} / ${flashcardList.length}`;
            if (fcChapter) fcChapter.textContent = `Chương ${q.chapterId}`;
            if (fcTopic) fcTopic.textContent = q.topic || '';
            if (fcQ) fcQ.innerHTML = window.formatQuestionText(q.question);

            const correctStr = q.type === 'fill' ? (q.correctAnswers || []).join('; ') : (q.correctAnswers || []).join(', ');
            const correctOptTexts = (q.options || [])
                .filter(opt => (q.correctAnswers || []).some(a => opt.startsWith(a + '.')))
                .map(opt => window.formatQuestionText ? window.formatQuestionText(opt) : window.escapeHTML(opt));

            if (fcA) {
                fcA.innerHTML = `
                    <div class="text-xs text-cyan-400 font-bold mb-1">ĐÁP ÁN CHÍNH XÁC: <span class="text-emerald-400 text-sm">${window.escapeHTML(correctStr)}</span></div>
                    ${correctOptTexts.length > 0 ? `<div class="text-xs sm:text-sm text-emerald-300 font-semibold bg-emerald-950/30 border border-emerald-500/30 p-2.5 rounded-lg mb-2.5 space-y-1">${correctOptTexts.join('<br>')}</div>` : ''}
                    <div class="text-xs sm:text-sm text-slate-300 bg-slate-900/60 p-3 rounded-lg border border-slate-800 leading-relaxed">
                        💡 <strong class="text-amber-400">Giải thích:</strong><br>${window.formatExplanation ? window.formatExplanation(q.explanation) : window.escapeHTML(q.explanation || 'Không có ghi chú.')}
                    </div>
                `;
            }
        };

        if (fcFlip && !fcFlip.dataset.bound) {
            fcFlip.dataset.bound = 'true';
            fcFlip.onclick = () => {
                fcCard.classList.toggle('flipped');
                window.soundManager.playClick();
            };
            fcCard.onclick = () => {
                fcCard.classList.toggle('flipped');
                window.soundManager.playClick();
            };
        }

        if (fcPrev && !fcPrev.dataset.bound) {
            fcPrev.dataset.bound = 'true';
            fcPrev.onclick = () => {
                if (flashcardIdx > 0) {
                    flashcardIdx--;
                    window.soundManager.playClick();
                    renderCard();
                }
            };
        }

        if (fcNext && !fcNext.dataset.bound) {
            fcNext.dataset.bound = 'true';
            fcNext.onclick = () => {
                if (flashcardIdx < flashcardList.length - 1) {
                    flashcardIdx++;
                    window.soundManager.playClick();
                    renderCard();
                }
            };
        }

        if (fcChSelect && !fcChSelect.dataset.bound) {
            fcChSelect.dataset.bound = 'true';
            fcChSelect.onchange = updateList;
        }

        updateList();
    }
});
