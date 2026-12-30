# Contributing to JejuHufs (라피끄 · رفيق)

`main` 브랜치는 직접 push를 막고 Pull Request(PR)를 통해서만 병합합니다.

## 1. 클론 및 환경 설정

```bash
git clone https://github.com/wxxtae/JejuHufs.git
cd JejuHufs

python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

## 2. 작업 브랜치 생성 (PR 흐름)

항상 최신 `main`에서 작업 브랜치를 분기합니다.

```bash
git checkout main
git pull origin main
git checkout -b feat/<작업명>   # 예: feat/voice-ui, fix/router-fallback, docs/readme
```

## 3. 개발 및 검증

변경 후 커밋 전에 검증 스크립트를 실행합니다.

```bash
bash .harness/verify.sh
```

## 4. 커밋, Push 및 PR 생성

```bash
git status
git add <수정한 파일>
git commit -m "feat: 변경 내용 요약"
git push -u origin feat/<작업명>
```

GitHub 저장소에서 `main` 브랜치를 대상으로 Pull Request를 열고 템플릿에 맞춰 변경 요약과 검증 결과를 작성합니다.

## 주의사항

- `.env`, API 키, 토큰 등 민감 정보는 절대 커밋하지 않습니다.
- 대용량 데이터(`data/raw/`, `data/processed/`, `data/mlx/`, `outputs/`, `*.gguf`, `*.safetensors`)는 `.gitignore`로 제외되어 있습니다.
- `main`에 직접 push하지 않고 항상 브랜치 → PR → 리뷰 → 병합 순서를 따릅니다.
