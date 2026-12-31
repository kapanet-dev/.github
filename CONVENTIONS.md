<!-- SPDX-License-Identifier: AGPL-3.0-only -->
# KAPANET-DEV 공통 작업 규칙

GitHub 계정과 Hugging Face(HF) 조직 `kapanet-dev`의 기여자·검토자가 새 저장소, PR, 데이터 릴리스를 준비할 때 쓰는 체크리스트입니다.
**KAPANET-DEV가 만든 부분과 가져온 원자료를 구분하고, 병합할 커밋과 배포할 데이터 판본을 각각 검증합니다.**

각 절의 **운영 결정**은 앞으로 적용할 기준입니다. **확인 근거**는 현재 구현이나 실제 예시이며, 모든 기존 자료가 이미 기준을 충족한다는 뜻은 아닙니다.

## 1. 무엇에 어떤 라이선스를 붙이나요?

- [ ] KAPANET-DEV가 권리를 가진 코드·문서·LaTeX 조판 마크업과 데이터 제품의 독자적인 편집·가공·스키마·카드는 **AGPL-3.0-only**로 배포합니다. `-or-later`가 아닙니다.
- [ ] 새 저장소에는 [AGPL v3 전문][agpl]과 적용 범위를 둡니다. 원문·원표·수치·정답·그림은 파일 안에 섞여 있어도 원출처의 조건을 따릅니다. 변환이나 집계가 원자료를 재허락할 권리를 만들지 않습니다.
- [ ] 주석이 가능한 자체 파일의 첫머리에 `SPDX-License-Identifier: AGPL-3.0-only`를 적습니다. Python·YAML은 `#`, LaTeX는 `%`, Markdown은 `<!-- … -->` 주석입니다. 실행 파일은 필요한 shebang을 보존합니다.
- [ ] HF 카드는 YAML front matter를 맨 앞에 유지합니다. `license: agpl-3.0`은 Hub 표기입니다. 본문 `라이선스` 절에는 `AGPL-3.0-only`의 대상과 원자료 조건을 나눠 씁니다. CSV·Parquet에는 주석 행을 끼워 넣지 않습니다.
- [ ] 권리와 적용 조건을 확인하지 않고 기존 파일의 라이선스 고지를 일괄 치환하지 않습니다. 이 저장소의 현재 [LICENSE](LICENSE)와 자체 파일 헤더는 AGPL-3.0-only이며, 이전 릴리스와 커밋은 계속 GPL-3.0-only로 이용할 수 있습니다.

| 원자료 | 재사용할 때 함께 남길 표시와 범위 |
| --- | --- |
| Q-Net 문항·최종 정답 | `출처: 한국산업인력공단(Q-Net)`. 1차 제25–37회(2014–2026)는 공공누리 제1유형입니다. 제19–24회에는 같은 공지를 적용하지 않습니다. 다른 자료도 해당 연도·공지를 확인합니다. |
| 국토교통부 실거래가 공공데이터 | 국토교통부 실거래가 공개시스템과 사용한 공공데이터포털 자료명·링크를 표시합니다. 서울 아파트 요약표라면 매매(15126469)와 전월세(15126474)를 모두 적습니다. |
| 한국부동산원 R-ONE | 서비스이용약관 제10조②에 따라 출처를 표시합니다. 저작자·시스템·조사명·통계표명/ID·원표 링크·조회일·가공 내역을 유지하고 공식 배포본과 구분합니다. |

**운영 결정:** 자체 데이터 제품까지 AGPL 적용, 원자료별 출처표시 유지.
**확인 근거:** [시험 자료 NOTICE][notice] · [LaTeX 헤더][sty] · [Markdown 헤더][kit] · [YAML 주석 예](.github/workflows/ci.yml) · [실거래가 카드][market] · [R-ONE 카드][rone] · [R-ONE 약관][terms].

## 2. 비공식 고지를 어디에 넣나요?

- [ ] 아래 두 문장을 번역하거나 줄이지 않고 함께 씁니다.

