---
paths:
  - "output/**/*.html"
  - "output/**/*.json"
  - "src/generators/html_slide_renderer.py"
  - "src/converters/script_to_json.py"
---

# HTML → Figma 모드 (v7.0)

## 개요
`/pf` 커맨드로 실행. 2-Pass 도식화 파이프라인 → proposal_slides.json → HTML 슬라이드 → Figma 변환 → PPTX.

## 파이프라인

```
proposal_script.md (Planner 출력, 사용자 승인)
  ↓
Design Analyzer → design_analysis.md (컬러, 레이아웃, 도식 스타일)
  ↓
Visualizer → visualization_strategy.md (슬라이드별 도식 전략)
  ↓
Converter → proposal_slides.json (v2.0, 도식 전략 반영)
  ↓
html_slide_renderer.py
  → 개별 HTML 슬라이드 (output/테스트 XX/slides/slide_01.html ~ slide_NN.html)
  → 통합 미리보기 (output/테스트 XX/preview.html)
  ↓
사용자: html.to.design 플러그인으로 Figma 변환
  → Figma에서 미세 조정 (텍스트/색상/레이아웃)
  ↓
Figma → PNG 추출 → python-pptx로 PPTX 조립
```

## 실행

```bash
python3 src/generators/html_slide_renderer.py "output/테스트 XX/proposal_slides.json" \
    --output-dir "output/테스트 XX/"
```

## 디자인 시스템

CSS 변수로 관리. proposal_slides.json에 `design` 키가 있으면 커스텀 적용 (design_analysis.md 기반):

```json
{
  "design": {
    "colors": {
      "primary": "#002C5F",
      "secondary": "#00AAD2",
      "teal": "#00A19C",
      "accent": "#E63312",
      "dark": "#1A1A1A",
      "light": "#F5F5F5"
    }
  },
  "slides": [...]
}
```

## 도식화

### Mermaid (인라인 렌더링)
슬라이드 layout이 "mermaid"일 때 Mermaid.js CDN으로 자동 렌더링:
```json
{
  "layout": "mermaid",
  "content": {
    "mermaid_code": "graph LR\n  A-->B-->C"
  }
}
```

### Plotly (차트 삽입)
layout이 "data_chart"일 때 Plotly.js CDN으로 렌더링:
```json
{
  "layout": "data_chart",
  "content": {
    "chart_type": "bar",
    "data": [{"label": "A", "value": 100}, {"label": "B", "value": 200}],
    "title": "차트 제목"
  }
}
```
