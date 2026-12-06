# Bex LaTeX Studio — Implementation Checklist

## Step 1: Project Foundation & Dependencies
- [x] Initialize `tasks/todo.md`
- [x] Scaffold Svelte 5 + TypeScript + Vite config (`package.json`, `vite.config.ts`, `tsconfig.json`, `svelte.config.js`, `index.html`, `src/main.ts`)
- [x] Scaffold Tauri v2 configuration (`src-tauri/Cargo.toml`, `src-tauri/build.rs`, `src-tauri/tauri.conf.json`, `src-tauri/capabilities/default.json`, app icons)
- [x] Install npm dependencies and verify package compatibility

## Step 2: Parallel Implementation via Subagents
- [x] **Subagent A (Rust Backend)**:
  - [x] Workspace management & file CRUD commands (`src-tauri/src/workspace.rs`)
  - [x] Multi-engine LaTeX compiler (`tectonic` Rust engine primary + `pdflatex`/`xelatex`/`lualatex` fallback) & log parser (`src-tauri/src/compiler.rs`)
  - [x] Tauri v2 command registration & app entry (`src-tauri/src/lib.rs`, `src-tauri/src/main.rs`)
  - [x] Rust unit tests for workspace tree, log parsing, and Tectonic compilation
- [x] **Subagent B (Editor & PDF Preview)**:
  - [x] Shared IPC TypeScript interfaces (`src/lib/types.ts`) and Tauri API bridge (`src/lib/api.ts`)
  - [x] CodeMirror 6 LaTeX editor with `Mod-s` save-and-compile, formatting toolbar, autocomplete, error decorations (`src/lib/components/EditorPane.svelte`)
  - [x] PDF.js multi-page HiDPI canvas viewer with zoom, scroll preservation, and clickable diagnostics drawer (`src/lib/components/PdfPreview.svelte`)
- [x] **Subagent C (Overleaf Layout, Menu, Sidebar & Theme)**:
  - [x] Modern CSS design tokens, `color-scheme: light dark`, `dialog` backdrop/overscroll rules (`src/app.css`)
  - [x] Top menu bar with project actions, compiler selector, auto-compile on save toggle, theme switch (`src/lib/components/TopBar.svelte`)
  - [x] Collapsible file & folder tree sidebar (`src/lib/components/Sidebar.svelte`)
  - [x] Native `<dialog>` modal component (`src/lib/components/ModalDialog.svelte`)
  - [x] Root 3-pane Overleaf layout & state wiring (`src/App.svelte`)

## Step 3: Integration & Verification
- [x] Verify IPC types and command signatures match end-to-end
- [x] Guard `Cmd/Ctrl+S` keydown propagation to prevent duplicate save/compile triggers
- [x] Run TypeScript/Svelte checks (`npm run check`) and Vite production build (`npm run build`)
- [x] Run `cargo check --all-targets` and `cargo test -- --nocapture` in `src-tauri`
- [x] Verify live save-triggers-compile flow with Tectonic
- [x] Document review and results in `tasks/todo.md`

---

## Review & Verification Summary

- **LaTeX Compilation Architecture (`src-tauri/src/compiler.rs`, `src-tauri/Cargo.toml`, `src-tauri/.cargo/config.toml`)**:
  - Embeds **`tectonic` (`0.17`)** directly in-process inside the Rust backend via `ProcessingSessionBuilder` on `tokio::task::spawn_blocking` serialized with `EMBEDDED_TECTONIC_LOCK` and backed by `BufferStatusBackend` (`StatusBackend`).
  - Automatically configures Homebrew `icu4c` pkg-config search paths in `src-tauri/.cargo/config.toml` and retains optional fallback support for external `pdflatex`, `xelatex`, and `lualatex` binaries.
  - Compiles into an isolated `.bex-build` folder inside the workspace, base64-encodes the generated PDF for fast IPC transfer, and parses TeX/Tectonic logs into structured `LatexDiagnostic` items.
- **Beck's-Inspired Beer Bottle Branding (`src-tauri/icons/*`, `public/bex-bottle.svg`, `index.html`, `src/lib/components/TopBar.svelte`)**:
  - Generated cross-platform desktop icons (`32x32.png`, `128x128.png`, `128x128@2x.png`, `icon.icns`, `icon.ico`, etc.) plus SVG favicon and TopBar inline logo depicting an emerald beer bottle with silver foil neck, red collar, and red-bordered white oval crest label.
- **Verified Checks (after final edits)**:
  - `npm run check`: `svelte-check` reported **0 errors and 0 warnings**, `tsc --noEmit` exited `0`.
  - `npm run build`: `vite build` succeeded (`dist/index.html`, `dist/bex-bottle.svg`, `dist/assets/index-BNHaxTCn.css`, `dist/assets/index-BtgclU2M.js`, `dist/assets/pdf.worker.min-iDqQPrd3.mjs`).
  - `cd src-tauri && cargo check --all-targets`: succeeded with 0 errors.
  - `cd src-tauri && cargo test -- --nocapture`: **8 passed, 0 failed** (including embedded Tectonic compilation of the seeded multi-file project, `BufferStatusBackend` log capture, and line-3 diagnostic reporting).

---

