# Colab T4 SSH 초경량 제주어 LoRA 학습 & 벤치마크 가이드

> 목표: 스마트폰 온디바이스 실행 가능한 초경량 제주어 번역 모델(`Qwen3-0.6B` ~400MB Q4 / `Qwen3-1.7B` ~1.0GB Q4)으로 기존 오픈소스(`sbaru/jeju-satoru`, `postcn`)를 정량 벤치마크로 압도

## 1. 데이터셋 업로드 (로컬 → Colab)
로컬에서 생성된 `data/processed/` (`train.jsonl`, `val.jsonl`, `test_sealed.jsonl`, `stats.json`)를 Colab SSH로 전송합니다.
```bash
# 예시 (Colab SSH 접속 정보에 맞게 수정)
scp -r data/processed/ colab:/content/JejuHufs/data/
```

## 2. Colab T4 환경 설치 (최초 1회)
```bash
cd /content/JejuHufs
pip install -q --upgrade pip
pip install -q "unsloth[colab-new]" datasets trl sacrebleu huggingface_hub peft sentencepiece
```

## 3. 기준선(Baseline) 벤치마크 먼저 측정 (동일 봉인 평가셋)
```bash
export PYTHONPATH=/content/JejuHufs/src

# 1) sbaru/jeju-satoru (KoBART 124M)
python3 -m jejuhufs.eval.benchmark \
  --test-file data/processed/test_sealed.jsonl \
  --model-id sbaru/jeju-satoru \
  --model-type seq2seq \
  --out-json outputs/bench_satoru.json

# 2) postcn/Jeju-Standard_Korean_Translator (88M)
python3 -m jejuhufs.eval.benchmark \
  --test-file data/processed/test_sealed.jsonl \
  --model-id postcn/Jeju-Standard_Korean_Translator \
  --model-type postcn \
  --out-json outputs/bench_postcn.json

# 3) Qwen3-1.7B Zero-shot (학습 전 기준선)
python3 -m jejuhufs.eval.benchmark \
  --test-file data/processed/test_sealed.jsonl \
  --model-id Qwen/Qwen3-1.7B \
  --model-type qwen_chat \
  --out-json outputs/bench_qwen3_1.7b_zeroshot.json
```

## 4. 2-트랙 초경량 + 상용 Pro LoRA 학습 (Colab 무료 T4, 자동 이어학습)

### Track A (Mobile / 온디바이스): `Qwen3-0.6B` (Q4 GGUF ~400MB, 스마트폰 구동)
```bash
python3 -m jejuhufs.train.train_qlora \
  --base-model Qwen/Qwen3-0.6B \
  --train-file data/processed/train.jsonl \
  --val-file data/processed/val.jsonl \
  --output-dir outputs/qwen3-0.6b-jeju-lora \
  --batch-size 16 --grad-accum 2 --epochs 2 \
  --resume --export-gguf q4_k_m
```
*(정확도 우선 온디바이스 옵션: `--base-model Qwen/Qwen3-1.7B --batch-size 8 --grad-accum 4`, Q4 GGUF ~1.0GB)*

### Track B (Server / 상용 서비스 Pro): `Qwen3-4B` (권장) 또는 `Qwen3-8B`
```bash
# 4B (Colab 무료 T4 15GB 최적 밸런스, Apache 2.0)
python3 -m jejuhufs.train.train_qlora \
  --base-model Qwen/Qwen3-4B \
  --train-file data/processed/train.jsonl \
  --val-file data/processed/val.jsonl \
  --output-dir outputs/qwen3-4b-jeju-lora \
  --batch-size 4 --grad-accum 8 --epochs 2 \
  --resume --export-gguf q4_k_m

# 8B (최고 정확도 지향, T4 15GB에서 batch=2/grad_accum=16)
python3 -m jejuhufs.train.train_qlora \
  --base-model Qwen/Qwen3-8B \
  --train-file data/processed/train.jsonl \
  --val-file data/processed/val.jsonl \
  --output-dir outputs/qwen3-8b-jeju-lora \
  --batch-size 2 --grad-accum 16 --epochs 2 \
  --resume
```
- Colab 무료 세션이 끊기면 같은 명령(`--resume`)을 다시 실행하면 최신 `checkpoint-*`에서 자동 이어학습됩니다.
- `--push-to-hub <your-hf-id>/jeju-qwen3-4b-lora`를 붙이면 학습 직후 Hugging Face Hub에 자동 백업됩니다.

## 5. 학습 후 동일 봉인 평가셋 검증 (파레토 리더보드 완성)
```bash
python3 -m jejuhufs.eval.benchmark \
  --test-file data/processed/test_sealed.jsonl \
  --model-id Qwen/Qwen3-0.6B \
  --adapter-path outputs/qwen3-0.6b-jeju-lora/final_adapter \
  --model-type qwen_chat \
  --out-json outputs/bench_qwen3_0.6b_lora.json

python3 -m jejuhufs.eval.benchmark \
  --test-file data/processed/test_sealed.jsonl \
  --model-id Qwen/Qwen3-4B \
  --adapter-path outputs/qwen3-4b-jeju-lora/final_adapter \
  --model-type qwen_chat \
  --out-json outputs/bench_qwen3_4b_lora.json
```
