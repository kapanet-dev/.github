<!-- SPDX-License-Identifier: AGPL-3.0-only -->
# KAPANET-DEV 최종 목표와 작업 시작점

수험생과 감정평가 실무자가 Claude나 Codex에 [허브 주소](https://kapanet.dev/)를 알려 주거나 MCP를 설치하면, 에이전트가 업무 절차를 찾고 적용 근거와 데이터를 대조해 사용자가 다시 확인할 수 있는 답을 제공한다.

아래는 목표 설계다. 착수 전 [현행 구조](architecture.md), [진행 보드](https://github.com/users/kapanet-dev/projects/1), 담당 이슈와 실제 배포판을 확인한다. 보드 접근이 제한되면 아래 상위 이슈에서 시작한다.

## 두 가지 진입 경로

- 허브에서는 수험생과 실무자 안내를 같은 깊이에 둔다. 각 안내에서 필요한 입력, 수행 순서, 원문과 데이터, 검증 예시를 직접 찾을 수 있게 한다. 웹 접근이 불가능하면 필요한 자료를 사용자에게 명시한다.
- MCP에서는 같은 요청을 도구로 재현한다. 기본 kapa로 시험 원문과 법령·판례를 찾는다. 별도 kapa-data는 검증된 로컬 ACTIVE 스냅샷의 거래 자료 범위에서만 사용한다. 설치된 도구와 지원 범위를 먼저 확인한다.
- Skills에 작업 순서와 판단 기준을, Knowledge에 출처와 판본 및 인용 위치를 둔다. 도구와 허브는 같은 분류와 단위를 사용한다. 원자료를 찾지 못한 경우 근거를 추정하지 않는다.

## 사용자가 결과를 검증하는 방법

### 수험생

특정 회차의 문제를 요청하면 원문 위치, 당시 기준일의 법령과 현재 판본, 적용 조문과 변경 이유를 연결한다. 적용 시점이 불명확하면 판정을 보류한다. 1차는 공개 가능한 원문과 개정문을 구별하고 개정 이력과 난이도 1~4를 같은 문항에서 추적한다. 표시 배점 2.5점과 난이도는 독립적이다.

1·2차 모두 영역과 주제에서 회차별 문항으로 돌아갈 수 있어야 한다. 구법 문항은 논점별 현행 분류에 한 번만 합산하고 대응표를 별도로 제공한다. 2차는 소문항 기준 빈도와 배점 가중치를 구분하고 예시 답안은 원문과 구분한다.

### 실무자

토지 평가를 요청하면 대상·목적·기준시점을 확인한다. 실무기준과 법령의 시행일·경과규정, 관련 판례의 사실관계를 대조한 뒤 인근 지역과 비교표준지 후보, 거래·임대 사례의 선정 및 제외 이유를 제시한다. 시점수정에 사용한 지표의 지역·기간·단위, 산식과 중간값을 남긴다. 자료가 부족하면 추가 입력과 전문가 판단이 필요한 지점을 밝힌다.

전국 세부 지역의 공시가격 원본과 연중 재공시, 거래·임대, 지가·가격지수와 수익률을 연결한다. 목표 범위와 실제 수록 범위를 구별한다. 미지원, 미수집, 조회 결과 없음, 관측값 0을 각각 표시한다. [데이터 목록](datasets.md)과 [게시 절차](dataset-lifecycle.md)를 따른다. 신규분 우선, 잔여 한도 내 과거 누락 보충, 변경 메타데이터 기반 증분 검증과 중단 지점 재개를 기본으로 한다.

## 개선 과제의 위치

| 확인할 목표 | 상위 이슈와 구현 과제 |
| --- | --- |
| 공통 운영과 시험 관리 | [M0](https://github.com/kapanet-dev/.github/issues/12) · [M1 병합 자동화](https://github.com/kapanet-dev/.github/issues/5) · [M6 보안](https://github.com/kapanet-dev/.github/issues/10) · [M2 수집 자동화](https://github.com/kapanet-dev/.github/issues/6) · [M3 유효 문항](https://github.com/kapanet-dev/.github/issues/7) · [M4 개정·보류](https://github.com/kapanet-dev/.github/issues/8) |
| 시험 도구 | [M5](https://github.com/kapanet-dev/.github/issues/9) · [통계](https://github.com/kapanet-dev/kapa_mcp/issues/93) · [개정·난이도](https://github.com/kapanet-dev/kapa_mcp/issues/94) · [법령 시점](https://github.com/kapanet-dev/kapa_mcp/issues/95) |
| 데이터와 근거 | [M7 실무자 지원](https://github.com/kapanet-dev/.github/issues/11) · [M8 에이전트 환경](https://github.com/kapanet-dev/.github/issues/21) · [M9 법령 개정](https://github.com/kapanet-dev/.github/issues/27) |
| [실무 로드맵](practitioner-roadmap.md) | [M10](https://github.com/kapanet-dev/.github/issues/71) · [M11](https://github.com/kapanet-dev/.github/issues/72) · [M12](https://github.com/kapanet-dev/.github/issues/73) · [M13](https://github.com/kapanet-dev/.github/issues/74) · [통계 조회](https://github.com/kapanet-dev/kapa_mcp/issues/96) · [경로별 결과 대조](https://github.com/kapanet-dev/kapa_mcp/issues/83) |

## 다음 에이전트에게 남길 기록

1. 개선점을 발견하면 기존 이슈를 검색한다. 담당 저장소 이슈에 사용자 요청 예시, 현재 차이, 완료 조건, 영향받는 저장소와 다음 행동을 적는다.
2. 라벨·마일스톤·상위 이슈 체크리스트·프로젝트 보드를 연결한다. 자동 동기화 대상은 [명세](../scripts/ops/roadmap_spec.py)도 갱신한다. 비밀값이나 개인정보를 기록하지 않는다.
3. 같은 입력으로 허브와 MCP의 출처·판본·결과를 대조한다. 관련 HF 카드와 데이터, 도구, 문서 반영 여부 및 검증한 커밋을 이슈에 남긴다. 미해결 항목은 후속 이슈에 연결한다.
4. 통합 시 남은 이슈와 마일스톤을 새 저장소에 이전하고 링크를 검증한 뒤 기존 저장소를 정리한다. 진행 상태는 GitHub에서 관리하고 목표 변경 시 이 문서를 함께 수정한다.
