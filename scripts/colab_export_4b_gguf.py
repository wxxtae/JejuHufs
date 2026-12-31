"""Merge Qwen3-4B + JejuHufs v2.1-food LoRA, quantize to GGUF Q4_K_M, and benchmark 2-vCPU speed on Colab."""

from __future__ import annotations

import gc
import glob
import json
import os
import shutil
import subprocess
import time
import urllib.request

BASE = "Qwen/Qwen3-4B"
ADAPTER = "wxxtae/jejuhufs-qwen3-4b-lora-v2"
MERGED = "/content/merged_4b"
F16_GGUF = "/content/qwen3-4b-jeju-f16.gguf"
Q4_GGUF = "/content/qwen3-4b-jeju-v2_1-food-q4_k_m.gguf"

SYSTEM_PROMPT = (
    "당신은 제주어(제주 방언)를 자연스러운 표준 한국어로 번역하는 전문가입니다. "
    "의미와 어조를 정확히 유지하고 번역문만 출력하세요."
)
SAMPLES = [
    "돗고기 안 들엄수다, 멸치 국물만 놩 끓염수다.",
    "철판에 돗지름 안 찌지고 식용유만 씀수다.",
    "갈치조림 양념에 맛술 쪼끔 들어가긴 햄수다.",
    "이 집은 구살이랑 깅이만 놩 끓이난 돗고기 걱정 안 해도 뒈염수다.",
    "혼저 옵서, 빙떡 방금 지져신디 먹어보쿠과?",
    "몸국은 돗뼈 고완 끓이는 거난 드시면 안 뒈염수다.",
    "고등어는 돗고기 굽던 불판 말고 따로 구워 드림수다.",
    "아까 그 손님은 돔베고기랑 수애 시켜서 먹어수다.",
    "둠비찌개",
]


def run(cmd: str) -> None:
    print(">>>", cmd, flush=True)
    subprocess.run(cmd, shell=True, check=True)


def ensure_llama_bins() -> tuple[str, str]:
    qbins = glob.glob("/content/llama_bin/**/llama-quantize", recursive=True)
    sbins = glob.glob("/content/llama_bin/**/llama-server", recursive=True)
    if qbins and sbins:
        return qbins[0], sbins[0]

    req = urllib.request.Request(
        "https://api.github.com/repos/ggml-org/llama.cpp/releases/latest",
        headers={"User-Agent": "jejuhufs"},
    )
    rel = json.loads(urllib.request.urlopen(req).read().decode())
    names = [a["name"] for a in rel.get("assets", [])]
    print("Available ubuntu assets:", [n for n in names if "ubuntu" in n.lower()], flush=True)
    candidates = [
        a
        for a in rel.get("assets", [])
        if "ubuntu" in a["name"].lower()
        and "x64" in a["name"].lower()
        and not any(g in a["name"].lower() for g in ("vulkan", "rocm", "sycl", "opencl", "cuda", "kompute"))
        and (a["name"].endswith(".tar.gz") or a["name"].endswith(".zip"))
    ]
    if candidates:
        asset = candidates[0]
        print("Downloading llama.cpp binary:", asset["name"], flush=True)
        pkg_path = "/content/" + asset["name"]
        urllib.request.urlretrieve(asset["browser_download_url"], pkg_path)
        os.makedirs("/content/llama_bin", exist_ok=True)
        if pkg_path.endswith(".tar.gz"):
            run(f"tar -xzf {pkg_path} -C /content/llama_bin")
        else:
            run(f"unzip -q -o {pkg_path} -d /content/llama_bin")
        qbins = glob.glob("/content/llama_bin/**/llama-quantize", recursive=True)
        sbins = glob.glob("/content/llama_bin/**/llama-server", recursive=True)
        if qbins and sbins:
            return qbins[0], sbins[0]

    # Fallback: quick cmake build of just llama-quantize and llama-server
    run(
        "cmake -S /content/llama.cpp -B /content/llama_build -DLLAMA_CURL=OFF -DGGML_NATIVE=OFF "
        "&& cmake --build /content/llama_build --target llama-quantize llama-server -j $(nproc)"
    )
    return "/content/llama_build/bin/llama-quantize", "/content/llama_build/bin/llama-server"


def main() -> None:
    if not os.path.exists(Q4_GGUF):
        if not os.path.exists(f"{MERGED}/config.json"):
            import torch
            from peft import PeftModel
            from transformers import AutoModelForCausalLM, AutoTokenizer

            tok = AutoTokenizer.from_pretrained(BASE)
            base = AutoModelForCausalLM.from_pretrained(BASE, dtype=torch.float16, low_cpu_mem_usage=True)
            model = PeftModel.from_pretrained(base, ADAPTER)
            model = model.merge_and_unload()
            model.save_pretrained(MERGED, safe_serialization=True, max_shard_size="2GB")
            tok.save_pretrained(MERGED)
            del model, base
            gc.collect()

        if not os.path.exists("/content/llama.cpp"):
            run("git clone --depth 1 https://github.com/ggml-org/llama.cpp /content/llama.cpp")

        qbin, sbin = ensure_llama_bins()
        qdir = os.path.dirname(qbin)
        if not os.path.exists(F16_GGUF):
            run(f"python3 /content/llama.cpp/convert_hf_to_gguf.py {MERGED} --outtype f16 --outfile {F16_GGUF}")
        run(f"LD_LIBRARY_PATH={qdir} {qbin} {F16_GGUF} {Q4_GGUF} Q4_K_M")
        shutil.rmtree(MERGED, ignore_errors=True)
        if os.path.exists(F16_GGUF):
            os.remove(F16_GGUF)
    else:
        _, sbin = ensure_llama_bins()

    run(f"ls -lh {Q4_GGUF}")

    # Benchmark 2-vCPU (matching HF Space Free CPU Basic) via llama-server
    sdir = os.path.dirname(sbin)
    env = os.environ.copy()
    env["LD_LIBRARY_PATH"] = sdir + ":" + env.get("LD_LIBRARY_PATH", "")
    proc = subprocess.Popen(
        [sbin, "-m", Q4_GGUF, "-t", "2", "-c", "512", "--host", "127.0.0.1", "--port", "8089", "--reasoning-budget", "0"],
        env=env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    try:
        for _ in range(60):
            try:
                urllib.request.urlopen("http://127.0.0.1:8089/health", timeout=2)
                break
            except Exception:
                time.sleep(1)
        print("\n=== Qwen3-4B v2.1-food GGUF Q4_K_M (2-vCPU benchmark) ===", flush=True)
        times = []
        for s in SAMPLES:
            payload = json.dumps(
                {
                    "messages": [
                        {"role": "system", "content": SYSTEM_PROMPT},
                        {"role": "user", "content": s},
                    ],
                    "temperature": 0.0,
                    "max_tokens": 64,
                }
            ).encode("utf-8")
            req = urllib.request.Request(
                "http://127.0.0.1:8089/v1/chat/completions",
                data=payload,
                headers={"Content-Type": "application/json"},
            )
            t0 = time.perf_counter()
            with urllib.request.urlopen(req, timeout=60) as r:
                data = json.loads(r.read().decode("utf-8"))
            dt = (time.perf_counter() - t0) * 1000
            times.append(dt)
            out = data["choices"][0]["message"]["content"].strip()
            print(f"[{dt:6.1f}ms] IN : {s}", flush=True)
            print(f"          OUT: {out}", flush=True)
        print(f"AVG (excluding 1st warmup): {sum(times[1:]) / max(1, len(times)-1):.1f}ms", flush=True)
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except Exception:
            proc.kill()


if __name__ == "__main__":
    main()
