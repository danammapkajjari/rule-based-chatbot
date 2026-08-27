# RuleBot — Intelligent Rule-Based & NLP Hybrid Chatbot

A production-grade, modular, and scalable Rule-Based & NLP Hybrid Chatbot framework built with **Python Flask** and **Modern Web Standards**.

Designed with clean architectural principles (Application Factory Pattern, Blueprints, decoupled Services, pre-compiled Regex engines, and Web Speech integration).

---

## 🌟 Key Features

- ⚡ **High-Speed Deterministic Rule Engine**: Pre-compiled regex pattern matching with confidence scoring and multi-category indexing.
- 🧠 **NLP Intent & Entity Recognition**: Intent classification (greetings, queries, gratitude, farewells), sentiment analysis, and entity extraction.
- 💾 **Multi-Turn Session Memory**: Context retention across interactions, including personal user name memorization (*"My name is Alice"* -> *"What's my name?"*).
- 🎙️ **Voice Interaction**: Built-in Speech-to-Text (Voice Recognition) and Text-to-Speech (Audio Voice Output) via Web Speech API.
- 🔍 **Interactive Rule Explorer**: In-app searchable and category-filtered knowledge base viewer.
- 🌓 **Dynamic Dark / Light Themes**: Glassmorphic UI with CSS custom properties and instant OS preference detection.
- 📦 **Conversation Export**: One-click download of chat transcripts as Markdown (`.md`) or structured JSON (`.json`).
- 🤖 **Optional Gemini AI Hybrid Fallback**: Plug-and-play Google Gemini API support for out-of-scope queries (operates 100% locally if no API key is set).
- 🧪 **Comprehensive Automated Test Suite**: Pytest coverage for rule matching, NLP parsing, memory retention, API routes, and error handling.

---

## 🏗️ Project Architecture

```text
rule-based-chatbot/
│
├── app/                              # Core Flask Application Package
│   ├── __init__.py                   # Application Factory (create_app), Blueprints & CORS
│   ├── config.py                     # Environment-based Configs (Dev, Prod, Test)
│   │
│   ├── routes/                       # Modular Flask Blueprints
│   │   ├── __init__.py
│   │   ├── main_routes.py            # UI routes ('/', '/health', '/api/info')
│   │   └── chat_routes.py            # Chat API ('/api/chat', '/api/rules', '/api/suggestions', etc.)
│   │
│   ├── services/                     # Business Logic Layer
│   │   ├── __init__.py
│   │   ├── rule_engine.py            # Regex matcher, confidence scorer, rule search
│   │   ├── nlp_service.py            # Tokenizer, intent recognition, entity extraction
│   │   ├── memory_service.py         # Multi-turn context & user profile memory
│   │   └── gemini_service.py         # Graceful Gemini AI hybrid provider
│   │
│   ├── models/                       # Domain Data Models & Schemas
│   │   ├── __init__.py
│   │   ├── message.py                # ChatMessage & ChatResponse dataclasses
│   │   └── rule_model.py             # RuleDefinition & CategoryDefinition
│   │
│   ├── utils/                        # Shared Utilities
│   │   ├── __init__.py
│   │   ├── helpers.py                # Response formatting, sanitation, timestamps
│   │   ├── validators.py             # Request payload validation & limits
│   │   └── logger.py                 # Centralized structured logger
│   │
│   └── data/                         # Knowledge Base
│       ├── rules.json                # Categorized rules (Flask, Python, Web, OOP, Git, etc.)
│       └── fallbacks.json            # Dynamic contextual fallbacks
│
├── static/                           # Modern Frontend Assets
│   ├── css/
│   │   ├── variables.css             # Color palette tokens, gradients, dark/light themes
│   │   ├── main.css                  # Layout, typography, resets, scrollbars
│   │   ├── chat.css                  # Message bubbles, code blocks, avatars, typing indicator
│   │   └── components.css            # Modals, pills, toasts, voice controls
│   │
│   ├── js/
│   │   ├── config.js                 # App configuration & session UUID manager
│   │   ├── api.js                    # Fetch network client with timeouts and retries
│   │   ├── theme.js                  # Theme switcher with localStorage persistence
│   │   ├── voice.js                  # Speech-to-text & Text-to-speech audio manager
│   │   ├── memory.js                 # Local chat persistence & Markdown/JSON exporter
│   │   ├── chat.js                   # Message rendering & markdown parser
│   │   └── main.js                   # App bootstrapping & keyboard shortcuts
│   │
│   └── img/
│       └── bot-avatar.svg            # Vector bot avatar
│
├── templates/                        # Jinja2 Modular HTML Templates
│   ├── base.html                     # HTML5 shell, SEO tags, Google Fonts
│   ├── index.html                    # Main Chatbot interface
│   └── components/                   # Modular UI Partials
│       ├── header.html               # App header & action icons
│       ├── chat_window.html          # Chat conversation stream
│       ├── suggestions.html          # Dynamic topic pill chips
│       ├── input_area.html           # Input field, voice mic, send button
│       ├── rules_modal.html          # Searchable Rule Explorer modal
│       └── settings_modal.html       # Export & preference settings
│
├── tests/                            # Automated Pytest Suite
│   ├── __init__.py
│   ├── conftest.py                   # Pytest fixtures & test client
│   ├── test_rules.py                 # RuleEngine unit tests
│   ├── test_nlp.py                   # NLP & Memory unit tests
│   └── test_api.py                   # API integration & error handler tests
│
├── .env.example                      # Environment variables template
├── requirements.txt                  # Python dependencies
├── run.py                            # Production/Development entry point
└── README.md                         # Project documentation
```

