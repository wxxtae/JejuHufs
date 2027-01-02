# Visual Check — Explore ('둘러보기') Detail Views UI/UX Optimization (2027-01-02)

## Scope
- File modified: `src/jejuhufs/web/static/app.html`
- Backend (`rafiq_guide.py`), tokens (`tokens.css`), and `tests/` left untouched (all 32 tests green).

## Key UX/UI Changes
1. **Level 1 (`#exploreView`)**: Replaced 4 separate bordered `.ext-sheet` cards and redundant full-width buttons with one flat grouped list (`.explore-spot-list`): split title, 1-line subtitle, compact count pill, chevron.
2. **Level 2 (`#exploreSpotView`, replaces `#exploreModal`)**:
   - Full-page view with back navigation (focus moves to `<h1>` on navigation).
   - Unboxed editorial header + single concise caution callout (`.spot-notice`).
   - Primary flat grouped vendor list (`.spot-vendor-list`) showing only shop name, compact green `기도실` pill (when `prayer_room`), 1-line tag, and chevron.
   - Secondary visit details (`address`, `hours`, `parking_transit`, `zones`) and cultural story placed below inside a collapsed native `<details>` disclosure.
3. **Level 3 (`#exploreVendorView`)**:
   - Back button returns to parent spot detail (and preserves spot context across language switches).
   - Full-width 16:9 hero photo (`.vendor-hero-media`) + unboxed identity block (name, `기도실` pill, 1-sentence pitch, icon-prefixed area + map link and hours).
   - Uniform single-column menu list removing redundant `standard_ko` and duplicate Korean `food_intro` text.
   - Fixed `.place-dish-result.{green,red,yellow}` to use real `tokens.css` variables (`--green`, `--red`, `--amber`).

## Bug Caught & Fixed During Live QA
- Removed leftover `$("closeExploreModal").textContent = c.close;` in `applyChromeLanguage()` after removing `<dialog id="exploreModal">`.

## Screenshots Captured & Inspected (Aside REPL + `read_file`)
Folder: `.harness/scratch/explore_ux_qa/`
- `01_spots_390_light.jpg` — Level 1 list (390×844 light): `overflowPx: 0`, 0 console errors.
- `02_spot_dongmun_collapsed_390_light.jpg` — Level 2 Dongmun collapsed (390×844 light): `overflowPx: 0`.
- `03_spot_dongmun_expanded_390_light.jpg` — Level 2 Dongmun expanded (390×844 light): `overflowPx: 0`.
- `04_vendor_asalam_390_light.jpg` — Level 3 Asalam (390×844 light): `overflowPx: 0`.
- `05_vendor_woori_390_light.jpg` — Level 3 Woori Seafood (390×844 light): `overflowPx: 0`.
- `06_spot_dongmun_expanded_bottom_390_light.jpg` — Scrolled bottom of expanded `<details>`: clean 4-row `<dl>`.
- `07_spot_dongmun_390_dark.jpg` — Level 2 Dongmun dark mode (390×844): `overflowPx: 0`.
- `08_vendor_woori_390_dark.jpg` — Level 3 Woori Seafood dark mode (390×844): `overflowPx: 0`.
- `09_spot_haenyeo_expanded_390_light.jpg` — Cultural spot (`제주 해녀`) expanded story (390×844): `overflowPx: 0`.
- `10_spot_dongmun_ar_390_light.jpg` — Arabic Gulf RTL Level 2 (390×844): `overflowPx: 0`, flipped chevrons & RTL isolation verified.
- `11_vendor_asalam_ar_390_light.jpg` — Arabic Gulf RTL Level 3 (390×844): `overflowPx: 0`, crisp RTL alignment & isolated LTR Korean names/prices.
- `12_vendor_asalam_ko_1440_desktop.jpg` — Desktop 1440×900 light: `overflowPx: 0`.

## Notes / Pre-existing Observation
- On 1440×900 desktop, the global shell's floating `.bottom-nav` (`bottom: 16px`) leaves a 16px gap where scrolling content peeks beneath it. Left unchanged as it is outside Explore scope.

## PAG 5-Step Bias-Separated QA Audit & Fixes (2027-01-02)
- **Steelman Audit**: Verified 3-level hierarchy, zero literal colors/fonts, zero nested cards, zero chained `·`, zero uncertified `حلال`, native `<details>/<summary>`, `.textContent` XSS safety, and `verify-fe.sh` 3/3 pass.
- **Red-Team Findings Fixed in `app.html`**:
  1. **P0 #1**: Eat `#detailView` merchant reply hijacking — gated `sendMerchantReply` Explore branch on `state.mode === "explore" && state.exploreSubView === "vendor" && state.modalContext === "explore_vendor"`, reset `modalContext = "dish"` on tab switch & `#merchantModal` `close`, disabled modal buttons in flight with `try/catch` error message, and fixed post-reply `scrollIntoView` target (`[data-dish-idx] .place-dish-result`).
  2. **P0 #2**: Missing `사장님 3초 확인` buttons on `sunok` & `olle_galchi` — fell back to `dish.suggested_questions` when `dish.questions` is absent.
  3. **P0 #3**: Blank screen on `#exploreSpotView` when `extResult` is loading/null — added `extLoading`/`extError`/`extReqSeq` state, `try/catch` + `res.ok` in `loadExtensions()`, loading/error+retry states in both `#exploreView` and `#exploreSpotView`.
  4. **P1 #4/#5**: Added `exploreVendorReqSeq` race guard, Retry button on load error, cleared `exploreVendorResultByIdx` on language switch, stopped wasting `/api/vendor-guide` fetches outside Explore vendor view, added `.catch(() => {})` on `Promise.all(tasks)`.
  5. **P1 #6**: Rendered full `vendor.pitch` so dietary/allergen notes aren't clipped; hardened `extractFirstSentence` with type guard, multiline match, Arabic `؟`, and closing quotes/parens.
  6. **P1 #7**: Replaced Unicode `↗` with mirrored Lucide `externalLink` SVG (`.chev-flip`); wrapped Korean names and hours in inline `<bdi dir="ltr" lang="ko">` so Arabic RTL aligns hours right beside the clock icon.
  7. **P1 #8**: Added `h1[tabindex="-1"]:focus { outline: none }` with `:focus-visible` ring and switched programmatic focus to `focus({ preventScroll: true })`.
  8. **P2 #9 & P3**: Added `isSafeHttpUrl()` guard on `vendor.reference_url`, localized `retryBtn`, removed dead `state.exploreVendorSpot` and `HUB_COPY.*.placesCount`.
- **E2E & Visual Re-Verification (Aside REPL on `127.0.0.1:8769` + `read_file`)**:
  - `qa_e2e_sunok_reply.jpg`: `sunok` shows `4/4` ask buttons; reply updates badge to green `괜찮음` + green confirmation box (`rgb(236, 248, 242)` / `rgb(20, 108, 67)`).
  - `qa_e2e_eat_detail_reply.jpg`: Switching to Eat tab → `동문시장 떡간식` → `빙떡` → inline reply updates `#resultBannerSlot` cleanly (no hijack).
  - `qa_rtl_woori_ar.jpg` & `qa_rtl_jerahon_ar.jpg`: Arabic Gulf RTL shows hours beside clock icon, mirrored `الخريطة` SVG icon, full `vendor.pitch` (including dairy milk note on 제라헌), `overflowPx: 0`, `emptySVGs: []`, `CONSOLE ERRORS: []`.
