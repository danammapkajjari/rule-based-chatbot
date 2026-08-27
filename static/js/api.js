/**
 * Network API Client Module
 */
const ApiClient = {
    /**
     * Executes HTTP POST or GET request with timeout and error handling.
     */
    async request(url, options = {}) {
        const controller = new AbortController();
        const timeoutId = setTimeout(() => controller.abort(), AppConfig.requestTimeoutMs);

        try {
            const config = {
                ...options,
                signal: controller.signal,
                headers: {
                    'Content-Type': 'application/json',
                    'Accept': 'application/json',
                    ...(options.headers || {})
                }
            };

            const response = await fetch(url, config);
            clearTimeout(timeoutId);

            const data = await response.json().catch(() => ({}));

            if (!response.ok) {
                const errorMsg = data.error || data.message || `Server returned status ${response.status}`;
                throw new Error(errorMsg);
            }

            return data;
        } catch (error) {
            clearTimeout(timeoutId);
            if (error.name === 'AbortError') {
                throw new Error('Request timed out. Please check your connection.');
            }
            throw error;
        }
    },

    /**
     * Sends a chat message to backend.
     */
    async sendMessage(message, mode = 'auto') {
        return this.request(AppConfig.endpoints.chat, {
            method: 'POST',
            body: JSON.stringify({
                message: message,
                session_id: getSessionId(),
                mode: mode
            })
        });
    },

    /**
     * Fetches rules for the Rule Explorer modal.
     */
    async fetchRules(query = '', category = '') {
        let url = AppConfig.endpoints.rules;
        const params = new URLSearchParams();
        if (query) params.append('q', query);
        if (category) params.append('category', category);
        
        const qs = params.toString();
        if (qs) url += `?${qs}`;
        
        return this.request(url, { method: 'GET' });
    },

    /**
     * Fetches dynamic suggestions from backend.
     */
    async fetchSuggestions() {
        return this.request(AppConfig.endpoints.suggestions, { method: 'GET' });
    },

    /**
     * Clears server-side conversation history for this session.
     */
    async clearSession() {
        return this.request(AppConfig.endpoints.clear, {
            method: 'POST',
            body: JSON.stringify({ session_id: getSessionId() })
        });
    },

    /**
     * Submits user thumbs up / down feedback for a bot response.
     */
    async submitFeedback(type, query, messageId) {
        return this.request(AppConfig.endpoints.feedback, {
            method: 'POST',
            body: JSON.stringify({
                type: type,
                query: query,
                message_id: messageId,
                session_id: getSessionId()
            })
        });
    }
};
