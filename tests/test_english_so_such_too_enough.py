"""Tests for the twenty-sentence so / such / too / enough grammar worksheet."""

from __future__ import annotations

from fastapi.testclient import TestClient

from app.core.rng import make_rng
from app.core.strings import load_strings
from app.generators.english.comparatives_superlatives import QUESTIONS as COMP_QUESTIONS
from app.generators.english.so_such_too_enough import (
    BLANK,
    QUESTIONS,
    TOPIC,
    VALID_CHOICES,
)
from app.generators.registry import TOPICS
from app.main import app
from app.pages import KINDS, PAGES, find_page

client = TestClient(app)
PAGE_ID = "english-so-such-too-enough"


def _corrupt(item, **payload_changes):
    payload = {**item.answer.payload, **payload_changes}
    answer = type(item.answer)(
        latex=item.answer.latex,
        kind=item.answer.kind,
        payload=payload,
    )
    return type(item)(**{**item.__dict__, "answer": answer})


def test_pool_has_twenty_distinct_questions_and_valid_rules() -> None:
    assert len(QUESTIONS) == 20
    assert len({spec.sentence for spec in QUESTIONS}) == 20
    # Must be genuinely distinct from the existing comparatives worksheet.
    assert {spec.sentence for spec in QUESTIONS}.isdisjoint(
        {spec.sentence for spec in COMP_QUESTIONS}
    )

    for spec in QUESTIONS:
        assert spec.sentence.count(BLANK) == 1, spec.sentence
        assert len(spec.options) == 4, spec.sentence
        assert len(set(spec.options)) == 4, spec.sentence
        assert all(opt in VALID_CHOICES for opt in spec.options), spec.sentence
        assert spec.correct in spec.options, spec.sentence
        for text in (spec.explanation, spec.clue, spec.rule):
            assert text.strip(), spec.sentence
            assert not set(text) & set("%&$#_\\{}"), (spec.sentence, text)


def test_pool_covers_every_target_structure() -> None:
    assert {spec.correct for spec in QUESTIONS} == VALID_CHOICES


def test_page_is_registered_in_english_section() -> None:
    page = find_page(PAGE_ID)
    assert page is not None
    assert page.macro == "english"
    assert page.sub == "grammatica"
    assert page.kind == "multiple_choice"
    assert page.kind in KINDS
    assert page.topic == TOPIC.id == "english.grammar.so_such_too_enough"
    assert TOPIC.id in TOPICS
    assert TOPIC.difficulties == ("easy",)
    assert page.count == 20
    assert page.difficulty == "easy"

    strings = load_strings("it")
    assert strings[page.label_key].strip()
    assert strings[TOPIC.label_key].strip()
    assert strings[page.intro_key].strip()

    english_pages = [p for p in PAGES if p.macro == "english"]
    labels = [strings[p.label_key] for p in english_pages]
    assert len(set(labels)) == len(labels)


def test_api_serves_twenty_ordered_cards_with_spread_positions() -> None:
    response = client.get(
        f"/api/generate?topic={TOPIC.id}&difficulty=easy&seed=42&count=20"
    )
    assert response.status_code == 200, response.text
    items = response.json()["items"]
    assert len(items) == 20

    positions = []
    for item, spec in zip(items, QUESTIONS):
        assert item["statement"]["key"] == spec.sentence
        assert item["answer"]["kind"] == "multiple_choice"
        payload = item["answer"]["payload"]
        assert payload["options"] == list(spec.options)
        assert payload["correct"] == [spec.correct]
        assert payload["explanation"] == [spec.explanation]
        positions.append(payload["options"].index(spec.correct))
    assert set(positions) == {0, 1, 2, 3}


def test_verify_rejects_corrupted_items() -> None:
    item = TOPIC.generate(make_rng(1, TOPIC.id, "easy", 0), "easy", 1, 0)
    assert TOPIC.verify(item).ok

    assert TOPIC.verify(_corrupt(item, options=["so", "so", "too", "enough"])).reason == "duplicate_options"
    assert TOPIC.verify(_corrupt(item, options=["so", "such", "too"])).reason == "invalid_option_count"
    assert TOPIC.verify(_corrupt(item, options=["so", "such", "too", "bogus"])).reason == "invalid_choice_token"
    assert TOPIC.verify(_corrupt(item, correct=["enough"])).ok  # 'enough' is in options
    assert TOPIC.verify(_corrupt(item, correct=["too much"])).reason == "invalid_or_missing_correct_answer"
    assert TOPIC.verify(_corrupt(item, explanation=[""])).reason == "missing_explanation"

    no_blank = type(item)(**{**item.__dict__, "statement_key": "The film was so boring."})
    assert TOPIC.verify(no_blank).reason == "missing_blank"
