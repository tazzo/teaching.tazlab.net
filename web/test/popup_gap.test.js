// The comparatives and superlatives page, driven end to end in jsdom: the four options
// stay hidden until the gap is tapped, the chosen word lands in the sentence, difficult
// words open their Italian meaning and pronunciation, and one final check scores the
// batch and only then shows the explanation of every sentence.
//
// The fixtures are pinned against the API by `tests/test_web_fixture.py`, so these tests
// render the real twenty-card batch and not a hand-written imitation of it.

import { afterEach, beforeAll, beforeEach, describe, expect, test, vi } from "vitest";

import catalogue from "./fixtures/pages.json";
import items from "./fixtures/items.json";
import strings from "../../app/i18n/it.json";

const { main } = await import("../src/app.js");

const view = () => document.getElementById("view");
const requested = [];

const ok = (body) => ({ ok: true, status: 200, json: async () => body });

function stubFetch() {
  return vi.fn(async (url) => {
    const path = String(url);
    requested.push(path);
    if (path.startsWith("/api/i18n")) return ok(strings);
    if (path.startsWith("/api/pages")) return ok(catalogue);
    const target = new URL(path, "https://teaching.tazlab.net");
    const topic = target.searchParams.get("topic");
    const fixture = Object.values(items).find((entry) => entry.body.topic === topic);
    if (!fixture) throw new Error(`no items fixture for topic "${topic}"`);
    return ok(fixture.body);
  });
}

const goTo = async (hash, search = "") => {
  history.replaceState(null, "", `${location.pathname}${search}`);
  location.hash = hash;
  await new Promise((resolve) => setTimeout(resolve, 0));
  window.dispatchEvent(new HashChangeEvent("hashchange"));
  await Promise.resolve();
};

const PAGE = catalogue.pages.find((page) => page.id === "english-comparatives-superlatives");
const HREF = `#/${PAGE.macro}/${PAGE.sub}/${PAGE.id}`;
const BATCH = items.popup_gap.body.items;

const openPage = async () => {
  await goTo(HREF);
  await vi.waitFor(() => expect(view().querySelectorAll("article.card")).toHaveLength(20));
  return [...view().querySelectorAll("article.card")];
};

const gapOf = (card) => card.querySelector(".gap-button");
const popupNow = () => document.querySelector(".word-popup");
const closePopup = () => document.querySelector(".word-popup-close")?.click();

const openGap = (card) => {
  gapOf(card).click();
  return popupNow();
};

const optionsNow = () => [...popupNow().querySelectorAll(".gap-option")];

const choose = (card, text) => {
  openGap(card);
  const option = optionsNow().find((button) => button.textContent === text);
  expect(option, `option ${text} not offered`).toBeTruthy();
  option.click();
};

const answerAllCorrectly = (cards) => {
  cards.forEach((card, index) => {
    choose(card, BATCH[index].answer.payload.correct[0]);
  });
};

beforeAll(async () => {
  document.body.innerHTML =
    '<h1 id="title"><a href="#/">Didattica</a></h1><nav id="topnav"></nav><main id="view"></main>';
  window.scrollTo = () => {};
  window.matchMedia = (query) => ({
    matches: false, media: query, onchange: null,
    addListener() {}, removeListener() {},
    addEventListener() {}, removeEventListener() {}, dispatchEvent: () => false,
  });
  vi.stubGlobal("fetch", stubFetch());
  await main();
});

beforeEach(async () => {
  await goTo("");
  requested.length = 0;
});

afterEach(() => {
  document.querySelector(".word-popup")?.remove();
  vi.unstubAllGlobals();
  vi.stubGlobal("fetch", stubFetch());
});

