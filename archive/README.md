# 보관용 코드 (배포에 쓰지 않음)

로컬 정리 전에 GitHub로 옮긴 코드다. 서비스(main)에는 포함되지 않는다.

- `merge_csv/` — 이전에 내려받은 견적 CSV 를 새 결과와 합치는 기능 (2026-11-15, 사용자 결정으로 보류). `app_hook.diff` 는 당시 app.py 에 넣으려던 호출부.
- `old_app_1111/` — 2026-11-11 시점 로컬 작업본 (RF-DETR + Gemini 구조). API 키(.env)·가상환경·실행 도구는 제외.
- 시세표 변환 스크립트는 `tools/build_reference_prices.py` (팀 CSV → data/reference_prices.csv). 원본 팀 CSV 가 로컬에서 지워진 뒤 다시 작성했다.
