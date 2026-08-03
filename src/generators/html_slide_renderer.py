#!/usr/bin/env python3
"""
HTML 슬라이드 렌더러 v1.0
- proposal_slides.json → 개별 HTML 슬라이드 파일 생성
- CSS 디자인 시스템 (브랜드 컬러 자동 적용)
- Mermaid 도식 인라인 렌더링
- Plotly 차트 인라인 삽입
- 통합 preview.html 생성
- html.to.design (Figma 변환) 최적화
"""

import json
import os
import sys
from typing import Optional

# 디자인 시스템 기본값 (한팀장 PDF 레퍼런스 기반)
DEFAULT_DESIGN = {
    "colors": {
        "primary": "#EF6C00",
        "secondary": "#FF8F00",
        "teal": "#00A19C",
        "accent": "#E63312",
        "dark": "#1A1A1A",
        "light": "#F5F5F5",
        "white": "#FFFFFF",
        "gray": "#636E72",
        "light_gray": "#E8E8E8",
    },
    "fonts": {
        "family": "'Pretendard Variable', Pretendard, -apple-system, BlinkMacSystemFont, sans-serif",
        "display": "72px",
        "h1": "48px",
        "h2": "36px",
        "h3": "28px",
        "body": "18px",
        "caption": "14px",
    },
    "layout": {
        "width": "1920px",
        "height": "1080px",
        "padding_top": "80px",
        "padding_bottom": "60px",
        "padding_lr": "100px",
    },
}

# 슬라이드 레이아웃 유형별 HTML 템플릿
LAYOUT_TEMPLATES = {
    "cover": "cover",
    "section_divider": "section_divider",
    "title_body": "title_body",
    "two_column": "two_column",
    "three_column": "three_column",
    "data_chart": "data_chart",
    "flowchart": "flowchart",
    "timeline": "timeline",
    "comparison": "comparison",
    "kpi_grid": "kpi_grid",
    "icon_cards": "icon_cards",
    "quote": "quote",
    "full_image": "full_image",
    "table": "table",
    "closing": "closing",
    # v2.0 확장 레이아웃 (디자인 레퍼런스 기반)
    "stat_callout": "stat_callout",
    "data_insight_flow": "data_insight_flow",
    "before_after": "before_after",
    "venn_3": "venn_3",
    "step_cards": "step_cards",
    "foundation_blocks": "foundation_blocks",
    "icon_dashboard": "icon_dashboard",
    "convergence": "convergence",
    "bento_grid": "bento_grid",
    "bento_grid_asym": "bento_grid_asym",
    "h_timeline": "h_timeline",
    "lr_comparison": "lr_comparison",
    "flowchart_3": "flowchart_3",
    "dark_narrative": "dark_narrative",
    # v3.0 추가 레이아웃
    "swot": "swot",
    "radar_chart": "radar_chart",
    "gauge": "gauge",
    "staircase": "staircase",
    "donut_cluster": "donut_cluster",
    "swimlane": "swimlane",
    "heatmap": "heatmap",
    "concentric_rings": "concentric_rings",
    "zigzag": "zigzag",
    "card_in_slide": "card_in_slide",
    # v4.0 추가 레이아웃
    "screenshot_guide": "screenshot_guide",
    "numbered_tips": "numbered_tips",
}


