"""
Gemini AI Hybrid Integration Service
Provides fallback or hybrid AI answers when rules do not match, with graceful local fallback.
"""

from typing import Optional, Tuple, List, Dict, Any
from ..utils.logger import get_logger

logger = get_logger("rulebot.services.gemini")

# System prompt for RuleBot AI persona
SYSTEM_INSTRUCTION = """
You are RuleBot, an intelligent, helpful, and friendly coding assistant companion.
Your answers should be concise, well-formatted with markdown, accurate, and easy to read.
Use code blocks with syntax highlighting when providing code snippets.
Maintain an encouraging and polite tone.
"""


class GeminiService:
    """
    Manages communication with Google Gemini API if configured.
    Falls back gracefully if the API key is not present or an error occurs.
    """

    def __init__(self, api_key: Optional[str] = None, model_name: str = "gemini-1.5-flash"):
        self.api_key = api_key.strip() if api_key else ""
        self.model_name = model_name
        self.client = None
        self._enabled = False
        self._init_client()

    def _init_client(self) -> None:
        """Initializes the Google Generative AI client if SDK and key are available."""
        if not self.api_key:
            logger.info("No GEMINI_API_KEY provided. Operating in 100% deterministic local rule-based mode.")
            self._enabled = False
            return

        try:
            import google.generativeai as genai
            genai.configure(api_key=self.api_key)
            self.client = genai.GenerativeModel(
                model_name=self.model_name,
                system_instruction=SYSTEM_INSTRUCTION
            )
            self._enabled = True
            logger.info(f"Gemini AI Service initialized successfully with model: {self.model_name}")
        except ImportError:
            logger.warning("google-generativeai package not installed. Running in rule-based mode.")
            self._enabled = False
        except Exception as e:
            logger.error(f"Failed to initialize Gemini AI client: {e}")
            self._enabled = False

    def is_available(self) -> bool:
        """Returns True if Gemini AI is active and configured."""
        return self._enabled and self.client is not None

    def generate_response(
        self,
        prompt: str,
        history: Optional[List[Dict[str, Any]]] = None
    ) -> Tuple[Optional[str], bool]:
        """
        Sends user prompt to Gemini AI.
        
        Returns:
            (response_text: Optional[str], success: bool)
        """
        if not self.is_available():
            return None, False

        try:
            # Build contextual prompt if history exists
            contextual_prompt = prompt
            if history:
                recent_history = history[-4:]
                history_text = "\n".join([
                    f"{msg.get('sender', 'user')}: {msg.get('text', '')}"
                    for msg in recent_history
                ])
                contextual_prompt = f"Recent conversation context:\n{history_text}\n\nUser: {prompt}"

            response = self.client.generate_content(contextual_prompt)
            if response and response.text:
                return response.text.strip(), True
            return None, False
        except Exception as e:
            logger.warning(f"Gemini API request failed: {e}")
            return None, False
