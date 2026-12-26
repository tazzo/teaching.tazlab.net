"""So / such / too / enough grammar exercise (English, A2/B1).

Twenty fixed fill-in-the-blank sentences contrasting intensifiers and quantifiers:
- so + adjective / adverb (+ that ...)
- such (+ a/an) + (adjective +) noun (+ that ...)
- too + adjective / adverb, too many + countable plural noun, too much + uncountable noun
- adjective / adverb + enough, enough + noun

Immediate per-card feedback explains the rule in Italian once verified.
"""

from __future__ import annotations

import random
from typing import NamedTuple

from app.core.verify import VerificationResult
from app.generators.base import Answer, Item, Step

BLANK = "______"
VALID_CHOICES = frozenset({"so", "such", "too", "too many", "too much", "enough"})


class QuestionSpec(NamedTuple):
    sentence: str
    options: tuple[str, str, str, str]
    correct: str
    explanation: str
    clue: str
    rule: str


QUESTIONS: tuple[QuestionSpec, ...] = (
    QuestionSpec(
        sentence="The film was ______ boring that we left early.",
        options=("so", "such", "too", "enough"),
        correct="so",
        explanation=(
            "Davanti a un aggettivo solo ('boring') seguito dalla conseguenza con 'that', "
            "si usa 'so'. 'Such' richiede un sostantivo dopo l'aggettivo."
        ),
        clue="Aggettivo 'boring' senza sostantivo + frase consecutiva introdotta da 'that'.",
        rule="Struttura consecutiva con aggettivo o avverbio da solo: so + aggettivo/avverbio + that.",
    ),
    QuestionSpec(
        sentence="She is ______ a kind teacher.",
        options=("so", "such", "too", "enough"),
        correct="such",
        explanation=(
            "C'è un sintagma nominale singolare con articolo indeterminativo ('a kind teacher'): "
            "con articolo + aggettivo + sostantivo si usa 'such', mai 'so'."
        ),
        clue="Sintagma nominale singolare numerabile: 'a kind teacher'.",
        rule="Con sostantivo singolare numerabile: such + a/an (+ aggettivo) + sostantivo.",
    ),
    QuestionSpec(
        sentence="They are ______ nice neighbours.",
        options=("too", "so", "such", "enough"),
        correct="such",
        explanation=(
            "Davanti a un sostantivo plurale preceduto da aggettivo ('nice neighbours') "
            "si usa 'such' senza articolo indeterminativo."
        ),
        clue="Sostantivo plurale ('nice neighbours') senza articolo.",
        rule="Con sostantivo plurale o non numerabile: such (+ aggettivo) + sostantivo.",
    ),
    QuestionSpec(
        sentence="He speaks ______ fast that I can't follow him.",
        options=("such", "too", "enough", "so"),
        correct="so",
        explanation=(
            "Davanti all'avverbio 'fast' seguito dalla conseguenza con 'that' si usa 'so'. "
            "'Too' non regge una proposizione consecutiva introdotta da 'that'."
        ),
        clue="Avverbio 'fast' da solo + conseguenza con 'that'.",
        rule="Si usa so + aggettivo o avverbio + that per esprimere una conseguenza.",
    ),
    QuestionSpec(
        sentence="It was ______ a hot day that we went to the lake.",
        options=("such", "so", "too", "enough"),
        correct="such",
        explanation=(
            "'a hot day' è un sintagma nominale singolare con articolo 'a' seguito da 'that': "
            "si usa 'such' (such a hot day that...)."
        ),
        clue="Articolo 'a' + aggettivo + sostantivo ('a hot day') + 'that'.",
        rule="Struttura consecutiva con sostantivo singolare: such + a/an + aggettivo + sostantivo + that.",
    ),
    QuestionSpec(
        sentence="This bag is ______ heavy for me.",
        options=("so", "too", "such", "enough"),
        correct="too",
        explanation=(
            "Prima dell'aggettivo 'heavy' con senso di eccesso rispetto a chi parla ('for me' = "
            "più del necessario/sopportabile) si usa 'too'."
        ),
        clue="Aggettivo 'heavy' + limite personale ('for me'): indica eccesso.",
        rule="too + aggettivo indica un eccesso che impedisce o rende difficile qualcosa.",
    ),
    QuestionSpec(
        sentence="There are ______ cars in this street.",
        options=("too much", "too", "too many", "enough"),
        correct="too many",
        explanation=(
            "'cars' è un sostantivo plurale numerabile (countable): per indicare una quantità "
            "eccessiva di cose numerabili si usa 'too many', non 'too much'."
        ),
        clue="Sostantivo plurale numerabile ('cars').",
        rule="Con sostantivi plurali numerabili (countable) si usa too many.",
    ),
    QuestionSpec(
        sentence="You drink ______ coffee in the evening.",
        options=("too many", "so", "enough", "too much"),
        correct="too much",
        explanation=(
            "'coffee' è un sostantivo non numerabile (uncountable): per indicare una quantità "
            "eccessiva si usa 'too much', non 'too many'."
        ),
        clue="Sostantivo non numerabile ('coffee') in contesto di eccesso.",
        rule="Con sostantivi non numerabili (uncountable) si usa too much.",
    ),
    QuestionSpec(
        sentence="Is the water warm ______ for a swim?",
        options=("enough", "too", "so", "such"),
        correct="enough",
        explanation=(
            "Lo spazio viene subito dopo l'aggettivo ('warm'): solo 'enough' segue "
            "l'aggettivo per chiedere se la qualità è sufficiente."
        ),
        clue="Posizione dopo l'aggettivo ('warm ...').",
        rule="'enough' segue sempre aggettivi e avverbi: aggettivo/avverbio + enough.",
    ),
    QuestionSpec(
        sentence="We haven't got ______ chairs for everyone.",
        options=("too much", "enough", "too many", "so"),
        correct="enough",
        explanation=(
            "In frase negativa davanti al sostantivo 'chairs' indica quantità sufficiente "
            "('abbastanza sedie per tutti'): si usa 'enough' prima del sostantivo."
        ),
        clue="Frase negativa + sostantivo 'chairs' + 'for everyone' (quantità necessaria).",
        rule="'enough' precede sempre il sostantivo: enough + sostantivo.",
    ),
    QuestionSpec(
        sentence="The soup was ______ salty.",
        options=("such", "too", "so", "enough"),
        correct="so",
        explanation=(
            "Davanti a un singolo aggettivo ('salty') per rafforzarlo senza esprimere un rifiuto "
            "o eccesso con 'for/to' si usa 'so' ('così salata'). 'Such' richiede un sostantivo."
        ),
        clue="Solo aggettivo predicativo ('salty'), nessun sostantivo dopo.",
        rule="so + aggettivo rafforza l'aggettivo ('così...'); such richiede un nome.",
    ),
    QuestionSpec(
        sentence="It is ______ an interesting book.",
        options=("so", "too", "enough", "such"),
        correct="such",
        explanation=(
            "Davanti al gruppo 'an interesting book' (articolo + aggettivo + sostantivo) "
            "si usa sempre 'such', mai 'so'."
        ),
        clue="Sintagma nominale con articolo 'an' ('an interesting book').",
        rule="Con articolo indeterminativo + nome: such + a/an (+ aggettivo) + sostantivo.",
    ),
    QuestionSpec(
        sentence="We had ______ good weather in June.",
        options=("such", "so", "too much", "enough"),
        correct="such",
        explanation=(
            "'weather' è un sostantivo non numerabile senza articolo: con aggettivo + sostantivo "
            "non numerabile si usa 'such', non 'so'."
        ),
        clue="Sostantivo non numerabile ('good weather') senza articolo.",
        rule="Con sostantivi non numerabili si usa such senza articolo: such + aggettivo + nome.",
    ),
    QuestionSpec(
        sentence="She was ______ tired that she fell asleep on the sofa.",
        options=("such", "so", "too", "enough"),
        correct="so",
        explanation=(
            "Dopo l'intensificatore c'è solo l'aggettivo 'tired' e poi la conseguenza 'that...': "
            "la forma corretta è 'so'."
        ),
        clue="Aggettivo solo ('tired') + proposizione consecutiva con 'that'.",
        rule="so + aggettivo + that collega una qualità intensa alla sua conseguenza.",
    ),
    QuestionSpec(
        sentence="He is ______ a good player that every team wants him.",
        options=("so", "too", "such", "enough"),
        correct="such",
        explanation=(
            "'a good player' contiene l'articolo 'a' e il sostantivo 'player' prima di 'that': "
            "serve 'such' (such a good player that...)."
        ),
        clue="Articolo 'a' + aggettivo + sostantivo ('a good player') + 'that'.",
        rule="Con nome singolare davanti a 'that': such + a/an + aggettivo + nome + that.",
    ),
    QuestionSpec(
        sentence="These shoes are ______ small for you.",
        options=("so", "such", "enough", "too"),
        correct="too",
        explanation=(
            "Davanti all'aggettivo 'small' per dire che superano il limite utile per te ('for you') "
            "si usa 'too' ('troppo piccole')."
        ),
        clue="Aggettivo 'small' + destinatario 'for you' (senso di eccesso).",
        rule="too + aggettivo (+ for + persona) esprime qualcosa di eccessivo o inadatto.",
    ),
    QuestionSpec(
        sentence="There were ______ students in the classroom.",
        options=("too many", "too much", "too", "so"),
        correct="too many",
        explanation=(
            "'students' è un sostantivo plurale numerabile: per esprimere un numero eccessivo di "
            "persone o oggetti numerabili serve 'too many', non 'too much'."
        ),
        clue="Sostantivo plurale numerabile ('students').",
        rule="too many si usa con i sostantivi plurali numerabili (countable).",
    ),
    QuestionSpec(
        sentence="There's ______ noise in here.",
        options=("too many", "too much", "such", "enough"),
        correct="too much",
        explanation=(
            "'noise' (rumore) è un sostantivo non numerabile singolare ('There is'): "
            "l'eccesso di quantità si esprime con 'too much'."
        ),
        clue="Verbo singolare 'There is' + nome non numerabile ('noise').",
        rule="too much si usa con i sostantivi non numerabili (uncountable).",
    ),
    QuestionSpec(
        sentence="He isn't old ______ to drive.",
        options=("so", "too", "enough", "such"),
        correct="enough",
        explanation=(
            "Lo spazio segue l'aggettivo 'old' e precede l'infinito con 'to' ('to drive'): "
            "'enough' si mette sempre dopo l'aggettivo."
        ),
        clue="Posizione dopo l'aggettivo 'old' + infinito 'to drive'.",
        rule="aggettivo + enough (+ to + verbo) indica il grado necessario per fare qualcosa.",
    ),
    QuestionSpec(
        sentence="Have we got ______ time to finish?",
        options=("too many", "too much", "so", "enough"),
        correct="enough",
        explanation=(
            "In domanda davanti al sostantivo non numerabile 'time' + 'to finish' si chiede se "
            "c'è il tempo necessario: 'enough' precede il sostantivo."
        ),
        clue="Sostantivo 'time' + infinito 'to finish' (quantità necessaria).",
        rule="'enough' precede il sostantivo: enough + sostantivo (+ to + verbo).",
    ),
)


