<!-- SPDX-License-Identifier: AGPL-3.0-only -->
# Codex 리뷰 병합 게이트

[저장소 안내로 돌아가기](../README.md)

기존 필수 CI에 커밋 상태 `codex-review`를 추가하면, GitHub가 두 조건을 모두 충족한 PR을 squash 병합할 수 있습니다. 게이트는 PR의 테스트를 실행하거나 병합을 요청하지 않습니다.

## 저장소별 적용 순서

1. [중앙 워크플로](../.github/workflows/codex-gate.yml)를 `kapanet-dev/.github`에 먼저 병합합니다. 적용 대상은 `kapa_exam`, `kapa_knowledge`, `kapa_mcp`, `kapa_runtime`, `kapa_skills`, `.github`, `agent-kit`, `kapanet-dev`, `kapanet-dev.github.io`입니다. 각 저장소에서 Codex 앱 및 GitHub Actions가 활성 상태인지 확인합니다. `kapa_exam`은 구 `kapa_edu_1`·`kapa_edu_2`를 합친 저장소이며, 두 구 저장소는 읽기 전용으로 보관(archived)되어 게이트 대상이 아닙니다.
2. [templates/codex-gate.yml](../templates/codex-gate.yml)을 각 저장소 기본 브랜치의 `.github/workflows/codex-gate.yml`로 복사합니다. 공개·비공개 저장소 모두 이 템플릿을 사용합니다. 비공개 저장소에서는 호출부와 재사용 워크플로 양쪽에 읽기 권한이 필요하므로 템플릿의 40자리 SHA를 유지하고 공개 전용 중앙 호출부의 SHA를 복사하지 않습니다. 갱신 절차는 [새 저장소 연결 순서](../CONVENTIONS.md)를 따릅니다. PAT나 추가 secret은 필요 없습니다. 호출자 `GITHUB_TOKEN`에는 `statuses: write`와 읽기 전용 `pull-requests: read`, `issues: read`, `contents: read`만 요청합니다(비공개 저장소에서는 이슈 댓글·반응 읽기에 `issues: read`가 필요하며, 없으면 HTTP 403으로 게이트가 대기합니다). 중앙 공개 스크립트는 호출된 워크플로와 같은 SHA에서 토큰 없이 받고, PR 코드를 checkout하거나 실행하지 않습니다.
3. 규칙을 추가하기 **전에** 테스트 PR에서 **Actions → Codex review gate → Run workflow**(기본 브랜치) 또는 이벤트 실행을 확인합니다. `codex-review`가 PR의 **head SHA**에 GitHub Actions 명의로 등록되는지, 리뷰 전 `pending`에서 리뷰 완료 후 `success`로 바뀌는지, 미해결 지적은 `failure`인지 확인합니다. 이때 필요한 권한으로 PR 댓글과 리뷰 스레드가 모두 조회되는지도 확인합니다.
4. 각 저장소 **Settings → Rules → Rulesets**에서 기본 브랜치(`main`)를 대상으로 하는 기존 branch ruleset을 엽니다(**Enforcement status: Active**). **Require status checks to pass → Add checks**에서 기존 필수 CI를 유지한 채, 이름이 정확히 `codex-review`인 **커밋 상태**를 추가하고 **Expected source**를 **GitHub Actions**로 지정합니다(API의 `required_status_checks` 항목은 `context: codex-review`, `integration_id`: GitHub Actions 앱 ID). 동명의 Actions job은 추가하지 않습니다. GitHub Actions가 출처 목록에 없거나 실제 발행 출처가 다르면 파일럿에서 확인한 뒤 적용하고, 임의 출처(`Any source`)로 대체하지 않습니다. PR 필수 규칙을 유지하고 이 검사를 건너뛰는 bypass는 추가하지 않습니다. 이 템플릿은 `merge_group`을 지원하지 않으므로 merge queue가 없는 규칙에서 사용합니다.
5. **Settings → General → Pull Requests**에서 **Allow auto-merge**(`allow_auto_merge: true`)와 **Allow squash merging**(`allow_squash_merge: true`)을 켭니다. 그런 다음 권한이 있는 운영자가 PR마다 자동 병합을 예약합니다. 조건이 이미 충족된 PR은 명령 즉시 병합될 수 있습니다.

   ```sh
   gh pr merge <PR_URL> --auto --squash
   ```

## 승인 신호와 판정

