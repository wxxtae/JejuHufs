# 라피끄 (رفيق · JejuHufs) 프로덕션 아키텍처 ($0 무과금 스택)

> 최종 갱신: 2026-12-30  
> 라이브 서비스: `https://jejuhufs.vercel.app`  
> 오픈소스 온디바이스 모델: `https://huggingface.co/wxxtae/jejuhufs-qwen3-0.6b-onnx`

---

## 1. 핵심 설계 철학: Neuro-Symbolic Guardrail + $0 3계층 하이브리드

무슬림 관광객이 제주 향토음식점에서 겪는 **언어 장벽(제주어 ↔ 아랍어 암미야·동남아어)**과 **종교적 식단 위험(숨은 돼지 육수·라드·맛술·교차오염)**을 해결하되, **할랄 판정의 안전성은 100% 결정론적 규칙이 통제**하고 **언어 장벽 돌파는 자체 1·2위 파인튜닝 제주어 모델이 담당**하는 분리 구조입니다.

```mermaid
flowchart TD
    U["사용자 (무슬림 관광객 / 제주 식당 사장님)"] --> FE["Web App (app.html · RTL/LTR 7개 언어)"]

    subgraph CLIENT["클라이언트 (옵트인 온디바이스 · $0)"]
        FE --> ONNX["Transformers.js WebGPU/WASM\nwxxtae/jejuhufs-qwen3-0.6b-onnx (564MB q4f16)"]
    end

    subgraph VERCEL["Vercel Hobby Serverless ($0 · api/index.py)"]
        FE --> API["demo_server.py\n/api/scan-menu · /api/dialogue · /api/evaluate · /api/meta"]
        API --> RC["RemoteJejuTranslator\n(In-Memory LRU Cache 256건)"]
        API --> DE["Neuro-Symbolic Core\nhalal_kb.py · dialogue_engine.py · rafiq_guide.py"]
    end

    subgraph HFSPACE["HF Space Free CPU Basic ($0 · hf_space/app.py)"]
        RC -->|"Cache Miss"| HFS["FastAPI + Qwen3-0.6B LoRA (merged)\nDynamic INT8 + Lock + LRU Cache 512건"]
    end

    DE -->|"미인증 حلال 과장 차단\n절(Clause) 단위 위험 판정"| FE
```

---

## 2. 제주어 추론 3단 폴백 체인 (무중단 $0 가용성)

1. **Tier 1 — 클라이언트 온디바이스 (옵트인)**: 브라우저 `Transformers.js` + HF Model Hub 무료 CDN(`model_q4f16.onnx`, 564MB). 서버 연산비 $0, 오프라인/산간 지역 대응.
2. **Tier 2 — HF Space Free CPU API (`hf_space/app.py`)**: `Qwen/Qwen3-0.6B` + 자체 LoRA 병합본을 **Dynamic INT8 양자화 + 2-vCPU 스레드 락 + 512건 LRU 캐시**로 서빙. Vercel `RemoteJejuTranslator`에도 256건 LRU 캐시를 이중 배치해 반복 문장 `0ms` 응답.
3. **Tier 3 — 결정론적 룰 폴백 (`normalize_jeju_text_rule`)**: 네트워크 장애나 Space 콜드스타트 타임아웃 시에도 응답 중단 없이 최장 일치 어휘/어미 정규화 수행.

---

## 3. 자체 2-트랙 오픈소스 제주어 모델 패밀리 (봉인 평가셋 실측)

- **평가셋**: 화자 프로필 229개 완전 분리(누수 0%), `data/processed/test_sealed.jsonl` (200문장: Hard 72 / Medium 76 / Easy 52)
- **학습 데이터**: `Junhoee/Jeju-Standard-Translation` 942,292행 중 전사 노이즈(`-논-`, `#`, `&...&`) 13,934건 제거 → 정제 817,816쌍에서 난이도 층화 100,000 레코드

| 순위 | 모델 | 용도 / 포맷 | chrF++ | sacreBLEU | CER (%) | EM (%) | Hard chrF++ |
|---:|---|---|---:|---:|---:|---:|---:|
| 🥇 **1위** | **JejuHufs `Qwen3-4B` Pro** (`ckpt-2000`, 0.69ep) | 서버 고품질 엔진 · 0.6B v2 지식 증류 교사 모델 | **86.81** | **82.21** | **6.04** | **49.0** | **77.67** |
| 🥈 **2위** | **JejuHufs `Qwen3-0.6B` Mobile** (fp16, 1ep) | HF Space 상시 서빙 · 경량 API | **85.79** | **82.08** | **6.66** | **47.0** | 73.56 |
| 🥉 3위 | `postcn/Jeju-Standard_Korean_Translator` (88M) | 기존 오픈소스 1등 기준선 | 85.15 | 78.18 | 6.68 | 47.0 | 74.58 |
| 4위 | **JejuHufs `Qwen3-0.6B` MLX-4bit** (총 389.5MB) | 로컬 Apple Silicon / 모바일 온디바이스 | 84.93 | 80.47 | 7.40 | 45.0 | 73.97 |

---

## 4. 핵심 도메인 모듈 및 검증 게이트

- **`src/jejuhufs/domain/halal_kb.py`**: 3단계 할랄 엄격도(Strict / Standard / Flexible), 제주 향토음식 숨은 하람 DB, 미인증 `حلال` 과장 금지 가드레일
- **`src/jejuhufs/domain/dialogue_engine.py`**: 메뉴판 스캔 → 3초 주방 확인 카드 → 절(Clause) 단위 혼합 답변 분석 및 7개 언어(걸프·이집트·레반트 암미야, 인니, 말레이, 영, 한) 양방향 대화
- **`src/jejuhufs/web/demo_server.py` & `api/index.py`**: Python 표준 라이브러리 기반 무의존성 HTTP 서버 + Vercel Serverless 어댑터
- **자동 검증 게이트 (`.harness/verify.sh`, `.harness/verify-fe.sh`)**:
  - Python `py_compile` + `unittest` (할랄 가드레일·대화 엔진·캐시·어휘 사전·데이터셋 누수 0%·평가 지표)
  - 프론트엔드 `impeccable` 대비/안티슬롭 게이트 + `sloplint` + RTL 도메인 가드레일
