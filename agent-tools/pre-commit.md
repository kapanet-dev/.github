<!-- SPDX-License-Identifier: AGPL-3.0-only -->
조회일 2026-12-06, 공식 문서 기준; 설치 전 최신 문서 확인

# pre-commit

저장소가 지정한 훅으로 에이전트와 사람이 같은 검사를 실행합니다.

## 설치와 사용

격리한 Python 환경에서 [공식 설치 명령](https://pre-commit.com/#installation)을 사용합니다.

```sh
pip install pre-commit
```

기존 `.pre-commit-config.yaml`이 있다면 덮어쓰지 말고 `repo`, `rev`, `hooks`를 검토합니다. 없으면 `pre-commit sample-config`의 출력을 검토해 파일을 작성합니다. 검토한 훅만 남겨 리비전을 고정하고 `pre-commit install`로 현재 복제본에 연결합니다. `pre-commit run --all-files`로 Git 추적 파일 중 [각 훅의 파일 필터](https://pre-commit.com/#filtering-files-with-types)에 맞는 파일을 검사한 뒤 변경된 diff를 확인합니다.

## 권한과 되돌리기

공개 훅 설치에는 저장소 쓰기 토큰이 필요하지 않습니다. 첫 실행 때 훅 저장소와 의존성을 내려받으며, 훅은 사용자 권한으로 파일을 읽거나 수정하고 네트워크로 전송할 수 있습니다. 전송 여부는 프레임워크가 아니라 개별 훅을 확인해야 합니다. `pre-commit uninstall`로 Git 훅부터 해제한 뒤 해당 환경에서 `pip uninstall pre-commit`을 실행합니다. 공유 설정과 훅이 고친 파일은 별개이므로 자동 삭제하지 않습니다.

[공식 설치·사용 안내](https://pre-commit.com/) · [공식 저장소·라이선스](https://github.com/pre-commit/pre-commit)
