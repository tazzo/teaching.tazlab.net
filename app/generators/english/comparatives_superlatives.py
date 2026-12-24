"""Comparatives and superlatives exercise generator (English, A2/B1).

Each card is one simple sentence with a gap. The gap is filled by choosing one of four
words in a pop-up; the pop-up keeps the options off the page until the student taps the
gap. Difficult words inside the sentence carry an Italian meaning and a pronunciation
button, while everyday words are left plain so the student reads them from context.

The ten-card pool covers the whole page the operator asked for: short adjectives
(-er/-est), consonant doubling, -y -> -ier/-iest, long adjectives (more/most),
irregular good/bad/far, and both comparison structures (than, the ... in/of).
"""

from __future__ import annotations

import random
from typing import NamedTuple

from app.core.verify import VerificationResult
from app.generators.base import Answer, Item

BLANK = "[[blank]]"


class QuestionSpec(NamedTuple):
    sentence: str
    options: tuple[str, str, str, str]
    correct: str
    explanation: str
    glossary: tuple[tuple[str, str], ...] = ()


QUESTIONS: tuple[QuestionSpec, ...] = (
    QuestionSpec(
        sentence=f"My schoolbag is {BLANK} than yours.",
        options=("bigger", "more big", "biggest", "big"),
        correct="bigger",
        explanation=(
            "«big» è un aggettivo breve di una sillaba che finisce in consonante-vocale-consonante: "
            "si raddoppia la consonante finale e si aggiunge -er → bigger. «than» introduce il comparativo."
        ),
        glossary=(("schoolbag", "zaino"), ("yours", "il tuo")),
    ),
    QuestionSpec(
        sentence=f"Mount Everest is the {BLANK} mountain in the world.",
        options=("highest", "higher", "most high", "high"),
        correct="highest",
        explanation=(
            "«high» è un aggettivo breve: al superlativo si aggiunge -est → the highest. "
            "La struttura «the ... in the world» indica il gruppo di confronto."
        ),
    ),
    QuestionSpec(
        sentence=f"English is {BLANK} than maths for me.",
        options=("easier", "more easy", "easiest", "easy"),
        correct="easier",
        explanation=(
            "«easy» finisce in consonante + y: la y diventa i e si aggiunge -er → easier. "
            "«than» introduce il comparativo."
        ),
        glossary=(("maths", "matematica (materia)"),),
    ),
    QuestionSpec(
        sentence=f"Lia is the {BLANK} girl in the class.",
        options=("happiest", "more happy", "happier", "happy"),
        correct="happiest",
        explanation=(
            "«happy» è un aggettivo che finisce in consonante + y: al superlativo la y diventa i "
            "e si aggiunge -est → the happiest. «the ... in the class» indica il gruppo di confronto."
        ),
    ),
    QuestionSpec(
        sentence=f"This book is {BLANK} than that magazine.",
        options=("more interesting", "interestinger", "most interesting", "interesting"),
        correct="more interesting",
        explanation=(
            "«interesting» è un aggettivo lungo (tre sillabe): il comparativo si forma con "
            "more + aggettivo → more interesting. «than» introduce il confronto."
        ),
        glossary=(("magazine", "rivista"),),
    ),
    QuestionSpec(
        sentence=f"This is the {BLANK} match of the season.",
        options=("most exciting", "more exciting", "excitingest", "exciting"),
        correct="most exciting",
        explanation=(
            "«exciting» è un aggettivo lungo: il superlativo si forma con "
            "the most + aggettivo → the most exciting. «of the season» indica il gruppo di confronto."
        ),
        glossary=(("match", "partita"), ("season", "stagione")),
    ),
    QuestionSpec(
        sentence=f"This is the {BLANK} cake in the bakery.",
        options=("best", "better", "most good", "goodest"),
        correct="best",
        explanation=(
            "«good» è irregolare: good → better (comparativo) → the best (superlativo). "
            "Qui serve il superlativo con «the»."
        ),
        glossary=(("bakery", "panetteria"),),
    ),
    QuestionSpec(
        sentence=f"My old phone is {BLANK} than my new one.",
        options=("worse", "worst", "more bad", "badder"),
        correct="worse",
        explanation=(
            "«bad» è irregolare: bad → worse (comparativo) → the worst (superlativo). "
            "Qui serve il comparativo con «than»."
        ),
    ),
    QuestionSpec(
        sentence=f"The station is {BLANK} from here than the park.",
        options=("farther", "farthest", "more far", "farer"),
        correct="farther",
        explanation=(
            "«far» è irregolare: far → farther (comparativo) → the farthest (superlativo). "
            "Qui serve il comparativo con «than»."
        ),
        glossary=(("station", "stazione"),),
    ),
    QuestionSpec(
        sentence=f"The museum is the {BLANK} place on the map.",
        options=("farthest", "farther", "most far", "farer"),
        correct="farthest",
        explanation=(
            "«far» è irregolare: far → farther (comparativo) → the farthest (superlativo). "
            "Qui serve il superlativo con «the»."
        ),
        glossary=(("museum", "museo"), ("map", "mappa")),
    ),
)


