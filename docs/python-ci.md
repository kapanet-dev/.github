<!-- SPDX-License-Identifier: AGPL-3.0-only -->
# 변경된 Python 검사

기존 [Offline traffic tests의 test 잡](../.github/workflows/ci.yml)에서 Ruff 0.14.10의 기본 린트와 포맷을 검사한다. PR은 공통 조상부터 head까지, main push는 직전 원격 SHA부터 새 SHA까지, 수동 실행은 직전 커밋부터 비교한다. 비교에 필요한 이력이 없으면 실패한다.

- 이 저장소의 수기 코드는 `scripts/`, `tests/` 아래의 일반 `.py` 파일이다. 추가·수정·이름 변경 대상의 파일 전체를 검사한다. 삭제, 심볼릭 링크와 변경 없는 파일은 제외한다.
- 생성물과 동결 자료는 워크플로의 경로 목록으로 제외한다. 새 코드 디렉터리나 생성기를 추가할 때 목록도 갱신한다. 카탈로그와 시험 원문은 검사 대상 밖이다.
- Git 객체를 표준 입력으로 전달한다. Ruff는 저장소 설정을 읽지 않으며 수정하지 않는다. 포크 PR에서는 단위 테스트를 실행하지 않는다. 관리자가 코드를 검토한 뒤 신뢰하는 내부 브랜치에서 단위 테스트를 확인한다.

## 로컬 재현

Python 3.12 가상환경에서 Bash와 Git을 사용한다. 신뢰하는 체크아웃의 루트에서 아래 명령을 실행한다. 검사할 커밋을 로컬 Git에서 읽을 수 있어야 한다. 미커밋 변경은 포함하지 않는다. 외부 PR을 검토할 때는 신뢰하는 워크플로를 유지하고 `HEAD_SHA`만 대상 커밋으로 바꾼다.

```bash
set -o pipefail
export BASE=$(git merge-base origin/main HEAD)
export HEAD_SHA=$(git rev-parse HEAD)
sed -n '/# BEGIN changed-python/,/# END changed-python/p' .github/workflows/ci.yml |
  sed 's/^          //' | bash
```

검사 대상이 있을 때만 고정 버전의 휠을 설치한다. 개별 파일은 같은 환경에서 다음과 같이 확인한다.

```bash
python -I -m pip --isolated install --only-binary=:all: ruff==0.14.10
python -I -m ruff check --isolated --no-cache scripts/traffic_update.py
python -I -m ruff format --check --isolated --no-cache scripts/traffic_update.py
```

## 회귀 확인과 재사용

임시 브랜치에서 아래 입력을 각각 커밋하고 기준 커밋을 고정해 검사한다.

| 변경 | 기대 결과 |
| --- | --- |
| `scripts/a b.py`에 `raise RuntimeError("never execute")` 한 줄 | 실행 없이 통과 |
| `tests/example.py`에 `import os` 한 줄 | F401 실패 |
| 위 파일을 `x=1`로 교체 | 린트 통과, 포맷 실패 |
| `tests/generated/`, `scripts/frozen/` 안의 잘못된 Python만 변경 | 설치 없이 통과 |

다른 저장소에서는 기존 Ruff 호출과 버전 핀을 먼저 대조한다. 동등한 검사가 없을 때만 이 단계를 기존 잡에 옮기고 전체 Git 이력, 읽기 권한, Python 환경을 확보한다. 수기 코드 경로와 생성물·동결판·시험 원문 제외 경로를 해당 저장소에 맞춰 검증한다. 별도 워크플로나 중복 검사는 추가하지 않는다.
