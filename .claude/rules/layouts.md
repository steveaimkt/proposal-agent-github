---
paths:
  - "output/**/*.json"
  - "src/converters/script_to_json.py"
  - "src/generators/html_slide_renderer.py"
---

# 40종 레이아웃 레지스트리 (v4.0)

## 기본 레이아웃 (14종)

| layout 값 | 용도 | JSON content 구조 |
|-----------|------|-------------------|
| cover | 표지 | `{title, subtitle, date?, client?}` |
| section_divider | 섹션 구분자 | `{part_number, part_title, subtitle?}` |
| title_body | 기본 (제목+본문) | `{body}` (문자열 또는 HTML) |
| two_column | 2단 | `{left: {title, body}, right: {title, body}}` |
| three_column | 3단 카드 | `{columns: [{title, body, icon?}]}` |
| kpi_grid | KPI 4칸 | `{kpis: [{label, value, unit, desc?}]}` |
| flowchart | 프로세스 플로우 | `{steps: [{title, desc}], direction?}` |
| timeline | 타임라인 | `{events: [{date, title, desc}]}` |
| comparison | AS-IS/TO-BE | `{before: {title, items}, after: {title, items}}` |
| table | 데이터 테이블 | `{headers: [], rows: [[]]}` |
| quote | 인용문 | `{quote, author?, source?}` |
| mermaid | Mermaid 도식 | `{mermaid_code}` |
| data_chart | Plotly 차트 | `{chart_type, data: [{label, value}], title?}` |
| closing | 마지막 | `{title, contact?, message?}` |

## 확장 레이아웃 (14종)

| layout 값 | 용도 | JSON content 구조 |
|-----------|------|-------------------|
| stat_callout | 대형 수치 통계 | `{stats: [{label, value, unit, desc}]}` |
| data_insight_flow | 데이터→인사이트 플로우 | `{rows: [{value, label, insight, desc}]}` |
| before_after | AS-IS/TO-BE 분할 | `{before_label, before_title, before_body, after_label, after_title, after_body}` |
| venn_3 | 3-원 벤 다이어그램 | `{circles: ["A","B","C"], center: "교집합"}` |
| step_cards | 3단 스텝 카드 | `{steps: [{title, desc, image?}]}` |
| foundation_blocks | 적층 기반 블록 | `{blocks: ["기반", "중간", "상위"]}` |
| icon_dashboard | 아이콘 대시보드 행 | `{icons: [{icon: "📊", label: "분석"}]}` |
| convergence | 수렴 다이어그램 | `{inputs: ["A","B","C"], output: "설명", result: "결론"}` |
| bento_grid | 벤토 그리드 2×2 | `{items: [{title, desc}]}` |
| bento_grid_asym | 벤토 그리드 비대칭 | `{main: {title, desc}, subs: [{title, desc}]}` |
| h_timeline | 수평 타임라인 | `{nodes: [{date, title, desc}]}` |
| lr_comparison | 좌우 비교 (VS) | `{left: {title, items}, right: {title, items}}` |
| flowchart_3 | 플로우차트 3단계 | `{steps: [{title, desc}]}` |
| dark_narrative | 다크 내러티브 (시네마틱) | `{text: "...", highlight: "강조어", number?: "2만명"}` |

## 추가 레이아웃 (12종 — v4.0)

| layout 값 | 용도 | JSON content 구조 |
|-----------|------|-------------------|
| swot | SWOT 4분면 | `{strengths, weaknesses, opportunities, threats}` (각 문자열/리스트) |
| radar_chart | 역량 비교 레이더 | `{axes: [{label, value}]}` |
| gauge | KPI 게이지 미터 | `{gauges: [{label, display, percent, unit?}]}` |
| staircase | 성숙도/성장 로드맵 | `{steps: [{title, desc}]}` |
| donut_cluster | 다중 도넛 메트릭 | `{donuts: [{label, percent}]}` |
| swimlane | 부서간 프로세스 | `{lanes: [{label, tasks: [string]}]}` |
| heatmap | 리스크/평가 매트릭스 | `{headers: [], rows: [{label, cells: [{value, level: "high/mid/low"}]}]}` |
| concentric_rings | TAM/SAM/SOM 동심원 | `{rings: [{label, value, desc}]}` (outer→inner) |
| zigzag | 장기 프로세스 플로우 | `{steps: [{title, desc}]}` |
| card_in_slide | 강조 카드 | `{icon?, card_title, body, highlight?}` |
| **screenshot_guide** | 스크린샷+번호 설명 (v4.0 신규) | `{screenshot_url?, steps: [{number, title, desc}]}` |
| **numbered_tips** | 번호 리스트 팁/가이드 (v4.0 신규) | `{tips: [{number, title, desc}], note?}` |

---

## PDF 레퍼런스 분석 — 15종 레이아웃 유형

한팀장 커머스 가이드(101p, 1920×1080) PDF에서 추출한 레이아웃 패턴.
기존 40종과의 매핑 + 디자인 특성 정리.

### 15종 상세 분석

