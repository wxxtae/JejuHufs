# JejuHufs Mistake Checklist (Hot Memory)

> 목표 크기: ≤ 2.5KB. 반복되는 실수만 짧게 남긴다.

- **절대 규칙 ($0 엄수 · DeepSeek 예외)**: 신규 유료 플랜·유료 플러그인(예: Mobbin 유료)·신규 과금 API·무료 상한(free tier) 초과 호출은 절대 금지한다. 단, **이미 PAG에 연동된 pg ds / pg worker(DeepSeek, pg cost --days 1 --check 예산 한도 내)는 예외로 적극 활용**한다.
- 고치기 전에 해당 파일과 테스트를 먼저 읽는다.
- 완료 보고 전 `bash .harness/verify.sh` 출력 한 줄을 붙인다.
- 범위 밖 파일·정답 데이터·테스트 기대값은 요청 없이 바꾸지 않는다.
- Colab CLI 무료 VM(비영구 `/content`)에서는 학습과 벤치마크를 한 명령에 묶지 말고, 학습 완료 즉시 `colab download` 또는 HF Hub/Drive 백업부터 수행한다.
