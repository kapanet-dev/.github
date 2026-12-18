# SPDX-License-Identifier: AGPL-3.0-only
# Roadmap spec for roadmap_sync.py. Public text: no local paths, credentials, or personal data.
# children: (repo, title, body, existing_issue_number_or_None)

MILESTONES = {
    "M0": ("M0 로드맵 운영", "로드맵·인수인계 운영 이슈"),
    "M1": (
        "M1 규칙 기반 병합 자동화",
        "Codex 리뷰 게이트(codex-review 상태)를 필수 검사로 두고 자동 병합으로 전환",
    ),
    "M2": (
        "M2 데이터 수집 Actions 이전",
        "로컬 일일 누적 파이프라인을 GitHub Actions로 옮기고 컷오버 관문 통과",
    ),
    "M3": (
        "M3 1차 유효 문항 검토 완결",
        "1차 기출 유효(valid) 문항의 독립 검토·근거 날짜 정합성 완결",
    ),
    "M4": (
        "M4 개정·보류 문항 프로그램",
        "개정(revised) 대장과 보류 문항의 검토·공개 체계",
    ),
    "M5": ("M5 MCP 0.2 정식 배포", "kapa_mcp 0.2 정식 릴리스와 설치·이전 안내"),
    "M6": ("M6 보안·의존성 위생", "Dependabot·CodeQL 경보 해소와 의존성 잠금 관리"),
    "M7": (
        "M7 실무자 지원",
        "수험생뿐 아니라 실무 감정평가사의 실제 업무를 돕는 기능·문서",
    ),
    "M8": (
        "M8 에이전트 기본 환경",
        "새 컴퓨터에서 에이전트를 설정하는 0단계와 분야와 무관한 범용 에이전트 스킬(kapanet-dev/agent-kit)",
    ),
    "M9": (
        "M9 법령 개정 반영",
        "관계 법령 개정의 정기 반영과 시행 예정 개정 추적(시행일에 반영), 영향 대장 재검증",
    ),
}

GATE_BODY = (
    "중앙 재사용 워크플로(kapanet-dev/.github `codex-gate.yml`, SHA 고정)를 호출하는 게이트를 이 저장소에 두고 "
    "`codex-review` 커밋 상태를 규칙셋 필수 검사로 추가한 뒤 자동 병합(squash)을 켠다.\n\n"
    '- [ ] 호출 워크플로 PR 병합(제목: "Codex 리뷰 게이트 호출 워크플로")\n'
    "- [ ] main-protection 규칙셋에 `codex-review` 필수 상태 추가\n"
    "- [ ] allow_auto_merge 활성화, 병합은 `gh pr merge --auto --squash`\n"
)
GATE_REPOS = [
    "kapa_exam",
    "kapa_runtime",
    "kapa_knowledge",
    "kapa_mcp",
    "kapa_skills",
    "kapanet-dev.github.io",
]

