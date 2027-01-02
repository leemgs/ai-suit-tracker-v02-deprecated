<p align="center">
  <img src="assets/repo-logo.svg" alt="ai-suit-tracker-v02-deprecated logo" width="100%">
</p>

# AI Lawsuit Monitor (CourtListener/RECAP & News Extractor)

> 📊 **Docs & visual dashboard:** [docs/README.md](docs/README.md) — pipeline, risk-score matrix and repository dashboard charts generated from this repository's own files.

AI 모델 학습을 위한 데이터 무단 사용 및 관련 저작권 소송을 추적하고 분석하는 자동화 도구입니다. 최근 3일 내의 소송 정보를 **CourtListener(RECAP Archive)**와 **뉴스(RSS)**에서 수집하여 GitHub Issue와 Slack으로 통합 리포트를 제공합니다.

> ⚠️ **Deprecated**: 이 저장소는 더 이상 유지보수되지 않습니다(저장소 이름 `-deprecated`).
> GitHub Actions 워크플로도 `.github/workflows/lawsuit-monitor.yml.disabled.20260331`로 이름이 바뀌어 비활성화되어 있습니다.
> 아래 내용은 참고용으로 남겨 둔 마지막 소스 기준 설명입니다.

## ✨ 핵심 기능

### 1. 🔍 다각도 소송 추적
- **CourtListener(RECAP) 정밀 탐색**: "PACER Document" 중 Complaint, Petition 등 소장 위주로 우선 수집합니다.
- **뉴스 기반 보강**: RSS 뉴스를 통해 최신 소송 소식을 수집하고, 관련 도켓(Docket) 정보를 역추적하여 상세 정보를 확장합니다.
- **지능형 쿼리**: `queries.py`에 정의된 정밀한 키워드 조합(AI training, LLM, copyright, DMCA 등)을 사용하여 관련성 높은 항목만 필터링합니다.

### 2. ⚖️ 정밀 데이터 분석
- **AI 학습 위험도 점수(0~100)**: 소장의 내용을 분석하여 저작권 직접 언급, 무단 수집, 학습 직접 언급, 상업적 이용 여부 등을 점수화하고 시각화(🟢, 🟡, ⚠️, 🔥)합니다.
- **주요 섹션 추출**: 소장의 초반 텍스트에서 '소송 이유', 'AI 학습 관련 핵심 주장', '법적 근거'를 자동으로 추출하여 요약합니다.
- **통계 및 가이드**: **Nature of Suit (NOS)** 통계와 함께 각 코드별 의미 안내표를 제공하여 전반적인 법적 트렌드 분석을 돕습니다.

### 3. 🤖 스마트 리포팅 & 중복 제거
- **일자별 통합 이슈**: 매일(KST) 하나의 GitHub Issue를 생성하고, 실행 결과를 댓글로 누적합니다.
- **지능형 정렬**: 리포트 내의 뉴스 및 케이스 목록을 **위험도 예측 점수 내림차순**으로 자동 정렬하여 중요한 이슈를 가장 상단에 배치합니다.
- **중복 제거 시스템 (Dedup Summary)**: 당일 첫 실행 결과를 기준으로 새로운 정보(New)와 중복 정보(Dup)를 구분하여 리포트 가독성을 높입니다.
- **Slack 알람**: 중복 제거 요약, 수집 현황, 최신 RECAP 문서 링크를 포함한 요약을 실시간으로 발송합니다.
- **자동 관리**: 이전 날짜의 열린 이슈를 자동으로 Close 처리하고 링크를 연결합니다.
- **통합 정리 리포트**: 이슈 종료(Close) 직전, 당일에 수집된 모든 리포트 내용을 취합하여 **"당일 소송건들 통합 정리 자료"**를 댓글로 최종 발행합니다.

## 📁 디렉터리 구조

```text
ai-suit-tracker-v02-deprecated
├── .github/workflows/lawsuit-monitor.yml.disabled.20260331  # 비활성화된 워크플로
├── .env.example          # 선택 설정 예시
├── requirements.txt
├── create_pr.py          # GitHub PR 생성용 일회성 보조 스크립트
├── data/known_cases.yml  # 알려진 소송 매칭 정보
├── doc/SOURCE_TREE.md    # 소스 트리 상세 설명
├── callgraph/            # 정적 분석 호출 그래프(dot/png)
├── src/
│   ├── run.py            # 엔트리포인트 (python -m src.run)
│   ├── queries.py        # CourtListener / Google News 검색 쿼리
│   ├── courtlistener.py  # CourtListener API v4 (RECAP 문서·도켓)
│   ├── complaint_parse.py, pdf_text.py  # 소장 PDF 텍스트 추출·섹션 분석
│   ├── fetch.py, extract.py             # 뉴스 RSS 수집·소송 정보 추출
│   ├── render.py         # Markdown 리포트·위험도 점수
│   ├── dedup.py          # 중복 제거·당일 통합 정리 리포트
│   ├── github_issue.py   # GitHub Issue/댓글 API
│   ├── slack.py          # Slack Webhook 전송
│   └── utils.py
└── test/
    ├── verify_debug_log.py   # debug_log / import 확인 스크립트
    └── cl-api-token-test.sh  # CourtListener API 토큰 확인 스크립트 (curl, jq 필요)
```

