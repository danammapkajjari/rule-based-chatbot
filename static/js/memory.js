/**
 * Client Storage, Export & History Memory Module
 */
const MemoryManager = {
    getStoredHistory() {
        try {
            const data = localStorage.getItem(AppConfig.storageKeys.chatHistory);
            return data ? JSON.parse(data) : [];
        } catch (e) {
            console.error('Failed to parse stored chat history:', e);
            return [];
        }
    },

    saveHistory(historyList) {
        try {
            // Keep up to 50 recent messages in local cache
            const trimmed = historyList.slice(-50);
            localStorage.setItem(AppConfig.storageKeys.chatHistory, JSON.stringify(trimmed));
        } catch (e) {
            console.error('Failed to save chat history:', e);
        }
    },

    clearLocalHistory() {
        localStorage.removeItem(AppConfig.storageKeys.chatHistory);
    },

    /**
     * Exports chat messages to a downloadable text/markdown file.
     */
    exportChatAsText(messages) {
        if (!messages || messages.length === 0) {
            showToast('No messages to export!');
            return;
        }

        let content = `# RuleBot Conversation Transcript\nGenerated on: ${new Date().toLocaleString()}\n\n---\n\n`;
        messages.forEach(msg => {
            const senderName = msg.sender === 'user' ? 'User' : 'RuleBot';
            const time = msg.time || '';
            content += `### [${time}] ${senderName}:\n${msg.text}\n\n`;
        });

        const blob = new Blob([content], { type: 'text/markdown;charset=utf-8;' });
        const url = URL.createObjectURL(blob);
        const link = document.createElement('a');
        link.href = url;
        link.download = `rulebot_chat_${Date.now()}.md`;
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);
        URL.revokeObjectURL(url);
        showToast('Chat exported as Markdown file! 📄');
    },

    /**
     * Exports chat messages as a structured JSON file.
     */
    exportChatAsJSON(messages) {
        if (!messages || messages.length === 0) {
            showToast('No messages to export!');
            return;
        }

        const data = {
            export_date: new Date().toISOString(),
            session_id: getSessionId(),
            total_messages: messages.length,
            messages: messages
        };

        const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json;charset=utf-8;' });
        const url = URL.createObjectURL(blob);
        const link = document.createElement('a');
        link.href = url;
        link.download = `rulebot_chat_${Date.now()}.json`;
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);
        URL.revokeObjectURL(url);
        showToast('Chat exported as JSON! 📦');
    }
};