class ComparativesSuperlativesTopic:
    id = "english.grammar.comparatives_superlatives"
    family = "english"
    difficulties = ("easy",)
    label_key = "topic.english_comparatives_superlatives"
    scenarios: tuple[str, ...] = ()

    def generate(
        self,
        rng: random.Random,
        difficulty: str,
        seed: int,
        index: int,
        options: dict | None = None,
    ) -> Item:
        spec = QUESTIONS[index % len(QUESTIONS)]

        # Shuffle the four options deterministically, as the other grammar pages do, so
        # the right answer is not always first and the same seed renders the same card.
        opt_rng = random.Random(f"{spec.sentence}:{index}")
        shuffled = list(spec.options)
        opt_rng.shuffle(shuffled)

        payload = {
            "options": shuffled,
            "correct": [spec.correct],
            "explanation": [spec.explanation],
            "glossary_word": [word for word, _ in spec.glossary],
            "glossary_meaning": [meaning for _, meaning in spec.glossary],
        }
        answer = Answer(
            latex=f"\\textbf{{{spec.correct}}}",
            kind="popup_gap",
            payload=payload,
        )
        return Item(
            topic=self.id,
            difficulty=difficulty,
            seed=seed,
            index=index,
            params={},
            statement_key=spec.sentence,
            steps=(),
            answer=answer,
        )

    def verify(self, item: Item) -> VerificationResult:
        if item.topic != self.id:
            return VerificationResult(False, "topic_mismatch")
        if item.difficulty not in self.difficulties:
            return VerificationResult(False, "invalid_difficulty")
        if item.answer.kind != "popup_gap":
            return VerificationResult(False, "kind_mismatch")
        if BLANK not in item.statement_key:
            return VerificationResult(False, "missing_gap")

        payload = item.answer.payload
        options = payload.get("options", [])
        if len(options) != 4:
            return VerificationResult(False, "invalid_option_count")
        if len(set(options)) != len(options):
            return VerificationResult(False, "duplicate_options")

        correct = payload.get("correct", [])
        if not correct or correct[0] not in options:
            return VerificationResult(False, "invalid_or_missing_correct_answer")
        if not payload.get("explanation") or not payload["explanation"][0].strip():
            return VerificationResult(False, "missing_explanation")

        words = payload.get("glossary_word", [])
        meanings = payload.get("glossary_meaning", [])
        if len(words) != len(meanings):
            return VerificationResult(False, "glossary_mismatch")
        if any(not word.strip() or not meaning.strip()
               for word, meaning in zip(words, meanings)):
            return VerificationResult(False, "empty_glossary_entry")

        return VerificationResult(True, "ok")


TOPIC = ComparativesSuperlativesTopic()
