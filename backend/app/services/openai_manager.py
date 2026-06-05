from typing import List, Optional, Dict
import hashlib
import re


class OpenAIManager:
    """
    Local replacement for OpenAIManager.
    Runs completely offline.
    """

    def __init__(self):

        self.buzzword_map = {
            "synergize": {
                "plain": "work together",
                "engineer": "coordinate across teams",
                "sarcastic": "pretend teamwork fixes everything"
            },
            "strategic alignment": {
                "plain": "agree on priorities",
                "engineer": "share common objectives",
                "sarcastic": "schedule more meetings"
            },
            "stakeholder value": {
                "plain": "business results",
                "engineer": "project outcomes",
                "sarcastic": "make executives happy"
            },
            "leverage": {
                "plain": "use",
                "engineer": "utilize",
                "sarcastic": "reuse old ideas"
            },
            "bandwidth": {
                "plain": "available time",
                "engineer": "available resources",
                "sarcastic": "already overloaded"
            },
            "low hanging fruit": {
                "plain": "easy tasks",
                "engineer": "simple improvements",
                "sarcastic": "the only thing we know how to do"
            },
            "circle back": {
                "plain": "discuss later",
                "engineer": "revisit later",
                "sarcastic": "avoid making a decision"
            },
            "touch base": {
                "plain": "talk briefly",
                "engineer": "sync up",
                "sarcastic": "have another meeting"
            },
            "moving forward": {
                "plain": "from now on",
                "engineer": "next steps",
                "sarcastic": "after today's confusion"
            },
            "best practice": {
                "plain": "recommended method",
                "engineer": "proven approach",
                "sarcastic": "what everyone else is doing"
            }
        }

    def get_embedding(self, text: str):
        """
        Generate deterministic local embeddings.
        Produces exactly 1536 dimensions.
        """

        digest = hashlib.sha256(
            text.lower().encode()
        ).digest()

        embedding = []

        while len(embedding) < 1536:
            for b in digest:
                embedding.append(float(b) / 255.0)

                if len(embedding) >= 1536:
                    break

        return embedding

    def batch_get_embeddings(self, texts):

        return [
            self.get_embedding(text)
            for text in texts
        ]

    def _translate(self, text: str, mode: str):

        result = text

        for term, values in self.buzzword_map.items():

            replacement = values.get(mode)

            result = re.sub(
                term,
                replacement,
                result,
                flags=re.IGNORECASE
            )

        return result

    def translate_to_plain_english(
        self,
        buzzword_text: str,
        context: Optional[str] = None,
        chat_history: Optional[List[Dict]] = None
    ):

        return self._translate(
            buzzword_text,
            "plain"
        )

    def translate_to_engineer_mode(
        self,
        buzzword_text: str,
        context: Optional[str] = None,
        chat_history: Optional[List[Dict]] = None
    ):

        return self._translate(
            buzzword_text,
            "engineer"
        )

    def translate_to_sarcastic_mode(
        self,
        buzzword_text: str,
        context: Optional[str] = None,
        chat_history: Optional[List[Dict]] = None
    ):

        return self._translate(
            buzzword_text,
            "sarcastic"
        )

    def extract_buzzwords(self, text: str):

        found = []

        text_lower = text.lower()

        for term in self.buzzword_map.keys():

            if term.lower() in text_lower:
                found.append(term)

        return found

    def compress_context(
        self,
        text: str,
        max_words: int = 150
    ):

        words = text.split()

        if len(words) <= max_words:
            return text

        return " ".join(words[:max_words])
