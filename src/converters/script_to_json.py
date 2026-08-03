#!/usr/bin/env python3
"""
proposal_script.md → proposal_slides.json 변환기 (v2.0 — SPARK-6 / S-E-P)

SPARK-6 구조의 proposal_script.md를 Gemini 슬라이드 디자인 요청용
JSON v2.0으로 변환합니다.

사용법:
    python3 src/converters/script_to_json.py output/테스트\ XX/proposal_script.md

    # 디자인 노트 추가
    python3 src/converters/script_to_json.py output/테스트\ XX/proposal_script.md \
        --design-note "미니멀 블루톤, 여백 많이, 카드형 디자인 선호"
"""

import json
import re
import sys
import argparse
from pathlib import Path
from typing import Optional


# ============================================================
# 28종 레이아웃 목록 (v2.0)
# ============================================================
VALID_LAYOUTS = {
    # 기본 14종
    "cover", "section_divider", "title_body", "two_column", "three_column",
    "kpi_grid", "flowchart", "timeline", "comparison", "table",
    "quote", "mermaid", "data_chart", "closing",
    # 확장 14종
    "stat_callout", "data_insight_flow", "before_after", "venn_3",
    "step_cards", "foundation_blocks", "icon_dashboard", "convergence",
    "bento_grid", "bento_grid_asym", "h_timeline", "lr_comparison",
    "flowchart_3", "dark_narrative",
    # v3.0 추가 10종
    "swot", "radar_chart", "gauge", "staircase", "donut_cluster",
    "swimlane", "heatmap", "concentric_rings", "zigzag", "card_in_slide",
}


# ============================================================
# 디자인 시스템 상수
# ============================================================
DESIGN_SYSTEM = {
    "brand_colors": {
        "primary": "#002C5F",
        "secondary": "#00AAD2",
        "teal": "#00A19C",
        "accent": "#E63312",
        "dark": "#1A1A1A",
        "light": "#F5F5F5",
        "white": "#FFFFFF",
        "text_primary": "#333333",
        "text_secondary": "#666666",
        "text_light": "#FFFFFF",
    },
    "typography": {
        "family": "Pretendard",
        "scale": {
            "display": 72,
            "h1": 48,
            "h2": 36,
            "h3": 28,
            "body": 18,
            "caption": 14,
        },
        "weights": ["Bold", "SemiBold", "Medium", "Regular"],
    },
    "canvas": {"width": 1920, "height": 1080},
    "style_guide": {
        "card_radius": "12px",
        "shadow": "0 4px 16px rgba(0,0,0,0.08)",
        "margin": {"top": 80, "bottom": 60, "left": 100, "right": 100},
        "content_gap": 40,
    },
}

# ============================================================
# 패턴 라이브러리 (20종 + 차트 6종)
# ============================================================
PATTERN_LIBRARY = {
    "hero_stat": {
        "description": "대형 숫자(48-64pt) 중앙 + 주변 데이터 카드",
        "hint": "large number center with satellite cards",
    },
    "card_grid": {
        "description": "2-4열 카드 그리드 (일관된 radius, shadow)",
        "hint": "uniform card grid with consistent styling",
    },
    "bento_grid": {
        "description": "비대칭 모듈 그리드 (대형+소형 카드 혼합)",
        "hint": "asymmetric bento layout, large card spans 2 cols",
    },
    "comparison": {
        "description": "좌우 2분할 (AS-IS/TO-BE, Before/After)",
        "hint": "split comparison, left=current right=proposed",
    },
    "process_flow": {
        "description": "3-5단계 수평 흐름도 (화살표/커넥터)",
        "hint": "horizontal flow with arrows and step cards",
    },
    "funnel": {
        "description": "상→하 깔때기형 단계 축소",
        "hint": "vertical funnel narrowing top to bottom",
    },
    "pyramid": {
        "description": "계층적 삼각형 구조",
        "hint": "layered pyramid hierarchy",
    },
    "concept_reveal": {
        "description": "다크 배경 + 대형 키워드(56pt+) + 하단 보조 카드",
        "hint": "dark bg, oversized keyword center, supporting cards below",
    },
    "data_dashboard": {
        "description": "KPI 카드 + 차트 + 인사이트 텍스트 조합",
        "hint": "dashboard with metric cards and chart",
    },
    "timeline": {
        "description": "수평 타임라인 + 마일스톤 카드",
        "hint": "horizontal timeline with milestone markers",
    },
    "gantt": {
        "description": "월별/주별 간트 차트",
        "hint": "gantt-style schedule grid",
    },
    "org_chart": {
        "description": "계층형 조직도 (PM → Team → Member)",
        "hint": "hierarchical org tree",
    },
    "table_insight": {
        "description": "데이터 테이블 + 인사이트 하이라이트",
        "hint": "data table with highlighted insight callout",
    },
    "split_visual": {
        "description": "좌 60% 텍스트 + 우 40% 이미지/차트",
        "hint": "text-left visual-right split layout",
    },
    "quote_highlight": {
        "description": "핵심 인용문/메시지 중앙 대형 표시",
        "hint": "centered quote with accent line",
    },
    "matrix_quadrant": {
        "description": "2×2 매트릭스 (우선순위/포지셔닝)",
        "hint": "2x2 quadrant matrix with axis labels",
    },
    "waterfall": {
        "description": "누적 증감 차트 (초기→변동→최종)",
        "hint": "waterfall chart showing incremental changes",
    },
    "radar_profile": {
        "description": "방사형 역량 비교 차트",
        "hint": "radar/spider chart for multi-dimension comparison",
    },
    "gallery": {
        "description": "2×3 또는 3×2 이미지/사례 그리드 + 캡션",
        "hint": "image gallery grid with captions",
    },
    "icon_feature": {
        "description": "아이콘 + 제목 + 설명의 3-4열 카드",
        "hint": "icon-headed feature cards in row",
    },
    # 차트 타입
    "bar_chart": {"description": "세로/가로 막대 차트", "hint": "bar chart"},
    "pie_donut": {"description": "파이/도넛 차트", "hint": "pie or donut chart"},
    "line_trend": {"description": "라인/면적 차트", "hint": "line or area chart"},
    "bubble": {"description": "버블 차트 (3차원 비교)", "hint": "bubble chart"},
    "sankey": {"description": "플로우 다이어그램", "hint": "sankey flow diagram"},
    "heatmap": {"description": "히트맵", "hint": "heatmap grid"},
}

