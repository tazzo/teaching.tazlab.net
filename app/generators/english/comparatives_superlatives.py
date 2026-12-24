"""Comparatives and superlatives exercise (English, A2/B1).

The page is one fixed worksheet of twenty simple sentences, always the same twenty in
the same order. Each sentence has one gap filled by choosing among four options shown
in a pop-up; difficult words in the sentence carry an Italian meaning and a
pronunciation button, while everyday words stay plain.

The twenty cards cover the whole page the operator asked for: short adjectives
(-er/-est), consonant doubling, -y -> -ier/-iest, adjectives ending in -e, long
adjectives (more/most), irregular good/bad/far, and both comparison structures (than,
the ... in/of). Nothing is shuffled or seeded: reloading gives the same worksheet.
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
            "«big» è un aggettivo breve che finisce in consonante-vocale-consonante: "
            "si raddoppia la consonante finale e si aggiunge -er → bigger. «than» introduce il comparativo."
        ),
        glossary=(("schoolbag", "zaino"), ("yours", "il tuo")),
    ),
    QuestionSpec(
        sentence=f"Mount Everest is the {BLANK} mountain in the world.",
        options=("higher", "most high", "highest", "high"),
        correct="highest",
        explanation=(
            "«high» è un aggettivo breve: al superlativo si aggiunge -est → the highest. "
            "La struttura «the ... in the world» indica il gruppo di confronto."
        ),
        glossary=(("mountain", "montagna"), ("world", "mondo")),
    ),
    QuestionSpec(
        sentence=f"English is {BLANK} than maths for me.",
        options=("easy", "easier", "easiest", "more easy"),
        correct="easier",
        explanation=(
            "«easy» finisce in consonante + y: la y diventa i e si aggiunge -er → easier. "
            "«than» introduce il comparativo."
        ),
        glossary=(("maths", "matematica (materia)"),),
    ),
    QuestionSpec(
        sentence=f"Lia is the {BLANK} girl in the class.",
        options=("happier", "happy", "more happy", "happiest"),
        correct="happiest",
        explanation=(
            "«happy» è un aggettivo che finisce in consonante + y: al superlativo la y diventa i "
            "e si aggiunge -est → the happiest. «the ... in the class» indica il gruppo di confronto."
        ),
        glossary=(("class", "classe"),),
    ),
    QuestionSpec(
        sentence=f"This book is {BLANK} than that magazine.",
        options=("more interesting", "most interesting", "interestinger", "interesting"),
        correct="more interesting",
        explanation=(
            "«interesting» è un aggettivo lungo (tre sillabe): il comparativo si forma con "
            "more + aggettivo → more interesting. «than» introduce il confronto."
        ),
        glossary=(("magazine", "rivista"),),
    ),
    QuestionSpec(
        sentence=f"This is the {BLANK} match of the season.",
        options=("more exciting", "exciting", "most exciting", "excitingest"),
        correct="most exciting",
        explanation=(
            "«exciting» è un aggettivo lungo: il superlativo si forma con "
            "the most + aggettivo → the most exciting. «of the season» indica il gruppo di confronto."
        ),
        glossary=(("match", "partita"), ("season", "stagione")),
    ),
    QuestionSpec(
        sentence=f"This is the {BLANK} cake in the bakery.",
        options=("goodest", "best", "better", "most good"),
        correct="best",
        explanation=(
            "«good» è irregolare: good → better (comparativo) → the best (superlativo). "
            "Qui serve il superlativo con «the»."
        ),
        glossary=(("bakery", "panetteria"),),
    ),
    QuestionSpec(
        sentence=f"My old laptop is {BLANK} than my new one.",
        options=("worse", "worst", "more bad", "badder"),
        correct="worse",
        explanation=(
            "«bad» è irregolare: bad → worse (comparativo) → the worst (superlativo). "
            "Qui serve il comparativo con «than»."
        ),
        glossary=(("laptop", "portatile"),),
    ),
    QuestionSpec(
        sentence=f"The station is {BLANK} from here than the park.",
        options=("more far", "farer", "farthest", "farther"),
        correct="farther",
        explanation=(
            "«far» è irregolare: far → farther (comparativo) → the farthest (superlativo). "
            "Qui serve il comparativo con «than»."
        ),
        glossary=(("station", "stazione"),),
    ),
    QuestionSpec(
        sentence=f"The museum is the {BLANK} place on the map.",
        options=("farther", "farthest", "most far", "farer"),
        correct="farthest",
        explanation=(
            "«far» è irregolare: far → farther (comparativo) → the farthest (superlativo). "
            "Qui serve il superlativo con «the»."
        ),
        glossary=(("museum", "museo"), ("map", "mappa")),
    ),
    QuestionSpec(
        sentence=f"This restaurant is {BLANK} than the coffee shop near my house.",
        options=("cheaper", "cheapest", "more cheap", "cheap"),
        correct="cheaper",
        explanation=(
            "«cheap» è un aggettivo breve: il comparativo si forma aggiungendo -er → cheaper. "
            "«than» introduce il confronto."
        ),
        glossary=(("restaurant", "ristorante"), ("house", "casa")),
    ),
    QuestionSpec(
        sentence=f"Yesterday was the {BLANK} day of the month.",
        options=("hot", "hottest", "hotter", "most hot"),
        correct="hottest",
        explanation=(
            "«hot» è un aggettivo breve che finisce in consonante-vocale-consonante: si raddoppia "
            "la consonante finale e si aggiunge -est → the hottest. «of the month» indica il gruppo di confronto."
        ),
        glossary=(("month", "mese"),),
    ),
    QuestionSpec(
        sentence=f"My cousin is {BLANK} than my brother.",
        options=("more tall", "tall", "taller", "tallest"),
        correct="taller",
        explanation=(
            "«tall» è un aggettivo breve: il comparativo si forma aggiungendo -er → taller. "
            "«than» introduce il confronto."
        ),
        glossary=(("cousin", "cugino"),),
    ),
    QuestionSpec(
        sentence=f"This is the {BLANK} pizza in the restaurant.",
        options=("worse", "worst", "more bad", "baddest"),
        correct="worst",
        explanation=(
            "«bad» è irregolare: bad → worse (comparativo) → the worst (superlativo). "
            "Qui serve il superlativo con «the»."
        ),
        glossary=(("restaurant", "ristorante"),),
    ),
    QuestionSpec(
        sentence=f"My new armchair is {BLANK} than the old sofa.",
        options=("most comfortable", "more comfortable", "comfortabler", "comfortable"),
        correct="more comfortable",
        explanation=(
            "«comfortable» è un aggettivo lungo: il comparativo si forma con "
            "more + aggettivo → more comfortable. «than» introduce il confronto."
        ),
        glossary=(("armchair", "poltrona"), ("sofa", "divano")),
    ),
    QuestionSpec(
        sentence=f"This is the {BLANK} book in the library.",
        options=("expensive", "more expensive", "most expensive", "expensivest"),
        correct="most expensive",
        explanation=(
            "«expensive» è un aggettivo lungo: il superlativo si forma con "
            "the most + aggettivo → the most expensive. «the ... in the library» indica il gruppo di confronto."
        ),
        glossary=(("library", "biblioteca"),),
    ),
    QuestionSpec(
        sentence=f"My grandmother is {BLANK} than my grandfather.",
        options=("youngest", "more young", "young", "younger"),
        correct="younger",
        explanation=(
            "«young» è un aggettivo breve: il comparativo si forma aggiungendo -er → younger. "
            "«than» introduce il confronto."
        ),
        glossary=(("grandmother", "nonna"), ("grandfather", "nonno")),
    ),
    QuestionSpec(
        sentence=f"This is the {BLANK} street in the town.",
        options=("narrowest", "narrower", "most narrow", "narrow"),
        correct="narrowest",
        explanation=(
            "«narrow» è un aggettivo breve: al superlativo si aggiunge -est → the narrowest. "
            "«the ... in the town» indica il gruppo di confronto."
        ),
        glossary=(("street", "strada"), ("town", "città")),
    ),
    QuestionSpec(
        sentence=f"The blue jacket is {BLANK} than the red one.",
        options=("nicest", "more nice", "nicer", "nice"),
        correct="nicer",
        explanation=(
            "«nice» è un aggettivo breve che finisce in -e: al comparativo si aggiunge solo -r → nicer. "
            "«than» introduce il confronto."
        ),
        glossary=(("jacket", "giacca"),),
    ),
    QuestionSpec(
        sentence=f"This is the {BLANK} beach in our region.",
        options=("beautiful", "beautifulest", "more beautiful", "most beautiful"),
        correct="most beautiful",
        explanation=(
            "«beautiful» è un aggettivo lungo: il superlativo si forma con "
            "the most + aggettivo → the most beautiful. «the ... in our region» indica il gruppo di confronto."
        ),
        glossary=(("beach", "spiaggia"), ("region", "regione")),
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
        # A fixed worksheet: index picks the sentence, and options stay in their authored
        # order. Neither seed nor rng changes what the student reads.
        spec = QUESTIONS[index % len(QUESTIONS)]

        payload = {
            "options": list(spec.options),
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
