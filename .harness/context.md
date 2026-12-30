# JejuHufs Context (Hot Memory)

> 목표 크기: ≤ 4KB. 오래된 이력은 `.harness/archive/`로 옮긴다.

## 목표
- 대상 공모전: JEJU CONNECT (`https://jejuconnect.imweb.me`) — **라피끄 (رفيق · JejuHufs)**
- **절대 비용 규칙**: **신규 과금 $0 엄수** (유료 플랜·유료 API 금지).

## 스택·경로
- 루트: `/Users/taewoo/Developer/JejuHufs`, 검증: `bash .harness/verify.sh`
- 데이터: 화자 프로필 완전 분리(누수 0%) — `data/processed/{train_v2.jsonl,train_v2_stage2.jsonl,val.jsonl,test_sealed.jsonl,jeju_lexicon.json}`
- 핵심 모듈: `src/jejuhufs/train/train_qlora.py`, `src/jejuhufs/domain/translator_router.py`, `src/jejuhufs/web/demo_server.py`

## 최종 봉인 평가셋(200문장, 누수 0%) SOTA 리더보드
- 🥇 **JejuHufs `Qwen3-4B` v2 (Stage-2 SFT, 1h11m)**: **chrF++ 87.93 / BLEU 84.10 / CER 5.60% / EM 54.5% / Hard 79.91 / 60대+ 80.27 / 여행지 91.39** (`outputs/bench_qwen3_4b_v2_200.json`)
- 🥈 **JejuHufs `Qwen3-4B` v3-DPO (On-Policy RL, 28m, 기각)**: chrF++ 87.54 / BLEU 83.21 / CER 5.83% / EM 53.5% / **Hard 79.98** / 미번역 1.5% (`under_translated` 절반 감소·Hard 최고이나 Easy 과교정으로 전체 -0.39 → v2 유지)
- 🥉 **JejuHufs `Qwen3-0.6B` v2.1-food (Stage-3 식문화 MLX 4-bit, 10m)**: **식문화 미노출 40문장 `chrF++ 56.13→83.50 (+27.37) / CER 21.32%→8.40% / EM 2.5%→32.5%`**, 일반 봉인 200문장 `chrF++ 84.23 / EM 45.0%` (`outputs/mlx-qwen3-0.6b-v2_1-food`)
- **JejuHufs `Qwen3-0.6B` v2 (Mobile fp16, 39m)**: **chrF++ 87.10 / BLEU 83.24 / CER 6.11% / EM 50.0% / Hard 77.86 / 60대+ 76.75 / 여행지 90.09** (`outputs/bench_qwen3_0.6b_v2_200.json`, MLX 4-bit `outputs/mlx-qwen3-0.6b-colab-v2`)
- 🥉 **JejuHufs `Qwen3-4B` v1 (`ckpt-2000`)**: chrF++ 86.81 / BLEU 82.21 / CER 6.04% / EM 49.0% / Hard 77.67
- `postcn/Jeju-Standard_Korean_Translator` (88M): chrF++ 85.15 / BLEU 78.18 / CER 6.68% / EM 47.0% / Hard 74.58
- `sbaru/jeju-satoru` (KoBART 124M): chrF++ 83.02 / BLEU 70.91 / CER 8.92% / EM 21.5%

## 라이브 공개 ($0)
- 웹 앱 (Vercel Hobby): `https://jejuhufs.vercel.app` (`/health`, `/api/meta`, `/api/translate`, `/api/metrics`)
- Pro v2 #1: `https://huggingface.co/wxxtae/jejuhufs-qwen3-4b-lora-v2`
- Mobile v2 #2: `https://huggingface.co/wxxtae/jejuhufs-qwen3-0.6b-lora-v2`
- Pro v1 / Browser ONNX: `wxxtae/jejuhufs-qwen3-4b-lora`, `wxxtae/jejuhufs-qwen3-0.6b-onnx`

## Colab / Drive
- Drive `MyDrive/JejuHufs`: `1i82NP7vIAyObvfFTmQp2WDyjyvLx7bDF`
- 로컬 Colab CLI: `/Users/taewoo/.local/bin/colab` (`colab new -s <name> --gpu T4`)

## 열린 과제
- `Jeju-Whisper-small` v1 실측(`jp1924/JejuSpeech` 2,500발화, 11분): Zero-shot `CER 74.93%` → LoRA v1 `CER 52.50%` (`-22.43%p`, `outputs/bench_jeju_whisper_100.json`). v2는 `&name&` 노이즈 필터 + `lr=2e-4`로 바이트 깨짐(``) 제거 후 HF/ONNX 공개 예정.
- 0.6B v2 브라우저 ONNX(q4f16) 재변환 및 `wxxtae/jejuhufs-qwen3-0.6b-onnx` 갱신
- (2026-12-30 완료) 모바일 99% 친화 제주석 기본 UI/UX + 3초 카드 탭 + PWA(`manifest.webmanifest`, `sw.js`) 재설계 및 `verify.sh` + 390px/1440px 시각 검수 완료(`.harness/research/20261230-visual-mobile-ux-redesign.md`)
