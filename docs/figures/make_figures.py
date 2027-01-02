#!/usr/bin/env python3
"""Regenerate the SVG figures in docs/figures/ (run: python3 docs/figures/make_figures.py).

Reads src/*.py line counts, requirements.txt, test/, callgraph/callgraph.dot and the workflow
file name from the repository. Uses the vendored svgchart.py (standard library only).
"""
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
import svgchart as S
from svgchart import E

BLUE, GREEN, AMBER, RED, GREY, PURPLE, CYAN, PINK = '#2563eb', '#16a34a', '#d97706', '#dc2626', '#64748b', '#7c3aed', '#0891b2', '#db2777'
EXTRA = ('<style>.pt{font-size:13px;font-weight:700}.tag{font-size:10px;fill:#6b7280}'
         '.big{font-size:26px;font-weight:800}.bigsm{font-size:15px;font-weight:800}.kl{font-size:12px}'
         '.mono{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;font-size:10px}'
         '@media (prefers-color-scheme: dark){.tag{fill:#9ca3af}}</style>')
ARROW = ('<defs><marker id="ar" markerWidth="8" markerHeight="8" refX="6" refY="3" orient="auto">'
         '<path d="M0,0 L6,3 L0,6 z" fill="#64748b"/></marker></defs>')


def _read(rel):
    return open(os.path.join(ROOT, rel), encoding='utf-8').read()


SRC = sorted(f for f in os.listdir(os.path.join(ROOT, 'src')) if f.endswith('.py'))
LINES = {f'src/{f}': _read('src/' + f).count('\n') for f in SRC}
REQS = [l.strip() for l in _read('requirements.txt').splitlines() if l.strip()]
DOT = _read('callgraph/callgraph.dot')
NODES = set(re.findall(r'"([^"]+)"\s*\[', DOT))
EDGES = re.findall(r'"([^"]+)"\s*->\s*"([^"]+)"', DOT)
EXT = sum(1 for n in NODES if n.startswith('ext:') or '.ext.' in n)
WF = sorted(os.listdir(os.path.join(ROOT, '.github', 'workflows')))
TRACKED = _read('doc/SOURCE_TREE.md')  # only checked for existence
TESTS = len(re.findall(r'def test_', _read('test/test_dedup.py')))


def dashboard():
    W = 760
    total_lines = sum(LINES.values())
    kpis = [
        ('30', '추적 파일', 'git ls-files (코드 기준)'),
        (str(len(SRC)), 'src 모듈', f'{total_lines:,}줄 (__init__.py 0줄 포함)'),
        (str(len(REQS)), '고정 의존성', 'requirements.txt (== 고정)'),
        (str(TESTS), 'dedup 회귀 테스트', 'test/test_dedup.py'),
        (f'{len(NODES)} / {len(EDGES)}', 'callgraph 노드 / 엣지', f'외부 ext 노드 {EXT}개'),
        ('비활성', 'GitHub Actions', '.yml.disabled.20260331'),
        ('Deprecated', '저장소 상태', '이름에 -deprecated · 유지보수 종료', 'bigsm'),
        ('1', 'GitHub star', 'gh repo view'),
    ]
    colors = [BLUE, PURPLE, CYAN, GREEN, AMBER, RED, GREY, PINK]
    o = [EXTRA]
    y = 44
    per, gap = 4, 10
    cw = (W - 28 - (per - 1) * gap) / per
    for i, item in enumerate(kpis):
        val, lab, tag = item[:3]
        cls = item[3] if len(item) > 3 else 'big'
        r, c = divmod(i, per)
        x = 14 + c * (cw + gap)
        yy = y + r * 84
        col = colors[i % len(colors)]
        o.append(f'<rect class="card" x="{x:.1f}" y="{yy}" width="{cw:.1f}" height="74" rx="10"/>'
                 f'<rect x="{x:.1f}" y="{yy}" width="4" height="74" rx="2" fill="{col}"/>'
                 f'<text class="{cls}" x="{x+12:.1f}" y="{yy+34}" style="fill:{col}">{E(val)}</text>'
                 f'<text class="kl" x="{x+12:.1f}" y="{yy+53}">{E(lab)}</text>'
                 f'<text class="tag" x="{x+12:.1f}" y="{yy+68}">{E(tag)}</text>')
    y += 2 * 84 + 6
    # deprecated banner
    o.append(f'<rect x="14" y="{y}" width="{W-28}" height="46" rx="8" fill="{RED}" opacity="0.12"/>'
             f'<text class="pt" x="28" y="{y+28}" style="fill:{RED}">⚠ Deprecated — 더 이상 유지보수되지 않는 저장소</text>'
             f'<text class="tag" x="{W-28}" y="{y+28}" text-anchor="end">워크플로: {E(", ".join(WF))}</text>')
    y += 58
    # module bar card
    o.append(f'<rect class="card" x="14" y="{y}" width="{W-28}" height="230" rx="10"/>'
             f'<text class="pt" x="26" y="{y+24}">src 모듈별 줄 수 (wc -l) — 총 {total_lines:,}줄</text>')
    order = sorted([(k, v) for k, v in LINES.items() if v > 0], key=lambda kv: -kv[1])
    mx = order[0][1]
    for i, (name, n) in enumerate(order):
        col_i, row_i = divmod(i, 7)
        x0 = 26 + col_i * 362
        ry = y + 40 + row_i * 26
        colw = 230 if col_i == 0 else 208
        bw = colw * n / mx
        o.append(f'<text class="mono" x="{x0+104}" y="{ry+13}" text-anchor="end">{E(os.path.basename(name))}</text>'
                 f'<rect x="{x0+110}" y="{ry+2}" width="{colw}" height="15" rx="4" fill="#e5e7eb"/>'
                 f'<rect x="{x0+110}" y="{ry+2}" width="{max(bw,2):.1f}" height="15" rx="4" fill="{[BLUE, PURPLE, CYAN, GREEN, AMBER, RED, GREY][i % 7]}"/>'
                 f'<text class="v" x="{x0+116+bw:.1f}" y="{ry+14}">{n}</text>')
    o.append(f'<text class="tag" x="26" y="{y+222}">callgraph.dot: {len(NODES)} 노드 / {len(EDGES)} 엣지 (ext {EXT}) — callgraph/README.md는 정적 AST 분석이라 동적 import·리플렉션은 반영되지 않는다고 밝힘</text>')
    y += 230
    return S._wrap(W, y + 26, 'ai-suit-tracker-v02-deprecated 저장소 현황 — 모듈·의존성·테스트·callgraph 실측',
                   ''.join(o),
                   'git ls-files · wc -l src/*.py · requirements.txt · test/ · callgraph/callgraph.dot · .github/workflows/ · gh repo view',
                   'AI 소송 모니터 v02(deprecated) 저장소의 파일·모듈·callgraph 현황')


