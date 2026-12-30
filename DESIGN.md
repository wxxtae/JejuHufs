# JejuHufs Design Operating System (SSOT)

> **목표**: Apple HIG 절제미 × 제주 돌하르방 컴패니언을 **단일 토큰 파일(`tokens.css`) + 하네스 이중 기계 게이트(`.harness/verify-fe.sh`) + 시각 검수(`visual-check`)**로 강제해 AI 슬롭 없는 프로덕션급 FE를 일관되게 생산한다.
>
> **비용 원칙**: 신규 유료 플랜·유료 플러그인(예: Mobbin 유료)·신규 유료 API·무료 상한 초과 호출은 절대 금지(`$0` 엄수). 단, 이미 PAG에 연동된 `pg ds` / `pg worker`(DeepSeek, `pg cost --days 1 --check` 예산 한도 내)는 반복 카피/데이터 가공 및 닫힌 구현 위임에 적극 활용한다.

---

## 1. 5단계 하네스 융합 디자인 SOP

| 단계 | 실행 도구 / 스킬 | 필수 산출물 및 통과 조건 |
|---|---|---|
| **Stage 0 · 제품 진실 확인** | [PRODUCT.md](file:///Users/taewoo/Developer/JejuHufs/PRODUCT.md), [DESIGN.md](file:///Users/taewoo/Developer/JejuHufs/DESIGN.md), [.harness/context.md](file:///Users/taewoo/Developer/JejuHufs/.harness/context.md) | 3단계 핵심 UX(`메뉴판 스캔 → 의심 재료 질문 → 암미야↔제주어 통번역`) 범위 이탈 금지 |
| **Stage 1 · 웹 표준 & 설계 기준** | `modern-web-guidance` + `impeccable` (`Operate` 모드 · `craft-floor.md`) + `hallmark` (`The Floor`) | 네이티브 `<dialog>`, `color-scheme`, RTL isolation, 금지 패턴 사전 차단 |
| **Stage 2 · 토큰 기반 구현** | [tokens.css](file:///Users/taewoo/Developer/JejuHufs/src/jejuhufs/web/static/tokens.css) + [hareubang.svg](file:///Users/taewoo/Developer/JejuHufs/src/jejuhufs/web/static/assets/hareubang.svg) | CSS 본문 내 리터럴 색상·폰트·순백/순흑(`#fff`/`#000`) **0개**, 모든 컴포넌트가 공통 토큰만 참조 |
| **Stage 3 · 하네스 자동 게이트** | `bash .harness/verify-fe.sh` | ① `impeccable detect --json` `[]` (0건)<br>② `hallmark sloplint.mjs --scope app --tier floor` `0 FAIL`<br>③ JejuHufs RTL·비인증 `حلال` 차단·`keep-all` 규칙 0위반 |
| **Stage 4 · 시각 검수 & 기록** | `visual-check` + 브라우저 에이전트 + `read_file` | 로컬 서버 기동 후 **390×844 모바일 · 1440×900 데스크톱** 직접 열람·캡처 확인 → `.harness/research/<YYYYMMDD>-visual-<slug>.md` 기록 |

---

## 2. 무료 외부 소스 × PAG 조합 매트릭스

| 영역 | 채택 소스 (비용) | 용도 및 운영 규칙 |
|---|---|---|
| **안티-슬롭 기계 린터** | `impeccable detect` + `hallmark sloplint.mjs` (`$0`, 로컬 설치) | `.harness/verify-fe.sh`에 고정 연결, 모든 HTML/CSS 변경 시 자동 검증 |
| **웹 표준 / UX 감사** | `modern-web-guidance` + Vercel `web-design-guidelines` (`$0`) | 구현 전 API 조회 + 구현 후 접근성·포커스·폼·RTL 체크 |
| **반복 가공 / 다중 구현** | PAG `pg ds` / `pg worker` (DeepSeek, 기존 연동 예산 내) | 다국어 UI 카피 6종 검증, 제주 식문화 JSONL 대량 확장 시 위임 (`pg cost --days 1 --check` 선행) |
| **캐릭터 에셋** | 자체 벡터 SVG [hareubang.svg](file:///Users/taewoo/Developer/JejuHufs/src/jejuhufs/web/static/assets/hareubang.svg) (`$0`) + 내장 `image-generator` (`$0`, 503 해소 시) | 기본은 레티나 대응 벡터 SVG 유지; Nano Banana 가용 시 3D 클레이 3표정(기본·질문·안심)으로 확장 |
| **아이콘 시스템** | Lucide 스타일 단일 스트로크 인라인 SVG (`stroke-width="1.75"`, MIT `$0`) | 이모지(`🔴🟡🟢`) 절대 금지, 모든 상태·액션 아이콘 스트로크 통일 |
| **타이포그래피** | Apple SF Pro / Pretendard Variable + IBM Plex Sans Arabic / Noto Sans Arabic (`$0`) | `--font-sans`·`--font-ar` 토큰으로만 선언, 아랍어는 `dir="rtl"` + `unicode-bidi: isolate` |
| **카메라·음성 (MVP 확장)** | `<input type="file" accept="image/*" capture="environment">` + Web Speech API + Edge-TTS (`$0`) | 별도 앱 빌드 없이 모바일 브라우저에서 촬영·음성 입출력 즉시 구현 |

---

## 3. 디자인 토큰 규격 (`src/jejuhufs/web/static/tokens.css`)

### Surface Themes (`data-surface`)
- **`white` (Draft A · Apple Utility)**: `#f4f5f8` 캔버스 · `#fbfbfd` 서피스 · `#0066cc` 단일 액션
- **`stone` (Draft B · Jeju Basalt & Hallabong)**: `#eff2f5` 제주 화산석 미스트 · `#fbfcfd` 서피스 · `#c24914` 한라봉 포인트
- **`night` (Draft C · Night Market Dark)**: `#0c0e12` 딥 바살트 · `#151820` 서피스 · `#f07b3f` 야시장 포인트 + 사장님용 고대비 `#fafbfd` 반전 카드

### Hard Floor (절대 금지 · 위반 시 게이트 실패)
1. `:root` / `[data-surface]` 블록 바깥에 리터럴 색상(`#...`, `rgb(...)`, `rgba(...)`) 또는 `font-family` 작성 금지
2. 순백 `#ffffff` / 순흑 `#000000` 사용 금지 (앵커 색조로 미세 틴트된 `#fbfbfd` / `#1a1c20` / `#0c0e12` 사용)
3. `html, body { overflow-x: clip; }` 필수 (`overflow-x: hidden` 및 `100vw` 금지)
4. `transition: all` 및 레이아웃 속성(`width`/`height`/`top`/`left`) 애니메이션 금지
5. 모든 인터랙티브 컨트롤에 `:focus-visible` 및 `@media (prefers-reduced-motion: reduce)` 폴백 필수
6. 중첩 카드, 아이브로우/키커 라벨, 가운뎃점(`·`) 2개 이상 연결 메타 문자열, 이모지 아이콘, 비인증 식당 `حلال` 단정 표기 금지

---

## 4. 검증 명령 (CI / 로컬 하네스)

```sh
# 전체 백엔드 + 프론트엔드 통합 검증
bash .harness/verify.sh

# 프론트엔드 이중 안티-슬롭 + RTL 게이트 단독 실행
bash .harness/verify-fe.sh
```