## Step 4: GitHub Releases & Tauri v2 Auto-Updater
- [x] Generate Ed25519 signing keypair (`~/.tauri/bex-latex-studio.key` + `.pub`) for Tauri v2 updater signatures
- [x] Install `@tauri-apps/plugin-updater` and `@tauri-apps/plugin-process` npm packages
- [x] **Subagent 1 (Backend Updater, Tauri Config & GitHub Actions Release Pipeline)**:
  - [x] Add `tauri-plugin-process` and desktop `tauri-plugin-updater` + `[package.metadata.vcpkg]` in `src-tauri/Cargo.toml`
  - [x] Register updater & process plugins in `src-tauri/src/lib.rs`
  - [x] Enable `createUpdaterArtifacts: true` and configure `plugins.updater` in `src-tauri/tauri.conf.json`
  - [x] Add `updater:default` and `process:default` permissions in `src-tauri/capabilities/default.json`
  - [x] Create cross-platform GitHub Release workflow (`.github/workflows/release.yml`) for macOS, Linux, and Windows
  - [x] Document GitHub Releases & auto-update setup in `README.md`
- [x] **Subagent 2 (Frontend Updater API, UpdateModal & TopBar Integration)**:
  - [x] Extend `src/lib/types.ts` with `AppUpdateInfo` and `UpdateProgress`
  - [x] Implement updater helpers (`checkForAppUpdate`, `downloadAndInstallAppUpdate`, `relaunchApp`) in `src/lib/api.ts`
  - [x] Create `src/lib/components/UpdateModal.svelte` native `<dialog>` updater modal
  - [x] Add "Check for Updates..." and update availability badge in `src/lib/components/TopBar.svelte`
  - [x] Wire startup background check, manual update check, and `UpdateModal` in `src/App.svelte`
- [x] Verify `npm run check`, `npm run build`, `cargo check --all-targets`, and `cargo test -- --nocapture` and document results

### GitHub Releases & Updater Verification Summary
- **Updater Plugins & Config (`src-tauri/Cargo.toml`, `src-tauri/src/lib.rs`, `src-tauri/tauri.conf.json`, `src-tauri/capabilities/default.json`)**:
  - Integrated `tauri-plugin-updater` (`2.14.1`) and `tauri-plugin-process` (`2.4.0`) with `@tauri-apps/plugin-updater` (`^2.14.1`) and `@tauri-apps/plugin-process` (`^2.4.0`).
  - Enabled `bundle.createUpdaterArtifacts: true` and `plugins.updater` with Ed25519 minisign `pubkey` (`~/.tauri/bex-latex-studio.key.pub`), GitHub Releases endpoint (`https://github.com/Vinello28/bex/releases/latest/download/latest.json`), and `"windows": { "installMode": "passive" }`.
- **Cross-Platform CI & Docs (`.github/workflows/release.yml`, `README.md`)**:
  - Added automated GitHub Release workflow for `macos-latest` (`--target aarch64-apple-darwin`), `ubuntu-22.04`, and `windows-latest` (`vcpkg` triplet `x64-windows-static-md`) using `tauri-apps/tauri-action@v0` to produce installers, `.sig` files, and `latest.json`.
- **Verified Commands**:
  - `npm run check`: `svelte-check` **0 errors and 0 warnings**, `tsc --noEmit` exited `0`.
  - `npm run build`: `vite build` succeeded (`dist/index.html`, `dist/assets/index-CD_X4XxE.js`, `dist/assets/index-De5mRQRQ.css`, `dist/assets/pdf.worker.min-iDqQPrd3.mjs`).
  - `cargo check --all-targets` & `cargo test -- --nocapture`: exited `0`, **8 passed; 0 failed** in `bex_latex_studio_lib`.

---

## Step 5: Rebranding (Homebrew-Style Beer Icon with Big Eyes), True Black/Neutral Theme & `Vinello28/bex` Repository
- [x] Record UI palette & icon design feedback in `tasks/lessons.md`
- [x] Configure `Vinello28/bex` repository metadata & updater endpoint (`src-tauri/tauri.conf.json`, `package.json`, `src-tauri/Cargo.toml`, `README.md`)
- [x] **Subagent 1 (Mascot & Brand Icon Designer)**:
  - [x] Redesign `public/bex-bottle.svg` as a large, chubby, Homebrew-inspired golden-amber beer mug/bottle with creamy overflowing foam and big expressive cartoon eyes ("occhioni") — zero green
  - [x] Update inline header SVG and bump `.brand-icon` to `28x28` in `src/lib/components/TopBar.svelte`
  - [x] Regenerate all cross-platform Tauri icons (`src-tauri/icons/*`) via `npx tauri icon public/bex-bottle.svg`
- [x] **Subagent 2 (True Black / Neutral Theme Engineer)**:
  - [x] Replace dark/light palettes in `src/app.css` with true black/pure neutral grayscale surfaces and warm amber accents (zero bluish slate)
  - [x] Purge hardcoded slate/blue fallbacks and update syntax/editor chrome in `src/lib/components/EditorPane.svelte` and `src/lib/components/PdfPreview.svelte`
  - [x] Audit remaining components (`Sidebar.svelte`, `ModalDialog.svelte`, `UpdateModal.svelte`, `TopBar.svelte`) for neutral contrast & `in oklab` color mixing
- [x] Run `npm run check`, `npm run build`, `cargo check --all-targets`, `cargo test -- --nocapture`, and palette verification checks

