<!-- SPDX-License-Identifier: GPL-3.0-only -->
# Codex 리뷰 병합 게이트

[저장소 안내로 돌아가기](../README.md)

기존 필수 CI에 커밋 상태 `codex-review`를 추가하면, GitHub가 두 조건을 모두 충족한 PR을 squash 병합할 수 있습니다. 게이트는 PR의 테스트를 실행하거나 병합을 요청하지 않습니다.

## 저장소별 적용 순서

1. [중앙 워크플로](../.github/workflows/codex-gate.yml)를 `kapanet-dev/.github`에 먼저 병합합니다. 적용 대상은 `kapa_edu_1`, `kapa_edu_2`, `kapa_knowledge`, `kapa_mcp`, `kapa_runtime`, `kapa_skills`, `.github`, `kapanet-dev.github.io`입니다. 각 저장소에서 Codex 앱 및 GitHub Actions가 활성 상태인지 확인합니다.
2. [templates/codex-gate.yml](../templates/codex-gate.yml)을 각 저장소 기본 브랜치의 `.github/workflows/codex-gate.yml`로 복사합니다. `CENTRAL_SHA_PLACEHOLDER`는 중앙 **병합 이후** 워크플로와 스크립트가 들어 있는 검토된 40자리 커밋 SHA로 바꿉니다. PAT나 추가 secret은 필요 없습니다. 호출자 `GITHUB_TOKEN`에는 `statuses: write`, `pull-requests: read`만 요청합니다. 중앙 공개 스크립트는 호출된 워크플로와 같은 SHA에서 토큰 없이 받고, PR 코드를 checkout하거나 실행하지 않습니다.
3. 규칙을 추가하기 **전에** 테스트 PR에서 **Actions → Codex review gate → Run workflow**(기본 브랜치) 또는 이벤트 실행을 확인합니다. `codex-review`가 PR의 **head SHA**에 GitHub Actions 명의로 등록되는지, 리뷰 전 `pending`에서 리뷰 완료 후 `success`로 바뀌는지, 미해결 지적은 `failure`인지 확인합니다. 이때 필요한 권한으로 PR 댓글과 리뷰 스레드가 모두 조회되는지도 확인합니다.
4. 각 저장소 **Settings → Rules → Rulesets**에서 기본 브랜치(`main`)를 대상으로 하는 기존 branch ruleset을 엽니다(**Enforcement status: Active**). **Require status checks to pass → Add checks**에서 기존 필수 CI를 유지한 채, 이름이 정확히 `codex-review`인 **커밋 상태**를 추가하고 **Expected source**를 **GitHub Actions**로 지정합니다(API의 `required_status_checks` 항목은 `context: codex-review`, `integration_id`: GitHub Actions 앱 ID). 동명의 Actions job은 추가하지 않습니다. GitHub Actions가 출처 목록에 없거나 실제 발행 출처가 다르면 파일럿에서 확인한 뒤 적용하고, 임의 출처(`Any source`)로 대체하지 않습니다. PR 필수 규칙을 유지하고 이 검사를 건너뛰는 bypass는 추가하지 않습니다. 이 템플릿은 `merge_group`을 지원하지 않으므로 merge queue가 없는 규칙에서 사용합니다.
5. **Settings → General → Pull Requests**에서 **Allow auto-merge**(`allow_auto_merge: true`)와 **Allow squash merging**(`allow_squash_merge: true`)을 켭니다. 그런 다음 권한이 있는 운영자가 PR마다 자동 병합을 예약합니다. 조건이 이미 충족된 PR은 명령 즉시 병합될 수 있습니다.

   ```sh
   gh pr merge <PR_URL> --auto --squash
   ```

## 판정과 문제 해결

- Codex 봇의 PR 일반 댓글 중 `codex-review-state` 표지가 있는 가장 최근 댓글(수정 시각, 동률이면 댓글 ID)을 사용합니다. 현재 head의 `code_review`가 `completed`이고 미해결 지적이 없어야 합니다. `security_review`가 있으면 같은 head에서 동일 조건을 충족해야 합니다. Codex가 시작한 리뷰 스레드는 이전 커밋의 것까지 모두 해결되어야 합니다. 예전 지적이 모두 해결되었다면 `has_any_findings: true` 자체는 차단하지 않습니다. 봇의 👍만으로는 통과하지 않습니다.
- 상태가 누락·진행 중·다른 SHA이거나 지원하는 형식이 아니면 `pending`, 현재 리뷰가 실패했거나 미해결 Codex 지적이 있으면 `failure`입니다. Dependabot 작성 PR은 Codex만 면제되어 `success`이며 CI는 그대로 필수입니다. GitHub 상태는 PR별이 아니라 SHA별이므로 한 저장소의 열린 PR들이 동일 SHA를 공유하면 모두 통과해야 합니다.
- 기본 브랜치를 대상으로 하는 PR의 열기·새 커밋·다시 열기는 `pull_request_target`으로, PR 일반 댓글의 생성·수정은 `issue_comment`로 처리합니다. `pull_request_target`은 PR 브랜치가 아닌 기본 브랜치의 워크플로를 사용합니다. Fork PR에도 상태 쓰기 권한이 부여될 수 있지만, PR 코드를 받거나 실행하지 않으므로 평가합니다. Dependabot이 작성하거나 트리거한 PR 이벤트는 건너뛰고 댓글·예약·수동 실행에서 확인합니다.
- 리뷰·인라인 댓글·스레드 해결 이벤트로는 실행하지 않습니다. 매시 07분과 37분(UTC)의 예약 실행과 기본 브랜치에서의 수동 실행은 열린 PR 전체를 다시 평가합니다. 스레드 해결은 다음 예약 실행에 반영됩니다(30분 간격이며 GitHub 예약 지연은 별도). 예약 실행이 지연되거나 비활성화되면 기본 브랜치에서 수동 실행합니다.
- API 조회 오류는 해당 SHA에 `pending`을 쓰려고 시도하고 실행 로그에 실패를 남깁니다. API 장애로 쓰기까지 실패하거나, 이미 통과한 동일 SHA에 새 지적이 생겼는데 아직 다음 평가가 실행되지 않았다면 예전 `success`가 남을 수 있습니다. 상태 갱신과 GitHub 병합은 원자적이지 않습니다. 이상이 확인되면 자동 병합을 끄고, 재평가로 상태가 바로잡힐 때까지 기다립니다. 이전 SHA의 `success`는 새 커밋에 적용되지 않습니다.
- GitHub Actions 출처 고정은 워크플로 파일까지 고정하지 않습니다. 동일 저장소에서 워크플로를 편집·실행할 수 있는 쓰기 권한자는 신뢰 경계 안에 두고, `statuses: write`를 가진 다른 워크플로에는 `codex-review` 이름을 사용하지 않습니다. 문제가 생기면 필수 상태부터 제거하지 말고 자동 병합을 중지한 뒤 중앙 코드와 caller SHA를 수정·검증합니다.
