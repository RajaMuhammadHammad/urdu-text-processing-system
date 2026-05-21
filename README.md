# Urdu NLP Lab — Text Processing System

A complete end-to-end NLP application for the Urdu language built with **Flask** (backend) and **HTML/CSS/JS** (frontend). Developed as a Complex Engineering Problem (CEP) submission for the NLP course.

---

## Features

| # | Feature | Approach |
|---|---------|----------|
| 1 | **Sentiment Analysis**          | Lexicon-based polarity scoring with negation and intensifier handling |
| 2 | **Text Classification**         | Multinomial Naive Bayes implemented from scratch, 5 categories (Sports, Politics, Technology, Health, Entertainment) |
| 3 | **Extractive Summarization**    | TF–IDF sentence scoring + top-k selection in original order |
| 4 | **Urdu ⇄ Roman Transliteration**| Rule-based character mapping (longest-match first) |
| 5 | **Text Statistics**             | Sentence/word/unique/stopword counts + frequency distribution |
| 6 | **Classifier Evaluation**       | Held-out test split with accuracy / precision / recall / F1 per class |

All modules sit on top of a shared `UrduPreprocessor` providing:
- Unicode normalization (Arabic-vs-Urdu character mapping)
- Diacritic removal
- Sentence tokenization (recognizes Urdu full stop `۔` and question mark `؟`)
- Word tokenization
- Stopword removal (curated list of ~70 Urdu stopwords)

---

## Project Structure

```
urdu_nlp_system/
├── app.py                         # Flask routes
├── requirements.txt
├── README.md
├── nlp_core/
│   ├── __init__.py
│   ├── preprocessor.py            # Normalization + tokenization + stopwords
│   ├── sentiment.py               # Lexicon-based sentiment analyzer
│   ├── classifier.py              # Naive Bayes classifier (from scratch)
│   ├── summarizer.py              # TF-IDF extractive summarizer
│   ├── transliterator.py          # Urdu <-> Roman rule-based
│   └── statistics.py              # Text statistics
├── templates/
│   └── index.html                 # Single-page UI
└── static/
    ├── css/styles.css
    └── js/app.js
```

---

## Setup

```bash
cd urdu_nlp_system
pip install -r requirements.txt
python app.py
```

Open <http://localhost:5000> in your browser.

The classifier is trained automatically on startup (≈50 labelled Urdu sentences across 5 categories). No external model download is required.

---

## API Endpoints

All endpoints accept `POST` requests with JSON body (`{"text": "..."}`) and return JSON.

| Endpoint              | Method | Purpose                                    |
|-----------------------|--------|--------------------------------------------|
| `/api/sentiment`      | POST   | Polarity + contributing words              |
| `/api/classify`       | POST   | Class + per-class probabilities            |
| `/api/summarize`      | POST   | Summary + per-sentence scores (`ratio` optional) |
| `/api/transliterate`  | POST   | Urdu↔Roman (`direction` field)             |
| `/api/statistics`     | POST   | Sentence/word counts, top words            |
| `/api/evaluate`       | GET    | Accuracy/P/R/F1 of the classifier          |

### Example
```bash
curl -X POST http://localhost:5000/api/sentiment \
     -H "Content-Type: application/json" \
     -d '{"text":"یہ فلم بہت اچھی تھی"}'
```

---

## Methodology Justification (for the CEP report)

### 1. Lexicon-based Sentiment Analysis
**Why this approach.** High-quality Urdu sentiment-annotated datasets are scarce, and supervised neural models (BERT/Transformers) require GBs of memory and pretraining. A curated bilingual lexicon with negation/intensifier rules is:
- Interpretable (each contributing word is shown to the user)
- Efficient (millisecond inference)
- Easy to extend by simply adding new words to the dictionaries

**Limitations.** Lexical methods miss sarcasm and context-dependent polarity. This is acknowledged in the report and is a known trade-off vs heavy deep-learning approaches.

### 2. Naive Bayes Classification
**Why this approach.** Naive Bayes is the canonical baseline for text classification and:
- Works very well on small, clean datasets (our corpus has ~50 documents)
- Outputs calibrated probability scores per class — great for UI visualization
- Implemented from scratch (no sklearn) demonstrating understanding of the underlying math (priors + Laplace smoothing + log-likelihood sum)

### 3. TF–IDF Extractive Summarization
**Why this approach.** Extractive summarization with TF–IDF preserves the author's exact wording (critical for Urdu where generative models can produce ungrammatical output) and requires no training data. Sentences are ranked, the top-k are returned in original order.

### 4. Rule-based Transliteration
Urdu↔Roman transliteration is fundamentally a character-mapping problem with well-defined rules. A neural seq2seq model would be overkill and require parallel data we do not have. Longest-match-first lookup handles digraphs like `کھ → kh`.

---

## Sample Results

```
Input:  یہ فلم بہت اچھی تھی اور اداکاری زبردست تھی
Output: { label: "Positive", score: 4.05, confidence: 0.81 }

Input:  پاکستانی ٹیم نے فائنل میچ جیت لیا
Output: { predicted_class: "Sports", probabilities: { Sports: 0.71, ... } }
```

Sample classifier evaluation (held-out 20% of 50 documents):
- Accuracy ≈ 80–90%
- F1 per class typically 0.75–1.00 (varies with the random split seed)

---

## Software Engineering Aspects

- **Modular architecture** — every NLP capability lives in its own module under `nlp_core/`, with `UrduPreprocessor` as a shared dependency.
- **Separation of concerns** — Flask is purely the transport layer; all NLP logic is in plain Python and is independently testable.
- **REST API** — clean JSON contract makes the system reusable from any frontend (web, mobile, CLI).
- **Error handling** — all endpoints wrap exceptions and return informative JSON errors.
- **Stateless services** — easy to containerize / scale horizontally.

---

## Extending the System

- **Larger training corpus**: extend `TRAINING_DATA` in `classifier.py` or load from a CSV. The same Naive Bayes implementation will handle thousands of documents.
- **More sentiment words**: add entries to `POSITIVE_WORDS` / `NEGATIVE_WORDS` in `sentiment.py`.
- **Other languages**: replace the preprocessor's stopwords + normalization map.