describe("the page is the catalogue's, and loads its own batch", () => {
  test("the catalogue serves the popup_gap page with twenty cards", () => {
    expect(PAGE.kind).toBe("popup_gap");
    expect(PAGE.count).toBe(20);
    expect(PAGE.topic).toBe("english.grammar.comparatives_superlatives");
    expect(BATCH).toHaveLength(20);
  });

  test("opens on the twenty cards without a form, with the seed and count app.js uses", async () => {
    const cards = await openPage();
    expect(cards).toHaveLength(20);
    expect(view().querySelector("form.controls")).toBeNull();

    const generate = requested.filter((url) => url.startsWith("/api/generate"));
    expect(new Set(generate).size).toBe(1);
    const url = new URL(generate[0], "https://teaching.tazlab.net");
    expect(url.searchParams.get("topic")).toBe(PAGE.topic);
    expect(url.searchParams.get("seed")).toBe("1");
    expect(url.searchParams.get("count")).toBe("20");
    expect(url.searchParams.get("figure")).toBe("full");
  });

  test("prints the short Italian intro above the cards", async () => {
    await openPage();
    const intro = view().querySelector(".page-intro");
    expect(intro).not.toBeNull();
    expect(intro.textContent).toBe(strings[PAGE.intro_key]);
    expect(intro.textContent.split("\n").filter((line) => line.trim()).length).toBeGreaterThanOrEqual(3);
  });

  test("every sentence carries one gap and none prints its answer", async () => {
    const cards = await openPage();
    cards.forEach((card, index) => {
      const gap = gapOf(card);
      expect(gap).not.toBeNull();
      expect(gap.textContent).toBe("______");
      const statement = card.querySelector(".statement").textContent;
      const answer = BATCH[index].answer.payload.correct[0];
      expect(statement).not.toContain(answer);
      expect(card.querySelector(".gap-option")).toBeNull();
      expect(card.querySelector(".choice-explanation")).toBeNull();
      expect(card.querySelector(".choice-status")).toBeNull();
    });
  });

  test("only difficult words are tappable, and the everyday words stay plain", async () => {
    const cards = await openPage();
    cards.forEach((card, index) => {
      const glossary = BATCH[index].answer.payload.glossary_word;
      const buttons = [...card.querySelectorAll(".word-button")].map((b) => b.textContent);
      expect(buttons).toEqual(glossary);
    });
    const first = cards[0];
    const words = [...first.querySelectorAll(".word-button")].map((b) => b.textContent);
    expect(words).toEqual(["schoolbag", "yours"]);
    expect(first.querySelector(".statement").textContent).toContain("My");
    // the whole sentence is never turned into a translation button
    expect(first.querySelectorAll("button.word-button").length).toBeLessThan(6);
  });
});

describe("tapping the gap opens the four words", () => {
  test("the pop-up offers four options and the chosen word lands in the sentence", async () => {
    const [card] = await openPage();
    const payload = BATCH[0].answer.payload;

    const popup = openGap(card);
    expect(popup).not.toBeNull();
    expect(popup.getAttribute("role")).toBe("dialog");
    const labels = optionsNow().map((button) => button.textContent);
    expect(labels).toHaveLength(4);
    expect(new Set(labels).size).toBe(4);
    expect(labels).toEqual(payload.options);

    // choose a wrong word: it appears in the sentence, the pop-up closes, no reason yet
    const wrong = payload.options.find((option) => option !== payload.correct[0]);
    optionsNow().find((button) => button.textContent === wrong).click();
    expect(popupNow()).toBeNull();
    expect(gapOf(card).textContent).toBe(wrong);
    expect(gapOf(card).classList.contains("filled")).toBe(true);
    expect(card.querySelector(".choice-status")).toBeNull();
    expect(card.querySelector(".choice-explanation")).toBeNull();

    // reopening offers the four words again; the right one replaces the wrong one
    openGap(card);
    expect(optionsNow()).toHaveLength(4);
    optionsNow().find((button) => button.textContent === payload.correct[0]).click();
    expect(gapOf(card).textContent).toBe(payload.correct[0]);
    expect(card.querySelector(".statement").textContent).toContain(payload.correct[0]);
  });

  test("pressing Escape or tapping outside closes the pop-up", async () => {
    const [card] = await openPage();
    openGap(card);
    expect(popupNow()).not.toBeNull();
    document.dispatchEvent(new KeyboardEvent("keydown", { key: "Escape", bubbles: true }));
    expect(popupNow()).toBeNull();

    openGap(card);
    expect(popupNow()).not.toBeNull();
    document.body.click();
    expect(popupNow()).toBeNull();
  });
});

