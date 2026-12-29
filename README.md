<!-- SPDX-License-Identifier: AGPL-3.0-only -->
# KAPANET-DEV 공통 GitHub 설정

**작업을 시작하기 전에** [최종 목표와 작업 순서](docs/mission.md) → [현행 구조](docs/architecture.md) → [실무 로드맵](docs/practitioner-roadmap.md) → [진행 보드](https://github.com/users/kapanet-dev/projects/1)를 확인하세요.

> **비공식 프로젝트입니다.** 한국산업인력공단(Q-Net), 국토교통부, 한국감정평가사협회와 무관하며, 이들 기관의 승인·후원을 받지 않았습니다. 공식 정답·법령 해석·감정평가 결과를 보증하지 않으니 중요한 판단은 원문과 공식 자료로 확인하세요.
>
> *Unofficial project — not affiliated with or endorsed by HRDK (Q-Net), the Ministry of Land, Infrastructure and Transport (MOLIT), or the Korea Association of Property Appraisers.*

[![visitors](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/kapanet-dev/.github/traffic/.traffic/badge-views.json)](https://github.com/kapanet-dev/.github)
[![clones](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/kapanet-dev/.github/traffic/.traffic/badge-clones.json)](https://github.com/kapanet-dev/.github)

이 저장소는 `kapanet-dev` 계정의 공통 기여 안내, 프로필, 재사용 워크플로와 저장소 운영 도구를 관리합니다.

1. **계정 공통 커뮤니티 기본값.** [이슈 양식](.github/ISSUE_TEMPLATE), [토론 양식](.github/DISCUSSION_TEMPLATE), [기여 안내](CONTRIBUTING.md), [보안 정책](SECURITY.md), [PR 양식](PULL_REQUEST_TEMPLATE.md)을 관리합니다. GitHub는 자체 파일이나 양식이 없는 저장소에 해당 기본값을 적용합니다.
2. **프로필.** [프로필 README](profile/README.md)는 감정평가사 수험생과 감정평가 실무자를 위한 KAPANET-DEV 허브와 공통 AI 도구를 소개합니다.
3. **재사용 워크플로.** [트래픽 집계](docs/traffic.md)는 공개 저장소의 GitHub 조회수와 clone 수를 매일 보존하고 배지로 표시합니다. [Codex 리뷰 게이트](docs/codex-gate.md)는 기존 CI와 별도로 PR의 현재 커밋에 `codex-review` 상태를 기록합니다. 각 저장소는 [중앙 게이트](.github/workflows/codex-gate.yml)를 [호출자 템플릿](templates/codex-gate.yml)에서 검토된 전체 커밋 SHA로 고정해 적용합니다. `pull_request_target`, `schedule`, `issue_comment`를 사용하고 PR 코드는 가져오거나 실행하지 않습니다.
4. **저장소 운영 스크립트.** [운영 도구 안내](scripts/ops/README.md)는 PR 리뷰·병합 후보 점검, 라벨 관리, 로드맵 이슈와 프로젝트 동기화에 쓰는 명령과 권한을 설명합니다.
5. **테스트.** [테스트 모음](tests)은 합성 API 응답과 임시 로컬 Git 저장소로 트래픽 집계, Codex 판정, 운영 도구를 검증합니다. [CI](.github/workflows/ci.yml)도 같은 테스트를 실행합니다.

## 어디에 무엇이 있나요?

| 찾는 내용 | 위치 |
| --- | --- |
| 저장소 공통 기여 양식과 정책 | [이슈](.github/ISSUE_TEMPLATE) · [토론](.github/DISCUSSION_TEMPLATE) · [기여](CONTRIBUTING.md) · [보안](SECURITY.md) · [PR](PULL_REQUEST_TEMPLATE.md) |
| 시험·시장 자료 분류 | [분류 기준과 갱신 절차](docs/classification.md) |
| 작업 전 확인할 계정 공통 규칙 | [데이터 라이선스·병합·배포 체크리스트](CONVENTIONS.md) |
| 계정 소개 | [프로필 README](profile/README.md) |
| 공개 저장소 트래픽 집계 연결과 배지 | [트래픽 운영 안내](docs/traffic.md) |
| Codex 리뷰 상태 확인과 게이트 적용 | [Codex 게이트 운영 안내](docs/codex-gate.md) |
| PR·이슈·프로젝트 운영 명령 | [운영 도구 안내](scripts/ops/README.md) |
| 로컬 검증 | [테스트 모음](tests) |
| 에이전트 도구 0단계 설정과 범용 스킬 키트 | [agent-kit](https://github.com/kapanet-dev/agent-kit) · [도구 목록](https://github.com/kapanet-dev/agent-kit/tree/main/tools) |
| KAPA 로드맵과 에픽 | [KAPA 프로젝트 보드](https://github.com/users/kapanet-dev/projects/1) · [이 저장소의 이슈](https://github.com/kapanet-dev/.github/issues) |

## 로컬 검증

저장소 루트에서 Python 3.12 이상으로 실행합니다. 외부 패키지, 네트워크, secret은 필요하지 않습니다.

```sh
python -I -B -m unittest discover -s tests -v
```

## 라이선스

[GNU AGPL version 3 only](LICENSE), SPDX `AGPL-3.0-only`. [공통 작업 규칙](CONVENTIONS.md)과 각 파일의 SPDX 헤더를 확인하세요.

이전 릴리스와 커밋은 계속 GPL-3.0-only로 이용할 수 있습니다.
