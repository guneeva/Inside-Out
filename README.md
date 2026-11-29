# Hisslərin xəritəsi

Cümlə yazırsan, proqram onun içindəki hissləri **Inside Out** filmindəki 9 hissə görə faizlə göstərir:
Joy (Sevinc), Sadness (Kədər), Anger (Qəzəb), Fear (Qorxu), Disgust (İyrənmə), Anxiety (Narahatlıq), Envy (Həsəd), Ennui (Cansıxıntısı), Embarrassment (Utancaqlıq).

Proqram tam pulsuzdur və kompüterdə işləyir. Heç bir API açarı lazım deyil.

## Necə işləyir

Cümlə `Horizon-Labs/multilingual-zeroshot-base` modelinə (Hugging Face) verilir. Model hər hissin təsvirinə nə qədər uyğun olduğunu hesablayır, nəticələr 100%-ə normallaşdırılır və səhifədə hiss kürəsi ilə faiz zolaqları kimi göstərilir.

## İşə salmaq

1. Python 3.10 və ya daha yüksək versiya quraşdır.
2. Kitabxanaları quraşdır:
   ```
   python -m pip install -r requirements.txt
   ```
3. Proqramı işə sal:
   ```
   python app.py
   ```
   İlk işə salmada model internetdən endirilir (təxminən 1 GB), buna görə bir az gözləmək lazım ola bilər.
4. Brauzerdə `http://127.0.0.1:5050` ünvanını aç. Səhifə adətən özü açılır.

## Fayllar

- `app.py`: modeli yükləyən və cümləni analiz edən Flask serveri
- `keywords.py`: hər hiss üçün Azərbaycanca açar sözlər (yeni söz əlavə etmək asandır)
- `index.html`: istifadəçi interfeysi
- `requirements.txt`: lazımi kitabxanalar

## Qeyd

Model Azərbaycan dilində mükəmməl olmaya bilər. Mənaca yaxın hisslər (məsələn, Fear və Anxiety) bəzən qarışdırıla bilər.