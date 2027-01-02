# ai-suit-tracker-v02-deprecated docs

> Entry point for the `docs/` folder. **AI 학습 데이터·저작권 소송 모니터 v02**의 마지막 소스 기준 문서입니다. 이 저장소는 이름에 `-deprecated`가 붙은 **유지보수 종료 저장소**이고, GitHub Actions 워크플로도 `.yml.disabled.20260331`로 비활성화되어 있습니다. 아래 내용은 참고용입니다.

![ai-suit-tracker-v02-deprecated 저장소 현황: 추적 파일 30, src 모듈 13개 2,277줄, 고정 의존성 7개, dedup 회귀 테스트 2개, callgraph 163 노드/256 엣지, GitHub Actions 비활성, deprecated 저장소, GitHub star 1](figures/suit-tracker-dashboard.svg)

<sub>📊 그림은 [`figures/make_figures.py`](figures/make_figures.py)가 저장소 파일을 읽어 생성합니다.</sub>

## 한눈에 보기

| 항목 | 값 | 근거 |
| --- | --: | --- |
| 상태 | **Deprecated** — 유지보수 종료, 워크플로 비활성 | 저장소 이름; `.github/workflows/lawsuit-monitor.yml.disabled.20260331` |
| 추적 파일 | **30** | `git ls-files` (코드 기준) |
| `src/` 모듈 | **13개 · 2,277줄** (`courtlistener.py` 746 · `render.py` 406 · `dedup.py` 316 · `run.py` 247 · `extract.py` 216 …) | `wc -l src/*.py` |
| 고정 의존성 | **7** — `feedparser`, `requests`, `python-dateutil`, `PyYAML`, `beautifulsoup4`, `lxml`, `pypdf` (`==`) | `requirements.txt` |
| 테스트 | dedup 회귀 테스트 **2개** + `verify_debug_log.py` + `cl-api-token-test.sh` | `test/` |
| callgraph | **163 노드 / 256 엣지** (외부 `ext` 노드 87) | `callgraph/callgraph.dot` |
| GitHub stars | **1** | `gh repo view leemgs/ai-suit-tracker-v02-deprecated` |

## 파이프라인

![AI 소송 모니터 파이프라인: queries.py 검색 쿼리 → courtlistener.py(API v4 RECAP) + fetch.py/extract.py(뉴스 RSS) → complaint_parse.py/pdf_text.py 소장 분석 → render.py 위험도 점수·Markdown → dedup.py 중복 제거 → github_issue.py 이슈 댓글·이전 이슈 Close + slack.py Webhook](figures/suit-tracker-pipeline.svg)

| 모듈 | 줄 | 역할 (README §디렉터리 구조) |
| --- | --: | --- |
| `src/run.py` | 247 | 엔트리포인트 `python -m src.run`; 필수 환경 변수 검증, KST 날짜 이슈 |
| `src/queries.py` | 18 | CourtListener·Google News 검색 쿼리 |
| `src/courtlistener.py` | 746 | CourtListener API v4 RECAP 문서·도켓 |
| `src/complaint_parse.py` · `src/pdf_text.py` | 79 · 30 | 소장 PDF 텍스트 추출·섹션 분석 |
| `src/fetch.py` · `src/extract.py` | 53 · 216 | 뉴스 RSS 수집·소송 정보 추출 |
| `src/render.py` | 406 | Markdown 리포트·위험도 점수·NOS 통계표 |
| `src/dedup.py` | 316 | 중복 제거·당일 통합 정리 리포트 |
| `src/github_issue.py` | 140 | GitHub Issue/댓글 API, 이전 날짜 이슈 Close |
| `src/slack.py` · `src/utils.py` | 6 · 20 | Slack Webhook 요약 · 디버그 로그 |

<sub>근거: `wc -l src/*.py` (`src/__init__.py` 0줄), README §디렉터리 구조. 각 실행은 실제 GitHub 이슈/댓글과 Slack 메시지를 만듭니다.</sub>

## 위험도 점수 (Evaluation Matrix)

![AI 학습 위험도 점수: 저작권 직접 언급 +30, 무단 데이터 수집 명시 +25, 모델 학습 직접 언급 +20, 저작권 관련/쟁점 +10, 상업적 사용 +10, 집단소송 +5, 데이터 제공 계약/협력 -10; 4단계 구간 0–39 🟢, 40–59 🟡, 60–79 ⚠️, 80–100 🔥](figures/suit-tracker-score.svg)

