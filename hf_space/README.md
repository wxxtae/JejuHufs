---
title: JejuHufs Qwen3-0.6B Jeju Translator
emoji: 🗿
colorFrom: gray
colorTo: indigo
sdk: docker
app_port: 7860
pinned: false
license: apache-2.0
---

# JejuHufs Qwen3-0.6B Jeju Dialect Translator (Free CPU Basic)

Serves our fine-tuned `Qwen/Qwen3-0.6B` + Jeju culinary LoRA `v2.1-food` adapter (culinary heldout `chrF++ 83.50`, pork keywords `100%`, general sealed 200 `chrF++ 84.23`) as a zero-cost (`$0`) HTTP API for the Rafiq (`رفيق`) Vercel app.

- `GET /health`: readiness & adapter status
- `POST /translate`: `{"text": "<jeju dialect>"}` -> `{"standard": "<standard korean>", "source": "hf_space_qwen3_0.6b"}`