# SPARK-6 감정 동선
EMOTIONAL_ARC = {
    1: "호기심",
    2: "공감",
    3: "확신",
    4: "납득",
    5: "신뢰",
    6: "행동",
}

PART_TITLES = {
    1: "SPARK",
    2: "PROBLEM→OPPORTUNITY",
    3: "SOLUTION",
    4: "EXECUTION",
    5: "PROOF",
    6: "RETURN",
}

# 프로젝트 유형별 목표 비중 (%)
PART_WEIGHTS = {
    "marketing_pr": {1: 8, 2: 15, 3: 15, 4: 35, 5: 17, 6: 10},
    "event": {1: 6, 2: 10, 3: 12, 4: 45, 5: 17, 6: 10},
    "it_system": {1: 5, 2: 15, 3: 15, 4: 35, 5: 20, 6: 10},
    "public": {1: 5, 2: 18, 3: 12, 4: 30, 5: 22, 6: 13},
    "consulting": {1: 6, 2: 18, 3: 18, 4: 25, 5: 20, 6: 13},
}

# 차트 유형 (visual_assets용)
CHART_TYPES = {"bar_chart", "pie_donut", "line_trend", "stacked_bar", "radar", "gauge"}


def parse_metadata(lines: list[str]) -> dict:
    """파일 첫 부분에서 메타데이터 추출"""
    metadata = {
        "project_name": "",
        "client": "",
        "type": "general",
        "budget": "",
        "period": "",
        "concept": "",
    }

    for line in lines[:5]:
        if line.startswith("# "):
            raw = line[2:].strip()
            # "프로젝트명 제안서 스크립트" → "프로젝트명"
            if "제안서 스크립트" in raw:
                raw = raw.replace("제안서 스크립트", "").strip()
            metadata["project_name"] = raw
            break

    for line in lines[:10]:
        if line.startswith(">"):
            parts = line[1:].strip().split("|")
            for part in parts:
                part = part.strip()
                if "발주처" in part:
                    metadata["client"] = part.split(":", 1)[1].strip()
                elif "유형" in part:
                    metadata["type"] = part.split(":", 1)[1].strip()
                elif "예산" in part:
                    metadata["budget"] = part.split(":", 1)[1].strip()
                elif "기간" in part:
                    metadata["period"] = part.split(":", 1)[1].strip()
            break

    # 컨셉 추출
    for i, line in enumerate(lines):
        if "### 컨셉" in line:
            for j in range(i + 1, min(i + 5, len(lines))):
                if lines[j].strip().startswith(">"):
                    metadata["concept"] = lines[j].strip().lstrip("> ").strip('"\'')
                    break
            break

    return metadata


def parse_win_themes(lines: list[str]) -> list[dict]:
    """Win Themes 테이블 파싱 (v2.0: id, name, pain_point, solution)"""
    themes = []
    in_table = False
    header_passed = False

    for line in lines:
        if "Win Theme" in line and ("###" in line or "## " in line):
            in_table = True
            continue
        if in_table:
            if line.startswith("|") and "---" in line:
                header_passed = True
                continue
            if header_passed and line.startswith("|"):
                cols = [c.strip() for c in line.split("|")[1:-1]]
                if len(cols) >= 4:
                    themes.append({
                        "id": cols[0],
                        "name": cols[1],
                        "pain_point": cols[2],
                        "solution": cols[3],
                    })
                elif len(cols) >= 3:
                    themes.append({
                        "id": cols[0],
                        "name": cols[1],
                        "pain_point": cols[2],
                        "solution": "",
                    })
            elif header_passed and not line.startswith("|") and line.strip():
                break

    return themes


