/**
 * Theme Management Module (Dark / Light Theme)
 */
const ThemeManager = {
    init() {
        const themeToggleBtn = document.getElementById('theme-toggle');
        const savedTheme = localStorage.getItem(AppConfig.storageKeys.theme);
        
        if (savedTheme) {
            this.setTheme(savedTheme);
        } else {
            // Check system preference
            const prefersDark = window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches;
            this.setTheme(prefersDark ? 'dark' : 'light');
        }

        if (themeToggleBtn) {
            themeToggleBtn.addEventListener('click', () => this.toggleTheme());
        }

        // Listen for OS theme changes
        if (window.matchMedia) {
            window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', (e) => {
                if (!localStorage.getItem(AppConfig.storageKeys.theme)) {
                    this.setTheme(e.matches ? 'dark' : 'light');
                }
            });
        }
    },

    getCurrentTheme() {
        return document.documentElement.getAttribute('data-theme') || 'light';
    },

    setTheme(theme) {
        document.documentElement.setAttribute('data-theme', theme);
        localStorage.setItem(AppConfig.storageKeys.theme, theme);
        
        const themeToggleBtn = document.getElementById('theme-toggle');
        if (themeToggleBtn) {
            const icon = themeToggleBtn.querySelector('i');
            if (icon) {
                if (theme === 'dark') {
                    icon.className = 'fa-solid fa-sun';
                    themeToggleBtn.title = 'Switch to Light Mode';
                } else {
                    icon.className = 'fa-solid fa-moon';
                    themeToggleBtn.title = 'Switch to Dark Mode';
                }
            }
        }
    },

    toggleTheme() {
        const current = this.getCurrentTheme();
        const next = current === 'dark' ? 'light' : 'dark';
        this.setTheme(next);
    }
};
