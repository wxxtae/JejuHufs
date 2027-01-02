#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

echo "==> py_compile check"
python3 -m py_compile \
  api/index.py \
  hf_space/app.py \
  scripts/deploy_hf_space.py \
  src/jejuhufs/__init__.py \
  src/jejuhufs/data/prepare_dataset.py \
  src/jejuhufs/data/build_lexicon.py \
  src/jejuhufs/data/build_food_v2.py \
  src/jejuhufs/domain/__init__.py \
  src/jejuhufs/domain/halal_kb.py \
  src/jejuhufs/domain/dialogue_engine.py \
  src/jejuhufs/domain/reference_vendors.py \
  src/jejuhufs/domain/rafiq_guide.py \
  src/jejuhufs/web/__init__.py \
  src/jejuhufs/web/demo_server.py \
  src/jejuhufs/eval/metrics.py \
  src/jejuhufs/eval/benchmark.py \
  src/jejuhufs/eval/error_analysis.py \
  src/jejuhufs/domain/translator_router.py \
  src/jejuhufs/train/train_qlora.py \
  src/jejuhufs/train/train_mlx.py \
  src/jejuhufs/train/peft_to_mlx.py

echo "==> unittest check"
PYTHONPATH=src python3 -m unittest discover -s tests -v

echo "==> frontend quality gate"
bash "$ROOT/.harness/verify-fe.sh"

echo "VERIFY OK: JejuHufs"