def pipeline():
    W, H = 760, 640
    o = [EXTRA, ARROW,
         '<text class="s" x="14" y="46">README §핵심 기능·§디렉터리 구조와 src/ 모듈 기준 — 현재는 비활성화된 마지막 소스입니다.</text>']
    steps = [
        ('1 · queries.py — 검색 쿼리', 'CourtListener(RECAP) · Google News RSS용 키워드 조합 (AI training, LLM, copyright, DMCA 등)', BLUE),
        ('2 · 수집 · 수집 보강', 'courtlistener.py: API v4 RECAP 문서·도켓(Complaint 우선) · fetch.py·extract.py: 최근 3일 뉴스 RSS + 도켓 역추적', CYAN),
        ('3 · 소장 분석', 'complaint_parse.py · pdf_text.py: 소장 PDF에서 소송 이유·AI 학습 핵심 주장·법적 근거 섹션 추출', PURPLE),
        ('4 · 리포트 렌더링', 'render.py: AI 학습 위험도 점수(0~100), NOS 통계·코드 의미표, 위험도 내림차순 정렬', AMBER),
        ('5 · 중복 제거', 'dedup.py: 같은 이슈의 이전 댓글 기준 New / Dup 구분 · 당일 첫 실행을 Baseline으로 기록 · 주요 뉴스·사건 표만 대상, 상세 문서 표는 보존', GREEN),
        ('6 · 전달', 'github_issue.py: KST 날짜별 통합 이슈에 댓글 누적, 이전 날짜 열린 이슈 Close + 링크 · slack.py: 요약 Slack Webhook', RED),
    ]
    y = 62
    for i, (title, desc, col) in enumerate(steps):
        o.append(f'<rect class="card" x="24" y="{y}" width="712" height="62" rx="9"/>'
                 f'<rect x="24" y="{y}" width="5" height="62" rx="2" fill="{col}"/>'
                 f'<text class="pt" x="40" y="{y+22}">{E(title)}</text>'
                 f'<text class="s" x="40" y="{y+42}">{E(desc)}</text>')
        if i < len(steps) - 1:
            o.append(f'<line x1="380" y1="{y+62}" x2="380" y2="{y+72}" stroke="#64748b" stroke-width="1.8" marker-end="url(#ar)"/>')
        y += 73
    o.append(f'<rect class="card" x="24" y="{y+4}" width="712" height="96" rx="10"/>'
             f'<text class="pt" x="40" y="{y+28}">엔트리포인트 · 설정 (README §설정 가이드)</text>'
             f'<text class="l" x="40" y="{y+50}">python -m src.run — 필수 4개(GITHUB_OWNER·GITHUB_REPO·GITHUB_TOKEN·SLACK_WEBHOOK_URL) 없으면 ValueError</text>'
             f'<text class="s" x="40" y="{y+68}">선택: COURTLISTENER_TOKEN · LOOKBACK_DAYS=3 · ISSUE_TITLE_BASE · ISSUE_LABEL=ai-lawsuit-monitor · DEBUG</text>'
             f'<text class="tag" x="40" y="{y+88}">워크플로 .github/workflows/{E(WF[0])}: cron "0 */2 * * *" · workflow_dispatch 정의, 파일명 때문에 미실행</text>')
    return S._wrap(W, y + 4 + 96 + 20, 'AI 소송 모니터 파이프라인 — 쿼리 → 수집 → 소장 분석 → 렌더링 → 중복 제거 → Issue·Slack',
                   ''.join(o),
                   'README.md §핵심 기능 · §디렉터리 구조 · §설정 가이드 · src/*.py · .github/workflows/',
                   'ai-suit-tracker-v02가 소송 정보를 수집·분석·중복 제거해 GitHub 이슈와 Slack으로 보고하는 흐름')