## 📦 요구 사항
- Python 3 (워크플로는 3.11 사용)
- `requirements.txt`: `feedparser`, `requests`, `python-dateutil`, `PyYAML`, `beautifulsoup4`, `lxml`, `pypdf`

## 🛠️ 설정 가이드

### 1. 필수 환경 변수 (GitHub Secrets 또는 로컬 환경 변수)

| Name | Description |
|---|---|
| `SLACK_WEBHOOK_URL` | Slack Incoming Webhook URL |
| `GITHUB_OWNER` | Repository 소유자 (예: `leemgs`) |
| `GITHUB_REPO` | Repository 이름 |
| `GITHUB_TOKEN` | GitHub API 토큰 (`secrets.GITHUB_TOKEN` 사용 가능) |

하나라도 없으면 `src/run.py`가 `ValueError`로 종료합니다. 워크플로에서는 `GITHUB_OWNER`/`GITHUB_REPO`/`GITHUB_TOKEN`을 GitHub 컨텍스트에서 채웁니다.

### 2. 선택 환경 변수

| Name | Value (Default) | Description |
|---|---|---|
| `COURTLISTENER_TOKEN` | (선택 권장) | CourtListener API v4 인증 토큰 (Secret) |
| `LOOKBACK_DAYS` | `3` | 며칠 전까지의 정보를 수집할지 설정 |
| `ISSUE_TITLE_BASE` | `AI 소송 모니터링` | 생성될 이슈의 기본 제목 |
| `ISSUE_LABEL` | `ai-lawsuit-monitor` | 이슈에 부여할 라벨 이름 |
| `DEBUG` | (미설정) | `1` 설정 시 상세 실행 로그(디버그 메세지) 출력 |

> `SHOW_DOCKET_CANDIDATES`, `COLLAPSE_LONG_CELLS`, `COLLAPSE_ARTICLE_URLS`는 워크플로와 `.env.example`에 남아 있지만 현재 `src/` 코드에서는 읽지 않습니다.

## 🚀 실행 및 로컬 환경

### GitHub Actions (비활성화됨)
- 워크플로 파일 이름이 `.yml.disabled.20260331`이어서 실행되지 않습니다.
- 파일 이름을 `lawsuit-monitor.yml`로 되돌리면 cron `0 */2 * * *`(UTC 기준 2시간마다)과 `workflow_dispatch` 수동 실행이 다시 동작합니다.

### 로컬 실행
```bash
pip install -r requirements.txt
export GITHUB_OWNER=... GITHUB_REPO=... GITHUB_TOKEN=... SLACK_WEBHOOK_URL=...
export COURTLISTENER_TOKEN=...   # 선택
export DEBUG=1                   # 선택
python -m src.run
```
> 코드는 `.env` 파일을 직접 읽지 않으므로 환경 변수로 export 해야 합니다. 실행하면 실제 GitHub 이슈/댓글과 Slack 메시지가 생성됩니다.

### 확인 스크립트
```bash
python test/verify_debug_log.py
```

중복 제거 회귀 테스트(네트워크 호출 없음):

```bash
python -m unittest discover -s test -p test_dedup.py -v
```

주요 뉴스·사건 표만 대상으로 중복 제거하며, 뒤에 이어지는 상세 문서 표는 보존합니다.

## 📊 위험도 평가 기준 (Evaluation Matrix)

| 항목 | 조건 (주요 키워드) | 점수 |
|---|---|---|
| **저작권 직접 언급** | 820, 3820, 'copyright' 등 | +30 |
| **무단 데이터 수집 명시** | scrape, crawl, ingest, harvest, mining, unauthorized 등 | +25 |
| **모델 학습 직접 언급** | train, training, model, llm, generative ai, diffusion 등 | +20 |
| **저작권 관련/쟁점** | infringement, dmca, fair use, derivative, exclusive 등 | +10 |
| **상업적 사용** | commercial, profit, monetiz, revenue, enterprise 등 | +10 |
| **집단소송** | class action, putative class, representative 등 | +5 |
| **데이터 제공 계약/협력** | contract, licensing, agreement, partnership, 계약 등 | -10 |

- **80~100 🔥**: 무단 수집 + 학습 + 상업적 사용 (고위험 리스크)
- **60~79 ⚠️**: 모델 학습 직접 언급 및 관련 쟁점 수반
- **40~59 🟡**: 학습 데이터 관련 법적 쟁점 존재
- **0~39 🟢**: 간접 연관 또는 일반적인 주변 이슈 (정식 계약 포함시 감점 적용)

## 📝 참고 사항
- **RECAP 데이터**: PACER에 등록된 문서 중 "공개(RECAP)"된 문서만 접근 가능합니다. 문서가 없는 경우 힌트 정보만 제공됩니다.
- **KST 기준**: 이슈 생성 및 타임스탬프는 한국 표준시(Asia/Seoul)를 기준으로 작동합니다.
- **GitHub Permissions**: Workflow 실행 시 `issues: write` 권한이 필요합니다.

