#!/usr/bin/env python3
"""
slide_kit_html.py — 입찰 제안서 HTML 렌더링 툴킷 v3.6

slide_kit.py의 API를 미러링하되 HTML/CSS로 출력.
각 슬라이드 = <section class="slide"> (1920×1080px, position: relative)
모든 요소 = absolute positioning (slide_kit과 동일한 좌표계)

좌표 변환: slide_kit Inches → px
  px = inches * 144  (1920/13.33 ≈ 144)

Usage:
    from src.generators.slide_kit_html import *
    slides = []
    slides.append(slide_cover("프로젝트명", "발주처"))
    slides.append(slide_section_divider("01", "HOOK", "부제"))
    html = render_presentation(slides, title="제안서")
    save_html(html, "output/proposal.html")
"""

import os
import html as _html

# ═══════════════════════════════════════════════════════════════
#  1. 디자인 상수 (slide_kit.py와 동일)
# ═══════════════════════════════════════════════════════════════

def _darken_hex(hex_color, amount=0.25):
    r, g, b = int(hex_color[1:3], 16), int(hex_color[3:5], 16), int(hex_color[5:7], 16)
    r, g, b = max(0, int(r*(1-amount))), max(0, int(g*(1-amount))), max(0, int(b*(1-amount)))
    return f"#{r:02x}{g:02x}{b:02x}"

def _lighten_hex(hex_color, amount=0.35):
    r, g, b = int(hex_color[1:3], 16), int(hex_color[3:5], 16), int(hex_color[5:7], 16)
    r = min(255, int(r + (255-r)*amount))
    g = min(255, int(g + (255-g)*amount))
    b = min(255, int(b + (255-b)*amount))
    return f"#{r:02x}{g:02x}{b:02x}"

def darken(color, amount=0.25):
    return _darken_hex(color, amount)

def lighten(color, amount=0.35):
    return _lighten_hex(color, amount)

# 컬러 팔레트 (KPR + McKinsey) — HEX 버전
C = {
    "primary":   "#002C5F",
    "secondary": "#00AAD2",
    "teal":      "#00A19C",
    "accent":    "#E63312",
    "dark":      "#212121",
    "light":     "#F5F5F5",
    "white":     "#FFFFFF",
    "gray":      "#757575",
    "lgray":     "#C8C8C8",
    "green":     "#2E7D32",
    "orange":    "#F5A623",
    "gold":      "#C5973E",
}

# 파생 컬러
C["primary_dark"]    = darken(C["primary"], 0.3)
C["primary_light"]   = lighten(C["primary"], 0.85)
C["secondary_dark"]  = darken(C["secondary"], 0.25)
C["secondary_light"] = lighten(C["secondary"], 0.80)
C["teal_light"]      = lighten(C["teal"], 0.80)
C["accent_light"]    = lighten(C["accent"], 0.80)
C["green_light"]     = lighten(C["green"], 0.80)
C["card_bg"]         = "#FAFAFC"
C["card_border"]     = "#E6E8EC"

# 슬라이드 규격 (px, 16:9)
SW = 1920
SH = 1080
ML = 115     # 0.8" * 144
MR = 115
MT_Y = 58   # 0.4" * 144
CW = SW - ML - MR  # ~1690px

# 인치 → px 변환
def _px(inches):
    return round(inches * 144)

# 좌측 여백/콘텐츠 너비 (인치 단위 호환)
ML_IN = 0.8
CW_IN = (SW - ML - MR) / 144  # ≈ 11.74"

# 폰트
FONT = "Pretendard"
FONT_W = {
    "light":    "300", "regular":  "400", "medium":   "500",
    "semibold": "600", "bold":     "700", "black":    "900",
}

# 폰트 사이즈 (pt → px 변환: pt * 1.33)
SZ = {
    "hero": 80, "divider": 53, "action": 27, "subtitle": 21,
    "body": 17, "body_sm": 15, "caption": 13, "source": 11,
}

# 표준 영역 (px)
Z = {
    "tb_y":  0,
    "tb_h":  127,    # 0.88" * 144
    "ct_y":  158,    # 1.1" * 144
    "ct_h":  778,    # 5.4" * 144
    "ct_b":  936,    # 6.5" * 144
    "ft_y":  965,    # 6.7" * 144
    "ft_h":  115,    # 0.8" * 144
}

# 간격 (px)
GAP = 29     # 0.2" * 144
CGAP = 22    # 0.15" * 144

# 그림자 프리셋
SHADOW = {
    "subtle":   "0 1px 3px rgba(0,0,0,0.08)",
    "normal":   "0 2px 6px rgba(0,0,0,0.12)",
    "elevated": "0 4px 12px rgba(0,0,0,0.15)",
    "card":     "0 2px 8px rgba(0,0,0,0.10), 0 0 1px rgba(0,0,0,0.05)",
}

# 그라디언트 프리셋
GRAD = {
    "cover":     lambda: (C["primary_dark"], C["primary"]),
    "closing":   lambda: (C["primary"], darken(C["primary"], 0.15)),
    "highlight": lambda: (C["primary"], C["secondary_dark"]),
    "section":   lambda: (darken(C["dark"], 0.3), C["dark"]),
    "teal":      lambda: (darken(C["teal"], 0.2), C["teal"]),
    "accent":    lambda: (C["accent"], lighten(C["accent"], 0.2)),
}


# ═══════════════════════════════════════════════════════════════
#  2. 유틸리티
# ═══════════════════════════════════════════════════════════════

def _e(text):
    """HTML 이스케이프"""
    return _html.escape(str(text))

def _style(**kw):
    """딕트 → inline style string"""
    parts = []
    for k, v in kw.items():
        prop = k.replace("_", "-")
        if v is not None:
            parts.append(f"{prop}: {v}")
    return "; ".join(parts)

def _div(cls="", style="", content="", tag="div"):
    """HTML div 생성"""
    cls_attr = f' class="{cls}"' if cls else ""
    style_attr = f' style="{style}"' if style else ""
    return f"<{tag}{cls_attr}{style_attr}>{content}</{tag}>"

def _cols_width(n, gap=CGAP):
    """N등분 컬럼 너비 계산 (px)"""
    return (CW - gap * (n - 1)) / n


# ═══════════════════════════════════════════════════════════════
#  3. VStack (자동 Y좌표)
# ═══════════════════════════════════════════════════════════════

class VStack:
    """수직 자동 스택 — Y좌표 자동 계산"""
    def __init__(self, start_y=None):
        self._y = start_y if start_y is not None else Z["ct_y"]

    def next(self, h):
        """현재 Y 반환 후 _y += h + GAP"""
        y = self._y
        self._y += h + GAP
        return y

    def peek(self):
        return self._y

    def skip(self, amount):
        self._y += amount


# ═══════════════════════════════════════════════════════════════
#  4. 기본 도형 / 텍스트
# ═══════════════════════════════════════════════════════════════

def R(x, y, w, h, f=None, lc=None, lw=1, radius=0):
    """직각 사각형"""
    st = _style(
        position="absolute", left=f"{x}px", top=f"{y}px",
        width=f"{w}px", height=f"{h}px",
        background=f if f else "transparent",
        border=f"{lw}px solid {lc}" if lc else "none",
        border_radius=f"{radius}px" if radius else "0",
    )
    return f'<div style="{st}"></div>'

def BOX(x, y, w, h, f, text="", sz=17, tc=None, b=False, radius=0):
    """텍스트 중앙 정렬 박스"""
    tc = tc or C["white"]
    st = _style(
        position="absolute", left=f"{x}px", top=f"{y}px",
        width=f"{w}px", height=f"{h}px",
        background=f, color=tc,
        font_size=f"{sz}px", font_weight="700" if b else "400",
        font_family=FONT, display="flex",
        align_items="center", justify_content="center",
        text_align="center", padding="8px",
        border_radius=f"{radius}px" if radius else "0",
        box_sizing="border-box",
    )
    return f'<div style="{st}">{_e(text)}</div>'

