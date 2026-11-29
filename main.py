from transformers import pipeline

MODEL = "Horizon-Labs/multilingual-zeroshot-base"

# Inside Out hissləri -> modelə veriləcək təsvir (ingiliscə daha yaxşı işləyir)
EMOTIONS = {
    "Joy (Sevinc)": "joy and happiness",
    "Sadness (Kədər)": "sadness and sorrow",
    "Anger (Qəzəb)": "anger and irritation",
    "Fear (Qorxu)": "fear and being scared",
    "Disgust (İyrənmə)": "disgust and revulsion",
    "Anxiety (Narahatlıq)": "anxiety and worry about what might happen",
    "Envy (Həsəd)": "envy and jealousy",
    "Ennui (Cansıxıntısı)": "boredom and indifference",
    "Embarrassment (Utancaqlıq)": "embarrassment and awkwardness",
}

TEMPLATE = "This text expresses {}."


def load_brain():
    """Modeli yükləyir. İlk işə salanda internetdən endirir, sonra kompüterdə saxlanılır."""
    print("Model yüklənir, bir az gözləyin...")
    return pipeline("zero-shot-classification", model=MODEL)


def analyze(brain, text):
    """Cümləni oxuyur, hər hiss üçün faiz qaytarır (cəmi 100%)."""
    result = brain(
        text,
        candidate_labels=list(EMOTIONS.values()),
        hypothesis_template=TEMPLATE,
        multi_label=True,
    )
    description_to_name = {v: k for k, v in EMOTIONS.items()}
    scores = {description_to_name[l]: s for l, s in zip(result["labels"], result["scores"])}

    total = sum(scores.values()) or 1
    percents = {name: score / total * 100 for name, score in scores.items()}
    return dict(sorted(percents.items(), key=lambda x: x[1], reverse=True))


def show(percents):
    for name, pct in percents.items():
        bar = "█" * int(pct / 2)
        print(f"{name:<28} {pct:5.1f}%  {bar}")


if __name__ == "__main__":
    brain = load_brain()

    tests = [
        "Bu gün çox xoşbəxtəm",
        "Akt zalına girdikdə hər kəs üzünü döndərib mənə baxanda bir az qəribə oldum",
    ]
    for t in tests:
        print(f"\nCümlə: {t}")
        show(analyze(brain, t))

    print("\n--- İndi özün cümlə yaz (çıxmaq üçün boş buraxıb Enter bas) ---")
    while True:
        text = input("\nCümlə: ").strip()
        if not text:
            break
        show(analyze(brain, text))