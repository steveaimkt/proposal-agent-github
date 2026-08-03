"""디자인 설정 모듈"""

from .kpr_style import (
    KPRDesignStyle,
    DEFAULT_KPR_STYLE,
    PHASE_STYLES,
    get_phase_style,
    export_to_pptx_theme,
    ColorPalette,
    Typography,
    Layout,
    SlideBackground,
    LayoutType,
)

__all__ = [
    "KPRDesignStyle",
    "DEFAULT_KPR_STYLE",
    "PHASE_STYLES",
    "get_phase_style",
    "export_to_pptx_theme",
    "ColorPalette",
    "Typography",
    "Layout",
    "SlideBackground",
    "LayoutType",
]
