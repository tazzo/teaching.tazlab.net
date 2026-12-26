// Frontend end-to-end tests for the so / such / too / enough English worksheet (popup_gap),
// hover/click Italian translations, dropdown gap choices, progress bar, and site-wide accents.

import { readFileSync } from "node:fs";
import { afterEach, beforeAll, beforeEach, describe, expect, test, vi } from "vitest";

import catalogue from "./fixtures/pages.json";
import items from "./fixtures/items.json";
import strings from "../../app/i18n/it.json";

const SHEET = readFileSync(`${process.cwd()}/src/styles.css`, "utf8");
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

const PAGE = catalogue.pages.find((page) => page.id === "english-so-such-too-enough");
const HREF = `#/${PAGE.macro}/${PAGE.sub}/${PAGE.id}`;
const BATCH = items.so_such_too_enough.body.items;

const openPage = async () => {
  await goTo(HREF);
  await vi.waitFor(() => expect(view().querySelectorAll("article.card")).toHaveLength(20));
  return [...view().querySelectorAll("article.card")];
};

const gapOf = (card) => card.querySelector(".gap-button");
const popupNow = () => document.querySelector(".word-popup");
const optionsNow = () => [...popupNow().querySelectorAll(".gap-option")];

const choose = (card, text) => {
  gapOf(card).click();
  const option = optionsNow().find((button) => button.textContent === text);
  expect(option, `option ${text} not offered`).toBeTruthy();
  option.click();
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

describe("so / such / too / enough popup_gap exercise", () => {
  test("catalogue serves all 20 sentences as popup_gap under Inglese > Grammatica", () => {
    expect(PAGE).toBeTruthy();
    expect(PAGE.macro).toBe("english");
    expect(PAGE.kind).toBe("popup_gap");
    expect(PAGE.count).toBe(20);
    expect(BATCH).toHaveLength(20);
  });

  test("renders dropdown gap buttons, hover/click Italian glossary words, and English green theme", async () => {
    const cards = await openPage();
    expect(document.body.dataset.macro).toBe("english");
    expect(view().querySelector(".page-intro").textContent).toBe(strings[PAGE.intro_key]);

    const first = cards[0];
    expect(gapOf(first).textContent).toBe("______");
    const boringBtn = [...first.querySelectorAll(".word-button")]
      .find((b) => b.textContent === "boring");
    expect(boringBtn).toBeTruthy();
    expect(boringBtn.dataset.meaning).toBe("noioso");
    expect(boringBtn.title).toBe("noioso");

    boringBtn.click();
    expect(popupNow().querySelector(".word-popup-meaning").textContent).toBe("noioso");
  });

  test("dropdown gap selection updates live progress and final check scores all 20 cards", async () => {
    const cards = await openPage();
    const progress = view().querySelector(".worksheet-progress");
    expect(progress.hidden).toBe(false);
    expect(progress.querySelector(".progress-count").textContent).toBe("Completati: 0 su 20");

    // Fill all 20: #0 intentionally wrong, #1..#19 right -> score 19 / 20
    cards.forEach((card, index) => {
      const payload = BATCH[index].answer.payload;
      const pick = index === 0
        ? payload.options.find((opt) => opt !== payload.correct[0])
        : payload.correct[0];
      choose(card, pick);
    });

    expect(progress.querySelector(".progress-count").textContent).toBe("Completati: 20 su 20");
    expect(progress.querySelector(".progress-fill").style.width).toBe("100%");

    const summary = view().querySelector(".popup-gap-summary");
    summary.querySelector(".popup-gap-check").click();

    expect(summary.querySelector(".popup-gap-summary-status").textContent)
      .toBe("Punteggio: 19 su 20");
    expect(cards[0].classList.contains("is-incorrect")).toBe(true);
    expect(cards[0].querySelector(".choice-explanation").textContent)
      .toBe(BATCH[0].answer.payload.explanation[0]);
    expect(cards[1].classList.contains("is-correct")).toBe(true);
  });
});

describe("site-wide aesthetic theme and subject accents", () => {
  test("home page renders subject icons and data-macro attributes for every section", () => {
    expect(document.body.dataset.macro).toBe("home");
    const homeLinks = [...view().querySelectorAll(".link-list a")];
    expect(homeLinks.map((a) => a.dataset.macro)).toEqual(catalogue.macros);
    homeLinks.forEach((a) => {
      expect(a.querySelector(".subject-badge svg.subject-icon")).not.toBeNull();
    });
  });

  test("stylesheet defines warm cream ground, deep ink blue, hover tooltips, dropdown gap, and subject accents", () => {
    expect(SHEET).toMatch(/--surface-alt:\s*#fbf7ef/);
    expect(SHEET).toMatch(/--ink:\s*#172542/);
    expect(SHEET).toMatch(/overflow-x:\s*clip/);
    expect(SHEET).toMatch(/touch-action:\s*manipulation/);
    expect(SHEET).toMatch(/\.gap-button::after/);
    expect(SHEET).toMatch(/\.word-button\[data-meaning\]:hover::after/);
    expect(SHEET).toMatch(/\[data-macro="matematica"\]/);
    expect(SHEET).toMatch(/\[data-macro="fisica"\]/);
    expect(SHEET).toMatch(/\[data-macro="english"\]/);
    expect(SHEET).toMatch(/\[data-macro="tedesco"\]/);
  });

  test("word glossary pop-up clamps cleanly inside a 360px mobile viewport", async () => {
    const prevWidth = window.innerWidth;
    window.innerWidth = 360;
    try {
      const [card] = await openPage();
      const wordBtn = card.querySelector(".word-button");
      wordBtn.getBoundingClientRect = () => ({ left: 320, right: 356, top: 100, bottom: 124 });
      wordBtn.click();
      const popup = popupNow();
      expect(popup).not.toBeNull();
      const leftPx = parseFloat(popup.style.left);
      expect(leftPx).toBeGreaterThanOrEqual(8);
      expect(leftPx).toBeLessThanOrEqual(360 - 8);
    } finally {
      window.innerWidth = prevWidth;
    }
  });
});
