# 시각 검수 보고: 제주 둘러보기 카드 `n곳` 제거 및 2×2(4개)·식당 6개 페이지네이션 (2027-01-02)

- 대상 URL: `http://127.0.0.1:18765` (`src/jejuhufs/web/static/app.html`)
- 검수 수단: 브라우저 에이전트 캡처 + `read_file` 직접 육안 확인
- 변경 요약:
  - 문화 장소 포토 카드(`.explore-spot-card`) 내부의 `n곳` 배지(`.explore-count-pill`) 제거
  - 문화 장소(`EXPLORE_SPOTS_PER_PAGE = 4`, 2×2 그리드)와 추천 무슬림 친화 식당(`EXPLORE_VENDORS_PER_PAGE = 6`) 각각에 독립 글래스 페이지네이션 바(`#exploreSpotsPager`, `#exploreVendorsPager`) 추가 (`< 이전` · `1 / N` · `다음 >`, 5개 언어 다국어·RTL 화살표 반전 지원, 3채널 비활성 스타일 적용)
  - 위치 기준 거리순 재정렬 시 식당 페이지를 1페이지로 초기화

| # | 화면/프레임 | 문제 | 심각도(상/중/하) | 스크린샷 경로 |
|---|---|---|---|---|
| 1 | 모바일 라이트 문화 장소 2×2 + 페이저 (375×812) | 문제 없음 — 4개 2×2 카드, 카드 내부 `n곳` 0건, `1 / 2`↔`2 / 2` 페이지 전환 및 버튼 활성/비활성 정상, 가로 스크롤 0px | - | `/Users/taewoo/.gemini/antigravity/brain/a49344b5-9440-4d2b-8b8e-4d81691572fc/browser_sandbox/screenshots/step_102_shot_1.png` |
| 2 | 모바일 라이트 식당 6개 + 페이저 (375×812) | 문제 없음 — 6개 카드, `1 / 8`↔`2 / 8` 페이지 전환 정상, 하단 플로팅 독과 간격 여유(37.8px) 정상 | - | `/Users/taewoo/.gemini/antigravity/brain/a49344b5-9440-4d2b-8b8e-4d81691572fc/browser_sandbox/screenshots/step_109_shot_1.png` |
| 3 | 데스크톱 라이트 둘러보기 (1440×900) | 문제 없음 — 중앙 420px 정렬, 2×2 그리드·페이저·플로팅 독 오버플로 없음 | - | `/Users/taewoo/.gemini/antigravity/brain/65cf5d69-be21-4e4c-a014-daaf2a4a70cc/browser_evidence/a49344b5-9440-4d2b-8b8e-4d81691572fc/final_step_111.png` |
