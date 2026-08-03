---
description: RFP를 분석하여 입찰 제안서를 자동 생성합니다 (PPTX / HTML+Figma)
argument-hint: <테스트 폴더명> [--format pptx|figma] [--theme 테마명]
allowed-tools: [Read, Glob, Grep, Bash, Write, Edit, Agent]
---

# 입찰 제안서 생성

사용자가 이 커맨드를 다음 인자와 함께 호출했습니다: $ARGUMENTS

## 2가지 생성 모드

| 모드 | 플래그 | 파이프라인 | 결과물 |
|------|--------|-----------|--------|
| **PPTX** | `--format pptx` (기본) | `slide_kit.py` → PPTX | `.pptx` 파일 |
| **Figma** | `--format figma` | `slide_kit_html.py` → HTML → Gemini 디벨롭 → Figma | `.html` + Figma |

---

## STEP 1: 인자 파싱

- 첫 번째 인자: 테스트 폴더명 (예: "테스트 01", "테스트 02")
- `--format`: 출력 형식 (기본값: "pptx"). 사용 가능: pptx, figma
- `--theme`: 테마명 (기본값: "default"). 사용 가능: default, corporate, warm, nature, creative
- RFP 입력 경로: `제안요청서/{폴더명}/`
- 출력 경로: `output/{폴더명}/`

---

## STEP 2: RFP 분석

`제안요청서/{폴더명}/` 내 모든 PDF를 Read 도구로 읽고 분석합니다.

### 추출 항목
1. **프로젝트명**: 정식 사업명
2. **발주처**: 발주 기관/기업명
3. **과업 범위**: 주요 수행 범위 및 세부 과업
4. **평가 기준**: 기술/가격 배점, 평가 항목별 배점
5. **예산**: 총 사업비, 연도별 배분
6. **일정**: 착수일, 완료일, 주요 마일스톤
7. **특이사항**: 하도급 제한, 필수 자격, 보안 요건 등

### 프로젝트 유형 판별
| 유형 | 키워드 |
|------|--------|
| `marketing_pr` | 마케팅, 홍보, SNS, 소셜미디어, 브랜딩, 캠페인 |
| `event` | 행사, 축제, 페스티벌, 전시, 박람회 |
| `it_system` | 시스템, 개발, 플랫폼, 구축, 고도화, SW |
| `public` | 공공, 정책, 연구, 용역, 조사 |
| `consulting` | 컨설팅, 전략, 진단, 자문 |

### 평가 기준 정렬 분석

RFP 평가 기준 배점을 분석하여 제안서 분량/깊이를 집중 배분합니다.

| 배점 비중 | 제안서 대응 | 슬라이드 배정 |
|----------|-----------|------------|
| 25% 이상 | 최고 우선순위 — 전용 슬라이드 3장+ | Phase 내 최다 분량 |
| 15~24% | 높은 우선순위 — 전용 슬라이드 2장+ | 충분한 분량 |
| 15% 미만 | 기본 대응 — 1장으로 커버 | 기본 분량 |

→ 고배점 항목을 각 Phase에 매핑하여 STEP 3 콘텐츠 설계 시 반영합니다.

---

## STEP 3: 콘텐츠 기획 (Impact-8 Phase 구조)

### 3-1. Win Theme 3개 도출

제안서 전체에 반복될 핵심 수주 전략 메시지. 각 Phase에 걸쳐 일관되게 강조.

```python
WIN = {
    "data": "데이터 기반 타겟 마케팅으로 ROI 극대화",
    "community": "시민 참여형 브랜드 빌딩",
    "integration": "온-오프라인 통합 시너지 전략",
}
```

### 3-2. Phase별 콘텐츠 설계

| Phase | 이름 | 비중 | 장수 | 핵심 내용 |
|-------|------|------|------|----------|
| 0 | **HOOK** | 5% | 3-10p | 임팩트 오프닝, 핵심 비전, 표지+목차+티저 |
| 1 | **SUMMARY** | 5% | 3-5p | Executive Summary (의사결정자용 1p 요약), KPI 미리보기 |
| 2 | **INSIGHT** | 10% | 8-15p | 시장 환경, 경쟁 분석, 트렌드, 문제 정의, 숨겨진 니즈 |
| 3 | **CONCEPT** | 12% | 8-15p | 핵심 컨셉, 차별화 전략, Big Idea, Win Theme 연결 |
| 4 | **ACTION** | **40%** | 30-60p | 상세 실행 계획, 채널 전략, 콘텐츠 예시, 캠페인 기획 |
| 5 | **MANAGEMENT** | 10% | 6-12p | 조직도, 운영 프로세스, 품질관리, 리스크 관리, 리포팅 |
| 6 | **WHY US** | 12% | 8-15p | 수행 역량, 유사 실적, 레퍼런스, 차별화 포인트 |
| 7 | **INVESTMENT** | 6% | 4-8p | 예산 구조, 비용 산출, ROI, Next Step |

