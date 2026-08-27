/**
 * Frontend Configuration Module
 */
const AppConfig = {
    appName: 'RuleBot',
    version: '2.0.0',
    apiBase: '',
    endpoints: {
        chat: '/api/chat',
        rules: '/api/rules',
        categories: '/api/categories',
        suggestions: '/api/suggestions',
        history: '/api/chat/history',
        clear: '/api/chat/clear',
        feedback: '/api/feedback',
        info: '/api/info'
    },
    storageKeys: {
        theme: 'rulebot_theme',
        sessionId: 'rulebot_session_id',
        chatHistory: 'rulebot_chat_history',
        voiceSettings: 'rulebot_voice_settings'
    },
    maxChars: 300,
    requestTimeoutMs: 12000
};

// Generate unique session ID if not exists
const getSessionId = () => {
    let sid = localStorage.getItem(AppConfig.storageKeys.sessionId);
    if (!sid) {
        sid = 'sess_' + Math.random().toString(36).substring(2, 9) + Date.now().toString(36);
        localStorage.setItem(AppConfig.storageKeys.sessionId, sid);
    }
    return sid;
};