class SoSuchTooEnoughTopic:
    id = "english.grammar.so_such_too_enough"
    family = "english"
    difficulties = ("easy",)
    label_key = "topic.english_so_such_too_enough"
    scenarios: tuple[str, ...] = ()

    def generate(
        self,
        rng: random.Random,
        difficulty: str,
        seed: int,
        index: int,
        options: dict | None = None,
    ) -> Item:
        # Fixed twenty-sentence worksheet: index picks the sentence in authored order so
        # every reload preserves the sequence and explanations.
        spec = QUESTIONS[index % len(QUESTIONS)]

        payload = {
            "options": list(spec.options),
            "correct": [spec.correct],
            "explanation": [spec.explanation],
        }
        steps = (
            Step(label_key="step.grammar_analysis", latex=f"\\text{{{spec.clue}}}"),
            Step(label_key="step.rule_application", latex=f"\\text{{{spec.rule}}}"),
        )
        answer = Answer(
            latex=f"\\text{{{spec.correct}}}",
            kind="multiple_choice",
            payload=payload,
        )
        return Item(
            topic=self.id,
            difficulty=difficulty,
            seed=seed,
            index=index,
            params={},
            statement_key=spec.sentence,
            steps=steps,
            answer=answer,
        )

    def verify(self, item: Item) -> VerificationResult:
        if item.topic != self.id:
            return VerificationResult(False, "topic_mismatch")
        if item.difficulty not in self.difficulties:
            return VerificationResult(False, "invalid_difficulty")
        if item.answer.kind != "multiple_choice":
            return VerificationResult(False, "kind_mismatch")
        if BLANK not in item.statement_key:
            return VerificationResult(False, "missing_blank")

        payload = item.answer.payload
        options = payload.get("options", [])
        if len(options) != 4:
            return VerificationResult(False, "invalid_option_count")
        if len(set(options)) != len(options):
            return VerificationResult(False, "duplicate_options")
        if any(opt not in VALID_CHOICES for opt in options):
            return VerificationResult(False, "invalid_choice_token")

        correct = payload.get("correct", [])
        if not correct or correct[0] not in options:
            return VerificationResult(False, "invalid_or_missing_correct_answer")

        explanation = payload.get("explanation", [])
        if not explanation or not explanation[0].strip():
            return VerificationResult(False, "missing_explanation")

        if len(item.steps) < 2:
            return VerificationResult(False, "missing_steps")

        return VerificationResult(True, "ok")


TOPIC = SoSuchTooEnoughTopic()
