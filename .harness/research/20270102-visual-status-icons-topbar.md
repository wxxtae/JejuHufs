# 시각 검수 보고: 메뉴 상태 색상(빨강/연한 주황/파랑)·도형 아이콘(X/△/○) 및 식당 상단 바 정리 (2027-01-02)

- 대상 URL: `http://127.0.0.1:18765` (`src/jejuhufs/web/static/app.html`, `tokens.css?v=5`, `sw.js` `v6`)
- 검수 수단: 브라우저 에이전트 캡처 + `read_file` 직접 육안 확인
- 변경 요약:
  - 상태 토큰을 명확한 빨강(`피하기`: `#cf1c24`/`#e5252a`·`#ffe8e8`, 다크 `#ff6b6b`), 연한 주황(`물어보기`: `#b54900`/`#e07419`·`#ffefe0`, 다크 `#ffb366`), 파랑(`괜찮음`: `#155eef`/`#2563eb`·`#e8f1ff`, 다크 `#6cb4ff`)으로 변경하고 `tokens.css?v=5`·`sw.js`(`v6`) 캐시 버스팅 적용
  - 메뉴 목록 좌측 점(`.status-dot`)을 인라인 SVG 도형(`.status-mark`: 피하기 `×`, 물어보기 `△`, 괜찮음 `○`)으로 교체
  - 식당 상세 메뉴판 상단 우측의 `최근 식당`(`#openRecentBtn`)·`사진 스캔`(`#openScanBtn`) 버튼 제거 (`<` 뒤로가기 후 허브에서 접근)

| # | 화면/프레임 | 문제 | 심각도(상/중/하) | 스크린샷 경로 |
|---|---|---|---|---|
| 1 | 모바일 라이트 메뉴판 (390×844, `white`) | 문제 없음 — 빨강 `×`(`피하기`)·파랑 `○`(`괜찮음`)·연한 주황 `△`(`물어보기`) 3상태 모두 명확히 구분, 상단 우측 버튼 0개, 가로 스크롤 0px | - | `/Users/taewoo/.gemini/antigravity/brain/8a14dcfb-2600-4549-888c-b8f5bb357e98/browser_sandbox/screenshots/step_24_shot_1.png` |
| 2 | 모바일 다크 메뉴판 (390×844, `night`) | 문제 없음 — 다크 배경에서 빨강 `×`·파랑 `○`·연한 주황 `△` 대비와 배지 가독성 양호, 가로 스크롤 0px | - | `/Users/taewoo/.gemini/antigravity/brain/8a14dcfb-2600-4549-888c-b8f5bb357e98/browser_sandbox/screenshots/step_26_shot_1.png` |
| 3 | 데스크톱 라이트 메뉴판 (1440×900, `white`) | 문제 없음 — 중앙 정렬·아이콘 수직 정렬·상단 바 여백 균일, 가로 스크롤 0px | - | `/Users/taewoo/.gemini/antigravity/brain/8a14dcfb-2600-4549-888c-b8f5bb357e98/browser_sandbox/screenshots/step_30_shot_1.png` |
