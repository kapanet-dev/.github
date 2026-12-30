<!-- SPDX-License-Identifier: AGPL-3.0-only -->
# GitHub 저장소 운영 도구

저장소 루트에서 Python 3.12 이상과 GitHub CLI(`gh`, `--match-head-commit` 지원 버전)로 실행합니다. GitHub.com 전용입니다. 먼저 `python scripts/ops/merge_ready.py .github`로 병합 후보만 조회하거나 각 명령에 `--help`를 붙여 인자를 확인하세요.

## 인증 및 쓰기 권한

- `GH_TOKEN`: 모든 명령에 필요합니다. 조회에는 대상 저장소 조회 권한만 부여하세요. 이슈·라벨·마일스톤 관리, 리뷰 스레드 해결·댓글, 병합에는 각 작업에 필요한 쓰기 권한을 별도로 부여합니다.
- `PROJECT_TOKEN_FILE`: `project_sync.py`로 변경할 때 필요한, 사용자 소유 Project에 쓰기 권한이 있는 자격 증명 파일의 경로입니다. 기본 저장소용 fine-grained 토큰은 사용자 소유 Project를 변경할 수 없습니다. Project 조회·변경에는 이 자격 증명을, 이슈·PR 조회에는 `GH_TOKEN`을 사용합니다. `--dry-run`에 파일을 지정하지 않으면 `GH_TOKEN`으로 Project 조회를 시도합니다(조회 권한 필요).
- 자격 증명 파일은 저장소 밖에 보관하세요. 자격 증명이나 경로를 커밋·출력하지 마세요. 출력 파일을 공유하기 전에 민감한 내용이 없는지 확인하세요.

## 명령

아래 명령은 저장소 루트에서 `python scripts/ops/<명령>`으로 실행합니다. 기본 소유자는 `kapanet-dev`이며 `--owner`로 바꿀 수 있습니다.

| 명령 | 동작과 재실행 시 주의점 |
| --- | --- |
| `completed_issues.py` | 보관되지 않은 접근 가능 저장소의 이슈를 읽고 완료와 계획 제외를 구분합니다. 열린 공통 이슈의 완료 체크와 대조해 목록 밖의 완료 건과 확인할 수 없는 체크를 따로 표시합니다. 목록 밖 항목은 재검토 후보입니다. 배포·실제 조회·복구 근거를 대조하고 남은 문제가 있으면 기존 이슈 또는 새 담당 이슈를 마일스톤·상위 목록·프로젝트에 연결하세요. 출력은 권한이 있는 범위로 한정하며 게시나 상태 변경은 하지 않습니다. |
| `merge_ready.py <repo> [--prefix revised/] [--merge]` | 초안 제외. GitHub의 `CLEAN` 상태와 [Codex 게이트 판정](../../docs/codex-gate.md)의 `success`가 필요하며, 조회 중 PR의 현재 head가 바뀌면 제외합니다. 상태 댓글만 확인하는 것이 아니라 게이트와 같은 승인 신호 및 미해결 스레드 판정을 사용합니다. 기본은 조회만 합니다. `--merge`는 확인한 head에만 squash 병합을 요청하고 브랜치를 삭제합니다. 필수 CI는 저장소 규칙셋에서 강제해야 합니다. 이미 병합된 PR은 조회하지 않습니다. |
| `codex_resolve.py <repo> <PR> [--dry-run] [--no-review]` | **해당 Codex 지적을 수정하고 푸시한 뒤**, 해결할 스레드를 먼저 확인하세요. 실제 실행은 PR의 아직 열린 Codex 스레드를 모두 해결합니다. 이미 해결된 스레드는 건너뛰지만 `--no-review` 없이는 실행할 때마다 `@codex review`를 게시합니다. |
| `codex_states.py <repo>` | 초안 제외. 상태 댓글의 코드·보안 상태, 오래된 head, PR의 전체 👍 수를 집계합니다. 전체 반응 수는 봇 신원이나 반응 시각을 검증하지 않으므로 승인 증거가 아닙니다. 게이트 판정을 확인하려면 `merge_ready.py`를 사용하세요. |
| `codex_findings.py <repo> <출력.md> [--include-reacted]` | 열린 Codex 스레드의 첫 댓글을 우선순위와 함께 로컬 파일에 덮어씁니다. 원래 필터대로 👍가 하나라도 있는 PR은 기본 제외합니다. 모든 대상에서 찾으려면 `--include-reacted`를 지정하세요. |
| `label_prs.py [--repo <repo>] [--dry-run]` | 브랜치에 첫 번째로 일치하는 규칙으로 빠진 라벨만 추가하고, 마일스톤이 비어 있으면 해당 마일스톤을 지정합니다. 다른 소유자에는 `--repo`가 필요하며 여러 번 지정할 수 있습니다. |
| `roadmap_sync.py [--dry-run] [--spec <파일.py>]` | 이름이 같은 라벨·마일스톤·이슈와 기존 번호를 재사용하고, 빠진 하위 이슈 링크를 추가합니다. 기본 명세는 번호로 조회하고 기존 본문·마일스톤과 type·area·priority 선택을 보존합니다. 자체 명세에서 PRESERVE_EXISTING을 생략하면 본문·마일스톤을 덮어쓸 수 있으므로 먼저 `--dry-run`과 실제 이슈를 확인하세요. 동시 실행은 피하고 중복 제목은 먼저 정리하세요. |
| `roadmap_spec.py` | 직접 실행하지 않는 KAPANET-DEV 운영 명세입니다. M0–M13, 공통 라벨, epic·하위 이슈와 재사용할 기존 번호를 정의합니다. 다른 소유자는 검토한 자체 명세(`--spec`, 실행되는 Python 코드)를 제공해야 합니다. |
| `project_sync.py [--project 1] [--repo <repo>] [--dry-run]` | `.github`의 epic·로드맵 이슈, 하위 이슈 및 선택된 라벨을 가진 열린 PR을 사용자 Project에 추가합니다. 이슈·PR ID를 재사용하고 값이 바뀐 필드만 씁니다. `Status`에 `Todo`/`In Progress`/`Done`이 필요하며, 선택 사항인 `Priority`에는 `High`/`Normal`/`Low`를 사용합니다. 닫힌 이슈는 `Done`, 상태가 없는 열린 항목은 `needs:review`이면 `In Progress`, 그 외에는 `Todo`입니다. 기존 열린 항목의 수동 상태는 유지합니다. 다른 소유자에는 반복 가능한 `--repo`를 지정하세요. |

같은 실행 내에서 연속 쓰기 요청의 시작 사이를 최소 1.1초 띄웁니다. 여러 쓰기 명령을 동시에 실행하지 마세요. CLI/API 오류(403·429 포함)가 나면 중단합니다. 일부 쓰기는 이미 반영됐을 수 있으므로 권한과 제한을 확인하고 조회 또는 `--dry-run`을 다시 한 뒤 재개하세요. PR 목록 조회는 명령당(라벨 도구는 저장소당) 최근 최대 300개(라벨 도구 200개)까지입니다.

## 오프라인 테스트

```sh
python -I -B -m unittest discover -s tests -v
```

[실무 허브 단계별 도입 기준](../../docs/practitioner-roadmap.md)