### 3-3. C-E-I 설득 프레임워크 (모든 슬라이드에 적용)

모든 콘텐츠 슬라이드는 **Claim → Evidence → Impact** 3단 설득 구조를 따릅니다.

```
Claim (주장)    → Action Title에 반영 (슬라이드를 안 읽어도 핵심 전달)
Evidence (근거) → 데이터, 실적, 사례로 뒷받침 (숫자/출처 1개 이상 필수)
Impact (영향)   → 발주처 관점의 가치/효과 (Pain Point 해결과 연결)
```

| 요소 | 나쁜 예 | 좋은 예 |
|------|--------|--------|
| Claim | "효과적으로 운영하겠습니다" | "릴스 중심 전략으로 도달률 3배 확보" |
| Evidence | "경험이 많습니다" | "Social Insider 2025: 릴스 도달률 피드 대비 1.8배" |
| Impact | "좋은 결과를 기대합니다" | "월 150만 도달 → 브랜드 인지도 +20%p" |

Phase별 C-E-I 비중: Phase 0은 Claim만, Phase 6은 Evidence 중심, Phase 7은 Impact 중심.

### 3-5. Action Title 작성 규칙

모든 슬라이드 제목은 **인사이트 기반 문장형** (Topic Title 금지):

| Before (Topic Title) | After (Action Title) |
|---------------------|---------------------|
| 타겟 분석 | MZ세대 2030이 핵심, 하루 SNS 55분 사용 |
| 채널 전략 | 인스타그램 중심, 릴스로 도달률 3배 확보 |
| 예산 계획 | 월 3,000만원으로 팔로워 50만 달성 |
| 조직 구성 | 전담팀 8인 + AI 자동화로 24시간 운영 |
| 성과 관리 | 주간 KPI 대시보드로 실시간 최적화 |

### 3-6. Win Theme Phase별 출현 규칙

| Phase | Win Theme 역할 | 출현 방식 |
|-------|--------------|----------|
| 0 (HOOK) | 암시 | 3가지 핵심 약속을 암시하는 메시지 |
| 1 (SUMMARY) | **정의** | Win Theme 3개 명확 정의 + Executive Summary |
| 2 (INSIGHT) | 문제 연결 | 각 인사이트가 Win Theme의 "왜 필요한가"와 연결 |
| 3 (CONCEPT) | 전략 연결 | Win Theme을 실현하는 전략 프레임워크 제시 |
| 4 (ACTION) | 실행 연결 | 각 실행 항목이 어떤 Win Theme을 구현하는지 명시 |
| 5 (MANAGEMENT) | 보장 | Win Theme 달성을 보장하는 관리 체계 |
| 6 (WHY US) | **증명** | Win Theme별 증거(실적/역량) 매핑 |
| 7 (INVESTMENT) | 효과 연결 | Win Theme별 ROI/기대효과 |

### 3-7. Phase 간 내러티브 연결 (Bridge)

각 Phase가 하나의 스토리로 연결되도록 브릿지 문장을 포함합니다:

| 전환 | 브릿지 패턴 |
|------|-----------|
| Phase 1→2 | "이 목표를 달성하기 위해 먼저 시장을 이해해야 합니다" |
| Phase 2→3 | "이러한 시장 기회를 잡기 위한 우리만의 전략은..." |
| Phase 3→4 | "이 전략을 구체적으로 실행하는 방법은..." |
| Phase 4→5 | "이 실행 계획의 안정적 운영을 보장하는..." |
| Phase 5→6 | "이 모든 것을 실현할 수 있는 이유는..." |
| Phase 6→7 | "검증된 역량으로 달성할 기대효과는..." |

→ 섹션 구분자의 `story` 필드에 브릿지 문장 반영.

### 3-8. KPI + 산출근거 설계