def parse_kpis(lines: list[str]) -> list[dict]:
    """KPI 테이블 파싱 (v2.0: metric, target, basis, source)"""
    kpis = []
    in_table = False
    header_passed = False

    for line in lines:
        if "KPI" in line and ("###" in line or "## " in line):
            in_table = True
            continue
        if in_table:
            if line.startswith("|") and "---" in line:
                header_passed = True
                continue
            if header_passed and line.startswith("|"):
                cols = [c.strip() for c in line.split("|")[1:-1]]
                if len(cols) >= 4:
                    kpis.append({
                        "metric": cols[0],
                        "target": cols[1],
                        "basis": cols[2],
                        "source": cols[3],
                    })
                elif len(cols) >= 3:
                    kpis.append({
                        "metric": cols[0],
                        "target": cols[1],
                        "basis": cols[2],
                        "source": "",
                    })
            elif header_passed and not line.startswith("|") and line.strip():
                break

    return kpis


def extract_pattern_hints(visual_intent: str) -> list[str]:
    """시각 의도에서 [패턴명] 태그 추출"""
    return re.findall(r"\[(\w+)\]", visual_intent)


def build_design_intent(slide: dict) -> dict:
    """슬라이드에서 design_intent 블록 생성"""
    visual_intent = slide.get("visual_intent", "")
    mood = slide.get("mood", "white, 깔끔한")

    # 패턴 힌트 추출
    pattern_hints = extract_pattern_hints(visual_intent)
    layout_hint = pattern_hints[0] if pattern_hints else ""

    # reference_pattern (영어 힌트)
    reference = ""
    if layout_hint and layout_hint in PATTERN_LIBRARY:
        reference = PATTERN_LIBRARY[layout_hint]["hint"]

    # focal_point: 시각 의도에서 [패턴명] 제거한 자연어 부분
    focal = re.sub(r"\[[\w+\s]*\]", "", visual_intent).strip().rstrip(",").strip()

    return {
        "mood": mood,
        "layout_hint": layout_hint,
        "focal_point": focal,
        "supporting_elements": pattern_hints[1:] if len(pattern_hints) > 1 else [],
        "reference_pattern": reference,
    }