EPICS = {
    "M1": {
        "title": "[로드맵] M1 규칙 기반 병합 자동화",
        "body": """## 목표
사람이 PR마다 판단하던 병합을 규칙으로 바꾼다: **CI 필수 검사 통과 + 현재 head에 대한 Codex 리뷰 완료 + 미해결 Codex 스레드 없음 → 자동 squash 병합.**

## 완료 기준
- 모든 저장소 main 규칙셋에 `codex-review` 필수 상태가 있고 자동 병합이 켜져 있다.
- 중앙 게이트(`.github/workflows/codex-gate.yml`, `scripts/codex_gate.py`) 변경은 SHA 고정 호출로만 배포된다.

## 의존·연계
- 중앙 게이트: kapanet-dev/.github#4(병합됨). 파일럿: kapa_exam(구 kapa_edu_1).
- 게이트가 켜지기 전까지는 같은 판정을 하는 운영 스크립트로 병합한다(코덱스 상태가 현재 head·완료·미해결 없음·mergeable CLEAN).

## 인수인계 메모
- Codex 지적은 수정 push → 스레드 resolve → `@codex review` 순서. 무효 지적은 근거 링크로 답하고 resolve.
- 일정 실행(30분)은 호출 파일이 main에 있어야 동작한다.
""",
        "children": [
            (r, "Codex 리뷰 게이트 도입과 자동 병합 전환", GATE_BODY, None)
            for r in GATE_REPOS
        ],
    },
    "M2": {
        "title": "[로드맵] M2 데이터 수집 GitHub Actions 이전",
        "body": """## 목표
공공데이터 수집·통계 빌드·Hugging Face(kapanet-dev) 업로드를 로컬 PC 대신 GitHub Actions에서 지속 실행한다.

## 완료 기준
- kapa_runtime 누적 스택(#10, #12–#17)이 원자적으로 병합되고, `accumulate` 워크플로가 dry-run → publish 순서로 관문을 통과한다.
- 환경(`collector`, `market-stats-production`, `rone-production`)과 시크릿은 **사용자 승인 후** 구성한다.
- 로컬 예약 작업은 Actions 운영이 검증된 뒤 종료한다.

## 의존·연계
- 기본은 비활성: `vars.KAPA_ACCUMULATE_MODE`(publish/dry-run)와 `vars.KAPA_APPROVED_RUNTIME_SHA`가 있어야 실행.
- 공개 데이터 API 일일 한도(data.go.kr API별 1만 건, VWorld 4만 건)를 넘지 않도록 시간 분할.
- 데이터 MCP(kapa-data)는 검증된 ACTIVE 스냅샷만 읽는다 → M5와 연계.

## 인수인계 메모
- 스택 병합은 `gh stack merge`(저장소 디렉터리에서 실행). Windows 전체 시험은 4개 분할 잡으로 25분 안에 수행.
- 남은 관문: Codex 지적 해소, dry-run, 시간 분할(durable intent), 시크릿 승인, 컷오버, 롤백 계획 점검.
""",
        "children": [
            ("kapa_runtime", None, None, 5),
            ("kapa_runtime", None, None, 4),
            ("kapa_runtime", None, None, 3),
            ("kapa_runtime", None, None, 30),
            ("kapa_runtime", None, None, 81),
            (
                "kapa_runtime",
                "누적 스택(#10, #12–#17) Codex 지적 해소와 원자적 병합",
                "스택 PR의 미해결 Codex 스레드를 정리(수정·무효 답변)하고 Windows 분할 CI 통과 후 `gh stack merge`로 병합한다. "
                "이어서 #11·#17(카드)을 재대상화해 병합한다.",
                None,
            ),
            (
                "kapa_runtime",
                "Actions 누적 실행 dry-run과 컷오버 관문 통과",
                "`accumulate` 워크플로를 dry-run 모드로 실행해 상태 번들 복원·수집·검증·게시 직전까지 확인하고, "
                "설계 문서의 6개 컷오버 관문과 롤백 절차를 점검한다. publish 전환과 시크릿 구성은 사용자 승인 필요.",
                None,
            ),
            (
                "kapa_runtime",
                "일일 작업 시간 분할(durable intent) 구현",
                "Actions 잡 시간 제한과 공공 API 일일 한도 안에서 작업을 이어 실행할 수 있도록 의도(intent)를 상태에 기록하고 "
                "재개 가능한 단위로 나눈다.",
                None,
            ),
        ],
    },
    "M3": {
        "title": "[로드맵] M3 1차 유효 문항 검토 완결",
        "body": """## 목표
1차 기출의 유효(valid) 문항을 과목·회차별로 **블라인드 풀이 → 공식 원문 대조 → 독립 검토자 수락**까지 마친다.

## 완료 기준
- 각 과목의 유효 대장이 독립 검토를 거쳐 main에 수락(accepted)되어 있고, 근거 행의 날짜가 **보기 판단을 결정하는 규범의 시행일**과 일치한다(번역·자구만 다른 경우 open_points에 공개).
- 제외 코드(provision-basis-missing, provision-date-mismatch, version-date-unverified, quote-mismatch, answer-not-unique, substantive)로 남은 항목은 하위 이슈로 추적된다.

## 의존·연계
- 작성 모델과 검토 모델은 반드시 다르다. 대장은 과목×회차 1 PR, 변경 기록 조각 포함.
- 수락된 대장은 kapa_mcp 문항 조회에 반영(M5).

## 인수인계 메모
- 회계학: 2018(K-IFRS 1109) 날짜로 적힌 규칙 상당수가 종전 1039/1018로 2011-01-01부터 강제 적용 → 결정 규범 기준으로 재기재.
- 블라인드 풀이는 저장소 도구(`tools/revised_blind.py`)로만 얻는다. 원문 NN.tex·정답표를 먼저 열지 않는다.
""",
        "children": [
            ("kapa_exam", None, None, 17),
            (
                "kapa_exam",
                "회계학: 개념체계 적용 시작일 미확인 4건",
                "23/01, 28/21, 29/01, 30/19는 종전 개념체계를 근거로 하나, KASB 자료상 2011-07-22는 의결일이며 적용 시작일이 공식 확인되지 않았다"
                "(version-date-unverified). 공식 적용일 확인 또는 근거 재구성이 필요하다.",
                15,
            ),
            (
                "kapa_exam",
                "작성자 수정 후 재검토: 회계학 33/17, 민법 31/31",
                "33/17: 1109 ¶3.2.12 행이 2018로 남음(종전 1039 ¶26, 2011). 31/31: 제253조 인용문(6개월, 2013 개정)과 표시 판본(1960 제정)이 불일치 → "
                "판본별 인용 정합화. 결정 규범은 제268조제3항(1960)이다.",
                14,
            ),
            (
                "kapa_exam",
                "감정평가관계법규 37/10 근거 조문 교체 후 재검토",
                "②의 근거를 시행령 제97조제1항제4호에서 분할 시행 시 지역별 실시계획 작성을 허용하는 제97조제5항으로 바꾸고 두 판본 인용·해시와 정답 유일성을 재확인한다.",
                13,
            ),
            (
                "kapa_exam",
                "블라인드 불일치 항목 새 검토자 배정",
                "감정평가관계법규 21/31, 23/04, 23/25, 24/12, 25/05, 25/06, 28/16; 민법 35/40, 36/38; 회계학 21/02(새 검토자), 26/17(정답 유일성).",
                12,
            ),
            (
                "kapa_exam",
                "감정평가관계법규 36회 수락 대장 판2(edition 2) 반영",
                "수락된 36회 대장 35건의 법령 DRF 대상(target=law) 정정판을 판2로 올린다. 민법 20/26 라벨 정정 포함.",
                11,
            ),
            (
                "kapa_exam",
                "부동산학원론: 국토교통부 출처가 필요한 항목",
                "32/11, 34/06, 36/36, 37/06(molit.go.kr 공식 자료 필요), 29/34 보류, 32/29, 33/02 재확인.",
                10,
            ),
            (
                "kapa_exam",
                "잔여 개별 수정: 민법 28/34, 법규 32/28·34/14·26/30",
                "26/30은 문제지의 법령명 오기 → 개정(revised)/원문 오류로 분류 검토.",
                9,
            ),
            (
                "kapa_exam",
                "검토 린트(#117) 병합과 경고 정리",
                "대장 린트 규칙을 diff 범위 오류로 적용하는 PR #117을 배치 PR 소진 후 병합하고, 수락 대장의 기존 경고를 단계적으로 줄인다.",
                8,
            ),
        ],
    },
    "M4": {
        "title": "[로드맵] M4 개정·보류 문항 프로그램",
        "body": """## 목표
현행 법령·기준으로는 원문 정답이 성립하지 않는 문항(개정 revised / 대안 A)과 보류 문항을 별도 프로그램으로 검토·공개한다.

## 완료 기준
- 개정 대장(문항·정답 개정 TeX 포함)의 검토 규칙과 PR 단위가 확정되고, 보류(약 267건) 분류가 끝난다.
- 매 회차 40문항을 유지한다(폐기 없음, 전제 추가로 재작성, 원문 오류 유형 기록).

## 의존·연계
- M3 유효 검토 중 `revised` 상태로 분류된 대장(예: 회계학 31건)은 여기서 처리.
""",
        "children": [
            ("kapa_exam", None, None, 18),
            (
                "kapa_exam",
                "개정(revised) 대장 검토 규칙과 PR 단위 설계",
                "유효 묶음(YAML 전용)과 달리 개정 TeX를 포함하는 PR의 검토 절차·CI 선택 규칙·공개 순서를 정한다.",
                7,
            ),
            (
                "kapa_exam",
                "보류 문항 분류(약 267건)",
                "보류 사유별로 분류하고 개정/유효/원문 오류로 재배정한다.",
                6,
            ),
        ],
    },
    "M5": {
        "title": "[로드맵] M5 MCP 0.2 정식 배포",
        "body": """## 목표
kapa_mcp 0.2를 MCPB 번들로 정식 배포하고 Claude·Codex 양쪽 설치·이전 경로를 문서화한다.

## 완료 기준
- rc.2(UNC 경로 필터 오탐 수정 포함) 검증 후 0.2.0 정식 릴리스, SHA-256 공개.
- 이전 설치 작업공간 안내·클린 설치 검증 완료.

## 의존·연계
- 문항 데이터 = M3 수락 대장, 데이터 도구 = M2 검증 스냅샷.
""",
        "children": [
            (
                "kapa_mcp",
                "MCPB rc.2 빌드: UNC 경로 필터 수정(#16) 포함",
                "#16 병합 후 번들 재빌드, 36/36 등 LaTeX 문항 조회 회귀 확인, 사전 릴리스 게시.",
                None,
            ),
            ("kapa_mcp", None, None, 21),
            ("kapa_mcp", None, None, 6),
            ("kapa_mcp", None, None, 7),
            ("kapa_mcp", None, None, 5),
            ("kapa_runtime", None, None, 6),
        ],
    },
    "M6": {
        "title": "[로드맵] M6 보안·의존성 위생",
        "body": """## 목표
Dependabot·CodeQL 경보를 해소하고 의존성 잠금 파일이 해시 고정 상태를 유지하게 한다.

## 완료 기준
- 각 저장소 main의 미해결 Dependabot 경보 0(또는 사유 기록), CodeQL 경보는 수정 또는 사용자 승인된 dismiss.

## 인수인계 메모
- Dependabot 묶음 갱신이 새 전이 의존성을 해시 없이 빠뜨릴 수 있다(kapa_skills#23의 tzdata) → 잠금 재생성 후 push.
- 보안 경고는 수정하거나, 오탐 근거를 기록하고 저장소 승인 절차에 따라 처리한다.
""",
        "children": [
            (
                "kapa_runtime",
                "Dependabot 경보 30건 해소",
                "대기 중인 의존성 PR(#8, #18, #20)을 검토·병합하고 남는 경보는 사유를 기록한다.",
                None,
            ),
            (
                "kapa_runtime",
                "CodeQL clear-text-logging 경보 3건 판단",
                "민감한 값이 출력되지 않도록 로그 경로를 검토하고 회귀 시험을 추가한다. 병합 후 남은 경보는 근거와 함께 검토한다.",
                None,
            ),
            (
                "kapa_skills",
                "Dependabot 경보 15건 해소",
                "#23(문서 잠금 tzdata 고정 추가)을 병합하고 남은 경보를 확인한다.",
                None,
            ),
        ],
    },
    "M7": {
        "title": "[로드맵] M7 실무자 지원",
        "body": """## 목표
KAPA가 수험생뿐 아니라 **현업 감정평가사의 실제 업무**(법령·기준 근거 확인, 거래사례·통계 조회, 평가서 작성 보조)를 돕도록 한다.

## 완료 기준
- 실무 시나리오 목록과 각 시나리오의 근거·데이터·도구 경로가 정의되고, 지식 저장소·스킬·MCP·사이트에 반영된다.

## 의존·연계
- 근거 지식(kapa_knowledge), 라우팅(kapa_skills), 도구(kapa_mcp), 데이터(M2), 공개 사이트.
""",
        "children": [
            (
                "kapa_skills",
                "실무 감정평가 작업 시나리오 정의",
                "실무자가 자주 하는 작업(근거 법령·기준 확인, 사례·통계 조회, 평가서 문안 검토 등)을 시나리오로 정리하고 라우팅 규칙에 연결한다.",
                None,
            ),
            (
                "kapa_runtime",
                "사건별 근거 묶음과 업무 재개·확정 유보 계약 정의",
                "격리된 합성 사건을 고정 리비전으로 다시 열어 선택·제외 사례, 계산, 공백을 재현하고, 근거나 지정 검토가 빠지면 확정을 막는다. "
                "기존 비교·시점수정 도구 위에 만든다(설계 원본: docs/design/02·05). kapa_skills·kapa_mcp와 연계.",
                None,
            ),
            (
                "kapa_runtime",
                "필지·건축물 식별과 기준시점별 규제 근거 모델 검증",
                "정확/후보/미해결 일치, 지정과 행위 제한, 현재 기록과 과거 증명을 구분한다. 가린 주소와 누락된 과거 고시로 시험한다(설계 원본 docs/design/03).",
                None,
            ),
            (
                "kapa_knowledge",
                "Claim의 적용조건·반대근거와 법령 개정 영향 검토 도입",
                "판본 관리되는 Claim·관계 계약을 추가하고, 개정이 생기면 영향받는 Claim을 검토 대기열에 올린다. 수락된 결론을 자동으로 바꾸거나 인용을 법적 권위로 승격하지 않는다. kapa_skills와 연계.",
                None,
            ),
            (
                "kapa_runtime",
                "실무 평가셋과 검색 기준선 구축: 판본·유보·계산·누수 측정",
                "검토된 합성·비식별 사례로 누락, 잘못된 판본, 유보, 수치 오류, 비용을 측정하고 정답을 분리한다. 임베딩·그래프 검색은 측정된 개선이 있을 때만 도입한다(로컬 GPU 사용 가능).",
                None,
            ),
            (
                "kapa_runtime",
                "다중 사용자·공간 분석 전환 조건과 원격 접근 경계 ADR 작성",
                "PostgreSQL/PostGIS 전환의 측정 기준, 사건 격리, 권한, 백업·롤백을 결정 기록으로 남긴다. 기존 로컬 MCP의 호스팅이나 의뢰 자료 업로드를 허가하는 문서가 아니다(M6 보안 검토 연계).",
                None,
            ),
            (
                ".github",
                "현행 구조 안내: 저장소별 책임·구현 인터페이스·제안 단계 기능 표",
                "kapa_runtime docs/design(2026-11-10 설계 보관본)과 별도로, 지금 구현된 것과 제안 단계인 것을 저장소별로 구분한 짧은 안내(docs/architecture.md)를 만들고 프로필·사이트에서 링크한다.",
                None,
            ),
            (
                "kapa_runtime",
                "설계 보관본의 옛 GitHub 소유자 표기 정리",
                "docs/design/04_CONNECTORS_AND_SECRETS.md의 HF 연결 항목에 옛 GitHub 소유자 이름이 남아 있다. HF 네임스페이스와 GitHub 소유자를 혼동하지 않는 중립 표현으로 바꾸고, 운영자별 자격 증명 위치·역할 상세는 일반 인터페이스 설명으로 대체한다.",
                None,
            ),
            ("kapa_skills", None, None, 7),
            ("kapa_skills", None, None, 6),
            ("kapa_knowledge", None, None, 2),
            ("kapa_exam", None, None, 20),
            ("kapa_mcp", None, None, 8),
        ],
    },
    "M8": {
        "title": "[로드맵] M8 에이전트 기본 환경(agent-kit)",
        "body": """## 목표
새 컴퓨터(또는 다른 사람의 환경)에서 Claude Code·Codex·opencode 같은 에이전트를 **0단계부터 간단히** 설정하고, 감정평가와 무관하게 모든 작업에 도움이 되는 범용 스킬을 한곳에서 관리한다. 저장소: kapanet-dev/agent-kit.

## 완료 기준
- 운영체제별 0단계 부트스트랩(기본 dry-run)이 깨끗한 환경(Codespaces·새 VM)에서 검증된다.
- 범용 스킬(비밀 파일 관리, worktree 정리, PR 리뷰 루프, GitHub 운영, 작업 설계 우선, 하위 에이전트 운용, CI 효율, 장시간 작업, Windows 셸 함정)이 호스트별로 설치된다.
- `.github`은 계정 공통 설정·재사용 워크플로·저장소 운영 도구만 담고, 에이전트 도구 안내는 agent-kit로 옮긴다.

## 인수인계 메모
- 스킬에는 특정 프로젝트 경로·계정·개인 정보·자격 증명 값을 넣지 않는다(시험으로 검사).
""",
        "children": [
            (
                "agent-kit",
                "0단계 부트스트랩과 범용 스킬 초기 구성",
                "bootstrap(Windows·macOS·Linux, dry-run 기본), skills/*/SKILL.md, tools 카탈로그(.github/agent-tools에서 이동), install 안내, 시험·CI.",
                None,
            ),
            (
                "agent-kit",
                "깨끗한 환경에서 부트스트랩 검증(Codespaces·Windows 새 사용자)",
                "각 운영체제에서 dry-run → apply 결과를 기록하고 실패 항목을 고친다.",
                None,
            ),
            (
                "agent-kit",
                "저장소 운영 설정: 규칙셋·Codex 게이트·traffic·라벨",
                "다른 저장소와 같은 main 보호 규칙, codex-gate 호출(신뢰 컨텍스트), traffic 배지, 공통 라벨·M8 마일스톤.",
                None,
            ),
            (
                ".github",
                ".github 구조 정리: 에이전트 도구 안내를 agent-kit로 이동",
                "agent-tools 폴더를 agent-kit/tools로 옮기고 README를 계정 공통 설정·재사용 워크플로(traffic·codex-gate)·운영 도구(scripts/ops) 중심으로 재구성, profile 링크 갱신.",
                None,
            ),
        ],
    },
    "M9": {
        "title": "[로드맵] M9 법령 개정 반영",
        "body": """## 목표
국가법령정보센터와 정기 대조해 현행 개정을 반영하고, 공포됐지만 아직 시행되지 않은 개정은 법령별 이슈(라벨 `law:scheduled`)로 추적해 **시행일에** 반영한다. 바뀐 현행 판본을 인용한 대장은 재검증한다.

## 운영
- 절차: kapa_skills `rules/skill-update-maintenance`(fetch_laws --check → diff_laws → build_laws → split_standard → graph → validate), PR로 반영.
- 시행 예정 개정은 현행 본문에 넣지 않는다. 시행일이 지나면 해당 이슈를 처리하고 닫는다.
- 2026-12-07 최신화: kapa_skills#35(현행 20개 법령), 시행 예정 20건 이슈, 대장 재검증 kapa_exam#5(구 kapa_edu_1#178).

## 인수인계 메모
- 다음 정기 대조 때 미시행 판본 전수의 조문별 본문·부칙 대조와 영향 파일 확정이 남아 있다("확인 후보" 이슈).
""",
        "children": [
            ("kapa_skills", None, None, 36),
            ("kapa_skills", None, None, 37),
            ("kapa_skills", None, None, 38),
            ("kapa_skills", None, None, 39),
            ("kapa_skills", None, None, 40),
            ("kapa_skills", None, None, 41),
            ("kapa_skills", None, None, 42),
            ("kapa_skills", None, None, 43),
            ("kapa_skills", None, None, 44),
            ("kapa_skills", None, None, 45),
            ("kapa_skills", None, None, 46),
            ("kapa_skills", None, None, 47),
            ("kapa_skills", None, None, 48),
            ("kapa_skills", None, None, 49),
            ("kapa_skills", None, None, 50),
            ("kapa_skills", None, None, 51),
            ("kapa_skills", None, None, 52),
            ("kapa_skills", None, None, 53),
            ("kapa_skills", None, None, 54),
            ("kapa_skills", None, None, 55),
            ("kapa_exam", None, None, 5),
        ],
    },
}

