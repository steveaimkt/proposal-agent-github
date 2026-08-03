# 제안서 자동 생성 에이전트 (v9.0)

입찰 제안서(RFP) · 마케팅 제안서 · 캠페인 브레인스토밍 통합 에이전트.
**SPARK-6 프레임워크**, **S-E-P 설득 구조**, **8-Step 팀 기반 파이프라인**.

Claude Code 스킬 팀(13종)이 파이썬 렌더링 엔진 위에서 협업하여, RFP PDF 한 건에서
HTML→Figma 또는 PPTX 제안서까지 자동 생성합니다.

---

## 무엇이 달라졌나 (v9.0)

- **출력 형식 분기** — Step 0에서 HTML→Figma / PPTX 경로 선택
- **4개 병렬 리서치** — 시장환경 · 경쟁벤치마킹 · 타겟인사이트 · BP·KPI
- **7개 전문 QA** — layout / shape / diagram / typography / color / content / interaction
- **캠페인 브레인스토밍** — 3인 전문가 에이전트 크로스리뷰

---

## 제안서 유형

| 유형 | 입력 | 분석 대상 |
|------|------|---------|
| 입찰 제안서 | `제안요청서/테스트 XX/*.pdf` | RFP (제안요청서) |
| 마케팅 제안서 | PDF 또는 구두 브리핑 | 마케팅 플랜 |
| 캠페인 제안서 | `/brainstorm` → `campaign_brief.md` | 캠페인 브리프 |

---

## 8-Step 파이프라인

| Step | 담당 | 출력 | 확인 |
|------|------|------|------|
| 0 | PM | 출력 형식 선택 (HTML→Figma / PPTX) | 선택 |
| 1 | 분석팀 | `rfp_analysis.md` / `mkt_analysis.md` | 컨펌 |
| 2 | 리서치팀 | `research_brief.md` (4개 병렬 통합) | 컨펌 |
| 3 | 기획팀 | `proposal_script.md` | **★ 필수 승인** |
| 4 | 디자인팀 | `design_analysis.md` + `visualization_strategy.md` | 컨펌 |
| 5 | 제작팀 | `proposal_slides.json` + `preview.html` 또는 `.pptx` | 컨펌 |
| 6 | 검수팀 | QC 리포트 (7개 전문 QA × 2라운드) | 컨펌 |
| 7 | PM | 최종본 | 완료 |

캠페인 모드는 Step 1–2를 건너뛰고 Step 3부터 시작합니다.

---

## 에이전트 팀 (`.claude/skills/`)

| 팀 | 스킬 | 역할 |
|---|---|---|
| **PM** | `generate` | 오케스트레이터, 8-Step 총괄 |
| 분석 | `analyst` | RFP/마케팅 분석, Pain Point 추출 |
| 리서치 | `research` | 5대 영역 웹 리서치, 출처 필수 |
| **기획** | `script` | SPARK-6 콘텐츠 기획 ★핵심 |
| 기획보조 | `script-editor` | 3뷰(Overview/Strategy/Slide) 편집 |
| 디자인 | `design-analyzer` | 레퍼런스 팔레트·레이아웃 패턴 추출 |
| 디자인 | `visualizer` | 도식화 전략, Mermaid/차트 생성 |
| 제작 | `convert` | 스크립트 → `proposal_slides.json` |
| **제작** | `designer` | PPTX 직접 생성 (slide_kit) |
| 제작보조 | `visual-assets` | 이미지·차트·출처 인용 |
| 검수 | `qc` | 7개 전문 QA 검수 |
| 캠페인 | `brainstorm` | 3인 전문가 크로스리뷰 |
| 유틸 | `mapping-editor` | 스크립트↔코드 매핑 검증 |

---

## 커맨드

| 커맨드 | 동작 |
|--------|------|
| `/start 테스트 XX` | 유형 + 출력 형식 선택 → 8-Step 전체 |
| `/p 테스트 XX` | 입찰 모드 기본, 스마트 시작 |
| `/pf 테스트 XX` | HTML→Figma 모드 |
| `/brainstorm 테스트 XX` | 캠페인 브레인스토밍 |
| `/research 테스트 XX` | 4개 병렬 리서치 (Step 2) |
| `/convert 테스트 XX` | JSON + HTML (Step 5) |
| `/r 테스트 XX` | QC 검수 (Step 6) |
| `/e 테스트 XX` | 스크립트 편집 |
| `/run 테스트 XX` | PPTX 스크립트 실행 |
| `/open 테스트 XX` | 결과물 열기 |

