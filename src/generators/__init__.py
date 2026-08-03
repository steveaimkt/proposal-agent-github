"""PPTX/HTML 생성 모듈"""

from .template_manager import TemplateManager
from .pptx_generator import PPTXGenerator
from .chart_generator import ChartGenerator

# HTML/Figma 모듈 (optional — google-generativeai, playwright 필요)
# from .slide_kit_html import *
# from .html_enhancer import enhance_html
# from .figma_exporter import export_to_figma, export_to_figma_json

__all__ = ["TemplateManager", "PPTXGenerator", "ChartGenerator"]
