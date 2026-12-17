<!-- SPDX-License-Identifier: AGPL-3.0-only -->
# KAPA 현행 구조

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
