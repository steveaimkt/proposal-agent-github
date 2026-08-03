제안요청서 폴더에 있는 $ARGUMENTS 폴더 내 파일을 분석한 후 HTML+Figma 제안서를 제작해줘

`generate` 스킬을 참조하여 7-Step 파이프라인을 **HTML→Figma 모드**로 실행하세요.

## 스마트 시작

1. `output/$ARGUMENTS/proposal_slides.json` **있으면** → Step 5 (HTML 렌더링)부터
2. `output/$ARGUMENTS/visualization_strategy.md` **있으면** → Step 5 (JSON 변환)부터
3. `output/$ARGUMENTS/proposal_script.md` **있으면** → Step 4 (디자인 전략)부터
4. `output/$ARGUMENTS/rfp_analysis.md` **있으면** → Step 2 (리서치)부터
5. **아무것도 없으면** → Step 1부터 전체 실행

## HTML→Figma 모드 파이프라인

Step 1~4: 분석 → 리서치 → 기획(승인) → 디자인 전략
Step 5: JSON 변환 + HTML 슬라이드 렌더링

```bash
python3 src/converters/script_to_json.py "output/$ARGUMENTS/proposal_script.md" \
    --viz-strategy "output/$ARGUMENTS/visualization_strategy.md" \
    --design-analysis "output/$ARGUMENTS/design_analysis.md"

python3 src/generators/html_slide_renderer.py "output/$ARGUMENTS/proposal_slides.json" \
    --output-dir "output/$ARGUMENTS/"
```

출력:
- `output/$ARGUMENTS/slides/slide_01.html` ~ `slide_NN.html` (개별 HTML)
- `output/$ARGUMENTS/preview.html` (통합 미리보기)

Step 6: QC 검수
Step 7: 수정 & Figma 변환 안내
- html.to.design 플러그인으로 Figma 변환
- Figma에서 미세 조정 (텍스트, 색상, 레이아웃)
- Figma → PNG 추출 → PPTX 조립 (필요 시)

## 진행 방식

각 단계 완료 후 **체크리스트 + 결과 요약**을 제시하고 사용자 컨펌 후 다음 단계로 진행.