**스마트 시작** — 기존 산출물을 감지해 해당 Step부터 재개합니다
(`proposal_script.md` 있으면 Step 4, `proposal_slides.json` 있으면 Step 5).

---

## 구조

```
.
├── CLAUDE.md                  # 에이전트 헌법 (v9.0)
├── .claude/
│   ├── skills/     (13종)      # 에이전트 팀 본체
│   ├── rules/      (7종)       # 공유 규칙 (자동 로드)
│   └── commands/   (10종)      # 슬래시 커맨드
├── src/
│   ├── parsers/               # pdf, docx
│   ├── agents/                # rfp_analyzer, content_generator
│   ├── generators/            # slide_kit(PPTX) · slide_kit_html(Figma)
│   │                          # chart, diagram, figma_exporter, html_enhancer
│   ├── orchestrators/         # pipeline, proposal, pptx
│   ├── converters/            # script_to_json
│   └── schemas/               # rfp_schema, proposal_schema
├── config/
│   ├── prompts/    (24종)      # Part/Phase별 프롬프트
│   └── design/                # 디자인 스타일 정의
├── templates/                 # slide_layouts.json (40종 레이아웃)
├── tools/                     # validate_script.py, visual_check.py
├── proposal-ppt-plugin/       # 플러그인 배포판
├── local-marketplace/         # 로컬 마켓플레이스
├── 제안요청서/                # 입력 (RFP PDF) — gitignore
├── output/                    # 산출물 — gitignore
└── 디자인 레퍼런스/           # 디자인 소스 — gitignore
```

**두 갈래 출력 경로**가 핵심입니다 — Step 5에서
`slide_kit_html.py`(HTML→Figma)와 `slide_kit.py`(PPTX)로 갈라집니다.

---

## 핵심 개념

- **SPARK-6** — 6-Part 구조: SPARK(점화) → PROBLEM→OPP → SOLUTION → EXECUTION → PROOF → RETURN
- **S-E-P** — Story(공감) → Evidence(신뢰, 출처 필수) → Promise(행동 유도)
- **Win Theme** — Pain Point에 대응하는 3대 수주 전략 메시지, 전 슬라이드 태깅
- **Action Title** — Topic Title 금지, 인사이트+데이터 기반 문장형 (15~35자)
- **40종 레이아웃** — 기본 14 + 확장 14 + 추가 10

프로젝트 유형(Marketing/PR · Event · IT/System · Public · Consulting)별로
Part 가중치가 자동 조정됩니다. 상세는 `.claude/rules/spark6-framework.md` 참조.

---

## 설치

```bash
git clone https://github.com/steveaimkt/proposal-agent-github.git
cd proposal-agent-github
pip install -r requirements.txt
cp .env.example .env   # API 키 입력
```

Claude Code에서 프로젝트 폴더를 열면 `.claude/skills`와 `.claude/commands`가
자동 인식됩니다.

---

## 사용

```bash
# 1. RFP PDF를 제안요청서/테스트 01/ 에 배치
# 2. Claude Code에서 실행
/start 테스트 01
```

각 Step 종료 시 체크리스트와 함께 컨펌을 요청하며, **Step 3(콘텐츠 기획)은
필수 승인** 단계입니다. 산출물은 `output/테스트 01/`에 생성됩니다.

---

## 규칙 문서

| 파일 | 내용 |
|------|------|
| `.claude/rules/spark6-framework.md` | SPARK-6 구조, 유형별 가중치 |
| `.claude/rules/components.md` | S-E-P, Win Theme, Action Title |
| `.claude/rules/design-style.md` | 컬러 팔레트, 타이포, 여백 |
| `.claude/rules/layouts.md` | 40종 레이아웃 JSON 스펙 |
| `.claude/rules/html-figma-mode.md` | HTML→Figma 파이프라인 |
| `.claude/rules/pptx-rules.md` | PPTX 모드 (slide_kit.py) |
| `.claude/rules/step-checklists.md` | 8-Step 체크리스트 (MUST/SHOULD/NICE) |

---

## 참고

이 저장소는 에이전트 프레임워크(스킬 · 규칙 · 렌더링 엔진)만 포함합니다.
실제 RFP 문서, 생성된 제안서, 디자인 레퍼런스, 회사 데이터는 포함되지 않습니다.
