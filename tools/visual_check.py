#!/usr/bin/env python3
"""
Stage 2: 시각 레벨 QC — VStack Y좌표 트레이싱 + 레이아웃 분석
PPTX 생성 후 시각적 문제를 검출합니다.

사용법:
  python3 tools/visual_check.py "output/테스트 XX/generate_제안서.py"
"""

import re
import sys
from pathlib import Path

# ═══════════════════════════════════════
# 슬라이드 경계 상수 (인치)
# ═══════════════════════════════════════
CT_Y = 1.1   # 콘텐츠 상단
CT_B = 6.5   # 콘텐츠 하단 (경미한 넘침 경계)
SH = 7.5     # 슬라이드 전체 높이 (치명적 넘침 경계)
GAP = 0.2    # VStack 기본 간격

# 함수별 기본 높이 추정 (인치)
DEFAULT_HEIGHTS = {
    "HIGHLIGHT": 0.8,
    "HIGHLIGHT_SUB": 1.2,
    "COLS": 3.0,
    "GRID": 3.5,
    "COMPARE": 3.0,
    "FLOW": 1.8,
    "TIMELINE": 2.0,
    "KPIS": 1.5,
    "STAT_ROW": 1.1,
    "TABLE": 2.5,
    "BAR_CHART": 2.5,
    "PIE_CHART": 2.5,
    "LINE_CHART": 2.5,
    "PYRAMID": 3.0,
    "MATRIX": 3.5,
    "ORG": 3.0,
    "GANTT_CHART": 3.0,
    "ICON_CARDS": 2.5,
    "IMG_PH": 1.8,
    "METRIC_CARD": 1.3,
    "MT": 1.5,
}


class Issue:
    def __init__(self, level, slide_num, message):
        self.level = level
        self.slide_num = slide_num
        self.message = message

    def __str__(self):
        prefix = {"CRITICAL": "🔴", "WARNING": "🟡", "INFO": "🔵"}
        marker = prefix.get(self.level, "⚪")
        loc = f"슬라이드 {self.slide_num}" if self.slide_num else "전체"
        return f"  {marker} [{self.level:8s}] {loc}: {self.message}"


