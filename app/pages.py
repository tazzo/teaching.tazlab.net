"""The page catalogue: the site's information architecture (three levels).

    macro (Matematica | Fisica | English | Tedesco)
      └── sub (Equazioni, Disequazioni, Cinematica, Grammatica, 1A, 1B, 1C, Zahlen ...)
           └── page — a *kind of exercise* with its own layout:
                problem        statement + steps + answer
                graph_reading  a graph is shown and the answer is read off it
                graph_filling  the data are given and the student fills an EMPTY graph
                multiple_choice fill-in-the-blank with multiple choice options
                classification_choice  the kind of sentence is chosen first, and only then
                                       can the multiple choice answer be checked
                completion_choice  a sentence with a gap: the missing word is typed in, or
                                   chosen among four — the card itself says which, so one
                                   page can hold both and the reason comes after the answer
                popup_gap      fill-in-the-blank where tapping the gap opens a four-word
                               pop-up, and tapping a difficult word opens its Italian
                               meaning with a pronunciation button
                schede_list    not an exercise at all: the sheets to read and print, each
                               behind a stable address, with the version it is

A page binds a kind to a topic (and optionally a difficulty), because the same
generator can be presented in different ways: reading a graph and completing one use
the same physics but require different work from the student.

Adding a page is one entry here plus its label in ``app/i18n``; the frontend routes and
renders from this catalogue, so no navigation logic is duplicated in the client.
"""

from __future__ import annotations

from dataclasses import dataclass

# page kinds — each maps to a renderer in web/src/pages.js
PROBLEM = "problem"
GRAPH_READING = "graph_reading"
GRAPH_FILLING = "graph_filling"
MULTIPLE_CHOICE = "multiple_choice"
# The same multiple choice, asked in two moves: the student first names the kind the
# sentence asks for, and only then can the answer be checked. The separate kind exists
# because the interaction is different (a selector, a check that starts disabled), not
# because the grammar is.
CLASSIFICATION_CHOICE = "classification_choice"
# German fills a gap with a word of its own, or picks it among four: the exercise is the
# same sentence, and the card says in its payload which of the two it is
# (`format: completion|choice`). One kind, because the layout is one — a sentence, a
# control under it, and the reason once the answer is given — and because a girl of ten
# should not meet a different page for every way a word can be asked.
COMPLETION_CHOICE = "completion_choice"
# A sentence with a gap; the student taps the gap and chooses among four words in a
# pop-up. Difficult words in the sentence open a translation/pronunciation pop-up, and
# one final check scores the whole batch and reveals the reason for every sentence.
POPUP_GAP = "popup_gap"
# The one page that is not generated: it lists the sheets (`app/schede.py`) and offers
# the PDFs. It is a page and not a separate mini-site because the operator reaches it from
# the same menu as everything else, and because a page whose content is a folder must be
# rebuilt on every push like the rest.
SCHEDE_LIST = "schede_list"
KINDS = (PROBLEM, GRAPH_READING, GRAPH_FILLING, MULTIPLE_CHOICE, CLASSIFICATION_CHOICE,
         COMPLETION_CHOICE, POPUP_GAP, SCHEDE_LIST)


@dataclass(frozen=True)
class Page:
    id: str
    macro: str            # "matematica" | "fisica" | "english"
    sub: str              # sub-topic slug
    kind: str             # one of KINDS
    topic: str            # the generator that backs it
    difficulty: str | None = None   # None = the page exposes the difficulty selector
    label_key: str = ""
    order: int = 0
    # True when the backing topic exposes `configurer()`; the catalogue then serves its
    # control descriptor and the client renders the form generically (no per-page code).
    configurable: bool = False
    # How many graphs one click produces. None = the client offers the count selector; a
    # page whose point is "give me one graph I can question a student on" pins it to 1.
    count: int | None = None
    # Some pages are read by the teacher, not the student: there is nobody to state the
    # problem to and nobody to solve it in front of. A mill page therefore shows the graph
    # and nothing else — no statement, no steps, no solution, and nothing drawn on the
    # graph that names the reading or the kind of motion.
    bare_graph: bool = False
    # The short explanation in Italian a page opens with, above the exercises: three to six
    # lines with the examples in the language being learnt. Empty = the page has none, and
    # the client draws nothing (no empty box). The text lives in ``app/i18n`` like every
    # other label, so the client never holds a page's words in its own source.
    intro_key: str = ""


