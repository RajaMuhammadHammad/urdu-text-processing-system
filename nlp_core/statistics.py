"""
Text Statistics module:
  - sentence, word, character counts (incl. unique words)
  - stopword count
  - top-N most frequent non-stopword tokens
  - average sentence / word length
  - reading-time estimate (assuming ~180 Urdu words/min)
"""
from collections import Counter


class TextStatistics:
    def __init__(self, preprocessor):
        self.pre = preprocessor

    def compute(self, text: str, top_n: int = 10):
        normalized = self.pre.normalize(text)
        sentences = self.pre.sentence_tokenize(normalized)
        all_tokens = self.pre.word_tokenize(normalized)
        content_tokens = [t for t in all_tokens if t not in self.pre.stopwords]
        stopword_tokens = [t for t in all_tokens if t in self.pre.stopwords]

        unique_words = set(all_tokens)
        char_count = sum(1 for c in normalized if not c.isspace())

        avg_sentence_len = (len(all_tokens) / len(sentences)) if sentences else 0
        avg_word_len = (sum(len(t) for t in all_tokens) / len(all_tokens)) if all_tokens else 0

        # Reading time: assume ~180 Urdu words per minute
        reading_time_min = round(len(all_tokens) / 180, 2)

        freq = Counter(content_tokens).most_common(top_n)
        top_words = [{"word": w, "count": c} for w, c in freq]

        return {
            "sentence_count": len(sentences),
            "word_count": len(all_tokens),
            "unique_word_count": len(unique_words),
            "stopword_count": len(stopword_tokens),
            "char_count": char_count,
            "avg_sentence_length": round(avg_sentence_len, 2),
            "avg_word_length": round(avg_word_len, 2),
            "reading_time_minutes": reading_time_min,
            "top_words": top_words,
            "sentences": sentences,
        }