def generate_css(design: dict = None) -> str:
    """디자인 시스템 기반 CSS 생성"""
    d = {**DEFAULT_DESIGN}
    if design:
        for key in design:
            if isinstance(design[key], dict):
                d[key] = {**DEFAULT_DESIGN.get(key, {}), **design[key]}
            else:
                d[key] = design[key]
    c = d["colors"]
    f = d["fonts"]
    l = d["layout"]

    return f"""
@import url('https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable.min.css');

* {{ margin: 0; padding: 0; box-sizing: border-box; }}

:root {{
    --primary: {c['primary']};
    --secondary: {c['secondary']};
    --teal: {c['teal']};
    --accent: {c['accent']};
    --dark: {c['dark']};
    --light: {c['light']};
    --white: {c['white']};
    --gray: {c['gray']};
    --light-gray: {c['light_gray']};
    --font: {f['family']};
    --slide-w: {l['width']};
    --slide-h: {l['height']};
    --pad-t: {l['padding_top']};
    --pad-b: {l['padding_bottom']};
    --pad-lr: {l['padding_lr']};
    /* 7-Level Typography Hierarchy */
    --fs-display: 48px;
    --fs-h1: 32px;
    --fs-h2: 20px;
    --fs-h3: 18px;
    --fs-body: 15px;
    --fs-caption: 13px;
    --fs-stat: 42px;
}}

.slide {{
    width: var(--slide-w);
    height: var(--slide-h);
    font-family: var(--font);
    position: relative;
    overflow: hidden;
    background: var(--white);
    color: var(--dark);
    padding: var(--pad-t) var(--pad-lr) var(--pad-b);
    display: flex;
    flex-direction: column;
}}

/* Typography */
.display {{ font-size: {f['display']}; font-weight: 700; line-height: 1.1; }}
.h1 {{ font-size: {f['h1']}; font-weight: 700; line-height: 1.2; }}
.h2 {{ font-size: {f['h2']}; font-weight: 600; line-height: 1.3; }}
.h3 {{ font-size: {f['h3']}; font-weight: 600; line-height: 1.4; }}
.body {{ font-size: {f['body']}; font-weight: 400; line-height: 1.6; }}
.caption {{ font-size: {f['caption']}; font-weight: 400; color: var(--gray); }}

/* Title bar — PDF 스타일: 슬라이드 제목 영역 */
.title-bar {{
    display: flex;
    align-items: center;
    gap: 16px;
    margin-bottom: 28px;
    padding-bottom: 0;
    border-bottom: none;
}}
.title-bar .page-num {{
    display: none;
}}
.title-bar .title {{
    font-size: var(--fs-h1);
    font-weight: 700;
    color: var(--dark);
    flex: 1;
}}
.title-bar .win-theme {{
    font-size: 12px;
    font-weight: 600;
    color: var(--primary);
    background: rgba(239,108,0,0.1);
    padding: 4px 12px;
    border-radius: 20px;
}}

/* Content area — 공백 최소화: 하위 요소가 전체 영역 채움 */
.content {{ flex: 1; display: flex; flex-direction: column; }}
.content > * {{ flex: 1; }}
.content > .bullet-list,
.content > .body,
.content > .highlight {{ flex: 0 0 auto; }}

/* Cover — 주황 단색, 중앙 정렬, 검정 pill 태그 */
.slide.cover {{
    background: var(--primary);
    color: var(--white);
    justify-content: center;
    align-items: center;
    text-align: center;
    padding: 120px;
}}
.slide.cover .cover-tag {{ display: inline-block; background: var(--dark); color: var(--white); font-size: 15px; font-weight: 600; padding: 10px 28px; border-radius: 30px; margin-bottom: 28px; }}
.slide.cover .project-name {{ font-size: var(--fs-display); font-weight: 800; font-style: italic; margin-bottom: 24px; text-shadow: 0 2px 8px rgba(0,0,0,0.12); }}
.slide.cover .subtitle {{ font-size: var(--fs-h2); font-weight: 400; opacity: 0.9; margin-bottom: 48px; letter-spacing: 2px; }}
.slide.cover .cover-meta {{ display: flex; flex-direction: column; gap: 8px; }}
.slide.cover .cover-date {{ font-size: 16px; font-weight: 400; opacity: 0.65; margin-bottom: 8px; }}
.slide.cover .company {{ font-size: 18px; font-weight: 600; opacity: 0.65; }}
.slide .copyright {{ position: absolute; bottom: 20px; right: 40px; font-size: 12px; opacity: 0.5; color: inherit; }}

/* Section divider — 주황 단색, pill + 이탤릭 */
.slide.section-divider {{
    background: var(--primary);
    color: var(--white);
    justify-content: center;
    align-items: center;
    text-align: center;
    padding: 120px;
}}
.slide.section-divider .section-tag {{ display: inline-block; background: var(--dark); color: var(--white); font-size: 14px; font-weight: 600; padding: 10px 24px; border-radius: 30px; margin-bottom: 24px; }}
.slide.section-divider .section-num {{
    font-size: 140px;
    font-weight: 900;
    opacity: 0.08;
    position: absolute;
    right: 80px;
    top: 50%;
    transform: translateY(-50%);
}}
.slide.section-divider .section-title {{ font-size: 44px; font-weight: 800; font-style: italic; margin-bottom: 12px; }}
.slide.section-divider .section-sub {{ font-size: var(--fs-h2); opacity: 0.8; font-weight: 400; }}

/* 상단 네비 바 — PDF 공통 패턴 */
.top-nav {{ display: flex; align-items: center; gap: 8px; margin-bottom: 24px; font-size: 14px; }}
.top-nav .nav-badge {{ display: inline-flex; align-items: center; justify-content: center; width: 26px; height: 26px; border-radius: 50%; background: var(--primary); color: var(--white); font-weight: 800; font-size: 13px; }}
.top-nav .nav-section {{ font-weight: 700; color: var(--dark); }}
.top-nav .nav-emoji {{ font-size: 16px; }}
.top-nav .nav-sep {{ color: var(--light-gray); margin: 0 4px; }}
.top-nav .nav-sub {{ color: var(--gray); font-weight: 500; }}

/* 서브타이틀 pill — 주황 배경 둥근 pill */
.sub-pill {{ display: inline-block; background: var(--primary); color: var(--white); font-size: var(--fs-h3); font-weight: 700; padding: 10px 32px; border-radius: 30px; margin-bottom: 28px; text-align: center; }}
.sub-pill-wrap {{ text-align: center; margin-bottom: 8px; }}

/* 하단 Tip 영역 */
.tip-area {{ border-top: 1px solid var(--light-gray); padding-top: 16px; margin-top: auto; }}
.tip-area .tip-label {{ font-size: 13px; font-weight: 700; color: var(--primary); margin-bottom: 8px; }}
.tip-area .tip-list {{ font-size: 12px; color: var(--gray); line-height: 1.8; }}
.tip-area .tip-list li {{ list-style: none; }}
.tip-area .tip-list li::before {{ content: ""; display: inline-block; width: 4px; height: 4px; border-radius: 50%; background: var(--primary); margin-right: 8px; vertical-align: middle; }}

/* 원형 번호 뱃지 */
.num-badge {{ display: inline-flex; align-items: center; justify-content: center; width: 28px; height: 28px; border-radius: 50%; background: var(--primary); color: var(--white); font-weight: 800; font-size: 14px; flex-shrink: 0; }}

/* Columns — 전체 영역 채움 */
.cols {{ display: grid; gap: 24px; flex: 1; align-content: stretch; }}
.cols-2 {{ grid-template-columns: 1fr 1fr; }}
.cols-3 {{ grid-template-columns: 1fr 1fr 1fr; }}
.cols-4 {{ grid-template-columns: 1fr 1fr 1fr 1fr; }}

/* Card — PDF 스타일: 미세 그림자, 12px radius, 상단 주황 스트라이프 */
.card {{
    background: var(--white);
    border-radius: 12px;
    padding: 28px;
    display: flex;
    flex-direction: column;
    box-shadow: 0 2px 12px rgba(0,0,0,0.06);
    border-top: 3px solid var(--primary);
}}
.card.primary {{ background: var(--primary); color: var(--white); border-top-color: var(--dark); }}
.card.secondary {{ background: var(--secondary); color: var(--white); border-top-color: var(--dark); }}
.card.dark {{ background: var(--dark); color: var(--white); border-top-color: var(--primary); }}
.card.outlined {{ background: var(--white); border: 1px solid var(--light-gray); border-top: 3px solid var(--primary); }}
.card .card-icon {{ font-size: 36px; margin-bottom: 16px; }}
.card .card-title {{ font-size: var(--fs-h3); font-weight: 700; margin-bottom: 12px; }}
.card .card-body {{ font-size: var(--fs-body); line-height: 1.6; }}

/* Highlight box — 주황 그라디언트 */
.highlight {{
    background: var(--primary);
    color: var(--white);
    border-radius: 12px;
    padding: 28px 36px;
    font-size: var(--fs-h3);
    font-weight: 700;
    text-align: center;
    margin: 16px 0;
}}

/* KPI grid — 전체 영역 채움 */
.kpi-grid {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 20px; flex: 1; align-content: center; }}
.kpi-item {{
    text-align: center;
    padding: 32px 16px;
    background: var(--light);
    border-radius: 12px;
}}
.kpi-value {{ font-size: var(--fs-stat); font-weight: 800; color: var(--primary); margin-bottom: 8px; }}
.kpi-unit {{ font-size: var(--fs-h3); font-weight: 600; color: var(--secondary); margin-left: 4px; }}
.kpi-label {{ font-size: var(--fs-caption); color: var(--gray); }}
.kpi-desc {{ font-size: var(--fs-caption); color: var(--gray); margin-top: 6px; opacity: 0.8; }}

/* Flow / process — 전체 영역 채움 */
.flow {{ display: flex; align-items: stretch; gap: 8px; flex: 1; }}
.flow-step {{
    flex: 1;
    text-align: center;
    padding: 24px 16px;
    background: var(--primary);
    color: var(--white);
    border-radius: 8px;
    font-size: 16px;
    font-weight: 600;
    display: flex;
    align-items: center;
    justify-content: center;
}}
.flow-step .flow-title {{ font-size: var(--fs-h3); font-weight: 700; }}
.flow-step .flow-desc {{ font-size: var(--fs-caption); opacity: 0.8; margin-top: 4px; }}
.flow-arrow {{ font-size: var(--fs-h2); color: var(--gray); }}

/* Timeline — 전체 영역 채움 */
.timeline {{ display: flex; gap: 0; position: relative; flex: 1; align-items: flex-start; }}
.timeline::before {{
    content: '';
    position: absolute;
    top: 24px;
    left: 0;
    right: 0;
    height: 4px;
    background: var(--secondary);
}}
.timeline-item {{
    flex: 1;
    text-align: center;
    position: relative;
    padding-top: 48px;
}}
.timeline-item::before {{
    content: '';
    width: 16px;
    height: 16px;
    background: var(--primary);
    border-radius: 50%;
    position: absolute;
    top: 17px;
    left: 50%;
    transform: translateX(-50%);
    z-index: 1;
}}
.timeline-item .period {{ font-size: var(--fs-caption); font-weight: 700; color: var(--primary); margin-bottom: 8px; }}
.timeline-item .task {{ font-size: var(--fs-body); color: var(--dark); }}
.timeline-item .task-desc {{ font-size: var(--fs-caption); color: var(--gray); margin-top: 4px; }}

/* Comparison (AS-IS / TO-BE) — 전체 영역 채움 */
.compare {{ display: grid; grid-template-columns: 1fr auto 1fr; gap: 24px; align-items: stretch; flex: 1; }}
.compare-side {{ padding: 32px; border-radius: 12px; }}
.compare-left {{ background: var(--light); }}
.compare-right {{ background: var(--primary); color: var(--white); }}
.compare-arrow {{ display: flex; align-items: center; font-size: 48px; color: var(--secondary); }}

/* Table */
.data-table {{ width: 100%; border-collapse: collapse; font-size: var(--fs-body); }}
.data-table th {{
    background: var(--primary);
    color: var(--white);
    padding: 14px 20px;
    text-align: left;
    font-weight: 600;
}}
.data-table td {{
    padding: 12px 20px;
    border-bottom: 1px solid var(--light-gray);
}}
.data-table tr:nth-child(even) {{ background: var(--light); }}

/* Quote */
.quote-block {{
    padding: 48px 64px;
    position: relative;
    font-size: 28px;
    font-weight: 500;
    line-height: 1.6;
    color: var(--dark);
    font-style: italic;
}}
.quote-block .quote-text {{ position: relative; z-index: 1; }}
.quote-block .quote-author {{ margin-top: 24px; font-size: 18px; font-style: normal; color: var(--gray); }}
.quote-block::before {{
    content: '\\201C';
    font-size: 120px;
    color: var(--secondary);
    opacity: 0.3;
    position: absolute;
    top: -20px;
    left: 20px;
    font-family: Georgia, serif;
}}

/* Image placeholder */
.img-placeholder {{
    background: var(--light);
    border: 2px dashed var(--light-gray);
    border-radius: 12px;
    display: flex;
    align-items: center;
    justify-content: center;
    color: var(--gray);
    font-size: 16px;
    min-height: 200px;
}}

/* Metric card */
.metric-card {{
    background: var(--white);
    border-radius: 12px;
    padding: 24px;
    box-shadow: 0 2px 12px rgba(0,0,0,0.08);
    text-align: center;
}}
.metric-card .metric-value {{ font-size: 32px; font-weight: 700; color: var(--primary); }}
.metric-card .metric-label {{ font-size: 14px; color: var(--gray); margin-top: 4px; }}
.metric-card .metric-change {{ font-size: 13px; margin-top: 4px; }}
.metric-card .metric-change.up {{ color: #27ae60; }}
.metric-card .metric-change.down {{ color: var(--accent); }}

/* Stat row */
.stat-row {{ display: flex; gap: 20px; }}
.stat-item {{
    flex: 1;
    padding: 20px;
    background: var(--light);
    border-radius: 8px;
    border-left: 4px solid var(--primary);
}}
.stat-value {{ font-size: 28px; font-weight: 700; color: var(--primary); }}
.stat-label {{ font-size: 14px; color: var(--gray); margin-top: 4px; }}

/* Bullet list */
.bullet-list {{ list-style: none; padding: 0; }}
.bullet-list li {{
    padding: 8px 0 8px 28px;
    position: relative;
    font-size: 18px;
    line-height: 1.6;
}}
.bullet-list li::before {{
    content: '';
    width: 8px;
    height: 8px;
    background: var(--secondary);
    border-radius: 50%;
    position: absolute;
    left: 0;
    top: 16px;
}}

/* Numbered list */
.numbered-list {{ list-style: none; padding: 0; counter-reset: item; }}
.numbered-list li {{
    padding: 12px 0 12px 48px;
    position: relative;
    font-size: 18px;
    line-height: 1.6;
    counter-increment: item;
}}
.numbered-list li::before {{
    content: counter(item, decimal-leading-zero);
    font-size: 24px;
    font-weight: 700;
    color: var(--primary);
    position: absolute;
    left: 0;
    top: 10px;
}}

/* Mermaid container */
.mermaid-container {{
    display: flex;
    justify-content: center;
    align-items: center;
    padding: 20px;
    min-height: 300px;
}}

/* Chart container */
.chart-container {{
    width: 100%;
    min-height: 400px;
}}

/* Closing slide */
.slide.closing {{
    background: var(--primary);
    color: var(--white);
    justify-content: center;
    align-items: center;
    text-align: center;
}}
.slide.closing .thank-you {{ font-size: 56px; font-weight: 700; margin-bottom: 32px; }}
.slide.closing .closing-message {{ font-size: 24px; opacity: 0.8; margin-bottom: 24px; }}
.slide.closing .contact {{ font-size: 20px; opacity: 0.7; }}

/* Mood-based backgrounds */
.slide.mood-dark {{
    background: var(--dark);
    color: var(--white);
}}
.slide.mood-dark .title-bar {{ border-bottom-color: rgba(255,255,255,0.2); }}
.slide.mood-dark .title-bar .title {{ color: var(--white); }}
.slide.mood-dark .card {{ background: rgba(255,255,255,0.08); color: var(--white); }}
.slide.mood-dark .card.outlined {{ background: transparent; border-color: rgba(255,255,255,0.2); }}
.slide.mood-dark .kpi-item {{ background: rgba(255,255,255,0.06); }}
.slide.mood-dark .kpi-label {{ color: rgba(255,255,255,0.6); }}
.slide.mood-dark .kpi-desc {{ color: rgba(255,255,255,0.5); }}
.slide.mood-dark .highlight {{ background: var(--primary); }}
.slide.mood-dark .body {{ color: rgba(255,255,255,0.85); }}
.slide.mood-dark .bullet-list li {{ color: rgba(255,255,255,0.85); }}
.slide.mood-dark .bullet-list li::before {{ background: var(--primary); }}
.slide.mood-dark .page-number {{ color: rgba(255,255,255,0.3); }}
.slide.mood-gradient {{
    background: linear-gradient(135deg, var(--primary) 0%, var(--dark) 100%);
    color: var(--white);
}}
.slide.mood-gradient .title-bar {{ border-bottom-color: rgba(255,255,255,0.2); }}
.slide.mood-gradient .title-bar .title {{ color: var(--white); }}
.slide.mood-gradient .body {{ color: rgba(255,255,255,0.85); }}
.slide.mood-gradient .page-number {{ color: rgba(255,255,255,0.3); }}

/* S-E-P (Story-Evidence-Promise) 블록 */
.sep-block {{
    display: flex;
    flex-direction: column;
    gap: 8px;
    margin-top: 16px;
    padding-top: 16px;
    border-top: 1px solid var(--light-gray);
    flex: 0 0 auto;
}}
.sep-story, .sep-evidence, .sep-promise {{
    font-size: 14px;
    line-height: 1.5;
    padding: 8px 12px;
    border-radius: 6px;
    display: flex;
    gap: 8px;
    align-items: baseline;
}}
.sep-tag {{
    font-size: 11px;
    font-weight: 900;
    color: var(--white);
    background: var(--primary);
    padding: 2px 6px;
    border-radius: 3px;
    flex-shrink: 0;
}}
.sep-story {{ background: rgba(0,44,95,0.04); color: var(--dark); }}
.sep-evidence {{ background: rgba(0,170,210,0.06); color: var(--dark); }}
.sep-evidence .sep-tag {{ background: var(--secondary); }}
.sep-promise {{ background: rgba(0,161,156,0.06); color: var(--dark); }}
.sep-promise .sep-tag {{ background: var(--teal); }}
.sep-source {{ font-size: 12px; color: var(--gray); font-style: italic; }}
.slide.mood-dark .sep-block {{ border-top-color: rgba(255,255,255,0.1); }}
.slide.mood-dark .sep-story,
.slide.mood-dark .sep-evidence,
.slide.mood-dark .sep-promise {{ background: rgba(255,255,255,0.05); color: rgba(255,255,255,0.8); }}

/* Page number */
.page-number {{
    position: absolute;
    bottom: 20px;
    right: var(--pad-lr);
    font-size: 12px;
    color: var(--gray);
}}

/* === v2.0 확장 레이아웃 (디자인 레퍼런스 기반) === */

/* Stat Callout — 대형 수치 통계 (전체 영역 채움) */
.stat-callout-grid {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 24px; padding: 40px; flex: 1; align-content: center; }}
.stat-callout {{ text-align: center; padding: 32px 24px; background: var(--primary); border-radius: 16px; color: var(--white); }}
.stat-callout .stat-label {{ font-size: var(--fs-caption); color: rgba(255,255,255,0.7); font-weight: 500; text-transform: uppercase; letter-spacing: 1px; margin-bottom: 8px; }}
.stat-callout .stat-number {{ font-size: var(--fs-stat); font-weight: 900; color: var(--white); line-height: 1.1; }}
.stat-callout .stat-unit {{ font-size: var(--fs-h2); font-weight: 700; color: rgba(255,255,255,0.9); }}
.stat-callout .stat-desc {{ font-size: var(--fs-body); color: rgba(255,255,255,0.65); margin-top: 8px; }}

/* Data-to-Insight Flow (전체 영역 채움) */
.data-insight-flow {{ display: flex; flex-direction: column; gap: 20px; padding: 20px; flex: 1; justify-content: center; }}
.data-insight-row {{ display: grid; grid-template-columns: 200px 60px 1fr; align-items: center; }}
.data-box {{ background: var(--light); border-radius: 12px; padding: 20px 24px; text-align: center; }}
.data-box .data-value {{ font-size: 36px; font-weight: 900; color: var(--primary); }}
.data-box .data-label {{ font-size: 14px; color: var(--dark); margin-top: 4px; }}
.data-arrow {{ display: flex; align-items: center; justify-content: center; font-size: 24px; color: var(--accent); }}
.insight-box {{ background: var(--accent); color: var(--white); border-radius: 12px; padding: 20px 24px; }}
.insight-box .insight-title {{ font-size: 20px; font-weight: 700; margin-bottom: 4px; }}
.insight-box .insight-desc {{ font-size: 15px; opacity: 0.9; }}

/* Before/After (전체 영역 채움) */
.before-after {{ display: grid; grid-template-columns: 1fr 60px 1fr; flex: 1; }}
.ba-panel {{ padding: 40px 32px; display: flex; flex-direction: column; gap: 20px; }}
.ba-panel.before {{ background: var(--light); color: var(--dark); border-radius: 12px 0 0 12px; }}
.ba-panel.after {{ background: var(--primary); color: var(--white); border-radius: 0 12px 12px 0; }}
.ba-panel .ba-year {{ font-size: 18px; font-weight: 700; opacity: 0.7; text-transform: uppercase; }}
.ba-panel .ba-title {{ font-size: 24px; font-weight: 900; }}
.ba-arrow {{ display: flex; align-items: center; justify-content: center; background: var(--dark); }}
.ba-arrow::after {{ content: '▶'; font-size: 32px; color: var(--secondary); }}

/* Venn 3-Circle */
.venn-3 {{ width: 500px; height: 440px; position: relative; margin: 20px auto; }}
.venn-circle {{ position: absolute; width: 260px; height: 260px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-weight: 700; font-size: 18px; text-align: center; opacity: 0.85; color: var(--white); }}
.venn-circle:nth-child(1) {{ top: 0; left: 50%; transform: translateX(-50%); background: var(--primary); }}
.venn-circle:nth-child(2) {{ bottom: 0; left: 10%; background: var(--secondary); }}
.venn-circle:nth-child(3) {{ bottom: 0; right: 10%; background: var(--teal); }}
.venn-center-label {{ position: absolute; top: 55%; left: 50%; transform: translate(-50%, -50%); background: var(--white); color: var(--primary); font-size: 16px; font-weight: 900; padding: 12px 20px; border-radius: 24px; box-shadow: 0 4px 16px rgba(0,0,0,0.15); z-index: 2; text-align: center; }}

/* Step Cards 3-Column (전체 영역 채움) */
.step-cards-3 {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 24px; padding: 20px; flex: 1; }}
.step-card {{ border-radius: 16px; overflow: hidden; background: var(--white); box-shadow: 0 4px 20px rgba(0,0,0,0.08); }}
.step-card .step-image {{ width: 100%; height: 180px; background: var(--light); display: flex; align-items: center; justify-content: center; color: var(--gray); font-size: 14px; }}
.step-card .step-label {{ background: var(--accent); color: var(--white); padding: 8px 16px; font-size: 14px; font-weight: 700; text-transform: uppercase; }}
.step-card .step-body {{ padding: 20px; }}
.step-card .step-title {{ font-size: 20px; font-weight: 800; color: var(--dark); margin-bottom: 8px; }}
.step-card .step-desc {{ font-size: 15px; color: var(--dark); line-height: 1.6; }}

/* Foundation Blocks (전체 영역 채움) */
.foundation-blocks {{ display: flex; flex-direction: column-reverse; align-items: center; gap: 8px; padding: 40px; flex: 1; justify-content: center; }}
.foundation-block {{ display: flex; align-items: center; justify-content: center; padding: 24px 32px; border-radius: 12px; font-weight: 700; font-size: 20px; text-align: center; color: var(--white); }}
.foundation-block:nth-child(1) {{ width: 100%; background: var(--primary); font-size: 24px; }}
.foundation-block:nth-child(2) {{ width: 75%; background: var(--secondary); }}
.foundation-block:nth-child(3) {{ width: 50%; background: var(--teal); }}

/* Icon Dashboard (전체 영역 채움) */
.icon-dashboard {{ display: flex; justify-content: center; gap: 40px; padding: 32px; flex-wrap: wrap; flex: 1; align-content: center; }}
.icon-item {{ display: flex; flex-direction: column; align-items: center; gap: 12px; max-width: 140px; }}
.icon-badge {{ width: 72px; height: 72px; background: var(--primary); border-radius: 16px; display: flex; align-items: center; justify-content: center; font-size: 32px; color: var(--white); }}
.icon-item .icon-label {{ font-size: 15px; font-weight: 700; color: var(--dark); text-align: center; line-height: 1.3; }}

/* Convergence (전체 영역 채움) */
.convergence {{ display: flex; flex-direction: column; align-items: center; gap: 16px; padding: 32px; flex: 1; justify-content: center; }}
.convergence-inputs {{ display: flex; gap: 16px; justify-content: center; flex-wrap: wrap; }}
.convergence-input {{ background: var(--accent); color: var(--white); padding: 12px 24px; border-radius: 24px; font-weight: 700; font-size: 16px; }}
.convergence-arrow {{ font-size: 32px; color: var(--gray); }}
.convergence-output {{ background: var(--light); border-radius: 20px; padding: 32px 48px; max-width: 600px; text-align: center; }}
.convergence-result {{ background: var(--primary); color: var(--white); padding: 16px 40px; border-radius: 12px; font-size: 22px; font-weight: 900; }}

/* Bento Grid 2x2 */
.bento-grid-2x2 {{ display: grid; grid-template-columns: 1fr 1fr; grid-template-rows: 1fr 1fr; gap: 24px; flex: 1; }}
.bento-card {{ border-radius: 20px; overflow: hidden; background: var(--light); padding: 24px; display: flex; flex-direction: column; justify-content: center; }}
.bento-card .bento-title {{ font-size: 22px; font-weight: 800; color: var(--dark); margin-bottom: 6px; }}
.bento-card .bento-desc {{ font-size: 15px; color: var(--gray); line-height: 1.5; }}

/* Bento Grid Asymmetric */
.bento-grid-asym {{ display: grid; grid-template-columns: 1.4fr 1fr; grid-template-rows: repeat(3, 1fr); gap: 24px; flex: 1; }}
.bento-card-wide {{ grid-row: 1 / -1; border-radius: 20px; background: var(--dark); color: var(--white); padding: 40px 32px; display: flex; flex-direction: column; justify-content: flex-end; }}
.bento-card-wide .bento-title {{ font-size: 28px; font-weight: 900; margin-bottom: 8px; }}
.bento-card-wide .bento-desc {{ font-size: 16px; opacity: 0.8; }}
.bento-card-small {{ border-radius: 16px; background: var(--light); padding: 24px; display: flex; flex-direction: column; justify-content: center; }}
.bento-card-small .bento-title {{ font-size: 18px; font-weight: 800; color: var(--dark); }}
.bento-card-small .bento-desc {{ font-size: 14px; color: var(--gray); margin-top: 4px; }}

/* Horizontal Timeline */
.h-timeline {{ display: flex; align-items: flex-start; position: relative; padding: 60px 20px 40px; flex: 1; }}
.h-timeline::before {{ content: ''; position: absolute; top: 80px; left: 40px; right: 40px; height: 4px; background: var(--primary); }}
.timeline-node {{ flex: 1; display: flex; flex-direction: column; align-items: center; position: relative; z-index: 1; }}
.timeline-dot {{ width: 20px; height: 20px; background: var(--primary); border: 4px solid var(--white); border-radius: 50%; box-shadow: 0 0 0 3px var(--primary); margin-bottom: 16px; }}
.timeline-node .tl-date {{ font-size: 14px; font-weight: 700; color: var(--primary); margin-bottom: 4px; }}
.timeline-node .tl-title {{ font-size: 16px; font-weight: 800; color: var(--dark); text-align: center; margin-bottom: 4px; }}
.timeline-node .tl-desc {{ font-size: 13px; color: var(--gray); text-align: center; max-width: 160px; }}

/* Left-Right Comparison */
.lr-comparison {{ display: grid; grid-template-columns: 1fr auto 1fr; flex: 1; }}
.lr-panel {{ padding: 32px; display: flex; flex-direction: column; gap: 16px; }}
.lr-panel .lr-header {{ font-size: 24px; font-weight: 900; padding-bottom: 12px; border-bottom: 3px solid currentColor; }}
.lr-divider {{ width: 2px; background: var(--light-gray); position: relative; }}
.lr-divider .vs-badge {{ position: absolute; top: 50%; left: 50%; transform: translate(-50%, -50%); background: var(--dark); color: var(--white); width: 48px; height: 48px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-weight: 900; font-size: 14px; }}

/* Flowchart 3-Stage */
.flowchart-3 {{ display: grid; grid-template-columns: 1fr 80px 1fr 80px 1fr; align-items: center; flex: 1; }}
.flow-card {{ background: var(--white); border: 2px solid var(--light-gray); border-top: 4px solid var(--primary); border-radius: 16px; padding: 32px 24px; text-align: center; }}
.flow-card .flow-step {{ font-size: 14px; font-weight: 700; color: var(--primary); margin-bottom: 8px; text-transform: uppercase; }}
.flow-card .flow-title {{ font-size: 22px; font-weight: 900; color: var(--dark); margin-bottom: 8px; }}
.flow-card .flow-desc {{ font-size: 15px; color: var(--gray); line-height: 1.5; }}
.flow-arrow-v2 {{ display: flex; align-items: center; justify-content: center; }}
.flow-arrow-v2::after {{ content: ''; width: 40px; height: 40px; border-top: 3px solid var(--primary); border-right: 3px solid var(--primary); transform: rotate(45deg); }}

/* Dark Narrative */
.slide.dark-narrative {{ background: var(--dark); display: flex; flex-direction: column; align-items: center; justify-content: center; padding: 80px 120px; text-align: center; }}
.slide.dark-narrative .dn-text {{ font-size: 28px; font-weight: 500; color: var(--white); line-height: 1.8; }}
.slide.dark-narrative .dn-highlight {{ color: var(--primary); font-weight: 800; }}
.slide.dark-narrative .dn-number {{ font-size: 72px; font-weight: 900; color: var(--white); margin: 24px 0; }}

/* === v3.0 추가 레이아웃 === */

/* SWOT 4분면 */
.swot-grid {{ display: grid; grid-template-columns: 1fr 1fr; grid-template-rows: 1fr 1fr; gap: 16px; flex: 1; }}
.swot-cell {{ border-radius: 16px; padding: 28px 24px; display: flex; flex-direction: column; gap: 8px; }}
.swot-cell.strength {{ background: rgba(0,161,156,0.1); border-left: 4px solid var(--teal); }}
.swot-cell.weakness {{ background: rgba(230,51,18,0.1); border-left: 4px solid var(--accent); }}
.swot-cell.opportunity {{ background: rgba(0,170,210,0.1); border-left: 4px solid var(--secondary); }}
.swot-cell.threat {{ background: rgba(0,44,95,0.1); border-left: 4px solid var(--primary); }}
.swot-cell .swot-label {{ font-size: 13px; font-weight: 800; text-transform: uppercase; letter-spacing: 1px; }}
.swot-cell .swot-title {{ font-size: 20px; font-weight: 900; color: var(--dark); }}
.swot-cell .swot-items {{ font-size: 14px; color: var(--gray); line-height: 1.6; }}

/* Radar Chart (CSS-only 근사) */
.radar-container {{ display: flex; align-items: center; justify-content: center; flex: 1; gap: 48px; }}
.radar-chart {{ position: relative; width: 400px; height: 400px; }}
.radar-bg {{ position: absolute; inset: 0; border: 2px solid var(--light-gray); border-radius: 50%; }}
.radar-bg.inner {{ inset: 25%; }}
.radar-bg.core {{ inset: 42%; }}
.radar-axis {{ position: absolute; width: 50%; height: 2px; background: var(--light-gray); top: 50%; left: 50%; transform-origin: left center; }}
.radar-legend {{ display: flex; flex-direction: column; gap: 16px; }}
.radar-legend-item {{ display: flex; align-items: center; gap: 12px; }}
.radar-legend-item .dot {{ width: 12px; height: 12px; border-radius: 50%; background: var(--primary); }}
.radar-legend-item .rl-label {{ font-size: 16px; font-weight: 700; }}
.radar-legend-item .rl-value {{ font-size: 14px; color: var(--gray); }}

/* Gauge 미터 */
.gauge-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 32px; flex: 1; align-items: center; }}
.gauge-item {{ text-align: center; }}
.gauge-ring {{ position: relative; width: 160px; height: 160px; margin: 0 auto 16px; }}
.gauge-ring svg {{ width: 100%; height: 100%; transform: rotate(-90deg); }}
.gauge-ring circle {{ fill: none; stroke-width: 12; stroke-linecap: round; }}
.gauge-ring .gauge-track {{ stroke: var(--light-gray); }}
.gauge-ring .gauge-fill {{ stroke: var(--primary); transition: stroke-dashoffset 1s ease; }}
.gauge-ring .gauge-text {{ position: absolute; inset: 0; display: flex; align-items: center; justify-content: center; font-size: 32px; font-weight: 900; color: var(--primary); }}
.gauge-item .gauge-label {{ font-size: 16px; font-weight: 700; color: var(--dark); }}

/* Staircase (계단형 로드맵) */
.staircase {{ display: flex; align-items: flex-end; gap: 4px; flex: 1; padding: 32px 0; }}
.stair-step {{ flex: 1; display: flex; flex-direction: column; justify-content: flex-end; }}
.stair-block {{ background: var(--primary); border-radius: 12px 12px 0 0; padding: 20px 16px; color: var(--white); text-align: center; }}
.stair-block .stair-num {{ font-size: 28px; font-weight: 900; }}
.stair-block .stair-title {{ font-size: 15px; font-weight: 700; margin-top: 4px; }}
.stair-desc {{ font-size: 13px; color: var(--gray); text-align: center; padding: 8px 4px; }}

/* Donut Cluster */
.donut-cluster {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 32px; flex: 1; align-items: center; }}
.donut-item {{ text-align: center; }}
.donut-ring {{ position: relative; width: 140px; height: 140px; margin: 0 auto 12px; }}
.donut-ring svg {{ width: 100%; height: 100%; transform: rotate(-90deg); }}
.donut-ring circle {{ fill: none; stroke-width: 16; }}
.donut-ring .donut-track {{ stroke: var(--light-gray); }}
.donut-ring .donut-fill {{ stroke: var(--primary); stroke-linecap: round; }}
.donut-ring .donut-text {{ position: absolute; inset: 0; display: flex; align-items: center; justify-content: center; font-size: 24px; font-weight: 900; color: var(--primary); }}
.donut-item .donut-label {{ font-size: 15px; font-weight: 700; color: var(--dark); }}

/* Swimlane (부서간 프로세스) */
.swimlane {{ display: flex; flex-direction: column; gap: 2px; flex: 1; }}
.swim-row {{ display: grid; grid-template-columns: 160px 1fr; min-height: 80px; }}
.swim-lane-label {{ background: var(--primary); color: var(--white); display: flex; align-items: center; justify-content: center; font-weight: 800; font-size: 14px; padding: 12px; }}
.swim-lane-content {{ background: var(--light); display: flex; align-items: center; gap: 16px; padding: 16px 24px; flex-wrap: wrap; }}
.swim-task {{ background: var(--white); border: 1px solid var(--light-gray); border-radius: 8px; padding: 8px 16px; font-size: 13px; font-weight: 600; }}

/* Heatmap (매트릭스) */
.heatmap {{ flex: 1; }}
.heatmap table {{ width: 100%; border-collapse: separate; border-spacing: 4px; }}
.heatmap th {{ font-size: 13px; font-weight: 800; color: var(--dark); padding: 12px 8px; text-align: center; }}
.heatmap td {{ text-align: center; padding: 16px 8px; border-radius: 8px; font-size: 14px; font-weight: 700; }}
.heatmap td.high {{ background: rgba(230,51,18,0.2); color: #c0392b; }}
.heatmap td.mid {{ background: rgba(0,170,210,0.15); color: var(--secondary); }}
.heatmap td.low {{ background: rgba(0,161,156,0.12); color: var(--teal); }}

/* Concentric Rings (동심원 TAM/SAM/SOM) */
.concentric {{ display: flex; align-items: center; justify-content: center; flex: 1; }}
.ring-container {{ position: relative; width: 500px; height: 500px; }}
.ring {{ position: absolute; border-radius: 50%; display: flex; align-items: center; justify-content: center; flex-direction: column; }}
.ring.outer {{ inset: 0; background: rgba(0,44,95,0.08); border: 2px solid var(--primary); }}
.ring.middle {{ inset: 20%; background: rgba(0,170,210,0.12); border: 2px solid var(--secondary); }}
.ring.inner {{ inset: 40%; background: rgba(0,161,156,0.15); border: 2px solid var(--teal); }}
.ring .ring-label {{ font-size: 14px; font-weight: 800; text-transform: uppercase; letter-spacing: 1px; }}
.ring .ring-value {{ font-size: 24px; font-weight: 900; }}
.ring .ring-desc {{ font-size: 12px; color: var(--gray); }}

/* Zigzag (장기 프로세스) */
.zigzag-flow {{ display: flex; flex-direction: column; gap: 0; flex: 1; }}
.zigzag-row {{ display: flex; align-items: center; gap: 24px; padding: 16px 0; }}
.zigzag-row.reverse {{ flex-direction: row-reverse; }}
.zigzag-num {{ width: 48px; height: 48px; border-radius: 50%; background: var(--primary); color: var(--white); display: flex; align-items: center; justify-content: center; font-weight: 900; font-size: 20px; flex-shrink: 0; }}
.zigzag-content {{ flex: 1; }}
.zigzag-content .zz-title {{ font-size: 18px; font-weight: 800; color: var(--dark); }}
.zigzag-content .zz-desc {{ font-size: 14px; color: var(--gray); margin-top: 4px; }}
.zigzag-connector {{ text-align: center; color: var(--light-gray); font-size: 24px; }}

/* Card in Slide (강조 카드) */
.card-in-slide {{ display: flex; align-items: center; justify-content: center; flex: 1; padding: 40px; }}
.cis-card {{ background: var(--white); border-radius: 24px; box-shadow: 0 20px 60px rgba(0,0,0,0.12); padding: 48px 56px; max-width: 720px; text-align: center; }}
.cis-card .cis-icon {{ font-size: 48px; margin-bottom: 16px; }}
.cis-card .cis-title {{ font-size: 28px; font-weight: 900; color: var(--dark); margin-bottom: 12px; }}
.cis-card .cis-body {{ font-size: 17px; color: var(--gray); line-height: 1.7; }}
.cis-card .cis-highlight {{ font-size: var(--fs-stat); font-weight: 900; color: var(--primary); margin: 16px 0; }}

/* v4.0: Screenshot Guide */
.screenshot-guide {{ display: grid; grid-template-columns: 1.2fr 1fr; gap: 40px; flex: 1; align-items: start; }}
.sg-screenshot {{ border-radius: 8px; overflow: hidden; }}
.sg-steps {{ display: flex; flex-direction: column; gap: 20px; }}
.sg-step {{ display: flex; gap: 16px; align-items: flex-start; }}
.sg-num {{ width: 32px; height: 32px; border-radius: 50%; background: var(--accent, var(--primary)); color: var(--white); display: flex; align-items: center; justify-content: center; font-weight: 800; font-size: var(--fs-caption); flex-shrink: 0; margin-top: 2px; }}
.sg-title {{ font-size: var(--fs-h3); font-weight: 700; color: var(--dark); margin-bottom: 4px; }}
.sg-desc {{ font-size: var(--fs-body); color: var(--gray); line-height: 1.6; }}

/* v4.0: Numbered Tips */
.numbered-tips {{ display: grid; grid-template-columns: 1fr 1fr; gap: 24px; flex: 1; align-content: center; }}
.nt-tip {{ display: flex; gap: 16px; align-items: flex-start; background: var(--light); border-radius: 12px; padding: 24px; }}
.nt-num {{ width: 36px; height: 36px; border-radius: 50%; background: var(--primary); color: var(--white); display: flex; align-items: center; justify-content: center; font-weight: 800; font-size: var(--fs-body); flex-shrink: 0; }}
.nt-title {{ font-size: var(--fs-h3); font-weight: 700; color: var(--dark); margin-bottom: 6px; }}
.nt-desc {{ font-size: var(--fs-body); color: var(--gray); line-height: 1.6; }}
.nt-note {{ grid-column: 1 / -1; font-size: var(--fs-caption); color: var(--gray); padding: 16px 24px; background: rgba(0,0,0,0.03); border-radius: 8px; margin-top: 8px; }}
"""


