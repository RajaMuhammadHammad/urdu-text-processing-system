"""
Urdu Sentiment Analyzer
Lexicon-based approach using positive/negative word dictionaries.
- Handles negation (e.g. "اچھا نہیں" -> negative)
- Handles intensifiers (e.g. "بہت اچھا" -> stronger positive)
- Returns polarity score, label, and contributing words
"""

POSITIVE_WORDS = {
    "اچھا": 1.0, "اچھی": 1.0, "اچھے": 1.0, "بہترین": 1.5, "عمدہ": 1.2,
    "شاندار": 1.5, "خوبصورت": 1.3, "پیارا": 1.0, "پسند": 1.0, "خوش": 1.2,
    "خوشی": 1.3, "محبت": 1.4, "محبوب": 1.2, "زبردست": 1.5, "کمال": 1.4,
    "لاجواب": 1.5, "بہادر": 1.0, "ذہین": 1.1, "ہوشیار": 1.0, "کامیاب": 1.3,
    "کامیابی": 1.3, "فائدہ": 1.0, "مفید": 1.1, "صحت": 1.0, "تندرست": 1.1,
    "مزیدار": 1.3, "لذیذ": 1.3, "خوشگوار": 1.2, "مبارک": 1.2, "نیک": 1.1,
    "سچائی": 1.0, "ایمان": 1.0, "اعلیٰ": 1.3, "اعلی": 1.3, "بہتر": 1.0,
    "ترقی": 1.1, "خوش_قسمتی": 1.3, "محفوظ": 1.0, "آرام": 1.0, "سکون": 1.1,
    "شکریہ": 1.0, "احسان": 1.0, "تعریف": 1.2, "پسندیدہ": 1.2, "دلچسپ": 1.1,
    "مزہ": 1.2, "خوبی": 1.0, "اچھائی": 1.2, "روشن": 1.0, "تازہ": 0.8,
}

NEGATIVE_WORDS = {
    "برا": -1.0, "بری": -1.0, "برے": -1.0, "بدترین": -1.5, "خراب": -1.2,
    "بدصورت": -1.2, "ناپسند": -1.0, "غم": -1.2, "غمگین": -1.2, "اداس": -1.1,
    "ناراض": -1.1, "غصہ": -1.2, "نفرت": -1.5, "دشمن": -1.2, "بے_وقوف": -1.2,
    "بیوقوف": -1.2, "ناکام": -1.3, "ناکامی": -1.3, "نقصان": -1.2, "نقصاندہ": -1.2,
    "بیمار": -1.1, "تکلیف": -1.2, "درد": -1.2, "مشکل": -1.0, "مصیبت": -1.3,
    "بدمزہ": -1.2, "کڑوا": -1.0, "ناخوش": -1.1, "بدبخت": -1.3, "بد": -1.0,
    "جھوٹ": -1.2, "جھوٹا": -1.2, "بے_ایمان": -1.3, "گھٹیا": -1.5, "بکواس": -1.4,
    "بے_فائدہ": -1.0, "ناقص": -1.2, "خطرہ": -1.2, "خطرناک": -1.3, "پریشان": -1.1,
    "اذیت": -1.3, "ظلم": -1.4, "بے_رحم": -1.3, "تباہ": -1.4, "تباہی": -1.4,
    "افسوس": -1.1, "شرم": -1.0, "ذلت": -1.3, "بدنامی": -1.2, "ناامید": -1.2,
}

NEGATIONS = {"نہیں", "نہ", "مت", "بغیر", "بے"}

INTENSIFIERS = {
    "بہت": 1.5, "بے_حد": 1.7, "بے_انتہا": 1.8, "نہایت": 1.6, "انتہائی": 1.7,
    "زیادہ": 1.4, "خاصا": 1.3, "کافی": 1.2,
}


class UrduSentimentAnalyzer:
    def __init__(self, preprocessor):
        self.pre = preprocessor
        self.positive = POSITIVE_WORDS
        self.negative = NEGATIVE_WORDS
        self.negations = NEGATIONS
        self.intensifiers = INTENSIFIERS

    def analyze(self, text: str):
        normalized = self.pre.normalize(text)
        tokens = self.pre.word_tokenize(normalized)

        total_score = 0.0
        contributors = []   # [(token, score)]

        i = 0
        while i < len(tokens):
            tok = tokens[i]
            base_score = 0.0
            polarity_tag = None

            if tok in self.positive:
                base_score = self.positive[tok]
                polarity_tag = "positive"
            elif tok in self.negative:
                base_score = self.negative[tok]
                polarity_tag = "negative"

            if polarity_tag is not None:
                # check previous tokens (up to 2 back) for negation / intensifier
                # AND following tokens (up to 2 ahead) for negation
                # (Urdu often places نہیں after the verb/adjective)
                mult = 1.0
                negate = False
                for back in range(1, 3):
                    j = i - back
                    if j < 0:
                        break
                    prev = tokens[j]
                    if prev in self.negations:
                        negate = True
                    elif prev in self.intensifiers:
                        mult *= self.intensifiers[prev]
                # look ahead for Urdu post-position negation
                for fwd in range(1, 3):
                    j = i + fwd
                    if j >= len(tokens):
                        break
                    nxt = tokens[j]
                    if nxt in self.negations:
                        negate = True
                        break

                final = base_score * mult
                if negate:
                    final = -final

                total_score += final
                contributors.append({
                    "word": tok,
                    "base_score": round(base_score, 2),
                    "final_score": round(final, 2),
                    "negated": negate,
                })
            i += 1

        # Decide label
        if total_score > 0.5:
            label = "Positive"
        elif total_score < -0.5:
            label = "Negative"
        else:
            label = "Neutral"

        # Confidence: how strong is the signal relative to token count
        denom = max(len(tokens), 1)
        confidence = min(abs(total_score) / denom * 3.0, 1.0)

        return {
            "input": text,
            "label": label,
            "score": round(total_score, 3),
            "confidence": round(confidence, 3),
            "tokens": tokens,
            "contributors": contributors,
        }