### Step 5 Verification Summary
- **Repository Configuration**: Replaced placeholder owner with **`Vinello28/bex`** across `src-tauri/tauri.conf.json` (`endpoints`), `package.json` (`repository`), `src-tauri/Cargo.toml` (`repository`), and `README.md`; verified zero remaining `gabrielevianello` occurrences outside `node_modules`/`target`/`dist`.
- **Homebrew-Style Beer Mascot Icon**: Replaced green bottle SVG with a large golden-amber frothy beer bottle with creamy foam and big expressive cartoon eyes ("occhioni") in `public/bex-bottle.svg` and `src/lib/components/TopBar.svelte` (`28x28`), and regenerated `src-tauri/icons/*` via `npx tauri icon public/bex-bottle.svg`.
- **True Black Dark Mode & Neutral Light Mode**: Updated `src/app.css` (`#000000`/`#0a0a0a`/`#121212` dark, `#ffffff`/`#fafafa`/`#ececec` light, warm amber accents `#f59e0b`/`#b45309`) along with `EditorPane.svelte`, `PdfPreview.svelte`, `Sidebar.svelte`, `ModalDialog.svelte`, `UpdateModal.svelte`, and `TopBar.svelte`.
- **Verified Checks (after final code edits)**:
  - Stale `gabrielevianello` and Slate/bluish hex + `color-mix(in srgb` audits returned **0 matches**.
  - `npm run check`: **0 errors and 0 warnings**.
  - `npm run build`: `vite build` succeeded (`dist/index.html`, `dist/assets/index-CbEUi1fZ.css`, `dist/assets/index-CbTYhP9R.js`, `dist/assets/pdf.worker.min-iDqQPrd3.mjs`).
  - `cargo check --all-targets` & `cargo test -- --nocapture`: exited `0`, **8 passed; 0 failed** in `bex_latex_studio_lib`.

---

## Step 6: Declutter Interface & Unified Settings Dialog
- [x] Move `ThemeMode` into `src/lib/types.ts`
- [x] Create `src/lib/components/SettingsDialog.svelte` unifying compilation settings, theme selector, software updates, and app info
- [x] Declutter `src/lib/components/TopBar.svelte` and add a gear Settings button (with subtle update indicator dot)
- [x] Wire `SettingsDialog.svelte`, preference persistence (`localStorage`), and `Cmd/Ctrl+,` shortcut in `src/App.svelte`
- [x] Remove obsolete `src/lib/components/UpdateModal.svelte`
- [x] Verify palette/code audits, `npm run check`, and `npm run build`, and document results

### Step 6 Verification Summary
- **Unified Settings Dialog (`src/lib/components/SettingsDialog.svelte`, `src/lib/types.ts`)**:
  - Consolidated Main `.tex` file selector, LaTeX compiler engine selector (with detected engine status pills), `Auto-compile on Save` toggle, 3-state theme selector (`System` with live OS state, `Light`, `Dark`), the full GitHub Releases auto-updater flow (`idle`, `checking`, `available`, `downloading`, `ready-to-restart`, `up-to-date`, `error`), and app metadata (`About Bex`) into a single native `<dialog>` modal.
- **Decluttered Header (`src/lib/components/TopBar.svelte`, `src/App.svelte`)**:
  - Removed inline entry file, compiler engine, auto-compile, theme cycle, and update pill controls from the top bar and removed `Check for Updates...` from the `File` menu, replacing them with a single gear Settings button (`Cmd/Ctrl+,`) displaying a subtle update dot when an update is available.
  - Added `localStorage` persistence for `selectedEngine` (`bex-compiler-engine`) and `autoCompileOnSave` (`bex-auto-compile`) alongside `bex-theme`, and deleted `src/lib/components/UpdateModal.svelte`.
- **Verified Checks (after final code edits)**:
  - Grep audit across `src/` for `UpdateModal`, Slate hex colors (`#0f141c`, `#161c26`, `#0f172a`, `#1e293b`, `#f1f5f9`), and `color-mix(in srgb`: **0 matches**.
  - `npm run check`: `svelte-check` reported **0 errors and 0 warnings**, `tsc --noEmit` exited `0`.
  - `npm run build`: `vite build` succeeded (`dist/index.html`, `dist/assets/index-rRhYJIyW.css`, `dist/assets/index-BF6c1hoz.js`, `dist/assets/pdf.worker.min-iDqQPrd3.mjs`).

---

## Step 7: JetBrains Islands Home Screen, Theme & MCP AI Agent
- [x] **Phase 0 (Coordinator Setup & Shared Contracts)**:
  - [x] Initialize `/swarm` with lightweight workers and write `plan.json`
  - [x] Add shared Home, Recent Projects/Files, AI & MCP types in `src/lib/types.ts`
  - [x] Add `reqwest` (`rustls-tls`, `json`) to `src-tauri/Cargo.toml`
  - [x] Add synchronous inline theme FOUC-prevention script in `index.html`
- [x] **Worker 1 (`rust-mcp-ai`)**:
  - [x] Expose `pub(crate) fn write_utf8_atomic` and add `create_new_project` in `src-tauri/src/workspace.rs`
  - [x] Implement MCP JSON-RPC 2.0 server (`src-tauri/src/mcp.rs`) with 8 LaTeX workspace tools, path traversal guards, and unit tests
  - [x] Implement multi-provider AI agent (`src-tauri/src/ai_agent.rs`) supporting Google AI Studio (`.env` fallback), Ollama, LM Studio, and vLLM + unit tests
  - [x] Register new modules & commands in `src-tauri/src/lib.rs` and verify `cargo check` / `cargo test`
- [x] **Worker 2 (`theme-islands`)**:
  - [x] Refresh `src/app.css` with neutral JetBrains Islands Dark & Light palettes and island geometry tokens
  - [x] Style `TopBar.svelte`, `Sidebar.svelte`, `EditorPane.svelte`, `PdfPreview.svelte`, and `ModalDialog.svelte` as floating islands