| # | PDF 유형 | 빈도 | 기존 매핑 | 디자인 특성 |
|---|---------|------|---------|-----------|
| 1 | **Cover (표지)** | 3p | `cover` | 주황 단색 배경, 검정 pill 카테고리 태그, 대형 Bold Italic 제목, 이모지 장식, 중앙 정렬 |
| 2 | **Section Divider (섹션 구분)** | 7p | `section_divider` | 주황 단색, 카테고리 태그 + 대형 제목 + 이모지, Cover와 동일 구조 |
| 3 | **TOC Index (목차)** | 1p | `table` 변형 | 4열 그리드, 주황 원형 번호뱃지, 섹션별 소제목 리스트 |
| 4 | **3-Column Card (3단 카드)** | ~20p | `three_column` | 상단 네비바 + 주황 pill 서브타이틀 + 3열 카드(이미지 or 아이콘+텍스트) |
| 5 | **2-Column Visual (2단 비주얼)** | ~25p | `two_column` | 상단 네비바 + 2열(이미지+설명 or 차트+설명), 가장 빈번한 유형 |
| 6 | **Comparison Table (비교 테이블)** | ~8p | `table` | 상단 네비바 + 비교 테이블, 주황 강조열(첫 번째 열 또는 특정 열 하이라이트) |
| 7 | **Process Flow (프로세스)** | ~5p | `flowchart` / `step_cards` | 5단계 카드, 원형 번호뱃지 + 아이콘 + 제목, 수평 배치, 그림자 카드 |
| 8 | **Screenshot Tutorial (스크린샷 가이드)** | ~15p | `screenshot_guide` (v4.0 신규) | 좌측 대형 스크린샷 + 우측 번호 리스트 설명(주황 원형뱃지), 실습 가이드용 |
| 9 | **Data Dashboard (데이터 대시보드)** | ~5p | `bento_grid_asym` | 좌측 대형 스크린샷(데이터 도구) + 우측 작은 스크린샷 2~3개, 데이터 분석 화면 |
| 10 | **Product Showcase (제품 쇼케이스)** | ~4p | `two_column` 변형 | 2열 제품 이미지 + 하단 문제점/주의사항 텍스트, 빨간 원형 번호뱃지 |
| 11 | **Chart + Insight (차트+인사이트)** | ~3p | `data_insight_flow` | 좌측 대형 차트/그래프 + 우측 번호 리스트 인사이트 4~5개 |
| 12 | **Icon Card Grid (아이콘 카드 그리드)** | ~3p | `icon_dashboard` 변형 | 2×2 또는 3×2 아이콘 카드, 각 카드에 큰 아이콘 + 제목 + 설명 |
| 13 | **Numbered Tips (번호 팁)** | ~5p | `numbered_tips` (v4.0 신규) | 번호 원형뱃지 4개 + 제목 + 설명, 주의사항/가이드 목적 |
| 14 | **Spreadsheet View (스프레드시트)** | ~3p | `table` 변형 | 엑셀/스프레드시트 스크린샷 + 하단 4열 설명 카드 |
| 15 | **Donut Chart Split (도넛 차트 분할)** | 2p | `donut_cluster` | 2열 도넛 차트, 각각 제목 + 퍼센트 + 설명, 주황/회색 배색 |

### 공통 디자인 패턴 (PDF 전체 관통)

**상단 네비게이션 바** (콘텐츠 슬라이드 공통):
```
┌────────────────────────────────────────────────────────────┐
│ ① 섹션명 💡 | 소제목                    © 2023 Copyright │
└────────────────────────────────────────────────────────────┘
```
- 좌측: 주황 원형 번호 + 섹션명 + 이모지 + `|` + 소제목
- 우측: 저작권 표시
- 높이: ~40px, 배경 없음, 하단 구분선 없음

**서브타이틀 pill**:
- 주황 배경 rounded pill (border-radius: 20px)
- 흰색 Bold 텍스트, 질문형 ("Q. ~할까요?", "~안내")
- 슬라이드 중앙 상단 배치

**하단 한팀장 Tip 영역**:
```
┌────────────────────────────────────────────────────────────┐
│ 🔶 한팀장 Tip                                              │
│ 1) 팁 내용 첫 번째                                          │
│ 2) 팁 내용 두 번째                                          │
│ 3) 팁 내용 세 번째                                          │
└────────────────────────────────────────────────────────────┘
```
- 상단 구분선 (1px solid #eee)
- 주황색 "한팀장 Tip" 라벨
- 번호 리스트 3개 (12~13px, 회색)
- 슬라이드 하단 고정 (~하단 20% 영역)

**원형 번호 뱃지**:
- 주황 원형 (24px), 흰색 Bold 숫자
- 카드/리스트 아이템 앞에 배치

---

## design_intent 구조

각 슬라이드의 `design_intent` 필드 (Converter가 생성, Visualizer 전략 반영):

```json
{
  "design_intent": {
    "mood": "dark, 임팩트",
    "layout_hint": "stat_callout",
    "focal_point": "중앙 대형 수치 4칸, 전년 대비 성장률 강조",
    "reference_pattern": "stat_callout"
  }
}
```

- **mood**: dark/white/light/gradient/branded 중 선택
- **layout_hint**: 40종 레이아웃 중 권장 유형 (Visualizer가 결정)
- **focal_point**: 시선 집중 영역 설명 (자연어)
- **reference_pattern**: diagram-patterns.md 참조 패턴명
