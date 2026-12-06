<!-- SPDX-License-Identifier: AGPL-3.0-only -->
조회일 2026-12-06, 공식 문서 기준; 설치 전 최신 문서 확인

# Repomix

선택한 파일을 모델에 전달하기 전에 하나의 문서로 묶습니다.

## 설치와 사용

[공식 README](https://github.com/yamadashy/repomix)의 전역 설치 명령:

```sh
npm install -g repomix
```

먼저 저장소의 Repomix 설정에 실행할 명령이 있는지 검토합니다. 신뢰할 수 있는 설정임을 확인한 뒤 저장소 루트에서 `repomix --include "src/**/*.ts" --compress`로 TypeScript 소스의 구조만 모읍니다. 기본 출력 `repomix-output.xml`을 열어 대상 파일과 누락된 본문을 확인합니다. 구현 세부가 필요한 리뷰에는 압축이 적합하지 않을 수 있습니다.

## 권한과 되돌리기

로컬 묶음 생성 자체에는 모델 API 토큰이나 코드 업로드가 필요하지 않습니다. 다만 [파일 프로세서](https://repomix.com/guide/configuration#file-processors)를 지정한 로컬 설정은 파일을 묶기 전에 사용자 권한으로 임의의 셸 명령을 실행할 수 있습니다. 그 명령은 파일을 읽거나 외부로 전송할 수 있습니다. 웹 서비스나 에이전트에 결과물을 제공하는 시점부터 전송 범위가 달라집니다. 묶음에 비밀이나 비공개 코드가 없는지 검토하고 커밋하지 않습니다. 생성한 출력물을 삭제하고 `npm uninstall -g repomix`로 CLI를 제거합니다.

[공식 설치·사용 안내](https://github.com/yamadashy/repomix) · [공식 저장소·라이선스](https://github.com/yamadashy/repomix)