HANDOFF = {
    "title": "[로드맵] 운영·인수인계 안내",
    "body": """이 저장소의 `epic` 이슈들이 KAPA 전체 로드맵입니다. 각 epic = 마일스톤(M1–M7, 모든 관련 저장소에 같은 이름), 실제 작업 = 각 저장소의 하위 이슈입니다. 사용자 프로젝트 **KAPA 로드맵**에서 전체를 볼 수 있습니다.

## 이어받는 방법
1. 프로젝트 보기(작업 흐름별)에서 진행 중 항목을 확인하고, 해당 epic 본문의 "인수인계 메모"를 읽는다.
2. 작업은 소유 저장소의 하위 이슈 단위로 하고, PR 본문에 `Refs kapanet-dev/<repo>#N`을 남긴다.
3. 새 장기 작업은 하위 이슈를 만들고 마일스톤을 지정한 뒤 epic의 하위 이슈로 연결한다.

## 운영 규칙
- 병합: CI 필수 검사 + 현재 head에 대한 Codex 리뷰 완료 + 미해결 Codex 스레드 없음 → squash 병합, 브랜치 삭제.
- Codex 지적: 수정 push → 스레드 resolve → `@codex review`. 무효 지적은 공식 근거 링크로 답한 뒤 resolve.
- 검토: 작성 모델과 검토 모델은 다르다. 문항 검토는 블라인드 풀이 후 공식 원문 대조.
- 근거 날짜: 보기 판단을 결정하는 규범의 시행일(번역·자구 차이는 open_points에 공개).
- 비밀 값·개인 정보·로컬 경로는 저장소·이슈에 남기지 않는다. 시크릿·환경·공개 범위 변경은 사용자 승인.

## 라벨
`type:{epic,task,bug,review,docs}` · `area:{ci,data,ledger,mcp,knowledge,security,docs}` · `priority:{high,normal,low}` · `needs:{user-decision,review}` · `blocked` · `roadmap`. PR은 브랜치 이름 규칙으로 자동 부여(`revised/` → type:review·area:ledger·M3, `accumulation-` → area:data·M2, `dependabot/` → area:security·M6, `ci/` → area:ci).

## Discussions
- Announcements: 로드맵·릴리스 같은 공지([안내 글](https://github.com/kapanet-dev/.github/discussions/14)).
- Ideas: 결론이 바로 나지 않는 설계 논의(컷오버 설계, 개정 대장 규칙 등) — 결론은 해당 epic/하위 이슈에 링크하고 작업은 이슈로 진행.
- Q&A: 사용자 질문. 작업 추적에는 쓰지 않는다.

## 보관된 작업 브랜치
원격 브랜치가 없던 작업(초안·검토 브랜치 등)은 각 저장소의 숨은 참조 `refs/archive/<날짜>/<branch>`에 보관돼 있다.
`git fetch origin 'refs/archive/*:refs/remotes/origin-archive/*'`로 받아 이어서 작업한다. 초안(draft)은 main에 병합하지 않는다.
""",
}