- [x] **Worker 3 (`home-screen`)**:
  - [x] Create `src/lib/recent.ts` for recent projects/files persistence and formatting helpers
  - [x] Create `src/lib/components/HomeView.svelte` JetBrains-style Welcome screen
- [x] **Worker 4 (`ai-sidebar-settings`)**:
  - [x] Create `src/lib/components/AiSidebar.svelte` collapsible AI assistant sidebar with MCP tool traces and file attachments
  - [x] Add AI Agent & MCP configuration + section navigation to `src/lib/components/SettingsDialog.svelte`
- [x] **Phase 2 & 3 (Coordinator Integration & Verification)**:
  - [x] Add new IPC wrappers & browser mocks in `src/lib/api.ts`
  - [x] Wire Home startup, recent items, Islands layout, AI Sidebar, and MCP sync in `src/App.svelte`
  - [x] Terminate finished swarm workers and run `npm run check`, `npm run build`, `cargo check --all-targets`, `cargo test`, and security/palette audits

### Step 7 Verification Summary
- **JetBrains Islands Theme & Home Screen (`src/app.css`, `src/lib/recent.ts`, `src/lib/components/HomeView.svelte`, `src/App.svelte`, `index.html`)**:
  - App starts on `HomeView.svelte` showing Recent Projects, Recent Files, search filter, New Project / Open Directory / Sample Project actions, Customize tab, Software Updates status, and Settings (`Cmd/Ctrl+,`).
  - Updated theme tokens to neutral JetBrains Islands Dark (`#101011` canvas, `#1a1a1c` islands) and Islands Light (`#e6e6e7` canvas, `#ffffff` islands) with `--radius-island: 10px` and `--island-gap: 7px`.
- **MCP JSON-RPC 2.0 Server & Multi-Provider AI Sidebar (`src-tauri/src/mcp.rs`, `src-tauri/src/ai_agent.rs`, `src/lib/components/AiSidebar.svelte`, `src/lib/components/SettingsDialog.svelte`)**:
  - Implemented 8 workspace-scoped MCP tools (`get_editor_context`, `list_project_files`, `read_file`, `write_file`, `insert_text`, `replace_in_file`, `create_file`, `compile_project`) with strict canonical path-traversal guards and live CodeMirror/PDF sync.
  - Added multi-provider AI support (Google AI Studio with `GOOGLE_AI_STUDIO` `.env` fallback when user key is empty, Ollama, LM Studio, and vLLM/OpenAI-compatible endpoints) configurable in Settings.
- **Verified Checks (after final code edits)**:
  - `npm run check`: `svelte-check` **0 errors and 0 warnings**, `tsc --noEmit` exited `0`.
  - `npm run build`: `vite build` succeeded (`dist/index.html`, `dist/assets/index-DqKb8LzT.css`, `dist/assets/index-jVVgmv1r.js`, `dist/assets/pdf.worker.min-iDqQPrd3.mjs`).
  - `cd src-tauri && cargo check --all-targets && cargo test -- --nocapture`: **16 passed; 0 failed**.
  - Secret leak & palette audits: `SECRET_AUDIT_CLEAN` (zero `.env` key occurrences in `src/`, `src-tauri/src/`, `dist/`) and zero bluish Slate hexes / `color-mix(in srgb`.

---

## Step 8: Tag-Driven Release Versioning & Signing Key Verification
- [x] Configure `TAURI_SIGNING_PRIVATE_KEY` GitHub Actions repository secret from `~/.tauri/bex-latex-studio.key`
- [x] Add fail-fast signing key validation and `v*` tag SemVer derivation to `.github/workflows/release.yml` (with `fetch-depth: 0` checkout)
- [x] Sync `RELEASE_VERSION` into `package.json`, `src-tauri/tauri.conf.json`, and `src-tauri/Cargo.toml` right before `tauri-apps/tauri-action@v0` (preserving `npm`, Rust, and `vcpkg` caches)
- [x] Replace hardcoded `"0.1.0"` strings with `env!("CARGO_PKG_VERSION")` (`src-tauri/src/mcp.rs`) and `__APP_VERSION__` (`vite.config.ts`, `src/vite-env.d.ts`, `src/lib/api.ts`, `src/App.svelte`)
- [x] Update `README.md` with CLI secret setup and tag-only release process
- [x] Run YAML validation, version-sync dry run, `npm run check`, `npm run build`, `cargo check --all-targets`, and `cargo test -- --nocapture`

### Step 8 Verification Summary
- **GitHub Secret**: Set `TAURI_SIGNING_PRIVATE_KEY` on `Vinello28/bex` from `~/.tauri/bex-latex-studio.key` via `gh secret set` and verified presence with `gh secret list -a actions`.
- **Pipeline & Version Sync (`.github/workflows/release.yml`)**: Added upfront signing-key presence/header validation and `v*` SemVer tag resolution (`RELEASE_TAG`, `RELEASE_VERSION`), injected `RELEASE_VERSION` into `package.json`, `src-tauri/tauri.conf.json`, and `src-tauri/Cargo.toml` immediately before `tauri-apps/tauri-action@v0`, and configured automatic prerelease detection for SemVer pre-release tags.
- **Verified Checks**:
  - `ruby -ryaml -e 'YAML.load_file(".github/workflows/release.yml")'`: `YAML_OK`.
  - Temporary dry-run sync of `0.2.0`: updated `package.json`, `src-tauri/tauri.conf.json`, and only `[package] version` in `src-tauri/Cargo.toml`.
  - `npm run check`: `svelte-check` **0 errors and 0 warnings**, `tsc --noEmit` exited `0`.
  - `npm run build`: `vite build` succeeded (`dist/index.html`, `dist/assets/index-DqKb8LzT.css`, `dist/assets/index-5c0Tux5l.js`, `dist/assets/pdf.worker.min-iDqQPrd3.mjs`).
  - `cd src-tauri && cargo check --all-targets && cargo test -- --nocapture`: exited `0`, **16 passed; 0 failed** in `bex_latex_studio_lib`.