- Codex 봇의 PR 일반 댓글 중 `codex-review-state` 표지가 있는 가장 최근 댓글(수정 시각, 동률이면 댓글 ID)을 우선 사용합니다. 현재 head의 코드 검토가 `completed`이고 미해결 지적이 없어야 합니다. 보안 검토도 같은 head에서 `completed`이고 두 지적 플래그가 모두 `null` 또는 모두 `false`여야 합니다. 추가로 같은 댓글의 단일 `codex-security-review:v1` 표지가 head, 저장소, PR 및 완료 상태와 일치하거나 현재 head의 Codex 보안 무지적 영수증이 있어야 합니다. 표지가 존재하지만 잘못되었거나 중복된 경우 영수증으로 대체하지 않습니다. 완료된 코드 검토 플래그는 불리언이어야 합니다. 두 플래그가 모두 null인 running 상태는 검토 진행 중(pending)으로 표시합니다. 보안 검토의 `has_any_findings: true`는 통과시키지 않으며, Codex가 시작한 미해결 스레드는 이전 커밋의 것도 차단합니다.
- 상태 댓글이 없고 현재 head의 보안 무지적 영수증이 존재하는 경우에만, 신원이 확인된 Codex 봇의 PR 👍, 정해진 형식에 전체가 일치하는 Codex 무지적 코드 리뷰 댓글(`LGTM`, `Didn't find any major issues.` 등), 또는 현재 SHA의 동등한 GitHub 리뷰를 사용할 수 있습니다. 긴 보고서에 무지적 문구가 일부 포함되어 있다는 이유만으로는 승인하지 않습니다. 신호는 PR 생성과 현재 head 브랜치의 최신 갱신 **둘 다보다 엄격히 늦어야** 합니다. 리뷰의 `commit_id`나 리뷰 영수증의 커밋 표기가 있으면 현재 head와도 일치해야 합니다. 보안 무지적 영수증 단독, 댓글에 붙은 반응, 사람의 👍은 승인으로 보지 않습니다.
- 현재 head의 진행 중·실패·잘못된 상태를 대체 신호로 덮지 않습니다. 승인과 동시 또는 이후의 Codex 👀는 `pending`, 지적은 `failure`입니다. 알 수 없는 봇 보고도 승인으로 보지 않으며, 승인 이후의 미확인 무지적 문구는 지적으로 단정하지 않고 `pending`으로 둡니다. 최신 head 갱신 시각을 확인할 수 없으면 시간 기반 신호는 통과시키지 않습니다. Dependabot PR에도 동일한 검토 기준을 적용합니다. SHA를 공유하는 열린 PR은 모두 통과해야 합니다.
- 데이터 출처: 읽기 전용(`pull-requests`·`issues`·`contents`) 토큰으로 `GET /repos/{owner}/{repo}/issues/{number}/comments` (무지적 댓글은 `created_at`, 상태·지적의 최신성은 `updated_at`), 같은 PR의 `/issues/{number}/reactions` (`created_at`), `/pulls/{number}/reviews` (`commit_id`, `submitted_at`), GraphQL `reviewThreads` (해결 여부)를 읽습니다. 반응 API가 Codex 계정을 `type: User`로 내려주는 경우에는 정확한 봇 로그인과 공개 프로필에서 확인한 고정 계정 ID `199175422`가 모두 일치해야 합니다.
- 시간 기반 신호가 있을 때만 head 저장소(포크면 포크)의 공개 REST `GET /repos/{owner}/{repo}/activity?ref=refs/heads/<branch>&direction=desc&per_page=1`을 **토큰 없이** 읽습니다. 정확한 브랜치의 최신 항목이 현재 SHA를 `after`로 가리킬 때에만 GitHub의 `timestamp`를 사용합니다. 로컬에서 설정할 수 있는 git author/committer 날짜나 일반 PR `updated_at`은 push의 증거가 아닙니다. 공개 activity가 누락되거나 제한되면 SHA가 명시된 상태 댓글이 필요합니다. GitHub 조회·상태 게시가 원자적이지 않으므로 실제 저장소와 기존 권한으로 파일럿을 확인한 후 caller SHA를 갱신합니다.
## 신뢰 경계와 운영

- 기본 브랜치를 대상으로 하는 PR의 열기·새 커밋·다시 열기·초안에서 검토 준비로 전환(`ready_for_review`)은 `pull_request_target`으로, PR 일반 댓글의 생성·수정은 `issue_comment`로 처리합니다. `pull_request_target`은 PR head가 아닌 base 쪽 워크플로를 사용하며, 호출자 템플릿은 저장소 기본 브랜치에 둡니다. Fork PR도 평가하지만, 실행하는 코드는 호출된 중앙 워크플로와 동일한 `job.workflow_sha`에서 인증 없이 받은 [게이트 스크립트](../scripts/codex_gate.py)뿐입니다. PR 코드는 checkout하거나 실행하지 않으며 PR 댓글과 리뷰는 판정 데이터로만 사용합니다. Dependabot이 작성하거나 트리거한 PR 이벤트는 건너뛰고 댓글·예약·수동 실행에서 확인합니다.
- 리뷰·인라인 댓글·스레드 해결·반응 이벤트로는 실행하지 않습니다. 매시 07분과 37분(UTC)의 예약 실행과 기본 브랜치에서의 수동 실행은 열린 PR 전체를 다시 평가합니다. 스레드 해결과 댓글을 남기지 않은 반응은 다음 예약 실행에 반영됩니다(30분 간격이며 GitHub 예약 지연은 별도). 예약 실행이 지연되거나 비활성화되면 기본 브랜치에서 수동 실행합니다.
- API 조회 오류는 해당 SHA에 `pending`을 쓰려고 시도하고 실행 로그에 실패를 남깁니다. API 장애로 쓰기까지 실패하거나, 이미 통과한 동일 SHA에 새 지적이 생겼는데 아직 다음 평가가 실행되지 않았다면 예전 `success`가 남을 수 있습니다. 상태 갱신과 GitHub 병합은 원자적이지 않습니다. 이상이 확인되면 자동 병합을 끄고, 재평가로 상태가 바로잡힐 때까지 기다립니다. 이전 SHA의 `success`는 새 커밋에 적용되지 않습니다.
- GitHub Actions 출처 고정은 워크플로 파일까지 고정하지 않습니다. 동일 저장소에서 워크플로를 편집·실행할 수 있는 쓰기 권한자는 신뢰 경계 안에 두고, `statuses: write`를 가진 다른 워크플로에는 `codex-review` 이름을 사용하지 않습니다. 문제가 생기면 필수 상태부터 제거하지 말고 자동 병합을 중지한 뒤 중앙 코드와 caller SHA를 수정·검증합니다.
