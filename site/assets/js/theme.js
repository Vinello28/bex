// Light/Dark theme switcher with localStorage persistence and zero-FOUC support.
// Without JS, CSS prefers-color-scheme and <picture> media queries work natively.

export const THEME_STORAGE_KEY = "bex-site-theme";

export function normalizeTheme(value) {
  return value === "light" || value === "dark" ? value : null;
}

export function resolveTheme(stored, prefersDark) {
  const valid = normalizeTheme(stored);
  if (valid) return valid;
  return prefersDark ? "dark" : "light";
}

export function sourceMediaForTheme(theme) {
  return theme === "dark" ? "all" : "not all";
}

export function themeColorFor(theme) {
  return theme === "dark" ? "#000000" : "#ffffff";
}

// ---- Browser only ----------------------------------------------------------

function readStoredTheme() {
  try {
    return normalizeTheme(localStorage.getItem(THEME_STORAGE_KEY));
  } catch {
    return null;
  }
}

function writeStoredTheme(theme) {
  try {
    localStorage.setItem(THEME_STORAGE_KEY, theme);
  } catch {}
}

function applyExplicitTheme(theme) {
  document.documentElement.dataset.theme = theme;
  const media = sourceMediaForTheme(theme);
  for (const source of document.querySelectorAll('source[data-theme-source="dark"]')) {
    source.media = media;
  }
  const color = themeColorFor(theme);
  for (const meta of document.querySelectorAll('meta[name="theme-color"]')) {
    meta.content = color;
  }
}

function syncButtons(buttons, activeTheme) {
  for (const button of buttons) {
    button.setAttribute("aria-pressed", String(button.dataset.themeSet === activeTheme));
  }
}

export function initTheme() {
  if (typeof document === "undefined") return;

  const mql =
    typeof window !== "undefined" && typeof window.matchMedia === "function"
      ? window.matchMedia("(prefers-color-scheme: dark)")
      : null;

  let stored = readStoredTheme();
  const active = resolveTheme(stored, Boolean(mql?.matches));

  if (stored) {
    applyExplicitTheme(stored);
  }

  const buttons = Array.from(document.querySelectorAll("[data-theme-set]"));
  syncButtons(buttons, active);

  const bar = document.querySelector(".theme-bar");
  if (bar) bar.hidden = false;

  for (const button of buttons) {
    button.addEventListener("click", () => {
      const next = normalizeTheme(button.dataset.themeSet);
      if (!next) return;
      stored = next;
      writeStoredTheme(next);
      applyExplicitTheme(next);
      syncButtons(buttons, next);
    });
  }

  if (mql && typeof mql.addEventListener === "function") {
    mql.addEventListener("change", (event) => {
      if (stored || readStoredTheme()) return;
      syncButtons(buttons, resolveTheme(null, event.matches));
    });
  }
}

if (typeof document !== "undefined") {
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", () => initTheme());
  } else {
    initTheme();
  }
}