def generate_slide_html(slide: dict, page_num: int, design: dict = None) -> str:
    """단일 슬라이드 HTML 생성"""
    layout = slide.get("layout", "title_body")

    # 레이아웃별 HTML 생성
    if layout == "cover":
        return _render_cover(slide, design)
    elif layout == "section_divider":
        return _render_section_divider(slide, design)
    elif layout == "closing":
        return _render_closing(slide, design)
    elif layout == "dark_narrative":
        return _render_dark_narrative(slide, page_num, design)
    else:
        return _render_content_slide(slide, page_num, design)


def _render_cover(slide: dict, design: dict = None) -> str:
    content = slide.get("content", {})
    title = content.get('title', content.get('project_name', '[프로젝트명]'))
    subtitle = content.get('subtitle', '')
    client = content.get('client', content.get('company', ''))
    date = content.get('date', '')
    date_html = f'<div class="cover-date">{_e(date)}</div>' if date else ""
    client_html = f'<div class="company">{_e(client)}</div>' if client else ""
    return f"""<div class="slide cover">
    <div class="project-name">{_e(title)}</div>
    <div class="subtitle">{_e(subtitle)}</div>
    <div class="cover-meta">
        {date_html}
        {client_html}
    </div>
</div>"""


def _render_section_divider(slide: dict, design: dict = None) -> str:
    content = slide.get("content", {})
    num = content.get('part_number', content.get('number', '01'))
    title = content.get('part_title', content.get('title', ''))
    subtitle = content.get('subtitle', '')
    return f"""<div class="slide section-divider">
    <div class="section-num">{_e(str(num))}</div>
    <div class="section-title">{_e(title)}</div>
    <div class="section-sub">{_e(subtitle)}</div>
</div>"""


