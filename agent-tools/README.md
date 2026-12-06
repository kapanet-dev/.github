<!-- SPDX-License-Identifier: AGPL-3.0-only -->
# 에이전트 작업 도구

리뷰할 변경을 좁히려면 Open Code Review, 세션 비용을 먼저 측정하려면 ccusage, 같은 저장소에서 반복되는 비용을 줄이려면 TokenEconomizer를 살펴봅니다. 각 도구 이름을 누르면 공식 설치 명령, 사용 예, 제거 순서와 데이터 전송 범위를 볼 수 있습니다. 아래 명령은 설치·실행 테스트가 아니라 공식 문서를 대조한 예입니다.

| 도구 | 범주와 용도 | 도구 라이선스 | 지원 에이전트·실행 방식 | 설치 또는 시작 예 | 확인일 | 주의점 |
| --- | --- | --- | --- | --- | --- | --- |
| [Open Code Review](open-code-review.md) | 코드 리뷰: Git 변경과 주변 코드를 읽고 줄 단위 리뷰 의견을 생성합니다 | Apache-2.0 | 독립 CLI; Claude Code·Codex·Cursor·opencode 등 | `npm install -g @alibaba-group/open-code-review` | 2026-12-06 | 모델에 변경 파일·주변 코드 전송 |
| [TokenEconomizer](tokeneconomizer.md) | 비용 절감: 미사용 도구와 반복 실패를 줄이며, 저장소 규칙 학습은 기본적으로 꺼져 있습니다 | MIT | Claude Code·Codex·Copilot CLI·Pi; opencode 등 실험적 | Pi: `pi install git:github.com/microsoft/TokenEconomizer` | 2026-12-06 | 호스트별 기능 차이·추가 모델 호출 |
| [AGENTS.md](agents-md.md) | 지시 파일: 빌드·검사·작업 경계를 에이전트가 찾을 수 있는 파일에 기록합니다 | MIT (공식 저장소) | Codex·opencode 등 | 설치 없음: `AGENTS.md` 작성 | 2026-12-06 | 지시문은 권한 통제가 아님 |
| [Repomix](repomix.md) | 컨텍스트 준비: 선택한 파일을 모델에 전달하기 전에 하나의 문서로 묶습니다 | MIT | 독립 CLI; Claude Code·Codex 등 스킬 별도 | `npm install -g repomix` | 2026-12-06 | 묶음 파일을 그대로 공유하지 않기 |
| [ccusage](ccusage.md) | 사용량 관찰: 로컬 세션 기록으로 호스트별 토큰 사용량과 추정 비용을 집계합니다 | MIT | Claude Code·Codex·opencode 등 | 일회 실행: `npx ccusage@latest` | 2026-12-06 | 추정 비용은 청구서가 아님 |
| [Gitleaks](gitleaks.md) | 비밀 탐지: Git 이력의 변경에서 키와 비밀번호로 의심되는 문자열을 찾습니다 | MIT | 에이전트 독립 CLI | `brew install gitleaks` | 2026-12-06 | 검출은 폐기·재발급을 대신하지 않음 |
| [pre-commit](pre-commit.md) | 커밋 전 검사: 저장소가 지정한 훅으로 에이전트와 사람이 같은 검사를 실행합니다 | MIT | 에이전트 독립 Git 훅 | `pip install pre-commit` | 2026-12-06 | 훅은 내려받은 코드를 실행함 |
| [actionlint](actionlint.md) | 워크플로 검사: GitHub Actions YAML과 표현식의 오류를 실행 전에 찾습니다 | MIT | 에이전트 독립 CLI | `brew install actionlint` | 2026-12-06 | 워크플로 실행 결과를 보장하지 않음 |

독립 CLI는 에이전트 플러그인이라는 뜻이 아닙니다. 터미널에서 사람이 직접 실행할 수 있습니다. 설치 명령은 해당 패키지 관리자가 있는 환경의 예이며, 설치 전 대상 버전·권한·공급자를 확인합니다.