> **비공식 프로젝트입니다.** 한국산업인력공단(Q-Net), 국토교통부, 한국감정평가사협회와 무관하며, 이들 기관의 승인·후원을 받지 않았습니다. 공식 정답·법령 해석·감정평가 결과를 보증하지 않으니 중요한 판단은 원문과 공식 자료로 확인하세요.
>
> *Unofficial project — not affiliated with or endorsed by HRDK (Q-Net), the Ministry of Land, Infrastructure and Transport (MOLIT), or the Korea Association of Property Appraisers.*

- [ ] 저장소 README·계정/조직 프로필·HF 카드에서는 제목 바로 아래에 둡니다. 카드에서는 YAML 다음에 제목이 옵니다.
- [ ] 사이트 첫 화면과 공통 푸터, PyPI 패키지와 MCP 배포 설명에도 표시합니다. 새 저장소·데이터셋의 최초 공개 전 렌더링을 확인합니다.

**운영 결정:** 모든 공개 진입점에 같은 한국어·영어 고지 사용. **확인 근거:** [저장소 README](README.md) · [프로필](profile/README.md) · [공개 카드][market].

## 3. PR은 언제 병합할 수 있나요?

<a id="repository-impact"></a>

개별 저장소의 일반 변경도 다른 저장소의 입력이나 동작에 영향을 주면 해당 경로를 함께 처리합니다. [현행 구조](docs/architecture.md)에서 출발해 실제 호출부와 설정으로 소비자를 확인합니다. 제안 단계의 기능은 운영 경로와 구분합니다.

1. 변경한 출력·옵션·경로를 읽는 코드와 고정 버전, 실행·배포 설정, 사용 예시와 문서를 함께 갱신합니다. 분류·판본 변경은 [분류 기준과 갱신 절차](docs/classification.md)를 따릅니다. 실무 자료를 통합한 뒤에는 [근거와 스킬 갱신 계획](docs/reference-refresh.md)을 확인합니다.
2. 소비자가 새 출력을 읽는 정상 사례와 호환되지 않는 입력의 실패 처리를 검증합니다. 반복 가능한 검사는 기존 CI나 정기 점검에 연결합니다.
3. PR에 소비자별 조치 또는 변경이 필요 없는 근거와 검증 결과를 남깁니다. 작업을 나누면 관련 PR·이슈를 서로 연결하고 적용 순서와 남은 검증을 기록합니다. 실제 소비 경로를 확인할 때까지 연동은 미검증으로 표시합니다.

공통 정책을 바꾸는 PR에는 전체 저장소 검토표를 연결합니다. 현재 저장소 목록과 기준 커밋을 기록하고 각 저장소에서 적용 여부와 근거를 밝힙니다. 데이터를 만드는 코드부터 이를 읽는 CLI·MCP, 배포 작업과 사용자 문서까지 추적합니다. 공통 규칙과 각 저장소의 `AGENTS.md`, 스킬, 설치 예시, 별도 PR 양식과 고정 버전을 대조합니다. 저장소별 제약은 적용 범위와 이유를 명시합니다. 생성 문서는 원본과 최종 배포 화면을 함께 확인합니다. 호환성 검사 결과, 배포 순서, 미해결 사항과 후속 작업을 기록합니다.