describe("difficult words open their Italian meaning and pronunciation", () => {
  test("the pop-up shows the word, its contextual meaning and a listen button", async () => {
    const [card] = await openPage();
    const payload = BATCH[0].answer.payload;
    const wordButton = [...card.querySelectorAll(".word-button")]
      .find((button) => button.textContent === "schoolbag");
    wordButton.click();

    const popup = popupNow();
    expect(popup).not.toBeNull();
    expect(popup.querySelector(".word-popup-word").textContent).toBe(payload.glossary_word[0]);
    expect(popup.querySelector(".word-popup-meaning").textContent).toBe(payload.glossary_meaning[0]);
    expect(popup.querySelector(".word-popup-listen").textContent).toBe(strings["ui.popup_gap_listen"]);

    closePopup();
    expect(popupNow()).toBeNull();
  });

  test("the listen button speaks the English word through the browser synthesis", async () => {
    const [card] = await openPage();
    const speak = vi.fn();
    const cancel = vi.fn();
    vi.stubGlobal("speechSynthesis", { speak, cancel });
    vi.stubGlobal("SpeechSynthesisUtterance", class {
      constructor(text) { this.text = text; }
    });

    card.querySelector(".word-button").click();
    popupNow().querySelector(".word-popup-listen").click();
    expect(cancel).toHaveBeenCalled();
    expect(speak).toHaveBeenCalledTimes(1);
    const utterance = speak.mock.calls[0][0];
    expect(utterance.text).toBe(BATCH[0].answer.payload.glossary_word[0]);
    expect(utterance.lang).toBe("en-GB");
  });
});

describe("one final check scores the whole batch", () => {
  test("refuses to score while a gap is still empty", async () => {
    const cards = await openPage();
    const summary = view().querySelector(".popup-gap-summary");
    expect(summary).not.toBeNull();
    summary.querySelector(".popup-gap-check").click();

    expect(summary.querySelector(".popup-gap-summary-status").textContent)
      .toBe(strings["ui.popup_gap_incomplete"]);
    expect(summary.querySelector(".popup-gap-summary-status").classList.contains("bad")).toBe(true);
    cards.forEach((card) => {
      expect(card.querySelector(".choice-status")).toBeNull();
      expect(card.dataset.checked).toBe("false");
    });
  });

  test("all right: 20 out of 20 and every reason revealed at once", async () => {
    const cards = await openPage();
    answerAllCorrectly(cards);
    cards.forEach((card) => expect(card.querySelector(".choice-explanation")).toBeNull());

    const summary = view().querySelector(".popup-gap-summary");
    const check = summary.querySelector(".popup-gap-check");
    check.click();

    const status = summary.querySelector(".popup-gap-summary-status");
    expect(status.textContent).toBe(
      strings["ui.popup_gap_score"].replace("{correct}", "20").replace("{total}", "20")
    );
    expect(status.classList.contains("good")).toBe(true);
    expect(check.disabled).toBe(true);

    cards.forEach((card) => {
      expect(card.classList.contains("is-correct")).toBe(true);
      expect(card.dataset.checked).toBe("true");
      expect(gapOf(card).disabled).toBe(true);
      expect(card.querySelector(".choice-status").classList.contains("good")).toBe(true);
      expect(card.querySelector(".choice-explanation").textContent).toBe(
        BATCH[cards.indexOf(card)].answer.payload.explanation[0]
      );
      expect(card.querySelector(".choice-hint")).toBeNull();
    });
  });

  test("one wrong: 19 out of 20, the wrong card says the right word, and the rest keep their reasons", async () => {
    const cards = await openPage();
    cards.forEach((card, index) => {
      const payload = BATCH[index].answer.payload;
      const pick = index === 0
        ? payload.options.find((option) => option !== payload.correct[0])
        : payload.correct[0];
      choose(card, pick);
    });

    const summary = view().querySelector(".popup-gap-summary");
    summary.querySelector(".popup-gap-check").click();

    expect(summary.querySelector(".popup-gap-summary-status").textContent).toBe(
      strings["ui.popup_gap_score"].replace("{correct}", "19").replace("{total}", "20")
    );
    const first = cards[0];
    expect(first.classList.contains("is-incorrect")).toBe(true);
    expect(first.querySelector(".choice-status").classList.contains("bad")).toBe(true);
    expect(first.querySelector(".choice-hint").textContent).toContain(
      BATCH[0].answer.payload.correct[0]
    );
    expect(first.querySelector(".choice-explanation").textContent)
      .toBe(BATCH[0].answer.payload.explanation[0]);
    for (const card of cards.slice(1)) {
      expect(card.classList.contains("is-correct")).toBe(true);
      expect(card.querySelector(".choice-explanation")).not.toBeNull();
    }
  });
});
