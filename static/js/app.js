/* Urdu NLP Lab — frontend logic */

// ----- Tab switching -----
document.querySelectorAll('.tab').forEach(btn => {
  btn.addEventListener('click', () => {
    document.querySelectorAll('.tab').forEach(b => b.classList.remove('active'));
    document.querySelectorAll('.panel').forEach(p => p.classList.remove('active'));
    btn.classList.add('active');
    document.getElementById('panel-' + btn.dataset.tab).classList.add('active');
  });
});

// ----- Sample texts -----
const SAMPLES = {
  sentiment: [
    'یہ فلم بہت اچھی تھی اور اداکاری شاندار تھی',
    'کھانا بہت برا تھا اور سروس بھی خراب تھی',
    'موسم نہایت خوشگوار ہے',
    'یہ کتاب بے حد بورنگ ہے اور بکواس ہے',
    'پروڈکٹ اچھا نہیں ہے، بالکل ناقص ہے',
  ],
  classify: [
    'پاکستانی ٹیم نے فائنل میچ میں جیت حاصل کی اور ٹرافی اپنے نام کی',
    'حکومت نے نیا تعلیمی قانون پارلیمنٹ میں پیش کر دیا',
    'گوگل نے مصنوعی ذہانت پر مبنی نیا ٹول جاری کیا ہے',
    'ڈاکٹروں نے کرونا کی نئی قسم کے بارے میں خبردار کیا ہے',
    'نئی فلم نے باکس آفس پر کامیابی کے ریکارڈ توڑ دیے',
  ],
  summarize: [
    'پاکستان ایک خوبصورت ملک ہے۔ شمالی علاقہ جات بے حد دلکش ہیں۔ ہنزہ، سوات اور کاغان مشہور سیاحتی مقامات ہیں۔ یہاں کے لوگ مہمان نواز ہیں۔ کھانے بہت لذیذ ہیں۔ پاکستان کی ثقافت رنگین ہے۔ ہر علاقے کا اپنا انداز ہے۔ موسم بھی متنوع ہیں۔',
  ],
  translit: [
    'میرا نام احمد ہے اور میں لاہور سے ہوں',
    'پاکستان زندہ باد',
    'اسلام علیکم، آپ کیسے ہیں',
  ],
  stats: [
    'پاکستان میں چار موسم ہوتے ہیں۔ موسم بہار میں پھول کھلتے ہیں۔ گرمیوں میں موسم گرم ہوتا ہے۔ خزاں میں پتے گرتے ہیں۔ سردیوں میں برف باری ہوتی ہے۔',
  ],
};

function loadSample(tab) {
  const samples = SAMPLES[tab];
  const next = samples[Math.floor(Math.random() * samples.length)];
  const inputId = {
    sentiment: 'sentiment-input',
    classify: 'classify-input',
    summarize: 'summarize-input',
    translit: 'translit-input',
    stats: 'stats-input',
  }[tab];
  if (inputId) document.getElementById(inputId).value = next;
}

// ----- API helper -----
async function callApi(endpoint, payload) {
  const resp = await fetch('/api/' + endpoint, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  });
  return resp.json();
}

function showLoading(outputId, msg = 'Processing...') {
  const el = document.getElementById(outputId);
  el.classList.remove('empty');
  el.innerHTML = '<div class="loading">' + msg + '</div>';
}

function showError(outputId, msg) {
  const el = document.getElementById(outputId);
  el.classList.remove('empty');
  el.innerHTML = '<div class="error">' + escapeHtml(msg) + '</div>';
}

function escapeHtml(s) {
  return String(s)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;');
}