- [ ] **모든 저장소에 같은 조건**을 적용합니다. 필수 CI와 Codex 일반 코드리뷰가 모두 현재 PR head의 동일한 SHA에서 통과해야 합니다. 미해결 지적과 리뷰 스레드는 0개여야 하며 새 커밋을 푸시하면 다시 확인합니다.
- [ ] GitHub Rulesets에서 `main-protection`이 `main`에 **Active**인지 봅니다. PR 필수, 모든 리뷰 스레드 해결 필수, 해당 CI와 GitHub Actions 출처의 `codex-review` 필수를 확인합니다. 우회를 추가하지 않습니다.
- [ ] CI 이름은 저장소별로 확인합니다. 예: 이 저장소의 [CI](.github/workflows/ci.yml)는 워크플로 `Offline traffic tests`, 필수 job은 `test`입니다. `codex-review`는 중앙 워크플로가 **head에 쓰는 커밋 상태**이지 job 이름이 아닙니다.
- [ ] [Plus 형식의 게이트 판정](docs/codex-gate.md)에 따라 일반 코드리뷰 근거를 현재 head와 대조합니다. 보안 전용 신호만으로는 승인하지 않습니다. Dependabot PR도 동일하게 검토하고 기존 CodeQL 및 필수 CI를 유지합니다. 근거가 부족하면 자동 병합을 예약하지 않습니다.
- [ ] 지적을 수정하고 push → 반영 근거를 남기고 스레드 해결 → PR에 `@codex review`로 재검토 요청 → 새 head의 결과 확인. 반영하지 않은 지적은 이유를 기록합니다.
- [ ] 보호 설정 확인 후 squash·auto-merge를 허용하고 병합 후 head 브랜치 자동 삭제를 켭니다. 해당 PR 브랜치에서는 `gh pr merge --auto --squash`를 사용합니다. 이미 조건이 맞으면 즉시 병합될 수 있습니다.

**새 저장소 연결 순서** — 어느 단계라도 빠지면 `--auto`를 쓰지 않습니다.

