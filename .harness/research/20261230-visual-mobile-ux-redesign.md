# JejuHufs Mobile-First UI/UX 시각 검수 리포트 (2026-12-30)

- **대상**: `src/jejuhufs/web/static/app.html` · `src/jejuhufs/web/static/tokens.css` · `manifest.webmanifest` · `sw.js`
- **검수 수단**: 로컬 서버(`http://127.0.0.1:8766`) 기동 후 브라우저 서브에이전트(`a304803d-54b2-4515-b2eb-0219aa9133b1`)로 390×844 모바일·1440×900 데스크톱 캡처, 모든 스크린샷을 `read_file`로 직접 열람 확인.
- **기계 게이트**: `bash .harness/verify.sh` 통과 (`Ran 24 tests OK`, `impeccable detect []`, `hallmark sloplint 0 FAIL / 0 REFLEX / 0 WARN`, `Domain & RTL Gate OK`).

## 1차 캡처 및 결함 수정 내역

| # | 화면/프레임 | 문제 | 심각도 | 조치 및 결과 | 스크린샷 경로 |
|---|---|---|---|---|---|
| 1 | 390×844 `먹기` (`stone`, `ar_gulf` RTL) | 문제 없음 (1줄 탑바·가로 스크롤 식당 칩·메뉴 3종 첫 화면 노출·하단 4탭바 정상, 가로 오버플로 0) | 없음 | 유지 | `/Users/taewoo/.gemini/antigravity/brain/a304803d-54b2-4515-b2eb-0219aa9133b1/browser_sandbox/screenshots/step_3_shot_1_mobile_eat_stone.png` |
| 2 | 390×844 메뉴 상세 (`녹두빈대떡`, `stone`) | 상세 하단 `크게 보여주기` 버튼이 하단 탭바 경계에 살짝 걸침 | 하 | `.detail-sheet` 패딩·섹션 간격 미세 축소로 여백 확보 | `/Users/taewoo/.gemini/antigravity/brain/a304803d-54b2-4515-b2eb-0219aa9133b1/browser_sandbox/screenshots/step_7_shot_1_mobile_detail_stone.png` |
| 3 | 390×844 사장님 풀스크린 카드 (`#merchantModal`) | 문제 없음 (24px 고대비 질문·3초 터치 버튼 3종 선명, 터치 시 판정 갱신 확인) | 없음 | 유지 | `/Users/taewoo/.gemini/antigravity/brain/a304803d-54b2-4515-b2eb-0219aa9133b1/browser_sandbox/screenshots/step_7_shot_2_mobile_merchant_modal.png` |
| 4 | 390×844 `3초 카드` (`night` 다크모드, `ar_gulf`) | 문제 없음 (다크 대비·4대 시장 질문·직접 입력·하단 탭바 정상) | 없음 | 유지 | `/Users/taewoo/.gemini/antigravity/brain/a304803d-54b2-4515-b2eb-0219aa9133b1/browser_sandbox/screenshots/step_9_shot_1_mobile_quick_night.png` |
| 5 | 390×844 `사기 JCC` (`night` 다크모드, `ko`) | `읽어주기` 보조 버튼이 `--flip-ink`를 참조해 다크 서피스에서 어둡게 묻힘 | 상 | `.surface-outline-btn` 토큰 분리 적용 → 2차 캡처에서 선명하게 해결 확인 | `/Users/taewoo/.gemini/antigravity/brain/a304803d-54b2-4515-b2eb-0219aa9133b1/browser_sandbox/screenshots/step_11_shot_1_mobile_shop_ko_night.png` |
| 6 | 1440×900 데스크톱 (`stone`, `ko`) | 하단 `.bottom-nav`가 라운드 프레임 하단과 분리되고, 언어 전환 시 확인 완료 상태 초기화 | 중 | 데스크톱 `.bottom-nav` 하단 오프셋/라운드 정렬 + `runScan(preserveChecks=true)` 적용 → 2차 캡처에서 해결 확인 | `/Users/taewoo/.gemini/antigravity/brain/a304803d-54b2-4515-b2eb-0219aa9133b1/browser_sandbox/screenshots/step_13_shot_1_desktop_eat_stone.png` |

## 2차 최종 확인 캡처

| # | 화면/프레임 | 판정 | 심각도 | 스크린샷 경로 |
|---|---|---|---|---|
| 7 | 390×844 `사기 JCC` (`night`, `ko`) | `읽어주기` 버튼 대비·테두리 선명하게 해결. 단, macOS 헤드리스 브라우저 네이티브 `<select>`에서 기본 `▼`와 커스텀 셰브론이 함께 보이며 라벨이 상단 치우침(추후 `popover` 버튼 전환 권장) | 하 | `/Users/taewoo/.gemini/antigravity/brain/a304803d-54b2-4515-b2eb-0219aa9133b1/browser_sandbox/screenshots/step_21_shot_1_confirm_shop_ko_night.png` |
| 8 | 1440×900 데스크톱 (`stone`, `ar_gulf`) | 하단 탭바 라운드 프레임 정렬 완료, `녹두빈대떡` 확인 상태(`مناسب لك`, `تم التأكيد 1`) 언어 전환 후에도 정상 유지 | 없음 | `/Users/taewoo/.gemini/antigravity/brain/a304803d-54b2-4515-b2eb-0219aa9133b1/browser_sandbox/screenshots/step_23_shot_1_confirm_desktop_stone.png` |