---

## Step 9: Bidirectional SyncTeX, Compilation Optimizations & Cache Management (`/swarm`)
- [x] **Setup & Swarm Plan**:
  - [x] Initialize `/swarm` (`rust-backend`, `pdf-synctex-ui`, `settings-app-ui`) and write Swarm Overview `plan.json`
- [x] **Worker 1 (`rust-backend`)**:
  - [x] Enable `[profile.dev.package."*"] opt-level = 3` and add `flate2` + `tectonic_bridge_core` in `src-tauri/Cargo.toml`
  - [x] Implement `.synctex.gz`/`.synctex` parser + forward/inverse search (`synctex_forward`, `synctex_inverse`) in `src-tauri/src/synctex.rs` with unit + live Tectonic integration tests
  - [x] Implement incremental intermediate caching in `.bex-build` for Tectonic (`keep_intermediates(true)` + `extra_search_paths`, `shell_escape_disabled()`), `.xdv` cleanup, `-synctex=1` for CLI engines, `synctexAvailable`, `get_compile_cache_info`, and `clear_compile_cache` in `src-tauri/src/compiler.rs`
  - [x] Register commands in `src-tauri/src/lib.rs` and pass `cargo test`
- [x] **Worker 2 (`pdf-synctex-ui`)**:
  - [x] Implement viewport-prioritized lazy PDF rendering (`IntersectionObserver`, off-screen `content-visibility: auto`, max 2 concurrent renders) in `src/lib/components/PdfPreview.svelte`
  - [x] Implement SyncTeX forward highlight overlays (amber, compositor-only animations with `prefers-reduced-motion`) & inverse search (double-click / `Cmd/Ctrl+Click`) in `src/lib/components/PdfPreview.svelte`
  - [x] Add Sync to PDF button (`Cmd/Ctrl+Shift+J`) and inverse-jump line cue in `src/lib/components/EditorPane.svelte`
- [x] **Worker 3 (`settings-app-ui`)**:
  - [x] Extend `src/lib/types.ts` and `src/lib/api.ts` with SyncTeX and compilation cache IPC contracts + browser preview mocks
  - [x] Add Compilation Cache section (project `.bex-build` & Tectonic cache size/counts + Clear buttons) and SyncTeX shortcut entries in `src/lib/components/SettingsDialog.svelte`
  - [x] Wire bidirectional SyncTeX and cache management state in `src/App.svelte`
- [x] **Integration & Verification (`verifier`)**:
  - [x] Land worker edits into main workspace and run `cargo test`, `npm run check`, `npm run build`, and code/theme/guidance audits
  - [x] Document results in `tasks/todo.md`

### Step 9 Verification Summary
- **Backend (`src-tauri/Cargo.toml`, `src-tauri/src/synctex.rs`, `src-tauri/src/compiler.rs`, `src-tauri/src/lib.rs`)**:
  - Added `[profile.dev.package."*"] opt-level = 3` so embedded Tectonic dependencies compile optimized in `tauri dev`.
  - Enabled incremental Tectonic caching by preserving `.aux`/`.toc`/`.bbl`/`.out` intermediates in `.bex-build` (`keep_intermediates(true)` + `extra_search_paths` with `SecurityStance::MaybeAllowInsecures` and explicit `.shell_escape_disabled()`), removing `.xdv` post-compile, and passing `-synctex=1` to external CLI engines.
  - Added `.synctex.gz`/`.synctex` parser (`synctex_forward`, `synctex_inverse`) with `SYNCTEX_CACHE` + `invalidate_synctex_cache()`, plus `get_compile_cache_info` and `clear_compile_cache` (`project` / `tectonic` / `all`).
- **Frontend (`src/lib/types.ts`, `src/lib/api.ts`, `src/lib/components/PdfPreview.svelte`, `src/lib/components/EditorPane.svelte`, `src/lib/components/SettingsDialog.svelte`, `src/App.svelte`)**:
  - Switched `PdfPreview.svelte` to viewport-prioritized lazy page rendering (`IntersectionObserver`, `MAX_CONCURRENT_RENDERS = 2`, `.offscreen-page` `content-visibility: auto` + `contain-intrinsic-size`), added forward amber SyncTeX highlight overlays and double-click / `Cmd/Ctrl+Click` inverse search.
  - Added `Sync to PDF` button and `Mod-Shift-j` shortcut with amber line flash in `EditorPane.svelte`, and **Compilation Cache** size/file-count display + **Clear** actions in `SettingsDialog.svelte`.
- **Verified Checks (after final edits in main workspace)**:
  - `cd src-tauri && cargo check --all-targets && cargo test -- --nocapture`: exited `0`, **21 passed; 0 failed** in `bex_latex_studio_lib`.
  - `npm run check`: `svelte-check` reported **0 errors and 0 warnings**, `tsc --noEmit` exited `0`.
  - `npm run build`: `vite build` succeeded (`4724 modules transformed`, `dist/index.html`, `dist/assets/pdf.worker.min-iDqQPrd3.mjs`, `dist/assets/index-Cr_Un6wN.css`, `dist/assets/index-BuEWWMLc.js`).
  - Palette, `modern-web-guidance` (`defer-rendering-heavy-content`, `motion`), and security audits: clean.

