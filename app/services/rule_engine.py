"""
Rule Engine Service
Handles regex pattern matching, confidence scoring, rule lookup, and fallback handling.
"""

import json
import re
import random
from pathlib import Path
from typing import Dict, Any, List, Optional, Tuple

from ..models.rule_model import RuleDefinition, CategoryDefinition
from ..utils.logger import get_logger

logger = get_logger("rulebot.services.rule_engine")


class RuleEngine:
    """
    Core Rule-Based matching engine.
    Pre-compiles regex patterns, executes multi-pattern queries, and determines the best response.
    """

    def __init__(self, rules_file: Optional[Path] = None, fallbacks_file: Optional[Path] = None):
        base_dir = Path(__file__).resolve().parent.parent
        self.rules_file = rules_file or (base_dir / 'data' / 'rules.json')
        self.fallbacks_file = fallbacks_file or (base_dir / 'data' / 'fallbacks.json')
        
        self.categories: Dict[str, CategoryDefinition] = {}
        self.rules: List[RuleDefinition] = []
        self._compiled_patterns: List[Tuple[RuleDefinition, List[re.Pattern]]] = []
        self.fallbacks: List[str] = []
        self.default_suggestions: List[str] = []
        
        self.load_rules()
        self.load_fallbacks()

    def load_rules(self) -> None:
        """Loads and compiles rule patterns from rules.json."""
        try:
            with open(self.rules_file, 'r', encoding='utf-8') as f:
                data = json.load(f)

            # Parse Categories
            self.categories = {}
            for cat_data in data.get('categories', []):
                cat = CategoryDefinition(
                    id=cat_data['id'],
                    name=cat_data['name'],
                    description=cat_data.get('description', ''),
                    icon=cat_data.get('icon', 'fa-solid fa-folder'),
                    color=cat_data.get('color', '#4f46e5')
                )
                self.categories[cat.id] = cat

            # Parse and Compile Rules
            self.rules = []
            self._compiled_patterns = []
            for rule_data in data.get('rules', []):
                rule = RuleDefinition(
                    id=rule_data['id'],
                    category=rule_data.get('category', 'general'),
                    patterns=rule_data.get('patterns', []),
                    response=rule_data['response'],
                    intent=rule_data.get('intent', 'general'),
                    confidence=rule_data.get('confidence', 1.0),
                    examples=rule_data.get('examples', []),
                    tags=rule_data.get('tags', []),
                    suggestions=rule_data.get('suggestions', [])
                )
                self.rules.append(rule)
                
                # Pre-compile all regex patterns for high performance
                compiled_list = []
                for pat in rule.patterns:
                    try:
                        compiled_list.append(re.compile(pat, re.IGNORECASE))
                    except re.error as e:
                        logger.error(f"Invalid regex pattern '{pat}' in rule {rule.id}: {e}")
                self._compiled_patterns.append((rule, compiled_list))

            logger.info(f"Loaded {len(self.rules)} rules across {len(self.categories)} categories.")
        except Exception as e:
            logger.error(f"Failed to load rules from {self.rules_file}: {e}")
            self._init_emergency_rules()

    def load_fallbacks(self) -> None:
        """Loads fallback response lists."""
        try:
            with open(self.fallbacks_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            self.fallbacks = data.get('general_fallbacks', [
                "Sorry, I don't understand that yet. Please try asking something else."
            ])
            self.default_suggestions = data.get('default_suggestions', [
                "What can you do?", "Tell me about Flask", "Explain HTML"
            ])
        except Exception as e:
            logger.warning(f"Could not load fallbacks from {self.fallbacks_file}: {e}")
            self.fallbacks = ["Sorry, I don't understand that yet. Please try asking something else."]
            self.default_suggestions = ["What can you do?", "Tell me about Flask"]

    def _init_emergency_rules(self) -> None:
        """Fallback hardcoded rules in case JSON load fails."""
        default_rule = RuleDefinition(
            id="emergency_hello",
            category="greetings",
            patterns=[r"\b(hello|hi|hey)\b"],
            response="Hello! I am RuleBot. How can I help you?",
            intent="greeting"
        )
        self.rules = [default_rule]
        self._compiled_patterns = [(default_rule, [re.compile(r"\b(hello|hi|hey)\b", re.IGNORECASE)])]

    def match_rule(self, user_message: str) -> Tuple[Optional[RuleDefinition], str, float, str, str, List[str]]:
        """
        Evaluates a user message against compiled rules.
        
        Returns:
            (matched_rule, response_text, confidence, intent, category, suggestions)
        """
        if not user_message:
            fallback = self.get_random_fallback()
            return None, fallback, 0.0, "unknown", "fallback", self.default_suggestions

        clean_text = user_message.strip()

        # 1. Match against pre-compiled regex rules
        for rule, compiled_patterns in self._compiled_patterns:
            for pattern in compiled_patterns:
                if pattern.search(clean_text):
                    logger.debug(f"Matched rule '{rule.id}' for message: '{clean_text}'")
                    suggestions = rule.suggestions if rule.suggestions else self.get_suggestions_for_category(rule.category)
                    return rule, rule.response, rule.confidence, rule.intent, rule.category, suggestions

        # 2. No direct pattern matched - return fallback
        logger.debug(f"No rule match for: '{clean_text}'")
        fallback_text = self.get_random_fallback()
        return None, fallback_text, 0.0, "fallback", "fallback", self.default_suggestions

    def get_random_fallback(self) -> str:
        """Returns a random contextual fallback response."""
        if self.fallbacks:
            return random.choice(self.fallbacks)
        return "I don't understand that yet. Please ask me about Flask, Python, HTML, CSS, or JS!"

    def get_all_rules(self) -> List[Dict[str, Any]]:
        """Returns all rules formatted for the frontend Rule Explorer."""
        return [rule.to_dict() for rule in self.rules]

    def get_categories(self) -> List[Dict[str, Any]]:
        """Returns all available categories."""
        return [cat.to_dict() for cat in self.categories.values()]

    def get_rules_by_category(self, category_id: str) -> List[Dict[str, Any]]:
        """Returns rules matching a given category."""
        return [r.to_dict() for r in self.rules if r.category == category_id]

    def get_suggestions_for_category(self, category_id: str) -> List[str]:
        """Gathers sample questions from rules in the same category."""
        suggestions = []
        for r in self.rules:
            if r.category == category_id and r.examples:
                suggestions.extend(r.examples[:2])
            if len(suggestions) >= 3:
                break
        return suggestions or self.default_suggestions

    def search_rules(self, query: str) -> List[Dict[str, Any]]:
        """Searches rules by tags, examples, response, or category."""
        q = query.lower().strip()
        if not q:
            return self.get_all_rules()
            
        results = []
        for r in self.rules:
            if (q in r.id.lower() or 
                q in r.category.lower() or 
                q in r.response.lower() or 
                any(q in tag.lower() for tag in r.tags) or 
                any(q in ex.lower() for ex in r.examples)):
                results.append(r.to_dict())
        return results
