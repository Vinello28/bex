import { test } from "node:test";
import assert from "node:assert/strict";

const {
  THEME_STORAGE_KEY,
  normalizeTheme,
  resolveTheme,
  sourceMediaForTheme,
  themeColorFor,
} = await import("../../site/assets/js/theme.js");

test("importing in Node makes no DOM errors", () => {
  assert.equal(typeof document, "undefined");
  assert.equal(THEME_STORAGE_KEY, "bex-site-theme");
});

test("normalizeTheme accepts only light and dark", () => {
  assert.equal(normalizeTheme("light"), "light");
  assert.equal(normalizeTheme("dark"), "dark");
  assert.equal(normalizeTheme(""), null);
  assert.equal(normalizeTheme("auto"), null);
  assert.equal(normalizeTheme("LIGHT"), null);
  assert.equal(normalizeTheme(null), null);
  assert.equal(normalizeTheme(undefined), null);
  assert.equal(normalizeTheme(42), null);
});

test("resolveTheme prefers valid stored theme over OS preference", () => {
  assert.equal(resolveTheme("light", true), "light");
  assert.equal(resolveTheme("dark", false), "dark");
  assert.equal(resolveTheme("light", false), "light");
  assert.equal(resolveTheme("dark", true), "dark");
});

test("resolveTheme falls back to OS preference when stored is missing or invalid", () => {
  assert.equal(resolveTheme(null, true), "dark");
  assert.equal(resolveTheme(null, false), "light");
  assert.equal(resolveTheme(undefined, true), "dark");
  assert.equal(resolveTheme("invalid", true), "dark");
  assert.equal(resolveTheme("invalid", false), "light");
});

test("sourceMediaForTheme maps dark to all and light to not all", () => {
  assert.equal(sourceMediaForTheme("dark"), "all");
  assert.equal(sourceMediaForTheme("light"), "not all");
});

test("themeColorFor returns neutral black or white", () => {
  assert.equal(themeColorFor("dark"), "#000000");
  assert.equal(themeColorFor("light"), "#ffffff");
});