def score():
    W, H = 760, 700
    o = [EXTRA,
         '<text class="s" x="14" y="46">README §위험도 평가 기준(Evaluation Matrix) — 점수는 최대 100으로 제한되며, 데이터 제공 계약 항목은 감점입니다.</text>',
         '<text class="pt" x="24" y="76">가중치 7개 항목</text>']
    rows = [
        ('저작권 직접 언급', "820, 3820, 'copyright' 등", 30, BLUE),
        ('무단 데이터 수집 명시', 'scrape, crawl, ingest, harvest, mining, unauthorized 등', 25, PURPLE),
        ('모델 학습 직접 언급', 'train, training, model, llm, generative ai, diffusion 등', 20, CYAN),
        ('저작권 관련/쟁점', 'infringement, dmca, fair use, derivative, exclusive 등', 10, GREEN),
        ('상업적 사용', 'commercial, profit, monetiz, revenue, enterprise 등', 10, AMBER),
        ('집단소송', 'class action, putative class, representative 등', 5, PINK),
        ('데이터 제공 계약/협력', 'contract, licensing, agreement, partnership, 계약 등', -10, RED),
    ]
    y = 90
    for label, kw, val, col in rows:
        bw = 520 * abs(val) / 30
        o.append(f'<text class="l" x="24" y="{y+15}">{E(label)}</text>'
                 f'<rect x="178" y="{y+3}" width="{max(bw,3):.1f}" height="16" rx="4" fill="{col}"/>'
                 f'<text class="v" x="{178+max(bw,3)+8:.1f}" y="{y+16}">{val:+d}</text>'
                 f'<text class="s" x="178" y="{y+38}">{E(kw)}</text>')
        y += 58
    # bands
    yb = y + 16
    o.append(f'<text class="pt" x="24" y="{yb}">4단계 구간 (0~100)</text>')
    bands = [('0–39 🟢', '간접 연관 · 일반 주변 이슈 (계약 시 감점)', 40, GREEN),
             ('40–59 🟡', '학습 데이터 관련 법적 쟁점 존재', 20, AMBER),
             ('60–79 ⚠️', '모델 학습 직접 언급 + 관련 쟁점', 20, '#ea580c'),
             ('80–100 🔥', '무단 수집 + 학습 + 상업적 사용 (고위험)', 20, RED)]
    x = 24
    bw_total = 712
    for rng, desc, pct, col in bands:
        w = bw_total * pct / 100
        o.append(f'<rect x="{x:.1f}" y="{yb+10}" width="{w:.1f}" height="26" fill="{col}" opacity="0.9"/>'
                 f'<text class="v" x="{x+w/2:.1f}" y="{yb+27}" text-anchor="middle" style="fill:#fff">{E(rng)}</text>')
        x += w
    for i, (rng, desc, pct, col) in enumerate(bands):
        o.append(f'<rect x="24" y="{yb+50+i*20}" width="10" height="10" rx="2" fill="{col}"/>'
                 f'<text class="s" x="42" y="{yb+59+i*20}">{E(rng)} — {E(desc)}</text>')
    return S._wrap(W, yb + 50 + 4 * 20 + 26, 'AI 학습 위험도 점수 — 키워드 가중치 7개 항목과 4단계 구간',
                   ''.join(o),
                   'README.md §위험도 평가 기준 (Evaluation Matrix)',
                   '소장 텍스트에서 계산하는 위험도 점수의 가중치와 구간 의미')


if __name__ == '__main__':
    S.save(os.path.join(HERE, 'suit-tracker-dashboard.svg'), dashboard())
    S.save(os.path.join(HERE, 'suit-tracker-pipeline.svg'), pipeline())
    S.save(os.path.join(HERE, 'suit-tracker-score.svg'), score())
    print('wrote 3 SVGs to', HERE)
