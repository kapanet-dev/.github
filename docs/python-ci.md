<!-- SPDX-License-Identifier: AGPL-3.0-only -->
# 전체 Python 린트와 포맷 검사

[기존 CI의 test 잡](../.github/workflows/ci.yml)이 매번 Git 인덱스의 모든 일반 `.py`, `.pyi`, `.pyw` 파일을 검사한다. 새 디렉터리와 루트 파일도 자동으로 포함한다. 파일 이름은 NUL로 구분하며 심볼릭 링크와 서브모듈은 따라가지 않는다. Ruff 0.14.10에 `--isolated --target-version py312`를 적용해 저장소별 설정의 영향을 차단한다. 포크 PR에서는 제출된 Python을 가져오거나 실행하는 단위 테스트를 건너뛴다. 내부 브랜치에서는 기존 테스트를 한 번 실행한다.

## 보호 범위

| 경로 또는 파일명 | 제외 근거 |
| --- | --- |
| `generated/`, `_generated/`, `*_pb2.py[i]`, `*.generated.py[i]` | 생성기가 출력 형식을 결정한다. |
| `frozen/`, `snapshots/` | 동결 판본과 스냅샷의 바이트를 보존한다. |
| `vendor/`, `third_party/`, `originals/` | 외부 배포본과 원문을 그대로 유지한다. |

위 디렉터리 규칙은 경로의 모든 깊이에 적용한다. 도입 시점에는 제외되는 Python 파일이 없고 운영 도구 13개와 테스트 4개가 대상이다. `scripts/refresh_datasets.py`는 수기 생성기이므로 포함한다. 결과물 `docs/datasets.json`과 테스트 원자료 `tests/codex_gate_fixtures.json`은 Python이 아니므로 읽거나 포맷하지 않는다.

## 로컬 재현

Python 3.12 가상환경과 Git, Bash가 필요하다. 신뢰하는 저장소 루트에서 다음 명령을 실행하면 CI와 같은 파일 목록과 버전을 사용한다. 검사 대상은 Git에 등록한 파일의 현재 작업트리 내용이다. 새 파일은 먼저 Git에 추가한다.

```bash
set -o pipefail
export RAYON_NUM_THREADS=1
sed -n '/# BEGIN tracked-python/,/# END tracked-python/p' .github/workflows/ci.yml |
  sed 's/^          //' | bash
```

외부 PR의 워크플로를 직접 실행하지 않는다. 검토한 기준 브랜치에서 위 블록을 가져와 사용한다. 신뢰하는 코드의 단위 테스트는 `python -I -B -m unittest discover -s tests -v`로 실행한다.

개별 수기 파일은 다음처럼 검사할 수 있다. 자동 수정이 필요하면 변경 대상을 확인한 뒤 린트에만 `--fix --no-unsafe-fixes`를 추가한다. 포맷 적용은 마지막 명령에서 `--check`를 제거한다. 수정 후 전체 검사와 테스트를 다시 실행한다.

```bash
python -I -m pip --isolated install --only-binary=:all: ruff==0.14.10
python -I -m ruff check --isolated --target-version py312 scripts/traffic_update.py
python -I -m ruff format --check --isolated --target-version py312 scripts/traffic_update.py
```

## 회귀 확인과 재사용

임시 저장소에서 신뢰하는 CI 블록으로 다음을 확인한다.

- Windows용 `app.pyw`에 `import os`와 `x=1`을 넣으면 F401과 포맷 오류가 함께 발생한다. `x = 1`만 남기면 통과한다. `*.generated.pyw`와 `*_pb2.pyw`는 제외한다.
- 루트의 `a b.py`에 `raise RuntimeError("do not run")`, `-test.pyi`에 `x: int`를 등록하면 실행 없이 통과한다.
- Python 파일을 `import os` 한 줄로 바꾸면 F401이 발생한다. 스텁을 `x:int`로 바꾸면 포맷 검사에서 실패한다.
- 생성물·동결 자료·외부 원문만 등록하면 설치와 검사를 생략한다. 미추적 파일은 포함하지 않는다.

다른 저장소에서는 기존 검사와 중복 여부를 먼저 대조한다. 동일한 검사가 없으면 기존 잡에 이 단계만 옮기고 생성기 출력, 동결판, 시험 원문과 외부 자료의 실제 경로에 맞춰 제외 목록을 조정한다.
