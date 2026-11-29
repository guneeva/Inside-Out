import threading
import traceback
import webbrowser
from pathlib import Path

from flask import Flask, jsonify, request, send_file
from transformers import pipeline
from werkzeug.exceptions import HTTPException

from keywords import keyword_counts

MODEL = "Horizon-Labs/multilingual-zeroshot-base"
TEMPLATE = "This text expresses {}."
HERE = Path(__file__).parent

# (açar, ad, Azərbaycanca ad, rəng, modelə verilən təsvir)
EMOTIONS = [
    ("joy", "Joy", "Sevinc", "#FFC93C", "joy and happiness"),
    ("sadness", "Sadness", "Kədər", "#3D7BFF", "sadness and sorrow"),
    ("anger", "Anger", "Qəzəb", "#FF4B3E", "anger and irritation"),
    ("fear", "Fear", "Qorxu", "#9B5DE5", "fear and being scared"),
    ("disgust", "Disgust", "İyrənmə", "#5CC04A", "disgust and revulsion"),
    ("anxiety", "Anxiety", "Narahatlıq", "#FF8A2B", "anxiety and worry about what might happen"),
    ("envy", "Envy", "Həsəd", "#2EC4B6", "envy and jealousy"),
    ("ennui", "Ennui", "Cansıxıntısı", "#8C84F0", "boredom and indifference"),
    ("embarrassment", "Embarrassment", "Utancaqlıq", "#FF7EB6", "embarrassment and awkwardness"),
]
BY_DESCRIPTION = {e[4]: e for e in EMOTIONS}

print("Model yüklənir. İlk dəfə internetdən endirilir, bir az gözləyin...")
brain = pipeline("zero-shot-classification", model=MODEL)
print("Model hazırdır.")

app = Flask(__name__)


@app.errorhandler(Exception)
def handle_error(e):
    if isinstance(e, HTTPException):
        return jsonify(error=e.description), e.code
    traceback.print_exc()
    return jsonify(error=f"{type(e).__name__}: {e}"), 500


@app.get("/")
def index():
    return send_file(HERE / "index.html")


@app.post("/analyze")
def analyze():
    text = (request.get_json(silent=True) or {}).get("text", "").strip()
    if not text:
        return jsonify(error="Cümlə boşdur."), 400
    if len(text) > 1000:
        return jsonify(error="Cümlə çox uzundur. 1000 simvoldan qısa yaz."), 400

    result = brain(
        text,
        candidate_labels=[e[4] for e in EMOTIONS],
        hypothesis_template=TEMPLATE,
        multi_label=True,
    )
    total = sum(result["scores"]) or 1
    model = {BY_DESCRIPTION[l][0]: s / total for l, s in zip(result["labels"], result["scores"])}

    # Açar söz tapılıbsa, onların payı 75%, modelin payı 25% olur.
    # Tapılmayıbsa, nəticəni yalnız model verir.
    counts, matched = keyword_counts(text)
    kw_total = sum(counts.values())
    print(f"[analiz] {text!r} -> tapılan açar sözlər: {matched}")

    rows = []
    for key, name, az, color, _ in EMOTIONS:
        if kw_total:
            score = 0.25 * model[key] + 0.75 * counts[key] / kw_total
        else:
            score = model[key]
        rows.append({"key": key, "name": name, "az": az, "color": color, "percent": round(score * 100, 1)})
    rows.sort(key=lambda r: r["percent"], reverse=True)
    return jsonify(results=rows, matched=matched)


if __name__ == "__main__":
    PORT = 5052
    print(f"Proqram hazırdır. Brauzerdə bu ünvanı aç: http://127.0.0.1:{PORT}")
    threading.Timer(1.0, lambda: webbrowser.open(f"http://127.0.0.1:{PORT}")).start()
    app.run(host="127.0.0.1", port=PORT, debug=False)