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

# Numbered issues are maintained on GitHub. Bodies below capture the reviewed text.
PRESERVE_EXISTING = True

EPICS = {
    "M1": {
        "number": 5,
        "title": "[로드맵] M1 규칙 기반 병합 자동화",
        "body": """## 목표
사람이 PR마다 판단하던 병합을 규칙으로 바꾼다: **CI 필수 검사 통과 + 현재 head에 대한 Codex 리뷰 완료 + 미해결 Codex 스레드 없음 → 자동 squash 병합.**

## 완료 기준
- 모든 저장소 main 규칙셋에 `codex-review` 필수 상태가 있고 자동 병합이 켜져 있다.
- 중앙 게이트(`.github/workflows/codex-gate.yml`, `scripts/codex_gate.py`) 변경은 SHA 고정 호출로만 배포된다.

## 의존·연계
- 중앙 게이트: kapanet-dev/.github#4(병합됨). 파일럿: kapa_edu_1.
- 게이트가 켜지기 전까지는 같은 판정을 하는 운영 스크립트로 병합한다(코덱스 상태가 현재 head·완료·미해결 없음·mergeable CLEAN).

## 인수인계 메모
- Codex 지적은 수정 push → 스레드 resolve → `@codex review` 순서. 무효 지적은 근거 링크로 답하고 resolve.
- 일정 실행(30분)은 호출 파일이 main에 있어야 동작한다.

## 하위 이슈
- [x] kapanet-dev/kapa_exam#16 Codex 리뷰 게이트 도입과 자동 병합 전환
- [x] kapanet-dev/.github#18 리뷰 게이트 상태 쓰기를 신뢰 컨텍스트로 이동
- 중복으로 종료한 시험 #19의 결과는 #16에서 확인한다.
- [x] kapanet-dev/kapa_runtime#24 Codex 리뷰 게이트 도입과 자동 병합 전환
- [x] kapanet-dev/kapa_knowledge#6 Codex 리뷰 게이트 도입과 자동 병합 전환
- [x] kapanet-dev/kapa_mcp#19 Codex 리뷰 게이트 도입과 자동 병합 전환
- [x] kapanet-dev/kapa_skills#27 Codex 리뷰 게이트 도입과 자동 병합 전환
- [x] kapanet-dev/kapanet-dev.github.io#7 Codex 리뷰 게이트 도입과 자동 병합 전환
""",
        "children": [
            ("kapa_exam", None, None, 16),
            ("kapa_runtime", None, None, 24),
            ("kapa_knowledge", None, None, 6),
            ("kapa_mcp", None, None, 19),
            ("kapa_skills", None, None, 27),
            ("kapanet-dev.github.io", None, None, 7),
            (".github", None, None, 18),
        ],
    },
    "M2": {
        "number": 6,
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
- 누적 스택은 병합됐다. [Actions 실행](https://github.com/kapanet-dev/kapa_runtime/actions/runs/50357438508)에서 test는 성공했으나 collect는 생략됐다.
- 다음 단계는 시간 분할·중단 복구, 빈 경로 복원, 비게시 수집, HF와 저널 대조, 롤백 리허설이다. 로컬 게시 종료와 예약 재진입 차단을 확인한 뒤 한 게시자만 전환한다.

## 하위 이슈
- [ ] kapanet-dev/kapa_runtime#81 전국 세부 지역 수집과 HF 공개 검증
- [ ] kapanet-dev/kapa_runtime#5 레이아웃 S 이행과 CI 관문 검증
- [ ] kapanet-dev/kapa_runtime#4 계정 이전 매니페스트 배포 관문 마련
- [ ] kapanet-dev/kapa_runtime#3 공개 데이터 라이선스 표기 정리 방안 설계
- [ ] kapanet-dev/kapa_runtime#30 로컬 일일 activate 장시간 CPU 점유(운영 리비전의 고정 크기 읽기)
- [x] kapanet-dev/kapa_runtime#25 누적 스택(#10, #12–#17) Codex 지적 해소와 원자적 병합
- [ ] kapanet-dev/kapa_runtime#26 Actions 누적 실행 dry-run과 컷오버 관문 통과
- [ ] kapanet-dev/kapa_runtime#27 일일 작업 시간 분할(durable intent) 구현
- [ ] kapanet-dev/kapa_runtime#129 R-ONE 증분 15,727행의 요청별 원천 추적과 재개 검증
- [ ] kapanet-dev/kapa_runtime#131 시장 게시 전 기존 판본 복구와 변경분 검증 비용 분리 및 개선
- [ ] kapanet-dev/kapa_runtime#134 시장 원천 로컬 선수집과 HF 일괄 게시 분리
- [ ] kapanet-dev/kapa_runtime#150 전국 공시가격 8종의 공고·첨부 판본별 누락 검출과 중단 재개
- [ ] kapanet-dev/.github#91 모든 HF 자료에서 통계별 선택과 실제 수록 범위·사용법을 검증
- [ ] kapanet-dev/kapa_runtime#157 Ubuntu 합성 시험이 10분을 넘을 때 지연 단계와 반복 비용을 추적
""",
        "children": [
            ("kapa_runtime", None, None, 5),
            ("kapa_runtime", None, None, 4),
            ("kapa_runtime", None, None, 3),
            ("kapa_runtime", None, None, 25),
            ("kapa_runtime", None, None, 26),
            ("kapa_runtime", None, None, 27),
            ("kapa_runtime", None, None, 30),
            ("kapa_runtime", None, None, 81),
            ("kapa_runtime", None, None, 129),
            ("kapa_runtime", None, None, 131),
            ("kapa_runtime", None, None, 134),
            ("kapa_runtime", None, None, 150),
            (".github", None, None, 91),
            ("kapa_runtime", None, None, 157),
        ],
    },
    "M3": {
        "number": 7,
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
- 블라인드 풀이는 저장소 도구(`first/tools/revised_blind.py`)로만 얻는다. 원문 NN.tex·정답표를 먼저 열지 않는다.

## 하위 이슈
- [ ] kapanet-dev/kapa_exam#17 20회 1차 시험일 공식 출처 확인 필요
- [ ] kapanet-dev/kapa_exam#15 회계학: 개념체계 적용 시작일 미확인 4건
- [x] kapanet-dev/kapa_exam#14 작성자 수정 후 재검토: 회계학 33/17, 민법 31/31
- [ ] kapanet-dev/kapa_exam#13 감정평가관계법규 37/10 근거 조문 교체 후 재검토
- [ ] kapanet-dev/kapa_exam#12 블라인드 불일치 항목 새 검토자 배정
- [ ] kapanet-dev/kapa_exam#11 감정평가관계법규 36회 수락 대장 판2(edition 2) 반영
- [ ] kapanet-dev/kapa_exam#10 부동산학원론: 국토교통부 출처가 필요한 항목
- [ ] kapanet-dev/kapa_exam#9 잔여 개별 수정: 민법 28/34, 법규 32/28·34/14·26/30
- [ ] kapanet-dev/kapa_exam#8 검토 린트(#117) 병합과 경고 정리

1·2차 시험 통계와 문항별 법령 링크는 수험생용 도구로 관리한다. 통계 게시와 개별 대장의 독립 검토는 별도로 확인한다.
- [x] kapanet-dev/kapa_exam#81 1차 승인 문항의 상대 난이도와 균형 조판용 목록
- [ ] kapanet-dev/kapa_exam#91 HF 통합본에서 원문·개정판·평가 이력의 문항 식별자 교차 검증
""",
        "children": [
            ("kapa_exam", None, None, 17),
            ("kapa_exam", None, None, 15),
            ("kapa_exam", None, None, 14),
            ("kapa_exam", None, None, 13),
            ("kapa_exam", None, None, 12),
            ("kapa_exam", None, None, 11),
            ("kapa_exam", None, None, 10),
            ("kapa_exam", None, None, 9),
            ("kapa_exam", None, None, 8),
            ("kapa_exam", None, None, 81),
            ("kapa_exam", None, None, 91),
        ],
    },
    "M4": {
        "number": 8,
        "title": "[로드맵] M4 개정·보류 문항 프로그램",
        "body": """## 목표
현행 법령·기준으로는 원문 정답이 성립하지 않는 문항(개정 revised / 대안 A)과 보류 문항을 별도 프로그램으로 검토·공개한다.

## 완료 기준
- 개정 대장(문항·정답 개정 TeX 포함)의 검토 규칙과 PR 단위가 확정되고, 보류(약 267건) 분류가 끝난다.
- 매 회차 40문항을 유지한다(폐기 없음, 전제 추가로 재작성, 원문 오류 유형 기록).

## 의존·연계
- M3 유효 검토 중 `revised` 상태로 분류된 대장(예: 회계학 31건)은 여기서 처리.

## 하위 이슈
- [ ] kapanet-dev/kapa_exam#18 1차 기출 개정판 검토와 공개 순서 정리
- [x] kapanet-dev/kapa_exam#7 개정(revised) 대장 검토 규칙과 PR 단위 설계
- [ ] kapanet-dev/kapa_exam#6 보류 문항 분류(약 267건)

## 수험생용 학습 안내
- [ ] kapanet-dev/kapa_exam#20 2차 학습 자료 FAQ 게시 여부 검토. 개정 대장 수락과 별개로 추적한다.""",
        "children": [
            ("kapa_exam", None, None, 18),
            ("kapa_exam", None, None, 7),
            ("kapa_exam", None, None, 6),
            ("kapa_exam", None, None, 20),
        ],
    },
    "M5": {
        "number": 9,
        "title": "[로드맵] M5 MCP 0.2 정식 배포",
        "body": """## 목표
kapa_mcp를 MCPB 번들로 정식 배포하고 Claude·Codex 양쪽 설치·이전 경로를 문서화한다.

## 완료 기준
- [정식 릴리스 v0.3.2](https://github.com/kapanet-dev/kapa_mcp/releases/tag/v0.3.2)에 MCPB와 SHA-256이 공개됐다. 기존 rc.2 이후의 정식 배포 이력은 유지한다.
- 이전 설치 작업공간 안내·클린 설치 검증 완료.

## 의존·연계
- 문항 데이터 = M3 수락 대장, 데이터 도구 = M2 검증 스냅샷.

## 하위 이슈
- [x] kapanet-dev/kapa_mcp#20 MCPB rc.2 빌드: UNC 경로 필터 수정(#16) 포함
- [x] kapanet-dev/kapa_mcp#21 변경 기록 도구: 목록 항목에서 시작한 코드 펜스 인식
- [ ] kapanet-dev/kapa_mcp#6 이전된 설치 주소의 클린 설치 검증
- [x] kapanet-dev/kapa_mcp#7 기존 설치 작업공간의 이전 안내
- [ ] kapanet-dev/kapa_mcp#5 MCP 디렉터리 등록 여부 검토
- [ ] kapanet-dev/kapa_mcp#93 1·2차 시험 통계의 회차·과목·영역·주제별 조회
- [ ] kapanet-dev/kapa_mcp#94 기출 원문과 개정판 선택 및 난이도·개정 이력 조회
- [ ] kapanet-dev/kapa_mcp#95 시험 기준일과 법령 시행일을 대조하고 판본 미확정 표시
- [x] kapanet-dev/kapa_runtime#6 README의 데이터 MCP 도구 수 정정
""",
        "children": [
            ("kapa_mcp", None, None, 20),
            ("kapa_mcp", None, None, 21),
            ("kapa_mcp", None, None, 6),
            ("kapa_mcp", None, None, 7),
            ("kapa_mcp", None, None, 5),
            ("kapa_mcp", None, None, 93),
            ("kapa_mcp", None, None, 94),
            ("kapa_mcp", None, None, 95),
            ("kapa_runtime", None, None, 6),
        ],
    },
    "M6": {
        "number": 10,
        "title": "[로드맵] M6 보안·의존성 위생",
        "body": """## 목표
Dependabot·CodeQL 경보를 해소하고 의존성 잠금 파일이 해시 고정 상태를 유지하게 한다.

## 완료 기준
- 각 저장소 main의 미해결 Dependabot 경보 0(또는 사유 기록), CodeQL 경보는 수정 또는 사용자 승인된 dismiss.

## 인수인계 메모
- Dependabot 묶음 갱신이 새 전이 의존성을 해시 없이 빠뜨릴 수 있다(kapa_skills#23의 tzdata) → 잠금 재생성 후 push.
- CodeQL·보안 경고는 오케스트레이터가 직접 판단한다(사용자 위임 2026-12-07): 실제 위험이면 코드로 수정, 구조상 오탐이면 근거를 적어 dismiss. 애매하면 방어적 수정을 우선한다.

## 하위 이슈
- [x] kapanet-dev/kapa_runtime#28 Dependabot 경보 30건 해소
- [x] kapanet-dev/kapa_runtime#29 CodeQL clear-text-logging 경보 3건 판단
- [x] kapanet-dev/kapa_skills#28 Dependabot 경보 15건 해소
- [ ] kapanet-dev/.github#94 시험 HF 작성기를 패치된 PyArrow로 전환하고 동결 통계 환경과 분리
- [ ] kapanet-dev/.github#95 코드 검토 완료 후 보안 검토 기록이 없는 PR과 Dependabot 실행 누락 점검
""",
        "children": [
            ("kapa_runtime", None, None, 28),
            ("kapa_runtime", None, None, 29),
            ("kapa_skills", None, None, 28),
            (".github", None, None, 94),
            (".github", None, None, 95),
        ],
    },
    "M7": {
        "number": 11,
        "title": "[로드맵] M7 실무자 지원",
        "body": """## 목표
KAPANET-DEV가 수험생뿐 아니라 **현업 감정평가사의 실제 업무**(법령·기준 근거 확인, 거래사례·통계 조회, 평가서 작성 보조)를 돕도록 한다.

## 완료 기준
- 실무 시나리오 목록과 각 시나리오의 근거·데이터·도구 경로가 정의되고, 지식 저장소·스킬·MCP·사이트에 반영된다.

## 의존·연계
- 근거 지식(kapa_knowledge), 라우팅(kapa_skills), 도구(kapa_mcp), 데이터(M2), 공개 사이트.

## 하위 이슈
- [x] kapanet-dev/kapa_skills#29 실무 감정평가 작업 시나리오 정의
- [ ] kapanet-dev/kapa_runtime#32 사건별 근거 묶음과 업무 재개·확정 유보 계약 정의
- [ ] kapanet-dev/kapa_runtime#33 필지·건축물 식별과 기준시점별 규제 근거 모델 검증
- [ ] kapanet-dev/kapa_knowledge#7 Claim의 적용조건·반대근거와 법령 개정 영향 검토 도입
- [ ] kapanet-dev/kapa_runtime#34 실무 평가셋과 검색 기준선 구축: 판본·유보·계산·누수 측정
- [x] kapanet-dev/kapa_runtime#35 다중 사용자·공간 분석 전환 조건과 원격 접근 경계 ADR 작성
- [x] kapanet-dev/.github#15 현행 구조 안내: 저장소별 책임·구현 인터페이스·제안 단계 기능 표
- [x] kapanet-dev/kapa_runtime#36 설계 보관본의 옛 GitHub 소유자 표기 정리
- [x] kapanet-dev/kapa_skills#7 라우팅 후보의 유지 사유 정리
- [ ] kapanet-dev/kapa_skills#6 Zensical 배포 후 한국어 검색·증분 빌드 개선
- 별도 추진하지 않기로 종료한 항목은 kapanet-dev/kapa_knowledge#2에 기록했다.
- [ ] kapanet-dev/kapa_mcp#8 연결 FAQ 위키 시범 준비
- [ ] kapanet-dev/kapa_runtime#121 공시가격 과거 20개 판의 CSV 구조와 지역 공란 검토
- [ ] kapanet-dev/kapa_runtime#122 표준주택 2024 및 공동주택 2005·2014 가격 결측과 비정상 값 확인
- [ ] kapanet-dev/kapa_runtime#145 2026 표준지 공시지가 집계의 원천 판본과 생성 근거 확인
- [ ] kapanet-dev/kapa_runtime#123 청주 개별주택가격 2025년 1월 동일 행 246건의 주택 식별 기준 확인
- [ ] kapanet-dev/kapa_runtime#127 HF 공개 데이터셋 main 최신판을 유형별 Storage Bucket에 증분 복제
""",
        "children": [
            ("kapa_skills", None, None, 29),
            ("kapa_skills", None, None, 7),
            ("kapa_skills", None, None, 6),
            ("kapa_mcp", None, None, 8),
            ("kapa_runtime", None, None, 32),
            ("kapa_runtime", None, None, 33),
            ("kapa_knowledge", None, None, 7),
            ("kapa_runtime", None, None, 34),
            ("kapa_runtime", None, None, 35),
            (".github", None, None, 15),
            ("kapa_runtime", None, None, 36),
            ("kapa_runtime", None, None, 121),
            ("kapa_runtime", None, None, 122),
            ("kapa_runtime", None, None, 145),
            ("kapa_runtime", None, None, 123),
            ("kapa_runtime", None, None, 127),
        ],
    },
    "M8": {
        "number": 21,
        "title": "[로드맵] M8 에이전트 기본 환경(agent-kit)",
        "body": """## 목표
새 컴퓨터(또는 다른 사람의 환경)에서 Claude Code·Codex·opencode 같은 에이전트를 **0단계부터 간단히** 설정하고, 감정평가와 무관하게 모든 작업에 도움이 되는 범용 스킬을 한곳에서 관리한다. 저장소: kapanet-dev/agent-kit.

## 완료 기준
- 운영체제별 0단계 부트스트랩(기본 dry-run)이 깨끗한 환경(Codespaces·새 VM)에서 검증된다.
- 범용 스킬(비밀 파일 관리, worktree 정리, PR 리뷰 루프, GitHub 운영, 작업 설계 우선, 하위 에이전트 운용, CI 효율, 장시간 작업, Windows 셸 함정)이 호스트별로 설치된다.
- `.github`은 계정 공통 설정·재사용 워크플로·저장소 운영 도구만 담고, 에이전트 도구 안내는 agent-kit로 옮긴다.

## 인수인계 메모
- 스킬에는 특정 프로젝트 경로·계정·개인 정보·자격 증명 값을 넣지 않는다(시험으로 검사).

## 하위 이슈
- [x] kapanet-dev/agent-kit#1 0단계 부트스트랩과 범용 스킬 초기 구성
- [ ] kapanet-dev/agent-kit#2 깨끗한 환경에서 부트스트랩 검증(Codespaces·Windows 새 사용자)
- [x] kapanet-dev/agent-kit#3 저장소 운영 설정: 규칙셋·Codex 게이트·traffic·라벨
- [x] kapanet-dev/.github#24 .github 구조 정리: 에이전트 도구 안내를 agent-kit로 이동
""",
        "children": [
            ("agent-kit", None, None, 1),
            ("agent-kit", None, None, 2),
            ("agent-kit", None, None, 3),
            (".github", None, None, 24),
        ],
    },
    "M9": {
        "number": 27,
        "title": "[로드맵] M9 법령 개정 반영",
        "body": """## 목표
국가법령정보센터와 정기 대조해 현행 개정을 반영하고, 공포됐지만 아직 시행되지 않은 개정은 법령별 이슈(라벨 `law:scheduled`)로 추적해 **시행일에** 반영한다. 바뀐 현행 판본을 인용한 대장은 재검증한다.

## 운영
- 절차: kapa_skills `rules/skill-update-maintenance`(fetch_laws --check → diff_laws → build_laws → split_standard → graph → validate), PR로 반영.
- 시행 예정 개정은 현행 본문에 넣지 않는다. 시행일이 지나면 해당 이슈를 처리하고 닫는다.
- 2026-12-07 최신화: kapa_skills#35(현행 20개 법령), 시행 예정 20건 이슈, 대장 재검증 kapanet-dev/kapa_exam#5.

## 인수인계 메모
- 다음 정기 대조 때 미시행 판본 전수의 조문별 본문·부칙 대조와 영향 파일 확정이 남아 있다("확인 후보" 이슈).

## 2026-12-19 진행 상황
- 12월 17일 시행분은 kapanet-dev/kapa_skills#88, kapanet-dev/kapa_knowledge#28, kapanet-dev/kapa_mcp#71까지 연동했다. kapanet-dev/kapa_skills#49 및 kapanet-dev/kapa_skills#50의 2027년 시행분은 별도로 남아 있다.
- 우선 대조할 항목은 kapanet-dev/kapa_skills#36, kapanet-dev/kapa_skills#37 및 kapanet-dev/kapa_skills#55 중 시행일이 지난 후보이다.

## 하위 이슈
- [ ] kapanet-dev/kapa_skills#36 [법령 갱신] 공항시설법 시행 예정 개정 반영 (시행 2026-12-09)
- [ ] kapanet-dev/kapa_skills#37 [법령 갱신] 자동차관리법 시행 예정 개정 반영 (시행 2026-12-17~)
- [ ] kapanet-dev/kapa_skills#38 [법령 갱신] 공공주택 특별법 시행 예정 개정 반영 (시행 2027-03-09)
- [ ] kapanet-dev/kapa_skills#39 [법령 갱신] 주택법 시행 예정 개정 반영 (시행 2027-03-09~)
- [ ] kapanet-dev/kapa_skills#40 [법령 갱신] 녹색건축물 조성 지원법 시행 예정 개정 반영 (시행 2027-03-09)
- [ ] kapanet-dev/kapa_skills#41 [법령 갱신] 농어업경영체 육성 및 지원에 관한 법률 시행 예정 개정 반영 (시행 2027-04-28)
- [ ] kapanet-dev/kapa_skills#42 [법령 갱신] 산림자원의 조성 및 관리에 관한 법률 시행 예정 개정 반영 (시행 2027-05-13)
- [ ] kapanet-dev/kapa_skills#43 [법령 갱신] 농어촌정비법 시행 예정 개정 반영 (시행 2027-06-17)
- [ ] kapanet-dev/kapa_skills#44 [법령 갱신] 급경사지 재해예방에 관한 법률 시행 예정 개정 반영 (시행 2027-07-08)
- [ ] kapanet-dev/kapa_skills#45 [법령 갱신] 공사중단 장기방치 건축물의 정비 등에 관한 특별조치법 시행 예정 개정 반영 (시행 2027-09-09)
- [ ] kapanet-dev/kapa_skills#46 [법령 갱신] 소규모주택정비에 관한 특례법 시행 예정 개정 반영 (시행 2027-09-09)
- [ ] kapanet-dev/kapa_skills#47 [법령 갱신] 제주특별자치도 설치 및 국제자유도시 조성을 위한 특별법 시행 예정 개정 반영 (시행 2027-09-09~)
- [ ] kapanet-dev/kapa_skills#48 [법령 갱신] 대도시권 광역교통 관리에 관한 특별법 시행 예정 개정 반영 (시행 2027-09-09)
- [ ] kapanet-dev/kapa_skills#49 [법령 갱신] 토지보상법 시행 예정 개정 반영 (시행 2026-12-17~)
- [ ] kapanet-dev/kapa_skills#50 [법령 갱신] 국토계획법 시행 예정 개정 반영 (시행 2026-12-17~)
- [ ] kapanet-dev/kapa_skills#51 [법령 갱신] 도시정비법 시행 예정 개정 반영 (시행 2027-09-09)
- [ ] kapanet-dev/kapa_skills#52 [법령 갱신] 도시정비법 시행령 시행 예정 개정 반영 (시행 2028-01-01)
- [ ] kapanet-dev/kapa_skills#53 [법령 갱신] 도시정비법 시행규칙 시행 예정 개정 반영 (시행 2028-01-01)
- [ ] kapanet-dev/kapa_skills#54 [법령 갱신] 수산업법 시행령 제36895호 시행 시 별표와 인용 점검
- [ ] kapanet-dev/kapa_skills#55 [법령 갱신] 시행 예정 판본 확인 후보(본문 대조 대기) (시행 2024-01-09~)
- [x] kapanet-dev/kapa_exam#5 법령 최신화(2026-12-07) 후 현행 근거 판본 재검증: 수락 대장 101건
- [ ] kapanet-dev/.github#88 통합 직후 Skills·Knowledge 법령 판본과 실무 근거를 함께 갱신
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
            (".github", None, None, 88),
        ],
    },
}

HANDOFF = {
    "number": 12,
    "title": "[로드맵] 운영·인수인계 안내",
    "body": """이 저장소의 `epic` 이슈들이 KAPANET-DEV 전체 로드맵입니다. 각 epic = 마일스톤(M0–M13, 모든 관련 저장소에 같은 이름), 실제 작업 = 각 저장소의 하위 이슈입니다. 사용자 프로젝트 **KAPANET-DEV 로드맵**에서 전체를 볼 수 있습니다.

## 목표별 실행 순서와 완료 근거

[최종 목표](https://github.com/kapanet-dev/.github/blob/main/docs/mission.md) · [진행 보드](https://github.com/users/kapanet-dev/projects/1)

마일스톤 번호는 작업 분야를 나타낸다. 의존성이 없는 작업은 병렬로 진행한다.

| 경로 | 선행 작업 → 검증 | 완료 근거 |
| --- | --- | --- |
| 수험생 | M3·M4 원문과 개정 이력 → M9 기준일별 법령 → M5 [시험 조회](https://github.com/kapanet-dev/kapa_mcp/issues/93) | 1차 원문·개정·난이도와 2차 소문항 통계를 원문까지 추적하고 판본 미확정 시 판단 보류 |
| 시장 자료 | M2 [선수집](https://github.com/kapanet-dev/kapa_runtime/issues/134)·[복구 비용](https://github.com/kapanet-dev/kapa_runtime/issues/131) → [전국 게시](https://github.com/kapanet-dev/kapa_runtime/issues/81) | 중단 후 중복 없이 재개하고 게시판본과 조회 결과 대조. [R-ONE](https://github.com/kapanet-dev/kapa_runtime/issues/129)은 원천 증빙 별도 확인 |
| 실무자 | M7·M9 근거 확보 → M10 토지와 M11 건물 → M12 허브 → M13 분야 확장 | 비교사례 선정·제외 이유와 단가 산식, 단위, 중간값을 동일 입력으로 재현 |
| 공통 도구 | M8 설치 환경과 M5 MCP → M12 [실사용 검증](https://github.com/kapanet-dev/kapa_mcp/issues/83) | Claude·Codex 각각 허브 단독과 MCP 설치 경로를 비교. 미실행 환경을 구분 |

M0 인계, M1 병합 관리, M6 보안 점검은 전 과정에 적용한다. 착수 전에 담당·선행 이슈·완료 기준을 정한다. 변경 후에는 검증한 커밋, 데이터 판본, 배포 여부, 실패 사유와 다음 행동을 담당 이슈에 남긴다. 구현·게시·실사용 확인을 구분하고 남은 범위는 담당 이슈에 연결한다.

## 이어받는 방법
1. 프로젝트 보기(작업 흐름별)에서 진행 중 항목을 확인하고, 해당 epic 본문의 "인수인계 메모"를 읽는다.
2. 작업은 소유 저장소의 하위 이슈 단위로 하고, PR 본문에 `Refs kapanet-dev/<repo>#N`을 남긴다.
3. 새 장기 작업은 하위 이슈를 만들고 마일스톤을 지정한 뒤 epic의 하위 이슈로 연결한다.

## 운영 규칙
- 병합: CI 필수 검사 + 현재 head에 대한 코드·보안 리뷰 통과 및 CodeQL 확인 + 미해결 Codex 스레드 없음 → squash 병합, 브랜치 삭제.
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

## 공통 운영
- [ ] kapanet-dev/.github#59 전체 저장소 언어별 린터·포매터 적용과 누락 점검
- [ ] kapanet-dev/.github#87 저장소별 스킬·에이전트 지침과 공통 정책의 불일치 해소
- [ ] kapanet-dev/.github#85 종료한 과제의 실제 배포·조회·복구 결과를 현행 로드맵과 재대조

수험생용 시험 통계와 문항별 법령 링크는 실무자용 법령 탐색과 구분한다. 저장소 경계를 변경할 때는 [공통 구조](https://github.com/kapanet-dev/.github/blob/main/docs/architecture.md)와 기존 링크·설치 경로를 함께 확인한다.""",
    "children": [
        (".github", None, None, 59),
        (".github", None, None, 87),
        (".github", None, None, 85),
    ],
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
    "M0": ["type:task"],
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


MILESTONES["M10"] = (
    "M10 토지 인근지역과 비교사례",
    "대상 필지와 기준시점에서 출발해 인근지역 경계와 비교표준지·거래·평가사례의 채택 근거를 재현한다.",
)
EPIC_LABELS["M10"] = ["type:task", "area:data", "priority:normal"]
EPICS["M10"] = {
    "number": 71,
    "title": "[로드맵] M10 토지 인근지역과 비교사례",
    "body": """## 목표
대상 필지와 기준시점에서 출발해 인근지역 경계와 비교표준지·거래·평가사례의 채택 근거를 재현한다.

## 선행 조건과 완료 기준
M7의 kapanet-dev/kapa_runtime#32, kapanet-dev/kapa_runtime#33, kapanet-dev/kapa_runtime#34, kapanet-dev/kapa_runtime#35를 재사용한다. M2의 실제 전국 공개 범위를 확인한다. 동일 입력과 고정 판본으로 후보·근거·보류 사유를 재현하고 평가자가 경계 및 사례를 수정할 수 있어야 한다.

관련 상위 방향은 kapanet-dev/.github#11에서 확인한다. 설계와 검증을 마친 기능만 지원 대상으로 표시한다.""",
    "children": [
        ("kapa_runtime", None, None, 116),
        ("kapa_runtime", None, None, 117),
        ("kapa_runtime", None, None, 124),
        ("kapa_runtime", None, None, 125),
        ("kapa_runtime", None, None, 126),
        ("kapa_skills", None, None, 102),
    ],
}

MILESTONES["M11"] = (
    "M11 건물 단가와 원가 산정",
    "용도·구조·등급별 신축단가와 공사비 계열을 결합해 재조달원가부터 감가수정까지 검산한다.",
)
EPIC_LABELS["M11"] = ["type:task", "area:data", "priority:normal"]
EPICS["M11"] = {
    "number": 72,
    "title": "[로드맵] M11 건물 단가와 원가 산정",
    "body": """## 목표
용도·구조·등급별 신축단가와 공사비 계열을 결합해 재조달원가부터 감가수정까지 검산한다.

## 선행 조건과 완료 기준
M7의 근거 묶음을 공유한다. M10과 병행 가능하다. KOSIS 한 달치 발췌만으로 시점수정하지 않는다. 검산 사례에서 단위·기준년·포함 범위가 다르면 계산을 보류한다.

관련 상위 방향은 kapanet-dev/.github#11에서 확인한다. 설계와 검증을 마친 기능만 지원 대상으로 표시한다.""",
    "children": [
        ("kapa_runtime", None, None, 118),
        ("kapa_skills", None, None, 103),
    ],
}

MILESTONES["M12"] = (
    "M12 통합 실무 허브와 클라우드 운영",
    "상시 로컬 서버 없이 수험·실무·에이전트가 같은 허브와 검증된 자료를 쓰는 경로를 시험한다.",
)
EPIC_LABELS["M12"] = ["type:task", "area:docs", "priority:normal"]
EPICS["M12"] = {
    "number": 73,
    "title": "[로드맵] M12 통합 실무 허브와 클라우드 운영",
    "body": """## 목표
상시 로컬 서버 없이 수험·실무·에이전트가 같은 허브와 검증된 자료를 쓰는 경로를 시험한다.

## 선행 조건과 완료 기준
M6 보안과 M7 사건 격리 기준을 적용한다. 공개 예시로 M10의 첫 흐름을 검증한 뒤 M11을 연결한다. 실사건·유료 자원·소유권 이전은 별도 결정한다. 초기 운영비, 절전 후 복귀와 이전 실패 시 복구를 검증한다.

관련 상위 방향은 kapanet-dev/.github#11에서 확인한다. 설계와 검증을 마친 기능만 지원 대상으로 표시한다.""",
    "children": [
        ("kapanet-dev.github.io", None, None, 71),
        ("kapa_runtime", None, None, 119),
        ("kapa_runtime", None, None, 120),
        ("kapa_mcp", None, None, 83),
        ("kapanet-dev.github.io", None, None, 76),
        ("kapa_mcp", None, None, 96),
        ("kapa_mcp", None, None, 98),
    ],
}

MILESTONES["M13"] = (
    "M13 평가 분야 확장과 품질 검증",
    "토지·건물에서 수익형 부동산, 설비, 권리, 보상평가로 평가 지원 범위를 넓힌다.",
)
EPIC_LABELS["M13"] = ["type:task", "area:knowledge", "priority:low"]
EPICS["M13"] = {
    "number": 74,
    "title": "[로드맵] M13 평가 분야 확장과 품질 검증",
    "body": """## 목표
토지·건물에서 수익형 부동산, 설비, 권리, 보상평가로 평가 지원 범위를 넓힌다.

## 선행 조건과 완료 기준
M10·M11의 검산 체계와 M12의 공통 조회 형식을 재사용한다. 목적별·유형별·보상평가를 구분하고 감정평가 실무기준 목차와 대조한다. 각 분야의 제공 범위, 반례와 유보 조건을 공개한다.

관련 상위 방향은 kapanet-dev/.github#11에서 확인한다. 설계와 검증을 마친 기능만 지원 대상으로 표시한다.""",
    "children": [
        ("kapa_knowledge", None, None, 34),
        ("kapa_skills", None, None, 104),
    ],
}
