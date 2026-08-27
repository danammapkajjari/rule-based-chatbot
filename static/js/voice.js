/**
 * Voice Interaction Module (Speech-to-Text & Text-to-Speech)
 */
const VoiceManager = {
    recognition: null,
    isRecording: false,
    isMuted: true, // TTS muted by default to not startle users, easily unmuted
    synth: window.speechSynthesis || null,

    init() {
        this.initSpeechRecognition();
        this.initUI();
    },

    initUI() {
        const voiceBtn = document.getElementById('voice-input-btn');
        const muteBtn = document.getElementById('tts-toggle-btn');

        if (voiceBtn) {
            voiceBtn.addEventListener('click', () => this.toggleSpeechRecognition());
        }

        if (muteBtn) {
            muteBtn.addEventListener('click', () => {
                this.isMuted = !this.isMuted;
                const icon = muteBtn.querySelector('i');
                if (icon) {
                    icon.className = this.isMuted ? 'fa-solid fa-volume-xmark' : 'fa-solid fa-volume-high';
                }
                muteBtn.title = this.isMuted ? 'Voice output muted (Click to enable)' : 'Voice output active (Click to mute)';
                showToast(this.isMuted ? 'Voice speech output muted' : 'Voice speech output enabled');
            });
        }
    },

    initSpeechRecognition() {
        const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
        if (!SpeechRecognition) {
            const voiceBtn = document.getElementById('voice-input-btn');
            if (voiceBtn) {
                voiceBtn.style.display = 'none';
            }
            return;
        }

        this.recognition = new SpeechRecognition();
        this.recognition.continuous = false;
        this.recognition.interimResults = false;
        this.recognition.lang = 'en-US';

        this.recognition.onstart = () => {
            this.isRecording = true;
            const voiceBtn = document.getElementById('voice-input-btn');
            if (voiceBtn) voiceBtn.classList.add('recording');
            showToast('Listening... Speak now 🎙️');
        };

        this.recognition.onresult = (event) => {
            const transcript = event.results[0][0].transcript;
            const input = document.getElementById('message-input');
            if (input && transcript) {
                input.value = transcript;
                input.dispatchEvent(new Event('input'));
                // Auto-send voice input
                if (window.RuleBotChat) {
                    window.RuleBotChat.sendUserMessage(transcript);
                }
            }
        };

        this.recognition.onerror = (event) => {
            console.warn('Speech recognition error:', event.error);
            showToast('Could not recognize speech. Please try again.');
            this.stopRecording();
        };

        this.recognition.onend = () => {
            this.stopRecording();
        };
    },

    toggleSpeechRecognition() {
        if (!this.recognition) {
            showToast('Speech recognition is not supported in this browser.');
            return;
        }

        if (this.isRecording) {
            this.recognition.stop();
            this.stopRecording();
        } else {
            try {
                this.recognition.start();
            } catch (err) {
                console.error(err);
            }
        }
    },

    stopRecording() {
        this.isRecording = false;
        const voiceBtn = document.getElementById('voice-input-btn');
        if (voiceBtn) voiceBtn.classList.remove('recording');
    },

    speak(text) {
        if (this.isMuted || !this.synth) return;

        // Cancel previous utterances
        this.synth.cancel();

        // Strip markdown tokens and HTML for speech
        const cleanText = text
            .replace(/```[\s\S]*?```/g, 'Code block omitted.')
            .replace(/`([^`]+)`/g, '$1')
            .replace(/[*_#>-]/g, '')
            .replace(/\[([^\]]+)\]\([^)]+\)/g, '$1')
            .trim();

        if (!cleanText) return;

        const utterance = new SpeechSynthesisUtterance(cleanText);
        utterance.rate = 1.0;
        utterance.pitch = 1.0;
        utterance.lang = 'en-US';

        this.synth.speak(utterance);
    }
};