def _render_closing(slide: dict, design: dict = None) -> str:
    content = slide.get("content", {})
    title = content.get('title', content.get('message', 'Thank You'))
    message = content.get('message', '')
    contact = content.get('contact', '')
    parts = [f'<div class="thank-you">{_e(title)}</div>']
    if message and message != title:
        parts.append(f'<div class="closing-message">{_e(message)}</div>')
    if contact:
        parts.append(f'<div class="contact">{_e(contact)}</div>')
    return f"""<div class="slide closing">
    {"".join(parts)}
</div>"""


def _render_content_slide(slide: dict, page_num: int, design: dict = None) -> str:
    title = slide.get("title", "")
    win_theme = slide.get("win_theme", "")
    content = slide.get("content", {})
    layout = slide.get("layout", "title_body")
    design_intent = slide.get("design_intent", {})
    mood = design_intent.get("mood", slide.get("mood", "white"))

    # Mood-based slide class
    mood_class = ""
    if "dark" in str(mood).lower():
        mood_class = " mood-dark"
    elif "gradient" in str(mood).lower():
        mood_class = " mood-gradient"

    # Title bar
    win_html = f'<span class="win-theme">{_e(win_theme)}</span>' if win_theme else ""
    title_bar = f"""<div class="title-bar">
        <span class="page-num">{page_num:02d}</span>
        <span class="title">{_e(title)}</span>
        {win_html}
    </div>"""

    # Content area based on layout
    content_html = _render_content_area(layout, content)

    # S-E-P 렌더링 (story/evidence/promise가 있으면)
    sep_html = _render_sep(content)

    return f"""<div class="slide{mood_class}">
    {title_bar}
    <div class="content">
        {content_html}
        {sep_html}
    </div>
    <div class="page-number">{page_num}</div>
</div>"""