def RBOX(x, y, w, h, f, text="", sz=17, tc=None, b=False, radius=17):
    """라운드 박스"""
    return BOX(x, y, w, h, f, text, sz, tc, b, radius)

def OBOX(x, y, w, h, text="", sz=17, tc=None, b=False, lc=None, radius=0):
    """아웃라인 박스"""
    tc = tc or C["dark"]
    lc = lc or C["primary"]
    st = _style(
        position="absolute", left=f"{x}px", top=f"{y}px",
        width=f"{w}px", height=f"{h}px",
        background="transparent", color=tc,
        border=f"2px solid {lc}",
        font_size=f"{sz}px", font_weight="700" if b else "400",
        font_family=FONT, display="flex",
        align_items="center", justify_content="center",
        text_align="center", padding="8px",
        border_radius=f"{radius}px" if radius else "0",
        box_sizing="border-box",
    )
    return f'<div style="{st}">{_e(text)}</div>'

def ORBOX(x, y, w, h, text="", sz=17, tc=None, b=False, lc=None, radius=17):
    """라운드 아웃라인 박스"""
    return OBOX(x, y, w, h, text, sz, tc, b, lc, radius)

def T(x, y, w, h, text, sz=17, c=None, b=False, al="left", fn=None):
    """단일 스타일 텍스트"""
    c = c or C["dark"]
    fw = fn or FONT_W["regular"]
    st = _style(
        position="absolute", left=f"{x}px", top=f"{y}px",
        width=f"{w}px", height=f"{h}px",
        color=c, font_size=f"{sz}px",
        font_weight=fw if fw in ("300","400","500","600","700","900") else "400",
        font_family=FONT, text_align=al,
        line_height="1.5", overflow="hidden",
    )
    return f'<div style="{st}">{_e(text)}</div>'

def RT(x, y, w, h, parts, al="left"):
    """리치 텍스트 — [(text, size, color, bold), ...]"""
    spans = []
    for text, sz, c, b in parts:
        fw = "700" if b else "400"
        spans.append(f'<span style="font-size:{sz}px; color:{c}; font-weight:{fw}">{_e(text)}</span>')
    st = _style(
        position="absolute", left=f"{x}px", top=f"{y}px",
        width=f"{w}px", height=f"{h}px",
        font_family=FONT, text_align=al, line_height="1.5",
    )
    return f'<div style="{st}">{"".join(spans)}</div>'

def MT(x, y, w, h, lines, sz=17, c=None, b=False, al="left", bul=False):
    """멀티라인 텍스트"""
    c = c or C["dark"]
    items = []
    for ln in lines:
        prefix = "• " if bul else ""
        items.append(f'<div style="margin-bottom:4px">{_e(prefix + ln)}</div>')
    st = _style(
        position="absolute", left=f"{x}px", top=f"{y}px",
        width=f"{w}px", height=f"{h}px",
        color=c, font_size=f"{sz}px",
        font_weight="700" if b else "400",
        font_family=FONT, text_align=al, line_height="1.6",
    )
    return f'<div style="{st}">{"".join(items)}</div>'


# ═══════════════════════════════════════════════════════════════
#  5. 슬라이드 공통 요소
# ═══════════════════════════════════════════════════════════════

def _bg(color):
    """단색 배경 style"""
    return f"background-color: {color};"

def _gradient_bg(c1, c2, angle=180):
    """그라디언트 배경 style"""
    return f"background: linear-gradient({angle}deg, {c1} 0%, {c2} 100%);"

def PN(n):
    """페이지 번호"""
    st = _style(
        position="absolute", right="40px", bottom="25px",
        font_size="12px", color=C["gray"], font_family=FONT,
    )
    return f'<div style="{st}">{n}</div>'

def SRC(text):
    """출처 표기"""
    st = _style(
        position="absolute", left=f"{ML}px", bottom="25px",
        font_size="11px", color=C["gray"], font_family=FONT,
    )
    return f'<div style="{st}">출처: {_e(text)}</div>'

def TB(title, pg=None, src=None):
    """타이틀 바 (슬라이드 헤더)"""
    # 파란 악센트 라인
    accent = f'<div style="position:absolute; left:{ML}px; top:0; width:40px; height:4px; background:{C["primary"]}"></div>'
    # 제목 텍스트
    title_el = f'<div style="position:absolute; left:{ML}px; top:16px; width:{CW}px; font-size:{SZ["action"]}px; font-weight:600; color:{C["dark"]}; font-family:{FONT}">{_e(title)}</div>'
    # 구분선
    line = f'<div style="position:absolute; left:{ML}px; top:{Z["tb_h"]}px; width:{CW}px; height:1px; background:{C["lgray"]}"></div>'
    parts = [accent, title_el, line]
    if pg:
        parts.append(PN(pg))
    if src:
        parts.append(SRC(src))
    return "".join(parts)

def WB(theme_key, win_themes, x=None, y=None, w=None):
    """Win Theme 뱃지"""
    if theme_key not in win_themes:
        return ""
    x = x or ML
    y = y or (Z["ct_b"] + 10)
    w = w or 350
    text = win_themes[theme_key]
    st = _style(
        position="absolute", left=f"{x}px", top=f"{y}px",
        width=f"{w}px", height="32px",
        background=C["teal"], color=C["white"],
        font_size="12px", font_weight="600", font_family=FONT,
        display="flex", align_items="center", justify_content="center",
        border_radius="16px",
    )
    return f'<div style="{st}">{_e(text)}</div>'

def IMG(x, y, w, h, desc="이미지 영역"):
    """이미지 플레이스홀더 (테두리 있는)"""
    return IMG_PH(x, y, w, h, desc)

def IMG_PH(x, y, w, h, label="이미지 영역"):
    """이미지 플레이스홀더"""
    st = _style(
        position="absolute", left=f"{x}px", top=f"{y}px",
        width=f"{w}px", height=f"{h}px",
        background="#F0F0F0", border="2px dashed #CCCCCC",
        display="flex", align_items="center", justify_content="center",
        color=C["gray"], font_size="14px", font_family=FONT,
        border_radius="8px",
    )
    return f'<div class="img-placeholder" style="{st}">{_e(label)}</div>'


# ═══════════════════════════════════════════════════════════════
#  6. 이펙트
# ═══════════════════════════════════════════════════════════════

def OVERLAY(x, y, w, h, color, alpha=0.3):
    """반투명 오버레이"""
    st = _style(
        position="absolute", left=f"{x}px", top=f"{y}px",
        width=f"{w}px", height=f"{h}px",
        background=color, opacity=str(alpha),
    )
    return f'<div style="{st}"></div>'

def DIVIDER(y, style="line", color=None, w=None):
    """구분선"""
    color = color or C["lgray"]
    w = w or CW
    border_style = "dashed" if style == "dash" else "solid"
    thickness = "3px" if style == "thick" else "1px"
    st = _style(
        position="absolute", left=f"{ML}px", top=f"{y}px",
        width=f"{w}px", height="0",
        border_top=f"{thickness} {border_style} {color}",
    )
    return f'<div style="{st}"></div>'

def ACCENT_LINE(x, y, h, color=None, w_pt=3):
    """좌측 악센트 라인"""
    color = color or C["primary"]
    st = _style(
        position="absolute", left=f"{x}px", top=f"{y}px",
        width=f"{w_pt}px", height=f"{h}px",
        background=color,
    )
    return f'<div style="{st}"></div>'


# ═══════════════════════════════════════════════════════════════
#  7. 도식화 (핵심 함수)
# ═══════════════════════════════════════════════════════════════

