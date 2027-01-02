# JejuHufs Context (Hot Memory)

> 목표 크기: ≤ 4KB. 오래된 이력은 `.harness/archive/`로 옮긴다.

## 목표
- 대상 공모전: JEJU CONNECT (`https://jejuconnect.imweb.me`) — **라피끄 (رفيق · JejuHufs)**
- **절대 비용 규칙**: **신규 과금 $0 엄수** (유료 플랜·유료 API 금지).

## 스택·경로
- 루트: `/Users/taewoo/Developer/JejuHufs`, 검증: `bash .harness/verify.sh`
- 데이터: 화자 분리(누수 0%) `data/processed/{train_v2.jsonl,train_v2_stage2.jsonl,test_sealed.jsonl}` + 식문화 `data/food_domain/{food_train_v3.jsonl,food_test_heldout.jsonl}`
- 아키텍처: 공유 STT 1개(브라우저 `Whisper-base` / Web Speech) → 번역 2-트랙(대형 `4B` / 소형 `0.6B`) → 할랄 KB 가드레일 → 공유 TTS 1개

## 검증된 SOTA 리더보드 (누수 0%, 가드레일 OFF 순수 모델)
- 🥇 **대형 Pro (`Qwen3-4B` v2.1-food)**: 식문화 미노출 40문장 **chrF++ 87.04 / BLEU 80.49 / CER 6.32% / EM 47.5%** (`outputs/bench_food_4b_v2_1_food.json`) + 일반 봉인 200문장 **chrF++ 87.64 / BLEU 83.55 / CER 5.73% / EM 54.0% / Hard 79.85** (`outputs/bench_sealed200_4b_v2_1_food.json`, v2 대비 망각 -0.29)
- 🥈 **소형 Mobile (`Qwen3-0.6B` v2.1-food)**: 식문화 미노출 40문장 **chrF++ 56.13→83.50 (+27.37) / CER 21.32%→8.40% / 돼지핵심어 100%(20/20)** + 일반 봉인 200문장 `chrF++ 84.23 / EM 45.0%` (`outputs/mlx-qwen3-0.6b-v2_1-food`, PEFT `outputs/qwen3-0.6b-jeju-lora-v2_1-food/final_adapter`)
- 🎙️ **제주어 전용 STT (`Jeju-Whisper-small` v2)**: 정제 제주어 100클립 **CER 54.84%→32.82% (-22.02%p) / chrF++ 47.81→53.85 (+6.04)** (`outputs/bench_jeju_whisper_v2_100.json`, fp32 마스터+AMP fp16, `lr=1e-4`, 2ep)
- 기준선: `postcn` 85.15 / `sbaru/jeju-satoru` 83.02 / `4B v3-DPO`(기각: 87.54) / `Jeju-Whisper v1`(기각: `lr=1e-3` 바이트 깨짐)

## 라이브 공개 자산 ($0)
- 웹 앱 (Vercel Hobby): `https://jejuhufs.vercel.app` (양방향 7개 언어 STT/TTS + 브라우저 `Whisper-base` STT + OpenGateway Vision `/api/ocr-menu` + `/api/translate`, `/api/metrics`)
- 대형 Pro HF (`v2.1-food` 반영): `https://huggingface.co/wxxtae/jejuhufs-qwen3-4b-lora-v2`
- 소형 Mobile HF (`v2.1-food` 반영): `https://huggingface.co/wxxtae/jejuhufs-qwen3-0.6b-lora-v2`
- 브라우저 ONNX HF (`v2.1-food` `q4f16` 564MB 반영): `https://huggingface.co/wxxtae/jejuhufs-qwen3-0.6b-onnx`
- 제주어 전용 STT HF (`v2` 반영): `https://huggingface.co/wxxtae/jejuhufs-whisper-small-lora-v2`

## 추후 해야 할 것 (우선순위 순)
- 2027-01-01~02 완료: 시장 실사·지옥 QA·스플래시/AI 로딩창·서버 우선 자동 라우팅·아랍어 폰트/자간 수정(`661336d` 배포 완료).
- 2027-01-02 완료: 맥북 4B MLX 서버(`v2.1-food` + 단일 스레드 `ThreadPoolExecutor` 수정 + `caffeinate` + `cloudflared`) 라이브 기동(`1.87~2.20s` cold / `0ms` 캐시), HalalNavi 제주 33곳(신규 22곳, 폐업 4곳 제외)+WhereHalal `Tammora` 추가(DB 46곳/실노출 45곳), 문화장소 8곳(`성산일출봉`·`중문 주상절리` 추가 + 8장 WebP) Haversine 거리 매칭, 둘러보기 2단 아코디언+포토 카드뷰+GPS 현재 위치 거리순 정렬 반영 및 `verify.sh` 37/37·시각 검수 통과.
- 2027-01-02 완료: 2-모델 대화 파이프라인 경량화(순 -545줄) — 폴백 선택지 `default`/`meat_type` 2세트로 축소, `네, 들어가요` 문맥 판정 존중 및 명시 위험 4종 강제 `red` 가드레일 축소, OpenGateway `response_format: json_object`·`model_error` 관측성 추가.
- 2027-01-02 완료: 상태 색상(빨강/연한 주황/파랑)·도형 아이콘(×/△/○), 식당 상단 바 정리, `tokens.css?v=5`/`sw.js` `v6` 및 바로 묻기 `reply_options` 반영(`verify.sh` 38/38·시각 검수 통과).
- 다음: Vercel 실서버 E2E 검증 및 필요 시 `JEJU_MODEL_API_URL` 갱신.
- 참고: HF Docker Space(`cpu-basic`)는 유료(`402`)로 미배포 — 맥북 MLX 4B 서버(시연·테스트용) + 무료 브라우저 ONNX(`0.6B`) 자동 폴백 구조로 `$0` 운영.
