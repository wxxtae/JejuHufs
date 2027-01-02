# 시각 검수 보고: 문화장소 상세 근처 음식점 6개 단위 페이지네이션 (2027-01-02)

- 대상 URL: `http://127.0.0.1:18766` (`src/jejuhufs/web/static/app.html`)
- 검수 수단: 브라우저 서브에이전트 캡처 + `read_file` 직접 육안 확인
- 변경 요약:
  - 문화장소 상세 화면(`renderExploreSpotView`)의 근처 추천 점포 목록(`#exploreSpotVendorsList`)에 기존 둘러보기 전체 식당 목록과 동일한 6개 단위 페이지네이션(`EXPLORE_VENDORS_PER_PAGE = 6`, `#exploreSpotVendorsPager`) 적용
  - 6개 초과 장소(동문시장 18곳→3페이지, 서귀포 매일올레시장 8곳→2페이지, 성산일출봉 7곳→2페이지)에만 페이저 표시, 6개 이하 장소(제주 해녀 3곳 등)에서는 페이저 미표시
  - 새 문화장소 진입(`openExploreSpotPage`) 시 1페이지로 초기화, 식당 상세 진입 후 뒤로가기 복귀 시 보던 페이지 유지

| # | 화면/프레임 | 문제 | 심각도(상/중/하) | 스크린샷 경로 |
|---|---|---|---|---|
| 1 | 모바일 라이트 동문시장 1/3 (375×812) | 문제 없음 — 6개 표시, `1 / 3` 표기, 이전 비활성·다음 활성 대비 명확, 방문 정보 및 하단 독과 겹침·가로 스크롤 없음 | - | `/Users/taewoo/.gemini/antigravity/brain/4a50f805-b5ba-438b-94c6-10272dd16661/browser_sandbox/screenshots/step_10_shot_1.png` |
| 2 | 모바일 라이트 동문시장 3/3 (375×812) | 문제 없음 — 6개 표시, `3 / 3` 표기, 이전 활성·다음 비활성 전환 및 식당 상세 왕복 후 페이지 유지 정상 | - | `/Users/taewoo/.gemini/antigravity/brain/4a50f805-b5ba-438b-94c6-10272dd16661/browser_sandbox/screenshots/step_10_shot_2.png` |
| 3 | 모바일 다크 동문시장 1/3 (375×812) | 문제 없음 — 다크 테마 글래스 페이저·텍스트·거리 배지 대비 양호, 하단 방문 정보·플로팅 독 간격 충분 | - | `/Users/taewoo/.gemini/antigravity/brain/4a50f805-b5ba-438b-94c6-10272dd16661/browser_sandbox/screenshots/step_17_shot_1.png` |
| 4 | 데스크톱 라이트 동문시장 1/3 (1440×900) | 문제 없음 — 중앙 420px 칼럼 정렬, 6개 리스트·페이저·방문 정보·하단 독 오버플로 없음 | - | `/Users/taewoo/.gemini/antigravity/brain/ffe54c8e-750b-43bd-9eda-4f44d5687191/browser_evidence/4a50f805-b5ba-438b-94c6-10272dd16661/final_step_19.png` |