PAGES: tuple[Page, ...] = (
    # --- Fisica / Cinematica -------------------------------------------------
    # The graph-reading page is backed by the piecewise-motion generator and exposes a
    # configurator that is all "random" by default: the teacher clicks and gets one graph
    # to build oral questions on (STRUCTURE §4.2).
    Page("cinematica-grafici-lettura", "fisica", "cinematica", GRAPH_READING,
         "physics.kinematics.segments", None, "page.cinematica.graph_reading", 10,
         configurable=True, count=1, bare_graph=True),
    Page("cinematica-grafici-completamento", "fisica", "cinematica", GRAPH_FILLING,
         "physics.kinematics.uniform", "easy", "page.cinematica.graph_filling", 20),
    Page("cinematica-problemi", "fisica", "cinematica", PROBLEM,
         "physics.kinematics.uniform", None, "page.cinematica.problems", 30),
    Page("cinematica-accelerato-problemi", "fisica", "cinematica", PROBLEM,
         "physics.kinematics.accelerated", None, "page.cinematica.accelerated_problems", 40),
    Page("cinematica-accelerato-grafici", "fisica", "cinematica", GRAPH_READING,
         "physics.kinematics.accelerated", "medium", "page.cinematica.accelerated_graphs", 50),
    Page("cinematica-multifase-problemi", "fisica", "cinematica", PROBLEM,
         "physics.kinematics.multi_phase", None, "page.cinematica.multiphase_problems", 60),
    Page("cinematica-multifase-grafici", "fisica", "cinematica", GRAPH_READING,
         "physics.kinematics.multi_phase", "easy", "page.cinematica.multiphase_graphs", 70),
    Page("cinematica-relativo-problemi", "fisica", "cinematica", PROBLEM,
         "physics.kinematics.relative", None, "page.cinematica.relative_problems", 80),
    Page("cinematica-relativo-grafici", "fisica", "cinematica", GRAPH_READING,
         "physics.kinematics.relative", "easy", "page.cinematica.relative_graphs", 90),
    Page("cinematica-circolare-problemi", "fisica", "cinematica", PROBLEM,
         "physics.kinematics.circular", None, "page.cinematica.circular_problems", 100),
    # --- Matematica / Equazioni ---------------------------------------------
    Page("equazioni-primo-grado", "matematica", "equazioni", PROBLEM,
         "math.equations.first_degree", None, "page.equazioni.first_degree", 10),
    Page("equazioni-secondo-grado", "matematica", "equazioni", PROBLEM,
         "math.equations.second_degree", None, "page.equazioni.second_degree", 20),
    Page("equazioni-frazionarie", "matematica", "equazioni", PROBLEM,
         "math.equations.fractional", None, "page.equazioni.fractional", 30),
    # --- Matematica / Disequazioni ------------------------------------------
    Page("disequazioni-primo-grado", "matematica", "disequazioni", PROBLEM,
         "math.inequalities.first_degree", None, "page.disequazioni.first_degree", 10),
    Page("disequazioni-secondo-grado", "matematica", "disequazioni", PROBLEM,
         "math.inequalities.second_degree", None, "page.disequazioni.second_degree", 20),
    Page("disequazioni-frazionarie", "matematica", "disequazioni", PROBLEM,
         "math.inequalities.rational", None, "page.disequazioni.rational", 30),
    # --- Matematica / Sistemi ------------------------------------------------
    Page("sistemi-lineari", "matematica", "sistemi", PROBLEM,
         "math.systems.linear_2x2", None, "page.sistemi.linear", 10),
    Page("sistemi-lineare-quadratica", "matematica", "sistemi", PROBLEM,
         "math.systems.linear_quadratic", None, "page.sistemi.linear_quadratic", 20),
    Page("sistemi-disequazioni", "matematica", "sistemi", PROBLEM,
         "math.systems.inequalities_2x2", None, "page.sistemi.inequalities", 30),
    # --- English / Grammatica ------------------------------------------------
    Page("english-present-perfect", "english", "grammatica", MULTIPLE_CHOICE,
         "english.grammar.present_perfect", "easy", "page.english.present_perfect", 10, count=20),
    # The same grammar one level up: the easy page asks which form, this one asks why —
    # duration against result on the same verb, verbs of state, and the for/since traps.
    # Its topic declares one level only and the page pins it, so the selector disappears.
    Page("english-present-perfect-medium", "english", "grammatica", MULTIPLE_CHOICE,
         "english.grammar.present_perfect_medium", "medium",
         "page.english.present_perfect_medium", 15, count=20),
    # The one relative-clause page on the site. Three pages asked this grammar and two
    # were duplicates (task-281711): one asked only the pronoun, the other printed the
    # classification beside every option — the kind was the answer, repeated, so it could
    # be read off the pattern without looking at the commas. Here the sentence carries no
    # label: the student names the kind with a button, the check stays disabled until one
    # is chosen, and only then does the pronoun get asked.
    Page("english-relative-classification", "english", "grammatica", CLASSIFICATION_CHOICE,
         "english.grammar.relative_classification", "easy",
         "page.english.relative_classification", 20, count=20),
    # The same two-move interaction, on the grammar the same schema pairs with it: the
    # present perfect simple against the continuous (result against duration, and the verbs
    # of state that refuse the continuous), with the relative pronouns closing the batch.
    # The picker asks the kind first — action/state verb, or defining/non-defining clause —
    # and the form is chosen only after, which is why this is not a multiple choice page.
    Page("english-present-perfect-simple-continuous", "english", "grammatica",
         CLASSIFICATION_CHOICE, "english.grammar.present_perfect_simple_continuous", "medium",
         "page.english.present_perfect_simple_continuous", 30, count=20),
    # The exercises documented first for Francesco (15 anni, seconda liceo artistico):
    # twenty fixed simple sentences on comparatives and superlatives, one rule per
    # sentence, always the same twenty in the same order. Multiple-choice options stay
    # hidden until the gap is tapped, difficult words open an Italian meaning with
    # pronunciation, and one final check scores the batch and explains every answer.
    # Its own kind because the interaction is neither a visible multiple choice nor a
    # typed completion.
    Page("english-comparatives-superlatives", "english", "grammatica", POPUP_GAP,
         "english.grammar.comparatives_superlatives", "easy",
         "page.english.comparatives_superlatives", 40, count=20,
         intro_key="intro.english.comparatives_superlatives"),
    Page("english-so-such-too-enough", "english", "grammatica", MULTIPLE_CHOICE,
         "english.grammar.so_such_too_enough", "easy",
         "page.english.so_such_too_enough", 50, count=20,
         intro_key="intro.english.so_such_too_enough"),
    # --- Tedesco / Einheit 1 «Du und ich» ------------------------------------
    # The operator's section for Emma (prima media), built on the book's index: four
    # topics, five pages. 1B is the one topic with two pages because the book gives it two
    # things at once — the articles and the possessive — and one page asking both would be
    # the duplicate the operator refuses. Every page carries its own short explanation in
    # Italian (``intro_key``), fifteen to eighteen exercises, and both a completion and a
    # multiple choice; the reasons come from the topic's payload.
    Page("tedesco-1a-laender-kommen", "tedesco", "1a", COMPLETION_CHOICE,
         "german.unit1a.laender", "easy", "page.tedesco.unit1a", 10, count=18,
         intro_key="intro.tedesco.unit1a"),
    Page("tedesco-1b-artikel", "tedesco", "1b", COMPLETION_CHOICE,
         "german.unit1b.artikel", "easy", "page.tedesco.unit1b_artikel", 20, count=18,
         intro_key="intro.tedesco.unit1b_artikel"),
    Page("tedesco-1b-possessivi", "tedesco", "1b", COMPLETION_CHOICE,
         "german.unit1b.possessivi", "easy", "page.tedesco.unit1b_possessivi", 30, count=18,
         intro_key="intro.tedesco.unit1b_possessivi"),
    Page("tedesco-1c-familie", "tedesco", "1c", COMPLETION_CHOICE,
         "german.unit1c.familie", "easy", "page.tedesco.unit1c", 40, count=18,
         intro_key="intro.tedesco.unit1c"),
    Page("tedesco-zahlen", "tedesco", "zahlen", COMPLETION_CHOICE,
         "german.zahlen", "easy", "page.tedesco.zahlen", 50, count=18,
         intro_key="intro.tedesco.zahlen"),
    # --- Schede ---------------------------------------------------------------
    # The sheets to read and print, in a section of their own: the operator asked for one
    # place where the latest version of every sheet is always behind the same link, so the
    # link he saved never rots. `topic` is empty because there is no generator behind it —
    # the page reads `schede/schede.json`, and `/api/pages` lets a topic-less page through
    # only for this kind.
    Page("schede-matematica", "schede", "matematica", SCHEDE_LIST,
         "", None, "page.schede.matematica", 10, intro_key="intro.schede"),
)

MACROS: tuple[str, ...] = ("matematica", "fisica", "english", "tedesco", "schede")


def is_available(page: Page, topics) -> bool:
    """A page reaches the menu when its generator exists — or when it needs none."""
    return page.kind == SCHEDE_LIST or page.topic in topics


def subs(macro: str) -> list[str]:
    """Sub-topics present under a macro, in page order."""
    seen: list[str] = []
    for page in sorted(PAGES, key=lambda p: p.order):
        if page.macro == macro and page.sub not in seen:
            seen.append(page.sub)
    return seen


def pages_for(macro: str, sub: str) -> list[Page]:
    return [p for p in sorted(PAGES, key=lambda p: p.order) if p.macro == macro and p.sub == sub]


def find_page(page_id: str) -> Page | None:
    return next((p for p in PAGES if p.id == page_id), None)