모든 KPI에 반드시 산출근거 포함:
```
목표: 팔로워 +30%
산출근거: 인플루언서 협업 +10% + 릴스 확대 +12% + 이벤트 +8%
데이터 출처: 유사 관광공사 평균 성장률 25% 참고
```

---

## STEP 4: 생성 스크립트 작성

format에 따라 다른 스크립트를 생성합니다.

---

### MODE 1: `--format pptx` (기본)

`output/{폴더명}/generate_제안서.py` 스크립트를 생성합니다.

#### PPTX 스크립트 기본 구조

```python
import sys; sys.path.insert(0, "<PROJECT_ROOT>")
from src.generators.slide_kit import *

prs = new_presentation()
WIN = {"data": "...", "story": "...", "ugc": "..."}

# ── Phase 0: HOOK ──
slide_cover(prs, "프로젝트명", "발주처명")
slide_toc(prs, "목차", [
    ("01", "HOOK", "임팩트 오프닝"),
    ("02", "INSIGHT", "시장 환경 분석"),
    # ...
], pg=2)

# ── Phase 1: SUMMARY ──
slide_section_divider(prs, "01", "EXECUTIVE SUMMARY", "부제", "스토리", "data", WIN)
s = new_slide(prs)
bg(s, C["white"])
TB(s, "MZ세대 2030이 핵심, 하루 SNS 55분 사용", pg=3)
v = VStack()
HIGHLIGHT(s, "핵심 메시지\\n인사이트 기반 요약", y=v.next(Inches(0.75)))
KPIS(s, [
    {"value": "+30%", "label": "팔로워 증가", "sub": "6개월 목표"},
    {"value": "5만", "label": "월 도달 수", "sub": "인스타 기준"},
    {"value": "3.5%", "label": "참여율", "sub": "업계 평균 2배"},
], y=v.next(Inches(1.8)), h=Inches(1.8))

# ... Phase 2~7 콘텐츠 ...

# ── 마지막 ──
slide_closing(prs, "감사합니다", project_title="프로젝트명")
save_pptx(prs, "output/{폴더명}/제안서.pptx")
```

#### PPTX API 시그니처 (핵심)

**슬라이드 생성:**
```python
prs = new_presentation()
s = new_slide(prs)                                    # 빈 슬라이드
bg(s, C["white"])                                     # 배경색
gradient_bg(s, C["primary"], C["dark"], angle=270.0)  # 그라디언트
```

**슬라이드 함수 (prs를 직접 받음):**
```python
slide_cover(prs, project_name, client_name, year='2026', tagline='', company_name='[수행사명]')
slide_section_divider(prs, num, title, subtitle='', story='', win_theme_key=None, win_themes=None)
slide_toc(prs, title, items, pg=None)
slide_exec_summary(prs, title, one_liner, win_themes_dict, kpis, why_us_points)
slide_next_step(prs, headline, steps, contact='')
slide_closing(prs, message='감사합니다', tagline='', project_title='', contact='')
```

**콘텐츠 함수 (s=슬라이드 객체를 첫 인자로 받음):**
```python
TB(s, text, pg=None, src=None)                        # 타이틀바
MT(s, l, t, w, h, lines, sz=13, bul=False)            # 멀티라인 텍스트
T(s, l, t, w, h, text, sz=13, c=None, b=False, fn=None)  # 단일 텍스트
COLS(s, items, y=None, h=None, shadow=True)            # 컬럼
HIGHLIGHT(s, text, sub='', y=None, grad=False)         # 핵심 메시지
FLOW(s, items, y=None, h=None)                         # 프로세스
KPIS(s, items, y=None, h=None, shadow=True)            # KPI 카드
TABLE(s, headers, rows, y=None, col_widths=None)       # 테이블
COMPARE(s, left_title, left_items, right_title, right_items, y=None)  # 좌우 비교
PYRAMID(s, levels, y=None)                             # 피라미드
MATRIX(s, quadrants, x_label='', y_label='')           # 매트릭스
TIMELINE(s, items, y=None, h=None)                     # 타임라인
ORG(s, pm, directors, teams=None, y=None)              # 조직도
GANTT_CHART(s, categories, months, data, y=None)       # 간트차트
GRID(s, items, cols=3, y=None, h=None, shadow=True)    # 그리드
STAT_ROW(s, items, y=None, h=None, shadow=True)        # 통계 행
ICON_CARDS(s, items, y=None, h=None)                   # 아이콘 카드
QUOTE(s, text, author='', y=None, style='modern')      # 인용문
NUMBERED_LIST(s, x, y, w, items, sz=13, gap=0.55)      # 번호 리스트
```