def _render_content_area(layout: str, content: dict) -> str:
    """레이아웃 유형별 콘텐츠 영역 렌더링"""

    if layout == "two_column":
        left = content.get("left", {})
        right = content.get("right", {})
        return f"""<div class="cols cols-2">
            <div class="card outlined">
                <div class="card-title">{left.get('title', '')}</div>
                <div class="card-body">{_render_text(left.get('body', ''))}</div>
            </div>
            <div class="card outlined">
                <div class="card-title">{right.get('title', '')}</div>
                <div class="card-body">{_render_text(right.get('body', ''))}</div>
            </div>
        </div>"""

    elif layout == "three_column":
        cols = content.get("columns", [])
        cols_html = ""
        for col in cols:
            icon = col.get("icon", "")
            cols_html += f"""<div class="card">
                <div class="card-icon">{icon}</div>
                <div class="card-title">{col.get('title', '')}</div>
                <div class="card-body">{_render_text(col.get('body', ''))}</div>
            </div>"""
        return f'<div class="cols cols-3">{cols_html}</div>'

    elif layout == "kpi_grid":
        kpis = content.get("kpis", [])
        kpi_html = ""
        for kpi in kpis:
            unit = kpi.get('unit', '')
            desc = kpi.get('desc', '')
            unit_html = f'<span class="kpi-unit">{_e(unit)}</span>' if unit else ""
            desc_html = f'<div class="kpi-desc">{_e(desc)}</div>' if desc else ""
            kpi_html += f"""<div class="kpi-item">
                <div class="kpi-value">{_e(str(kpi.get('value', '')))}{unit_html}</div>
                <div class="kpi-label">{_e(kpi.get('label', ''))}</div>
                {desc_html}
            </div>"""
        cols = min(len(kpis), 4)
        return f'<div class="kpi-grid" style="grid-template-columns:repeat({cols},1fr)">{kpi_html}</div>'

    elif layout == "flowchart":
        steps = content.get("steps", [])
        flow_html = ""
        for i, step in enumerate(steps):
            if i > 0:
                flow_html += '<div class="flow-arrow">→</div>'
            if isinstance(step, dict):
                label = step.get('title', step.get('label', ''))
                desc = step.get('desc', '')
                desc_part = f'<div class="flow-desc">{_e(desc)}</div>' if desc else ""
                flow_html += f'<div class="flow-step"><div class="flow-title">{_e(label)}</div>{desc_part}</div>'
            else:
                flow_html += f'<div class="flow-step">{_e(str(step))}</div>'
        return f'<div class="flow">{flow_html}</div>'

    elif layout == "timeline":
        items = content.get("items", content.get("events", []))
        tl_html = ""
        for item in items:
            period = item.get('period', item.get('date', ''))
            task = item.get('task', item.get('title', ''))
            desc = item.get('desc', '')
            desc_html = f'<div class="task-desc">{_e(desc)}</div>' if desc else ""
            tl_html += f"""<div class="timeline-item">
                <div class="period">{_e(period)}</div>
                <div class="task">{_e(task)}</div>
                {desc_html}
            </div>"""
        return f'<div class="timeline">{tl_html}</div>'

    elif layout == "comparison":
        return f"""<div class="compare">
            <div class="compare-side compare-left">
                <div class="h3" style="margin-bottom:16px">{content.get('left_title', 'AS-IS')}</div>
                <div class="body">{_render_text(content.get('left_body', ''))}</div>
            </div>
            <div class="compare-arrow">→</div>
            <div class="compare-side compare-right">
                <div class="h3" style="margin-bottom:16px">{content.get('right_title', 'TO-BE')}</div>
                <div class="body">{_render_text(content.get('right_body', ''))}</div>
            </div>
        </div>"""

    elif layout == "table":
        headers = content.get("headers", [])
        rows = content.get("rows", [])
        th_html = "".join(f"<th>{h}</th>" for h in headers)
        tr_html = ""
        for row in rows:
            tr_html += "<tr>" + "".join(f"<td>{cell}</td>" for cell in row) + "</tr>"
        return f"""<table class="data-table">
            <thead><tr>{th_html}</tr></thead>
            <tbody>{tr_html}</tbody>
        </table>"""

    elif layout == "quote":
        text = content.get('quote', content.get('text', ''))
        author = content.get('author', '')
        source = content.get('source', '')
        attribution = author if author else source
        attr_html = f'<div class="quote-author">{_e(attribution)}</div>' if attribution else ""
        return f"""<div class="quote-block">
            <div class="quote-text">{_e(text)}</div>
            {attr_html}
        </div>"""

    elif layout == "mermaid":
        code = content.get("mermaid_code", "")
        return f"""<div class="mermaid-container">
            <pre class="mermaid">{code}</pre>
        </div>"""

    elif layout == "data_chart":
        chart_type = content.get("chart_type", "bar")
        data = content.get("data", [])
        chart_title = content.get("title", "")
        chart_id = f"chart-{abs(hash(str(content))) % 100000}"
        if data:
            import json as _json
            labels = [d.get("label", "") for d in data]
            values = [d.get("value", 0) for d in data]
            if chart_type == "pie":
                trace = f"[{{values: {_json.dumps(values)}, labels: {_json.dumps(labels)}, type: 'pie', hole: 0.4, marker: {{colors: ['#002C5F','#00AAD2','#00A19C','#E63312','#F5A623','#8E44AD']}}}}]"
            elif chart_type == "line":
                trace = f"[{{x: {_json.dumps(labels)}, y: {_json.dumps(values)}, type: 'scatter', mode: 'lines+markers', line: {{color: '#002C5F', width: 3}}, marker: {{size: 8}}}}]"
            else:
                trace = f"[{{x: {_json.dumps(labels)}, y: {_json.dumps(values)}, type: 'bar', marker: {{color: '#002C5F'}}}}]"
            safe_title = chart_title.replace("'", "\\'").replace('"', '\\"')
            plotly_script = f"""<script>
                Plotly.newPlot('{chart_id}', {trace}, {{
                    title: '{safe_title}',
                    font: {{family: 'Pretendard'}},
                    paper_bgcolor: 'transparent', plot_bgcolor: 'transparent',
                    margin: {{t: 40, b: 40, l: 50, r: 20}}
                }}, {{responsive: true, displayModeBar: false}});
            </script>"""
            return f'<div id="{chart_id}" style="width:100%;height:100%;flex:1"></div>{plotly_script}'
        return f"""<div class="chart-container" id="{chart_id}">
            <div class="img-placeholder">📊 {chart_type} 차트 — 데이터 없음</div>
        </div>"""

    elif layout == "stat_callout":
        stats = content.get("stats", [])
        items_html = ""
        for s in stats:
            items_html += f"""<div class="stat-callout">
                <div class="stat-label">{_e(s.get('label', ''))}</div>
                <div class="stat-number">{_e(s.get('value', ''))}<span class="stat-unit">{_e(s.get('unit', ''))}</span></div>
                <div class="stat-desc">{_e(s.get('desc', ''))}</div>
            </div>"""
        cols = min(len(stats), 4)
        return f'<div class="stat-callout-grid" style="grid-template-columns:repeat({cols},1fr)">{items_html}</div>'

    elif layout == "data_insight_flow":
        rows = content.get("rows", [])
        rows_html = ""
        for r in rows:
            rows_html += f"""<div class="data-insight-row">
                <div class="data-box">
                    <div class="data-value">{_e(r.get('value', ''))}</div>
                    <div class="data-label">{_e(r.get('label', ''))}</div>
                </div>
                <div class="data-arrow">→</div>
                <div class="insight-box">
                    <div class="insight-title">{_e(r.get('insight', ''))}</div>
                    <div class="insight-desc">{_e(r.get('desc', ''))}</div>
                </div>
            </div>"""
        return f'<div class="data-insight-flow">{rows_html}</div>'

    elif layout == "before_after":
        return f"""<div class="before-after">
            <div class="ba-panel before">
                <div class="ba-year">{_e(content.get('before_label', 'AS-IS'))}</div>
                <div class="ba-title">{_e(content.get('before_title', ''))}</div>
                <div class="body">{_render_text(content.get('before_body', ''))}</div>
            </div>
            <div class="ba-arrow"></div>
            <div class="ba-panel after">
                <div class="ba-year">{_e(content.get('after_label', 'TO-BE'))}</div>
                <div class="ba-title">{_e(content.get('after_title', ''))}</div>
                <div class="body">{_render_text(content.get('after_body', ''))}</div>
            </div>
        </div>"""

    elif layout == "venn_3":
        circles = content.get("circles", [])
        circles_html = ""
        for c in circles:
            circles_html += f'<div class="venn-circle">{_e(c)}</div>'
        center = content.get("center", "")
        center_html = f'<div class="venn-center-label">{_e(center)}</div>' if center else ""
        return f'<div class="venn-3">{circles_html}{center_html}</div>'

    elif layout == "step_cards":
        steps = content.get("steps", [])
        cards_html = ""
        for i, s in enumerate(steps):
            cards_html += f"""<div class="step-card">
                <div class="step-image">{_e(s.get('image', f'이미지 영역'))}</div>
                <div class="step-label">STEP {i+1}</div>
                <div class="step-body">
                    <div class="step-title">{_e(s.get('title', ''))}</div>
                    <div class="step-desc">{_e(s.get('desc', ''))}</div>
                </div>
            </div>"""
        return f'<div class="step-cards-3">{cards_html}</div>'

    elif layout == "foundation_blocks":
        blocks = content.get("blocks", [])
        blocks_html = ""
        for b in blocks:
            blocks_html += f'<div class="foundation-block">{_e(b)}</div>'
        return f'<div class="foundation-blocks">{blocks_html}</div>'

    elif layout == "icon_dashboard":
        icons = content.get("icons", [])
        icons_html = ""
        for ic in icons:
            icons_html += f"""<div class="icon-item">
                <div class="icon-badge">{ic.get('icon', '📌')}</div>
                <div class="icon-label">{_e(ic.get('label', ''))}</div>
            </div>"""
        return f'<div class="icon-dashboard">{icons_html}</div>'

    elif layout == "convergence":
        inputs = content.get("inputs", [])
        inputs_html = "".join(f'<div class="convergence-input">{_e(i)}</div>' for i in inputs)
        output_text = content.get("output", "")
        result_text = content.get("result", "")
        return f"""<div class="convergence">
            <div class="convergence-inputs">{inputs_html}</div>
            <div class="convergence-arrow">▼</div>
            <div class="convergence-output"><div class="body">{_e(output_text)}</div></div>
            <div class="convergence-arrow">▼</div>
            <div class="convergence-result">{_e(result_text)}</div>
        </div>"""

    elif layout == "bento_grid":
        items = content.get("items", [])
        items_html = ""
        for item in items:
            items_html += f"""<div class="bento-card">
                <div class="bento-title">{_e(item.get('title', ''))}</div>
                <div class="bento-desc">{_e(item.get('desc', ''))}</div>
            </div>"""
        return f'<div class="bento-grid-2x2">{items_html}</div>'

    elif layout == "bento_grid_asym":
        main_item = content.get("main", {})
        sub_items = content.get("subs", [])
        subs_html = ""
        for s in sub_items:
            subs_html += f"""<div class="bento-card-small">
                <div class="bento-title">{_e(s.get('title', ''))}</div>
                <div class="bento-desc">{_e(s.get('desc', ''))}</div>
            </div>"""
        return f"""<div class="bento-grid-asym">
            <div class="bento-card-wide">
                <div class="bento-title">{_e(main_item.get('title', ''))}</div>
                <div class="bento-desc">{_e(main_item.get('desc', ''))}</div>
            </div>
            {subs_html}
        </div>"""

    elif layout == "h_timeline":
        nodes = content.get("nodes", [])
        nodes_html = ""
        for n in nodes:
            nodes_html += f"""<div class="timeline-node">
                <div class="timeline-dot"></div>
                <div class="tl-date">{_e(n.get('date', ''))}</div>
                <div class="tl-title">{_e(n.get('title', ''))}</div>
                <div class="tl-desc">{_e(n.get('desc', ''))}</div>
            </div>"""
        return f'<div class="h-timeline">{nodes_html}</div>'

    elif layout == "lr_comparison":
        left = content.get("left", {})
        right = content.get("right", {})
        return f"""<div class="lr-comparison">
            <div class="lr-panel">
                <div class="lr-header">{_e(left.get('title', ''))}</div>
                <div class="body">{_render_text(left.get('items', []))}</div>
            </div>
            <div class="lr-divider"><div class="vs-badge">VS</div></div>
            <div class="lr-panel">
                <div class="lr-header">{_e(right.get('title', ''))}</div>
                <div class="body">{_render_text(right.get('items', []))}</div>
            </div>
        </div>"""

    elif layout == "flowchart_3":
        steps = content.get("steps", [])
        flow_html = ""
        for i, s in enumerate(steps):
            if i > 0:
                flow_html += '<div class="flow-arrow-v2"></div>'
            flow_html += f"""<div class="flow-card">
                <div class="flow-step">STEP {i+1}</div>
                <div class="flow-title">{_e(s.get('title', ''))}</div>
                <div class="flow-desc">{_e(s.get('desc', ''))}</div>
            </div>"""
        return f'<div class="flowchart-3">{flow_html}</div>'

    # === v3.0 추가 레이아웃 ===

    elif layout == "swot":
        s = content.get("strengths", content.get("S", ""))
        w = content.get("weaknesses", content.get("W", ""))
        o = content.get("opportunities", content.get("O", ""))
        t = content.get("threats", content.get("T", ""))
        return f"""<div class="swot-grid">
            <div class="swot-cell strength"><div class="swot-label" style="color:var(--teal)">Strengths</div><div class="swot-items">{_render_text(s)}</div></div>
            <div class="swot-cell weakness"><div class="swot-label" style="color:var(--accent)">Weaknesses</div><div class="swot-items">{_render_text(w)}</div></div>
            <div class="swot-cell opportunity"><div class="swot-label" style="color:var(--secondary)">Opportunities</div><div class="swot-items">{_render_text(o)}</div></div>
            <div class="swot-cell threat"><div class="swot-label" style="color:var(--primary)">Threats</div><div class="swot-items">{_render_text(t)}</div></div>
        </div>"""

    elif layout == "radar_chart":
        axes = content.get("axes", [])
        legend_html = ""
        for i, ax in enumerate(axes):
            legend_html += f"""<div class="radar-legend-item">
                <div class="dot"></div>
                <div class="rl-label">{_e(ax.get('label', ''))}</div>
                <div class="rl-value">{_e(str(ax.get('value', '')))}</div>
            </div>"""
        return f"""<div class="radar-container">
            <div class="radar-chart">
                <div class="radar-bg"></div><div class="radar-bg inner"></div><div class="radar-bg core"></div>
            </div>
            <div class="radar-legend">{legend_html}</div>
        </div>"""

    elif layout == "gauge":
        gauges = content.get("gauges", content.get("kpis", []))
        g_html = ""
        for g in gauges:
            val = g.get("value", 0)
            pct = g.get("percent", val if isinstance(val, (int, float)) else 75)
            circumference = 2 * 3.14159 * 65
            offset = circumference * (1 - float(pct) / 100)
            g_html += f"""<div class="gauge-item">
                <div class="gauge-ring">
                    <svg viewBox="0 0 160 160"><circle class="gauge-track" cx="80" cy="80" r="65"/><circle class="gauge-fill" cx="80" cy="80" r="65" stroke-dasharray="{circumference:.0f}" stroke-dashoffset="{offset:.0f}"/></svg>
                    <div class="gauge-text">{_e(str(g.get('display', pct)))}{_e(g.get('unit', '%'))}</div>
                </div>
                <div class="gauge-label">{_e(g.get('label', ''))}</div>
            </div>"""
        return f'<div class="gauge-grid">{g_html}</div>'

    elif layout == "staircase":
        steps = content.get("steps", content.get("stages", []))
        s_html = ""
        total = len(steps)
        for i, step in enumerate(steps):
            height = 60 + (i + 1) * (300 // max(total, 1))
            s_html += f"""<div class="stair-step">
                <div class="stair-block" style="height:{height}px;opacity:{0.5 + 0.5*(i+1)/total}">
                    <div class="stair-num">{i+1}</div>
                    <div class="stair-title">{_e(step.get('title', ''))}</div>
                </div>
                <div class="stair-desc">{_e(step.get('desc', ''))}</div>
            </div>"""
        return f'<div class="staircase">{s_html}</div>'

    elif layout == "donut_cluster":
        donuts = content.get("donuts", content.get("metrics", []))
        d_html = ""
        for d in donuts:
            pct = d.get("percent", 50)
            circumference = 2 * 3.14159 * 55
            offset = circumference * (1 - float(pct) / 100)
            d_html += f"""<div class="donut-item">
                <div class="donut-ring">
                    <svg viewBox="0 0 140 140"><circle class="donut-track" cx="70" cy="70" r="55"/><circle class="donut-fill" cx="70" cy="70" r="55" stroke-dasharray="{circumference:.0f}" stroke-dashoffset="{offset:.0f}"/></svg>
                    <div class="donut-text">{_e(str(pct))}%</div>
                </div>
                <div class="donut-label">{_e(d.get('label', ''))}</div>
            </div>"""
        return f'<div class="donut-cluster">{d_html}</div>'

    elif layout == "swimlane":
        lanes = content.get("lanes", [])
        l_html = ""
        for lane in lanes:
            tasks_html = ""
            for task in lane.get("tasks", []):
                tasks_html += f'<div class="swim-task">{_e(task)}</div>'
            l_html += f"""<div class="swim-row">
                <div class="swim-lane-label">{_e(lane.get('label', ''))}</div>
                <div class="swim-lane-content">{tasks_html}</div>
            </div>"""
        return f'<div class="swimlane">{l_html}</div>'

    elif layout == "heatmap":
        headers = content.get("headers", [])
        rows = content.get("rows", [])
        th_html = "<th></th>" + "".join(f"<th>{_e(h)}</th>" for h in headers)
        tr_html = ""
        for row in rows:
            label = row.get("label", "")
            cells = row.get("cells", [])
            td_html = f"<td><strong>{_e(label)}</strong></td>"
            for cell in cells:
                level = cell.get("level", "mid")
                td_html += f'<td class="{level}">{_e(cell.get("value", ""))}</td>'
            tr_html += f"<tr>{td_html}</tr>"
        return f'<div class="heatmap"><table><thead><tr>{th_html}</tr></thead><tbody>{tr_html}</tbody></table></div>'

    elif layout == "concentric_rings":
        rings = content.get("rings", [])
        ring_html = ""
        sizes = ["outer", "middle", "inner"]
        for i, ring in enumerate(rings[:3]):
            cls = sizes[i] if i < 3 else "inner"
            ring_html += f"""<div class="ring {cls}">
                <div class="ring-label">{_e(ring.get('label', ''))}</div>
                <div class="ring-value">{_e(ring.get('value', ''))}</div>
                <div class="ring-desc">{_e(ring.get('desc', ''))}</div>
            </div>"""
        return f'<div class="concentric"><div class="ring-container">{ring_html}</div></div>'

    elif layout == "zigzag":
        steps = content.get("steps", [])
        z_html = ""
        for i, step in enumerate(steps):
            direction = "reverse" if i % 2 == 1 else ""
            z_html += f"""<div class="zigzag-row {direction}">
                <div class="zigzag-num">{i+1}</div>
                <div class="zigzag-content">
                    <div class="zz-title">{_e(step.get('title', ''))}</div>
                    <div class="zz-desc">{_e(step.get('desc', ''))}</div>
                </div>
            </div>"""
            if i < len(steps) - 1:
                z_html += '<div class="zigzag-connector">↓</div>'
        return f'<div class="zigzag-flow">{z_html}</div>'

    elif layout == "card_in_slide":
        icon = content.get("icon", "")
        card_title = content.get("card_title", content.get("title", ""))
        body = content.get("body", "")
        highlight = content.get("highlight", "")
        parts = []
        if icon:
            parts.append(f'<div class="cis-icon">{icon}</div>')
        if card_title:
            parts.append(f'<div class="cis-title">{_e(card_title)}</div>')
        if highlight:
            parts.append(f'<div class="cis-highlight">{_e(highlight)}</div>')
        if body:
            parts.append(f'<div class="cis-body">{_render_text(body)}</div>')
        return f'<div class="card-in-slide"><div class="cis-card">{"".join(parts)}</div></div>'

    elif layout == "screenshot_guide":
        screenshot_url = content.get("screenshot_url", "")
        steps = content.get("steps", [])
        left_html = ""
        if screenshot_url:
            left_html = f'<img src="{_e(screenshot_url)}" style="width:100%; border-radius:8px; border:1px solid var(--light-gray);">'
        else:
            left_html = '<div style="width:100%;height:100%;background:var(--light);border-radius:8px;display:flex;align-items:center;justify-content:center;color:var(--gray);font-size:var(--fs-h2);">Screenshot</div>'
        steps_html = ""
        for s in steps:
            num = s.get("number", "")
            t = s.get("title", "")
            d = s.get("desc", "")
            steps_html += f"""<div class="sg-step">
                <div class="sg-num">{_e(str(num))}</div>
                <div class="sg-content">
                    <div class="sg-title">{_e(t)}</div>
                    <div class="sg-desc">{_e(d)}</div>
                </div>
            </div>"""
        return f"""<div class="screenshot-guide">
            <div class="sg-screenshot">{left_html}</div>
            <div class="sg-steps">{steps_html}</div>
        </div>"""

    elif layout == "numbered_tips":
        tips = content.get("tips", [])
        note = content.get("note", "")
        tips_html = ""
        for tip in tips:
            num = tip.get("number", "")
            t = tip.get("title", "")
            d = tip.get("desc", "")
            tips_html += f"""<div class="nt-tip">
                <div class="nt-num">{_e(str(num))}</div>
                <div class="nt-content">
                    <div class="nt-title">{_e(t)}</div>
                    <div class="nt-desc">{_e(d)}</div>
                </div>
            </div>"""
        note_html = f'<div class="nt-note">{_e(note)}</div>' if note else ""
        return f'<div class="numbered-tips">{tips_html}{note_html}</div>'

    else:
        # Default: title_body
        body = content.get("body", "")
        highlight = content.get("highlight", "")

        parts = []
        if highlight:
            parts.append(f'<div class="highlight">{highlight}</div>')
        if body:
            parts.append(f'<div class="body">{_render_text(body)}</div>')

        bullets = content.get("bullets", [])
        if bullets:
            li_html = "".join(f"<li>{b}</li>" for b in bullets)
            parts.append(f'<ul class="bullet-list">{li_html}</ul>')

        return "\n".join(parts)


def _render_sep(content: dict) -> str:
    """S-E-P (Story-Evidence-Promise) 구조 렌더링"""
    story = content.get("story", "")
    evidence = content.get("evidence", [])
    promise = content.get("promise", "")

    if not story and not evidence and not promise:
        return ""

    parts = []
    if story:
        parts.append(f'<div class="sep-story"><span class="sep-tag">S</span>{_e(story)}</div>')
    if evidence:
        if isinstance(evidence, list):
            for ev in evidence:
                if isinstance(ev, dict):
                    text = ev.get("text", "")
                    source = ev.get("source", "")
                    source_html = f' <span class="sep-source">({_e(source)})</span>' if source else ""
                    parts.append(f'<div class="sep-evidence"><span class="sep-tag">E</span>{_e(text)}{source_html}</div>')
                else:
                    parts.append(f'<div class="sep-evidence"><span class="sep-tag">E</span>{_e(str(ev))}</div>')
        else:
            parts.append(f'<div class="sep-evidence"><span class="sep-tag">E</span>{_e(str(evidence))}</div>')
    if promise:
        parts.append(f'<div class="sep-promise"><span class="sep-tag">P</span>{_e(promise)}</div>')

    return f'<div class="sep-block">{"".join(parts)}</div>'


def _e(text) -> str:
    """HTML 이스케이프 (안전한 출력)"""
    if not text:
        return ""
    return str(text).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _render_text(text) -> str:
    """텍스트를 HTML로 변환 (리스트면 불릿 리스트)"""
    if isinstance(text, list):
        items = "".join(f"<li>{t}</li>" for t in text)
        return f'<ul class="bullet-list">{items}</ul>'
    return str(text).replace("\n", "<br>")


def _render_dark_narrative(slide: dict, page_num: int, design: dict = None) -> str:
    """다크 내러티브 슬라이드 (시네마틱 감성)"""
    content = slide.get("content", {})
    text = content.get("text", "")
    highlight = content.get("highlight", "")
    number = content.get("number", "")

    parts = []
    if number:
        parts.append(f'<div class="dn-number">{_e(number)}</div>')
    if text:
        # highlight 키워드를 accent 색상으로 강조
        rendered = _e(text)
        if highlight:
            for h in (highlight if isinstance(highlight, list) else [highlight]):
                rendered = rendered.replace(_e(h), f'<span class="dn-highlight">{_e(h)}</span>')
        parts.append(f'<div class="dn-text">{rendered}</div>')

    return f"""<div class="slide dark-narrative">
    {"".join(parts)}
    <div class="page-number" style="color:var(--gray)">{page_num}</div>
</div>"""


def render_all_slides(slides_json: list, design: dict = None, output_dir: str = "output") -> str:
    """전체 슬라이드를 하나의 HTML로 렌더링"""
    css = generate_css(design)

    slides_html = ""
    for i, slide in enumerate(slides_json):
        slide_html = generate_slide_html(slide, i + 1, design)
        slides_html += f"""
        <div class="slide-wrapper" id="slide-{i+1}">
            {slide_html}
        </div>
        """

    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>제안서 슬라이드 미리보기</title>
<script src="https://cdn.jsdelivr.net/npm/mermaid/dist/mermaid.min.js"></script>
<script src="https://cdn.plot.ly/plotly-2.27.0.min.js"></script>
<style>
{css}

/* Preview mode styles */
body {{
    background: #2d2d2d;
    padding: 40px;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 40px;
}}
.slide-wrapper {{
    box-shadow: 0 8px 32px rgba(0,0,0,0.3);
    border-radius: 4px;
    overflow: hidden;
    transform: scale(0.6);
    transform-origin: top center;
    margin-bottom: -430px;
}}
.slide-nav {{
    position: fixed;
    top: 20px;
    right: 20px;
    background: rgba(0,0,0,0.7);
    color: white;
    padding: 12px 20px;
    border-radius: 8px;
    font-size: 14px;
    z-index: 100;
}}
</style>
</head>
<body>
<div class="slide-nav">총 {len(slides_json)}장</div>
{slides_html}
<script>mermaid.initialize({{startOnLoad: true, theme: 'neutral'}});</script>
</body>
</html>"""


def render_individual_slides(slides_json: list, design: dict = None, output_dir: str = "output") -> list:
    """각 슬라이드를 개별 HTML 파일로 저장"""
    css = generate_css(design)
    os.makedirs(output_dir, exist_ok=True)
    files = []

    for i, slide in enumerate(slides_json):
        slide_html = generate_slide_html(slide, i + 1, design)
        filename = f"slide_{i+1:02d}.html"
        filepath = os.path.join(output_dir, filename)

        full_html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8">
<title>슬라이드 {i+1}</title>
<script src="https://cdn.jsdelivr.net/npm/mermaid/dist/mermaid.min.js"></script>
<script src="https://cdn.plot.ly/plotly-2.27.0.min.js"></script>
<style>
{css}
body {{ margin: 0; }}
</style>
</head>
<body>
{slide_html}
<script>mermaid.initialize({{startOnLoad: true, theme: 'neutral'}});</script>
</body>
</html>"""

        with open(filepath, "w", encoding="utf-8") as f:
            f.write(full_html)
        files.append(filepath)

    return files


def main():
    """CLI 실행"""
    if len(sys.argv) < 2:
        print("사용법: python html_slide_renderer.py <proposal_slides.json> [--output-dir output/]")
        return

    json_path = sys.argv[1]
    output_dir = "output"

    if "--output-dir" in sys.argv:
        idx = sys.argv.index("--output-dir")
        output_dir = sys.argv[idx + 1]

    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    # slides 배열 또는 parts[].slides 구조 모두 지원
    if isinstance(data, list):
        slides = data
    elif "slides" in data:
        slides = data["slides"]
    elif "parts" in data:
        slides = []
        for part in data["parts"]:
            slides.extend(part.get("slides", []))
    else:
        slides = []

    # 디자인 커스텀 (JSON에 포함된 경우)
    design = data.get("design", None) if isinstance(data, dict) else None

    # 개별 HTML 생성
    print(f"📄 {len(slides)}장 슬라이드 HTML 생성 중...")
    files = render_individual_slides(slides, design, os.path.join(output_dir, "slides"))
    print(f"   → {len(files)}개 파일 생성: {output_dir}/slides/")

    # 통합 미리보기 HTML
    preview_html = render_all_slides(slides, design)
    preview_path = os.path.join(output_dir, "preview.html")
    with open(preview_path, "w", encoding="utf-8") as f:
        f.write(preview_html)
    print(f"   → 미리보기: {preview_path}")

    print("✅ 완료!")


if __name__ == "__main__":
    main()