// ====================== SENTIMENT ======================
async function runSentiment() {
  const text = document.getElementById('sentiment-input').value.trim();
  if (!text) return showError('sentiment-output', 'Please enter some text.');
  showLoading('sentiment-output');
  const data = await callApi('sentiment', { text });
  if (data.error) return showError('sentiment-output', data.error);

  const labelClass = data.label.toLowerCase();
  const contributorsHtml = data.contributors.length
    ? data.contributors.map(c => {
        const cls = c.final_score > 0 ? 'pos' : 'neg';
        return `<span class="token ${cls}" title="score: ${c.final_score}${c.negated ? ' (negated)' : ''}">${escapeHtml(c.word)}</span>`;
      }).join('')
    : '<span class="token">— no sentiment-bearing words —</span>';

  document.getElementById('sentiment-output').innerHTML = `
    <div class="result-header">
      <h3>Sentiment Result</h3>
      <span class="badge ${labelClass}">${data.label}</span>
    </div>
    <div class="metric-row">
      <div class="metric"><div class="metric-label">Polarity</div><div class="metric-value">${data.score}</div></div>
      <div class="metric"><div class="metric-label">Confidence</div><div class="metric-value">${(data.confidence * 100).toFixed(1)}%</div></div>
      <div class="metric"><div class="metric-label">Tokens</div><div class="metric-value">${data.tokens.length}</div></div>
    </div>
    <div class="section-title">Sentiment-bearing words</div>
    <div class="token-list">${contributorsHtml}</div>
  `;
}

// ====================== CLASSIFY ======================
async function runClassify() {
  const text = document.getElementById('classify-input').value.trim();
  if (!text) return showError('classify-output', 'Please enter some text.');
  showLoading('classify-output');
  const data = await callApi('classify', { text });
  if (data.error) return showError('classify-output', data.error);

  const sorted = Object.entries(data.probabilities).sort((a, b) => b[1] - a[1]);
  const top = sorted[0][0];
  const probBars = sorted.map(([cls, p]) => `
    <div class="prob-bar ${cls === top ? 'top' : ''}">
      <span class="label">${escapeHtml(cls)}</span>
      <div class="track"><div class="fill" style="width:${(p * 100).toFixed(1)}%;"></div></div>
      <span class="value">${(p * 100).toFixed(2)}%</span>
    </div>
  `).join('');

  document.getElementById('classify-output').innerHTML = `
    <div class="result-header">
      <h3>Classification Result</h3>
      <span class="badge neutral">${escapeHtml(data.predicted_class)}</span>
    </div>
    <div class="section-title">Class probabilities</div>
    <div class="prob-bar-list">${probBars}</div>
    <div class="section-title">Tokens (after stopword removal)</div>
    <div class="token-list">${data.tokens.map(t => `<span class="token">${escapeHtml(t)}</span>`).join('')}</div>
  `;
}

// ====================== SUMMARIZE ======================
async function runSummarize() {
  const text = document.getElementById('summarize-input').value.trim();
  const ratio = parseFloat(document.getElementById('ratio-slider').value);
  if (!text) return showError('summarize-output', 'Please enter some text.');
  showLoading('summarize-output');
  const data = await callApi('summarize', { text, ratio });
  if (data.error) return showError('summarize-output', data.error);

  const sentencesHtml = data.sentence_scores.map(s => `
    <div class="sentence-item ${s.selected ? 'selected' : ''}">
      <span class="score">score: ${s.score}</span>
      ${escapeHtml(s.sentence)}
    </div>
  `).join('');

  document.getElementById('summarize-output').innerHTML = `
    <div class="result-header">
      <h3>Summary</h3>
      <span class="badge neutral">${data.summary_sentence_count} / ${data.original_sentence_count} sentences</span>
    </div>
    <div class="translit-block">${escapeHtml(data.summary)}</div>
    <div class="metric-row">
      <div class="metric"><div class="metric-label">Compression</div><div class="metric-value">${(data.compression_ratio * 100).toFixed(0)}%</div></div>
      <div class="metric"><div class="metric-label">Selected</div><div class="metric-value">${data.summary_sentence_count}</div></div>
      <div class="metric"><div class="metric-label">Total</div><div class="metric-value">${data.original_sentence_count}</div></div>
    </div>
    <div class="section-title">Sentence ranking (selected = part of summary)</div>
    <div class="sentence-list">${sentencesHtml}</div>
  `;
}

// ====================== TRANSLITERATE ======================
async function runTransliterate() {
  const text = document.getElementById('translit-input').value.trim();
  const direction = document.getElementById('translit-direction').value;
  if (!text) return showError('translit-output', 'Please enter some text.');
  showLoading('translit-output');
  const data = await callApi('transliterate', { text, direction });
  if (data.error) return showError('translit-output', data.error);

  const inIsUrdu = direction === 'urdu_to_roman';
  document.getElementById('translit-output').innerHTML = `
    <div class="result-header">
      <h3>Transliteration</h3>
      <span class="badge neutral">${direction === 'urdu_to_roman' ? 'Urdu → Roman' : 'Roman → Urdu'}</span>
    </div>
    <div class="section-title">Input</div>
    <div class="translit-block ${inIsUrdu ? '' : 'ltr'}">${escapeHtml(data.input)}</div>
    <div class="section-title">Output</div>
    <div class="translit-block ${inIsUrdu ? 'ltr' : ''}">${escapeHtml(data.output)}</div>
  `;
}

