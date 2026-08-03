#!/usr/bin/env python3
"""
Stage 1: 코드 레벨 QC — generate_제안서.py 정적 분석
PPTX 생성 전에 치명적 버그를 사전 탐지합니다.

사용법:
  python3 tools/validate_script.py "output/테스트 XX/generate_제안서.py"
"""

import re
import sys
from pathlib import Path

# ═══════════════════════════════════════
# slide_kit 전체 함수 목록 (30종)
# ═══════════════════════════════════════
ALL_FUNCTIONS = {
    # 컬럼/그리드
    "COLS", "GRID", "ICON_CARDS",
    # 통계/KPI
    "STAT_ROW", "KPIS", "METRIC_CARD",
    # 비교/플로우
    "COMPARE", "FLOW", "TIMELINE",
    # 구조화
    "PYRAMID", "MATRIX", "ORG",
    # 차트
    "BAR_CHART", "PIE_CHART", "LINE_CHART",
    # 테이블/텍스트
    "TABLE", "HIGHLIGHT", "QUOTE", "NUMBERED_LIST",
    # 시각 헬퍼
    "CARD", "IMG_PH", "PROGRESS_BAR", "STEP_ARROW", "DONUT_LABEL", "GANTT_CHART",
    # 슬라이드 템플릿
    "slide_cover", "slide_section_divider", "slide_toc",
    "slide_exec_summary", "slide_next_step", "slide_closing",
}


class Issue:
    def __init__(self, level, line_num, message):
        self.level = level  # CRITICAL, WARNING, INFO
        self.line_num = line_num
        self.message = message

    def __str__(self):
        prefix = {"CRITICAL": "🔴", "WARNING": "🟡", "INFO": "🔵"}
        marker = prefix.get(self.level, "⚪")
        loc = f"L{self.line_num}" if self.line_num else "—"
        return f"  {marker} [{self.level:8s}] {loc:>5s}: {self.message}"