def parse_slides(lines: list[str]) -> list[dict]:
    """SPARK-6 Part별 슬라이드 파싱 → JSON v2.0 parts 구조"""
    parts = []
    current_part = None
    current_slide = None
    current_field = None

    for line in lines:
        # Part 헤더: ## Part N: TITLE (N장) — 유연한 매칭
        part_match = re.match(
            r"^##\s+Part\s+(\d+)\s*[:\s]\s*(.+?)(?:\s*[\(（](\d+)\s*장?[\)）])?\s*$", line
        )
        if part_match:
            if current_slide and current_part:
                current_part["slides"].append(_finalize_slide(current_slide))
            if current_part:
                parts.append(current_part)
            part_num = int(part_match.group(1))
            current_part = {
                "part": part_num,
                "title": PART_TITLES.get(part_num, part_match.group(2).strip()),
                "emotion": EMOTIONAL_ARC.get(part_num, ""),
                "slides": [],
            }
            current_slide = None
            current_field = None
            continue

        # Phase 헤더 (하위 호환): ## Phase N: TITLE (N장)
        phase_match = re.match(
            r"^## Phase (\d+):\s*(.+?)(?:\s*\((\d+)장?\))?\s*$", line
        )
        if phase_match:
            if current_slide and current_part:
                current_part["slides"].append(_finalize_slide(current_slide))
            if current_part:
                parts.append(current_part)
            phase_num = int(phase_match.group(1))
            current_part = {
                "part": phase_num,
                "title": phase_match.group(2).strip(),
                "emotion": "",
                "slides": [],
            }
            current_slide = None
            current_field = None
            continue

        # 슬라이드 헤더: ### S01. 제목 — 부제 (유연한 구분자)
        slide_match = re.match(r"^###\s+(S\d+)\s*[\.:\s]\s*(.+)$", line)
        if slide_match:
            if current_slide and current_part:
                current_part["slides"].append(_finalize_slide(current_slide))
            slide_id = slide_match.group(1)
            title_part = slide_match.group(2).strip()
            if " — " in title_part:
                title, subtitle = title_part.split(" — ", 1)
            else:
                title, subtitle = title_part, None

            current_slide = {
                "id": slide_id,
                "title": title.strip(),
                "subtitle": subtitle.strip() if subtitle else None,
                "type": "content",
                "action_title": None,
                "purpose": None,
                "win_theme": None,
                "content": {
                    "story": None,
                    "evidence": [],
                    "promise": None,
                    "items": [],
                },
                "visual_intent": "",
                "mood": "white, 깔끔한",
                "bridge": None,
                "research_ref": None,
                "speaker_notes": None,
                # 시각 자료
                "visual_assets": {
                    "images": [],
                    "charts": [],
                    "sources": [],
                },
                # 하위 호환 (Impact-8)
                "layout": None,
                "background": None,
                "visual_elements": [],
            }
            current_field = None
            in_content = False
            continue

        if not current_slide:
            continue

        # 필드 파싱: - **필드명**: 값 (유연: 볼드 대안, 선택적 공백)
        field_match = re.match(r"^-\s+\*\*(.+?)\*\*\s*:\s*(.*)$", line)
        if not field_match:
            # 볼드 없는 형식도 지원: - 필드명: 값
            field_match = re.match(r"^-\s+(Action Title|유형|의도|시각 의도|분위기|Win Theme|Bridge|내용|레이아웃|출처|차트|이미지)\s*:\s*(.*)$", line)
        if field_match:
            field_name = field_match.group(1).strip()
            field_value = field_match.group(2).strip()
            current_field = field_name
            in_content = False

            if field_name == "유형":
                current_slide["type"] = field_value
            elif field_name == "Action Title":
                current_slide["action_title"] = field_value.strip('"\'')
            elif field_name == "의도":
                current_slide["purpose"] = field_value
            elif field_name == "시각 의도":
                current_slide["visual_intent"] = field_value
            elif field_name == "분위기":
                current_slide["mood"] = field_value
            elif field_name == "Win Theme":
                current_slide["win_theme"] = field_value if field_value != "—" else None
            elif field_name == "Bridge":
                current_slide["bridge"] = field_value.strip('"\'')
            elif field_name == "리서치 참조":
                current_slide["research_ref"] = field_value
            elif field_name == "발표자 노트":
                current_slide["speaker_notes"] = field_value
            elif field_name == "Part":
                current_slide["subtitle"] = field_value
            elif field_name == "부제":
                current_slide["subtitle"] = field_value
            elif field_name == "내용":
                in_content = True
                current_field = "내용"
                if field_value:
                    current_slide["content"]["items"].append(field_value)
            # 하위 호환 (Impact-8 형식)
            elif field_name == "레이아웃":
                if "|" in field_value:
                    layout_part, bg_part = field_value.split("|", 1)
                    current_slide["layout"] = layout_part.strip()
                    bg_match = re.search(r"배경:\s*(\w+)", bg_part)
                    if bg_match:
                        current_slide["background"] = bg_match.group(1)
                else:
                    current_slide["layout"] = field_value
            elif field_name == "시각 요소":
                current_slide["visual_elements"] = [
                    v.strip() for v in field_value.split("+")
                ]
            elif field_name == "Phase":
                current_slide["subtitle"] = field_value
            elif field_name == "이미지":
                current_slide["visual_assets"]["images"].append(
                    _parse_image_field(field_value)
                )
            elif field_name == "차트":
                current_slide["visual_assets"]["charts"].append(
                    _parse_chart_field(field_value)
                )
            elif field_name == "출처":
                current_slide["visual_assets"]["sources"].append(
                    _parse_source_field(field_value)
                )
            continue

        # S-E-P 내용 파싱 (유연: 볼드, 다양한 들여쓰기)
        sep_match = re.match(r"^\s+-\s+\*{0,2}(Story|Evidence|Promise)\*{0,2}\s*:\s*(.+)$", line)
        if sep_match:
            key = sep_match.group(1).lower()
            value = sep_match.group(2).strip()
            if key == "story":
                current_slide["content"]["story"] = value
            elif key == "evidence":
                # Evidence에서 출처 분리: "데이터 (출처)" 또는 "데이터"
                # 출처 판별: 연도(20XX), URL, 기관명 키워드 포함 시에만 출처로 분리
                source_match = re.match(r"^(.+?)\s*\(([^)]+)\)\s*$", value)
                source_keywords = ["20", "통계", "보고서", "연구", "조사",
                                   "http", ".kr", ".com", "기관", "센터",
                                   "협회", "부", "청", "원", "재단"]
                if source_match and any(kw in source_match.group(2) for kw in source_keywords):
                    current_slide["content"]["evidence"].append({
                        "text": source_match.group(1).strip(),
                        "source": source_match.group(2).strip(),
                    })
                else:
                    current_slide["content"]["evidence"].append({
                        "text": value,
                        "source": "",
                    })
            elif key == "promise":
                current_slide["content"]["promise"] = value
            continue

        # C-E-I 하위 호환
        cei_match = re.match(r"^\s+- (Claim|Evidence|Impact):\s*(.+)$", line)
        if cei_match:
            key = cei_match.group(1)
            value = cei_match.group(2).strip()
            if key == "Claim":
                current_slide["content"]["story"] = value
            elif key == "Evidence":
                source_match = re.match(r"^(.+?)\s*\(([^)]+)\)\s*$", value)
                if source_match:
                    current_slide["content"]["evidence"].append({
                        "text": source_match.group(1).strip(),
                        "source": source_match.group(2).strip(),
                    })
                else:
                    current_slide["content"]["evidence"].append({
                        "text": value,
                        "source": "",
                    })
            elif key == "Impact":
                current_slide["content"]["promise"] = value
            continue

        # 내용 하위 항목
        sub_item = re.match(r"^\s+- (.+)$", line)
        if sub_item and current_field == "내용":
            item_text = sub_item.group(1).strip()
            # Col/항목 형태도 items에 추가
            current_slide["content"]["items"].append(item_text)
            continue

    # 마지막 슬라이드/파트 추가
    if current_slide and current_part:
        current_part["slides"].append(_finalize_slide(current_slide))
    if current_part:
        parts.append(current_part)

    return parts