---

## Step 10: macOS Ad-Hoc Bundle Signing & Standalone Homebrew Dylib Bundling
- [x] Enable ad-hoc bundle signing (`"signingIdentity": "-"`, `"hardenedRuntime": false`) in `src-tauri/tauri.conf.json`
- [x] Add macOS-only `src-tauri/tauri.macos.conf.json` (`beforeBundleCommand` + `bundle.macOS.files` for `Frameworks`)
- [x] Create `scripts/bundle-macos-dylibs.py` to recursively collect Homebrew dylibs, rewrite install names (`@loader_path` / `@executable_path/../Frameworks`), ad-hoc sign, and self-verify
- [x] Update `.github/workflows/release.yml` with macOS bundle/dylib verification and quarantine install note, and document macOS install steps in `README.md`
- [x] Build macOS `.app` and `.dmg` locally and verify `Contents/Frameworks`, `otool -L`, `codesign -vvv --deep --strict`, `DYLD_PRINT_LIBRARIES=1` launch, `.dmg` contents, and script idempotency

### Step 10 Verification Summary
- **Bundle Signing (`src-tauri/tauri.conf.json`)**: Added `bundle.macOS.signingIdentity: "-"` and `bundle.macOS.hardenedRuntime: false` so Tauri generates `Contents/_CodeSignature/CodeResources`, binds `Info.plist` (`Identifier=com.bex.latexstudio`, `Sealed Resources version=2 rules=13 files=8`), and eliminates `OSStatus -67056` (`code has no resources but signature indicates they must be present`).
- **Standalone Homebrew Dylib Bundling (`src-tauri/tauri.macos.conf.json`, `scripts/bundle-macos-dylibs.py`)**: Configured `beforeBundleCommand` and `bundle.macOS.files` (`Frameworks: target/macos-frameworks`) to recursively resolve, copy, rewrite (`@executable_path/../Frameworks/...` and `@loader_path/...`), and ad-hoc sign all 7 direct and transitive Homebrew dependencies (`libbrotlicommon.1.dylib`, `libbrotlidec.1.dylib`, `libfreetype.6.dylib`, `libgraphite2.3.dylib`, `libicudata.79.dylib`, `libicuuc.79.dylib`, `libpng16.16.dylib`).
- **CI & Docs (`.github/workflows/release.yml`, `README.md`)**: Added post-build macOS bundle verification (`Contents/Frameworks/*.dylib`, zero `/opt/homebrew` or `/usr/local` links via `otool -L`, and `codesign -vvv --deep --strict`) plus release/README instructions for clearing `com.apple.quarantine` on downloaded ad-hoc builds.
- **Verified Checks**:
  - `npx tauri build --bundles app,dmg --config '{"bundle":{"createUpdaterArtifacts":false}}'`: exited `0`, produced `Bex LaTeX Studio.app` (`65.10 MiB`) and `Bex LaTeX Studio_0.1.0_aarch64.dmg` (`24.42 MiB`).
  - `otool -L` on `Contents/MacOS/bex-latex-studio` and all 7 `Contents/Frameworks/*.dylib`: zero `/opt/homebrew` or `/usr/local` references.
  - `codesign -vvv --deep --strict`: passed (`valid on disk`, `satisfies its Designated Requirement`) on both the built `.app` and the `.app` mounted from the `.dmg` (`hdiutil verify` CRC32 valid).
  - `DYLD_PRINT_LIBRARIES=1` launch test: app stayed alive cleanly for 3s, loaded all 7 `.dylib`s from `Bex LaTeX Studio.app/Contents/Frameworks/`, and loaded zero `/opt/homebrew` or `/usr/local` libraries.
  - Idempotency test: running `python3 scripts/bundle-macos-dylibs.py` a second time against the patched binary exited `0` with all 7 dylibs preserved.
  - Config validation: `YAML_OK` (`.github/workflows/release.yml`), `JSON_OK` (`src-tauri/tauri.conf.json`, `src-tauri/tauri.macos.conf.json`), `PY_OK` (`scripts/bundle-macos-dylibs.py`).

---

## Step 11: Resizable UI (`Cmd/Ctrl +/-/0`) & LaTeX Comment Shortcut (`Cmd/Ctrl+ù`) (`/swarm`)
- [x] **Stage 1 (`ui-zoom` & `latex-comment` in parallel)**:
  - [x] `ui-zoom`: Add `core:webview:allow-set-webview-zoom` capability (`src-tauri/capabilities/default.json`), zoom helpers & keyboard-layout-safe shortcut matcher (`src/lib/uiZoom.ts`), `setWebviewZoom` + comment-stripping browser preview (`src/lib/api.ts`), and browser-only startup zoom restore (`index.html`)
  - [x] `latex-comment`: Add LaTeX comment helpers (`src/lib/latexComment.ts`), `Cmd/Ctrl+ù` / `Cmd/Ctrl+/` CodeMirror + toolbar integration (`src/lib/components/EditorPane.svelte`), and Tectonic comment-exclusion integration test (`src-tauri/src/compiler.rs`)
- [x] **Stage 2 (`app-settings-ui`)**:
  - [x] Wire global `Cmd/Ctrl +` / `-` / `0` UI scaling, transient zoom HUD, live region, and high-zoom layout guards (`src/App.svelte`)
  - [x] Add Interface Scale controls and updated keyboard shortcuts section (`src/lib/components/SettingsDialog.svelte`)