**차트 (s + 좌표 직접 지정):**
```python
BAR_CHART(s, x, y, w, h, categories, series_data, chart_type='column')  # 'bar'=가로
PIE_CHART(s, x, y, w, h, categories, values, donut=False)
LINE_CHART(s, x, y, w, h, categories, series_data, smooth=False)
```

**도형/카드:**
```python
R(s, l, t, w, h, f=None, lc=None, lw=1)               # 사각형
BOX(s, l, t, w, h, f, text='', sz=13)                  # 텍스트 박스
CARD(s, x, y, w, h, title, body='', shadow=True)       # 그림자 카드
METRIC_CARD(s, x, y, w, h, value, label, sub='', shadow=True)  # 메트릭 카드
IMG_PH(s, x, y, w, h, label='이미지 영역')              # 이미지 플레이스홀더
OVERLAY(s, l, t, w, h, color, alpha=50000)             # 오버레이
```

**자동 배치:**
```python
v = VStack(y_start=None, gap=0.2)  # 기본: y=1.1" 시작
y = v.next(h)     # 현재 y 반환 후 _y += h + gap
y = v.peek()      # 이동 없이 현재 y 반환
v.skip(amount)    # _y += amount (gap 없이)
```

#### PPTX 겹침/공백 방지 규칙

| 규칙 | 값 |
|------|-----|
| HIGHLIGHT → 다음 요소 간격 | 0.75" |
| COLS → 다음 요소 간격 | 0.30" |
| METRIC_CARD → 다음 요소 간격 | 0.15" |
| MT → 다음 요소 간격 | 0.20" |
| MT 높이: 3줄 | 1.1" |
| MT 높이: 4줄 | 1.4" |
| MT 높이: 5줄 | 1.7" |
| MT 높이: 6줄 | 2.0" |
| MT 높이: 8줄 | 2.8" |
| 44pt 제목 최대 너비 | 18자 (초과 시 2줄 분리) |
| 하단 공백 > 0.5" | IMG_PH 또는 HIGHLIGHT로 채우기 |

---

### MODE 2: `--format figma`

`output/{폴더명}/generate_제안서_html.py` 스크립트를 생성합니다.

#### HTML 스크립트 기본 구조

```python
import sys; sys.path.insert(0, "<PROJECT_ROOT>")
from src.generators.slide_kit_html import *

slides = []
WIN = {"data": "...", "story": "...", "ugc": "..."}

# ── Phase 0: HOOK ──
slides.append(slide_cover("프로젝트명", "발주처명"))
slides.append(slide_toc("목차", [
    ("01", "HOOK", "임팩트 오프닝"),
    ("02", "INSIGHT", "시장 환경 분석"),
    # ...
]))

# ── Phase 1: SUMMARY ──
slides.append(slide_section_divider("01", "EXECUTIVE SUMMARY", "부제", "스토리", "data", WIN))

parts = []
parts.append(TB("MZ세대 2030이 핵심, 하루 SNS 55분 사용"))
parts.append(HIGHLIGHT("핵심 메시지\n인사이트 기반 요약", y=Z["ct_y"]))
parts.append(KPIS([
    {"value": "+30%", "label": "팔로워 증가", "sub": "6개월 목표"},
    {"value": "5만", "label": "월 도달 수", "sub": "인스타 기준"},
    {"value": "3.5%", "label": "참여율", "sub": "업계 평균 2배"},
], y=Z["ct_y"] + 180, h=260))
slides.append(new_slide("".join(parts), bg(C["white"])))

# ... Phase 2~7 콘텐츠 ...

# ── 마지막 ──
slides.append(slide_closing("감사합니다", client="발주처명"))

# 렌더링 & 저장
html = render_presentation(slides, title="프로젝트명")
save_html(html, "output/{폴더명}/proposal.html")
print(f"[OK] HTML 저장 완료")

# ── 후처리: Gemini 디벨롭 + Figma 변환 ──
from src.orchestrators.pipeline import PostProcessor
import asyncio

post = PostProcessor()
result = asyncio.run(post.run(
    html_path="output/{폴더명}/proposal.html",
    format="figma",
    design_note="미니멀 블루톤",  # 선택사항
))
print(result.summary())
```

