<!-- SPDX-License-Identifier: AGPL-3.0-only -->
조회일 2026-12-06, 공식 문서 기준; 설치 전 최신 문서 확인

# Open Code Review

Git 변경과 주변 코드를 읽고 줄 단위 리뷰 의견을 생성합니다.

## 설치와 사용

Git 2.41 이상이 필요합니다. [공식 CLI 설치 명령](https://github.com/alibaba/open-code-review#cli):

```sh
npm install -g @alibaba-group/open-code-review
```

1. 네이티브 모드에서는 `ocr config provider`로 승인된 엔드포인트를 정하고 `ocr config model`로 모델을 선택합니다.
2. 예를 들어 `ocr review --from main`은 현재 브랜치가 `main`에서 갈라진 뒤의 변경을 검토합니다. 인자 없는 `ocr review`는 미추적 파일까지 읽으므로 먼저 범위를 확인합니다.
3. Claude Code·Codex·Cursor 등에서는 [Agent Skills](https://github.com/alibaba/open-code-review#agent-skills)를, opencode에서는 [별도 통합 안내](https://github.com/alibaba/open-code-review/blob/main/plugins/open-code-review/opencode/README.md)를 따릅니다. 위임 모드는 OCR 전용 키 대신 호스트의 모델과 인증을 사용합니다.

## 권한과 되돌리기

원격 모델이면 diff뿐 아니라 도구가 읽은 파일 본문도 전송될 수 있습니다. 위임 모드도 오프라인을 뜻하지 않습니다. 로컬 변경 리뷰에 GitHub 쓰기 토큰은 필요하지 않습니다. [보안 설계 문서](https://github.com/alibaba/open-code-review/blob/main/ASSURANCE_CASE.md)에 따르면 대화형 공급자 설정에서 저장한 키는 사용자 설정 파일에 평문으로 남을 수 있습니다. 모델 키는 승인된 프로젝트로 제한하고 리뷰 결과는 적용 전에 사람이 확인합니다.

CLI만 설치했다면 `npm uninstall -g @alibaba-group/open-code-review`로 제거합니다. npm 제거와 별도로 사용자 설정에 저장된 자격증명을 지우고, 로컬에 세션별로 남는 JSONL 리뷰 기록을 확인해 보관할 필요가 없는 기록을 삭제합니다. 별도로 등록한 스킬·플러그인과 공급자 설정도 각각 해제하고, 이 용도로 발급한 키가 더는 필요하지 않으면 폐기합니다.

## 프로젝트 현황

2026-12-06 조회: [기본 브랜치 최근 커밋](https://github.com/alibaba/open-code-review/commit/22cfc246eec3436e19716c3f2af8a3d7a4bbbf38)은 12월 4일, 최신 릴리스는 [v1.14.9](https://github.com/alibaba/open-code-review/releases/tag/v1.14.9)(2026-12-04), 저장소 별은 58,397개였습니다.

[공식 설치·사용 안내](https://github.com/alibaba/open-code-review#how-to-use) · [공식 저장소·라이선스](https://github.com/alibaba/open-code-review)
