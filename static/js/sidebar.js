/**
 * Sidebar Navigation & Responsive State Manager Module
 */
const SidebarManager = {
    sidebarEl: null,
    toggleBtn: null,
    backdropEl: null,
    mobileToggleBtn: null,
    STORAGE_KEY: 'rulebot_sidebar_collapsed',

    init() {
        this.sidebarEl = document.getElementById('app-sidebar');
        this.toggleBtn = document.getElementById('sidebar-toggle-btn');
        this.backdropEl = document.getElementById('sidebar-backdrop');
        this.mobileToggleBtn = document.getElementById('mobile-menu-toggle');

        if (!this.sidebarEl) return;

        this.initCollapseState();
        this.initEventBindings();
        this.initNavActions();
        this.initThemeSwitchSync();
        this.initSearchFilter();
        this.updateHistoryBadge();
    },

    /**
     * Restores saved collapsed state from localStorage (desktop only)
     */
    initCollapseState() {
        const isCollapsed = localStorage.getItem(this.STORAGE_KEY) === 'true';
        if (isCollapsed && window.innerWidth > 992) {
            this.collapseSidebar(true);
        } else {
            this.expandSidebar(false);
        }
    },

    initEventBindings() {
        // Desktop collapse toggle
        if (this.toggleBtn) {
            this.toggleBtn.addEventListener('click', () => this.toggleCollapse());
        }

        // Mobile hamburger toggle
        if (this.mobileToggleBtn) {
            this.mobileToggleBtn.addEventListener('click', () => this.toggleMobileSidebar());
        }

        // Mobile backdrop click
        if (this.backdropEl) {
            this.backdropEl.addEventListener('click', () => this.closeMobileSidebar());
        }

        // Window resize listener
        window.addEventListener('resize', () => {
            if (window.innerWidth > 992 && this.backdropEl) {
                this.backdropEl.classList.remove('active');
                this.sidebarEl.classList.remove('mobile-open');
            }
        });

        // Keyboard Shortcut: Ctrl+B or Cmd+B to toggle sidebar
        document.addEventListener('keydown', (e) => {
            if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'b') {
                e.preventDefault();
                this.toggleCollapse();
            }
            // Ctrl+N for New Chat
            if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'n') {
                e.preventDefault();
                this.handleNewChat();
            }
        });

        // New Chat primary button
        const newChatBtn = document.getElementById('sidebar-new-chat-btn');
        if (newChatBtn) {
            newChatBtn.addEventListener('click', () => this.handleNewChat());
        }

        // Logout / Switch profile button
        const logoutBtn = document.getElementById('sidebar-logout-btn');
        if (logoutBtn) {
            logoutBtn.addEventListener('click', () => {
                const newName = prompt('Enter your name to personalize RuleBot:', 'Alex');
                if (newName && newName.trim()) {
                    const cleanName = newName.trim();
                    const userDisplay = document.getElementById('user-display-name');
                    const userAvatar = document.querySelector('.user-avatar-img');
                    if (userDisplay) userDisplay.textContent = cleanName;
                    if (userAvatar) {
                        const initials = cleanName.split(' ').map(n => n[0]).join('').substring(0, 2).toUpperCase();
                        userAvatar.textContent = initials || 'AR';
                    }
                    if (window.RuleBotChat) {
                        window.RuleBotChat.sendUserMessage(`My name is ${cleanName}`);
                    }
                    showToast(`Profile updated to ${cleanName} ✨`);
                }
            });
        }
    },

    toggleCollapse() {
        if (window.innerWidth <= 992) {
            this.toggleMobileSidebar();
            return;
        }

        const isCurrentlyCollapsed = this.sidebarEl.classList.contains('collapsed');
        if (isCurrentlyCollapsed) {
            this.expandSidebar(true);
        } else {
            this.collapseSidebar(true);
        }
    },

    collapseSidebar(saveState = true) {
        if (!this.sidebarEl) return;
        this.sidebarEl.classList.add('collapsed');
        document.body.classList.add('sidebar-collapsed');
        if (saveState) localStorage.setItem(this.STORAGE_KEY, 'true');
    },

    expandSidebar(saveState = true) {
        if (!this.sidebarEl) return;
        this.sidebarEl.classList.remove('collapsed');
        document.body.classList.remove('sidebar-collapsed');
        if (saveState) localStorage.setItem(this.STORAGE_KEY, 'false');
    },

    toggleMobileSidebar() {
        if (!this.sidebarEl) return;
        const isOpen = this.sidebarEl.classList.toggle('mobile-open');
        if (this.backdropEl) {
            this.backdropEl.classList.toggle('active', isOpen);
        }
    },

    closeMobileSidebar() {
        if (this.sidebarEl) this.sidebarEl.classList.remove('mobile-open');
        if (this.backdropEl) this.backdropEl.classList.remove('active');
    },

    /**
     * Menu item action dispatcher and highlight manager
     */
    initNavActions() {
        const navLinks = document.querySelectorAll('.nav-link');
        navLinks.forEach(link => {
            link.addEventListener('click', (e) => {
                e.preventDefault();
                const menuId = link.getAttribute('data-menu');

                // Update active state
                navLinks.forEach(l => l.classList.remove('active'));
                link.classList.add('active');

                // On mobile, close sidebar after tap
                if (window.innerWidth <= 992) {
                    this.closeMobileSidebar();
                }

                // Dispatch action based on menu item
                this.handleMenuAction(menuId);
            });
        });
    },

    handleMenuAction(menuId) {
        switch (menuId) {
            case 'dashboard':
                showToast('Welcome to RuleBot AI Workspace 🚀');
                const chatWindow = document.getElementById('chat-window');
                if (chatWindow) chatWindow.scrollTop = 0;
                break;

            case 'new_chat':
                this.handleNewChat();
                break;

            case 'history':
                const settingsBtn = document.getElementById('settings-btn');
                if (settingsBtn) settingsBtn.click();
                showToast('Opening Conversation History & Export 📜');
                break;

            case 'saved':
                showToast('Bookmarks & Saved responses: Star any helpful response to pin here! ⭐');
                break;

            case 'knowledge':
                const ruleExplorerBtn = document.getElementById('rule-explorer-btn');
                if (ruleExplorerBtn) ruleExplorerBtn.click();
                break;

            case 'analytics':
                this.showAnalyticsModal();
                break;

            case 'settings':
                const cfgBtn = document.getElementById('settings-btn');
                if (cfgBtn) cfgBtn.click();
                break;

            case 'help':
                if (window.RuleBotChat) {
                    window.RuleBotChat.sendUserMessage('help');
                }
                break;

            default:
                break;
        }
    },

    handleNewChat() {
        if (confirm('Start a fresh new conversation?')) {
            if (ChatRenderer) ChatRenderer.clearChat();
            if (ApiClient) ApiClient.clearSession();
            this.updateHistoryBadge();
            showToast('Started a new conversation 💬');
            const input = document.getElementById('message-input');
            if (input) input.focus();
        }
    },

    showAnalyticsModal() {
        ApiClient.request('/api/info').then(data => {
            const count = ChatRenderer ? ChatRenderer.messagesList.length : 0;
            alert(
                `📊 RuleBot Live Analytics & System Stats\n\n` +
                `• Knowledge Rules: ${data.rules_count || 40}+\n` +
                `• Categories: ${data.categories_count || 6}\n` +
                `• Active Session Interactions: ${count}\n` +
                `• Hybrid AI Fallback: ${data.gemini_active ? 'Enabled' : 'Offline Rule Engine'}\n` +
                `• Version: ${data.version || '2.0.0'}\n` +
                `• Status: Peak Performance 🟢`
            );
        }).catch(() => {
            showToast('System analytics online 📊');
        });
    },

    /**
     * Search filter for navigation & topics
     */
    initSearchFilter() {
        const searchInput = document.getElementById('sidebar-search-input');
        if (!searchInput) return;

        searchInput.addEventListener('input', () => {
            const query = searchInput.value.toLowerCase().trim();
            const navItems = document.querySelectorAll('.nav-item');

            navItems.forEach(item => {
                const label = item.querySelector('.nav-label');
                if (label) {
                    const text = label.textContent.toLowerCase();
                    item.style.display = text.includes(query) ? '' : 'none';
                }
            });

            // If user pressed enter on a query, prompt Rule Explorer
            searchInput.addEventListener('keydown', (e) => {
                if (e.key === 'Enter' && searchInput.value.trim()) {
                    const modal = document.getElementById('rules-modal');
                    const modalInput = document.getElementById('rule-search-input');
                    if (modal && modalInput) {
                        modal.classList.add('active');
                        modalInput.value = searchInput.value;
                        modalInput.dispatchEvent(new Event('input'));
                    }
                }
            });
        });
    },

    /**
     * Syncs sidebar theme toggle with the main theme switch
     */
    initThemeSwitchSync() {
        const checkbox = document.getElementById('sidebar-theme-checkbox');
        const themeIcon = document.getElementById('sidebar-theme-icon');

        if (!checkbox) return;

        // Set initial state
        const isDark = ThemeManager.getCurrentTheme() === 'dark';
        checkbox.checked = isDark;
        if (themeIcon) {
            themeIcon.className = isDark ? 'fa-solid fa-sun' : 'fa-solid fa-moon';
        }

        checkbox.addEventListener('change', () => {
            ThemeManager.setTheme(checkbox.checked ? 'dark' : 'light');
            if (themeIcon) {
                themeIcon.className = checkbox.checked ? 'fa-solid fa-sun' : 'fa-solid fa-moon';
            }
        });

        // Also update if main theme button in header was clicked
        const mainThemeToggle = document.getElementById('theme-toggle');
        if (mainThemeToggle) {
            mainThemeToggle.addEventListener('click', () => {
                const currentDark = ThemeManager.getCurrentTheme() === 'dark';
                checkbox.checked = currentDark;
                if (themeIcon) {
                    themeIcon.className = currentDark ? 'fa-solid fa-sun' : 'fa-solid fa-moon';
                }
            });
        }
    },

    updateHistoryBadge() {
        const badge = document.getElementById('history-count-badge');
        if (badge) {
            const count = ChatRenderer && ChatRenderer.messagesList ? ChatRenderer.messagesList.length : 0;
            badge.textContent = count;
        }
    }
};

// Initialize Sidebar on DOM ready
document.addEventListener('DOMContentLoaded', () => {
    SidebarManager.init();
});
