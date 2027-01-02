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
- 2027-01-01 완료: 동문시장·서귀포 매일올레시장 Aside 실사 반영(실점포 9곳·땅콩만두 `red`), 첫 화면 액션 허브, 지옥 QA(XSS·모달 잔류·`"빼고는 못"` `red` 차단), 성능(SW v2·gzip -79.7%), 브라우저 ONNX 재방문 자동 로드 반영.
- 2027-01-02 완료: '둘러보기' 3단계 정보 구조 개편 + PAG 편파 분리 QA(Steelman/Red-Team) 결함 수정(Eat 답변 가로채기, `sunok`/`olle_galchi` 질문 버튼 누락, 로딩/오류/레이스 가드, `vendor.pitch` 원문 유지, RTL `<bdi>`·아이콘 미러링, `isSafeHttpUrl`), `verify.sh` 32/32·E2E·시각 검수 통과.
- 2027-01-02 완료: 첫 진입 브랜드 스플래시(하르방 로고+`RAFIQ`, 초기 API 3종 병렬 프리로드) + 음성/텍스트/스캔 단계별 AI 분석 로딩창(`#aiLoadingOverlay`, 5언어권·RTL) + `/api/metrics` 기반 서버 우선/온디바이스 자동 라우팅 구현 및 시각·E2E 검수 통과.
- 2027-01-02 완료: 둘러보기 4개 장소(동문·올레·해녀·만장굴)에 공식 사이트 기반 정제 역사·이야기(`heritage` 3항목+출처) 및 전 장소 공식 방문 정보(`details`) 반영, `verify.sh` 33/33·시각 검수 통과.
- 참고: HF Docker Space(`cpu-basic`)는 `402 Payment Required`(PRO 필요)로 `$0` 규칙상 미배포 — 무료 브라우저 ONNX(`wxxtae/jejuhufs-qwen3-0.6b-onnx`) + OpenGateway 조합으로 라이브 운영.
