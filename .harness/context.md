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
- 2027-01-01 완료: 동문시장·서귀포 매일올레시장 Aside 실사 반영(실점포 9곳 신규·땅콩만두 `red` 차단), 첫 화면 액션 허브 개편, 지옥 QA(XSS·모달 잔류·다크 대비), 성능(SW v2·gzip -79.7%·Cache-Control·확장 API 캐시)·음성 STT/TTS/OCR 수명주기 하드닝(`verify.sh` 32/32 OK).
- [대기] `git push origin main` 및 `vercel --prod` 배포 재확인 후 실기기/라이브 `/api/ocr-menu` 최종 점검.