def HIGHLIGHT(text, sub="", y=None, color=None, grad=False):
    """핵심 메시지 강조 박스"""
    y = y if y is not None else Z["ct_y"]
    h = 115 if sub else 90
    if grad:
        c1, c2 = GRAD["highlight"]()
        bg_style = f"linear-gradient(135deg, {c1}, {c2})"
    else:
        bg_style = color or C["primary"]
    parts = []
    parts.append(f'<div style="font-size:22px; font-weight:700; color:{C["white"]}; margin-bottom:6px">{_e(text)}</div>')
    if sub:
        parts.append(f'<div style="font-size:14px; color:rgba(255,255,255,0.85)">{_e(sub)}</div>')
    st = _style(
        position="absolute", left=f"{ML}px", top=f"{y}px",
        width=f"{CW}px", height=f"{h}px",
        background=bg_style, color=C["white"],
        border_radius="10px", display="flex",
        flex_direction="column", justify_content="center",
        padding="0 30px", font_family=FONT,
        box_sizing="border-box",
    )
    return f'<div class="highlight" style="{st}">{"".join(parts)}</div>'

def COLS(items, y=None, h=None, colors=None, show_header=True, shadow=True):
    """컬럼 레이아웃 — items: [{"title": str, "body": str, "bullets": [...]}]"""
    y = y if y is not None else Z["ct_y"]
    h = h or 400
    n = len(items)
    col_w = _cols_width(n)
    default_colors = [C["primary"], C["secondary"], C["teal"], C["accent"], C["green"]]
    colors = colors or default_colors[:n]
    parts = []
    for i, item in enumerate(items):
        x = ML + i * (col_w + CGAP)
        color = colors[i] if i < len(colors) else C["primary"]
        shadow_style = SHADOW["card"] if shadow else "none"
        # 헤더
        header_h = 48
        header = ""
        if show_header and item.get("title"):
            header = f'<div style="background:{color}; color:{C["white"]}; padding:12px 16px; font-size:15px; font-weight:700; border-radius:10px 10px 0 0">{_e(item["title"])}</div>'
        # 바디
        body_parts = []
        if item.get("body"):
            body_parts.append(f'<div style="font-size:14px; color:{C["dark"]}; line-height:1.6">{_e(item["body"])}</div>')
        if item.get("bullets"):
            for b in item["bullets"]:
                body_parts.append(f'<div style="font-size:13px; color:{C["dark"]}; padding:3px 0">• {_e(b)}</div>')
        body_content = "".join(body_parts)
        body = f'<div style="padding:14px 16px; flex:1">{body_content}</div>'
        col_st = _style(
            position="absolute", left=f"{x}px", top=f"{y}px",
            width=f"{col_w}px", height=f"{h}px",
            background=C["white"], border_radius="10px",
            box_shadow=shadow_style, overflow="hidden",
            display="flex", flex_direction="column",
        )
        parts.append(f'<div class="cols-item" style="{col_st}">{header}{body}</div>')
    return "".join(parts)

def FLOW(items, y=None, h=None, colors=None):
    """순차 프로세스 플로우 — items: [{"step": str, "title": str, "desc": str}]"""
    y = y if y is not None else Z["ct_y"]
    h = h or 140
    n = len(items)
    item_w = (CW - (n-1)*40) / n  # 화살표 공간 40px
    default_colors = [C["primary"], C["secondary"], C["teal"], C["accent"], C["green"]]
    colors = colors or default_colors[:n]
    parts = []
    for i, item in enumerate(items):
        x = ML + i * (item_w + 40)
        color = colors[i] if i < len(colors) else C["primary"]
        # 스텝 박스
        st = _style(
            position="absolute", left=f"{x}px", top=f"{y}px",
            width=f"{item_w}px", height=f"{h}px",
            background=color, color=C["white"],
            border_radius="10px", padding="16px",
            font_family=FONT, box_sizing="border-box",
        )
        step_label = f'<div style="font-size:11px; font-weight:700; opacity:0.8; margin-bottom:6px">{_e(item.get("step", f"STEP {i+1}"))}</div>'
        title = f'<div style="font-size:16px; font-weight:700; margin-bottom:6px">{_e(item.get("title", ""))}</div>'
        desc = f'<div style="font-size:12px; opacity:0.85; line-height:1.4">{_e(item.get("desc", ""))}</div>'
        parts.append(f'<div class="flow-step" style="{st}">{step_label}{title}{desc}</div>')
        # 화살표
        if i < n - 1:
            arrow_x = x + item_w + 5
            arrow_y = y + h/2 - 12
            parts.append(f'<div style="position:absolute; left:{arrow_x}px; top:{arrow_y}px; font-size:24px; color:{C["gray"]}">→</div>')
    return "".join(parts)

def KPIS(items, y=None, h=None, shadow=True):
    """KPI 카드 — items: [{"value": str, "label": str, "sub": str}]"""
    y = y if y is not None else Z["ct_y"]
    h = h or 160
    n = len(items)
    col_w = _cols_width(n)
    shadow_style = SHADOW["card"] if shadow else "none"
    parts = []
    for i, item in enumerate(items):
        x = ML + i * (col_w + CGAP)
        st = _style(
            position="absolute", left=f"{x}px", top=f"{y}px",
            width=f"{col_w}px", height=f"{h}px",
            background=C["white"], border_radius="10px",
            box_shadow=shadow_style, padding="20px",
            font_family=FONT, box_sizing="border-box",
            border_left=f"4px solid {C['primary']}",
        )
        value = f'<div style="font-size:32px; font-weight:700; color:{C["primary"]}; margin-bottom:8px">{_e(item.get("value", ""))}</div>'
        label = f'<div style="font-size:14px; font-weight:600; color:{C["dark"]}; margin-bottom:4px">{_e(item.get("label", ""))}</div>'
        sub_text = f'<div style="font-size:11px; color:{C["gray"]}">{_e(item.get("sub", ""))}</div>' if item.get("sub") else ""
        parts.append(f'<div class="kpi-card" style="{st}">{value}{label}{sub_text}</div>')
    return "".join(parts)

def GRID(items, cols=3, y=None, h=None, gap=None, shadow=True):
    """그리드 카드 — items: [{"title": str, "body": str, "color": str}]"""
    y = y if y is not None else Z["ct_y"]
    gap = gap or CGAP
    h = h or 200  # 개별 카드 높이
    col_w = (CW - gap * (cols - 1)) / cols
    shadow_style = SHADOW["card"] if shadow else "none"
    rows = (len(items) + cols - 1) // cols
    parts = []
    for idx, item in enumerate(items):
        row = idx // cols
        col = idx % cols
        cx = ML + col * (col_w + gap)
        cy = y + row * (h + gap)
        color = item.get("color", C["primary"])
        st = _style(
            position="absolute", left=f"{cx}px", top=f"{cy}px",
            width=f"{col_w}px", height=f"{h}px",
            background=C["white"], border_radius="10px",
            box_shadow=shadow_style, overflow="hidden",
            font_family=FONT,
        )
        header = f'<div style="background:{color}; color:{C["white"]}; padding:12px 16px; font-size:14px; font-weight:700">{_e(item.get("title", ""))}</div>'
        body = f'<div style="padding:12px 16px; font-size:13px; color:{C["dark"]}; line-height:1.5">{_e(item.get("body", ""))}</div>'
        parts.append(f'<div class="grid-card" style="{st}">{header}{body}</div>')
    return "".join(parts)

def STAT_ROW(items, y=None, h=None, shadow=True):
    """통계 행 — items: [{"value": str, "label": str, "color": str}]"""
    y = y if y is not None else Z["ct_y"]
    h = h or 130
    n = len(items)
    col_w = _cols_width(n)
    shadow_style = SHADOW["card"] if shadow else "none"
    parts = []
    for i, item in enumerate(items):
        x = ML + i * (col_w + CGAP)
        color = item.get("color", C["primary"])
        st = _style(
            position="absolute", left=f"{x}px", top=f"{y}px",
            width=f"{col_w}px", height=f"{h}px",
            background=C["white"], border_radius="10px",
            box_shadow=shadow_style, display="flex",
            flex_direction="column", align_items="center",
            justify_content="center", font_family=FONT,
        )
        value = f'<div style="font-size:36px; font-weight:700; color:{color}">{_e(item.get("value", ""))}</div>'
        label = f'<div style="font-size:13px; color:{C["dark"]}; margin-top:6px">{_e(item.get("label", ""))}</div>'
        parts.append(f'<div class="stat-card" style="{st}">{value}{label}</div>')
    return "".join(parts)

