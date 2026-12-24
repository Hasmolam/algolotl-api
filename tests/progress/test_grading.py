import json
from pathlib import Path

import pytest

from app.progress.grading import grade

SAMPLE_FILE = Path(__file__).resolve().parents[1] / "data" / "sample_questions.json"


@pytest.fixture(scope="module")
def questions() -> dict[str, dict]:
    """Ornek dersin sorularini kimliklerine gore dondurur."""
    lesson = json.loads(SAMPLE_FILE.read_text(encoding="utf-8"))
    return {q["id"]: q for q in lesson["questions"]}


# ---------- fill_blank ----------


def test_fill_blank_correct(questions):
    assert grade(questions["py-u1-l1-q1"], ["print"]) is True


def test_fill_blank_wrong(questions):
    assert grade(questions["py-u1-l1-q1"], ["input"]) is False


def test_fill_blank_strips_whitespace(questions):
    assert grade(questions["py-u1-l1-q1"], ["  print "]) is True


def test_fill_blank_is_case_sensitive(questions):
    assert grade(questions["py-u1-l1-q1"], ["Print"]) is False


def test_fill_blank_wrong_number_of_blanks(questions):
    assert grade(questions["py-u1-l1-q1"], ["print", "print"]) is False
    assert grade(questions["py-u1-l1-q1"], []) is False


def test_fill_blank_malformed_answer(questions):
    # Liste yerine duz metin, sayi veya None gelirse cokmemeli
    assert grade(questions["py-u1-l1-q1"], "print") is False
    assert grade(questions["py-u1-l1-q1"], [5]) is False
    assert grade(questions["py-u1-l1-q1"], None) is False


def test_fill_blank_multiple_blanks_keep_order():
    question = {"type": "fill_blank", "answer": ["a", "b"]}
    assert grade(question, ["a", "b"]) is True
    assert grade(question, ["b", "a"]) is False


# ---------- multiple_choice ----------


def test_multiple_choice_correct(questions):
    assert grade(questions["py-u1-l1-q2"], "5") is True


def test_multiple_choice_wrong(questions):
    assert grade(questions["py-u1-l1-q2"], "23") is False


def test_multiple_choice_strips_whitespace(questions):
    assert grade(questions["py-u1-l1-q2"], " 5 ") is True


def test_multiple_choice_malformed_answer(questions):
    # Cevap sayi olarak (5) veya liste olarak (['5']) gelirse kabul edilmez
    assert grade(questions["py-u1-l1-q2"], 5) is False
    assert grade(questions["py-u1-l1-q2"], ["5"]) is False
    assert grade(questions["py-u1-l1-q2"], None) is False


# ---------- matching ----------


def test_matching_correct(questions):
    answer = [
        {"left": "print()", "right": "Ekrana çıktı yazar"},
        {"left": '"Merhaba"', "right": "Metin (str) değeri"},
    ]
    assert grade(questions["py-u1-l1-q3"], answer) is True


def test_matching_order_does_not_matter(questions):
    answer = [
        {"left": '"Merhaba"', "right": "Metin (str) değeri"},
        {"left": "print()", "right": "Ekrana çıktı yazar"},
    ]
    assert grade(questions["py-u1-l1-q3"], answer) is True


def test_matching_swapped_pairs_is_wrong(questions):
    answer = [
        {"left": "print()", "right": "Metin (str) değeri"},
        {"left": '"Merhaba"', "right": "Ekrana çıktı yazar"},
    ]
    assert grade(questions["py-u1-l1-q3"], answer) is False


def test_matching_missing_pair_is_wrong(questions):
    answer = [{"left": "print()", "right": "Ekrana çıktı yazar"}]
    assert grade(questions["py-u1-l1-q3"], answer) is False


def test_matching_duplicate_pair_is_wrong(questions):
    # Ayni cifti iki kez gondermek, eksik cifti saklamamali
    answer = [
        {"left": "print()", "right": "Ekrana çıktı yazar"},
        {"left": "print()", "right": "Ekrana çıktı yazar"},
    ]
    assert grade(questions["py-u1-l1-q3"], answer) is False


def test_matching_malformed_answer(questions):
    question = questions["py-u1-l1-q3"]
    assert grade(question, "print()") is False
    assert grade(question, [{"left": "print()"}]) is False
    assert grade(question, ["x", "y"]) is False
    assert grade(question, None) is False


# ---------- genel ----------


def test_unknown_question_type_raises():
    with pytest.raises(ValueError):
        grade({"type": "code_run"}, "x")


def test_question_without_type_raises():
    with pytest.raises(ValueError):
        grade({}, "x")