def validate(filepath: str) -> list[Issue]:
    path = Path(filepath)
    if not path.exists():
        return [Issue("CRITICAL", None, f"파일이 존재하지 않습니다: {filepath}")]

    code = path.read_text(encoding="utf-8")
    lines = code.split("\n")
    issues: list[Issue] = []

    # ─── 1. COLS body 타입 검사 (컨텍스트 인식) ───
    # COLS/GRID 호출 내의 body만 검사 (FLOW, TIMELINE, ICON_CARDS 제외)
    # FLOW/TIMELINE/ICON_CARDS의 body/desc는 문자열이 정상
    current_func = None
    paren_depth = 0
    for i, line in enumerate(lines, 1):
        # 함수 호출 시작 감지
        for func in ["COLS", "GRID"]:
            if re.search(rf'\b{func}\s*\(', line):
                current_func = func
                paren_depth = 0
        for func in ["FLOW", "TIMELINE", "ICON_CARDS", "COMPARE", "KPIS",
                      "STAT_ROW", "PYRAMID", "ORG", "MATRIX"]:
            if re.search(rf'\b{func}\s*\(', line):
                current_func = func
                paren_depth = 0

        # 괄호 깊이 추적
        paren_depth += line.count("(") - line.count(")")
        if paren_depth <= 0 and current_func:
            current_func = None
            paren_depth = 0

        # COLS/GRID 내에서만 body 문자열 검사
        if current_func in ("COLS", "GRID"):
            if re.search(r'"body"\s*:\s*"[^"]*\\n', line):
                issues.append(Issue("CRITICAL", i,
                    f'{current_func} body가 문자열입니다 (\\n 포함) → list[str]로 변환 필요'))

    # ─── 2. COLS title \n 검사 (COLS/GRID 내에서만) ───
    current_func = None
    paren_depth = 0
    for i, line in enumerate(lines, 1):
        for func in ["COLS", "GRID"]:
            if re.search(rf'\b{func}\s*\(', line):
                current_func = func
                paren_depth = 0
        for func in ["FLOW", "TIMELINE", "ICON_CARDS", "COMPARE", "KPIS",
                      "STAT_ROW", "PYRAMID", "ORG", "MATRIX"]:
            if re.search(rf'\b{func}\s*\(', line):
                current_func = func
                paren_depth = 0
        paren_depth += line.count("(") - line.count(")")
        if paren_depth <= 0 and current_func:
            current_func = None
            paren_depth = 0

        if current_func in ("COLS",):
            if re.search(r'"title"\s*:\s*"[^"]*\\n', line):
                issues.append(Issue("WARNING", i,
                    'COLS title에 \\n 포함 → 콜론(:) 또는 대시(—)로 교체 권장'))

    # ─── 3. STAT_ROW tuple 검사 ───
    in_stat_row = False
    stat_row_start = 0
    for i, line in enumerate(lines, 1):
        if "STAT_ROW" in line and "(" in line:
            in_stat_row = True
            stat_row_start = i
        if in_stat_row:
            # tuple 패턴: ("값", "라벨")
            if re.search(r'\(\s*"[^"]*"\s*,\s*"[^"]*"\s*\)', line):
                issues.append(Issue("CRITICAL", i,
                    'STAT_ROW items가 tuple입니다 → {"value": ..., "label": ...} dict로 변환 필요'))
            if "]" in line and ")" in line:
                in_stat_row = False

    # ─── 4. for 루프 내 v.next() 중복 호출 ───
    in_for_loop = False
    for_indent = 0
    for i, line in enumerate(lines, 1):
        stripped = line.lstrip()
        indent = len(line) - len(stripped)
        if stripped.startswith("for ") and "enumerate" in stripped:
            in_for_loop = True
            for_indent = indent
        elif in_for_loop:
            if indent <= for_indent and stripped and not stripped.startswith("#"):
                in_for_loop = False
            elif "v.next(" in stripped:
                issues.append(Issue("WARNING", i,
                    'for 루프 내 v.next() 호출 → 루프 밖에서 1회만 호출하세요'))

    # ─── 5. 함수 활용률 ───
    used_functions = set()
    for func in ALL_FUNCTIONS:
        pattern = rf'\b{re.escape(func)}\s*\('
        if re.search(pattern, code):
            used_functions.add(func)

    usage_rate = len(used_functions) / len(ALL_FUNCTIONS) * 100
    unused = ALL_FUNCTIONS - used_functions
    # 주요 미사용 함수만 표시 (슬라이드 템플릿 제외)
    notable_unused = unused - {"slide_cover", "slide_section_divider", "slide_toc",
                                "slide_exec_summary", "slide_next_step", "slide_closing",
                                "STEP_ARROW"}
    issues.append(Issue("INFO", None,
        f'함수 활용률: {len(used_functions)}/{len(ALL_FUNCTIONS)} ({usage_rate:.0f}%)'))
    if notable_unused:
        issues.append(Issue("INFO", None,
            f'미사용 함수: {", ".join(sorted(notable_unused))}'))

    # ─── 6. 슬라이드 수 / Phase 수 ───
    slide_count = code.count("new_slide(")
    # 템플릿 슬라이드도 카운트
    slide_count += code.count("slide_cover(")
    slide_count += code.count("slide_toc(")
    slide_count += code.count("slide_section_divider(")
    slide_count += code.count("slide_exec_summary(")
    slide_count += code.count("slide_next_step(")
    slide_count += code.count("slide_closing(")

    section_count = code.count("slide_section_divider(")
    issues.append(Issue("INFO", None,
        f'총 슬라이드: ~{slide_count}장, 섹션 구분자: {section_count}개'))

    if slide_count < 40:
        issues.append(Issue("WARNING", None,
            f'슬라이드 {slide_count}장 — 40장 미만 (분량 부족 가능)'))
    elif slide_count > 80:
        issues.append(Issue("WARNING", None,
            f'슬라이드 {slide_count}장 — 80장 초과 (분량 과다 가능)'))

    # ─── 7. WIN 딕셔너리 검사 ───
    win_match = re.search(r'WIN\s*=\s*\{([^}]+)\}', code, re.DOTALL)
    if win_match:
        win_keys = re.findall(r'"(\w+)"', win_match.group(1))
        if len(win_keys) < 3:
            issues.append(Issue("WARNING", None,
                f'WIN Theme {len(win_keys)}개 — 3개 권장'))
    else:
        issues.append(Issue("WARNING", None,
            'WIN 딕셔너리가 정의되지 않았습니다'))

    # ─── 8. shadow 일관성 ───
    for i, line in enumerate(lines, 1):
        if re.search(r'COLS\s*\(', line) and "shadow=" not in line:
            # COLS에 shadow 미지정 → 기본값 True, False 권장
            pass  # 너무 많은 노이즈가 될 수 있으므로 생략
        if re.search(r'(COLS|GRID|STAT_ROW)\s*\(.*shadow\s*=\s*True', line):
            if "KPIS" not in line and "ROI" not in lines[max(0, i-5):i].pop() if lines[max(0, i-5):i] else "":
                pass  # 컨텍스트 없이 판단 어려움

    # ─── 9. 하드코딩 검사 ───
    for i, line in enumerate(lines, 1):
        if "RGBColor(" in line:
            issues.append(Issue("WARNING", i,
                'RGBColor 하드코딩 → C["color"] 상수 사용 권장'))
        if "맑은 고딕" in line or "Malgun" in line:
            issues.append(Issue("WARNING", i,
                '폰트 하드코딩 → FONT (Pretendard) 상수 사용'))

    # ─── 11. HIGHLIGHT 예산 검사 ───
    highlight_count = len(re.findall(r'\bHIGHLIGHT\s*\(', code))
    template_count = sum(len(re.findall(rf'\b{f}\s*\(', code))
                         for f in ["slide_cover", "slide_toc", "slide_section_divider",
                                   "slide_exec_summary", "slide_next_step", "slide_closing"])
    content_slides = slide_count - template_count
    if content_slides > 0 and highlight_count > content_slides * 0.15:
        issues.append(Issue("WARNING", None,
            f'HIGHLIGHT {highlight_count}회 — 콘텐츠 슬라이드({content_slides}장)의 '
            f'15% 초과 (단조로움 위험, 최대 {int(content_slides * 0.15)}회 권장)'))

    # ─── 12. 레이아웃 다양성 검사 ───
    content_funcs = {"COLS", "GRID", "FLOW", "COMPARE", "TABLE", "HIGHLIGHT",
                     "KPIS", "STAT_ROW", "ICON_CARDS", "TIMELINE", "PYRAMID",
                     "MATRIX", "QUOTE", "NUMBERED_LIST", "CARD", "BAR_CHART",
                     "PIE_CHART", "LINE_CHART", "GANTT_CHART", "ORG"}
    used_content = {f for f in content_funcs if re.search(rf'\b{f}\s*\(', code)}
    if len(used_content) < 10:
        issues.append(Issue("WARNING", None,
            f'콘텐츠 함수 {len(used_content)}종 — 10종 이상 권장 (다양성 부족)'))

    # ─── 13. 시각 효과 적용 검사 ───
    effects = sum(len(re.findall(rf'\b{f}\s*\(', code))
                  for f in ["add_shadow", "gradient_bg", "gradient_shape",
                            "ACCENT_LINE", "DIVIDER"])
    if effects < 5:
        issues.append(Issue("WARNING", None,
            f'시각 효과 {effects}회 — 5회 이상 권장 (밋밋함 위험)'))

    # ─── 10. import 검사 ───
    if "from src.generators.slide_kit import" not in code:
        issues.append(Issue("CRITICAL", None,
            'slide_kit import가 없습니다'))
    if "sys.path.insert" not in code:
        issues.append(Issue("WARNING", None,
            'sys.path.insert가 없습니다 — import 실패 가능'))

    return issues


def print_report(issues: list[Issue], filepath: str):
    critical = [i for i in issues if i.level == "CRITICAL"]
    warnings = [i for i in issues if i.level == "WARNING"]
    infos = [i for i in issues if i.level == "INFO"]

    print()
    print("═" * 60)
    print(f"  Stage 1: 코드 레벨 QC — {Path(filepath).name}")
    print("═" * 60)

    if critical:
        print("\n  🔴 CRITICAL (즉시 수정 필수)")
        for issue in critical:
            print(issue)

    if warnings:
        print("\n  🟡 WARNING (수정 권장)")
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
        print("사용법: python3 tools/validate_script.py <generate_제안서.py 경로>")
        sys.exit(1)

    filepath = sys.argv[1]
    issues = validate(filepath)
    passed = print_report(issues, filepath)
    sys.exit(0 if passed else 1)
