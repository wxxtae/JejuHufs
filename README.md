# 라피끄 (رفيق · JejuHufs)

> **제주어(제주 방언) ↔ 아랍어 암미야·동남아어 무슬림 친화 식단 안전 & 양방향 소통 웹 앱**  
> JEJU CONNECT (한국외국어대학교 융합 프로젝트) · **신규 과금 `$0` 완전 무료 스택**

라피끄(رفيق, 아랍어로 *동반자*)는 무슬림 관광객이 제주 향토음식점과 전통시장에서 겪는 **제주어 언어 장벽**과 **숨은 하람 재료(돼지 육수·라드·맛술·교차오염) 위험**을 해결하기 위해 만든 모바일 우선 웹 서비스입니다.

| 리소스 | 설명 | 링크 |
|---|---|---|
| **라이브 웹 앱** | Vercel Hobby 배포 (8개 언어 RTL/LTR) | [jejuhufs.vercel.app](https://jejuhufs.vercel.app) |
| **Pro 번역 모델 (1위)** | `Qwen3-4B` LoRA (`v2.1-food`) | [wxxtae/jejuhufs-qwen3-4b-lora-v2](https://huggingface.co/wxxtae/jejuhufs-qwen3-4b-lora-v2) |
| **Mobile 번역 모델 (2위)** | `Qwen3-0.6B` LoRA (`v2.1-food`) | [wxxtae/jejuhufs-qwen3-0.6b-lora-v2](https://huggingface.co/wxxtae/jejuhufs-qwen3-0.6b-lora-v2) |
| **브라우저 ONNX 모델** | `Qwen3-0.6B` `q4f16` (564MB, 온디바이스) | [wxxtae/jejuhufs-qwen3-0.6b-onnx](https://huggingface.co/wxxtae/jejuhufs-qwen3-0.6b-onnx) |
| **제주어 전용 STT** | `Jeju-Whisper-small` LoRA (`v2`) | [wxxtae/jejuhufs-whisper-small-lora-v2](https://huggingface.co/wxxtae/jejuhufs-whisper-small-lora-v2) |

---

## 주요 기능

### 1. 메뉴판 사진 OCR & 3단계 할랄 엄격도 필터
- 메뉴판 사진을 업로드하면 Vision OCR(`/api/ocr-menu`)으로 한국어·제주어 메뉴명과 가격을 추출합니다.
- DB에 없는 제주어 메뉴명도 자체 파인튜닝 제주어 모델(`/api/scan-menu`)로 표준어 정규화한 뒤, 숨은 하람 요소를 검사해 **3단계 엄격도(`Strict` / `Standard` / `Flexible`)** 기준으로 상태를 분류합니다.

### 2. 3초 주방 확인 카드 & 8개 언어 양방향 대화
- *"할랄인가요?"* 같은 추상적 질문 대신, 메뉴별 핵심 의심 원재료(예: 멸치국수의 돼지 육수 혼용, 빙떡의 돼지기름 사용)를 현지 사장님에게 바로 물을 수 있는 확인 카드를 제공합니다.
- **8개 언어 프로필** 지원(RTL/LTR 자동 전환): 걸프·이집트·레반트 암미야, 푸스하(표준 아랍어), 인도네시아어, 말레이어, 영어, 한국어.
- 사장님의 제주어 답변을 자체 제주어 모델로 표준어 정규화하고, **절(Clause) 단위 위험 분석**과 **Neuro-Symbolic 가드레일**을 적용해 미인증 업소에 `حلال`(할랄) 과장 표기가 출력되는 것을 100% 차단합니다.

### 3. 제주 둘러보기 (Explore)
- 제주 대표 문화유산·관광 명소 **8곳**과 무슬림 친화·할랄 참고 식당 **45곳**을 8개 언어로 탐색할 수 있습니다.
- 현재 위치(GPS) 기반 거리순 정렬, 명소별 인근 식당 매칭, 구글 지도 연결 및 주소 복사 기능을 제공합니다.

---

## 오픈소스 제주어 모델 벤치마크

모든 평가는 **화자 프로필 완전 분리(누수 0%)** 및 **가드레일 OFF 순수 모델** 조건에서 실측했습니다.

- **일반 봉인 평가셋**: `data/processed/test_sealed.jsonl` (화자 229명 분리, 200문장)
- **식문화 미노출 평가셋**: `data/food_domain/food_test_heldout.jsonl` (식당 발화 40문장)

| 순위 | 모델 | 포맷 / 크기 | 일반 chrF++ | 일반 CER (%) | 일반 Hard | 식문화 40 chrF++ | 식문화 40 CER (%) |
|---:|---|---|---:|---:|---:|---:|---:|
| 1 | **JejuHufs `Qwen3-4B` Pro `v2.1-food`** | 4B LoRA | **87.64** (`v2`: 87.93) | **5.73** | **79.85** | **87.04** | **6.32** |
| 2 | **JejuHufs `Qwen3-0.6B` Mobile `v2.1-food`** | 0.6B LoRA / ONNX `q4f16` (564MB) | 84.23 (`v2`: 87.10) | 7.40 | 73.97 | **83.50** (+27.37) | **8.40** |
| 3 | `postcn/Jeju-Standard_Korean_Translator` | 88M 풀학습 | 85.15 | 6.68 | 74.58 | — | — |
| 4 | `sbaru/jeju-satoru` | KoBART 124M | 83.02 | 8.92 | 72.33 | — | — |

- **제주어 전용 STT (`Jeju-Whisper-small` v2, 정제 제주어 100클립)**: Zero-shot `CER 54.84% / chrF++ 47.81` → LoRA v2 **`CER 32.82% (-22.02%p) / chrF++ 53.85 (+6.04)`** (`outputs/bench_jeju_whisper_v2_100.json`)

---

## 아키텍처

할랄 안전성 판정은 결정론적 규칙(Symbolic Guardrail)이 통제하고, 제주어 해독은 자체 파인튜닝 모델이, 메뉴판 OCR과 자유 발화 보조 번역은 OpenGateway가 담당하는 하이브리드 구조입니다.

```mermaid
flowchart LR
    U["사용자\n(관광객 / 사장님)"] --> FE["Web App\n(RTL/LTR 8개 언어 · PWA)"]
    FE --> API["Vercel Serverless / Local Server\n(demo_server.py · api/index.py)"]
    FE -. "옵트인 온디바이스" .-> ONNX["Browser ONNX\nQwen3-0.6B q4f16"]
    API --> TR["JejuTranslatorRouter\n(원격 MLX 4B → ONNX → 룰 폴백)"]
    API --> OG["OpenGateway\n(메뉴판 Vision OCR · 보조 번역)"]
    API --> KB["Neuro-Symbolic Core\nhalal_kb · dialogue_engine · rafiq_guide"]
    KB --> FE
```

---

## 프로젝트 구조

```text
JejuHufs/
├── api/                     # Vercel Serverless 진입점 (index.py)
├── src/jejuhufs/
│   ├── domain/              # 할랄 KB, 대화 엔진, 제주어 번역 라우터, 둘러보기·식당 데이터
│   ├── web/                 # 표준 라이브러리 HTTP 서버 및 정적 프론트엔드(static/)
│   ├── data/                # 화자 분리 데이터셋·식문화 도메인·어휘 사전 생성 스크립트
│   ├── train/               # QLoRA / MLX 학습 및 어댑터 변환 스크립트
│   └── eval/                # chrF++/CER/BLEU 벤치마크 및 오류 분석
├── tests/                   # 백엔드·가드레일·라우터·데이터셋 단위 테스트 (38건)
├── scripts/                 # 학습·벤치마크·변환 보조 스크립트
├── docs/                    # 아키텍처, 벤치마크 리포트, 사업계획서 및 브리프
├── hf_space/                # 선택적 CPU 추론 서버 템플릿
└── .harness/                # 자동 검증 게이트 (verify.sh, verify-fe.sh)
```

---

## 로컬 실행 및 검증

런타임 웹 서버는 Python 표준 라이브러리(Python 3.11+)만으로 동작합니다.

```bash
# 1. 전체 검증 게이트 실행 (py_compile + 38개 단위 테스트 + 프론트엔드 품질/RTL 게이트)
bash .harness/verify.sh

# 2. 로컬 웹 서버 실행 (룰 폴백 모드, 추가 의존성 없음)
PYTHONPATH=src python3 -m jejuhufs.web.demo_server --port 8765

# 3. Apple Silicon 온디바이스 4-bit MLX 모드로 실행
PYTHONPATH=src .venv/bin/python -m jejuhufs.web.demo_server --port 8765 --use-mlx
```

### 주요 API 엔드포인트

| Method | Path | 역할 |
|---|---|---|
| `GET` | `/api/meta`, `/api/menu-boards`, `/api/extensions`, `/api/vendor-guide`, `/api/metrics` | 언어 프로필, 샘플 메뉴판, 둘러보기·식당 DB, 벤치마크·텔레메트리 조회 |
| `POST` | `/api/ocr-menu` | 메뉴판 이미지 Vision OCR 및 메뉴 항목 추출 |
| `POST` | `/api/scan-menu` | 메뉴 항목 표준어 정규화 및 3단계 할랄 상태 분류 |
| `POST` | `/api/dialogue` | 관광객 ↔ 사장님 양방향 대화, 절 단위 위험 판정 및 가드레일 적용 |
| `POST` | `/api/translate` | 제주어 ↔ 표준어 및 다국어 보조 번역 |

---

## 관련 문서

- [PRODUCT.md](PRODUCT.md) — 제품 핵심 흐름 및 방향성
- [DESIGN.md](DESIGN.md) — UI 디자인 원칙 및 시각 가이드
- [docs/architecture.md](docs/architecture.md) — 프로덕션 아키텍처 상세
- [docs/benchmark-v1-report.md](docs/benchmark-v1-report.md) — 벤치마크 상세 오류 분석 리포트
- [CONTRIBUTING.md](CONTRIBUTING.md) — 기여 및 개발 가이드
