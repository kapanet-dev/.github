<!-- SPDX-License-Identifier: AGPL-3.0-only -->
# KAPANET-DEV

> **비공식 프로젝트입니다.** 한국산업인력공단(Q-Net), 국토교통부, 한국감정평가사협회와 무관하며, 이들 기관의 승인·후원을 받지 않았습니다. 공식 정답·법령 해석·감정평가 결과를 보증하지 않으니 중요한 판단은 원문과 공식 자료로 확인하세요.
>
> *Unofficial project — not affiliated with or endorsed by HRDK (Q-Net), the Ministry of Land, Infrastructure and Transport (MOLIT), or the Korea Association of Property Appraisers.*

KAPANET-DEV는 감정평가사 수험생과 감정평가 실무자를 위한 자료·도구 허브입니다. 수험생은 기출문제와 출제 통계를, 실무자는 법령과 실무기준을 찾아볼 수 있습니다. 두 그룹 모두 AI 도구로 자료를 검색할 수 있습니다.

[최종 목표와 작업 순서](https://github.com/kapanet-dev/.github/blob/main/docs/mission.md) · [GitHub 로드맵](https://github.com/users/kapanet-dev/projects/1)

**시작하기** [kapanet.dev](https://kapanet.dev/)에서 역할(수험·실무·AI 도구 사용·개발)에 맞는 안내를 고르세요. 기본 로컬 MCP `kapa`는 [kapa_mcp 안내](https://kapanet.dev/kapa_mcp/)대로 설치합니다. 아파트 거래 조회 MCP `kapa-data`는 **선택**이며 `kapa`와 별도로 [kapa_runtime 안내](https://github.com/kapanet-dev/kapa_runtime#로컬-데이터-조회-mcp)에 따라 등록합니다. 없어도 `kapa`는 그대로 동작하고, 두 서버는 서로 호출하거나 자격증명을 공유하지 않습니다.

[현행 구조와 저장소별 구현·제안 기능](https://github.com/kapanet-dev/.github/blob/main/docs/architecture.md)

[기여·데이터 이용을 위한 공통 규칙](https://github.com/kapanet-dev/.github/blob/main/CONVENTIONS.md)

## 공개 저장소

- [.github](https://github.com/kapanet-dev/.github) — 공통 기여 안내, 프로필과 재사용 워크플로.
- [agent-kit](https://github.com/kapanet-dev/agent-kit) — 에이전트 초기 설정, 범용 스킬과 [도구 목록](https://github.com/kapanet-dev/agent-kit/tree/main/tools).
- [kapa_exam](https://github.com/kapanet-dev/kapa_exam) — 감정평가사 1차·2차 시험 기출문제.
- [kapa_knowledge](https://github.com/kapanet-dev/kapa_knowledge) — 감정평가 관련 지식과 출처.
- [kapa_mcp](https://github.com/kapanet-dev/kapa_mcp) — 감정평가 자료를 로컬 AI 도구에 연결하는 MCP 서버.
- [kapa_runtime](https://github.com/kapanet-dev/kapa_runtime) — 공공 실거래 데이터 수집·검증 런타임과 선택 거래 조회 MCP `kapa-data`. 실거래 자료는 전국을 대상으로 수집합니다. 현재 조회 가능한 지역과 계약월은 `get_data_coverage`로 확인하세요.
- [kapa_skills](https://github.com/kapanet-dev/kapa_skills) — 감정평가 관련 스킬과 안내.
- [kapanet-dev.github.io](https://github.com/kapanet-dev/kapanet-dev.github.io) — 허브(통합 문서) 사이트 소스.

[문서 사이트](https://kapanet.dev/) · [PyPI: kapa-mcp](https://pypi.org/project/kapa-mcp/) · [MCP Registry: io.github.kapanet-dev/kapa-mcp](https://registry.modelcontextprotocol.io/?q=io.github.kapanet-dev%2Fkapa-mcp)

## English summary

Start at [the hub](https://kapanet.dev/) for exam resources, appraisal references and tools. Use the local `kapa` MCP for research. The optional `kapa-data` server reads a separate local snapshot. Check available regions and contract months with `get_data_coverage`.