def _finalize_slide(slide: dict) -> dict:
    """슬라이드를 JSON v2.0 형식으로 최종 정리"""
    # design_intent 생성
    design_intent = build_design_intent(slide)

    # 하위 호환: 시각 의도가 없으면 레이아웃+배경에서 변환
    if not slide.get("visual_intent") and slide.get("layout"):
        design_intent["mood"] = _convert_bg_to_mood(slide.get("background", "white"))
        design_intent["focal_point"] = slide.get("layout", "")
        if slide.get("visual_elements"):
            design_intent["supporting_elements"] = slide["visual_elements"]

    # Evidence가 비어있으면 items에서 추출 시도하지 않음 (빈 배열 유지)

    result = {
        "id": slide["id"],
        "type": slide["type"],
        "action_title": slide["action_title"],
        "purpose": slide["purpose"],
        "win_theme": slide["win_theme"],
        "content": {
            "story": slide["content"]["story"],
            "evidence": slide["content"]["evidence"],
            "promise": slide["content"]["promise"],
        },
        "design_intent": design_intent,
    }

    # items가 있으면 content에 포함
    if slide["content"]["items"]:
        result["content"]["items"] = slide["content"]["items"]

    # 시각 자료
    va = slide.get("visual_assets", {})
    has_assets = (
        va.get("images") or va.get("charts") or va.get("sources")
    )
    if has_assets:
        result["visual_assets"] = {}
        if va.get("images"):
            result["visual_assets"]["images"] = va["images"]
        if va.get("charts"):
            result["visual_assets"]["charts"] = va["charts"]
        if va.get("sources"):
            result["visual_assets"]["sources"] = va["sources"]

    # 선택 필드
    if slide.get("bridge"):
        result["bridge"] = slide["bridge"]
    if slide.get("research_ref"):
        result["research_ref"] = slide["research_ref"]
    if slide.get("speaker_notes"):
        result["speaker_notes"] = slide["speaker_notes"]

    return result


def _convert_bg_to_mood(bg: str) -> str:
    """기존 배경색 → 분위기 변환 (하위 호환)"""
    mapping = {
        "dark": "dark, 임팩트",
        "white": "white, 깔끔한",
        "light": "light, 부드러운",
        "gradient": "gradient, 프리미엄",
    }
    return mapping.get(bg, "white, 깔끔한")


def _parse_image_field(value: str) -> dict:
    """이미지 필드 파싱: 설명 | 크기: half | 출처: 출처"""
    parts = [p.strip() for p in value.split("|")]
    image = {"description": parts[0], "size": "half", "source": "", "url": None}
    for part in parts[1:]:
        if part.startswith("크기:"):
            image["size"] = part.split(":", 1)[1].strip()
        elif part.startswith("출처:"):
            image["source"] = part.split(":", 1)[1].strip()
        elif part.startswith("URL:") or part.startswith("url:"):
            image["url"] = part.split(":", 1)[1].strip()
    return image


def _parse_chart_field(value: str) -> dict:
    """차트 필드 파싱: 유형 | 데이터: {JSON} | 단위: 조원 | 색상: primary"""
    parts = [p.strip() for p in value.split("|")]
    chart = {
        "type": parts[0] if parts else "bar_chart",
        "data": {},
        "unit": "",
        "color": "primary",
        "title": None,
        "direction": "vertical",
    }
    for part in parts[1:]:
        if part.startswith("데이터:"):
            data_str = part.split(":", 1)[1].strip()
            try:
                chart["data"] = json.loads(data_str)
            except json.JSONDecodeError:
                chart["data"] = {"raw": data_str}
        elif part.startswith("단위:"):
            chart["unit"] = part.split(":", 1)[1].strip()
        elif part.startswith("색상:"):
            chart["color"] = part.split(":", 1)[1].strip()
        elif part.startswith("제목:"):
            chart["title"] = part.split(":", 1)[1].strip()
        elif part.startswith("방향:"):
            chart["direction"] = part.split(":", 1)[1].strip()
    return chart


def _parse_source_field(value: str) -> dict:
    """출처 필드 파싱: 기관명, 자료명, 날짜"""
    source = {"text": value, "url": None}
    # URL이 포함된 경우 분리
    url_match = re.search(r"(https?://\S+)", value)
    if url_match:
        source["url"] = url_match.group(1)
        source["text"] = value.replace(url_match.group(1), "").strip().rstrip(",").strip()
    return source


def validate_parsing(parts: list[dict]) -> list[str]:
    """파싱 결과 사전 검증 — 조기 경고"""
    errors = []
    if not parts:
        errors.append("CRITICAL: Part가 하나도 파싱되지 않았습니다. 스크립트 형식을 확인하세요.")
        return errors

    total_slides = sum(len(p.get("slides", [])) for p in parts)
    if total_slides == 0:
        errors.append("CRITICAL: 슬라이드가 하나도 파싱되지 않았습니다.")
    elif total_slides < 10:
        errors.append(f"WARNING: {total_slides}개 슬라이드만 파싱됨 (40개 이상 예상)")

    # S-E-P 비어있는 비율 체크
    empty_count = 0
    for part in parts:
        for slide in part.get("slides", []):
            content = slide.get("content", {})
            if not content.get("story") and not content.get("evidence"):
                empty_count += 1

    if total_slides > 0 and empty_count > total_slides * 0.5:
        errors.append(
            f"WARNING: {empty_count}/{total_slides} 슬라이드에 S-E-P 내용이 비어있음 "
            f"(파싱 오류 가능성)"
        )

    return errors


