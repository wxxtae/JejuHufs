# Visual Check — Brand Launch Splash + Staged AI Analysis Loader + Server-First Routing (2027-01-02)

## Scope
- File modified: `src/jejuhufs/web/static/app.html`
- Backend (`demo_server.py`, `translator_router.py`), `tokens.css`, and `tests/` left untouched.

## Implemented Features
1. **Brand Launch Splash (`#appSplash`)**:
   - Centered orange Hareubang logo (`/assets/rafiq-icon.webp`, `76×76`) + `RAFIQ` wordmark + crisp 20px circular SVG spinner.
   - Runs `/api/menu-boards`, `loadExtensions()`, and `/api/metrics` in parallel via `Promise.all` (minimum 550ms gentle hold on first visit per session, 0ms on reload or `prefers-reduced-motion: reduce`, 3500ms hard safety timeout).
2. **Staged AI Analysis Loading Sheet (`#aiLoadingOverlay`)**:
   - Frosted backdrop + centered card with Hareubang icon, circular SVG ring spinner (`role="progressbar"`), localized title, real active engine tier caption (`전용 Jeju-SLM 서버` / `온디바이스 Qwen3-0.6B` / `제주어 식문화 DB`), and 3-step indicator (`입력 정리 → 제주어 해독 → 식재료 판정`).
   - Wired into manual menu scan (`hubQuickForm`, `applyScanBtn`), tourist custom questions (`askCustomQuestion`, `quickAsk`), interactive merchant text/voice replies (`decodeReplyBtn`, `voiceReplyBtn`, `whisperEngine.toggleRecord`), and heavy-engine inference paths (`showDelayMs: 0` for interactive/heavy runs, `180ms` anti-flash delay for instant pre-canned clicks).
3. **Server-First / On-Device Automatic Routing**:
   - Reads `backend_enabled` from `/api/metrics` during `init()` into `state.serverBackendEnabled`.
   - When dedicated heavy server is connected (`JEJU_MODEL_API_URL` / local MLX), skips downloading 564MB browser ONNX and routes directly to `/api/dialogue` / `/api/scan-menu` (with `4b` source badge support in `#resultBannerSlot` and active server indicator in `#engineStatusText`).
   - When serverless (`$0`), uses browser `Qwen3-0.6B-ONNX` when ready, else falls back cleanly to OpenGateway / Jeju rule guardrail.

## Defects Caught & Fixed During QA
1. `impeccable detect` flagged `.splash-bar` infinite horizontal slide as `marquee` → replaced with circular SVG ring spinner (`impeccable detect` → `[]`).
2. Visual inspection via `read_file` caught Chromium rendering a native dark-gray square inside `<progress:indeterminate>` → replaced with crisp single-stroke SVG `<circle>` + `<path>` ring (`stroke="var(--accent)"`, `stroke-linecap="round"`, `prefers-reduced-motion` slowdown).

## Screenshots Inspected (Aside REPL on `127.0.0.1:8773` + `read_file`)
Folder: `.harness/scratch/splash_loader_qa/`
- `01_splash_light_390.jpg` — Light splash (390×844): centered icon + `RAFIQ` + clean ring spinner.
- `02_splash_dark_390.jpg` — Dark splash (390×844): deep basalt bg + orange accent ring spinner.
- `03_ai_loader_ko_light_390.jpg` — Light AI loader (390×844): crisp steps (`done` green / `active` blue / `pending` neutral).
- `04_ai_loader_ko_dark_390.jpg` — Dark AI loader (390×844): balanced basalt contrast + orange active step pill.
- `05_ai_loader_ar_rtl_390.jpg` — Arabic Gulf RTL AI loader (390×844): right-to-left step progression, `overflowPx: 0`, `emptySVGs: []`, `CONSOLE ERRORS: []`.
- E2E verified: Splash auto-dismisses (`hidden: true`, `sessionFlag: "1"`), `hubQuickForm` `"몸국"` scan completes & hides loader (`menuRowCount: 1`), `quickAskInput` `"돼지기름 쓰나요?"` completes & opens merchant modal (`bigQ: "사장님, 이 음식에 돗기름 씀수과, 식용유만 씀수과?"`).
- `06_hub_clean_light_390.jpg` & `07_hub_clean_dark_390.jpg`: Removed `#hubQuickForm` (direct Korean dish-name search bar) from Action Hub; verified crisp single-CTA first screen (`overflowPx: 0`, `CONSOLE ERRORS: []`).
