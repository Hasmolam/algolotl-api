"""Soru puanlama: kullanicinin cevabinin dogru olup olmadigini hesaplar.

Bu modul saf Python'dur: veritabani, FastAPI veya baska bir seye bagli degildir.
Boylece kolay test edilir. Ders sonucu endpoint'i (hafta 7) bu fonksiyonu kullanir.

Kural: Kullanicidan gelen cevap bozuk olsa bile fonksiyon cokmez, False doner.
Sunucu istemciden gelen puana asla guvenmez, her zaman kendisi hesaplar.
"""

from collections import Counter
from typing import Any

FILL_BLANK = "fill_blank"
MULTIPLE_CHOICE = "multiple_choice"
MATCHING = "matching"


def normalize(text: str) -> str:
    """Bas ve sondaki bosluklari temizler.

    Buyuk/kucuk harf DEGISTIRILMEZ: Python harfe duyarlidir ve ekranda
    'isim' ile 'Isim' ayri secenekler olarak gorunur.
    """
    return text.strip()


def _grade_fill_blank(question: dict[str, Any], submitted: Any) -> bool:
    expected = question["answer"]
    if not isinstance(submitted, list) or len(submitted) != len(expected):
        return False
    for given, right in zip(submitted, expected, strict=True):
        if not isinstance(given, str):
            return False
        if normalize(given) != normalize(right):
            return False
    return True


def _grade_multiple_choice(question: dict[str, Any], submitted: Any) -> bool:
    if not isinstance(submitted, str):
        return False
    return normalize(submitted) == normalize(question["answer"])


def _to_pair_counter(pairs: Any) -> Counter | None:
    """[{left, right}, ...] listesini karsilastirilabilir hale getirir.

    Bozuk bicimde None doner. Counter kullanmak, ayni cift iki kez gelirse
    bunu fark etmemizi saglar (set kullansaydik tekrar kaybolurdu).
    """
    if not isinstance(pairs, list):
        return None
    result: Counter = Counter()
    for pair in pairs:
        if not isinstance(pair, dict):
            return None
        left, right = pair.get("left"), pair.get("right")
        if not isinstance(left, str) or not isinstance(right, str):
            return None
        result[(normalize(left), normalize(right))] += 1
    return result


def _grade_matching(question: dict[str, Any], submitted: Any) -> bool:
    given = _to_pair_counter(submitted)
    if given is None:
        return False
    return given == _to_pair_counter(question["pairs"])


_GRADERS = {
    FILL_BLANK: _grade_fill_blank,
    MULTIPLE_CHOICE: _grade_multiple_choice,
    MATCHING: _grade_matching,
}


def grade(question: dict[str, Any], submitted: Any) -> bool:
    """Cevap dogruysa True, yanlissa False doner.

    question: icerik JSON'undaki soru (type, answer veya pairs iceren sozluk).
    submitted: kullanicinin gonderdigi cevap.
    Bilinmeyen soru tipinde ValueError firlatir (bu icerik hatasidir).
    """
    grader = _GRADERS.get(question.get("type"))
    if grader is None:
        raise ValueError(f"Bilinmeyen soru tipi: {question.get('type')!r}")
    return grader(question, submitted)
