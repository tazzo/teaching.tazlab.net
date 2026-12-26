"""So / such / too / enough grammar exercise (English, A2/B1).

Twenty fixed fill-in-the-blank sentences using the `popup_gap` interaction model:
- tapping the blank opens a four-option dropdown/pop-up ("tipo tendina")
- harder words carry an Italian hover/click translation and English audio pronunciation
- one final check scores the whole worksheet and explains every grammar rule.
"""

from __future__ import annotations

import random
from typing import NamedTuple

from app.core.verify import VerificationResult
from app.generators.base import Answer, Item

BLANK = "[[blank]]"
VALID_CHOICES = frozenset({"so", "such", "too", "too many", "too much", "enough"})


class QuestionSpec(NamedTuple):
    sentence: str
    options: tuple[str, str, str, str]
    correct: str
    explanation: str
    glossary: tuple[tuple[str, str], ...] = ()


QUESTIONS: tuple[QuestionSpec, ...] = (
    QuestionSpec(
        sentence=f"The film was {BLANK} boring that we left early.",
        options=("so", "such", "too", "enough"),
        correct="so",
        explanation=(
            "Davanti a un aggettivo solo ('boring') seguito dalla conseguenza con 'that', "
            "si usa 'so'. 'Such' richiede un sostantivo dopo l'aggettivo."
        ),
        glossary=(("boring", "noioso"), ("left", "siamo andati via (passato di leave)"), ("early", "presto")),
    ),
    QuestionSpec(
        sentence=f"She is {BLANK} a kind teacher.",
        options=("so", "such", "too", "enough"),
        correct="such",
        explanation=(
            "C'è un sintagma nominale singolare con articolo indeterminativo ('a kind teacher'): "
            "con articolo + aggettivo + sostantivo si usa 'such', mai 'so'."
        ),
        glossary=(("kind", "gentile"), ("teacher", "insegnante")),
    ),
    QuestionSpec(
        sentence=f"They are {BLANK} nice neighbours.",
        options=("too", "so", "such", "enough"),
        correct="such",
        explanation=(
            "Davanti a un sostantivo plurale preceduto da aggettivo ('nice neighbours') "
            "si usa 'such' senza articolo indeterminativo."
        ),
        glossary=(("neighbours", "vicini di casa"),),
    ),
    QuestionSpec(
        sentence=f"He speaks {BLANK} fast that I can't follow him.",
        options=("such", "too", "enough", "so"),
        correct="so",
        explanation=(
            "Davanti all'avverbio 'fast' seguito dalla conseguenza con 'that' si usa 'so'. "
            "'Too' non regge una proposizione consecutiva introdotta da 'that'."
        ),
        glossary=(("speaks", "parla"), ("follow", "seguire / capire")),
    ),
    QuestionSpec(
        sentence=f"It was {BLANK} a hot day that we went to the lake.",
        options=("such", "so", "too", "enough"),
        correct="such",
        explanation=(
            "'a hot day' è un sintagma nominale singolare con articolo 'a' seguito da 'that': "
            "si usa 'such' (such a hot day that...)."
        ),
        glossary=(("lake", "lago"),),
    ),
    QuestionSpec(
        sentence=f"This bag is {BLANK} heavy for me.",
        options=("so", "too", "such", "enough"),
        correct="too",
        explanation=(
            "Prima dell'aggettivo 'heavy' con senso di eccesso rispetto a chi parla ('for me' = "
            "più del necessario o sopportabile) si usa 'too'."
        ),
        glossary=(("heavy", "pesante"),),
    ),
    QuestionSpec(
        sentence=f"There are {BLANK} cars in this street.",
        options=("too much", "too", "too many", "enough"),
        correct="too many",
        explanation=(
            "'cars' è un sostantivo plurale numerabile (countable): per indicare una quantità "
            "eccessiva di cose numerabili si usa 'too many', non 'too much'."
        ),
        glossary=(("street", "strada / via"),),
    ),
    QuestionSpec(
        sentence=f"You drink {BLANK} coffee in the evening.",
        options=("too many", "so", "enough", "too much"),
        correct="too much",
        explanation=(
            "'coffee' è un sostantivo non numerabile (uncountable): per indicare una quantità "
            "eccessiva si usa 'too much', non 'too many'."
        ),
        glossary=(("evening", "sera"),),
    ),
    QuestionSpec(
        sentence=f"Is the water warm {BLANK} for a swim?",
        options=("enough", "too", "so", "such"),
        correct="enough",
        explanation=(
            "Lo spazio viene subito dopo l'aggettivo ('warm'): solo 'enough' segue "
            "l'aggettivo per chiedere se la qualità è sufficiente."
        ),
        glossary=(("warm", "calda / tiepida"), ("swim", "nuotata / bagno")),
    ),
    QuestionSpec(
        sentence=f"We haven't got {BLANK} chairs for everyone.",
        options=("too much", "enough", "too many", "so"),
        correct="enough",
        explanation=(
            "In frase negativa davanti al sostantivo 'chairs' indica quantità sufficiente "
            "('abbastanza sedie per tutti'): si usa 'enough' prima del sostantivo."
        ),
        glossary=(("chairs", "sedie"), ("everyone", "tutti")),
    ),
    QuestionSpec(
        sentence=f"The soup was {BLANK} salty.",
        options=("such", "too", "so", "enough"),
        correct="so",
        explanation=(
            "Davanti a un singolo aggettivo ('salty') per rafforzarlo senza esprimere un eccesso "
            "con 'for/to' si usa 'so' ('così salata'). 'Such' richiede un sostantivo."
        ),
        glossary=(("soup", "zuppa / minestra"), ("salty", "salata")),
    ),
    QuestionSpec(
        sentence=f"It is {BLANK} an interesting book.",
        options=("so", "too", "enough", "such"),
        correct="such",
        explanation=(
            "Davanti al gruppo 'an interesting book' (articolo + aggettivo + sostantivo) "
            "si usa sempre 'such', mai 'so'."
        ),
        glossary=(("interesting", "interessante"),),
    ),
    QuestionSpec(
        sentence=f"We had {BLANK} good weather in June.",
        options=("such", "so", "too much", "enough"),
        correct="such",
        explanation=(
            "'weather' è un sostantivo non numerabile senza articolo: con aggettivo + sostantivo "
            "non numerabile si usa 'such', non 'so'."
        ),
        glossary=(("weather", "tempo (meteorologico)"), ("June", "giugno")),
    ),
    QuestionSpec(
        sentence=f"She was {BLANK} tired that she fell asleep on the sofa.",
        options=("such", "so", "too", "enough"),
        correct="so",
        explanation=(
            "Dopo l'intensificatore c'è solo l'aggettivo 'tired' e poi la conseguenza 'that...': "
            "la forma corretta è 'so'."
        ),
        glossary=(("tired", "stanca"), ("asleep", "addormentata (fell asleep = si è addormentata)"), ("sofa", "divano")),
    ),
    QuestionSpec(
        sentence=f"He is {BLANK} a good player that every team wants him.",
        options=("so", "too", "such", "enough"),
        correct="such",
        explanation=(
            "'a good player' contiene l'articolo 'a' e il sostantivo 'player' prima di 'that': "
            "serve 'such' (such a good player that...)."
        ),
        glossary=(("player", "giocatore"), ("team", "squadra")),
    ),
    QuestionSpec(
        sentence=f"These shoes are {BLANK} small for you.",
        options=("so", "such", "enough", "too"),
        correct="too",
        explanation=(
            "Davanti all'aggettivo 'small' per dire che superano il limite utile per te ('for you') "
            "si usa 'too' ('troppo piccole')."
        ),
        glossary=(("shoes", "scarpe"),),
    ),
    QuestionSpec(
        sentence=f"There were {BLANK} students in the classroom.",
        options=("too many", "too much", "too", "so"),
        correct="too many",
        explanation=(
            "'students' è un sostantivo plurale numerabile: per esprimere un numero eccessivo di "
            "persone o oggetti numerabili serve 'too many', non 'too much'."
        ),
        glossary=(("classroom", "aula / classe"),),
    ),
    QuestionSpec(
        sentence=f"There's {BLANK} noise in here.",
        options=("too many", "too much", "such", "enough"),
        correct="too much",
        explanation=(
            "'noise' (rumore) è un sostantivo non numerabile singolare ('There is'): "
            "l'eccesso di quantità si esprime con 'too much'."
        ),
        glossary=(("noise", "rumore"),),
    ),
    QuestionSpec(
        sentence=f"He isn't old {BLANK} to drive.",
        options=("so", "too", "enough", "such"),
        correct="enough",
        explanation=(
            "Lo spazio segue l'aggettivo 'old' e precede l'infinito con 'to' ('to drive'): "
            "'enough' si mette sempre dopo l'aggettivo."
        ),
        glossary=(("drive", "guidare"),),
    ),
    QuestionSpec(
        sentence=f"Have we got {BLANK} time to finish?",
        options=("too many", "too much", "so", "enough"),
        correct="enough",
        explanation=(
            "In domanda davanti al sostantivo non numerabile 'time' + 'to finish' si chiede se "
            "c'è il tempo necessario: 'enough' precede il sostantivo."
        ),
        glossary=(("finish", "finire"),),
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
        # Fixed twenty-sentence popup_gap worksheet matching the comparatives interaction.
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
        if any(opt not in VALID_CHOICES for opt in options):
            return VerificationResult(False, "invalid_choice_token")

        correct = payload.get("correct", [])
        if not correct or correct[0] not in options:
            return VerificationResult(False, "invalid_or_missing_correct_answer")

        explanation = payload.get("explanation", [])
        if not explanation or not explanation[0].strip():
            return VerificationResult(False, "missing_explanation")

        words = payload.get("glossary_word", [])
        meanings = payload.get("glossary_meaning", [])
        if len(words) != len(meanings) or not words:
            return VerificationResult(False, "glossary_mismatch")
        if any(not word.strip() or not meaning.strip()
               for word, meaning in zip(words, meanings)):
            return VerificationResult(False, "empty_glossary_entry")

        return VerificationResult(True, "ok")


TOPIC = SoSuchTooEnoughTopic()
