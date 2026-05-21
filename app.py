"""
Urdu Text Processing System
A Flask-based NLP application offering:
  1. Sentiment Analysis (lexicon-based)
  2. Text Classification (Naive Bayes)
  3. Extractive Text Summarization (TextRank-inspired)
  4. Urdu <-> Roman-Urdu Transliteration
  5. Tokenization & Word/Char statistics
  6. Stopword removal & frequency analysis

Author: CEP Project - NLP
"""

from flask import Flask, render_template, request, jsonify
from nlp_core.preprocessor import UrduPreprocessor
from nlp_core.sentiment import UrduSentimentAnalyzer
from nlp_core.classifier import UrduTextClassifier
from nlp_core.summarizer import UrduSummarizer
from nlp_core.transliterator import UrduTransliterator
from nlp_core.statistics import TextStatistics
import traceback

app = Flask(__name__)

# ---------- Initialize all NLP modules at startup ----------
preprocessor   = UrduPreprocessor()
sentiment      = UrduSentimentAnalyzer(preprocessor)
classifier     = UrduTextClassifier(preprocessor)
summarizer     = UrduSummarizer(preprocessor)
transliterator = UrduTransliterator()
stats_engine   = TextStatistics(preprocessor)

# Train the classifier once on startup using built-in corpus
classifier.train()
print("[startup] All NLP modules initialized and classifier trained.")


# ---------- Routes ----------
@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/sentiment", methods=["POST"])
def api_sentiment():
    try:
        text = (request.json or {}).get("text", "").strip()
        if not text:
            return jsonify({"error": "Please provide some Urdu text."}), 400
        result = sentiment.analyze(text)
        return jsonify(result)
    except Exception as e:
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500


@app.route("/api/classify", methods=["POST"])
def api_classify():
    try:
        text = (request.json or {}).get("text", "").strip()
        if not text:
            return jsonify({"error": "Please provide some Urdu text."}), 400
        result = classifier.classify(text)
        return jsonify(result)
    except Exception as e:
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500


@app.route("/api/summarize", methods=["POST"])
def api_summarize():
    try:
        data = request.json or {}
        text = data.get("text", "").strip()
        ratio = float(data.get("ratio", 0.4))
        if not text:
            return jsonify({"error": "Please provide some Urdu text."}), 400
        result = summarizer.summarize(text, ratio=ratio)
        return jsonify(result)
    except Exception as e:
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500


@app.route("/api/transliterate", methods=["POST"])
def api_transliterate():
    try:
        data = request.json or {}
        text = data.get("text", "").strip()
        direction = data.get("direction", "urdu_to_roman")  # or roman_to_urdu
        if not text:
            return jsonify({"error": "Please provide some text."}), 400
        if direction == "urdu_to_roman":
            output = transliterator.urdu_to_roman(text)
        else:
            output = transliterator.roman_to_urdu(text)
        return jsonify({"input": text, "output": output, "direction": direction})
    except Exception as e:
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500


@app.route("/api/statistics", methods=["POST"])
def api_statistics():
    try:
        text = (request.json or {}).get("text", "").strip()
        if not text:
            return jsonify({"error": "Please provide some Urdu text."}), 400
        result = stats_engine.compute(text)
        return jsonify(result)
    except Exception as e:
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500


@app.route("/api/evaluate", methods=["GET"])
def api_evaluate():
    """Returns precision / recall / accuracy metrics for the classifier on a held-out test set."""
    try:
        metrics = classifier.evaluate()
        return jsonify(metrics)
    except Exception as e:
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)