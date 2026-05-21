"""
Urdu Preprocessor
- Normalization of Urdu Unicode characters
- Tokenization (word & sentence)
- Stopword removal
- Diacritic removal
"""
import re
import unicodedata


# Common Urdu stopwords (manually curated)
URDU_STOPWORDS = {
    "اور", "کا", "کی", "کے", "کو", "سے", "میں", "پر", "ہے", "ہیں",
    "تھا", "تھی", "تھے", "ہوں", "ہو", "گا", "گی", "گے", "نہیں", "نہ",
    "یہ", "وہ", "اس", "ان", "جو", "جس", "جن", "کہ", "تو", "بھی",
    "ہی", "اگر", "تب", "جب", "کب", "کیا", "کیوں", "کون", "کہاں",
    "کیسے", "ایک", "دو", "تین", "میرا", "میری", "میرے", "تمہارا",
    "تمہاری", "تمہارے", "ہمارا", "ہماری", "ہمارے", "آپ", "میں",
    "ہم", "تم", "وہ", "کوئی", "کچھ", "سب", "ساتھ", "بعد", "پہلے",
    "یا", "لیکن", "مگر", "کیونکہ", "تاکہ", "جیسے", "تک", "بن",
    "تھی", "تھے", "تھیں", "رہا", "رہی", "رہے", "گیا", "گئی", "گئے",
}


# Urdu normalization map (visually-equivalent chars -> canonical)
URDU_NORMALIZATION = {
    "ي": "ی",   # Arabic Yeh -> Urdu Yeh
    "ك": "ک",   # Arabic Kaf -> Urdu Kaf
    "ة": "ہ",   # Arabic Teh Marbuta -> Urdu Heh
    "ۀ": "ہ",
    "ﻻ": "لا",
    "أ": "ا",
    "إ": "ا",
    "آ": "آ",   # keep
    "ؤ": "و",
    "ئ": "ی",
}

# Urdu diacritics (harakat) to strip
URDU_DIACRITICS = "".join([
    "\u064B",  # fathatan
    "\u064C",  # dammatan
    "\u064D",  # kasratan
    "\u064E",  # fatha
    "\u064F",  # damma
    "\u0650",  # kasra
    "\u0651",  # shadda
    "\u0652",  # sukun
    "\u0653",  # maddah
    "\u0670",  # superscript alef
])


class UrduPreprocessor:
    def __init__(self, stopwords=None):
        self.stopwords = stopwords if stopwords is not None else URDU_STOPWORDS

    # ---- Normalization ----
    def normalize(self, text: str) -> str:
        """Map visually-equivalent characters to canonical Urdu form."""
        for src, tgt in URDU_NORMALIZATION.items():
            text = text.replace(src, tgt)
        # remove diacritics
        text = re.sub(f"[{URDU_DIACRITICS}]", "", text)
        # collapse multiple spaces
        text = re.sub(r"\s+", " ", text).strip()
        return text

    # ---- Tokenization ----
    def sentence_tokenize(self, text: str):
        """Split on Urdu full stop (۔), question mark (؟), and Latin sentence-enders."""
        text = self.normalize(text)
        # Urdu full stop = ۔ , Urdu question mark = ؟
        parts = re.split(r"(?<=[۔؟\.!\?])\s+", text)
        return [p.strip() for p in parts if p.strip()]

    def word_tokenize(self, text: str):
        text = self.normalize(text)
        # split on whitespace + Urdu/Latin punctuation
        tokens = re.findall(r"[\u0600-\u06FF\u0750-\u077F\w]+", text)
        return [t for t in tokens if t.strip()]

    # ---- Stopword filtering ----
    def remove_stopwords(self, tokens):
        return [t for t in tokens if t not in self.stopwords]

    # ---- Convenience: full pipeline ----
    def preprocess(self, text: str, remove_stops: bool = True):
        text = self.normalize(text)
        tokens = self.word_tokenize(text)
        if remove_stops:
            tokens = self.remove_stopwords(tokens)
        return tokens