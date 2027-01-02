# 시각 검수 보고: 방향 A 글래스 스캔 카드 + 제주 오렌지 3D 카메라 버튼 (2027-01-02)

- 대상 URL: `http://127.0.0.1:18765` (`src/jejuhufs/web/static/tokens.css?v=4`, `src/jejuhufs/web/static/app.html`)
- 검수 수단: 브라우저 에이전트 캡처 + `read_file` 직접 육안 확인
- 변경 요약:
  - 거대한 원색 파란 블록을 제거하고, **반투명 애플 Liquid Glass 스캔 카드** + 은은한 제주 오렌지 앰비언트 글로우 + 가운데 **64×64 제주 한라봉 오렌지 3D 카메라 스퀘어클(`.hub-cta-icon`)** + 2줄 안내(`메뉴판 사진 찍기` / `카메라로 찍거나 사진 선택`)로 개편
  - 좌측 상단 RAFIQ 돌하르방 오렌지 브랜드 아이콘과 색감 통일, 호버/눌림 시 카드와 오렌지 카메라 아이콘이 함께 반응하는 입체 터치감 구현
  - `/tokens.css?v=4`, `sw.js` `rafiq-jeju-v4` 반영으로 캐시 없이 즉시 로드 확인

| # | 화면/프레임 | 문제 | 심각도(상/중/하) | 스크린샷 경로 |
|---|---|---|---|---|
| 1 | 모바일 라이트 (375×812) | 문제 없음 — `/tokens.css?v=4` 200(4524B) 즉시 로드, 글래스 스캔 카드·오렌지 3D 스퀘어클(64×64)·바로가기 카드 좌우 정렬(`x=16, w=343`)·플로팅 독(`y=738, w=347`)·가로 스크롤 0px 정상 | - | `/Users/taewoo/.gemini/antigravity/brain/a49344b5-9440-4d2b-8b8e-4d81691572fc/browser_sandbox/screenshots/step_51_shot_1.png` |
| 2 | 모바일 다크 (375×812) | 문제 없음 — 다크 글래스 카드 내부 오렌지 글로우·3D 카메라 스퀘어클·흰색 제목·서브타이틀 대비·다크 Liquid Glass 독 정상 | - | `/Users/taewoo/.gemini/antigravity/brain/a49344b5-9440-4d2b-8b8e-4d81691572fc/browser_sandbox/screenshots/step_62_shot_1.png` |
| 3 | 데스크톱 라이트 (1440×900) | 문제 없음 — 중앙 셸, `#hubScanBtn`·`#hubShortcuts`(`x=511, w=418`) 일치, 플로팅 독(`x=510, y=810, w=420`) 잘림·오버플로 없음 | - | `/Users/taewoo/.gemini/antigravity/brain/65cf5d69-be21-4e4c-a014-daaf2a4a70cc/browser_evidence/a49344b5-9440-4d2b-8b8e-4d81691572fc/final_step_68.png` |