def parse_viz_strategy(viz_path: str) -> dict[str, dict]:
    """visualization_strategy.md 파싱 → slide_id별 권장 layout 매핑

    기대하는 테이블 형식:
    | 슬라이드 | 콘텐츠 유형 | 권장 layout | 도식 유형 | 텍스트:도식 | 디자인 참조 |
    |---------|-----------|-----------|---------|----------|----------|
    | S03     | 수치 강조   | stat_callout | 대형 수치 카드 | 20:80 | ... |
    """
    path = Path(viz_path)
    if not path.exists():
        print(f"⚠️  visualization_strategy.md 파일을 찾을 수 없습니다: {viz_path}")
        return {}

    text = path.read_text(encoding="utf-8")
    lines = text.split("\n")
    strategy = {}
    in_table = False
    header_passed = False

    for line in lines:
        if line.startswith("|") and "슬라이드" in line and "layout" in line.lower():
            in_table = True
            continue
        if in_table:
            if line.startswith("|") and "---" in line:
                header_passed = True
                continue
            if header_passed and line.startswith("|"):
                cols = [c.strip() for c in line.split("|")[1:-1]]
                if len(cols) >= 3:
                    slide_id = cols[0].strip()
                    recommended_layout = cols[2].strip()
                    # 유효한 레이아웃인지 확인
                    if recommended_layout in VALID_LAYOUTS:
                        entry = {"layout": recommended_layout}
                        if len(cols) >= 4:
                            entry["diagram_type"] = cols[3].strip()
                        if len(cols) >= 5:
                            entry["ratio"] = cols[4].strip()
                        if len(cols) >= 6:
                            entry["design_ref"] = cols[5].strip()
                        strategy[slide_id] = entry
                    else:
                        print(f"⚠️  {slide_id}: 유효하지 않은 layout '{recommended_layout}' → 무시")
            elif header_passed and not line.startswith("|") and line.strip():
                # 테이블 끝
                if not line.startswith("#"):
                    break

    if strategy:
        print(f"✅ 도식화 전략 로드: {len(strategy)}개 슬라이드에 권장 layout 적용")
    return strategy


def parse_design_analysis(design_path: str) -> dict:
    """design_analysis.md에서 커스텀 컬러 팔레트 추출

    컬러 테이블 형식:
    | 역할 | 색상 코드 | 용도 |
    |------|---------|------|
    | Primary | #XXXXXX | ... |
    """
    path = Path(design_path)
    if not path.exists():
        print(f"⚠️  design_analysis.md 파일을 찾을 수 없습니다: {design_path}")
        return {}

    text = path.read_text(encoding="utf-8")
    lines = text.split("\n")
    colors = {}
    in_color_table = False
    header_passed = False

    for line in lines:
        if "컬러 팔레트" in line and "#" in line:
            in_color_table = True
            header_passed = False
            continue
        if in_color_table:
            if line.startswith("|") and "---" in line:
                header_passed = True
                continue
            if header_passed and line.startswith("|"):
                cols = [c.strip() for c in line.split("|")[1:-1]]
                if len(cols) >= 2:
                    role = cols[0].strip().lower()
                    color_code = cols[1].strip()
                    if color_code.startswith("#") and len(color_code) in (4, 7):
                        colors[role] = color_code
            elif header_passed and not line.startswith("|") and line.strip():
                break

    if colors:
        print(f"✅ 디자인 분석 로드: 커스텀 컬러 {len(colors)}개 적용")
    return {"colors": colors}


def validate_json(data: dict) -> list[dict]:
    """변환된 JSON의 품질 검증 — 경고 목록 반환"""
    warnings = []

    # 1. 패턴 다양성 검증
    all_patterns = set()
    pattern_counts: dict[str, int] = {}
    for part in data.get("parts", []):
        for slide in part.get("slides", []):
            hint = slide.get("design_intent", {}).get("layout_hint", "")
            if hint:
                all_patterns.add(hint)
                pattern_counts[hint] = pattern_counts.get(hint, 0) + 1

    if len(all_patterns) < 10:
        warnings.append({
            "level": "WARNING",
            "message": f"패턴 다양성 부족: {len(all_patterns)}종 사용 (10종 이상 권장)",
            "detail": f"사용: {', '.join(sorted(all_patterns))}",
        })

    for pattern, count in pattern_counts.items():
        if count > 5:
            warnings.append({
                "level": "WARNING",
                "message": f"패턴 과다 사용: {pattern} {count}회 (5회 이하 권장)",
            })

    # 2. Part 비중 검증
    proj_type = data.get("metadata", {}).get("type", "general")
    target_weights = PART_WEIGHTS.get(proj_type)
    total = data.get("metadata", {}).get("total_slides", 0)
    if target_weights and total > 0:
        for part in data.get("parts", []):
            part_num = part.get("part", 0)
            if part_num not in target_weights:
                continue  # Impact-8 형식 등 미지원 Part는 스킵
            slide_count = len(part.get("slides", []))
            actual_pct = round(slide_count / total * 100)
            target_pct = target_weights.get(part_num, 0)
            if abs(actual_pct - target_pct) > 5:
                warnings.append({
                    "level": "WARNING",
                    "message": (
                        f"Part {part_num} 비중 편차: "
                        f"{actual_pct}% (목표 {target_pct}%, ±5% 초과)"
                    ),
                })

    # 3. Bridge 보존 확인 (Part 1~5 마지막 슬라이드에 bridge 필요)
    for part in data.get("parts", []):
        part_num = part.get("part", 0)
        if 1 <= part_num <= 5:
            slides = part.get("slides", [])
            if slides:
                last = slides[-1]
                if not last.get("bridge"):
                    warnings.append({
                        "level": "WARNING",
                        "message": f"Part {part_num} 마지막 슬라이드에 Bridge 누락",
                    })

    # 4. Evidence 출처 검증
    missing_sources = []
    for part in data.get("parts", []):
        for slide in part.get("slides", []):
            if slide.get("type") != "content":
                continue
            for ev in slide.get("content", {}).get("evidence", []):
                if not ev.get("source"):
                    missing_sources.append(slide.get("id", "?"))
                    break

    if missing_sources:
        warnings.append({
            "level": "WARNING",
            "message": f"Evidence 출처 누락: {', '.join(missing_sources)}",
        })

    # 5. 분위기 리듬: white 5장 연속 검사
    moods = []
    for part in data.get("parts", []):
        for slide in part.get("slides", []):
            mood = slide.get("design_intent", {}).get("mood", "")
            moods.append(mood)

    consecutive_white = 0
    for i, mood in enumerate(moods):
        if mood.startswith("white"):
            consecutive_white += 1
            if consecutive_white >= 5:
                warnings.append({
                    "level": "WARNING",
                    "message": f"white 분위기 5장 연속 (슬라이드 {i - 3}~{i + 1}번째)",
                })
                break
        else:
            consecutive_white = 0

    return warnings