# Shared label taxonomy (created in every repo). name: (color, description)
LABELS = {
    "type:epic": ("5319e7", "여러 저장소에 걸친 장기 작업 묶음(하위 이슈 연결)"),
    "type:task": ("1d76db", "구체적 작업 단위"),
    "type:bug": ("d73a4a", "결함 수정"),
    "type:review": ("0e8a16", "문항·대장 독립 검토"),
    "type:docs": ("0075ca", "문서"),
    "area:ci": ("bfdadc", "CI·병합 자동화·워크플로"),
    "area:data": ("c5def5", "데이터 수집·누적·게시"),
    "area:ledger": ("d4c5f9", "개정 대장(revised ledger)"),
    "area:mcp": ("fef2c0", "MCP 서버·번들"),
    "area:knowledge": ("f9d0c4", "지식·근거 자료"),
    "area:security": ("b60205", "보안·의존성"),
    "area:docs": ("c2e0c6", "사이트·위키·안내 문서"),
    "priority:high": ("b60205", "우선 처리"),
    "priority:normal": ("fbca04", "보통"),
    "priority:low": ("ededed", "여유 있을 때"),
    "needs:user-decision": ("e99695", "사용자 결정·승인 필요(시크릿·공개·dismiss 등)"),
    "needs:review": ("f9d0c4", "독립 검토 대기"),
    "blocked": ("000000", "선행 작업 대기"),
    "roadmap": ("0e8a16", "로드맵 운영·인수인계"),
}
LABEL_REPOS = [
    "agent-kit",
    ".github",
    "kapa_exam",
    "kapa_runtime",
    "kapa_knowledge",
    "kapa_mcp",
    "kapa_skills",
    "kapanet-dev.github.io",
]
# Default labels for child issues of each epic; overrides by title (added on top).
EPIC_LABELS = {
    "M1": ["type:task", "area:ci", "priority:high"],
    "M2": ["type:task", "area:data", "priority:high"],
    "M3": ["type:review", "area:ledger", "priority:normal"],
    "M4": ["type:review", "area:ledger", "priority:low"],
    "M5": ["type:task", "area:mcp", "priority:normal"],
    "M6": ["type:task", "area:security", "priority:normal"],
    "M7": ["type:task", "area:docs", "priority:low"],
    "M8": ["type:task", "area:docs", "priority:normal"],
    "M9": ["type:task", "area:knowledge", "priority:normal"],
}
TITLE_LABELS = {
    "Actions 누적 실행 dry-run과 컷오버 관문 통과": ["needs:user-decision"],
    "회계학: 개념체계 적용 시작일 미확인 4건": ["blocked"],
    "작성자 수정 후 재검토: 회계학 33/17, 민법 31/31": ["needs:review"],
    "변경 기록 도구: 목록 항목에서 시작한 코드 펜스 인식": ["type:bug"],
}
