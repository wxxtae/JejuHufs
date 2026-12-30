# JejuHufs 디자인 작업 시스템 시각 검수 리포트 (2026-12-29)

- 대상 서버: `http://127.0.0.1:8766` (공통 토큰 `/tokens.css` 연동 확인)
- 기계적 게이트 결과:
  - `impeccable detect --json src/jejuhufs/web/static/draft-{a,b,c}.html` → `[]` (0건)
  - `hallmark sloplint.mjs --scope app --tier floor` → 3개 초안 모두 `clean. 0 FAIL, 0 REFLEX, 0 WARN`
  - JejuHufs 도메인/RTL 게이트 → `Domain & RTL Gate OK (3 files)`
  - `bash .harness/verify.sh` → `Ran 13 tests in 0.007s` / `OK` / `VERIFY OK: JejuHufs`

## 화면별 시각 검수 표

| # | 화면/뷰포트 | 상태 | 문제 / 관찰 내용 | 심각도 | 스크린샷 경로 |
|---|---|---|---|---|---|
| 1 | `/draft-a` (390×844 모바일) | PASS | `body` 390px, 가로 넘침 0px. `/tokens.css` 로드 확인, 상단 탭(`A 화이트 / B 제주석 / C 야시장`) 1줄 정렬·가운뎃점 제거 확인, 돌하르방 SVG·멸치국수 `안심` 배지 실시간 갱신·아랍어 RTL 정상. 하단 고정 `메뉴판 직접 스캔` 버튼이 스크롤 시 하단 콘텐츠와 겹침(기존 설계 특성) | 하 | (중간 탭 전환 검수, 최종 캡처는 #5) |
| 2 | `/draft-b` (390×844 모바일) | PASS | `body` 390px, 가로 넘침 0px. 제주 화산석(`#eff2f5`) + 한라봉(`#c24914`) 포인트, 중앙 돌하르방(72×72), 가로 스크롤 메뉴 스트립, 가운뎃점 없는 메타(`멸치 육수 국수 8,000`), 아랍어 RTL 정상 | 없음 | (중간 탭 전환 검수, 최종 캡처는 #5) |
| 3 | `/draft-c` (390×844 모바일) | PASS | `body` 390px, 가로 넘침 0px. 딥 다크 캔버스(`#0c0e12`), 돌하르방 배지(38×38), 고대비 반전 흰 카드(`사장님께 보여주세요`), 오렌지 CTA(`해독`) 대비 양호 | 없음 | (중간 탭 전환 검수, 최종 캡처는 #5) |
| 4 | `/draft-c` (1440×900 데스크톱) | PASS | `body` 1440px, 가로 넘침 0px. 440px 중앙 정렬(좌우 500px 여백 균형), 겹침·잘림 없음 | 없음 | (중간 탭 전환 검수, 최종 캡처는 #5) |
| 5 | `/draft-a` (1440×900 데스크톱) | PASS | `body` 1440px, 가로 넘침 0px. 440px 중앙 정렬(좌우 500px 여백 균형), 초기 스크롤 위치에서 고정 하단 `메뉴판 직접 스캔` FAB가 첫 질문 칩 일부 위에 겹침 | 하 | `/Users/taewoo/.gemini/antigravity/brain/1eedb1a4-4807-4670-b72a-58fa12697343/browser_evidence/95c6b6fc-2a39-4a33-b1a5-9992142d9f3c/final_step_21.png` |

## 후속 개선 메모
- 최종 1안 선정 후 `draft-a` 채택 시 고정 하단 FAB 대신 상단 스캔 아이콘 또는 하단 불투명 안전 바(`padding-bottom` + sticky bar)로 바꾸면 콘텐츠 가림(`하`)까지 0건으로 해소된다.
