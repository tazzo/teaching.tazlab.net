// Frontend end-to-end tests for the so / such / too / enough English worksheet,
// plus site-wide subject accents, inline blanks, progress bar, and final score.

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

const optionButton = (card, text) =>
  [...card.querySelectorAll(".choice-option")]
    .find((btn) => btn.querySelector(".choice-text").textContent.trim() === text);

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
  vi.unstubAllGlobals();
  vi.stubGlobal("fetch", stubFetch());
});

describe("so / such / too / enough exercise", () => {
  test("catalogue serves all 20 sentences under Inglese > Grammatica", () => {
    expect(PAGE).toBeTruthy();
    expect(PAGE.macro).toBe("english");
    expect(PAGE.kind).toBe("multiple_choice");
    expect(PAGE.count).toBe(20);
    expect(BATCH).toHaveLength(20);
  });

  test("renders evident inline blanks, Italian intro, and English green theme", async () => {
    const cards = await openPage();
    expect(document.body.dataset.macro).toBe("english");
    expect(view().querySelector(".page-intro").textContent).toBe(strings[PAGE.intro_key]);
    cards.forEach((card) => {
      const blank = card.querySelector(".inline-blank");
      expect(blank).not.toBeNull();
      expect(blank.textContent).toBe("______");
    });
  });

  test("gives immediate green/red feedback with rule explanation and updates progress + final score", async () => {
    const cards = await openPage();
    const progress = view().querySelector(".worksheet-progress");
    expect(progress.hidden).toBe(false);
    expect(progress.querySelector(".progress-count").textContent).toBe("Completati: 0 su 20");
    expect(view().querySelector(".worksheet-summary").hidden).toBe(true);

    // Answer all 20: #0 intentionally wrong, #1..#19 right -> score 19 / 20
    cards.forEach((card, index) => {
      const payload = BATCH[index].answer.payload;
      const pick = index === 0
        ? payload.options.find((opt) => opt !== payload.correct[0])
        : payload.correct[0];
      optionButton(card, pick).click();
      card.querySelector(".page-actions button").click();

      const status = card.querySelector(".choice-status");
      expect(status.classList.contains(index === 0 ? "bad" : "good")).toBe(true);
      expect(status.querySelector(".choice-explanation").textContent).toBe(payload.explanation[0]);
    });

    expect(progress.querySelector(".progress-count").textContent).toBe("Completati: 20 su 20");
    expect(progress.querySelector(".progress-score").textContent).toBe("Punteggio: 19 su 20");
    expect(progress.querySelector(".progress-fill").style.width).toBe("100%");

    const summary = view().querySelector(".worksheet-summary");
    expect(summary.hidden).toBe(false);
    expect(summary.querySelector(".worksheet-score").textContent).toBe("Risultato finale: 19 su 20");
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

  test("stylesheet defines warm cream ground, deep ink blue, and distinct accents per subject", () => {
    expect(SHEET).toMatch(/--surface-alt:\s*#fbf7ef/);
    expect(SHEET).toMatch(/--ink:\s*#172542/);
    expect(SHEET).toMatch(/\[data-macro="matematica"\]/);
    expect(SHEET).toMatch(/\[data-macro="fisica"\]/);
    expect(SHEET).toMatch(/\[data-macro="english"\]/);
    expect(SHEET).toMatch(/\[data-macro="tedesco"\]/);
  });
});
