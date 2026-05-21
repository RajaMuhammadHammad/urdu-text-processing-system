"""
Urdu Extractive Summarizer
- Splits document into sentences
- Builds TF (and pseudo-IDF) sentence vectors
- Scores sentences by sum of normalized term-frequencies of non-stopword tokens
- Picks the top-k sentences (k = ratio * total) preserving original order
- Returns summary + per-sentence scores so we can visualize the process
"""
import math
from collections import Counter


class UrduSummarizer:
    def __init__(self, preprocessor):
        self.pre = preprocessor

    def summarize(self, text: str, ratio: float = 0.4):
        sentences = self.pre.sentence_tokenize(text)
        if len(sentences) <= 1:
            return {
                "summary": text,
                "original_sentence_count": len(sentences),
                "summary_sentence_count": len(sentences),
                "sentence_scores": [],
                "selected_indices": list(range(len(sentences))),
            }

        # Tokenize each sentence (no stopwords)
        sentence_tokens = [self.pre.preprocess(s, remove_stops=True) for s in sentences]

        # Word frequency across the whole document
        word_freq = Counter()
        for toks in sentence_tokens:
            word_freq.update(toks)
        if not word_freq:
            return {
                "summary": text,
                "original_sentence_count": len(sentences),
                "summary_sentence_count": len(sentences),
                "sentence_scores": [],
                "selected_indices": list(range(len(sentences))),
            }
        max_freq = max(word_freq.values())
        # Normalize TF
        norm_freq = {w: f / max_freq for w, f in word_freq.items()}

        # IDF-style boost: words that appear in fewer sentences get a slight bonus
        N = len(sentences)
        sent_appearances = Counter()
        for toks in sentence_tokens:
            for w in set(toks):
                sent_appearances[w] += 1
        idf = {w: math.log((N + 1) / (sent_appearances[w] + 1)) + 1 for w in word_freq}

        # Sentence score = sum of TF * IDF for tokens, normalized by token count
        sentence_scores = []
        for idx, toks in enumerate(sentence_tokens):
            if not toks:
                sentence_scores.append(0.0)
                continue
            score = sum(norm_freq[w] * idf[w] for w in toks) / len(toks)
            sentence_scores.append(score)

        # Choose top-k indices, preserving original order
        k = max(1, int(round(len(sentences) * ratio)))
        # Indices sorted by score desc, pick top-k, then re-sort by original index
        ranked = sorted(range(len(sentences)), key=lambda i: sentence_scores[i], reverse=True)
        chosen = sorted(ranked[:k])

        summary = " ".join(sentences[i] for i in chosen)

        return {
            "summary": summary,
            "original_sentence_count": len(sentences),
            "summary_sentence_count": len(chosen),
            "sentence_scores": [
                {"sentence": sentences[i], "score": round(sentence_scores[i], 4), "selected": i in chosen}
                for i in range(len(sentences))
            ],
            "selected_indices": chosen,
            "compression_ratio": round(len(chosen) / len(sentences), 3),
        }