- [x] **Stage 3 (`verifier`)**:
  - [x] Merge all worker branches cleanly and verify `npm run check`, `npm run build`, `cargo check --all-targets && cargo test -- --nocapture`, Node shortcut/CodeMirror behavioral tests, and palette/no-double-zoom audits

### Step 11 Verification Summary
- **Resizable UI (`src-tauri/capabilities/default.json`, `src/lib/uiZoom.ts`, `src/lib/api.ts`, `index.html`, `src/App.svelte`, `src/lib/components/SettingsDialog.svelte`)**:
  - Enabled `"core:webview:allow-set-webview-zoom"` in `src-tauri/capabilities/default.json` and wired `getCurrentWebview().setZoom(scaleFactor)` in `setWebviewZoom` (`src/lib/api.ts`) for native whole-UI zoom in Tauri (`[0.7, 1.8]`, step `0.1`, persisted under `"bex-ui-zoom"`), with a browser-preview-only `document.documentElement.style.zoom` fallback guarded by `!isTauriRuntime()` / `!("__TAURI_INTERNALS__" in window)` so Tauri never double-zooms.
  - Added layout-safe shortcut detection in `src/lib/uiZoom.ts` (`matchUiZoomShortcut`) supporting Italian (`+`/`-`), US (`=`/`+`/`-`), Numpad (`NumpadAdd`/`NumpadSubtract`/`Numpad0`), and `Cmd/Ctrl+0`, while safely ignoring AltGr (`ctrlKey && altKey`), IME composition, and false Italian `Minus`/`Equal`/`Shift+0` keys.
  - Added global zoom shortcut handling, a transient `.zoom-hud` pill with `prefers-reduced-motion: reduce`, a 350ms-debounced `sr-only` polite live region, and responsive sidebar `max-inline-size` guards (`min(420px, 38vw)` / `min(560px, 45vw)`) in `src/App.svelte`, plus **Appearance → Interface Scale** controls (`Minus`/`Plus`/`RotateCcw`) and **About Bex → Shortcuts** entries in `src/lib/components/SettingsDialog.svelte`.
- **LaTeX Comment Toggle (`src/lib/latexComment.ts`, `src/lib/components/EditorPane.svelte`, `src/lib/api.ts`, `src-tauri/src/compiler.rs`)**:
  - Added `isCommentToggleShortcut`, `toggleLatexComment`, and `stripLatexComments` in `src/lib/latexComment.ts`, matching `Cmd/Ctrl+ù` (including `Ù` and NFD `u\u0300`, excluding `Shift+ù` and AltGr) and `Cmd/Ctrl+/` (including Italian `Shift+7`).
  - Integrated a single `Prec.highest(EditorView.domEventHandlers({ keydown }))` handler plus `handlePaneKeydown` fallback and a `Percent` toolbar button in `src/lib/components/EditorPane.svelte` using CodeMirror's `toggleLineComment` (`commentTokens: { line: "%" }`) so `% `-commented lines and selections are excluded from LaTeX compilation (and stripped in browser preview PDFs via `buildPreviewPdfBase64`).
  - Added `tectonic_excludes_percent_commented_lines` integration test in `src-tauri/src/compiler.rs` verifying Tectonic succeeds when invalid macros are `%`-commented and fails when uncommented.
- **Verified Checks (on merged `main` commit `560a97e2`)**:
  - `npm run check`: `svelte-check found 0 errors and 0 warnings`, `tsc --noEmit` exited `0`.
  - `npm run build`: `vite build` succeeded (`4730 modules transformed`, `dist/index.html`, `dist/assets/index-BKxwjx9C.css`, `dist/assets/index-f5b8gexr.js`, `dist/assets/pdf.worker.min-iDqQPrd3.mjs`).
  - `cd src-tauri && cargo check --all-targets && cargo test -- --nocapture`: exited `0`, **22 passed; 0 failed** in `bex_latex_studio_lib` (including `compiler::tests::tectonic_excludes_percent_commented_lines`).
  - Node `v26.13.1` behavioral test (`uiZoom.ts` + `latexComment.ts` + CodeMirror `EditorState`): `ALL_PASSED:14` + `EXACT_WALK_AND_ESCAPES_OK`.
  - Palette/CSS & no-double-zoom audits: clean (`NO_PALETTE_MATCHES`).







---

## Step 12: GitHub Pages Site ("Paper LaTeX" style) — subagent-driven
Spec: `docs/superpowers/specs/2026-11-28-github-pages-site-design.md` · Plan: `docs/superpowers/plans/2026-11-28-github-pages-site.md`
- [x] **Task 1 (screenshots)**: real app v0.3.9 via WebView2 CDP (`WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS=--remote-debugging-port=…`) — editor, errors, AI (LM Studio `openai/gpt-oss-20b`, real `insert_text` tool call), home × light/dark × 1x/2x + `og-image.png`; user localStorage backed up/restored (hash-verified ×2), demo data deleted
- [x] **Task 2 (fonts)**: Latin Modern 2.004 subset → 6 WOFF2 (127 KB total) + GUST license + provenance README (`site/assets/fonts/`)
- [x] **Task 3 (download.js)**: pure asset/OS/model functions + DOM applier, `node --test "tests/site/*.test.mjs"` (15/15)
- [x] **Task 4 (deploy)**: `.github/workflows/pages.yml` (Actions → Pages, `site/`) + README link
- [x] **Task 5 (page)**: `site/index.html` + `site/assets/css/style.css`
- [x] **Task 6 (integration)**: final captions, `/bex/`-style sub-path test, 320–1920px light/dark, API-failure fallback (JS on and off), blue audit, final whole-branch review + fix wave