#### HTML API 시그니처 (핵심)

**PPTX와의 핵심 차이:**
- 슬라이드 함수: `prs` 인자 없음 → HTML 문자열 반환
- 콘텐츠 함수: `s` 인자 없음 → HTML 문자열 반환
- 좌표: Inches → px (변환: `px = inches * 144`)
- 색상: RGBColor → HEX 문자열 (`C["primary"]` = `"#002C5F"`)
- VStack: `.next(h)` 에서 h는 px 단위

**슬라이드 조립 패턴:**
```python
# 1. 완성형 슬라이드 (함수가 전체 슬라이드 반환)
slides.append(slide_cover("프로젝트명", "발주처"))
slides.append(slide_section_divider("01", "HOOK", "부제"))

# 2. 조립형 슬라이드 (parts를 모아서 new_slide로 감싸기)
parts = []
parts.append(TB("슬라이드 제목"))
parts.append(COLS([...], y=Z["ct_y"], h=400))
slides.append(new_slide("".join(parts), bg(C["white"])))
```

**슬라이드 함수 (HTML 문자열 반환):**
```python
slide_cover(project_name, client_name, year='2026', subtitle='')
slide_section_divider(num, title, subtitle='', story='', theme_key='', win_themes=None)
slide_toc(title, items, pg=None)
slide_exec_summary(title, one_liner, win_themes_dict, kpis, why_us_points)
slide_next_step(headline, steps, contact='')
slide_closing(message='감사합니다', tagline='', client='', contact='')
```

**콘텐츠 함수 (HTML 문자열 반환, y/h는 px 단위):**
```python
TB(title, pg=None, src=None)                           # 타이틀바
MT(x, y, w, h, lines, sz=17, bul=False)                # 멀티라인
T(x, y, w, h, text, sz=17, c=None, b=False, fn=None)   # 단일 텍스트
COLS(items, y=None, h=None, shadow=True)                # 컬럼
HIGHLIGHT(text, sub='', y=None, grad=False)             # 핵심 메시지
FLOW(items, y=None, h=None)                             # 프로세스
KPIS(items, y=None, h=None, shadow=True)                # KPI 카드
TABLE(headers, rows, y=None, col_widths=None)           # 테이블
COMPARE(left_title, left_items, right_title, right_items, y=None)
PYRAMID(levels, y=None)
MATRIX(quadrants, x_label='', y_label='')
TIMELINE(items, y=None, h=None)
ORG(pm, directors, teams=None, y=None)
GANTT_CHART(categories, months, data, y=None)
GRID(items, cols=3, y=None, h=None, shadow=True)
STAT_ROW(items, y=None, h=None, shadow=True)
ICON_CARDS(items, y=None, h=None)
QUOTE(text, author='', y=None, style_type='modern')
NUMBERED_LIST(x, y, w, items, sz=17, gap=80)
```

**차트 (좌표 px 단위):**
```python
BAR_CHART(x, y, w, h, categories, series_data, chart_type='column')
PIE_CHART(x, y, w, h, categories, values, donut=False)
LINE_CHART(x, y, w, h, categories, series_data, smooth=False)
```

**도형/카드 (좌표 px 단위):**
```python
R(x, y, w, h, f=None, lc=None, lw=1, radius=0)
BOX(x, y, w, h, f, text='', sz=17, radius=0)
CARD(x, y, w, h, title, body='', shadow=True, rounded=True)
METRIC_CARD(x, y, w, h, value, label, sub='', shadow=True)
IMG_PH(x, y, w, h, label='이미지 영역')
OVERLAY(x, y, w, h, color, alpha=0.3)
```

**VStack (px 단위):**
```python
v = VStack(start_y=None)  # 기본: y=Z["ct_y"] (=158px)
y = v.next(h)      # 현재 y 반환 후 _y += h + GAP(=29px)
y = v.peek()       # 이동 없이 현재 y 반환
v.skip(amount)     # _y += amount
```

**상수 (px 단위):**
```python
SW = 1920        # 슬라이드 너비
SH = 1080        # 슬라이드 높이
ML = 115         # 좌측 마진 (0.8" × 144)
MR = 115         # 우측 마진
CW = 1690        # 콘텐츠 너비 (SW - ML - MR)
Z["ct_y"] = 158  # 콘텐츠 상단 (1.1" × 144)
Z["ct_b"] = 936  # 콘텐츠 하단 (6.5" × 144)
GAP = 29         # VStack 기본 간격 (0.2" × 144)
CGAP = 22        # 컬럼 간 간격 (0.15" × 144)
```

