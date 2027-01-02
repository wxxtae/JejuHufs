# 시각 검수 보고: 첫 화면 인라인 스캔 컴포저 · 최근 검색(사용자별 누적) · 확인 버튼 (2027-01-02)

- 대상 URL: `http://127.0.0.1:18765` (`src/jejuhufs/web/static/app.html`)
- 검수 수단: 브라우저 에이전트 캡처 + `read_file` 직접 육안 확인
- 변경 요약:
  - 첫 화면(`#boardEmptyHub`)에 인라인 글래스 스캔 컴포저(`<form class="hub-scan-group">`) 통합: 상단 1탭 카메라/이미지 선택(`#hubPhotoDrop`) + 구분선 + 투명 심리스 입력창(`#hubRawMenuInput`, `resize: none`, `field-sizing: content`) + `확인` 버튼(`#hubApplyScanBtn`)
  - 기존 `예시로 먼저 보기` 고정 칩을 사용자별 `최근 검색`(`localStorage` `rafiq_recent_v1`) 칩으로 전환: 첫 방문(기록 0건)에는 영역 전체 비노출, 검색/스캔 시 최대 6개 칩 누적, 6개 이하일 때 `#hubRecentRowBtn` 중복 행 숨김
  - 데스크톱(`min-width: 600px`) `.app-frame` 외곽 카드 박스 제거로 중첩 카드 해소

| # | 화면/프레임 | 문제 | 심각도(상/중/하) | 스크린샷 경로 |
|---|---|---|---|---|
| 1 | 모바일 라이트 첫 방문 (375×812) | 문제 없음 — `최근 검색` 영역 비노출, `확인` 버튼 비활성, 인라인 컴포저·바로가기 정렬 일치, 가로 스크롤 0px | - | `/Users/taewoo/.gemini/antigravity/brain/a49344b5-9440-4d2b-8b8e-4d81691572fc/browser_sandbox/screenshots/step_92_shot_1.png` |
| 2 | 모바일 라이트 검색 후 재방문 (375×812) | 문제 없음 — `고기국수\n멸치국수` 검색 후 복귀 시 `최근 검색` 라벨과 `고기국수` 칩 표시, `확인` 버튼 활성 3D 스타일 정상, 중복 행 미표시 | - | `/Users/taewoo/.gemini/antigravity/brain/a49344b5-9440-4d2b-8b8e-4d81691572fc/browser_sandbox/screenshots/step_94_shot_1.png` |
| 3 | 데스크톱 라이트 재방문 (1440×900) | 문제 없음 — 오픈 캔버스 중앙 정렬(`x=510, w=420`), `최근 검색` 칩·컴포저·플로팅 독 정렬 및 오버플로 없음 | - | `/Users/taewoo/.gemini/antigravity/brain/65cf5d69-be21-4e4c-a014-daaf2a4a70cc/browser_evidence/a49344b5-9440-4d2b-8b8e-4d81691572fc/final_step_96.png` |