---

## 🚀 Getting Started

### 1. Prerequisites
Ensure you have **Python 3.8+** installed.

### 2. Clone and Setup Environment
```bash
# Clone the repository
git clone https://github.com/your-username/rule-based-chatbot.git
cd rule-based-chatbot

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS / Linux:
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configuration (Optional)
Copy `.env.example` to `.env`:
```bash
cp .env.example .env
```
*(Optional: Add `GEMINI_API_KEY=your_key` to `.env` if you want AI fallback for queries outside the rule database. If left blank, RuleBot operates 100% locally and offline without errors).*

### 5. Run the Application
```bash
python run.py
```
Open your browser and navigate to:
👉 **`http://127.0.0.1:5000/`**

---

## 🔌 API Reference

### `POST /api/chat` (or legacy `POST /chat`)
Process a message and return the bot response.

**Request Payload:**
```json
{
  "message": "Tell me about Flask",
  "session_id": "optional_session_uuid",
  "mode": "auto"
}
```

**Response Payload (`200 OK`):**
```json
{
  "response": "**Flask** is a lightweight, flexible WSGI web application framework...",
  "intent": "tech_query",
  "category": "python_flask",
  "confidence": 0.95,
  "source": "rule_engine",
  "timestamp": "2026-08-27T10:30:00.000Z",
  "time_display": "10:30 AM",
  "suggestions": ["What is Jinja2?", "What is a REST API?"]
}
```

### `GET /api/rules`
Retrieve rules in the knowledge base.
- Query params: `?category=web_dev` or `?q=python`

### `GET /api/suggestions`
Retrieve dynamic suggested prompt pills categorized by topic.

### `GET /health`
Service health check and uptime monitor.

---

## 💡 How to Add or Customize Rules

All knowledge rules are organized in [`app/data/rules.json`](app/data/rules.json). To add a new rule, add an entry to the `rules` array:

```json
{
  "id": "rule_my_new_topic",
  "category": "web_dev",
  "intent": "tech_query",
  "patterns": [
    "\\b(my keyword|another keyword)\\b"
  ],
  "response": "Here is the response explaining my new topic!",
  "confidence": 0.95,
  "examples": ["Tell me about my keyword"],
  "tags": ["custom", "keyword"],
  "suggestions": ["Next suggested question?"]
}
```

---

## 🧪 Running Automated Tests

Run the test suite using `pytest`:

```bash
pytest -v
```

All unit and integration tests will execute against `RuleEngine`, `NLPService`, `MemoryService`, and Flask endpoints.

---

## 📄 License
This project is open-source and available under the [MIT License](LICENSE).
