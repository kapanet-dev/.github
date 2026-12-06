<!-- SPDX-License-Identifier: AGPL-3.0-only -->
조회일 2026-12-06, 공식 문서 기준; 설치 전 최신 문서 확인

# actionlint

GitHub Actions YAML과 표현식의 오류를 실행 전에 찾습니다.

## 설치와 사용

macOS에서 [공식 설치 안내](https://github.com/rhysd/actionlint/blob/main/docs/install.md#macos)의 Homebrew 명령을 사용합니다.

```sh
brew install actionlint
```

기본 검사에는 별도 설정 파일이 필요하지 않습니다. 워크플로가 있는 Git 저장소에서 `actionlint`를 실행해 진단 위치를 확인합니다. 예를 들어 YAML 키 오타나 신뢰할 수 없는 이벤트 값을 셸 코드에 직접 넣은 부분을 찾을 수 있습니다. 외부 ShellCheck·Pyflakes 연동 여부에 따라 검사 범위가 달라집니다.

## 권한과 되돌리기

로컬 CLI는 워크플로를 정적으로 검사합니다. GitHub에 코드를 올리거나 Actions 실행 권한을 부여할 필요가 없습니다. 온라인 플레이그라운드에 비공개 YAML을 붙여 넣지 않습니다. `brew uninstall actionlint`로 제거합니다. 별도로 CI 단계를 추가했다면 그 단계만 되돌립니다.

[공식 설치·사용 안내](https://github.com/rhysd/actionlint/blob/main/docs/install.md) · [공식 저장소·라이선스](https://github.com/rhysd/actionlint)