| 항목 | 주요 키워드 | 점수 |
| --- | --- | --: |
| 저작권 직접 언급 | 820, 3820, `copyright` 등 | +30 |
| 무단 데이터 수집 명시 | scrape, crawl, ingest, harvest, mining, unauthorized 등 | +25 |
| 모델 학습 직접 언급 | train, training, model, llm, generative ai, diffusion 등 | +20 |
| 저작권 관련/쟁점 | infringement, dmca, fair use, derivative, exclusive 등 | +10 |
| 상업적 사용 | commercial, profit, monetiz, revenue, enterprise 등 | +10 |
| 집단소송 | class action, putative class, representative 등 | +5 |
| 데이터 제공 계약/협력 | contract, licensing, agreement, partnership, 계약 등 | -10 |

<sub>근거: README §위험도 평가 기준 (Evaluation Matrix). 점수는 최대 100으로 제한되며 키워드 휴리스틱입니다.</sub>

## 설정 · 실행 (참고용)

| 변수 | 구분 | 기본값 |
| --- | --- | --- |
| `GITHUB_OWNER` · `GITHUB_REPO` · `GITHUB_TOKEN` · `SLACK_WEBHOOK_URL` | 필수 (없으면 `ValueError`) | — |
| `COURTLISTENER_TOKEN` | 선택 권장 | — |
| `LOOKBACK_DAYS` | 선택 | `3` |
| `ISSUE_TITLE_BASE` | 선택 | `AI 소송 모니터링` |
| `ISSUE_LABEL` | 선택 | `ai-lawsuit-monitor` |
| `DEBUG` | 선택 | 미설정 (`1`이면 상세 로그) |

```bash
pip install -r requirements.txt
export GITHUB_OWNER=... GITHUB_REPO=... GITHUB_TOKEN=... SLACK_WEBHOOK_URL=...
python -m src.run
python -m unittest discover -s test -p test_dedup.py -v   # 네트워크 없음
python test/verify_debug_log.py
```

- 워크플로 `.github/workflows/lawsuit-monitor.yml.disabled.20260331`은 cron `0 */2 * * *`(UTC)과 `workflow_dispatch`를 정의하지만 파일 이름 때문에 실행되지 않습니다. `.yml`로 되돌리면 다시 동작합니다.
- `SHOW_DOCKET_CANDIDATES`, `COLLAPSE_LONG_CELLS`, `COLLAPSE_ARTICLE_URLS`는 워크플로·`.env.example`에 남아 있지만 `src/` 코드에서 읽지 않습니다(README 명시).
- 코드는 `.env`를 직접 읽지 않으므로 환경 변수로 export 해야 합니다.

## 그림 목록

| 그림 | 보여 주는 내용 | 근거 |
| --- | --- | --- |
| [저장소 현황](figures/suit-tracker-dashboard.svg) | 파일·모듈·의존성·테스트·callgraph 실측 + deprecated 안내 | `git ls-files`; `wc -l`; `callgraph.dot` |
| [파이프라인](figures/suit-tracker-pipeline.svg) | 쿼리 → 수집 → 소장 분석 → 렌더링 → 중복 제거 → 전달 | README; `src/*.py` |
| [위험도 점수](figures/suit-tracker-score.svg) | 가중치 7개와 4단계 구간 | README §위험도 평가 기준 |

기존 `callgraph/` 이미지와 `img/` 스크린샷은 루트·하위 폴더에 그대로 있습니다(수정하지 않음).

```bash
python3 docs/figures/make_figures.py
```

## 참고 (정확성 메모)

- 이 저장소는 **deprecated**이며, `README.md`도 마지막 소스 기준의 참고 설명이라고 밝힙니다.
- `callgraph/README.md`는 `callgraph.dot/png`가 정적 AST 분석 산출물이라 동적 import·리플렉션을 반영하지 못한다고 명시합니다. 노드·엣지 수는 `callgraph.dot`에서 직접 센 값입니다.
- `doc/SOURCE_TREE.md`는 이전 이름(`ai-law-suit-tracker-20260130-main`) 기준의 구조 설명을 담고 있어 현재 디렉터리와 이름이 다릅니다.
- 위험도 점수는 키워드 가중치 합산 방식으로, 법적 판단이 아닙니다.
