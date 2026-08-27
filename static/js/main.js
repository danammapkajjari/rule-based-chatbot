/**
 * Main Application Orchestrator & UI Event Bindings
 */

// Global Toast Notification Helper
function showToast(message) {
    let container = document.getElementById('toast-container');
    if (!container) {
        container = document.createElement('div');
        container.id = 'toast-container';
        container.className = 'toast-container';
        document.body.appendChild(container);
    }

    const toast = document.createElement('div');
    toast.className = 'toast';
    toast.innerHTML = `<i class="fa-solid fa-circle-info"></i> <span>${message}</span>`;
    container.appendChild(toast);

    setTimeout(() => {
        if (toast.parentNode) {
            toast.parentNode.removeChild(toast);
        }
    }, 3000);
}

// Main Chat Controller
window.RuleBotChat = {
    isSending: false,
    _loadModalRules: null,

    init() {
        ThemeManager.init();
        VoiceManager.init();
        ChatRenderer.init();
        this.initInputEvents();
        this.initHeaderButtons();
        this.initSuggestions();
        this.initRuleExplorerModal();
        this.initSettingsModal();
        this.initKeyboardShortcuts();
    },

    initInputEvents() {
        const messageInput = document.getElementById('message-input');
        const sendBtn = document.getElementById('send-btn');
        const charCount = document.getElementById('char-count');

        if (messageInput) {
            messageInput.addEventListener('input', () => {
                const len = messageInput.value.length;
                if (charCount) {
                    charCount.textContent = `${len}/${AppConfig.maxChars}`;
                    charCount.style.color = len >= AppConfig.maxChars ? 'var(--danger)' : 'var(--text-muted)';
                }
            });

            messageInput.addEventListener('keydown', (e) => {
                if (e.key === 'Enter' && !e.shiftKey) {
                    e.preventDefault();
                    this.sendUserMessage(messageInput.value);
                }
            });
        }

        if (sendBtn) {
            sendBtn.addEventListener('click', () => {
                if (messageInput) {
                    this.sendUserMessage(messageInput.value);
                }
            });
        }
    },

    async sendUserMessage(text) {
        if (!text || !text.trim() || this.isSending) return;

        const cleanText = text.trim();
        const messageInput = document.getElementById('message-input');
        const sendBtn = document.getElementById('send-btn');

        // Reset input
        if (messageInput) {
            messageInput.value = '';
            messageInput.dispatchEvent(new Event('input'));
        }

        // Render user message
        ChatRenderer.addMessage(cleanText, 'user');
        ChatRenderer.showTypingIndicator();

        this.isSending = true;
        if (sendBtn) sendBtn.disabled = true;

        try {
            const data = await ApiClient.sendMessage(cleanText);
            ChatRenderer.removeTypingIndicator();

            const botText = data.response || "I'm not sure how to respond to that.";
            const meta = {
                source: data.source || 'rule_engine',
                intent: data.intent || 'general',
                category: data.category || 'general'
            };

            ChatRenderer.addMessage(botText, 'bot', meta);

            // Voice synthesis if enabled
            VoiceManager.speak(botText);

            // Update suggestions if provided in response
            if (data.suggestions && data.suggestions.length > 0) {
                this.renderDynamicSuggestions(data.suggestions);
            }

        } catch (error) {
            ChatRenderer.removeTypingIndicator();
            console.error('Chat API Error:', error);
            ChatRenderer.addMessage(
                `⚠️ **Network Error**: ${error.message || 'Could not communicate with the chatbot server.'}`,
                'bot',
                { source: 'system_error' }
            );
        } finally {
            this.isSending = false;
            if (sendBtn) sendBtn.disabled = false;
            if (messageInput) messageInput.focus();
        }
    },

    async initSuggestions() {
        try {
            const data = await ApiClient.fetchSuggestions();
            if (data && data.default) {
                this.renderDynamicSuggestions(data.default);
            }
        } catch (e) {
            console.warn('Could not fetch suggestions:', e);
        }
    },

    renderDynamicSuggestions(suggestionsList) {
        const scrollContainer = document.getElementById('suggested-questions');
        if (!scrollContainer) return;

        scrollContainer.innerHTML = '';
        suggestionsList.forEach(text => {
            const btn = document.createElement('button');
            btn.className = 'suggestion-pill';
            btn.innerHTML = `<i class="fa-regular fa-message"></i> ${text}`;
            btn.onclick = () => this.sendUserMessage(text);
            scrollContainer.appendChild(btn);
        });
    },

    initHeaderButtons() {
        const clearBtn = document.getElementById('clear-chat');
        if (clearBtn) {
            clearBtn.addEventListener('click', async () => {
                if (confirm('Clear all conversation history?')) {
                    ChatRenderer.clearChat();
                    try {
                        await ApiClient.clearSession();
                        showToast('Conversation cleared 🧹');
                    } catch (e) {
                        console.error('Failed to clear server session:', e);
                    }
                }
            });
        }
    },

    initRuleExplorerModal() {
        const openBtn = document.getElementById('rule-explorer-btn');
        const modal = document.getElementById('rules-modal');
        const closeBtn = document.getElementById('rules-modal-close');
        const searchInput = document.getElementById('rule-search-input');
        const rulesList = document.getElementById('rules-list-container');
        const categoriesContainer = document.getElementById('rules-category-filter');

        if (!modal) return;

        const openModal = async () => {
            modal.classList.add('active');
            await loadModalRules('', '');
        };

        const closeModal = () => {
            modal.classList.remove('active');
        };

        if (openBtn) openBtn.addEventListener('click', openModal);
        if (closeBtn) closeBtn.addEventListener('click', closeModal);

        modal.addEventListener('click', (e) => {
            if (e.target === modal) closeModal();
        });

        const loadModalRules = async (query = '', category = '') => {
            if (!rulesList) return;
            rulesList.innerHTML = '<p style="text-align:center;color:var(--text-muted);padding:20px;">Loading knowledge base...</p>';

            try {
                const data = await ApiClient.fetchRules(query, category);
                
                // Render category filter buttons if not already populated
                if (categoriesContainer && categoriesContainer.querySelectorAll('.category-filter-btn').length <= 1 && data.categories) {
                    data.categories.forEach(cat => {
                        const catBtn = document.createElement('button');
                        catBtn.className = 'category-filter-btn';
                        catBtn.textContent = cat.name;
                        catBtn.onclick = () => {
                            categoriesContainer.querySelectorAll('.category-filter-btn').forEach(b => b.classList.remove('active'));
                            catBtn.classList.add('active');
                            loadModalRules(searchInput ? searchInput.value : '', cat.id);
                        };
                        categoriesContainer.appendChild(catBtn);
                    });
                }

                // Render rules list
                rulesList.innerHTML = '';
                if (!data.rules || data.rules.length === 0) {
                    rulesList.innerHTML = '<p style="text-align:center;color:var(--text-muted);padding:20px;">No matching rules found.</p>';
                    return;
                }

                data.rules.forEach(rule => {
                    const card = document.createElement('div');
                    card.className = 'rule-card';
                    const sampleQuery = rule.examples && rule.examples.length > 0 ? rule.examples[0] : (rule.patterns ? rule.patterns[0] : 'Query');
                    
                    card.innerHTML = `
                        <div class="rule-card-header">
                            <span class="rule-card-category">${rule.category}</span>
                            <span style="font-size:0.7rem;color:var(--text-muted);">ID: ${rule.id}</span>
                        </div>
                        <div class="rule-card-examples">💬 "${sampleQuery}"</div>
                        <div class="rule-card-response">${rule.response.substring(0, 95)}...</div>
                    `;

                    card.onclick = () => {
                        closeModal();
                        this.sendUserMessage(sampleQuery);
                    };

                    rulesList.appendChild(card);
                });
            } catch (err) {
                rulesList.innerHTML = '<p style="color:var(--danger);text-align:center;padding:20px;">Failed to load rules.</p>';
            }
        };

        this._loadModalRules = loadModalRules;

        if (searchInput) {
            let debounceTimer;
            searchInput.addEventListener('input', () => {
                clearTimeout(debounceTimer);
                debounceTimer = setTimeout(() => {
                    loadModalRules(searchInput.value, '');
                }, 250);
            });
        }
    },

    filterRulesCategory(categoryId) {
        if (this._loadModalRules) {
            const searchInput = document.getElementById('rule-search-input');
            this._loadModalRules(searchInput ? searchInput.value : '', categoryId);
        }
    },

    initSettingsModal() {
        const settingsBtn = document.getElementById('settings-btn');
        const modal = document.getElementById('settings-modal');
        const closeBtn = document.getElementById('settings-modal-close');
        const exportMdBtn = document.getElementById('export-chat-md');
        const exportJsonBtn = document.getElementById('export-chat-json');
        const sessionDisplay = document.getElementById('session-id-display');

        if (!modal) return;

        const openModal = () => {
            if (sessionDisplay) sessionDisplay.textContent = getSessionId();
            modal.classList.add('active');
        };
        const closeModal = () => modal.classList.remove('active');

        if (settingsBtn) settingsBtn.addEventListener('click', openModal);
        if (closeBtn) closeBtn.addEventListener('click', closeModal);

        modal.addEventListener('click', (e) => {
            if (e.target === modal) closeModal();
        });

        if (exportMdBtn) {
            exportMdBtn.addEventListener('click', () => {
                MemoryManager.exportChatAsText(ChatRenderer.messagesList);
                closeModal();
            });
        }

        if (exportJsonBtn) {
            exportJsonBtn.addEventListener('click', () => {
                MemoryManager.exportChatAsJSON(ChatRenderer.messagesList);
                closeModal();
            });
        }
    },

    initKeyboardShortcuts() {
        document.addEventListener('keydown', (e) => {
            // Esc closes any open modal
            if (e.key === 'Escape') {
                document.querySelectorAll('.modal-overlay.active').forEach(m => m.classList.remove('active'));
            }

            // Ctrl+K opens Rule Explorer
            if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') {
                e.preventDefault();
                const explorerBtn = document.getElementById('rule-explorer-btn');
                if (explorerBtn) explorerBtn.click();
            }

            // Forward slash '/' focuses input (if not already focused)
            if (e.key === '/' && document.activeElement.tagName !== 'INPUT' && document.activeElement.tagName !== 'TEXTAREA') {
                e.preventDefault();
                const input = document.getElementById('message-input');
                if (input) input.focus();
            }
        });
    },

    copyCode(btn) {
        const encodedCode = btn.getAttribute('data-code');
        if (encodedCode) {
            const rawCode = decodeURIComponent(encodedCode);
            navigator.clipboard.writeText(rawCode).then(() => {
                btn.innerHTML = `<i class="fa-solid fa-check"></i> Copied!`;
                setTimeout(() => {
                    btn.innerHTML = `<i class="fa-regular fa-copy"></i> Copy`;
                }, 2000);
            });
        }
    }
};

// Global helper for HTML onclick handlers
window.sendSuggestion = (text) => {
    if (window.RuleBotChat) {
        window.RuleBotChat.sendUserMessage(text);
    }
};

// Initialize on DOM ready
document.addEventListener('DOMContentLoaded', () => {
    window.RuleBotChat.init();
});
