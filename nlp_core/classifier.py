"""
Urdu Text Classifier
- Multinomial Naive Bayes implemented from scratch (no sklearn dependency required)
- Categories: Sports, Politics, Technology, Health, Entertainment
- Trained on a built-in seed corpus (extendable)
- Returns predicted label + probabilities for all classes
- Has an evaluate() routine producing accuracy / per-class precision & recall
"""
import math
import random
from collections import defaultdict, Counter


# ------ Built-in training corpus (Urdu) -------
TRAINING_DATA = [
    # Sports (20 examples)
    ("پاکستان کرکٹ ٹیم نے ہندوستان کو شکست دے دی", "Sports"),
    ("بابر اعظم نے شاندار سنچری بنائی", "Sports"),
    ("فٹبال ورلڈ کپ کا فائنل میچ کل ہوگا", "Sports"),
    ("ہاکی کے کھلاڑیوں نے بہترین کارکردگی دکھائی", "Sports"),
    ("کرکٹ میچ میں بولر نے پانچ وکٹیں حاصل کیں", "Sports"),
    ("ٹیم نے ٹورنامنٹ جیت لیا اور ٹرافی اٹھائی", "Sports"),
    ("کھلاڑیوں نے میدان میں زبردست کھیل پیش کیا", "Sports"),
    ("اولمپکس میں پاکستانی ایتھلیٹ نے گولڈ میڈل جیتا", "Sports"),
    ("کپتان نے ٹاس جیت کر پہلے بیٹنگ کا فیصلہ کیا", "Sports"),
    ("اسٹیڈیم میں شائقین نے ٹیم کو خوب سراہا", "Sports"),
    ("بلے باز نے چھکا لگا کر میچ جتوا دیا", "Sports"),
    ("کوچ نے ٹیم کی کارکردگی پر اطمینان کا اظہار کیا", "Sports"),
    ("ٹینس کے کھلاڑی نے ٹورنامنٹ جیت لیا", "Sports"),
    ("اسکواش کے قومی چیمپئن نے انعام حاصل کیا", "Sports"),
    ("کرکٹ بورڈ نے نئے کھلاڑیوں کا انتخاب کیا", "Sports"),
    ("فائنل میچ میں سنسنی خیز مقابلہ ہوا", "Sports"),
    ("ٹیم نے سیریز جیت کر تاریخ رقم کر دی", "Sports"),
    ("کھلاڑی نے زخمی ہونے کے باوجود کھیل جاری رکھا", "Sports"),
    ("بیٹنگ آرڈر میں تبدیلی کا فیصلہ کیا گیا", "Sports"),
    ("ورلڈ کپ کے میچز ٹیلی ویژن پر براہ راست نشر ہوں گے", "Sports"),

    # Politics (20 examples)
    ("وزیراعظم نے قومی اسمبلی سے خطاب کیا", "Politics"),
    ("صدر مملکت نے نئے قانون کی منظوری دے دی", "Politics"),
    ("حکومت نے نیا بجٹ پیش کیا ہے", "Politics"),
    ("اپوزیشن نے حکومتی پالیسی کی مخالفت کی", "Politics"),
    ("الیکشن کمیشن نے انتخابات کی تاریخ کا اعلان کیا", "Politics"),
    ("سیاسی جماعتوں نے اتحاد بنانے کا فیصلہ کیا", "Politics"),
    ("پارلیمنٹ میں اہم بل پر بحث جاری ہے", "Politics"),
    ("وزیر خارجہ نے بین الاقوامی دورے کا اعلان کیا", "Politics"),
    ("صوبائی حکومت نے ترقیاتی منصوبے کا افتتاح کیا", "Politics"),
    ("جلسے میں رہنماؤں نے عوام سے خطاب کیا", "Politics"),
    ("سینیٹ نے قانون سازی کے عمل میں حصہ لیا", "Politics"),
    ("وزیراعلیٰ نے صوبائی کابینہ کا اجلاس بلایا", "Politics"),
    ("عدالت نے سیاستدان کے خلاف فیصلہ سنایا", "Politics"),
    ("سیاسی جماعت نے نیا منشور جاری کیا", "Politics"),
    ("انتخابی مہم زور و شور سے جاری ہے", "Politics"),
    ("امن مذاکرات میں اہم پیش رفت ہوئی", "Politics"),
    ("سفیر نے دوسرے ملک سے ملاقات کی", "Politics"),
    ("قومی اسمبلی نے قرارداد منظور کر لی", "Politics"),
    ("سیاسی بحران پر تبصرہ نگاروں نے رائے دی", "Politics"),
    ("حکومت اور اپوزیشن کے درمیان مذاکرات ہوئے", "Politics"),

    # Technology (20 examples)
    ("نیا اسمارٹ فون بازار میں متعارف کرایا گیا", "Technology"),
    ("کمپنی نے جدید سافٹ ویئر متعارف کروایا", "Technology"),
    ("مصنوعی ذہانت ٹیکنالوجی میں انقلاب لا رہی ہے", "Technology"),
    ("انٹرنیٹ کی رفتار میں اضافہ کیا گیا ہے", "Technology"),
    ("کمپیوٹر سائنس میں نئی تحقیق سامنے آئی", "Technology"),
    ("ایپلیکیشن کا نیا ورژن جاری کر دیا گیا", "Technology"),
    ("روبوٹ ٹیکنالوجی میں تیزی سے ترقی ہو رہی ہے", "Technology"),
    ("5جی نیٹ ورک کی سہولت فراہم کی جا رہی ہے", "Technology"),
    ("ڈیٹا سائنس کا میدان دن بدن وسیع ہو رہا ہے", "Technology"),
    ("کلاؤڈ کمپیوٹنگ کا استعمال بڑھ رہا ہے", "Technology"),
    ("سائبر سیکیورٹی کے ماہرین نے خبردار کیا", "Technology"),
    ("نیا ویب براؤزر زیادہ تیز رفتار ہے", "Technology"),
    ("پروگرامر نے نیا الگورتھم تیار کیا", "Technology"),
    ("سوشل میڈیا پلیٹ فارم پر نئے فیچرز شامل کیے گئے", "Technology"),
    ("بلاک چین ٹیکنالوجی پر تحقیق کی جا رہی ہے", "Technology"),
    ("الیکٹرک گاڑیوں کی فروخت میں اضافہ", "Technology"),
    ("ڈرون ٹیکنالوجی نے زراعت میں مدد فراہم کی", "Technology"),
    ("کمپنی نے نیا چپ ڈیزائن متعارف کرایا", "Technology"),
    ("ورچوئل ریئلٹی گیمز کا چلن بڑھ رہا ہے", "Technology"),
    ("سائنسدانوں نے کوانٹم کمپیوٹر پر کام شروع کیا", "Technology"),

    # Health (20 examples)
    ("ڈاکٹر نے مریض کا کامیاب آپریشن کیا", "Health"),
    ("ہسپتال میں نئی دوا متعارف کرائی گئی", "Health"),
    ("صحت مند غذا انسان کو توانائی دیتی ہے", "Health"),
    ("ورزش کرنا جسمانی صحت کے لئے ضروری ہے", "Health"),
    ("کرونا وائرس کی نئی قسم سامنے آئی ہے", "Health"),
    ("ویکسین مہم پورے ملک میں جاری ہے", "Health"),
    ("شوگر کے مریضوں کو احتیاط برتنی چاہئے", "Health"),
    ("بلڈ پریشر کنٹرول کرنا بہت اہم ہے", "Health"),
    ("بچوں کی صحت کا خاص خیال رکھنا چاہئے", "Health"),
    ("طبی ماہرین نے نیا علاج دریافت کیا", "Health"),
    ("کینسر کا مرض دنیا بھر میں پھیل رہا ہے", "Health"),
    ("دل کے امراض سے بچاؤ کے لیے ورزش کریں", "Health"),
    ("سرجن نے دل کا کامیاب آپریشن کیا", "Health"),
    ("نرسوں نے مریضوں کی خدمت میں دن رات گزارے", "Health"),
    ("ڈاکٹروں کی ٹیم نے جان بچا لی", "Health"),
    ("صحت کا عالمی دن منایا گیا", "Health"),
    ("بیماری کی روک تھام کے لیے حفاظتی تدابیر اپنائیں", "Health"),
    ("ادویات کی قیمتوں میں کمی کا اعلان", "Health"),
    ("بچوں کو حفاظتی ٹیکے لگوانا ضروری ہے", "Health"),
    ("ذہنی صحت پر بھی توجہ دینا ضروری ہے", "Health"),

    # Entertainment (20 examples)
    ("نئی فلم سینما گھروں میں ریلیز ہو گئی", "Entertainment"),
    ("اداکار نے بہترین اداکاری پر ایوارڈ جیتا", "Entertainment"),
    ("گلوکار کا نیا گانا بہت مقبول ہو گیا", "Entertainment"),
    ("ٹی وی ڈرامہ ناظرین میں مقبول ہو رہا ہے", "Entertainment"),
    ("فلم کی شوٹنگ مکمل ہو چکی ہے", "Entertainment"),
    ("موسیقی کا پروگرام بہت کامیاب رہا", "Entertainment"),
    ("اداکارہ نے انٹرویو میں دلچسپ باتیں بتائیں", "Entertainment"),
    ("کنسرٹ میں ہزاروں لوگوں نے شرکت کی", "Entertainment"),
    ("ہدایت کار کی نئی فلم زیر تکمیل ہے", "Entertainment"),
    ("ایوارڈ تقریب میں ستاروں کی کہکشاں سجی", "Entertainment"),
    ("فلم کا ٹریلر ریلیز ہوتے ہی وائرل ہو گیا", "Entertainment"),
    ("اداکار نے نئے ڈرامے میں مرکزی کردار ادا کیا", "Entertainment"),
    ("نئی البم کے گانے سپر ہٹ ثابت ہوئے", "Entertainment"),
    ("ریئلٹی شو کا فائنل آج رات نشر کیا جائے گا", "Entertainment"),
    ("فلم ساز نے نئے پروجیکٹ کا اعلان کیا", "Entertainment"),
    ("اسٹیج ڈرامہ سامعین میں مقبول ہو گیا", "Entertainment"),
    ("کامیڈین نے اپنی پرفارمنس سے سب کو ہنسایا", "Entertainment"),
    ("فلم کے گانوں نے بزنس کو فروغ دیا", "Entertainment"),
    ("ٹی وی سیریل کی کہانی نے ناظرین کو جکڑ لیا", "Entertainment"),
    ("شو میں مہمان فنکاروں نے شرکت کی", "Entertainment"),
]