### Step 12 Verification Summary
- **Page (`site/`)**: LaTeX-article look (Latin Modern, `\maketitle` block, Abstract, numbered sections via CSS counters, booktabs tables, "Figure n:" captions, bibliography-style References); light `#ffffff/#111111` + accent `#7a3e0c`, dark `#000000/#e8e8e8` + accent `#e0a040`; zero blue hues (grep clean); all URLs relative; real small caps from the LM Roman Caps family; ⌘/⇧ via kbd font fallback.
- **Downloads (`site/assets/js/download.js`)**: GitHub latest-release API → per-OS primary button (macOS "Apple Silicon only", Windows `-setup.exe`, Linux AppImage; iPad/Android/iOS → "See all downloads") + 6-row table with sizes; 5 s timeout, 10-min `sessionStorage` cache; every link falls back to `releases/latest` (verified with the API blocked and with JS off).
- **Copy facts**: every claim checked against `src/` and the live v0.3.9 release (shortcuts, update flow with separate restart, AI providers, compiler detection, last-good-PDF on failure, Edge/SmartScreen + macOS quarantine steps).
- **Verified checks**:
  - `node --test "tests/site/*.test.mjs"`: **15 passed, 0 failed**.
  - Chrome via local server on a sub-path: no page-level horizontal overflow at 320/375/414/768/1024/1280/1920 px; all 5 font faces + all figures load; 0 broken anchors; console clean; light and dark themes and 375px mobile inspected visually.
  - Reviews: per-task reviews (T2, T3, T4 approved; T5 one fix round) + final whole-branch review (opus) → one fix wave (Edge download warning, Intel-Mac notice, `w`-descriptor `srcset`, copy-button a11y, footnote/accessible-name fixes, font provenance) + scoped re-review.
- **Deploy (manual, one-time)**: repo Settings → Pages → Source: **GitHub Actions**, then merge/push to `main` (or run the workflow via `workflow_dispatch`).
- **App issues found while capturing (not fixed, outside scope)**: diagnostics parser misattributes errors inside `\input{x}` without `.tex` (the app's own templates use that form); one typo yields 4 issues (duplicate + 2 generic engine lines); with the AI pane open at 1440px the editor/PDF toolbars overflow and the AI pane can be dragged below its min width; the light editor theme colours LaTeX commands blue.

---

## Step 13: Linux `.deb`/`.rpm` Startup Fix & GitHub Pages Light/Dark Switcher (`/swarm`)
- [x] **Diagnose `v0.3.9` `.deb` on Ubuntu 26.04.1 LTS**: identified two independent fatal bugs — missing version-pinned `libicuuc.so.70` (exit 127) and ELF `.dynsym` export of 95 `hb_*` symbols + `error` from Tectonic causing `SIGSEGV` (exit 139) in Pango/GTK3 `hb_face_reference_table`
- [x] **Isolate ELF dynamic symbols (`src-tauri/linux-exports.map`, `src-tauri/build.rs`)**: pass `-Wl,--version-script=linux-exports.map` on Linux builds so only `_IO_stdin_used` is exported (`local: *;`)
- [x] **Bundle ICU runtime & patch `DT_RUNPATH` (`scripts/bundle-linux-libs.py`, `src-tauri/tauri.linux.conf.json`)**: stage `libicuuc.so.*` + `libicudata.so.*` into `/usr/lib/bex-latex-studio`, set `DT_RUNPATH` (`$ORIGIN/../lib/bex-latex-studio` on binary, `$ORIGIN` on bundled `.so`), self-verify `RUNPATH`/no-`RPATH`/zero `hb_*`+`error`, and package in both `.deb` and `.rpm`
- [x] **CI verification (`.github/workflows/release.yml`)**: added `Verify Linux deb and rpm bundles` step checking `.deb` and `.rpm` ICU payload, `RUNPATH`, `ldd` resolution, and `.dynsym` cleanliness
- [x] **GitHub Pages Light/Dark theme switcher (`site/index.html`, `site/assets/css/style.css`, `site/assets/js/theme.js`, `tests/site/theme.test.mjs`)**: added Paper LaTeX Light/Dark toggle with zero-FOUC inline script, `localStorage` persistence, `<picture>` screenshot switching, `<meta name="theme-color">` sync, and no-JS `prefers-color-scheme` fallback

### Step 13 Verification Summary
- **Linux `.deb`/`.rpm` (`linux-fix`)**: built `.deb` and `.rpm` locally on Ubuntu 26.04.1 LTS; verified flat `/usr/lib/bex-latex-studio/libicu{uc,data}.so.78` placement, `DT_RUNPATH` (zero `DT_RPATH`), zero `hb_*` or `error` exports in `.dynsym`, idempotent `bundle-linux-libs.py` re-run, `cargo test` (`22 passed, 0 failed`), and live launch (`timeout 5` stayed running cleanly with exit `124`).
- **GitHub Pages (`site-theme`)**: `node --test "tests/site/*.test.mjs"` (`21 passed, 0 failed`), zero-blue palette audit clean, and headless Chrome CDP under `/bex/` verified initial dark OS match, toggling to Light (`rgb(255, 255, 255)` + all 4 `*-light.webp` figures), reload persistence, toggling back to Dark, and zero horizontal overflow at `320px`/`375px`/`1280px`.