1. 저장소 CI를 만들고 `main` 대상 PR에서 필수 검사 이름을 확인합니다.
2. [중앙 caller 템플릿](templates/codex-gate.yml)을 기본 브랜치의 `.github/workflows/codex-gate.yml`로 복사합니다. `pull_request_target`의 네 이벤트 `[opened, synchronize, reopened, ready_for_review]`와 댓글·예약·수동 실행 설정을 유지합니다. [중앙 호출부](.github/workflows/codex-review.yml)는 `9ebe2b5`를 사용합니다. 공용 템플릿은 비공개 저장소도 지원하는 [#39](https://github.com/kapanet-dev/.github/pull/39)의 `54b1b2d`를 사용합니다. 두 호출부 모두 `contents: read`와 `issues: read`를 유지합니다. 갱신 시 각 호출부와 대상 워크플로의 권한을 대조하고 검토된 전체 40자리 SHA를 고정합니다. 기존 저장소는 별도 PR로 갱신합니다.
3. 시험 PR을 초안에서 검토 가능 상태로 전환해 게이트가 다시 실행되는지 확인하고, head의 `pending` → `success`, 미해결 지적의 차단과 발행 주체를 확인합니다. branch ruleset을 적용한 뒤 [브랜치 적용 규칙][rules]에서 필수 검사와 스레드 조건을 다시 확인합니다.
4. 검토 증거가 부족한 PR을 자동으로 병합하지 않도록 한 뒤에만 자동 병합을 사용합니다. 게이트 이상 시 자동 병합을 중지하고 caller를 고칩니다. 필수 검사를 빼지 않습니다.

**운영 결정** — 동일 SHA의 필수 검사와 일반 코드리뷰 통과 및 모든 스레드 해결 후 squash 병합하고 병합 브랜치를 삭제합니다. [기여 안내](CONTRIBUTING.md) · [게이트 계약](docs/codex-gate.md) · [중앙 구현](.github/workflows/codex-gate.yml) · [활성 ruleset 목록][rulesets]

## 4. 커밋·PR·변경 기록

- [ ] 운영 커밋 신원은 `kapanet-dev <kapanet-dev@users.noreply.github.com>`입니다. 제목은 무엇을 바꿨는지 한국어로 씁니다. 개인 이메일을 쓰지 않습니다.
- [ ] 공동 작성이 있으면 빈 줄 뒤 마지막에 지정된 `Co-Authored-By: 이름 <이메일>` 트레일러를 둡니다. 작업별로 지정된 신원·트레일러를 사용하며 검토자를 공동 작성자로 꾸미지 않습니다.
- [ ] PR에는 이유·범위·연결 이슈(`Refs kapanet-dev/<repo>#N`)·실행한 검사 결과를 씁니다. 미실행 검사는 이유를 적습니다. Claude Code로 작성한 PR 본문 끝에는 다음 줄을 둡니다.

```
🤖 Generated with [Claude Code](https://claude.com/claude-code)
```

- [ ] `changes/`를 쓰면 `changes/<slug>.md`에 사용자 관점의 변경을 `- ` 글머리표로 적습니다. 파일명·헤더는 해당 저장소 규칙에 맞춥니다. 일반 PR이 `CHANGELOG.md`의 같은 줄을 직접 수정하지 않습니다.
- [ ] 릴리스 준비 때 조각을 `Unreleased`에 모으고 처리한 조각을 삭제합니다. `kapa_exam`(구 `kapa_edu_1`)은 `tools/changelog_fragments.py --check` / `--collect`, `agent-kit`은 수동 취합입니다. 이 `.github`에는 조각이나 CHANGELOG 절차가 없습니다.
- [ ] `kapa_exam`의 `first/`(구 `kapa_edu_1`) 개정 PR은 원칙적으로 문항 하나입니다. `valid`만 묶을 때도 **한 과목·한 회차**로 제한합니다. 원본·정답표·도구·정책 변경을 대장 묶음에 끼워 넣지 않습니다.

**운영 결정:** 계정 신원·한국어 제목·작업별 귀속 표기. **확인 근거:** [공통 PR 양식](PULL_REQUEST_TEMPLATE.md) · [1차 변경 조각][frags] · [agent-kit 변경 조각][kitfrags] · [1차 PR 범위 검사][scope].

## 5. 문서·설치 안내·저장소 소개

- [ ] 한국어를 먼저 쓰고 끝에 짧은 영어 요약을 둡니다. 사용자가 첫 화면에서 무엇을 어디서 시작하는지 찾을 수 있게 합니다.
- [ ] 설치 안내는 OS와 셸을 구분하고 **단계마다 그대로 복사할 수 있는 코드 블록 하나**를 둡니다. 프롬프트 문자·수정할 자리표시자·기기별 경로 없이 실행되어야 합니다.
- [ ] 재실행해도 중복 설치나 설정 파손이 없어야 합니다. 설치 성공을 확인하는 명령과 기대 결과, 제거 블록을 따로 둡니다. 깨끗한 셸과 격리된 테스트 환경에서 순서대로 실행해 기록합니다.
- [ ] 문서·예시·로그에는 로컬 절대 경로, 개인 식별자, 자격증명을 넣지 않습니다. 테스트 출력도 예외가 아닙니다.
- [ ] About 설명은 용도를 알려 주는 한국어 한 문장입니다. Website는 실제 공개 주소의 최종 HTTP 응답이 **200**일 때만 설정합니다.
- [ ] topics는 다음 공용 어휘에서 저장소에 맞는 **6개**를 고릅니다. 아래는 [공개 저장소 API][topics]의 `topics` 합집합(2026-12-08)이며, 한 저장소에 전부 붙이는 목록이 아닙니다.

| 용도 | 현재 쓰는 topic |
| --- | --- |
| 감정평가·교육 | `real-estate-appraisal`, `appraisal-practice`, `appraisal-standards`, `appraisal-exam`, `exam-answers`, `essay-exam`, `past-exams`, `open-education`, `korean`, `latex` |
| 자료·근거 | `real-estate`, `public-data`, `data-processing`, `huggingface-datasets`, `knowledge-base`, `legal-documents`, `case-law` |
| 도구·연결 | `agent-skills`, `agent-tools`, `ai-agents`, `claude-code`, `codex`, `developer-setup`, `local-first`, `mcp`, `model-context-protocol` |
| 저장소·사이트 운영 | `github-actions`, `github-community-health`, `github-pages`, `open-source`, `project-hub`, `repository-management`, `reusable-workflows` |

- [ ] 공개 저장소 README에는 `visitors`·`clones` 배지 둘 다 둡니다. `main`의 caller가 검토된 SHA의 트래픽 워크플로를 매일 실행하게 하고, 첫 실행 뒤 두 배지가 표시되는지 확인합니다.
- [ ] `traffic`은 `main` 내용에 집계 데이터만 추가하는 브랜치입니다. 여기서 개발하거나 `main`으로 역병합하지 않습니다.

**운영 결정:** 한국어 우선·복사만으로 설치·About 기준·공개 트래픽 배지. **확인 근거:** [도구 설치 안내][kit] · [About 어휘][topics] · [트래픽 연결](docs/traffic.md) · [배지 템플릿](templates/badges.md).

## 6. Hugging Face 데이터 릴리스

시험·시장 자료를 갱신할 때는 [분류 기준과 갱신 절차](docs/classification.md)를 함께 확인합니다.

**등록과 갱신**

- [ ] 신규 등록 전에 같은 원천·항목·주기의 기존 데이터셋을 확인합니다. 호환되는 지역·기간 확장은 기존 판의 파티션으로 관리합니다. 출처, 재배포 조건, 식별 키, 공표 주기, 정정·철회 처리와 검증 책임을 기록합니다.
- [ ] 수집 대상은 원천이 시점별로 공표하는 전국 전 지역입니다. 서울은 첫 수집 지역입니다. 카드에는 실제 수록 지역·기간과 공백, 전국 집계와 하위 지역의 차이, 비서울 지역의 조회 방법을 명시합니다.
- [ ] 일·주·월별 신규 공표와 정정을 먼저 반영합니다. 검증된 부모 리비전에서 동일 키·동일 내용은 건너뜁니다. 정정은 출처와 이전 판본을 연결하고 현행 값은 하나로 유지합니다. 무응답을 철회로 처리하지 않습니다.
- [ ] 신규분의 게시와 검증을 끝낸 뒤 호출량을 다시 계산합니다. 서비스별 한도에서 사용량과 아직 소비하지 않은 예약 및 재시도 여유를 뺍니다. 확인된 잔량 내에서만 과거 공백을 별도 작업으로 채웁니다.
- [ ] 게시 전 부모 리비전을 대조합니다. 응답을 잃으면 원격 이력과 작업 저널을 먼저 대조합니다. 변경된 파티션과 그에 의존하는 요약을 검증하고, 기존 검증 증거가 없거나 스키마·검증 규칙이 바뀌면 영향을 받는 전체 범위를 다시 확인합니다. 필수 릴리스 검사는 유지합니다.

- [ ] 새 공개 데이터셋 ID는 `kapanet-dev/kapa-*`로 짓습니다. 기존 `kapanet-dev/rone-stats`는 이미 인용된 ID이므로 새 이름의 예로 삼지 않습니다.
- [ ] 행 단위 자료는 타입을 명시한 **Parquet(zstd)**, 작은 표는 **UTF-8 CSV**, 매니페스트·출처 이력은 **JSON**으로 배포합니다. 식별자 앞자리 0, 소수 정밀도, 단위, 결측과 실제 0을 구별합니다.
- [ ] 공개·버전 관리 데이터는 Xet 지원 HF 저장소에 둡니다. Buckets는 재생성 가능한 임시 작업물에만 사용하고, 인용 기준이나 유일한 원본으로 삼지 않습니다.

**카드 검수 순서**

1. YAML에 `license: agpl-3.0`과 `configs`를 둡니다. 각 `data_files`는 이번 릴리스의 **현재 선택 파일만** 가리켜야 합니다. 전체 이력 glob으로 과거 관측까지 읽지 않습니다.
2. 제목·표준 비공식 고지 다음에 범위 표를 둡니다. 행의 의미, 지역·기간, 단위·기준시점, 출처, 미수집 범위와 잠정치를 적습니다.
3. Dataset Viewer에서 config와 split을 확인합니다. `datasets.load_dataset`, pandas, polars, DuckDB 각각에 실제 파일과 config를 사용하는 한 줄 로딩 예를 둡니다.
4. 인용 예에는 기관·원표명, 데이터셋 ID, **전체 revision SHA**, 파일/config, 관측 범위·단위를 둡니다. 수집일·조회일·공표일을 서로 바꾸어 쓰지 않습니다.
5. 출처·가공 이력(provenance)에 원자료 링크, 선택 판본·매니페스트, 변환·제외 기준을 적습니다. 라이선스 절에서 자체 작업물과 원자료의 조건을 분리합니다(§1).

**게시·검증 경계**

- [ ] 게시 직전 검토한 원격 head SHA를 `parent_commit`으로 지정합니다. 충돌하면 강제 갱신하지 말고 새 head를 읽어 변경을 다시 검토합니다.
- [ ] 게시 후 반환된 커밋에서 경로·크기와 해시 메타데이터를 대조합니다. LFS 콘텐츠 SHA-256과 일반 Git blob ID는 서로 다른 값입니다. 같은 종류의 해시끼리 비교하며, 크기만 같다는 이유로 통과시키지 않습니다.
- [ ] 검증 때문에 대용량 파일을 다시 내려받지 않습니다. 비교 가능한 해시를 확인할 수 없으면 검증 미완료로 남깁니다.
- [ ] 런타임 소유 저장소의 카드·매니페스트·데이터는 **수동 편집·업로드 금지**입니다. 생성기에서 수정하고 검토·검증된 배포 절차로만 반영합니다.

**운영 결정:** HF 조직·이름·형식, 저장 계층, 카드 구성, 부모 커밋 고정과 해시 검증. **확인 근거:** [구·월 CSV 및 provenance 예][market] · [주간 Parquet 및 config 예][rone] · [HF 업로드 API][hfapi].

## 7. 법령 근거와 개정 대장

- [ ] `effective_on`은 정답 판단을 결정한 **실질 규범의 시행일**입니다. 공포일·조회일과 구분하고, 법령 부칙과 같은 법령의 연혁에서 해당 조항의 적용일을 확인합니다.
- [ ] 조항 시행일까지 확인하면 `effective_on_basis: provision`, 판본 시행일만 확인하면 `version`으로 구분합니다. 판본 날짜를 조항 날짜로 바꾸어 쓰지 않습니다.
- [ ] 작성자와 **다른 모델**의 독립 검토자가 원문·판본·근거와 정답을 확인하고 기록하기 전에는 `accepted`로 바꾸지 않습니다. 미해결이면 초안에 둡니다. 검토 없는 정답 변경은 금지합니다.
- [ ] 독립 검토 전 `python -I -B tools/validate_revised.py`를 실행합니다. 비교 기준이 있는 기본 브랜치 대상 검사에서는 추가·수정 대장에 아래 규칙이 오류로 적용됩니다. 린트 통과는 법적 판단의 승인이 아닙니다.

| 코드 | 검토할 내용 |
| --- | --- |
| RL001 / RL002 | 날짜 지정 DRF 링크의 `target=eflaw` / `efYd`는 실제 날짜 8자리로 한 번만 사용 |
| RL003 / RL004 | 판본 기준이면 `effective_on = efYd` / 조항 기준이면 조항 시행일이 판본 시행일보다 늦지 않음 |
| RL005 / RL006 | 조·항·호·목 등 원문의 단일 위치 / 조합형 명제의 참·거짓과 정답 선택지 번호를 구별 |

**운영 결정:** 다른 모델의 독립 검토 후 수락. **확인 근거:** [개정 대장 계약·린트 설명][ledger] · [검증기][validator].

## 8. 작업 환경과 마무리

- [ ] 작업 시작 전에 이슈·담당자·대상 브랜치와 실행 중인 검사를 확인합니다. 충돌하는 파일은 한 작업에서만 편집합니다. 같은 커밋·환경·명령의 검사가 진행 중이면 결과를 공유합니다.
- [ ] 검증 결과에는 커밋, 작업 트리 변경 여부, 잠금 파일, 실행 환경, 명령, 통과·실패·제외 수를 남깁니다. 이전 결과는 입력과 검증 범위가 일치할 때만 참고합니다. 필수 CI와 병합·배포 조건을 생략하지 않습니다.
- [ ] 기준 출력이 달라지면 이전 커밋으로 대조 실험을 수행하고 차이를 독립 검토합니다. 기준 변경은 구현 변경과 구분해 기록합니다.

- [ ] 자격증명은 버전 관리 밖의 전용 비밀 저장 위치에 둡니다. 값이나 파일명을 문서·예시·로그·PR에 적지 않습니다. 오류 메시지·명령 추적 출력에도 값이 나타나지 않게 합니다.
- [ ] 설치·재현 검사는 격리된 테스트 환경에서 합니다. 홈·캐시·작업 공간을 분리하고 검증 결과를 기록한 뒤 자신이 만든 임시 환경만 정리합니다.
- [ ] 게시 내용과 병합 결과를 검증한 뒤 완료된 worktree·브랜치·staging 사본을 정리합니다. 정리 전에 미반영 변경과 추적되지 않은 파일, 실행 중인 작업, 중단 후 복구와 고정판 재현에 쓰는 참조를 확인합니다. 대체 경로 검증이 끝나지 않은 기존 자료와 검토 대기 중인 산출물은 보존합니다.
- [ ] push했지만 병합되지 않은 브랜치는 PR·head·상태를 대조해 추적합니다. 병합하거나 폐기를 결정할 때까지 단순히 로컬에서 지운 것을 완료로 세지 않습니다.
- [ ] 새 도구·확장을 사용하면 `agent-kit`의 `tools/`에 개별 안내를 만들고 목록에 행을 추가합니다. 용도·설치·검증·제거 방법, 권한과 데이터 전송 범위를 기록합니다.

**운영 결정:** 비밀값 비출력, 테스트 환경 격리·정리, 미병합 브랜치 추적, 도구 등록. **확인 근거:** [공통 기여 안내](CONTRIBUTING.md) · [운영 도구](scripts/ops/README.md) · [도구 목록][catalog].

## English summary

License KAPANET-DEV’s own code, markup, documentation, data processing, compilation, schemas and cards under **AGPL-3.0-only**. Keep source terms and attribution intact. Display the bilingual unofficial notice at every public entry point.
Merge only after required checks and the regular Codex code review pass on the same current PR head SHA and all threads are resolved. Security-only signals cannot approve code. Pin dataset revisions, verify hashes, and leave runtime-owned repositories to their release pipelines. Never accept an answer change without independent review.

[agpl]: https://www.gnu.org/licenses/agpl-3.0.html
[notice]: https://github.com/kapanet-dev/kapa_exam/blob/main/NOTICE.md
[sty]: https://github.com/kapanet-dev/kapa_exam/blob/main/shared/latex/kapa-exam.sty
[kit]: https://github.com/kapanet-dev/agent-kit/blob/main/README.md
[kitfrags]: https://github.com/kapanet-dev/agent-kit/blob/main/changes/README.md
[frags]: https://github.com/kapanet-dev/kapa_exam/blob/main/first/changes/README.md
[scope]: https://github.com/kapanet-dev/kapa_exam/blob/main/first/tools/ci_changes.py
[ledger]: https://github.com/kapanet-dev/kapa_exam/blob/main/first/revised/README.md
[validator]: https://github.com/kapanet-dev/kapa_exam/blob/main/first/tools/validate_revised.py
[catalog]: https://github.com/kapanet-dev/agent-kit/blob/main/tools/README.md
[market]: https://huggingface.co/datasets/kapanet-dev/kapa-market-stats/blob/fab6517744670fca6ab1b7ecbd23cda64b451d84/README.md
[rone]: https://huggingface.co/datasets/kapanet-dev/rone-stats/blob/5048ba350734aa48fdd2d8fd38847d81016c5ed5/README.md
[terms]: https://www.reb.or.kr/r-one/portal/intro/userAgreementPage.do
[rulesets]: https://api.github.com/repos/kapanet-dev/.github/rulesets
[rules]: https://api.github.com/repos/kapanet-dev/.github/rules/branches/main
[topics]: https://api.github.com/users/kapanet-dev/repos?per_page=100
[hfapi]: https://huggingface.co/docs/huggingface_hub/package_reference/hf_api#huggingface_hub.HfApi.create_commit
