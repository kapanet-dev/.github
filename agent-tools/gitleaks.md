<!-- SPDX-License-Identifier: AGPL-3.0-only -->
조회일 2026-12-06, 공식 문서 기준; 설치 전 최신 문서 확인

# Gitleaks

Git 이력의 변경에서 키와 비밀번호로 의심되는 문자열을 찾습니다.

## 설치와 사용

[공식 설치 예](https://github.com/gitleaks/gitleaks#installing)(Homebrew):

```sh
brew install gitleaks
```

저장소 루트에서 `gitleaks git --redact .`로 기본 규칙을 사용해 이력을 검사하고 출력의 민감 값을 가립니다. 커밋되지 않은 파일까지 검사했다는 뜻은 아닙니다. 탐지되면 파일·커밋 위치를 확인하고 실제 키라면 노출된 키부터 폐기합니다. 예외는 필요한 항목만 검토 후 추가합니다.

## 권한과 되돌리기

위 CLI 검사는 로컬 이력을 읽으며 코드 업로드나 GitHub 토큰이 필요하지 않습니다. 보고서·로그에도 발견 위치 등 민감 정보가 남을 수 있습니다. 별도 Actions 통합과 구분합니다. `brew uninstall gitleaks`로 제거하고 생성한 보고서만 정리합니다. 공식 저장소는 기능 개발을 마쳤으며 향후 릴리스를 보안 패치로 한정한다고 명시합니다.

[공식 설치·사용 안내](https://github.com/gitleaks/gitleaks) · [공식 저장소·라이선스](https://github.com/gitleaks/gitleaks)