def analyze_slides(filepath: str) -> list[Issue]:
    path = Path(filepath)
    if not path.exists():
        return [Issue("CRITICAL", None, f"파일이 존재하지 않습니다: {filepath}")]

    code = path.read_text(encoding="utf-8")
    lines = code.split("\n")
    issues: list[Issue] = []

    # ─── 슬라이드 분할 ───
    slides = []
    current_slide = {"start_line": 0, "lines": [], "type": "content"}
    slide_num = 0

    for i, line in enumerate(lines):
        # 새 슬라이드 시작 감지
        if any(fn in line for fn in ["new_slide(", "slide_cover(", "slide_toc(",
                                       "slide_section_divider(", "slide_exec_summary(",
                                       "slide_next_step(", "slide_closing("]):
            if current_slide["lines"]:
                slides.append(current_slide)
            slide_num += 1
            slide_type = "content"
            if "slide_cover(" in line:
                slide_type = "cover"
            elif "slide_section_divider(" in line:
                slide_type = "divider"
            elif "slide_toc(" in line:
                slide_type = "toc"
            elif "slide_closing(" in line:
                slide_type = "closing"
            elif "slide_next_step(" in line:
                slide_type = "next_step"
            elif "slide_exec_summary(" in line:
                slide_type = "exec_summary"
            current_slide = {"start_line": i, "lines": [], "type": slide_type, "num": slide_num}
        current_slide["lines"].append(line)

    if current_slide["lines"]:
        slides.append(current_slide)

    # ─── 1. Y좌표 넘침 분석 (VStack 트레이싱) ───
    for slide in slides:
        if slide["type"] in ("cover", "divider", "toc", "closing", "next_step"):
            continue  # 템플릿 슬라이드는 자체 레이아웃

        slide_code = "\n".join(slide["lines"])
        num = slide.get("num", "?")

        # v.next(h) 호출 추적
        next_calls = re.findall(r'v\.next\(([\d.]+)\)', slide_code)
        if next_calls:
            y = CT_Y
            for h_str in next_calls:
                h = float(h_str)
                bottom = y + h
                if bottom > SH:
                    issues.append(Issue("CRITICAL", num,
                        f'치명적 넘침: y={y:.1f}" + h={h:.1f}" = bottom {bottom:.1f}" > {SH}"'))
                elif bottom > CT_B:
                    issues.append(Issue("WARNING", num,
                        f'경미한 넘침: y={y:.1f}" + h={h:.1f}" = bottom {bottom:.1f}" > {CT_B}"'))
                y += h + GAP

        # Inches() 직접 사용 추적
        inches_y_values = re.findall(r'y\s*=\s*Inches\(([\d.]+)\)', slide_code)
        inches_h_values = re.findall(r'h\s*=\s*Inches\(([\d.]+)\)', slide_code)
        if inches_y_values and inches_h_values:
            max_y = max(float(v) for v in inches_y_values)
            # 마지막 y + 해당 h
            for y_str, h_str in zip(inches_y_values, inches_h_values):
                y_val = float(y_str)
                h_val = float(h_str)
                bottom = y_val + h_val
                if bottom > SH:
                    issues.append(Issue("CRITICAL", num,
                        f'치명적 넘침: Inches({y_str}) + Inches({h_str}) = {bottom:.1f}" > {SH}"'))
                elif bottom > CT_B + 0.5:  # 0.5" 여유
                    issues.append(Issue("WARNING", num,
                        f'넘침 위험: Inches({y_str}) + Inches({h_str}) = {bottom:.1f}"'))

    # ─── 2. Phase별 분량 분석 ───
    phase_slides = {}
    current_phase = "pre"
    phase_count = 0
    for slide in slides:
        slide_code = "\n".join(slide["lines"])
        if "slide_section_divider(" in slide_code:
            current_phase = f"Phase {phase_count}"
            phase_count += 1
            phase_slides[current_phase] = 0
        if current_phase in phase_slides:
            phase_slides[current_phase] += 1

    total = len(slides)
    if total > 0:
        for phase, count in phase_slides.items():
            ratio = count / total * 100
            # Phase 4 (ACTION)은 보통 "Phase 4"
            if "4" in phase and ratio < 25:
                issues.append(Issue("WARNING", None,
                    f'{phase}: {count}장 ({ratio:.0f}%) — ACTION PLAN 비율 낮음 (30%+ 권장)'))
            elif "4" in phase and ratio > 55:
                issues.append(Issue("INFO", None,
                    f'{phase}: {count}장 ({ratio:.0f}%) — ACTION PLAN 비율 높음'))

    issues.append(Issue("INFO", None,
        f'Phase별 분량: {", ".join(f"{p}={c}장" for p, c in phase_slides.items())}'))

    # ─── 3. 레이아웃 다양성 분석 ───
    layout_sequence = []
    for slide in slides:
        slide_code = "\n".join(slide["lines"])
        if slide["type"] != "content":
            layout_sequence.append(slide["type"])
            continue
        # 주요 레이아웃 함수 탐지
        found = []
        for func in ["COLS", "GRID", "COMPARE", "FLOW", "TIMELINE", "TABLE",
                      "KPIS", "STAT_ROW", "HIGHLIGHT", "PYRAMID", "MATRIX",
                      "BAR_CHART", "PIE_CHART", "LINE_CHART", "ORG", "GANTT_CHART",
                      "ICON_CARDS", "METRIC_CARD"]:
            if re.search(rf'\b{func}\s*\(', slide_code):
                found.append(func)
        layout_sequence.append("+".join(found) if found else "empty")

    # 연속 3장 이상 동일 패턴 탐지
    for i in range(len(layout_sequence) - 2):
        if (layout_sequence[i] == layout_sequence[i+1] == layout_sequence[i+2]
            and layout_sequence[i] not in ("cover", "divider", "toc", "closing")):
            issues.append(Issue("INFO", i+1,
                f'슬라이드 {i+1}~{i+3}: 동일 레이아웃 3연속 ({layout_sequence[i]}) — 다양화 권장'))

    # ─── 4. HIGHLIGHT 빈도 분석 ───
    highlight_count = len(re.findall(r'\bHIGHLIGHT\s*\(', code))
    content_slide_count = sum(1 for s in slides if s["type"] == "content")
    if content_slide_count > 0:
        hl_ratio = highlight_count / content_slide_count * 100
        if hl_ratio > 15:
            issues.append(Issue("WARNING", None,
                f'HIGHLIGHT {highlight_count}회/{content_slide_count}장 ({hl_ratio:.0f}%) — '
                f'15% 이하 권장 (시각 단조로움)'))

    # ─── 5. 함수 분포 분석 ───
    func_counts = {}
    for func in ["COLS", "GRID", "COMPARE", "FLOW", "TIMELINE", "TABLE",
                  "KPIS", "STAT_ROW", "HIGHLIGHT", "PYRAMID", "MATRIX",
                  "BAR_CHART", "PIE_CHART", "LINE_CHART", "ORG", "GANTT_CHART",
                  "ICON_CARDS", "METRIC_CARD", "CARD", "QUOTE", "NUMBERED_LIST"]:
        cnt = len(re.findall(rf'\b{func}\s*\(', code))
        if cnt > 0:
            func_counts[func] = cnt
    if func_counts:
        total_calls = sum(func_counts.values())
        top3 = sorted(func_counts.items(), key=lambda x: -x[1])[:3]
        top3_sum = sum(c for _, c in top3)
        if total_calls > 0 and top3_sum / total_calls > 0.5:
            top3_str = ", ".join(f"{f}({c})" for f, c in top3)
            issues.append(Issue("WARNING", None,
                f'상위 3개 함수가 전체의 {top3_sum/total_calls*100:.0f}% — '
                f'다양화 권장 ({top3_str})'))

    # ─── 6. 빈 콘텐츠 슬라이드 탐지 ───
    for slide in slides:
        if slide["type"] != "content":
            continue
        slide_code = "\n".join(slide["lines"])
        has_content = any(
            re.search(rf'\b{func}\s*\(', slide_code)
            for func in ["COLS", "GRID", "COMPARE", "FLOW", "TIMELINE", "TABLE",
                          "KPIS", "STAT_ROW", "HIGHLIGHT", "PYRAMID", "MATRIX",
                          "BAR_CHART", "PIE_CHART", "LINE_CHART", "ORG", "GANTT_CHART",
                          "ICON_CARDS", "METRIC_CARD", "CARD", "MT", "IMG_PH",
                          "QUOTE", "NUMBERED_LIST", "ACCENT_LINE", "DIVIDER",
                          "PROGRESS_BAR", "DONUT_LABEL", "GANTT_CHART"]
        )
        if not has_content:
            issues.append(Issue("WARNING", slide.get("num", "?"),
                '콘텐츠 함수가 없는 슬라이드 — 내용 추가 필요'))

    return issues


