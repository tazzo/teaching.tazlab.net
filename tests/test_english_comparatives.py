"""Tests for the fixed twenty-sentence comparatives and superlatives exercise."""

from __future__ import annotations

import re

from fastapi.testclient import TestClient

from app.core.rng import make_rng
from app.core.strings import load_strings
from app.generators.english.comparatives_superlatives import (
    BLANK,
    QUESTIONS,
    TOPIC,
)
from app.generators.registry import TOPICS
from app.main import app
from app.pages import KINDS, PAGES, find_page

client = TestClient(app)
PAGE_ID = "english-comparatives-superlatives"


def _corrupt(item, **payload_changes):
    payload = {**item.answer.payload, **payload_changes}
    answer = type(item.answer)(
        latex=item.answer.latex,
        kind=item.answer.kind,
        payload=payload,
    )
    return type(item)(**{**item.__dict__, "answer": answer})


def test_the_pool_has_twenty_well_formed_cards() -> None:
    assert len(QUESTIONS) == 20
    assert len({spec.sentence for spec in QUESTIONS}) == 20
    for spec in QUESTIONS:
        assert spec.sentence.count(BLANK) == 1, spec.sentence
        assert len(spec.options) == 4, spec.sentence
        assert len(set(spec.options)) == 4, spec.sentence
        assert spec.correct in spec.options, spec.sentence
        assert spec.explanation.strip(), spec.sentence
        assert spec.glossary, spec.sentence
        assert any(word in spec.explanation.lower() for word in (
            "aggettivo", "irregolare", "struttura", "comparativo", "superlativo",
        )), spec.sentence
        for word, meaning in spec.glossary:
            assert word.strip() and meaning.strip(), spec.sentence
            assert re.search(rf"\b{re.escape(word)}\b", spec.sentence, re.IGNORECASE), (
                f"{word!r} is not in {spec.sentence!r}"
            )


def test_the_pool_covers_every_rule_the_page_teaches() -> None:
    correct = {spec.correct for spec in QUESTIONS}
    assert correct == {
        "bigger", "highest", "easier", "happiest", "more interesting",
        "most exciting", "best", "worse", "farther", "farthest",
        "cheaper", "hottest", "taller", "worst", "more comfortable",
        "most expensive", "younger", "narrowest", "nicer", "most beautiful",
    }
    sentences = " ".join(spec.sentence for spec in QUESTIONS)
    assert "than" in sentences
    assert "the " in sentences and " in the " in sentences
    # a few harder everyday words in every sentence are offered for translation
    glossary_words = [word for spec in QUESTIONS for word, _ in spec.glossary]
    assert len(glossary_words) >= 20
    assert "schoolbag" in glossary_words and "bakery" in glossary_words
    assert "library" in glossary_words and "beach" in glossary_words


def test_page_is_served_as_popup_gap() -> None:
    page = find_page(PAGE_ID)
    assert page is not None
    assert page.macro == "english"
    assert page.sub == "grammatica"
    assert page.kind == "popup_gap"
    assert page.kind in KINDS
    assert page.topic == TOPIC.id == "english.grammar.comparatives_superlatives"
    assert TOPIC.id in TOPICS
    assert TOPIC.difficulties == ("easy",)
    assert page.count == 20
    assert page.difficulty == "easy"

    strings = load_strings("it")
    assert strings[page.label_key].strip()
    assert strings[TOPIC.label_key].strip()
    assert strings[page.intro_key].strip()
    for key in (
        "kind.popup_gap",
        "ui.popup_gap_hint",
        "ui.popup_gap_check",
        "ui.popup_gap_incomplete",
        "ui.popup_gap_score",
        "ui.popup_gap_choose",
        "ui.popup_gap_translation",
        "ui.popup_gap_listen",
        "ui.popup_gap_correct",
        "ui.popup_gap_wrong",
        "ui.popup_gap_answer",
    ):
        assert strings[key].strip(), key

    served = client.get("/api/pages").json()
    served_page = next(p for p in served["pages"] if p["id"] == PAGE_ID)
    assert served_page["kind"] == "popup_gap"
    assert served_page["count"] == 20
    assert served_page["difficulties"] == ["easy"]
    assert PAGE_ID in {p.id for p in PAGES}


def test_api_generates_twenty_cards_without_printing_the_answer_in_the_sentence() -> None:
    response = client.get(
        f"/api/generate?topic={TOPIC.id}&difficulty=easy&seed=12345&count=20"
    )
    assert response.status_code == 200, response.text
    body = response.json()
    items = body["items"]
    assert len(items) == 20

    statements = [item["statement"]["key"] for item in items]
    assert statements == [spec.sentence for spec in QUESTIONS]
    assert len(set(statements)) == 20
    positions = []
    for item, spec in zip(items, QUESTIONS):
        assert item["answer"]["kind"] == "popup_gap"
        payload = item["answer"]["payload"]
        assert payload["options"] == list(spec.options)
        assert payload["correct"] == [spec.correct]
        positions.append(payload["options"].index(spec.correct))
        assert payload["glossary_word"] == [word for word, _ in spec.glossary]
        assert payload["glossary_meaning"] == [meaning for _, meaning in spec.glossary]
        # the sentence carries only the blank, never the solution
        assert BLANK in item["statement"]["key"]
        assert spec.correct not in item["statement"]["key"]
    # fixed worksheet: the right word appears in every position across the batch
    assert set(positions) == {0, 1, 2, 3}


def test_the_worksheet_does_not_depend_on_the_seed() -> None:
    first = client.get(
        f"/api/generate?topic={TOPIC.id}&difficulty=easy&seed=1&count=20"
    ).json()
    second = client.get(
        f"/api/generate?topic={TOPIC.id}&difficulty=easy&seed=99999&count=20"
    ).json()
    assert first["items"] == second["items"]


def test_verify_rejects_a_corrupted_card() -> None:
    item = TOPIC.generate(make_rng(42, TOPIC.id, "easy", 0), "easy", 42, 0)
    assert TOPIC.verify(item).ok

    assert TOPIC.verify(_corrupt(item, options=["bigger", "bigger", "biggest", "big"])).reason == "duplicate_options"
    assert TOPIC.verify(_corrupt(item, options=["bigger", "biggest", "big"])).reason == "invalid_option_count"
    assert TOPIC.verify(_corrupt(item, correct=["not an option"])).reason == "invalid_or_missing_correct_answer"
    assert TOPIC.verify(_corrupt(item, explanation=[""])).reason == "missing_explanation"
    assert TOPIC.verify(_corrupt(item, glossary_meaning=[])).reason == "glossary_mismatch"
    assert TOPIC.verify(_corrupt(item, glossary_meaning=["zaino", ""])).reason == "empty_glossary_entry"

    wrong_answer = type(item.answer)(
        latex=item.answer.latex,
        kind="multiple_choice",
        payload=item.answer.payload,
    )
    wrong_kind = type(item)(**{**item.__dict__, "answer": wrong_answer})
    assert TOPIC.verify(wrong_kind).reason == "kind_mismatch"

    no_gap = type(item)(**{**item.__dict__, "statement_key": "My schoolbag is bigger than yours."})
    assert TOPIC.verify(no_gap).reason == "missing_gap"

    wrong_difficulty = type(item)(**{**item.__dict__, "difficulty": "hard"})
    assert TOPIC.verify(wrong_difficulty).reason == "invalid_difficulty"
