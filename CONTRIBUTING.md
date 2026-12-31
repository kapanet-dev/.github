<!-- SPDX-License-Identifier: AGPL-3.0-only -->
# 기여 안내

이 문서는 KAPANET-DEV 저장소의 공통 안내입니다. 각 저장소에 별도 안내나 양식이 있으면 그 저장소의 검증·릴리스 규칙을 따라 주세요.

## 이슈부터 시작하기

- 먼저 기존 이슈와 [로드맵](https://github.com/users/kapanet-dev/projects/1)을 확인해 주세요. 사용 질문은 [Q&A](https://github.com/kapanet-dev/.github/discussions/categories/q-a)에 남겨 주세요.
- 작업은 실제 변경할 저장소의 이슈에서 추적합니다. 문제가 무엇인지, 완료를 어떻게 확인할지 적어 주세요. 분류 권한이 없다면 해당하는 마일스톤과 라벨을 본문에 제안해 주세요.
- 로드맵 작업에는 해당 마일스톤을 지정합니다: M0 로드맵 운영, M1 병합 자동화, M2 데이터 수집 이전, M3 1차 유효 문항 검토, M4 개정·보류 문항, M5 MCP 배포, M6 보안·의존성, M7 실무자 지원, M8 에이전트 기본 환경, M9 법령 개정, M10 토지·비교사례, M11 건물 원가, M12 통합 허브, M13 평가 분야 확장. [최종 목표와 작업 순서](docs/mission.md)에서 연결된 상위 이슈를 확인하세요.
- 라벨은 작업 종류(`type:bug`, `type:task` 등)와 범위(`area:ci`, `area:data`, `area:docs` 등)를 구분합니다. 필요하면 `priority:*`, `needs:review`, `blocked`를 추가합니다.

## PR 제출과 병합

1. PR에 변경 이유와 확인 결과를 적고, 작업 이슈를 `Refs kapanet-dev/<repo>#N` 형식으로 연결해 주세요. `changes/` 방식을 쓰는 저장소에서는 `changes/<slug>.md` 변경 기록 조각을 추가합니다. 그 외에는 해당 저장소의 변경 기록 방식을 따릅니다.
2. Codex 리뷰를 확인합니다. 지적을 수정해 푸시한 뒤 해당 스레드를 해결 처리하고 `@codex review`로 재검토를 요청합니다. 수정하지 않는 지적은 근거를 남긴 뒤 해결합니다.
3. [일반 코드리뷰 판정 기준](docs/codex-gate.md)에 따라 현재 PR head의 **동일한 SHA**에서 Codex 일반 코드리뷰 완료와 GitHub Actions 출처의 `codex-review` 성공을 확인합니다. 보안 전용 신호만으로는 승인하지 않습니다. Dependabot PR에도 같은 기준을 적용합니다. 필수 CI와 저장소별 CodeQL 등 추가 필수 검사를 통과하고 필수 검토를 마친 뒤 미해결 지적·스레드가 없을 때만 squash 병합합니다.

비밀값, 개인정보, 기기별 절대 경로는 커밋하거나 공개 이슈·PR·로그에 남기지 마세요. 취약점은 해당 저장소의 GitHub 비공개 취약점 제보 기능을 이용해 주세요.