def parse_summary_stats(lines: list[str]) -> Optional[dict]:
    """요약 통계 테이블 파싱"""
    stats = []
    in_table = False
    header_passed = False

    for line in lines:
        if "요약 통계" in line:
            in_table = True
            continue
        if in_table:
            if line.startswith("|") and "---" in line:
                header_passed = True
                continue
            if header_passed and line.startswith("|"):
                cols = [c.strip() for c in line.split("|")[1:-1]]
                if len(cols) >= 3 and "합계" not in cols[0]:
                    count = cols[1]
                    stats.append({
                        "part": cols[0],
                        "slide_count": int(count) if count.isdigit() else count,
                        "weight": cols[2],
                    })
                elif "합계" in cols[0]:
                    total = cols[1]
                    return {
                        "parts": stats,
                        "total_slides": int(total) if total.isdigit() else total,
                    }

    if stats:
        return {
            "parts": stats,
            "total_slides": sum(
                s["slide_count"]
                for s in stats
                if isinstance(s["slide_count"], int)
            ),
        }
    return None


def convert_script_to_json(
    script_path: str,
    design_note: Optional[str] = None,
    viz_strategy_path: Optional[str] = None,
    design_analysis_path: Optional[str] = None,
) -> dict:
    """proposal_script.md → JSON v2.0 변환

    Args:
        script_path: proposal_script.md 파일 경로
        design_note: Gemini에게 전달할 디자인 노트
        viz_strategy_path: visualization_strategy.md 파일 경로 (Visualizer 출력)
        design_analysis_path: design_analysis.md 파일 경로 (Design Analyzer 출력)
    """

    path = Path(script_path)
    if not path.exists():
        raise FileNotFoundError(f"파일을 찾을 수 없습니다: {script_path}")

    text = path.read_text(encoding="utf-8")
    lines = text.split("\n")

    metadata = parse_metadata(lines)
    win_themes = parse_win_themes(lines)
    kpis = parse_kpis(lines)
    parts = parse_slides(lines)
    summary = parse_summary_stats(lines)

    # visualization_strategy.md 로드
    viz_strategy = {}
    if viz_strategy_path:
        viz_strategy = parse_viz_strategy(viz_strategy_path)

    # design_analysis.md 로드
    design_overrides = {}
    if design_analysis_path:
        design_overrides = parse_design_analysis(design_analysis_path)

    # 도식화 전략을 슬라이드에 적용
    if viz_strategy:
        applied = 0
        for part in parts:
            for slide in part.get("slides", []):
                slide_id = slide.get("id", "")
                if slide_id in viz_strategy:
                    viz = viz_strategy[slide_id]
                    # layout 적용
                    slide["design_intent"]["layout_hint"] = viz["layout"]
                    # reference_pattern 갱신
                    if viz["layout"] in PATTERN_LIBRARY:
                        slide["design_intent"]["reference_pattern"] = (
                            PATTERN_LIBRARY[viz["layout"]]["hint"]
                        )
                    # focal_point에 도식 유형 정보 보강
                    if viz.get("diagram_type"):
                        existing = slide["design_intent"].get("focal_point", "")
                        if existing:
                            slide["design_intent"]["focal_point"] = (
                                f"{existing} — {viz['diagram_type']}"
                            )
                        else:
                            slide["design_intent"]["focal_point"] = viz["diagram_type"]
                    applied += 1
        print(f"   도식화 전략 적용: {applied}/{len(viz_strategy)}개 슬라이드")

    # 디자인 분석의 커스텀 컬러 적용
    design_system = dict(DESIGN_SYSTEM)
    if design_overrides.get("colors"):
        custom_colors = design_overrides["colors"]
        brand = dict(design_system["brand_colors"])
        for role, color in custom_colors.items():
            if role in brand:
                brand[role] = color
        design_system["brand_colors"] = brand

    total_slides = sum(len(p["slides"]) for p in parts)

    result = {
        "version": "2.0",
        "metadata": {
            "project_name": metadata["project_name"],
            "client": metadata["client"],
            "type": metadata["type"],
            "budget": metadata["budget"],
            "period": metadata.get("period", ""),
            "total_slides": total_slides,
            "concept": metadata.get("concept", ""),
            "source_file": str(path.name),
        },
        "strategy": {
            "win_themes": win_themes,
            "kpis": kpis,
            "emotional_arc": [
                EMOTIONAL_ARC.get(i, "") for i in range(1, 7)
            ],
        },
        "design_system": design_system,
        "parts": parts,
        "gemini_instructions": {
            "role": "세계적 수준의 프레젠테이션 디자인 디렉터",
            "output_format": "HTML (1920x1080 section 기반)",
            "design_note": design_note or "",
            "core_rules": [
                "16:9 비율 (1920x1080px) 엄수",
                "Pretendard 폰트만 사용",
                "각 슬라이드를 <section> 태그로 구분",
                "design_intent의 mood에 따라 배경색/톤 결정",
                "layout_hint의 패턴 라이브러리 참조하여 레이아웃 구성",
                "focal_point를 시각적 중심으로 배치",
                "Action Title은 36pt 이상 인사이트 기반 제목",
                "카드/차트에 적절한 그림자(shadow) 적용",
                "white 배경 5장 연속 금지 — mood 리듬 유지",
                "Part 3 Concept Reveal은 반드시 dark 배경 + 56pt+ 대형 키워드",
                "이미지 플레이스홀더는 회색 박스 + [설명] 텍스트",
                "Win Theme 뱃지를 관련 슬라이드에 표시",
            ],
            "pattern_library": PATTERN_LIBRARY,
        },
    }

    if summary:
        result["summary_stats"] = summary

    return result


