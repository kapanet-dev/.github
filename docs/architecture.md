<!-- SPDX-License-Identifier: AGPL-3.0-only -->
# KAPA 현행 구조

## 두 대상과 공통 에이전트 도구

- **수험생**은 기출문제와 1차 최종 정답을 확인하고, 문항의 쟁점을 법령·실무기준 및 판례와 대조한다.
- **실무자**는 업무별 스킬을 따라 적용 근거와 판본을 확인하고, 필요할 때 시장 데이터를 조회한다.
- **공통 도구**는 양쪽의 작업을 지원한다. `agent-kit`으로 환경을 준비하고, 스킬로 작업 순서를 정하며, MCP로 자료를 찾는다. 양쪽에서 같은 근거를 쓸 때는 원본의 식별자와 판본을 참조해 대상별 복사본이 서로 달라지는 일을 막는다.

수험생과 실무자는 목적에 따라 [시험 안내](https://kapanet-dev.github.io/exams/), [시장 데이터](https://kapanet-dev.github.io/market-data/), [법령·실무기준](https://kapanet-dev.github.io/standards/), [스킬](https://kapanet-dev.github.io/skills/)을 함께 활용한다.

## 현행 저장소와 배포 경계

문항과 근거 원문을 찾을 때는 기본 로컬 MCP `kapa`를 쓴다. 아파트 거래가 필요하면 별도 서버 `kapa-data`를 선택해 등록하고, 먼저 `get_data_coverage`로 해당 지역과 계약월을 확인한다. 전국 수집 목표와 실제 조회 범위는 다르다. 두 서버는 서로 호출하거나 자격증명을 공유하지 않는다.

| 저장소 | 책임 | 구현된 인터페이스 | 제안·검토 중인 범위 |
| --- | --- | --- | --- |
| [kapa_exam](https://github.com/kapanet-dev/kapa_exam) | 기출문제 정리 | `first/`·`second/` 문항별 LaTeX, 1차 최종 정답 | — |
| [kapa_skills](https://github.com/kapanet-dev/kapa_skills) | 법령·실무기준과 읽기 순서 안내 | 원문 컬렉션과 업무별 스킬 | 사례 조회부터 평가서 문안 검토까지 시나리오별 도구 연결 |
| [kapa_knowledge](https://github.com/kapanet-dev/kapa_knowledge) | 쟁점과 출처 연결 | [쟁점 지도와 판례 읽기](https://github.com/kapanet-dev/kapa_knowledge/blob/main/docs/START.md), 조문 참조 | 판본별 주장과 반대 근거 관리, 개정 영향 검토 대기열 |
| [kapa_mcp](https://github.com/kapanet-dev/kapa_mcp) | 학습·근거 자료 조회 | `kapa`로 문항·지식·원문 조회 및 격리 조판 | 사건별 근거 묶음과 연계 |
| [kapa_runtime](https://github.com/kapanet-dev/kapa_runtime) | 공공데이터 수집·검증·릴리스 | 선택 MCP `kapa-data`로 아파트 거래 조회 | 과거 규제 근거 검증, 다중 사용자 공간 분석 전환 |
| [agent-kit](https://github.com/kapanet-dev/agent-kit) | 에이전트 환경 준비 | 초기 설정 안내와 `tools/` | — |
| [.github](https://github.com/kapanet-dev/.github) | 공통 정책과 기여 절차 | [공통 규칙](../CONVENTIONS.md), 재사용 워크플로 | — |
| [kapanet-dev](https://github.com/kapanet-dev/kapanet-dev) | 계정 소개 | 프로필 README | — |
| [kapanet-dev.github.io](https://github.com/kapanet-dev/kapanet-dev.github.io) | 문서 통합 | [역할별 시작 안내](https://kapanet-dev.github.io/) | — |

제안 열은 [M7 로드맵](../scripts/ops/roadmap_spec.py)의 검토 항목 중 일부다. ‘—’는 이 표에 따로 적은 제안이 없다는 뜻이다. [2026-11-10 설계 보관본](https://github.com/kapanet-dev/kapa_runtime/tree/main/docs/design)은 설계 배경을 설명한다. 실제 설치와 지원 범위는 각 저장소의 README에서 확인한다.

## 제안 — 부분 통합 판단 기준

[실무기준 탐색 안내](https://github.com/kapanet-dev/kapa_skills/pull/87)와 [쟁점·판례 탐색](https://github.com/kapanet-dev/kapa_knowledge/pull/26)처럼 같은 근거를 다루는 `kapa_skills`와 `kapa_knowledge`부터 부분 통합을 검토한다. 먼저 원본 참조와 연동 검사를 공유한다. 이후에도 같은 변경에 양쪽 PR이 반복해서 필요하거나 판본 불일치가 생기는지 병합 이력과 CI 결과로 확인한다.

한 PR에서 함께 검증하는 이점이 이전 비용보다 크고 기존 설치 경로와 고정판을 재현할 수 있을 때 통합한다. 시험 자료의 공개 범위 검사, MCP 패키지 배포, 데이터 수집·게시, 사이트 배포는 각각의 권한과 독립 배포·복구 절차를 유지한다. 전체 모노레포는 이 경계를 보존하면서 공통 CI만으로 해소하기 어려운 연동 비용을 더 줄일 수 있을 때 재검토한다.