def print_report(issues: list[Issue], filepath: str):
    critical = [i for i in issues if i.level == "CRITICAL"]
    warnings = [i for i in issues if i.level == "WARNING"]
    infos = [i for i in issues if i.level == "INFO"]

    print()
    print("═" * 60)
    print(f"  Stage 2: 시각 레벨 QC — {Path(filepath).name}")
    print("═" * 60)

    if critical:
        print("\n  🔴 CRITICAL (렌더링 파손)")
        for issue in critical:
            print(issue)

    if warnings:
        print("\n  🟡 WARNING (시각적 결함)")
        for issue in warnings:
            print(issue)

    if infos:
        print("\n  🔵 INFO (참고)")
        for issue in infos:
            print(issue)

    print()
    print("─" * 60)
    status = "❌ FAIL" if critical else ("⚠️ PASS (경고 있음)" if warnings else "✅ PASS")
    print(f"  결과: {status}")
    print(f"  CRITICAL {len(critical)}건 | WARNING {len(warnings)}건 | INFO {len(infos)}건")
    print("─" * 60)
    print()

    return len(critical) == 0


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("사용법: python3 tools/visual_check.py <generate_제안서.py 경로>")
        sys.exit(1)

    filepath = sys.argv[1]
    issues = analyze_slides(filepath)
    passed = print_report(issues, filepath)
    sys.exit(0 if passed else 1)