---

## 3차 심층 전 유즈케이스 QA (`/browser`, 2026-12-30 추가)

- **검수 대상**: 7개 전체 시나리오 (빨간 메뉴 대안 이동 · `<details>` 사투리 해독 혼합 답변 · `#scanModal` · `3초 카드` 결과 배너 · `둘러보기→동문시장` 브리지 · `화이트` 테마 · 야시장 다크모드 JCC 직원 모달 · 1440px 다크 데스크톱)
- **기계 게이트 재검증**: `bash .harness/verify.sh` → `Ran 24 tests in 0.009s OK`, `impeccable detect []`, `hallmark sloplint 0 FAIL / 0 REFLEX / 0 WARN`, `VERIFY OK: JejuHufs`.

### 발견·수정·최종 확인 내역

| # | 화면/프레임 | 발견 문제 | 심각도 | 조치 및 최종 판정 | 스크린샷 경로 |
|---|---|---|---|---|---|
| 9 | 390×844 야시장 다크모드 JCC 모달 (`en`) | `#merchantModal` 3초 버튼이 다크모드 파스텔 잉크를 상속해 저대비 + 화장품인데 식당 문구(`빼고 해줄 수 있어요`) 노출 | 상 | `tokens.css`에 `--flip-green/red/amber` 고대비 토큰 신설 + JCC 전용 3버튼(`아니요, 동물성·알코올 없어요` / `네, 포함돼 있어요` / `성분표 확인이 필요해요`) 분리 → 확인 캡처에서 완벽 해결 | `/Users/taewoo/.gemini/antigravity/brain/20bf5012-fac3-4eb9-986c-547a758854e1/browser_sandbox/screenshots/step_39_shot_1_qa2_4_jcc_modal_night_fixed.png` |
| 10 | 390×844 상단 언어·테마 바 (`ar_gulf` RTL) | 네이티브 `<select>` 이중 화살표(`▼`+`v`)·상단 치우침 + 테마/언어 라벨 한국어 고정 | 중 | 네이티브 `popover="auto"` 언어 메뉴(`#langBtn` + `#langPopover`) 교체 + 7개국 테마/닫기/엔진 다국어화 + `<html>` `dir`/`lang` 동기화 → 확인 캡처에서 40px 정중앙 정렬 해결 | `/Users/taewoo/.gemini/antigravity/brain/20bf5012-fac3-4eb9-986c-547a758854e1/browser_sandbox/screenshots/step_31_shot_1_qa2_1_topbar_popover_rtl.png` |
| 11 | 390×844 `녹두빈대떡` 사투리 해독 (`ar_gulf`) | 혼합 답변 클릭 시 `<details>` 자동 닫힘 + 아랍어 콜론 BiDi 뒤집힘 | 중 | `state.dialectOpen` 유지 + `<bdi>` BiDi 격리 + 아랍어 엔진 바 로컬라이즈 → 확인 캡처에서 해결 | `/Users/taewoo/.gemini/antigravity/brain/20bf5012-fac3-4eb9-986c-547a758854e1/browser_sandbox/screenshots/step_33_shot_1_qa2_2_dialect_bidi_open.png` |
| 12 | 390×844 `3초 카드` 라드 경고 (`ko`) | 결과 배너 하단이 고정 하단 탭바에 잘림 + 일반 돼지 문구 전송 | 중 | 하단 여유 패딩(`+44px`) + `scrollIntoView` + 카드별 `riskReply` 전송 → 확인 캡처에서 잘림 0 해결 (해독줄 `네, 돼지기름(라드)을 써요` 노출) | `/Users/taewoo/.gemini/antigravity/brain/20bf5012-fac3-4eb9-986c-547a758854e1/browser_sandbox/screenshots/step_37_shot_1_qa2_3_quick_lard_clear.png` |
| 13 | 잔여 경미 메모 | ① 백엔드 공용 `confirmed_pork` 헤드라인(라드 전용 헤드라인은 백엔드 수정 범위), ② 스크롤 중 `#langPopover` 데스크톱 우측 오프셋, ③ 데모용 샘플 칩 4개·`mistranslation_trap` 한국어 텍스트 | 하 | 핵심 사용성·대비·레이아웃 영향 없음으로 기록 후 종결 | 위 동일 |
