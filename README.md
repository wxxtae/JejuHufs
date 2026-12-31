# 라피끄 (رفيق · JejuHufs)

> **제주 방언(제주어) ↔ 아랍어 암미야·동남아어 무슬림 친화 식단 안전 & 양방향 소통 MVP**  
> JEJU CONNECT (한국외국어대학교 융합 프로젝트) · **신규 과금 $0 완전 무료 스택**

- 🌐 **라이브 웹 앱 (Vercel Hobby, $0)**: https://jejuhufs.vercel.app
- 🥇 **Pro 1위 모델 (HF Model Hub, $0)**: https://huggingface.co/wxxtae/jejuhufs-qwen3-4b-lora-v2
- 🥈 **Mobile 2위 모델 (HF Model Hub, $0)**: https://huggingface.co/wxxtae/jejuhufs-qwen3-0.6b-lora-v2
- ⚡ **브라우저 온디바이스 ONNX (`v2.1-food` `q4f16`, $0)**: https://huggingface.co/wxxtae/jejuhufs-qwen3-0.6b-onnx
- 🎙️ **제주어 전용 STT (`Jeju-Whisper-small` v2, $0)**: https://huggingface.co/wxxtae/jejuhufs-whisper-small-lora-v2

---

## 1. 핵심 기능 (MVP)

1. **제주 메뉴판 사진 OCR & 3단계 할랄 엄격도 필터 (`Strict / Standard / Flexible`)**
   - OpenGateway Vision(`/api/ocr-menu`)으로 메뉴판 사진에서 한국어·제주어 메뉴명과 가격 추출
   - DB 미등록 제주어 메뉴명도 자체 파인튜닝 제주어 모델 라우터(`/api/scan-menu`)로 표준어 정규화 후, 숨은 하람 요소(돼지 육수, 라드, 맛술, 교차오염)를 1차 신호등(빨강·노랑·초록)으로 분류
2. **3초 주방 확인 카드 & 양방향 암미야 ↔ 제주어 대화**
   - 8개 언어 프로필(걸프·이집트·레반트 암미야·푸스하 아랍어, 인도네시아어, 말레이어, 영어, 한국어) RTL/LTR 대응
   - 사장님의 제주어 답변을 자체 파인튜닝 제주어 모델로 표준어 정규화 → 절(Clause) 단위 위험 분석 → 미인증 업소에 `حلال(할랄)` 과장 표기를 100% 차단하는 **Neuro-Symbolic 가드레일** + OpenGateway 자유 발화 보조 번역 적용
3. **2-트랙 오픈소스 제주어 번역 모델 + 제주어 전용 STT (화자 프로필 완전 분리 누수 0%)**

---

## 2. 오픈소스 제주어 모델 벤치마크 (실측 SOTA)

평가셋: 일반 봉인 `data/processed/test_sealed.jsonl` (화자 229명 분리 누수 0%, 200문장) + 식문화 미노출 `data/food_domain/food_test_heldout.jsonl` (40문장, 가드레일 OFF 순수 모델)

| 순위 | 모델 | 파라미터 / 포맷 | 일반 **chrF++** | 일반 **CER (%)** | 일반 **Hard** | 식문화 40 **chrF++** | 식문화 40 **CER (%)** |
|---:|---|---|---:|---:|---:|---:|---:|
| 🥇 **1위** | **JejuHufs `Qwen3-4B` Pro `v2.1-food`** | 4B LoRA | **87.64** (v2: 87.93) | **5.73** | **79.85** | **87.04** | **6.32** |
| 🥈 **2위** | **JejuHufs `Qwen3-0.6B` Mobile `v2.1-food`** | 0.6B LoRA / ONNX `q4f16` (564MB) | 84.23 (v2: 87.10) | 7.40 | 73.97 | **83.50** (+27.37) | **8.40** |
| 3위 | `postcn/Jeju-Standard_Korean_Translator` | 88M 풀학습 (93만) | 85.15 | 6.68 | 74.58 | — | — |
| 4위 | `sbaru/jeju-satoru` | KoBART 124M | 83.02 | 8.92 | 72.33 | — | — |

- **제주어 전용 STT (`Jeju-Whisper-small` v2, 정제 제주어 100클립)**: Zero-shot `CER 54.84% / chrF++ 47.81` → **LoRA v2 `CER 32.82% (-22.02%p) / chrF++ 53.85 (+6.04)`** (`outputs/bench_jeju_whisper_v2_100.json`)

상세 오류 분석·연령대/토픽별 리포트: [docs/benchmark-v1-report.md](docs/benchmark-v1-report.md)  
프로덕션 아키텍처 상세: [docs/architecture.md](docs/architecture.md)

---

## 3. 로컬 실행 및 검증

```bash
# 1) 전체 백엔드(23개 단위 테스트) + 프론트엔드 품질/RTL 게이트 검증
bash .harness/verify.sh

# 2) 로컬 웹 데모 서버 실행 (룰 폴백 모드, 의존성 $0)
PYTHONPATH=src python3 -m jejuhufs.web.demo_server --port 8765

# 3) 로컬 Apple Silicon 온디바이스 4-bit MLX 모드로 실행
PYTHONPATH=src .venv/bin/python -m jejuhufs.web.demo_server --port 8765 --use-mlx
```
