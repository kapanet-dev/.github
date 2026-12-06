<!-- SPDX-License-Identifier: AGPL-3.0-only -->
조회일 2026-12-06, 공식 문서 기준; 설치 전 최신 문서 확인

# TokenEconomizer

미사용 도구와 반복 실패를 줄이며, 저장소 규칙 학습은 기본적으로 꺼져 있습니다.

## 설치와 사용

Python 3.10 이상과 인증된 호스트가 필요합니다. [공식 설치 예](https://github.com/microsoft/TokenEconomizer#install) 중 사용하는 호스트 하나만 선택합니다. Pi는 `pi install git:github.com/microsoft/TokenEconomizer`로 설치하고 `/te status`로 확인합니다. Claude Code의 경우:

```sh
git clone https://github.com/microsoft/TokenEconomizer.git
claude plugin marketplace add "$PWD/TokenEconomizer"
claude plugin install tokeneconomizer@tokeneconomizer
```

Claude Code는 복제본을 유지해야 합니다. 코드를 검토한 뒤 신뢰할 프로젝트에서 `/tokeneconomizer:status`로 작동 여부를 확인하고, 최초 설치와 호스트 업데이트 후 `/tokeneconomizer:toolprune refresh-catalog`로 도구 목록을 갱신합니다. Codex는 같은 저장소의 Codex용 설치 절차와 훅 검토가 별도로 필요합니다. opencode는 실험적이며 도구 가지치기는 지원하지 않습니다.

## 권한과 되돌리기

[추가 모델 호출 안내](https://github.com/microsoft/TokenEconomizer/blob/main/plugin/README.md#model-calls-and-api-keys)에 따르면 반복 실패를 판정하거나 학습을 켜고 규칙을 제안할 때 호스트 모델을 호출할 수 있습니다. 이 호출에는 잘린 명령·오류 줄, 편집한 파일명 등 요약 정보가 들어가며 파일 본문이나 사용자 프롬프트는 보내지 않습니다. 요약에도 민감한 값이 남을 수 있고 호출 비용이 발생할 수 있습니다. 플러그인 전용 API 키는 필요하지 않습니다. 절감률은 작업과 호스트에 따라 달라집니다.

Claude Code에서 일시 중지하려면 `TE_DISABLE=1 claude`로 시작합니다. 제거 전 `/tokeneconomizer:repos`로 대상 저장소를 찾고 각각 `/tokeneconomizer:toolprune restore`로 도구를 복원합니다. 이후 `claude plugin uninstall tokeneconomizer@tokeneconomizer`, `claude plugin marketplace remove tokeneconomizer` 순으로 해제합니다. Pi는 `pi remove git:github.com/microsoft/TokenEconomizer`로 제거합니다. 학습 데이터 삭제는 별도입니다. [호스트별 복원 절차](https://github.com/microsoft/TokenEconomizer/blob/main/plugin/README.md)를 확인합니다.

## 프로젝트 현황

2026-12-06 조회: [기본 브랜치 최근 커밋](https://github.com/microsoft/TokenEconomizer/commit/7993da53b42288263e2837c96707a2fc30f90066)은 12월 1일, 최신 릴리스는 [v0.1.0](https://github.com/microsoft/TokenEconomizer/releases/tag/v0.1.0)(2026-10-26), 저장소 별은 8,412개였습니다. 기본 브랜치 문서와 릴리스의 지원 범위가 같다고 가정하지 않습니다.

[공식 설치·사용 안내](https://github.com/microsoft/TokenEconomizer#quick-start) · [공식 저장소·라이선스](https://github.com/microsoft/TokenEconomizer)
