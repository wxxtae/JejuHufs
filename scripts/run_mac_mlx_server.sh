#!/usr/bin/env bash
# Launch local Apple Silicon MLX 4B (v2.1-food) inference server + Cloudflare Quick Tunnel
# Usage: bash scripts/run_mac_mlx_server.sh [port] [mlx_dir]
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

PORT="${1:-8780}"
MLX_DIR="${2:-$ROOT/outputs/mlx-qwen3-4b-v2_1-food}"
LOG_DIR="$ROOT/.harness/scratch/mac_server"
mkdir -p "$LOG_DIR"

echo "==> Starting JejuHufs MLX server (port=$PORT, model=$MLX_DIR)"
PYTHONPATH="$ROOT/src" caffeinate -dims \
  "$ROOT/.venv/bin/python" -m jejuhufs.web.demo_server \
  --host 127.0.0.1 \
  --port "$PORT" \
  --use-mlx \
  --mlx-dir "$MLX_DIR" \
  > "$LOG_DIR/mlx_server.log" 2>&1 &
SERVER_PID=$!

cleanup() {
  echo "==> Stopping MLX server (pid=$SERVER_PID)"
  kill "$SERVER_PID" 2>/dev/null || true
}
trap cleanup EXIT INT TERM

echo "==> Waiting for http://127.0.0.1:$PORT/health ..."
for _ in $(seq 1 120); do
  if curl -sf "http://127.0.0.1:$PORT/health" >/dev/null 2>&1; then
    echo "==> MLX server is healthy!"
    break
  fi
  if ! kill -0 "$SERVER_PID" 2>/dev/null; then
    echo "FAIL: MLX server exited early. Log:"
    cat "$LOG_DIR/mlx_server.log"
    exit 1
  fi
  sleep 1
done

echo "==> Starting Cloudflare Quick Tunnel -> http://127.0.0.1:$PORT"
exec cloudflared tunnel --url "http://127.0.0.1:$PORT"