**렌더링 & 저장:**
```python
new_slide(parts, bg_color=None)                # 슬라이드 조립
bg(color)                                       # 배경색 CSS
gradient_bg(c1, c2, angle=180)                  # 그라디언트 CSS
html = render_presentation(slides, title='제안서')  # 전체 HTML
save_html(html_content, output_path)             # 파일 저장
```

#### PPTX → HTML 좌표 변환표

| PPTX (Inches) | HTML (px) | 설명 |
|---------------|-----------|------|
| `Inches(0.8)` | `115` | 좌측 마진 ML |
| `Inches(1.1)` | `158` | 콘텐츠 시작 Y (= Z["ct_y"]) |
| `Inches(6.5)` | `936` | 콘텐츠 끝 Y (= Z["ct_b"]) |
| `Inches(0.2)` | `29` | VStack 기본 간격 GAP |
| `Inches(1.0)` | `144` | 기본 단위 |
| `CW_IN (~11.73")` | `CW (1690)` | 콘텐츠 너비 |

---

## STEP 5: 실행 및 검증

### PPTX 모드 실행
```bash
cd "<PROJECT_ROOT>"
python3 "output/{폴더명}/generate_제안서.py"
```
- 오류 발생 시 스크립트 수정 후 재실행
- 성공 시: `open "output/{폴더명}/제안서.pptx"`

### Figma 모드 실행
```bash
cd "<PROJECT_ROOT>"
python3 "output/{폴더명}/generate_제안서_html.py"
```
- 스크립트가 HTML 생성 + PostProcessor 후처리까지 자동 실행
- 성공 시:
  - `open "output/{폴더명}/proposal.html"` (원본 HTML)
  - `open "output/{폴더명}/proposal_enhanced.html"` (Gemini 디벨롭)
  - Figma JSON: `output/{폴더명}/proposal_enhanced_figma.json`

### 오류 대응
1. **Import 에러**: sys.path 경로 확인
2. **함수 인자 에러**: PPTX는 `s`/`prs` 첫 인자 필수, HTML은 불필요
3. **좌표 에러 (HTML)**: Inches 대신 px 사용 확인
4. **Gemini 실패**: GEMINI_API_KEY 확인, 원본 HTML은 보존됨
5. **Figma 전송 실패**: Figma 플러그인 활성화 확인, JSON 파일은 보존됨

---

## Phase별 권장 슬라이드 구성

### Phase 0: HOOK (3~10장)
| 슬라이드 | 함수 |
|---------|------|
| 표지 | `slide_cover()` |
| 목차 | `slide_toc()` |
| 티저 (다크 배경, 핵심 메시지) | `HIGHLIGHT()` + 다크 배경 |
| Win Theme 소개 | `COLS()` 3개 |

### Phase 1: SUMMARY (3~5장)
| 슬라이드 | 함수 |
|---------|------|
| 섹션 구분자 | `slide_section_divider()` |
| Executive Summary | `slide_exec_summary()` 또는 `HIGHLIGHT()` + `KPIS()` |
| 핵심 KPI 미리보기 | `STAT_ROW()` 또는 `METRIC_CARD()` |

### Phase 2: INSIGHT (8~15장)
| 슬라이드 | 함수 |
|---------|------|
| 섹션 구분자 | `slide_section_divider()` |
| 시장 환경 | `COLS()` 2~3컬럼 + `METRIC_CARD()` |
| 트렌드 분석 | `BAR_CHART()` 또는 `LINE_CHART()` |
| 경쟁 분석 | `TABLE()` 또는 `COMPARE()` |
| 타겟 분석 | `COLS()` + `HIGHLIGHT()` |
| 문제 정의 | `HIGHLIGHT()` (핵심 인사이트) |
| 기회 요인 | `ICON_CARDS()` 또는 `GRID()` |

### Phase 3: CONCEPT & STRATEGY (8~15장)
| 슬라이드 | 함수 |
|---------|------|
| 섹션 구분자 | `slide_section_divider()` |
| **Concept Reveal** | 다크 배경 + 60pt 대형 키워드 + `FLOW()` 4단계 |
| **Strategy Synergy Map** | `PYRAMID()` + Win Theme 3개 연결 |
| **Big Idea Reveal** | 36pt 중앙 컨셉 + `COLS()` 3-Step |
| 차별화 포인트 | `COMPARE()` 또는 `ICON_CARDS()` |
| 전략 프레임워크 | `PYRAMID()` 또는 `MATRIX()` |