class UrduTextClassifier:
    def __init__(self, preprocessor):
        self.pre = preprocessor
        self.classes = []
        self.class_priors = {}                     # P(c)
        self.word_likelihoods = {}                 # P(w | c)
        self.class_word_totals = {}                # total token count per class
        self.vocab = set()
        self.trained = False
        self._test_data = []                       # held-out for evaluate()

    # ----- Training -----
    def _tokenize(self, text):
        toks = self.pre.preprocess(text, remove_stops=True)
        return toks

    def train(self, data=None, test_ratio: float = 0.2, seed: int = 42):
        data = data if data is not None else TRAINING_DATA[:]
        rng = random.Random(seed)
        rng.shuffle(data)

        # train / test split
        split = int(len(data) * (1 - test_ratio))
        train_data = data[:split]
        self._test_data = data[split:]

        # Counters
        class_counts = Counter()
        word_counts_per_class = defaultdict(Counter)
        class_word_totals = Counter()

        for text, label in train_data:
            tokens = self._tokenize(text)
            class_counts[label] += 1
            for w in tokens:
                word_counts_per_class[label][w] += 1
                class_word_totals[label] += 1
                self.vocab.add(w)

        self.classes = sorted(class_counts.keys())
        total_docs = sum(class_counts.values())

        # priors
        self.class_priors = {c: class_counts[c] / total_docs for c in self.classes}

        # likelihoods with Laplace smoothing
        V = len(self.vocab)
        self.word_likelihoods = {}
        for c in self.classes:
            self.word_likelihoods[c] = {}
            denom = class_word_totals[c] + V
            for w in self.vocab:
                self.word_likelihoods[c][w] = (word_counts_per_class[c][w] + 1) / denom

        self.class_word_totals = dict(class_word_totals)
        self.trained = True

    # ----- Prediction -----
    def classify(self, text: str):
        if not self.trained:
            self.train()

        tokens = self._tokenize(text)
        V = len(self.vocab)

        # log-probabilities
        log_scores = {}
        for c in self.classes:
            log_p = math.log(self.class_priors[c])
            denom = self.class_word_totals[c] + V
            for w in tokens:
                if w in self.vocab:
                    log_p += math.log(self.word_likelihoods[c][w])
                else:
                    log_p += math.log(1 / denom)  # unseen word smoothing
            log_scores[c] = log_p

        # normalize to probabilities
        max_log = max(log_scores.values())
        unnorm = {c: math.exp(log_scores[c] - max_log) for c in self.classes}
        total = sum(unnorm.values())
        probs = {c: round(unnorm[c] / total, 4) for c in self.classes}

        predicted = max(probs, key=probs.get)
        return {
            "input": text,
            "predicted_class": predicted,
            "probabilities": probs,
            "tokens": tokens,
        }

    # ----- Evaluation -----
    def evaluate(self):
        """Compute accuracy / per-class precision & recall on held-out set."""
        if not self.trained:
            self.train()
        if not self._test_data:
            return {"error": "No test data available."}

        y_true = []
        y_pred = []
        per_example = []
        for text, true_label in self._test_data:
            result = self.classify(text)
            y_true.append(true_label)
            y_pred.append(result["predicted_class"])
            per_example.append({
                "text": text,
                "true": true_label,
                "predicted": result["predicted_class"],
                "correct": true_label == result["predicted_class"],
            })

        # Accuracy
        correct = sum(1 for a, b in zip(y_true, y_pred) if a == b)
        accuracy = correct / len(y_true)

        # Per-class
        per_class = {}
        for c in self.classes:
            tp = sum(1 for t, p in zip(y_true, y_pred) if t == c and p == c)
            fp = sum(1 for t, p in zip(y_true, y_pred) if t != c and p == c)
            fn = sum(1 for t, p in zip(y_true, y_pred) if t == c and p != c)
            precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
            recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
            f1 = (2 * precision * recall / (precision + recall)) if (precision + recall) > 0 else 0.0
            per_class[c] = {
                "precision": round(precision, 3),
                "recall": round(recall, 3),
                "f1": round(f1, 3),
                "support": sum(1 for t in y_true if t == c),
            }

        return {
            "accuracy": round(accuracy, 3),
            "per_class": per_class,
            "test_size": len(y_true),
            "train_size": len(TRAINING_DATA) - len(y_true),
            "vocab_size": len(self.vocab),
            "examples": per_example,
        }