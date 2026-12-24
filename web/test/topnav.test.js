// The top menu on a phone: the real index.html markup drives a compact disclosure
// button instead of five inline links that cannot fit beside the brand. jsdom has no
// layout engine, so the DOM proves the button/nav wiring and the stylesheet pins the
// collapsed/expanded rules that apply at phone width.

import { readFileSync } from "node:fs";
import { beforeAll, describe, expect, test, vi } from "vitest";

import catalogue from "./fixtures/pages.json";
import strings from "../../app/i18n/it.json";

const HTML = readFileSync(`${process.cwd()}/index.html`, "utf8");
const SHEET = readFileSync(`${process.cwd()}/src/styles.css`, "utf8");
const { main } = await import("../src/app.js");
const phoneNav = {
  matches: true,
  media: "(max-width: 44rem)",
  listeners: [],
  addEventListener(type, listener) {
    if (type === "change") this.listeners.push(listener);
  },
  setMatches(matches) {
    this.matches = matches;
    this.listeners.forEach((listener) => listener({ matches, media: this.media }));
  },
};

function mediaBlocks() {
  const blocks = [];
  const opening = /@media([^{]+)\{/g;
  let match;
  while ((match = opening.exec(SHEET)) !== null) {
    let depth = 1;
    let at = opening.lastIndex;
    while (depth > 0 && at < SHEET.length) {
      if (SHEET[at] === "{") depth += 1;
      else if (SHEET[at] === "}") depth -= 1;
      at += 1;
    }
    blocks.push({ condition: match[1].trim(), body: SHEET.slice(opening.lastIndex, at - 1) });
  }
  return blocks;
}

function holdsAt(condition, width) {
  const rem = 16;
  const maxPx = [...condition.matchAll(/(?:max-)?width\s*<=?\s*([\d.]+)rem|max-width\s*:\s*([\d.]+)rem/g)]
    .map((m) => Number(m[1] ?? m[2]) * rem);
  if (maxPx.length) return width <= Math.min(...maxPx);
  const minPx = [...condition.matchAll(/min-width\s*:\s*([\d.]+)rem/g)].map((m) => Number(m[1]) * rem);
  if (minPx.length) return width >= Math.max(...minPx);
  return false;
}

beforeAll(async () => {
  document.body.innerHTML = HTML.match(/<body>([\s\S]*)<\/body>/)[1];
  window.scrollTo = () => {};
  window.matchMedia = vi.fn(() => phoneNav);
  vi.stubGlobal("fetch", vi.fn(async (url) => {
    const path = String(url);
    return {
      ok: true,
      status: 200,
      json: async () => (path.startsWith("/api/i18n") ? strings : catalogue),
    };
  }));
  await main();
});

describe("the top menu on a phone", () => {
  test("the header has a real Menu button wired to the navigation", () => {
    const button = document.getElementById("nav-toggle");
    expect(button).not.toBeNull();
    expect(button.tagName).toBe("BUTTON");
    expect(button.type).toBe("button");
    expect(button.textContent).toBe("Menu");
    expect(button.getAttribute("aria-expanded")).toBe("false");
    expect(button.getAttribute("aria-controls")).toBe("topnav");
    expect(button.nextElementSibling?.id).toBe("topnav");
    expect(document.getElementById("topnav").hidden).toBe(true);
    expect(document.querySelectorAll("#topnav a")).toHaveLength(catalogue.macros.length);
  });

  test("tapping Menu opens the panel and choosing a link closes it", () => {
    const button = document.getElementById("nav-toggle");
    const nav = document.getElementById("topnav");
    const link = document.querySelector("#topnav a");
    button.click();
    expect(button.getAttribute("aria-expanded")).toBe("true");
    expect(nav.hidden).toBe(false);
    link.addEventListener("click", (event) => event.preventDefault());
    link.click();
    expect(button.getAttribute("aria-expanded")).toBe("false");
    expect(nav.hidden).toBe(true);
  });

  test("Escape closes the panel and gives focus back to the button", () => {
    const button = document.getElementById("nav-toggle");
    const nav = document.getElementById("topnav");
    const link = document.querySelector("#topnav a");
    button.click();
    expect(nav.hidden).toBe(false);
    link.focus();
    document.dispatchEvent(new KeyboardEvent("keydown", { key: "Escape", bubbles: true }));
    expect(button.getAttribute("aria-expanded")).toBe("false");
    expect(nav.hidden).toBe(true);
    expect(document.activeElement).toBe(button);
  });

  test("tapping outside the header closes the panel", () => {
    const button = document.getElementById("nav-toggle");
    const nav = document.getElementById("topnav");
    button.click();
    document.body.click();
    expect(button.getAttribute("aria-expanded")).toBe("false");
    expect(nav.hidden).toBe(true);
  });

  test("a route change closes the panel", () => {
    const button = document.getElementById("nav-toggle");
    const nav = document.getElementById("topnav");
    button.click();
    history.replaceState(null, "", "#/fisica");
    window.dispatchEvent(new HashChangeEvent("hashchange"));
    expect(button.getAttribute("aria-expanded")).toBe("false");
    expect(nav.hidden).toBe(true);
  });

  test("a wider viewport shows the navigation without the button", () => {
    const nav = document.getElementById("topnav");
    phoneNav.setMatches(false);
    expect(nav.hidden).toBe(false);
    phoneNav.setMatches(true);
    expect(nav.hidden).toBe(true);
  });

  test("the phone stylesheet collapses the nav behind the button", () => {
    const phone = mediaBlocks().filter((block) => holdsAt(block.condition, 360));
    const css = phone.map((block) => block.body).join("\n");
    expect(phone.length).toBeGreaterThan(0);
    expect(SHEET).toMatch(/\.nav-toggle\s*\{\s*display:\s*none;\s*\}/);
    expect(SHEET).toMatch(/\.topnav\[hidden\]\s*\{\s*display:\s*none;\s*\}/);
    expect(css).toMatch(/\.nav-toggle\s*\{[^}]*display:\s*inline-flex/s);
    expect(css).toMatch(/\.topnav\s*\{[^}]*position:\s*absolute/s);
    expect(css).toMatch(/\.topnav\s*\{[^}]*flex-direction:\s*column/s);
    expect(css).toMatch(/\.topnav a\s*\{[^}]*min-height:\s*var\(--control-height\)/s);
  });
});
