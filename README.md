<!-- SPDX-License-Identifier: GPL-3.0-only -->
# kapanet-dev 공통 GitHub 설정

[![visitors](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/kapanet-dev/.github/traffic/.traffic/badge-views.json)](https://github.com/kapanet-dev/.github)
[![clones](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/kapanet-dev/.github/traffic/.traffic/badge-clones.json)](https://github.com/kapanet-dev/.github)

공개 저장소의 GitHub 조회수와 clone 수를 매일 보존하고 README 배지로 보여 주는 재사용 워크플로입니다. 외부 방문 추적 픽셀은 사용하지 않습니다. `visitors`는 README 이미지 조회수가 아니라 **GitHub 저장소 traffic views**입니다.

코드 리뷰, 비용 확인, 커밋 전 검사에 쓰는 [에이전트 작업 도구와 설치 안내](agent-tools/README.md)도 제공합니다.

## 저장소 연결

1. 이 저장소를 공개 `kapanet-dev/.github`로 게시한 뒤, 개인 계정의 각 공개 저장소에 아래 설정을 적용합니다. 기본 브랜치는 `main`이어야 합니다.
2. GitHub에서 fine-grained personal access token을 생성합니다.
   - **Resource owner: kapanet-dev**
   - **Repository access: Only select repositories** → 집계할 저장소만 선택
   - **Repository permissions → Administration: Read-only**
   - Metadata read는 GitHub가 자동 부여합니다. Contents 쓰기나 Actions 쓰기 권한은 부여하지 않습니다.
   - 토큰 소유 계정도 대상 저장소의 traffic을 볼 수 있는 관리자 접근 권한이 필요합니다. 토큰의 만료일과 갱신 시점을 확인합니다.
3. 집계할 각 저장소의 **Settings → Secrets and variables → Actions → New repository secret**에서 이름이 `TRAFFIC_TOKEN`인 저장소 secret을 만듭니다. 평문 토큰을 파일이나 로그에 넣지 않습니다.
4. [templates/traffic.yml](templates/traffic.yml)을 각 저장소의 **main** 브랜치 `.github/workflows/traffic.yml`로 복사합니다. 예약 작업은 기본 브랜치에서만 실행됩니다. 매일 03:17 UTC (한국 12:17) 실행하며 `workflow_dispatch`로 즉시 실행할 수도 있습니다.
5. [templates/badges.md](templates/badges.md)의 `<REPO>`를 저장소 이름으로 바꾸고 각 README에 넣습니다. raw URL과 Shields endpoint는 **공개 저장소에서만** 동작합니다. 첫 성공 실행 전에는 배지가 없거나 오류로 보일 수 있습니다.
6. Actions의 읽기/쓰기 정책이 `contents: write`를 허용하고, `traffic`에 대한 보호 규칙/규칙 집합이 GITHUB_TOKEN의 정상 push를 허용하는지 확인합니다. 강제 push나 보호 규칙 우회는 하지 않습니다.

Traffic API(`/traffic/views?per=day`, `/traffic/clones?per=day`)는 Administration 읽기 권한이 필요하여 기본 `GITHUB_TOKEN`만으로 조회할 수 없습니다. 반대로 브랜치 checkout/push에는 **GITHUB_TOKEN만** 사용하고 `TRAFFIC_TOKEN`을 쓰지 않습니다. 런타임 토큰 권한은 `contents: write` 하나뿐이며 API 토큰은 집계 단계에만 전달됩니다.

## traffic 브랜치의 규칙

- 개발은 모두 `main`에서 합니다. `traffic`은 main 전체 내용 **위에 집계 데이터만 추가**하는 브랜치이며 orphan/data-only 트리는 아닙니다. 수동 개발, force push, main으로 역병합하지 않습니다.
- 매일 full-history checkout 후 없으면 `origin/main`에서 만듭니다. 기존 브랜치는 먼저 fast-forward를 시도하고, 분기했다면 명시적인 merge commit으로 `origin/main`을 병합합니다.
- 충돌이 `.traffic/` 내부에만 있으면 counting branch(ours)의 데이터를 보존합니다. 그 외 충돌은 병합을 중단하고 실패합니다. main에서 원인을 정리한 뒤 재실행합니다. 집계 데이터는 main에서 편집하지 않습니다.
- `.traffic/views.json`, `.traffic/clones.json`은 UTC 날짜별 `timestamp`, `count`, `uniques` 배열입니다. 같은 날짜는 각 수치의 최댓값을 사용하고, API 창 밖의 과거 날짜를 삭제하지 않습니다.
- `.traffic/badge-views.json`, `.traffic/badge-clones.json`은 Shields endpoint JSON입니다. 예: `1.2k views / 300 daily uniques`. 두 배지는 각각 views/clones 누적 합계와 **일별 uniques 합계**를 나타냅니다.
- 네 개의 데이터 파일만 stage하고 바뀐 때만 집계 commit을 만듭니다. 데이터가 그대로여도 새로운 main 병합은 push합니다. 작성자는 `kapanet-dev` / `365847530+kapanet-dev@users.noreply.github.com`입니다.
- 저장소별 concurrency로 동시 집계를 직렬화합니다. 외부 수동 push와 경합하면 일반 push가 실패하므로 재실행합니다. 과거 데이터는 강제로 덮어쓰지 않습니다.
- 선택 입력은 `branch`(기본 `traffic`)와 `data-dir`(기본 `.traffic`)입니다. 바꾸면 배지 URL도 바꿉니다. 경로는 상대 디렉터리여야 하며 루트, `.git`, 상위 경로, symlink를 허용하지 않습니다. 운영 중 경로를 바꾸면 이전 이력의 수동 이전이 필요합니다.

재사용 워크플로는 호출 저장소의 파일이 아니라 중앙 공개 저장소의 `scripts/`를 먼저 가져와 임시 경로에 보관한 뒤 실행합니다. 따라서 호출 저장소에는 Python 코드를 복사할 필요가 없습니다. 호출 저장소는 재사용 워크플로를 **검토된 full commit SHA**로 고정하고, 재사용 워크플로는 `job.workflow_sha`(호출된 워크플로와 같은 commit)에서 `scripts/`를 가져옵니다. 따라서 중앙 main이 바뀌어도 고정을 명시적으로 올리기 전에는 각 저장소에서 실행되지 않습니다. checkout/setup-python 액션은 full SHA로 고정했습니다.

## 한계와 운영

- GitHub API가 제공하는 이력은 최근 **14일**입니다. 최초 연결 시 그때 제공되는 최대 14일을 보존하고 이후 누적합니다. 그보다 앞선 lifetime 수치는 복원할 수 없습니다. 14일 넘게 수집이 멈추면 누락 구간도 복원할 수 없습니다.
- **uniques는 기간별 지표이지 평생 중복 제거한 사용자 수가 아닙니다.** 같은 사람이 여러 날 방문하면 일별 uniques 합계에 여러 번 포함됩니다. GitHub UI의 14일 uniques와도 다릅니다. 원시 사용자 식별자는 수집하지 않습니다.
- 당일/최근 수치는 부분 집계이며 지연됩니다. 최대값 유지 정책은 재집계로 감소한 값을 반영하지 않습니다. 오류나 수정된 통계에 대한 공식 감사 수치가 아닙니다.
- 예약 작업은 지연될 수 있고 공개 저장소가 장기간 비활성 상태이면 GitHub가 예약을 비활성화할 수 있습니다(일반적으로 60일). Actions 상태와 토큰 만료를 확인하고 필요하면 수동 실행합니다.
- raw/CDN 및 Shields 캐시 때문에 배지 갱신이 늦을 수 있습니다. 배지 파일은 cacheSeconds=3600을 요청합니다.
- 다른 공개 저장소는 이 메커니즘으로 자동 변경하지 않습니다. 각 저장소의 main에 caller와 배지를 넣어야 합니다. 비공개 저장소를 공개로 바꾸지 않습니다.

## Codex 리뷰 병합 게이트

기존 필수 CI에 커밋 상태 `codex-review`를 추가하면, GitHub가 두 조건을 모두 충족한 PR을 squash 병합할 수 있습니다. 게이트는 PR의 테스트를 실행하거나 병합을 요청하지 않습니다.

### 저장소별 적용 순서

1. 중앙 워크플로를 `kapanet-dev/.github`에 먼저 병합합니다. 적용 대상은 `kapa_edu_1`, `kapa_edu_2`, `kapa_knowledge`, `kapa_mcp`, `kapa_runtime`, `kapa_skills`, `.github`, `kapanet-dev.github.io`입니다. 각 저장소에서 Codex 앱 및 GitHub Actions가 활성 상태인지 확인합니다.
2. [templates/codex-gate.yml](templates/codex-gate.yml)을 각 저장소 기본 브랜치의 `.github/workflows/codex-gate.yml`로 복사합니다. `CENTRAL_SHA_PLACEHOLDER`는 중앙 **병합 이후** 워크플로와 스크립트가 들어 있는 검토된 40자리 커밋 SHA로 바꿉니다. PAT나 추가 secret은 필요 없습니다. 호출자 `GITHUB_TOKEN`에는 `statuses: write`, `pull-requests: read`만 요청합니다. 중앙 공개 스크립트는 호출된 워크플로와 같은 SHA에서 토큰 없이 받고, PR 코드를 checkout하거나 실행하지 않습니다.
3. 규칙을 추가하기 **전에** 테스트 PR에서 **Actions → Codex review gate → Run workflow**(기본 브랜치) 또는 이벤트 실행을 확인합니다. `codex-review`가 PR의 **head SHA**에 GitHub Actions 명의로 등록되는지, 리뷰 전 `pending`에서 리뷰 완료 후 `success`로 바뀌는지, 미해결 지적은 `failure`인지 확인합니다. 이때 필요한 권한으로 PR 댓글과 리뷰 스레드가 모두 조회되는지도 확인합니다.
4. 각 저장소 **Settings → Rules → Rulesets**에서 기본 브랜치(`main`)를 대상으로 하는 기존 branch ruleset을 엽니다(**Enforcement status: Active**). **Require status checks to pass → Add checks**에서 기존 필수 CI를 유지한 채, 이름이 정확히 `codex-review`인 **커밋 상태**를 추가하고 **Expected source**를 **GitHub Actions**로 지정합니다(API의 `required_status_checks` 항목은 `context: codex-review`, `integration_id`: GitHub Actions 앱 ID). 동명의 Actions job은 추가하지 않습니다. GitHub Actions가 출처 목록에 없거나 실제 발행 출처가 다르면 파일럿에서 확인한 뒤 적용하고, 임의 출처(`Any source`)로 대체하지 않습니다. PR 필수 규칙을 유지하고 이 검사를 건너뛰는 bypass는 추가하지 않습니다. 이 템플릿은 `merge_group`을 지원하지 않으므로 merge queue가 없는 규칙에서 사용합니다.
5. **Settings → General → Pull Requests**에서 **Allow auto-merge**(`allow_auto_merge: true`)와 **Allow squash merging**(`allow_squash_merge: true`)을 켭니다. 그런 다음 권한이 있는 운영자가 PR마다 자동 병합을 예약합니다. 조건이 이미 충족된 PR은 명령 즉시 병합될 수 있습니다.

   ```sh
   gh pr merge <PR_URL> --auto --squash
   ```

### 판정과 문제 해결

- Codex 봇의 PR 일반 댓글 중 `codex-review-state` 표지가 있는 가장 최근 댓글(수정 시각, 동률이면 댓글 ID)을 우선 사용합니다. 현재 head의 코드 검토가 `completed`이고 미해결 지적이 없어야 합니다. 보안 검토가 있으면 같은 head에서 완료되어야 하며, 두 지적 필드가 모두 명시적 `null`인 완료 상태도 인정합니다. `has_any_findings: true`만으로는 차단하지 않지만, Codex가 시작한 미해결 스레드는 이전 커밋의 것도 차단합니다.
- 상태 댓글이 없거나 이전 head만 가리키는 경우, Codex의 PR 👍, 정해진 형식의 무지적 코드 리뷰 댓글(`LGTM`, `Didn't find any major issues` 등), 또는 현재 SHA의 동등한 GitHub 리뷰를 사용할 수 있습니다. 신호는 PR 생성과 현재 head 브랜치의 최신 갱신 **둘 다보다 엄격히 늦어야** 합니다. 리뷰의 `commit_id`나 리뷰 영수증의 커밋 표기가 있으면 현재 head와도 일치해야 합니다. 보안 무지적 영수증 단독, 댓글에 붙은 반응, 사람의 👍은 승인으로 보지 않습니다.
- 현재 head의 진행 중·실패·잘못된 상태를 대체 신호로 덮지 않습니다. 승인과 동시 또는 이후의 Codex 👀는 `pending`, 지적은 `failure`입니다. 알 수 없는 봇 보고도 승인으로 보지 않으며, 승인 이후의 미확인 무지적 문구는 지적으로 단정하지 않고 `pending`으로 둡니다. 최신 head 갱신 시각을 확인할 수 없으면 시간 기반 신호는 통과시키지 않습니다. Dependabot의 Codex 검토 면제와 공유 SHA에서 열린 PR 모두 통과 조건은 유지합니다.
- 데이터 출처: 기존 `pull-requests: read` 토큰으로 `GET /repos/{owner}/{repo}/issues/{number}/comments` (무지적 댓글은 `created_at`, 상태·지적의 최신성은 `updated_at`), 같은 PR의 `/issues/{number}/reactions` (`created_at`), `/pulls/{number}/reviews` (`commit_id`, `submitted_at`), GraphQL `reviewThreads` (해결 여부)를 읽습니다. 반응 API가 Codex 계정을 `type: User`로 내려주는 경우에는 정확한 봇 로그인과 공개 프로필에서 확인한 고정 계정 ID `199175422`가 모두 일치해야 합니다.
- 시간 기반 신호가 있을 때만 head 저장소(포크면 포크)의 공개 REST `GET /repos/{owner}/{repo}/activity?ref=refs/heads/<branch>&direction=desc&per_page=1`을 **토큰 없이** 읽습니다. 정확한 브랜치의 최신 항목이 현재 SHA를 `after`로 가리킬 때에만 GitHub의 `timestamp`를 사용합니다. 로컬에서 설정할 수 있는 git author/committer 날짜나 일반 PR `updated_at`은 push의 증거가 아닙니다. 공개 activity가 누락되거나 제한되면 SHA가 명시된 상태 댓글이 필요합니다. GitHub 조회·상태 게시가 원자적이지 않으므로 실제 저장소와 기존 권한으로 파일럿을 확인한 후 caller SHA를 갱신합니다.
- 기본 브랜치를 대상으로 하는 PR의 열기·새 커밋·다시 열기는 `pull_request_target`으로, PR 일반 댓글의 생성·수정은 `issue_comment`로 처리합니다. `pull_request_target`은 PR 브랜치가 아닌 기본 브랜치의 워크플로를 사용합니다. Fork PR에도 상태 쓰기 권한이 부여될 수 있지만, PR 코드를 받거나 실행하지 않으므로 평가합니다. Dependabot이 작성하거나 트리거한 PR 이벤트는 건너뛰고 댓글·예약·수동 실행에서 확인합니다.
- 리뷰·인라인 댓글·스레드 해결·반응 이벤트로는 실행하지 않습니다. 매시 07분과 37분(UTC)의 예약 실행과 기본 브랜치에서의 수동 실행은 열린 PR 전체를 다시 평가합니다. 스레드 해결과 댓글을 남기지 않은 반응은 다음 예약 실행에 반영됩니다(30분 간격이며 GitHub 예약 지연은 별도). 예약 실행이 지연되거나 비활성화되면 기본 브랜치에서 수동 실행합니다.
- API 조회 오류는 해당 SHA에 `pending`을 쓰려고 시도하고 실행 로그에 실패를 남깁니다. API 장애로 쓰기까지 실패하거나, 이미 통과한 동일 SHA에 새 지적이 생겼는데 아직 다음 평가가 실행되지 않았다면 예전 `success`가 남을 수 있습니다. 상태 갱신과 GitHub 병합은 원자적이지 않습니다. 이상이 확인되면 자동 병합을 끄고, 재평가로 상태가 바로잡힐 때까지 기다립니다. 이전 SHA의 `success`는 새 커밋에 적용되지 않습니다.
- GitHub Actions 출처 고정은 워크플로 파일까지 고정하지 않습니다. 동일 저장소에서 워크플로를 편집·실행할 수 있는 쓰기 권한자는 신뢰 경계 안에 두고, `statuses: write`를 가진 다른 워크플로에는 `codex-review` 이름을 사용하지 않습니다. 문제가 생기면 필수 상태부터 제거하지 말고 자동 병합을 중지한 뒤 중앙 코드와 caller SHA를 수정·검증합니다.

## 로컬 검증

Python 3.12 이상, 외부 패키지나 네트워크 없이 실행합니다.

```sh
python -I -B -m unittest discover -s tests -v
```

테스트는 합성·익명화된 공개 API 응답과 임시 로컬 git 저장소만 사용합니다. 트래픽 집계와 분기/병합/충돌 정책, Codex 판정과 API 페이지 순회·오류·head 변경을 검사합니다. CI는 Python 3.12에서 같은 테스트를 실행하며 secret을 사용하지 않습니다.

## 라이선스

[GNU GPL version 3 only](LICENSE), SPDX `GPL-3.0-only`. 각 소스 파일의 SPDX 헤더가 적용 버전을 명시합니다.

## 운영상 한계: 예약 실행 자동 비활성화

GitHub는 공개 저장소에서 60일 동안 저장소 활동이 없으면 예약(`schedule`) 워크플로를 자동으로 비활성화합니다. 그러면 조회·클론이 계속 있어도 집계가 멈춥니다. `workflow_dispatch`가 있다고 해서 비활성화된 워크플로가 다시 켜지지는 않습니다.

- 배지 값이 오랫동안 바뀌지 않으면 해당 저장소의 **Actions → Daily traffic**이 비활성화되었는지 확인합니다. 비활성화되었다면 **Enable workflow**를 누른 뒤 수동으로 한 번 실행합니다.
- GitHub traffic API는 최근 14일만 제공합니다. 14일을 넘겨 멈추면 그 사이의 일별 값은 복구할 수 없고 누적치에 빠집니다.

## 위협 모델: `TRAFFIC_TOKEN`

- `TRAFFIC_TOKEN`은 집계할 각 저장소에 등록하는 repository secret입니다. 권한은 fine-grained **Administration: read-only** 하나뿐이고, traffic API 읽기에만 씁니다. contents·secrets·workflow 쓰기 권한은 없습니다.
- 브랜치에서 workflow를 바꿀 수 있는 쓰기 권한자는 `workflow_dispatch`를 쓰지 않아도 `on: push` workflow로 같은 secret에 접근할 수 있습니다. 따라서 트리거 제거는 경계가 아닙니다. 실제 경계는 다음 두 가지입니다.
  1. 저장소 쓰기 권한은 운영 계정 하나로 제한합니다.
  2. 토큰 권한은 위와 같이 최소로 유지합니다.
- 외부 기여자(fork PR)에게는 secret이 전달되지 않습니다. caller의 트리거는 `schedule`과 `workflow_dispatch`뿐입니다.
- 쓰기 권한자가 늘면 secret 노출 위험도 커집니다. 그 경우 토큰을 저장소별 environment secret(배포 브랜치 `main` 한정)으로 옮기고, 재사용 워크플로 job에 `environment:`를 지정합니다.