def main():
    parser = argparse.ArgumentParser(
        description="proposal_script.md → proposal_slides.json (v2.0) 변환"
    )
    parser.add_argument("script_path", help="proposal_script.md 파일 경로")
    parser.add_argument(
        "--output", "-o",
        help="출력 JSON 파일 경로 (기본: 같은 폴더에 proposal_slides.json)",
    )
    parser.add_argument(
        "--design-note", "-d",
        help="Gemini에게 전달할 디자인 노트 (예: '미니멀 블루톤')",
    )
    parser.add_argument(
        "--viz-strategy",
        help="visualization_strategy.md 파일 경로 (Visualizer 출력)",
    )
    parser.add_argument(
        "--design-analysis",
        help="design_analysis.md 파일 경로 (Design Analyzer 출력)",
    )

    args = parser.parse_args()

    result = convert_script_to_json(
        args.script_path,
        args.design_note,
        viz_strategy_path=args.viz_strategy,
        design_analysis_path=args.design_analysis,
    )

    # 파싱 사전 검증
    parsing_errors = validate_parsing(result.get("parts", []))
    if parsing_errors:
        for err in parsing_errors:
            if err.startswith("CRITICAL"):
                print(f"\n❌ {err}")
            else:
                print(f"\n⚠️  {err}")
        # CRITICAL이면 중단
        if any(e.startswith("CRITICAL") for e in parsing_errors):
            print("\n파싱 실패. 스크립트 형식을 확인하세요.")
            sys.exit(1)

    if args.output:
        output_path = Path(args.output)
    else:
        output_path = Path(args.script_path).parent / "proposal_slides.json"

    output_path.write_text(
        json.dumps(result, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    # 결과 요약
    print(f"\n✅ 변환 완료: {output_path}")
    print(f"   버전: v{result['version']}")
    print(f"   프로젝트: {result['metadata']['project_name']}")
    print(f"   발주처: {result['metadata']['client']}")
    print(f"   유형: {result['metadata']['type']}")
    print(f"   총 슬라이드: {result['metadata']['total_slides']}장")
    print(f"   Part: {len(result['parts'])}개")
    print(f"   Win Theme: {len(result['strategy']['win_themes'])}개")
    print(f"   KPI: {len(result['strategy']['kpis'])}개")
    if args.design_note:
        print(f"   디자인 노트: {args.design_note}")

    # 시각 자료 통계
    img_count = sum(
        len(s.get("visual_assets", {}).get("images", []))
        for p in result["parts"] for s in p["slides"]
    )
    chart_count = sum(
        len(s.get("visual_assets", {}).get("charts", []))
        for p in result["parts"] for s in p["slides"]
    )
    if img_count or chart_count:
        print(f"   시각 자료: 이미지 {img_count}개, 차트 {chart_count}개")

    # 품질 검증
    validation_warnings = validate_json(result)
    if validation_warnings:
        print(f"\n⚠️  검증 경고 ({len(validation_warnings)}건):")
        for w in validation_warnings:
            print(f"   [{w['level']}] {w['message']}")
            if "detail" in w:
                print(f"            {w['detail']}")
    else:
        print("\n✅ 검증 통과: 경고 없음")

    return output_path


if __name__ == "__main__":
    main()
