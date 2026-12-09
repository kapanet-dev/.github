<!-- SPDX-License-Identifier: AGPL-3.0-only -->
# 기여 안내

이 문서는 `kapanet-dev` 저장소의 공통 안내입니다. 각 저장소에 별도 안내나 양식이 있으면 그 저장소의 검증·릴리스 규칙을 따라 주세요.

## 이슈부터 시작하기

- 먼저 기존 이슈와 [로드맵](https://github.com/users/kapanet-dev/projects/1)을 확인해 주세요. 사용 질문은 [Q&A](https://github.com/kapanet-dev/.github/discussions/categories/q-a)에 남겨 주세요.
- 작업은 실제 변경할 저장소의 이슈에서 추적합니다. 문제가 무엇인지, 완료를 어떻게 확인할지 적어 주세요. 분류 권한이 없다면 해당하는 마일스톤과 라벨을 본문에 제안해 주세요.
- 로드맵 작업에는 해당 마일스톤을 지정합니다: M0 로드맵 운영, M1 병합 자동화, M2 데이터 수집 이전, M3 1차 유효 문항 검토, M4 개정·보류 문항, M5 MCP 배포, M6 보안·의존성, M7 실무자 지원.
- 라벨은 작업 종류(`type:bug`, `type:task` 등)와 범위(`area:ci`, `area:data`, `area:docs` 등)를 구분합니다. 필요하면 `priority:*`, `needs:review`, `blocked`를 추가합니다.

## PR 제출과 병합

1. PR에 변경 이유와 확인 결과를 적고, 작업 이슈를 `Refs kapanet-dev/<repo>#N` 형식으로 연결해 주세요. `changes/` 방식을 쓰는 저장소에서는 `changes/<slug>.md` 변경 기록 조각을 추가합니다. 그 외에는 해당 저장소의 변경 기록 방식을 따릅니다.
2. Codex 리뷰를 확인합니다. 지적을 수정해 푸시한 뒤 해당 스레드를 해결 처리하고 `@codex review`로 재검토를 요청합니다. 수정하지 않는 지적은 근거를 남긴 뒤 해결합니다.
3. 필수 CI가 모두 통과하고, 현재 PR head의 Codex 리뷰가 완료되어 미해결 지적·스레드가 없을 때만 squash 병합합니다. 해당 저장소의 추가 필수 검사와 검토도 통과해야 합니다.

비밀값, 개인정보, 기기별 절대 경로는 커밋하거나 공개 이슈·PR·로그에 남기지 마세요. 취약점은 해당 저장소의 GitHub 비공개 취약점 제보 기능을 이용해 주세요.
