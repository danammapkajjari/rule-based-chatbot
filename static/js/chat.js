/**
 * Chat Stream & Message Rendering Module
 */
const ChatRenderer = {
    chatWindow: null,
    messagesList: [],

    init() {
        this.chatWindow = document.getElementById('chat-window');
        this.loadInitialHistory();
    },

    loadInitialHistory() {
        const cached = MemoryManager.getStoredHistory();
        if (cached && cached.length > 0) {
            this.messagesList = cached;
            this.chatWindow.innerHTML = '';
            cached.forEach(msg => {
                this.renderMessageElement(msg.text, msg.sender, msg.time, msg.metadata, false);
            });
            this.scrollToBottom();
        } else {
            this.showWelcomeMessage();
        }
    },

    showWelcomeMessage() {
        const welcomeText = "Hello! 👋 I'm **RuleBot**, your intelligent rule-based companion. Ask me anything about Flask, Python, HTML, CSS, JavaScript, OOP, or click a suggestion below!";
        this.addMessage(welcomeText, 'bot', { source: 'rule_engine', intent: 'greeting' });
    },

    getCurrentTime() {
        const now = new Date();
        return now.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
    },

    /**
     * Markdown and code formatting engine.
     */
    parseMarkdown(text) {
        if (!text) return '';

        // 1. Escape basic HTML to prevent XSS
        let safe = text
            .replace(/&/g, '&amp;')
            .replace(/</g, '&lt;')
            .replace(/>/g, '&gt;');

        // 2. Multi-line Code Blocks: ```lang\ncode\n```
        safe = safe.replace(/```([a-zA-Z0-9_-]*)\n([\s\S]*?)```/g, (match, lang, code) => {
            const displayLang = lang || 'code';
            const rawCode = code.replace(/&amp;/g, '&').replace(/&lt;/g, '<').replace(/&gt;/g, '>');
            const encodedCode = encodeURIComponent(rawCode);
            return `
                <div class="code-block-wrapper">
                    <div class="code-block-header">
                        <span>${displayLang}</span>
                        <button class="copy-code-btn" data-code="${encodedCode}" onclick="RuleBotChat.copyCode(this)">
                            <i class="fa-regular fa-copy"></i> Copy
                        </button>
                    </div>
                    <pre><code class="language-${displayLang}">${code.trim()}</code></pre>
                </div>
            `;
        });

        // 3. Inline Code: `code`
        safe = safe.replace(/`([^`]+)`/g, '<code>$1</code>');

        // 4. Bold: **text**
        safe = safe.replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>');

        // 5. Italic: *text* or _text_
        safe = safe.replace(/\*([^*]+)\*/g, '<em>$1</em>');

        // 6. Headers: ### Header
        safe = safe.replace(/^### (.*$)/gim, '<h3>$1</h3>');
        safe = safe.replace(/^## (.*$)/gim, '<h2>$1</h2>');
        safe = safe.replace(/^# (.*$)/gim, '<h1>$1</h1>');

        // 7. Bullet lists: - item or * item
        safe = safe.replace(/^\s*[-*]\s+(.+)$/gim, '<li>$1</li>');
        safe = safe.replace(/(<li>[\s\S]*?<\/li>)/g, '<ul>$1</ul>');
        // Clean multiple nested ul tags
        safe = safe.replace(/<\/ul>\s*<ul>/g, '');

        // 8. Numbered lists: 1. item
        safe = safe.replace(/^\s*(\d+)\.\s+(.+)$/gim, '<li>$2</li>');

        // 9. Convert newlines to paragraphs/breaks
        const paragraphs = safe.split(/\n\n+/);
        if (paragraphs.length > 1) {
            safe = paragraphs.map(p => {
                if (p.startsWith('<div class="code-block') || p.startsWith('<ul>') || p.startsWith('<h')) {
                    return p;
                }
                return `<p>${p.replace(/\n/g, '<br>')}</p>`;
            }).join('');
        } else {
            safe = safe.replace(/\n/g, '<br>');
        }

        return safe;
    },

    addMessage(text, sender = 'bot', metadata = {}) {
        const time = this.getCurrentTime();
        const msgObj = { text, sender, time, metadata };
        this.messagesList.push(msgObj);
        MemoryManager.saveHistory(this.messagesList);
        if (window.SidebarManager && typeof window.SidebarManager.updateHistoryBadge === 'function') {
            window.SidebarManager.updateHistoryBadge();
        }
        this.renderMessageElement(text, sender, time, metadata, true);
    },

    renderMessageElement(text, sender, time, metadata = {}, shouldAnimate = true) {
        const row = document.createElement('div');
        row.className = `message-row ${sender}`;
        if (!shouldAnimate) row.style.animation = 'none';

        // Avatar
        const avatar = document.createElement('div');
        avatar.className = 'message-avatar';
        if (sender === 'bot') {
            avatar.innerHTML = `<i class="fa-solid fa-robot"></i>`;
        } else {
            avatar.innerHTML = `<i class="fa-solid fa-user"></i>`;
        }

        // Content wrapper
        const contentDiv = document.createElement('div');
        contentDiv.className = 'message-content';

        // Bubble
        const bubble = document.createElement('div');
        bubble.className = 'msg-bubble';
        bubble.innerHTML = this.parseMarkdown(text);

        // Metadata & Action bar
        const metaDiv = document.createElement('div');
        metaDiv.className = 'msg-meta';

        const timeSpan = document.createElement('span');
        timeSpan.className = 'msg-time';
        timeSpan.textContent = time;
        metaDiv.appendChild(timeSpan);

        if (sender === 'bot') {
            // Source indicator
            const source = metadata.source || 'rule_engine';
            if (source === 'gemini_ai') {
                const badge = document.createElement('span');
                badge.className = 'source-tag';
                badge.textContent = '✨ AI Generated';
                metaDiv.appendChild(badge);
            }

            // Action buttons (Copy, Feedback thumbs)
            const actionsDiv = document.createElement('div');
            actionsDiv.className = 'msg-actions';

            const copyMsgBtn = document.createElement('button');
            copyMsgBtn.className = 'msg-action-btn';
            copyMsgBtn.title = 'Copy message';
            copyMsgBtn.innerHTML = `<i class="fa-regular fa-copy"></i>`;
            copyMsgBtn.onclick = () => {
                navigator.clipboard.writeText(text);
                showToast('Copied to clipboard! 📋');
            };

            const thumbUpBtn = document.createElement('button');
            thumbUpBtn.className = 'msg-action-btn';
            thumbUpBtn.title = 'Helpful';
            thumbUpBtn.innerHTML = `<i class="fa-regular fa-thumbs-up"></i>`;
            thumbUpBtn.onclick = () => {
                ApiClient.submitFeedback('helpful', text);
                thumbUpBtn.innerHTML = `<i class="fa-solid fa-thumbs-up"></i>`;
                thumbUpBtn.style.color = 'var(--success)';
                showToast('Thanks for your feedback! 👍');
            };

            const thumbDownBtn = document.createElement('button');
            thumbDownBtn.className = 'msg-action-btn';
            thumbDownBtn.title = 'Not helpful';
            thumbDownBtn.innerHTML = `<i class="fa-regular fa-thumbs-down"></i>`;
            thumbDownBtn.onclick = () => {
                ApiClient.submitFeedback('unhelpful', text);
                thumbDownBtn.innerHTML = `<i class="fa-solid fa-thumbs-down"></i>`;
                thumbDownBtn.style.color = 'var(--danger)';
                showToast('Feedback noted! We will improve. 👎');
            };

            actionsDiv.appendChild(copyMsgBtn);
            actionsDiv.appendChild(thumbUpBtn);
            actionsDiv.appendChild(thumbDownBtn);
            metaDiv.appendChild(actionsDiv);
        }

        contentDiv.appendChild(bubble);
        contentDiv.appendChild(metaDiv);

        row.appendChild(avatar);
        row.appendChild(contentDiv);

        this.chatWindow.appendChild(row);
        this.scrollToBottom();
    },

    showTypingIndicator() {
        this.removeTypingIndicator();

        const indicatorRow = document.createElement('div');
        indicatorRow.className = 'message-row bot typing-indicator-row';
        indicatorRow.id = 'typing-indicator-row';

        const avatar = document.createElement('div');
        avatar.className = 'message-avatar';
        avatar.innerHTML = `<i class="fa-solid fa-robot"></i>`;

        const indicatorBubble = document.createElement('div');
        indicatorBubble.className = 'typing-indicator';

        for (let i = 0; i < 3; i++) {
            const dot = document.createElement('div');
            dot.className = 'typing-dot';
            indicatorBubble.appendChild(dot);
        }

        indicatorRow.appendChild(avatar);
        indicatorRow.appendChild(indicatorBubble);
        this.chatWindow.appendChild(indicatorRow);
        this.scrollToBottom();
    },

    removeTypingIndicator() {
        const el = document.getElementById('typing-indicator-row');
        if (el) el.remove();
    },

    scrollToBottom() {
        if (!this.chatWindow) return;
        requestAnimationFrame(() => {
            this.chatWindow.scrollTop = this.chatWindow.scrollHeight;
        });
    },

    clearChat() {
        this.messagesList = [];
        MemoryManager.clearLocalHistory();
        this.chatWindow.innerHTML = '';
        this.showWelcomeMessage();
        if (window.SidebarManager && typeof window.SidebarManager.updateHistoryBadge === 'function') {
            window.SidebarManager.updateHistoryBadge();
        }
    }
};
