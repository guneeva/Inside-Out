"""Hisslər üçün açar sözlər.

Qaydalar:
- Hər söz sözün KÖKÜDÜR və sözün əvvəlindən axtarılır: "utan" sözü
  utandım, utanıram, utanc və s. hamısını tapır.
- Sözün sonunda | işarəsi varsa, yalnız TAM SÖZ kimi axtarılır
  ("əla|" sözü "əlaqə" sözünü tapmır).
- Boşluqlu ifadələr də yazmaq olar ("göz yaşı", "ya alınmasa").
- Diakritiksiz yazılışlar (ə -> e, ş -> s və s.) avtomatik tanınır.
- Yeni söz əlavə etmək üçün sadəcə uyğun siyahıya yaz.
"""
import re

_MAP = str.maketrans({
    "ə": "e", "Ə": "e", "ı": "i", "İ": "i", "I": "i",
    "ö": "o", "Ö": "o", "ü": "u", "Ü": "u",
    "ş": "s", "Ş": "s", "ç": "c", "Ç": "c", "ğ": "g", "Ğ": "g",
})


def normalize(s: str) -> str:
    return s.translate(_MAP).lower()


KEYWORDS = {
    "joy": [
        "xoşbəxt", "sevin", "xoşhal", "şənlik", "əla|", "möhtəşəm", "fərəh",
        "zövq", "gülürəm", "razı qaldım", "həzz", "gözəl keçdi", "yaxşı keçdi",
        "bəxtəvər", "güldüm", "gülürük", "gülümsə", "qəhqəhə", "gülməli",
        "əyləndim", "əyləncə", "şükür", "təşəkkür", "minnətdar", "sağ ol|",
        "sevgi", "sevirəm", "məhəbbət", "eşq", "aşiq", "heyran", "qürur",
        "fəxr", "qələbə", "qalib", "təbrik", "bravo|", "mükəmməl", "fantastik",
        "bayram", "ləzzət", "rahatlan", "rahatlıq", "xoşuma gəldi",
    ],
    "sadness": [
        "kədər", "qəm", "üzgün", "ağlay", "ağlam", "ağlad", "göz yaşı",
        "gözüm doldu", "kövrək", "tək qal", "yalqız", "məyus", "vəfat",
        "peşman", "ürəyim ağrı", "ürəyim qırıl", "ürəyim sındı", "tənha",
        "dərdim", "dərdli", "dərddən", "acı çək", "əzab", "həsrət",
        "darıxıram", "darıxdım", "darıxıb", "itki", "yas tut", "matəm",
        "dəfn", "mərhum", "ayrılıq", "ayrıldıq", "ayrıldım", "depressiya",
        "depressiv", "ümidsiz", "ümidimi itirdim", "boşluq hiss", "ruhdan düş",
        "bədbin", "incidim", "incik", "sındım", "qırıldım", "hıçqır", "sızla",
        "xəyal qırıqlığı", "əhvalım pis", "əhvalım düş", "üzül",
    ],
    "anger": [
        "əsəbi", "əsəbləş", "əsəblən", "qəzəb", "hirs", "hiddət", "bağırdım",
        "bağırır", "bağırma", "cinlən", "dəli oldum", "nifrət", "acığım",
        "acıqlan", "acıqlı", "qıcıq", "çıldır", "partladım", "sinirli",
        "sinirlən", "səbrim", "qan beynimə", "içim qaynayır", "təhqir",
        "lənət", "kinli", "intiqam", "söyüş", "söydü", "kobud", "bəsdir",
        "haqsızlıq", "ədalətsiz", "aldatdı", "xəyanət",
    ],
    "fear": [
        "qorx", "vahimə", "dəhşət", "ürkü", "ürpər", "canım çıxdı",
        "təhlükəli", "tir-tir", "xof", "kabus", "diksin", "hürk", "panik",
        "təqib", "şok oldum", "şoka düş", "donub qaldım", "ürəyim ağzıma",
        "ürəyim düşdü",
    ],
    "disgust": [
        "iyrən", "ikrah", "murdar", "bulandı", "ürəyim bulan", "ürəkbulan",
        "çirk", "pis qoxu", "pis iy", "iyli", "təmiz deyil", "çürü",
        "zibil", "kifləm", "kifli", "qusdum", "qusmaq", "mənfur",
        "zəhləm", "bezar",
    ],
    "anxiety": [
        "narahat", "həyəcan", "stres", "gərgin", "nigaran", "təlaş",
        "ya olarsa", "ya alınmasa", "qəribə oldum", "qəribə hiss", "əndişə",
        "alınmaya bilər", "pis bir şey olacaq", "yuxum qaçdı", "yata bilmirəm",
        "ürəyim döyün", "ürəyim sıxıl", "əllərim tərlə", "sıxıntı", "təşviş",
        "çaşdım", "çaşqın", "karıx", "tərəddüd", "təzyiq altında", "vəsvəsə",
        "çox fikirləşirəm", "gələcəyə görə", "gələcəyim", "görəsən",
    ],
    "envy": [
        "həsəd", "hasad", "qısqan", "paxıl", "imrən", "qibtə", "gözüm qaldı",
        "gözüm onda qalıb", "kaş mənim də", "kaş ki mənim də", "kaş mən də",
        "kaş ki mən də", "mənim də olsun", "mənim də olsaydı", "niyə onda",
        "niyə yalnız ona", "nəsib olmadı", "müqayisə", "geridə qal",
        "bəxti gətirən", "onun bəxti", "özümü müqayisə",
    ],
    "ennui": [
        "cansıx", "sıxıldım", "sıxılıram", "sıxılıb", "bezdim", "bezmişəm",
        "bezirəm", "bezib", "bezgin", "darıxdır", "maraqsız", "mənasız",
        "heç nə istəmirəm", "fərqi yoxdur", "hər şey eyni", "eybi yoxdur",
        "vecimdə deyil", "vecimə deyil", "maraqlı deyil", "maraqlı olmadı",
        "yeknəsək", "monoton", "rutin", "vaxt keçmir", "vaxtı öldür",
        "heç nə etmək istəmirəm", "heç nə hiss etmirəm", "həvəssiz",
        "həvəsim yox", "könülsüz", "laqeyd", "biganə", "yorğun", "yorulmuşam",
        "halsız", "cansız", "ruhsuz", "tənbəl", "əsnə", "yuxum gəlir",
        "sıxıcı", "bikef", "kefsiz", "nə edim", "əhvalım yoxdur",
    ],
    "embarrassment": [
        "utan", "xəcalət", "xəcil", "qızardım", "biabır", "rüsvay", "pərt",
        "yerə girərdim", "yerin dibinə", "yer yarıl", "üzüm qızar",
        "yanaqlarım qızar", "qıpqırmızı", "üzüm yandı", "başımı aşağı",
        "üzünə baxa bilmir", "üzünə baxa bilmə", "hamı mənə baxdı",
        "hamı mənə baxır", "hamı baxırdı", "mənə güldülər", "rəzil oldum",
        "gülünc oldum", "gülünc vəziyyət", "ayıb", "lağ", "ələ sal",
        "dilim tutuldu",
    ],
}


def _compile(word: str):
    whole = word.endswith("|")
    stem = normalize(word.rstrip("|"))
    pattern = r"\b" + re.escape(stem) + (r"\b" if whole else "")
    return re.compile(pattern)


_PATTERNS = {
    key: [(w, _compile(w)) for w in words]
    for key, words in KEYWORDS.items()
}


def keyword_counts(text: str):
    """Hər hiss üçün tapılan açar söz sayını və tapılan sözlərin siyahısını qaytarır."""
    t = normalize(text)
    counts = {key: 0 for key in KEYWORDS}
    matched = []
    for key, patterns in _PATTERNS.items():
        for word, pattern in patterns:
            hits = pattern.findall(t)
            if hits:
                counts[key] += len(hits)
                matched.append(word.rstrip("|"))
    return counts, matched