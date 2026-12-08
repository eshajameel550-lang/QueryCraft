import json
from pathlib import Path
from typing import Any, Dict, List

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from backend.app.preprocess import preprocess_text


class FAQMatcher:
    def __init__(self, faq_file_path: Path, threshold: float = 0.16) -> None:
        self.faq_file_path = faq_file_path
        self.threshold = threshold
        self.faqs: List[Dict[str, Any]] = []

        self.word_vectorizer = TfidfVectorizer(ngram_range=(1, 2))
        self.char_vectorizer = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5))

        self.word_matrix = None
        self.char_matrix = None

        self._load_and_index()

    def _build_searchable_text(self, item: Dict[str, Any]) -> str:
        question = item.get("question", "")
        keywords = " ".join(item.get("keywords", []))
        category = item.get("category", "").replace("_", " ")
        # Keywords ko double weight dete hain taake natural user phrasing easily match ho
        raw_combined = f"{question} {keywords} {keywords} {category}"
        return preprocess_text(raw_combined)

    def _load_and_index(self) -> None:
        if not self.faq_file_path.exists():
            raise FileNotFoundError(f"FAQ file not found at: {self.faq_file_path}")

        with self.faq_file_path.open("r", encoding="utf-8") as f:
            self.faqs = json.load(f)

        corpus = [self._build_searchable_text(item) for item in self.faqs]
        if not corpus:
            raise ValueError("faqs.json is empty. Please add at least one FAQ item.")

        self.word_matrix = self.word_vectorizer.fit_transform(corpus)
        self.char_matrix = self.char_vectorizer.fit_transform(corpus)

    def get_best_match(self, user_query: str) -> Dict[str, Any]:
        cleaned_query = preprocess_text(user_query)

        if not cleaned_query:
            return {
                "answer": (
                    "Could you please rephrase your question? You can ask about FrameCraft Studio's "
                    "location, contact details, packages, female/male crew, or delivery timelines."
                ),
                "matched_question": None,
                "category": "general",
                "confidence": 0.0,
                "is_fallback": True,
            }

        query_word_vec = self.word_vectorizer.transform([cleaned_query])
        query_char_vec = self.char_vectorizer.transform([cleaned_query])

        word_scores = cosine_similarity(query_word_vec, self.word_matrix).flatten()
        char_scores = cosine_similarity(query_char_vec, self.char_matrix).flatten()

        # 70% word/phrase similarity + 30% character similarity (spelling typos handle karne ke liye)
        blended_scores = (0.70 * word_scores) + (0.30 * char_scores)

        best_idx = int(np.argmax(blended_scores))
        best_score = float(blended_scores[best_idx])

        if best_score < self.threshold:
            return {
                "answer": (
                    "I'm not quite sure about that based on our studio FAQs. You can reach "
                    "FrameCraft Studio directly on WhatsApp or call at +92-300-1234567, or email "
                    "hello@framecraftstudio.pk for custom assistance."
                ),
                "matched_question": None,
                "category": "support_fallback",
                "confidence": round(best_score, 4),
                "is_fallback": True,
            }

        matched_faq = self.faqs[best_idx]
        return {
            "answer": matched_faq["answer"],
            "matched_question": matched_faq["question"],
            "category": matched_faq.get("category", "general"),
            "confidence": round(best_score, 4),
            "is_fallback": False,
        }