### Phase 4: ACTION PLAN (30~60장, 전체의 40%)
| 슬라이드 | 함수 |
|---------|------|
| 섹션 구분자 | `slide_section_divider()` |
| 실행 로드맵 | `TIMELINE()` 또는 `GANTT_CHART()` |
| 채널별 전략 | `COLS()` + `FLOW()` |
| 콘텐츠 예시 | `GRID()` + `IMG_PH()` |
| 캠페인 기획 | `FLOW()` + `COLS()` + `HIGHLIGHT()` |
| 시즌 전략 | `TABLE()` + `TIMELINE()` |
| KPI 설정 | `KPIS()` + `BAR_CHART()` |
| 인플루언서 전략 | `GRID()` + `TABLE()` |
| 이벤트 기획 | `FLOW()` + `COLS()` + `IMG_PH()` |

### Phase 5: MANAGEMENT (6~12장)
| 슬라이드 | 함수 |
|---------|------|
| 섹션 구분자 | `slide_section_divider()` |
| 조직도 | `ORG()` |
| 운영 프로세스 | `FLOW()` + `COLS()` |
| 품질관리 | `COLS()` + `HIGHLIGHT()` |
| 리스크 관리 | `TABLE()` 또는 `GRID()` |
| 리포팅 체계 | `TIMELINE()` + `COLS()` |

### Phase 6: WHY US (8~15장)
| 슬라이드 | 함수 |
|---------|------|
| 섹션 구분자 | `slide_section_divider()` |
| 회사 소개 | `COLS()` + `STAT_ROW()` |
| 유사 실적 | `GRID()` + `IMG_PH()` |
| 성과 데이터 | `BAR_CHART()` + `METRIC_CARD()` |
| 차별화 포인트 | `ICON_CARDS()` 또는 `COMPARE()` |
| 수상/인증 | `GRID()` |

### Phase 7: INVESTMENT & ROI (4~8장)
| 슬라이드 | 함수 |
|---------|------|
| 섹션 구분자 | `slide_section_divider()` |
| 예산 구조 | `TABLE()` + `PIE_CHART()` |
| ROI 분석 | `BAR_CHART()` + `METRIC_CARD()` |
| Next Step | `slide_next_step()` |
| 클로징 | `slide_closing()` |

---

## 공통 금지 사항

- ❌ RGBColor/HEX 하드코딩 → `C["primary"]` 등 상수 사용
- ❌ 폰트명 직접 입력 → `FONT` 상수 사용
- ❌ 맑은 고딕 등 다른 폰트 → Pretendard만
- ❌ 헬퍼 함수를 스크립트 내에 재정의
- ❌ Topic Title → Action Title (인사이트 기반 문장형)
- ❌ OOO/XXX 플레이스홀더 → `[대괄호]` 형식
- ❌ PPTX 모드에서 Inches 없이 숫자만 사용
- ❌ HTML 모드에서 Inches() 사용 (px 단위 사용)

## 레이아웃 → 함수 매핑 (PPTX/HTML 공통)

| 콘텐츠 유형 | 함수 |
|------------|------|
| 시장 환경/배경 | `COLS()` |
| 핵심 인사이트 | `HIGHLIGHT()` |
| 전략 프레임워크 | `PYRAMID()` |
| 항목 비교 | `COMPARE()` |
| 실행 프로세스 | `FLOW()` |
| KPI/성과 목표 | `KPIS()` |
| 월별 일정 | `GANTT_CHART()` |
| 조직도 | `ORG()` |
| 수행 실적 | `GRID()` |
| 데이터 비교 | `TABLE()` |
| 통계/수치 강조 | `STAT_ROW()` |
| 타임라인 | `TIMELINE()` |
| 차별화 포인트 | `ICON_CARDS()` |
| 우선순위 매트릭스 | `MATRIX()` |
| 인용문 | `QUOTE()` |
| 예산/비율 | `PIE_CHART()` / `BAR_CHART()` |
| 추세/성장 | `LINE_CHART()` |
| 구조화 항목 | `NUMBERED_LIST()` |
| 고급 카드 | `CARD()` |
