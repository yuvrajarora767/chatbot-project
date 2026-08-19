import re
from datetime import datetime, timezone
from pathlib import Path

try:
    import nltk
except ImportError:
    nltk = None

try:
    import spacy
except ImportError:
    spacy = None

try:
    from chatterbot import ChatBot
    from chatterbot.trainers import ListTrainer
except ImportError:
    ChatBot = None
    ListTrainer = None


STARTER_CONVERSATION = [
    "hello", "Hello. I am Nova. What would you like to talk about?",
    "hi", "Hi there. How can I help?",
    "what is your name", "I am Nova, a small NLP chatbot built with Python.",
    "how are you", "I am running smoothly and ready to chat.",
    "what can you do", "I can answer simple questions, remember training examples, and keep a conversation going.",
    "bye", "Goodbye. Come back whenever you feel like talking.",
]


class ChatService:
    def __init__(self):
        self.nlp = self._load_nlp()
        self.engine = self._load_chatterbot()
        self.fallbacks = {
            "hello": "Hello. I am Nova. What would you like to talk about?",
            "hi": "Hi there. How can I help?",
            "hey": "Hey. What is on your mind?",
            "thanks": "You are welcome.",
            "thank you": "You are welcome.",
            "what is your name": "I am Nova, a small NLP chatbot built with Python.",
            "who are you": "I am Nova, a lightweight conversational assistant.",
            "how are you": "I am running smoothly and ready to chat.",
            "help": "Try asking me about my name, what I can do, or teach me a sentence with the training script.",
            "bye": "Goodbye. Come back whenever you feel like talking.",
        }

    def _load_nlp(self):
        if spacy is None:
            return None
        try:
            return spacy.load("en_core_web_sm")
        except (OSError, ImportError):
            return spacy.blank("en")

    def _load_chatterbot(self):
        if ChatBot is None or ListTrainer is None:
            return None
        try:
            bot = ChatBot(
                "Nova",
                storage_adapter="chatterbot.storage.SQLStorageAdapter",
                database_uri="sqlite:///nova.sqlite3",
                read_only=False,
            )
            if not Path("nova.sqlite3").exists():
                ListTrainer(bot).train(STARTER_CONVERSATION)
            return bot
        except Exception:
            return None

    def _normalize(self, message):
        if self.nlp:
            doc = self.nlp(message.lower())
            tokens = [token.text for token in doc if not token.is_space and not token.is_punct]
            return " ".join(tokens)
        if nltk:
            tokens = nltk.regexp_tokenize(message.lower(), r"\w+|[^\w\s]")
            return " ".join(token for token in tokens if re.search(r"\w", token))
        return re.sub(r"[^a-z0-9 ]", "", message.lower()).strip()

    def respond(self, message):
        normalized = self._normalize(message)
        response = self.fallbacks.get(normalized)
        engine_name = "fallback"

        if response is None and self.engine:
            try:
                response = str(self.engine.get_response(message))
                engine_name = "chatterbot"
            except Exception:
                response = None

        if not response or response.lower() in {"nil", "none"}:
            response = self.fallbacks.get(normalized)
        if not response:
            response = self._dynamic_fallback(normalized)

        return {
            "reply": response,
            "engine": engine_name,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }

    @staticmethod
    def _dynamic_fallback(normalized):
        if any(word in normalized for word in ("weather", "temperature")):
            return "I cannot check live weather yet, but that would be a great API to add next."
        if any(word in normalized for word in ("movie", "film")):
            return "Movies are a perfect fit for this bot. Train it with Cornell dialog pairs to make that knowledge richer."
        if normalized.endswith("?"):
            return "That is a thoughtful question. I do not have that answer in my starter knowledge yet."
        return "I am still learning that one. You can train me with more example conversations."

    def health(self):
        return {
            "status": "ok",
            "chatterbot": self.engine is not None,
            "nltk": nltk is not None,
            "spacy": spacy is not None,
            "nlp_model": "en_core_web_sm" if self.nlp and getattr(self.nlp, "meta", {}).get("name") else "blank/fallback",
        }
