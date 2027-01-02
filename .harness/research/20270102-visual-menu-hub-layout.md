# 시각 검수 보고: 메뉴 허브 레이아웃 및 하단 탭 통일 (2027-01-02)

- 대상 URL: `http://127.0.0.1:18765` (`src/jejuhufs/web/static/app.html`)
- 검수 수단: 브라우저 에이전트 캡처 + `read_file` 직접 육안 확인
- 변경 요약:
  - 하단 메뉴바(`modes`)와 각 화면 소제목 일치: `메뉴판 확인` · `바로 묻기` · `제주 둘러보기` (전 8개 언어 `heroTitle`/`quickTitle`/`exploreTitle` 동기화)
  - `예시로 먼저 보기` + 예시 식당 칩을 `메뉴판 확인` 바로 아래로 이동
  - `메뉴판 사진 찍기` 버튼(`#hubScanBtn`) 가로 폭을 하단 바로가기 카드(`#hubShortcuts`)와 100% 일치(`inline-size: 100%`, `min-block-size: 168px`, `border-radius: var(--radius-lg)`)시켜 직사각형 히어로 타일로 정렬
  - `바로 묻기`, `동문·올레시장 검증 점포 둘러보기` 목록을 사진 찍기 버튼 아래로 배치

| # | 화면/프레임 | 문제 | 심각도(상/중/하) | 스크린샷 경로 |
|---|---|---|---|---|
| 1 | 모바일 라이트 (390×844) | 문제 없음 — 하단 탭 3종(`메뉴판 확인`/`바로 묻기`/`제주 둘러보기`) 잘림 없음, `#hubScanBtn`·`#hubShortcuts` 좌측 `x=16`·폭 `358px` 완전 일치 | - | `/Users/taewoo/.gemini/antigravity/brain/a49344b5-9440-4d2b-8b8e-4d81691572fc/browser_sandbox/screenshots/step_17_shot_1.png` |
| 2 | 모바일 다크 (390×844) | 문제 없음 — 오렌지 직사각형 버튼·다크 텍스트 대비 및 하단 탭 가독성 정상 | - | `/Users/taewoo/.gemini/antigravity/brain/a49344b5-9440-4d2b-8b8e-4d81691572fc/browser_sandbox/screenshots/step_19_shot_1.png` |
| 3 | 데스크톱 라이트 (1440×900) | 문제 없음 — `#hubScanBtn`·`#hubShortcuts` 좌측 `x=511`·폭 `418px` 완전 일치, 하단 탭·예시 칩 정렬 정상 | - | `/Users/taewoo/.gemini/antigravity/brain/65cf5d69-be21-4e4c-a014-daaf2a4a70cc/browser_evidence/a49344b5-9440-4d2b-8b8e-4d81691572fc/final_step_21.png` |