// ====================== STATS ======================
async function runStats() {
  const text = document.getElementById('stats-input').value.trim();
  if (!text) return showError('stats-output', 'Please enter some text.');
  showLoading('stats-output');
  const data = await callApi('statistics', { text });
  if (data.error) return showError('stats-output', data.error);

  const wordsHtml = data.top_words.length
    ? `<table class="word-table">
        <thead><tr><th>Word</th><th class="count-cell">Frequency</th></tr></thead>
        <tbody>
          ${data.top_words.map(w => `
            <tr><td class="urdu-word">${escapeHtml(w.word)}</td><td class="count-cell">${w.count}</td></tr>
          `).join('')}
        </tbody>
      </table>`
    : '<p>No content words found.</p>';

  document.getElementById('stats-output').innerHTML = `
    <div class="result-header">
      <h3>Text Statistics</h3>
    </div>
    <div class="metric-row">
      <div class="metric"><div class="metric-label">Sentences</div><div class="metric-value">${data.sentence_count}</div></div>
      <div class="metric"><div class="metric-label">Words</div><div class="metric-value">${data.word_count}</div></div>
      <div class="metric"><div class="metric-label">Unique</div><div class="metric-value">${data.unique_word_count}</div></div>
      <div class="metric"><div class="metric-label">Characters</div><div class="metric-value">${data.char_count}</div></div>
    </div>
    <div class="metric-row">
      <div class="metric"><div class="metric-label">Stopwords</div><div class="metric-value">${data.stopword_count}</div></div>
      <div class="metric"><div class="metric-label">Avg sent. len</div><div class="metric-value">${data.avg_sentence_length}</div></div>
      <div class="metric"><div class="metric-label">Avg word len</div><div class="metric-value">${data.avg_word_length}</div></div>
      <div class="metric"><div class="metric-label">Read time</div><div class="metric-value">${data.reading_time_minutes}m</div></div>
    </div>
    <div class="section-title">Top words (content only)</div>
    ${wordsHtml}
  `;
}

// ====================== EVALUATE ======================
async function runEvaluate() {
  showLoading('evaluate-output');
  const resp = await fetch('/api/evaluate');
  const data = await resp.json();
  if (data.error) return showError('evaluate-output', data.error);

  const perClassRows = Object.entries(data.per_class).map(([cls, m]) => `
    <tr>
      <td>${escapeHtml(cls)}</td>
      <td class="num">${m.precision}</td>
      <td class="num">${m.recall}</td>
      <td class="num">${m.f1}</td>
      <td class="num">${m.support}</td>
    </tr>
  `).join('');

  const exampleRows = data.examples.map(e => `
    <div class="example ${e.correct ? 'correct' : 'wrong'}">
      <div class="text-urdu">${escapeHtml(e.text)}</div>
      <div class="labels">true: ${escapeHtml(e.true)} &middot; predicted: ${escapeHtml(e.predicted)} &middot; ${e.correct ? '✓' : '✗'}</div>
    </div>
  `).join('');

  document.getElementById('evaluate-output').innerHTML = `
    <div class="eval-summary">
      <div class="big-number">${(data.accuracy * 100).toFixed(1)}%</div>
      <div class="label">Accuracy on held-out set</div>
    </div>
    <div class="metric-row">
      <div class="metric"><div class="metric-label">Train size</div><div class="metric-value">${data.train_size}</div></div>
      <div class="metric"><div class="metric-label">Test size</div><div class="metric-value">${data.test_size}</div></div>
      <div class="metric"><div class="metric-label">Vocab</div><div class="metric-value">${data.vocab_size}</div></div>
    </div>
    <div class="section-title">Per-class metrics</div>
    <table class="eval-table">
      <thead><tr><th>Class</th><th>Precision</th><th>Recall</th><th>F1</th><th>Support</th></tr></thead>
      <tbody>${perClassRows}</tbody>
    </table>
    <div class="section-title">Test examples</div>
    <div class="example-list">${exampleRows}</div>
  `;
}