def TABLE(headers, rows, y=None, col_widths=None):
    """테이블"""
    y = y if y is not None else Z["ct_y"]
    n = len(headers)
    col_widths = col_widths or [CW // n] * n
    # 헤더
    header_cells = []
    for i, h_text in enumerate(headers):
        header_cells.append(f'<th style="background:{C["primary"]}; color:{C["white"]}; padding:12px 14px; font-size:13px; font-weight:600; text-align:left; width:{col_widths[i]}px">{_e(h_text)}</th>')
    header_row = f'<tr>{"".join(header_cells)}</tr>'
    # 바디
    body_rows = []
    for r_idx, row in enumerate(rows):
        bg_color = C["white"] if r_idx % 2 == 0 else "#F8F9FA"
        cells = []
        for i, cell in enumerate(row):
            cells.append(f'<td style="padding:10px 14px; font-size:13px; color:{C["dark"]}; border-bottom:1px solid {C["lgray"]}; width:{col_widths[i]}px">{_e(cell)}</td>')
        body_rows.append(f'<tr style="background:{bg_color}">{"".join(cells)}</tr>')
    st = _style(
        position="absolute", left=f"{ML}px", top=f"{y}px",
        width=f"{CW}px", font_family=FONT,
        border_collapse="collapse", border_radius="8px",
        overflow="hidden", box_shadow=SHADOW["subtle"],
    )
    return f'<table class="table" style="{st}"><thead>{header_row}</thead><tbody>{"".join(body_rows)}</tbody></table>'

def COMPARE(left_title, left_items, right_title, right_items, y=None):
    """좌우 비교"""
    y = y if y is not None else Z["ct_y"]
    half_w = (CW - 30) / 2
    parts = []
    # 왼쪽 (AS-IS)
    left_bullets = "".join(f'<div style="padding:6px 0; font-size:13px">• {_e(b)}</div>' for b in left_items)
    st_l = _style(
        position="absolute", left=f"{ML}px", top=f"{y}px",
        width=f"{half_w}px", height="auto", min_height="200px",
        background=C["light"], border_radius="10px",
        padding="20px", font_family=FONT, box_sizing="border-box",
    )
    parts.append(f'<div style="{st_l}"><div style="font-size:16px; font-weight:700; color:{C["accent"]}; margin-bottom:12px">{_e(left_title)}</div>{left_bullets}</div>')
    # 가운데 화살표
    arrow_x = ML + half_w + 5
    parts.append(f'<div style="position:absolute; left:{arrow_x}px; top:{y + 80}px; font-size:28px; color:{C["primary"]}">→</div>')
    # 오른쪽 (TO-BE)
    right_bullets = "".join(f'<div style="padding:6px 0; font-size:13px">• {_e(b)}</div>' for b in right_items)
    st_r = _style(
        position="absolute", left=f"{ML + half_w + 30}px", top=f"{y}px",
        width=f"{half_w}px", height="auto", min_height="200px",
        background=C["primary_light"], border_radius="10px",
        padding="20px", font_family=FONT, box_sizing="border-box",
    )
    parts.append(f'<div style="{st_r}"><div style="font-size:16px; font-weight:700; color:{C["primary"]}; margin-bottom:12px">{_e(right_title)}</div>{right_bullets}</div>')
    return "".join(parts)

def TIMELINE(items, y=None, h=None):
    """타임라인 — items: [{"period": str, "title": str, "desc": str}]"""
    y = y if y is not None else Z["ct_y"]
    h = h or 160
    n = len(items)
    item_w = CW / n
    parts = []
    # 가로 라인
    line_y = y + 30
    parts.append(f'<div style="position:absolute; left:{ML}px; top:{line_y}px; width:{CW}px; height:3px; background:{C["primary"]}"></div>')
    for i, item in enumerate(items):
        x = ML + i * item_w
        # 원형 마커
        parts.append(f'<div style="position:absolute; left:{x + item_w/2 - 8}px; top:{line_y - 6}px; width:16px; height:16px; background:{C["primary"]}; border-radius:50%; border:3px solid {C["white"]}"></div>')
        # 기간
        parts.append(f'<div style="position:absolute; left:{x}px; top:{line_y + 20}px; width:{item_w}px; text-align:center; font-size:12px; font-weight:600; color:{C["primary"]}; font-family:{FONT}">{_e(item.get("period", ""))}</div>')
        # 제목
        parts.append(f'<div style="position:absolute; left:{x}px; top:{line_y + 44}px; width:{item_w}px; text-align:center; font-size:14px; font-weight:700; color:{C["dark"]}; font-family:{FONT}">{_e(item.get("title", ""))}</div>')
        # 설명
        parts.append(f'<div style="position:absolute; left:{x}px; top:{line_y + 66}px; width:{item_w}px; text-align:center; font-size:11px; color:{C["gray"]}; font-family:{FONT}; padding:0 10px">{_e(item.get("desc", ""))}</div>')
    return "".join(parts)

def PYRAMID(levels, y=None, w_max=None, h_total=None):
    """피라미드 — levels: [{"title": str, "desc": str}] (상→하)"""
    y = y if y is not None else Z["ct_y"]
    w_max = w_max or CW
    h_total = h_total or 400
    n = len(levels)
    level_h = h_total / n
    parts = []
    colors = [C["primary"], C["secondary"], C["teal"], C["accent"], C["green"]]
    for i, level in enumerate(levels):
        ratio = 0.3 + 0.7 * (i / max(n-1, 1))
        w = w_max * ratio
        x = ML + (w_max - w) / 2
        ly = y + i * level_h
        color = colors[i % len(colors)]
        st = _style(
            position="absolute", left=f"{x}px", top=f"{ly}px",
            width=f"{w}px", height=f"{level_h - 8}px",
            background=color, color=C["white"],
            border_radius="8px", display="flex",
            align_items="center", justify_content="center",
            font_family=FONT, text_align="center",
            padding="8px 16px", box_sizing="border-box",
        )
        title = f'<div><div style="font-size:15px; font-weight:700">{_e(level.get("title", ""))}</div><div style="font-size:11px; opacity:0.85">{_e(level.get("desc", ""))}</div></div>'
        parts.append(f'<div class="pyramid-level" style="{st}">{title}</div>')
    return "".join(parts)

def MATRIX(quadrants, x_label="", y_label="", y_start=None):
    """2x2 매트릭스 — quadrants: [{"title": str, "items": [...]}] (4개)"""
    y_start = y_start if y_start is not None else Z["ct_y"]
    cell_w = (CW - 30) / 2
    cell_h = 250
    colors = [C["primary_light"], C["secondary_light"], C["teal_light"], C["accent_light"]]
    border_colors = [C["primary"], C["secondary"], C["teal"], C["accent"]]
    parts = []
    for i, q in enumerate(quadrants[:4]):
        row, col = i // 2, i % 2
        x = ML + col * (cell_w + 30)
        cy = y_start + row * (cell_h + 20)
        color = colors[i]
        bc = border_colors[i]
        items_html = "".join(f'<div style="font-size:12px; padding:3px 0">• {_e(it)}</div>' for it in q.get("items", []))
        st = _style(
            position="absolute", left=f"{x}px", top=f"{cy}px",
            width=f"{cell_w}px", height=f"{cell_h}px",
            background=color, border_radius="10px",
            border_left=f"4px solid {bc}",
            padding="16px", font_family=FONT, box_sizing="border-box",
        )
        title = f'<div style="font-size:15px; font-weight:700; color:{bc}; margin-bottom:10px">{_e(q.get("title", ""))}</div>'
        parts.append(f'<div class="matrix-cell" style="{st}">{title}{items_html}</div>')
    return "".join(parts)

def ORG(pm, directors, teams=None, y=None):
    """조직도 — pm: str, directors: [str], teams: [[str]]"""
    y = y if y is not None else Z["ct_y"]
    parts = []
    # PM 박스 (상단 중앙)
    pm_w = 250
    pm_x = ML + (CW - pm_w) / 2
    parts.append(BOX(pm_x, y, pm_w, 50, C["primary"], pm, 15, C["white"], True, 8))
    # 세로 연결선
    parts.append(f'<div style="position:absolute; left:{ML + CW/2 - 1}px; top:{y+50}px; width:2px; height:30px; background:{C["lgray"]}"></div>')
    # 디렉터
    n = len(directors)
    dir_w = min(200, (CW - (n-1)*20) / n)
    dir_y = y + 90
    for i, d in enumerate(directors):
        dx = ML + (CW - (n * dir_w + (n-1)*20)) / 2 + i * (dir_w + 20)
        parts.append(BOX(dx, dir_y, dir_w, 42, C["secondary"], d, 13, C["white"], True, 6))
    # 팀원
    if teams:
        team_y = dir_y + 60
        for i, team in enumerate(teams):
            dx = ML + (CW - (n * dir_w + (n-1)*20)) / 2 + i * (dir_w + 20)
            for j, member in enumerate(team):
                my = team_y + j * 36
                parts.append(OBOX(dx, my, dir_w, 32, member, 11, C["dark"], False, C["secondary"], 4))
    return "".join(parts)

def GANTT_CHART(categories, months, data, y=None, colors=None):
    """간트 차트 — categories: [str], months: [str], data: [[0/1...]]"""
    y = y if y is not None else Z["ct_y"]
    colors = colors or [C["primary"], C["secondary"], C["teal"], C["accent"], C["green"]]
    label_w = 180
    cell_w = (CW - label_w) / len(months)
    cell_h = 32
    parts = []
    # 월 헤더
    for i, m in enumerate(months):
        mx = ML + label_w + i * cell_w
        parts.append(f'<div style="position:absolute; left:{mx}px; top:{y}px; width:{cell_w}px; height:30px; text-align:center; font-size:11px; font-weight:600; color:{C["dark"]}; font-family:{FONT}; display:flex; align-items:center; justify-content:center">{_e(m)}</div>')
    # 행
    for r, cat in enumerate(categories):
        ry = y + 36 + r * (cell_h + 4)
        color = colors[r % len(colors)]
        # 라벨
        parts.append(f'<div style="position:absolute; left:{ML}px; top:{ry}px; width:{label_w}px; height:{cell_h}px; font-size:12px; font-weight:600; color:{C["dark"]}; font-family:{FONT}; display:flex; align-items:center">{_e(cat)}</div>')
        # 셀
        for c, val in enumerate(data[r] if r < len(data) else []):
            cx = ML + label_w + c * cell_w
            if val:
                parts.append(f'<div style="position:absolute; left:{cx+2}px; top:{ry+2}px; width:{cell_w-4}px; height:{cell_h-4}px; background:{color}; border-radius:4px; opacity:0.85"></div>')
            else:
                parts.append(f'<div style="position:absolute; left:{cx+2}px; top:{ry+2}px; width:{cell_w-4}px; height:{cell_h-4}px; background:#F0F0F0; border-radius:4px"></div>')
    return "".join(parts)

def ICON_CARDS(items, y=None, h=None):
    """아이콘 카드 — items: [{"icon": str, "title": str, "desc": str}]"""
    y = y if y is not None else Z["ct_y"]
    h = h or 180
    n = len(items)
    col_w = _cols_width(n)
    parts = []
    for i, item in enumerate(items):
        x = ML + i * (col_w + CGAP)
        st = _style(
            position="absolute", left=f"{x}px", top=f"{y}px",
            width=f"{col_w}px", height=f"{h}px",
            background=C["white"], border_radius="10px",
            box_shadow=SHADOW["card"], padding="20px",
            font_family=FONT, box_sizing="border-box",
            text_align="center",
        )
        icon = f'<div style="font-size:36px; margin-bottom:12px">{_e(item.get("icon", "●"))}</div>'
        title = f'<div style="font-size:15px; font-weight:700; color:{C["dark"]}; margin-bottom:8px">{_e(item.get("title", ""))}</div>'
        desc = f'<div style="font-size:12px; color:{C["gray"]}; line-height:1.4">{_e(item.get("desc", ""))}</div>'
        parts.append(f'<div class="icon-card" style="{st}">{icon}{title}{desc}</div>')
    return "".join(parts)

def METRIC_CARD(x, y, w, h, value, label, sub="", color=None, shadow=True):
    """메트릭 카드"""
    color = color or C["primary"]
    shadow_style = SHADOW["card"] if shadow else "none"
    st = _style(
        position="absolute", left=f"{x}px", top=f"{y}px",
        width=f"{w}px", height=f"{h}px",
        background=C["white"], border_radius="10px",
        box_shadow=shadow_style, padding="16px",
        font_family=FONT, box_sizing="border-box",
        border_top=f"4px solid {color}",
    )
    val = f'<div style="font-size:28px; font-weight:700; color:{color}; margin-bottom:6px">{_e(value)}</div>'
    lbl = f'<div style="font-size:13px; font-weight:600; color:{C["dark"]}">{_e(label)}</div>'
    sub_el = f'<div style="font-size:11px; color:{C["gray"]}; margin-top:4px">{_e(sub)}</div>' if sub else ""
    return f'<div class="metric-card" style="{st}">{val}{lbl}{sub_el}</div>'

def QUOTE(text, author="", y=None, color=None, style_type="modern"):
    """인용문"""
    y = y if y is not None else Z["ct_y"]
    color = color or C["primary"]
    st = _style(
        position="absolute", left=f"{ML + 60}px", top=f"{y}px",
        width=f"{CW - 120}px",
        padding="30px 40px", font_family=FONT,
        border_left=f"5px solid {color}",
        background=C["primary_light"] if style_type == "box" else "transparent",
        border_radius="0 10px 10px 0" if style_type == "box" else "0",
    )
    quote_mark = f'<div style="font-size:48px; color:{color}; opacity:0.3; line-height:1">"</div>'
    txt = f'<div style="font-size:18px; color:{C["dark"]}; line-height:1.7; font-style:italic">{_e(text)}</div>'
    auth = f'<div style="font-size:13px; color:{C["gray"]}; margin-top:12px; text-align:right">— {_e(author)}</div>' if author else ""
    return f'<div class="quote" style="{st}">{quote_mark}{txt}{auth}</div>'

def NUMBERED_LIST(x, y, w, items, sz=17, gap=80):
    """번호 리스트"""
    parts = []
    for i, item in enumerate(items):
        iy = y + i * gap
        num_st = _style(
            position="absolute", left=f"{x}px", top=f"{iy}px",
            width="36px", height="36px",
            background=C["primary"], color=C["white"],
            border_radius="50%", display="flex",
            align_items="center", justify_content="center",
            font_size="16px", font_weight="700", font_family=FONT,
        )
        parts.append(f'<div style="{num_st}">{i+1}</div>')
        txt_st = _style(
            position="absolute", left=f"{x + 50}px", top=f"{iy + 2}px",
            width=f"{w - 50}px",
            font_size=f"{sz}px", color=C["dark"], font_family=FONT,
            line_height="1.5",
        )
        parts.append(f'<div style="{txt_st}">{_e(item)}</div>')
    return "".join(parts)

def CARD(x, y, w, h, title, body="", color=None, shadow=True, rounded=True):
    """통합 카드"""
    color = color or C["primary"]
    shadow_style = SHADOW["card"] if shadow else "none"
    radius = "10px" if rounded else "0"
    st = _style(
        position="absolute", left=f"{x}px", top=f"{y}px",
        width=f"{w}px", height=f"{h}px",
        background=C["white"], border_radius=radius,
        box_shadow=shadow_style, overflow="hidden",
        font_family=FONT,
    )
    header = f'<div style="background:{color}; color:{C["white"]}; padding:14px 18px; font-size:15px; font-weight:700">{_e(title)}</div>'
    body_el = f'<div style="padding:14px 18px; font-size:13px; color:{C["dark"]}; line-height:1.5">{_e(body)}</div>'
    return f'<div class="card" style="{st}">{header}{body_el}</div>'


# ═══════════════════════════════════════════════════════════════
#  8. 차트 (CSS-only)
# ═══════════════════════════════════════════════════════════════

def BAR_CHART(x, y, w, h, categories, series_data, title="", chart_type="column", colors=None):
    """CSS 바 차트 — series_data: [{"name": str, "values": [float]}]"""
    default_colors = [C["primary"], C["secondary"], C["teal"], C["accent"], C["green"]]
    colors = colors or default_colors[:len(series_data)]
    all_vals = [v for s in series_data for v in s["values"]]
    max_val = max(all_vals) if all_vals else 1
    parts = []
    # 타이틀
    if title:
        parts.append(f'<div style="position:absolute; left:{x}px; top:{y}px; font-size:14px; font-weight:600; color:{C["dark"]}; font-family:{FONT}">{_e(title)}</div>')
        y += 30
        h -= 30
    if chart_type == "column":
        bar_area_h = h - 30  # 라벨 공간
        n_cats = len(categories)
        n_series = len(series_data)
        group_w = (w - 40) / n_cats
        bar_w = max(20, (group_w - 10) / n_series)
        for ci, cat in enumerate(categories):
            gx = x + 20 + ci * group_w
            # 카테고리 라벨
            parts.append(f'<div style="position:absolute; left:{gx}px; top:{y + bar_area_h + 5}px; width:{group_w}px; text-align:center; font-size:11px; color:{C["gray"]}; font-family:{FONT}">{_e(cat)}</div>')
            for si, s in enumerate(series_data):
                val = s["values"][ci] if ci < len(s["values"]) else 0
                bar_h = max(4, (val / max_val) * (bar_area_h - 20))
                bx = gx + si * bar_w + (group_w - n_series * bar_w) / 2
                by = y + bar_area_h - bar_h
                color = colors[si] if si < len(colors) else C["primary"]
                parts.append(f'<div style="position:absolute; left:{bx}px; top:{by}px; width:{bar_w - 4}px; height:{bar_h}px; background:{color}; border-radius:3px 3px 0 0"></div>')
    else:  # horizontal bar
        bar_area_w = w - 180
        bar_h = max(20, (h - 10) / len(categories) - 8)
        for ci, cat in enumerate(categories):
            by = y + ci * (bar_h + 8)
            parts.append(f'<div style="position:absolute; left:{x}px; top:{by + 4}px; width:170px; font-size:12px; color:{C["dark"]}; font-family:{FONT}; text-align:right; padding-right:10px">{_e(cat)}</div>')
            for si, s in enumerate(series_data):
                val = s["values"][ci] if ci < len(s["values"]) else 0
                bar_w_px = max(4, (val / max_val) * bar_area_w)
                color = colors[si] if si < len(colors) else C["primary"]
                parts.append(f'<div style="position:absolute; left:{x + 180}px; top:{by + si * (bar_h/len(series_data))}px; width:{bar_w_px}px; height:{bar_h/len(series_data) - 2}px; background:{color}; border-radius:0 3px 3px 0"></div>')
    return "".join(parts)

def PIE_CHART(x, y, w, h, categories, values, title="", colors=None, donut=False):
    """CSS 파이/도넛 차트 (conic-gradient)"""
    default_colors = [C["primary"], C["secondary"], C["teal"], C["accent"], C["green"], C["orange"], C["gold"]]
    colors = colors or default_colors[:len(categories)]
    total = sum(values) if values else 1
    parts = []
    if title:
        parts.append(f'<div style="position:absolute; left:{x}px; top:{y}px; font-size:14px; font-weight:600; color:{C["dark"]}; font-family:{FONT}">{_e(title)}</div>')
        y += 28
        h -= 28
    # 파이 차트
    size = min(w * 0.6, h - 20)
    cx = x + (w * 0.6 - size) / 2
    cy = y + (h - size) / 2
    # conic-gradient 생성
    gradient_parts = []
    acc = 0
    for i, val in enumerate(values):
        pct = (val / total) * 100
        color = colors[i % len(colors)]
        gradient_parts.append(f"{color} {acc}% {acc + pct}%")
        acc += pct
    gradient = f"conic-gradient({', '.join(gradient_parts)})"
    donut_hole = f'; --hole: {C["white"]}' if donut else ""
    donut_mask = ""
    if donut:
        inner_size = size * 0.55
        donut_mask = f'<div style="position:absolute; left:{(size-inner_size)/2}px; top:{(size-inner_size)/2}px; width:{inner_size}px; height:{inner_size}px; background:{C["white"]}; border-radius:50%"></div>'
    st = _style(
        position="absolute", left=f"{cx}px", top=f"{cy}px",
        width=f"{size}px", height=f"{size}px",
        background=gradient, border_radius="50%",
    )
    parts.append(f'<div style="{st}; position:relative">{donut_mask}</div>')
    # 범례
    legend_x = x + w * 0.65
    for i, cat in enumerate(categories):
        ly = y + 10 + i * 24
        pct = round((values[i] / total) * 100, 1) if i < len(values) else 0
        color = colors[i % len(colors)]
        parts.append(f'<div style="position:absolute; left:{legend_x}px; top:{ly}px; font-size:12px; font-family:{FONT}; display:flex; align-items:center"><div style="width:12px; height:12px; background:{color}; border-radius:2px; margin-right:8px"></div><span style="color:{C["dark"]}">{_e(cat)} ({pct}%)</span></div>')
    return "".join(parts)

def LINE_CHART(x, y, w, h, categories, series_data, title="", smooth=False, colors=None):
    """SVG 라인 차트"""
    default_colors = [C["primary"], C["secondary"], C["teal"], C["accent"]]
    colors = colors or default_colors[:len(series_data)]
    parts = []
    if title:
        parts.append(f'<div style="position:absolute; left:{x}px; top:{y}px; font-size:14px; font-weight:600; color:{C["dark"]}; font-family:{FONT}">{_e(title)}</div>')
        y += 28
        h -= 28
    all_vals = [v for s in series_data for v in s["values"]]
    max_val = max(all_vals) if all_vals else 1
    min_val = min(0, min(all_vals)) if all_vals else 0
    val_range = max_val - min_val or 1
    padding = 40
    chart_w = w - padding * 2
    chart_h = h - 40
    n = len(categories)
    # SVG
    svg_parts = [f'<svg style="position:absolute; left:{x}px; top:{y}px" width="{w}" height="{h}" xmlns="http://www.w3.org/2000/svg">']
    # 그리드
    for i in range(5):
        gy = padding + (chart_h / 4) * i
        svg_parts.append(f'<line x1="{padding}" y1="{gy}" x2="{w - padding}" y2="{gy}" stroke="#E0E0E0" stroke-width="1"/>')
    # X축 라벨
    for i, cat in enumerate(categories):
        cx_pos = padding + (chart_w / max(n-1, 1)) * i
        svg_parts.append(f'<text x="{cx_pos}" y="{h - 5}" font-size="11" fill="{C["gray"]}" text-anchor="middle" font-family="{FONT}">{_e(cat)}</text>')
    # 라인
    for si, s in enumerate(series_data):
        color = colors[si] if si < len(colors) else C["primary"]
        points = []
        for i, val in enumerate(s["values"]):
            px = padding + (chart_w / max(n-1, 1)) * i
            py = padding + chart_h - ((val - min_val) / val_range) * chart_h
            points.append(f"{px},{py}")
        svg_parts.append(f'<polyline points="{" ".join(points)}" fill="none" stroke="{color}" stroke-width="2.5" stroke-linejoin="round" stroke-linecap="round"/>')
        # 데이터 포인트
        for pt in points:
            px, py = pt.split(",")
            svg_parts.append(f'<circle cx="{px}" cy="{py}" r="4" fill="{color}" stroke="{C["white"]}" stroke-width="2"/>')
    svg_parts.append('</svg>')
    parts.append("".join(svg_parts))
    return "".join(parts)

def PROGRESS_BAR(x, y, w, label, value, max_val=100, color=None, show_pct=True):
    """프로그레스 바"""
    color = color or C["primary"]
    pct = min(100, (value / max_val) * 100)
    bar_h = 12
    parts = []
    parts.append(f'<div style="position:absolute; left:{x}px; top:{y}px; font-size:12px; font-weight:600; color:{C["dark"]}; font-family:{FONT}">{_e(label)}</div>')
    # 배경
    parts.append(f'<div style="position:absolute; left:{x}px; top:{y + 22}px; width:{w}px; height:{bar_h}px; background:#E8E8E8; border-radius:6px"></div>')
    # 값
    parts.append(f'<div style="position:absolute; left:{x}px; top:{y + 22}px; width:{w * pct / 100}px; height:{bar_h}px; background:{color}; border-radius:6px"></div>')
    if show_pct:
        parts.append(f'<div style="position:absolute; left:{x + w + 10}px; top:{y + 18}px; font-size:13px; font-weight:700; color:{color}; font-family:{FONT}">{pct:.0f}%</div>')
    return "".join(parts)

def STEP_ARROW(items, y=None, h=None):
    """스텝 화살표"""
    return FLOW(items, y, h)

def DONUT_LABEL(x, y, w, value, label, color=None):
    """도넛 라벨 (원형 수치 표시)"""
    color = color or C["primary"]
    st = _style(
        position="absolute", left=f"{x}px", top=f"{y}px",
        width=f"{w}px", height=f"{w}px",
        border=f"6px solid {color}", border_radius="50%",
        display="flex", flex_direction="column",
        align_items="center", justify_content="center",
        font_family=FONT,
    )
    val = f'<div style="font-size:22px; font-weight:700; color:{color}">{_e(value)}</div>'
    lbl = f'<div style="font-size:10px; color:{C["gray"]}">{_e(label)}</div>'
    return f'<div style="{st}">{val}{lbl}</div>'


# ═══════════════════════════════════════════════════════════════
#  9. 슬라이드 템플릿
# ═══════════════════════════════════════════════════════════════

def _slide(content, bg_style=""):
    """슬라이드 래퍼"""
    return f'<section class="slide" style="width:{SW}px; height:{SH}px; position:relative; overflow:hidden; {bg_style} font-family:{FONT}; box-sizing:border-box;">{content}</section>'

def new_slide(parts, bg_color=None):
    """일반 콘텐츠 슬라이드 생성 (public API)

    Args:
        parts: HTML 문자열 또는 리스트
        bg_color: 배경색 HEX (기본: white)

    Returns:
        완성된 슬라이드 HTML
    """
    if isinstance(parts, list):
        content = "".join(parts)
    else:
        content = parts
    bg = _bg(bg_color or C["white"])
    return _slide(content, bg)

def bg(color):
    """배경색 CSS 반환 (public)"""
    return _bg(color)

def gradient_bg(c1, c2, angle=180):
    """그라디언트 배경 CSS 반환 (public)"""
    return _gradient_bg(c1, c2, angle)

def slide_cover(project_name, client_name, year="2026", subtitle=""):
    """표지 슬라이드 (그라디언트)"""
    c1, c2 = GRAD["cover"]()
    bg = _gradient_bg(c1, c2, 145)
    parts = []
    # 오버레이 패턴 (미묘한 깊이감)
    parts.append(f'<div style="position:absolute; right:0; top:0; width:60%; height:100%; background:linear-gradient(90deg, transparent, rgba(255,255,255,0.03))"></div>')
    # 클라이언트
    parts.append(f'<div style="position:absolute; left:{ML}px; top:80px; font-size:15px; color:rgba(255,255,255,0.7); font-weight:500; letter-spacing:2px">{_e(client_name)} | {_e(year)}</div>')
    # 구분선
    parts.append(f'<div style="position:absolute; left:{ML}px; top:130px; width:60px; height:3px; background:{C["secondary"]}"></div>')
    # 프로젝트명
    parts.append(f'<div style="position:absolute; left:{ML}px; top:170px; width:{CW * 0.7}px; font-size:{SZ["hero"]}px; font-weight:700; color:{C["white"]}; line-height:1.2">{_e(project_name)}</div>')
    # 부제
    if subtitle:
        parts.append(f'<div style="position:absolute; left:{ML}px; top:400px; width:{CW * 0.6}px; font-size:20px; color:rgba(255,255,255,0.8); line-height:1.5">{_e(subtitle)}</div>')
    # 하단 라인
    parts.append(f'<div style="position:absolute; left:0; bottom:0; width:100%; height:4px; background:{C["secondary"]}"></div>')
    return _slide("".join(parts), bg)

def slide_section_divider(num, title, subtitle="", story="", theme_key="", win_themes=None):
    """섹션 구분자 (다크 그라디언트)"""
    c1, c2 = GRAD["section"]()
    bg = _gradient_bg(c1, c2, 145)
    win_themes = win_themes or {}
    parts = []
    # 큰 아웃라인 숫자
    parts.append(f'<div style="position:absolute; right:100px; top:50%; transform:translateY(-50%); font-size:280px; font-weight:900; color:transparent; -webkit-text-stroke:2px rgba(255,255,255,0.08)">{_e(num)}</div>')
    # 섹션 번호
    parts.append(f'<div style="position:absolute; left:{ML}px; top:300px; font-size:18px; font-weight:700; color:{C["secondary"]}; letter-spacing:3px">PHASE {_e(num)}</div>')
    # 제목
    parts.append(f'<div style="position:absolute; left:{ML}px; top:350px; font-size:{SZ["divider"]}px; font-weight:700; color:{C["white"]}">{_e(title)}</div>')
    # 부제
    if subtitle:
        parts.append(f'<div style="position:absolute; left:{ML}px; top:430px; font-size:18px; color:rgba(255,255,255,0.7); max-width:{CW*0.6}px">{_e(subtitle)}</div>')
    # 스토리
    if story:
        parts.append(f'<div style="position:absolute; left:{ML}px; top:480px; font-size:14px; color:rgba(255,255,255,0.5); max-width:{CW*0.5}px; line-height:1.6">{_e(story)}</div>')
    # Win Theme 뱃지
    if theme_key and theme_key in win_themes:
        parts.append(f'<div style="position:absolute; left:{ML}px; bottom:80px; padding:8px 24px; background:{C["teal"]}; color:{C["white"]}; font-size:13px; font-weight:600; border-radius:20px">{_e(win_themes[theme_key])}</div>')
    return _slide("".join(parts), bg)

def slide_toc(title, items, pg=None):
    """목차 — items: [(번호, 타이틀, 설명)]"""
    parts = [TB(title, pg)]
    for i, (num, t, desc) in enumerate(items):
        iy = Z["ct_y"] + i * 72
        # 번호 원
        parts.append(BOX(ML, iy, 48, 48, C["primary"], num, 18, C["white"], True, 24))
        # 타이틀
        parts.append(f'<div style="position:absolute; left:{ML + 65}px; top:{iy + 4}px; font-size:18px; font-weight:700; color:{C["dark"]}; font-family:{FONT}">{_e(t)}</div>')
        # 설명
        parts.append(f'<div style="position:absolute; left:{ML + 65}px; top:{iy + 30}px; font-size:13px; color:{C["gray"]}; font-family:{FONT}">{_e(desc)}</div>')
    return _slide("".join(parts), _bg(C["white"]))

def slide_exec_summary(title, one_liner, win_themes_dict, kpis, why_us_points):
    """Executive Summary"""
    parts = [TB(title)]
    v = VStack()
    # One Liner
    parts.append(HIGHLIGHT(one_liner, y=v.next(100)))
    # Win Themes
    wt_items = [{"title": k, "body": v_val} for k, v_val in win_themes_dict.items()]
    parts.append(COLS(wt_items, y=v.next(160), h=160))
    # KPIs
    parts.append(KPIS(kpis, y=v.next(170), h=140))
    return _slide("".join(parts), _bg(C["white"]))

def slide_next_step(headline, steps, contact=""):
    """Next Step / CTA"""
    c1, c2 = GRAD["cover"]()
    bg = _gradient_bg(c1, c2, 145)
    parts = []
    parts.append(f'<div style="position:absolute; left:{ML}px; top:120px; font-size:14px; font-weight:600; color:{C["secondary"]}; letter-spacing:2px">NEXT STEP</div>')
    parts.append(f'<div style="position:absolute; left:{ML}px; top:160px; font-size:36px; font-weight:700; color:{C["white"]}">{_e(headline)}</div>')
    for i, step in enumerate(steps):
        sy = 280 + i * 100
        parts.append(BOX(ML, sy, 50, 50, C["secondary"], str(i+1), 20, C["white"], True, 25))
        step_title = step.get("title", step) if isinstance(step, dict) else step
        step_desc = step.get("desc", "") if isinstance(step, dict) else ""
        parts.append(f'<div style="position:absolute; left:{ML + 70}px; top:{sy + 5}px; font-size:18px; font-weight:600; color:{C["white"]}; font-family:{FONT}">{_e(step_title)}</div>')
        if step_desc:
            parts.append(f'<div style="position:absolute; left:{ML + 70}px; top:{sy + 30}px; font-size:13px; color:rgba(255,255,255,0.7); font-family:{FONT}">{_e(step_desc)}</div>')
    if contact:
        parts.append(f'<div style="position:absolute; left:{ML}px; bottom:80px; font-size:14px; color:rgba(255,255,255,0.7); font-family:{FONT}">{_e(contact)}</div>')
    return _slide("".join(parts), bg)

def slide_closing(message="감사합니다", tagline="", client="", contact=""):
    """클로징 슬라이드"""
    c1, c2 = GRAD["closing"]()
    bg = _gradient_bg(c1, c2, 145)
    parts = []
    parts.append(f'<div style="position:absolute; left:50%; top:40%; transform:translate(-50%,-50%); font-size:60px; font-weight:700; color:{C["white"]}; text-align:center">{_e(message)}</div>')
    if tagline:
        parts.append(f'<div style="position:absolute; left:50%; top:55%; transform:translateX(-50%); font-size:18px; color:rgba(255,255,255,0.7); text-align:center">{_e(tagline)}</div>')
    if contact:
        parts.append(f'<div style="position:absolute; left:50%; bottom:100px; transform:translateX(-50%); font-size:14px; color:rgba(255,255,255,0.5); text-align:center">{_e(contact)}</div>')
    parts.append(f'<div style="position:absolute; left:0; bottom:0; width:100%; height:4px; background:{C["secondary"]}"></div>')
    return _slide("".join(parts), bg)


# ═══════════════════════════════════════════════════════════════
#  10. 프레젠테이션 조립
# ═══════════════════════════════════════════════════════════════

def _css():
    """글로벌 CSS"""
    return f"""
    @import url('https://cdn.jsdelivr.net/gh/orioncactus/pretendard/dist/web/static/pretendard.css');
    :root {{
        --c-primary: {C["primary"]};
        --c-secondary: {C["secondary"]};
        --c-teal: {C["teal"]};
        --c-accent: {C["accent"]};
        --c-dark: {C["dark"]};
        --c-light: {C["light"]};
        --c-white: {C["white"]};
        --c-gray: {C["gray"]};
        --shadow-subtle: {SHADOW["subtle"]};
        --shadow-normal: {SHADOW["normal"]};
        --shadow-elevated: {SHADOW["elevated"]};
        --shadow-card: {SHADOW["card"]};
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
        background: #E2E8F0;
        display: flex; flex-direction: column; align-items: center;
        padding: 40px 20px;
        font-family: '{FONT}', 'Noto Sans KR', sans-serif;
    }}
    .slide {{
        background: {C["white"]};
        margin-bottom: 40px;
        box-shadow: 0 10px 30px rgba(0,0,0,0.1);
        border-radius: 4px;
        page-break-after: always;
    }}
    .slide-label {{
        font-size: 13px; color: {C["gray"]};
        margin-bottom: 8px; text-align: center;
    }}
    """

def render_presentation(slides, title="제안서"):
    """슬라이드 리스트 → 완전한 HTML 문서"""
    slide_html = []
    for i, s in enumerate(slides):
        slide_html.append(f'<div class="slide-label">Slide {i+1}</div>')
        slide_html.append(s)
    body = "\n".join(slide_html)
    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=1960">
    <title>{_e(title)}</title>
    <style>{_css()}</style>
</head>
<body>
    <h1 style="font-size:24px; color:{C["primary"]}; margin-bottom:30px; font-family:{FONT}">{_e(title)}</h1>
    {body}
</body>
</html>"""

def save_html(html_content, output_path):
    """HTML 파일 저장"""
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html_content)
    print(f"[OK] HTML saved: {output_path}")
    return output_path


# ═══════════════════════════════════════════════════════════════
#  11. 테마 시스템
# ═══════════════════════════════════════════════════════════════

THEMES = {
    "kpr_blue": {
        "primary": "#002C5F", "secondary": "#00AAD2",
        "teal": "#00A19C", "accent": "#E63312",
    },
    "corporate": {
        "primary": "#1B365D", "secondary": "#4A90D9",
        "teal": "#2E8B8B", "accent": "#C41E3A",
    },
    "warm": {
        "primary": "#8B4513", "secondary": "#D2691E",
        "teal": "#CD853F", "accent": "#B22222",
    },
    "nature": {
        "primary": "#2E5A35", "secondary": "#5B8C5A",
        "teal": "#3CB371", "accent": "#8B0000",
    },
    "creative": {
        "primary": "#4A148C", "secondary": "#7B1FA2",
        "teal": "#00BCD4", "accent": "#FF5722",
    },
}

def apply_theme(theme_name):
    """테마 적용 (C 딕셔너리 갱신)"""
    if theme_name not in THEMES:
        print(f"[WARN] Unknown theme: {theme_name}")
        return
    t = THEMES[theme_name]
    for k, v in t.items():
        C[k] = v
    C["primary_dark"] = darken(C["primary"], 0.3)
    C["primary_light"] = lighten(C["primary"], 0.85)
    C["secondary_dark"] = darken(C["secondary"], 0.25)
    C["secondary_light"] = lighten(C["secondary"], 0.80)
    C["teal_light"] = lighten(C["teal"], 0.80)
    C["accent_light"] = lighten(C["accent"], 0.80)
    print(f"[OK] Theme applied: {theme_name}")

def reset_theme():
    apply_theme("kpr_blue")

def list_themes():
    return list(THEMES.keys())


# ═══════════════════════════════════════════════════════════════
#  12. 검증
# ═══════════════════════════════════════════════════════════════

def validate_sequence(slide_info):
    """레이아웃 시퀀스 검증"""
    warnings = []
    if len(slide_info) < 3:
        return warnings
    for i in range(len(slide_info) - 2):
        if slide_info[i] == slide_info[i+1] == slide_info[i+2]:
            warnings.append(f"[WARN] 슬라이드 {i+1}~{i+3}: 동일 레이아웃 3연속 ({slide_info[i]})")
    return warnings
