"""
Urdu <-> Roman-Urdu Transliterator
Rule-based mappings; covers most common characters.
NOTE: Transliteration of natural language is inherently lossy
because Urdu has many characters with similar Roman representations
(e.g. س / ص / ث all -> 's'). This implementation aims for readable,
commonly-used Roman-Urdu transliterations.
"""

# Urdu -> Roman (longest first matters for digraphs)
URDU_TO_ROMAN = [
    # 2-character / digraph-producing letters
    ("کھ", "kh"), ("گھ", "gh"), ("چھ", "chh"), ("جھ", "jh"),
    ("ٹھ", "th"), ("ڈھ", "dh"), ("بھ", "bh"), ("پھ", "ph"),
    ("تھ", "th"), ("دھ", "dh"), ("رھ", "rh"), ("لھ", "lh"),
    ("منھ", "munh"), ("شھ", "sh"),
    # Single letters
    ("ا", "a"), ("آ", "aa"), ("ب", "b"), ("پ", "p"), ("ت", "t"),
    ("ٹ", "t"), ("ث", "s"), ("ج", "j"), ("چ", "ch"), ("ح", "h"),
    ("خ", "kh"), ("د", "d"), ("ڈ", "d"), ("ذ", "z"), ("ر", "r"),
    ("ڑ", "r"), ("ز", "z"), ("ژ", "zh"), ("س", "s"), ("ش", "sh"),
    ("ص", "s"), ("ض", "z"), ("ط", "t"), ("ظ", "z"), ("ع", "a"),
    ("غ", "gh"), ("ف", "f"), ("ق", "q"), ("ک", "k"), ("گ", "g"),
    ("ل", "l"), ("م", "m"), ("ن", "n"), ("ں", "n"), ("و", "o"),
    ("ہ", "h"), ("ھ", "h"), ("ء", ""), ("ی", "i"), ("ے", "e"),
    ("ئ", "i"), ("ؤ", "o"), ("أ", "a"), ("إ", "i"),
    # Digits
    ("۰", "0"), ("۱", "1"), ("۲", "2"), ("۳", "3"), ("۴", "4"),
    ("۵", "5"), ("۶", "6"), ("۷", "7"), ("۸", "8"), ("۹", "9"),
    # Punctuation
    ("۔", "."), ("؟", "?"), ("،", ","), ("؛", ";"),
]

# Roman -> Urdu (longest first)
ROMAN_TO_URDU = [
    # Common digraphs/trigraphs
    ("aa", "آ"), ("ee", "ی"), ("oo", "و"), ("ai", "ائی"),
    ("kh", "خ"), ("gh", "غ"), ("ch", "چ"), ("sh", "ش"),
    ("zh", "ژ"), ("th", "تھ"), ("dh", "دھ"), ("ph", "پھ"),
    ("bh", "بھ"), ("jh", "جھ"),
    # Single letters
    ("a", "ا"), ("b", "ب"), ("c", "ک"), ("d", "د"), ("e", "ے"),
    ("f", "ف"), ("g", "گ"), ("h", "ہ"), ("i", "ی"), ("j", "ج"),
    ("k", "ک"), ("l", "ل"), ("m", "م"), ("n", "ن"), ("o", "و"),
    ("p", "پ"), ("q", "ق"), ("r", "ر"), ("s", "س"), ("t", "ت"),
    ("u", "و"), ("v", "و"), ("w", "و"), ("x", "کس"), ("y", "ی"),
    ("z", "ز"),
    # Punctuation
    (".", "۔"), ("?", "؟"), (",", "،"), (";", "؛"),
]


class UrduTransliterator:
    def urdu_to_roman(self, text: str) -> str:
        out = text
        for src, tgt in URDU_TO_ROMAN:
            out = out.replace(src, tgt)
        # Remove leftover Arabic diacritics
        import re
        out = re.sub(r"[\u064B-\u0652\u0670]", "", out)
        return out

    def roman_to_urdu(self, text: str) -> str:
        out = text.lower()
        for src, tgt in ROMAN_TO_URDU:
            out = out.replace(src, tgt)
        return out
