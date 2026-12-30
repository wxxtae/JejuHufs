# 라피끄 (رفيق · JejuHufs)

> **제주 방언(제주어) ↔ 아랍어 암미야·동남아어 무슬림 친화 식단 안전 & 양방향 소통 MVP**  
> JEJU CONNECT (한국외국어대학교 융합 프로젝트) · **신규 과금 $0 완전 무료 스택**

- 🌐 **라이브 웹 앱 (Vercel Hobby, $0)**: https://jejuhufs.vercel.app
- 🥇 **Pro 1위 모델 (HF Model Hub, $0)**: https://huggingface.co/wxxtae/jejuhufs-qwen3-4b-lora
- 🥈 **Mobile 2위 온디바이스 모델 (HF Model Hub, $0)**: https://huggingface.co/wxxtae/jejuhufs-qwen3-0.6b-onnx

---

## 1. 핵심 기능 (MVP)

1. **제주 메뉴판 스캔 & 3단계 할랄 엄격도 필터 (`Strict / Standard / Flexible`)**
   - 제주 향토음식(몸국, 멸치국수, 빙떡, 갈치조림, 보말칼국수 등)에 숨은 하람 요소(돼지 육수, 라드, 맛술, 교차오염)를 1차 신호등(빨강·노랑·초록)으로 분류
2. **3초 주방 확인 카드 & 양방향 암미야 ↔ 제주어 대화**
   - 7개 언어(걸프·이집트·레반트 아랍어 암미야, 인도네시아어, 말레이어, 영어, 한국어) RTL/LTR 완벽 대응
   - 사장님의 제주어 답변을 자체 파인튜닝 제주어 모델로 표준어 정규화 → 절(Clause) 단위 위험 분석 → 미인증 업소에 `حلال(할랄)` 과장 표기를 100% 차단하는 **Neuro-Symbolic 가드레일** 적용
3. **2-트랙 오픈소스 제주어 번역 모델 (화자 프로필 완전 분리 누수 0%)**

---

## 2. 오픈소스 제주어 번역 벤치마크 (실측 1·2위 석권)

평가셋: `data/processed/test_sealed.jsonl` (화자 프로필 229개 완전 분리 누수 0%, 200문장 — `Hard 72 / Medium 76 / Easy 52`)

| 순위 | 모델 | 파라미터 / 포맷 | **chrF++** | **sacreBLEU** | **CER (%)** | **Exact Match** | **Hard chrF++** |
|---:|---|---|---:|---:|---:|---:|---:|
| 🥇 **1위** | **JejuHufs `Qwen3-0.6B` Mobile v2** *(Data-Centric)* | **0.6B LoRA (77MB, 39분)** | **87.10** | **83.24** (+5.06) | **6.11** | **50.0%** | **77.86** (+3.28) |
| 🥈 **2위** | **JejuHufs `Qwen3-4B` Pro** (`ckpt-2000`, 0.69ep) | 4B LoRA (252MB) | **86.81** | **82.21** (+4.03) | **6.04** | **49.0%** | **77.67** (+3.09) |
| 🥉 **3위** | **JejuHufs `Qwen3-0.6B` Mobile v1** (fp16, 1ep) | 0.6B LoRA (77MB) | 85.79 | 82.08 (+3.90) | 6.66 | 47.0% | 73.56 |
| 4위 | `postcn/Jeju-Standard_Korean_Translator` | 88M 풀학습 (93만) | 85.15 | 78.18 | 6.68 | 47.0% | 74.58 |
| 5위 | `sbaru/jeju-satoru` | KoBART 124M | 83.02 | 70.91 | 8.92 | 21.5% | 72.33 |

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
