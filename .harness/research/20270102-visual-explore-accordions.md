# 시각 검수 보고: 둘러보기 2단 아코디언·거리 매칭·이미지 카드뷰 (2027-01-02)

- 대상 URL: `http://127.0.0.1:18769` (`src/jejuhufs/web/static/app.html`, `src/jejuhufs/domain/reference_vendors.py`, `src/jejuhufs/domain/rafiq_guide.py`, `src/jejuhufs/web/demo_server.py`)
- 검수 수단: Aside REPL (`aside repl`) 실브라우저 렌더링 캡처 + `read_file` 직접 육안 확인
- 변경 요약:
  - HalalNavi 제주 영업 중 33곳(신규 22곳, 폐업 4곳 제외) + WhereHalal 제주 `Tammora` 1곳 = 신규 23곳 추가(DB 총 46곳, 실노출 45곳)
  - 문화 장소 8곳(`성산일출봉`, `중문 주상절리·산방산` 추가) 및 전 식당 WGS84 좌표·Haversine 거리 기반 자동 매칭(`radius_km` + 최단 거리 보장, `distance_km` 오름차순)
  - 문화 장소 8곳 전용 WebP 사진(`src/jejuhufs/web/static/assets/spots/*.webp`) 생성 및 `demo_server.py` `/assets/spots/` 라우팅 추가
  - 둘러보기 1단계 UI를 `<details>` 2단 아코디언(**제주 둘러보기 8곳** 2열 포토 카드 그리드 / **추천 무슬림 친화 식당 45곳** 썸네일 카드 + GPS 현재 위치 기준 거리 오름차순 정렬)으로 개편

| # | 화면/뷰포트 | 발견 및 수정 결과 | 심각도 | 스크린샷 경로 |
|---|---|---|---|---|
| 1 | 모바일 라이트 둘러보기 L1 (390×844) | 1차 검수에서 `/assets/spots/` 라우트 미등록(이미지 8장 깨짐) 및 `height="450"` 속성으로 인한 세로 늘림(450px) 발견 → `demo_server.py` `/assets/spots/` 추가 및 CSS `height: auto;` 적용 후 `172×108`(16:10) 정상·깨진 이미지 0건·가로 오버플로 0px 확인 | 해결 | `/Users/taewoo/Developer/JejuHufs/.harness/scratch/qa_mob_explore_l1_v2.png` |
| 2 | 모바일 라이트 아코디언2 + GPS 정렬 (390×844) | 성산일출봉 좌표(`33.4584, 126.9425`) 모의 GPS 클릭 시 45곳이 `코코마마(800m) → 우리봉식당(850m) → 제주뚝배기(950m) → 윌라라(1.0 km) → 해촌(1.2 km)` 순으로 즉시 재정렬 확인 | 통과 | `/Users/taewoo/Developer/JejuHufs/.harness/scratch/qa_mob_explore_gps.png` |
| 3 | 모바일 라이트 성산일출봉 상세 L2 (390×844) | 16:9 히어로 이미지(`352×198`) + VisitJeju 3개 하이라이트 + 거리순 매칭 점포 7곳(썸네일·거리 배지) 정상 확인 | 통과 | `/Users/taewoo/Developer/JejuHufs/.harness/scratch/qa_mob_explore_l2_v2.png` |
| 4 | 모바일 다크(`night`) 둘러보기 L1 (390×844) | 딥 바살트 배경·글래스 테두리·카드 텍스트 대비 및 하단 플로팅 독 정상 확인 | 통과 | `/Users/taewoo/Developer/JejuHufs/.harness/scratch/qa_mob_explore_dark_v2.png` |
| 5 | 데스크톱 라이트 둘러보기 L1 (1440×900) | 중앙 셸 2열 포토 카드 그리드 균형 정상·가로 오버플로 0px·콘솔 오류 0건 | 통과 | `/Users/taewoo/Developer/JejuHufs/.harness/scratch/qa_desk_explore_l1_v2.png` |
