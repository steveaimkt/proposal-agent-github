제안요청서 폴더에 있는 $ARGUMENTS 폴더 내 파일을 분석한 후 제안서를 제작해줘

`generate` 스킬을 참조하여 7-Step 파이프라인을 **입찰 제안서** 모드로 실행하세요.

## 스마트 시작

아래 조건에 따라 시작 단계를 결정:

1. `output/$ARGUMENTS/proposal_slides.json` **있으면** → Step 5 (HTML 렌더링)부터
2. `output/$ARGUMENTS/visualization_strategy.md` **있으면** → Step 5 (JSON 변환)부터
3. `output/$ARGUMENTS/proposal_script.md` **있으면** → Step 4 (디자인 전략)부터
4. `output/$ARGUMENTS/rfp_analysis.md` **있으면** → Step 2 (리서치)부터
5. **아무것도 없으면** → Step 1부터 전체 실행

## 모드

- 기본: JSON + HTML 렌더링
- `--format pptx` 옵션 시: PPTX 모드 (designer 스킬)

## 진행 방식

각 단계 완료 후 **체크리스트 + 결과 요약**을 제시하고 사용자 컨펌 후 다음 단계로 진행.
Step 3(콘텐츠 기획)은 **★ 필수 승인** 단계.
