제안요청서 폴더에 있는 $ARGUMENTS 폴더 내 파일을 분석하여 제안서를 제작합니다.

`generate` 스킬을 참조하여 7-Step 파이프라인을 실행하세요.

---

## 진행 방식

모든 단계를 **하나씩 순차적으로** 진행합니다.
각 단계 완료 후 **체크리스트 + 결과 요약 + 확인 사항**을 제시하고, 사용자 컨펌을 받은 후 다음 단계로 넘어갑니다.

---

## Step 0: 킥오프

1. 제안서 유형 선택 — AskUserQuestion으로 질문:
   - **입찰 제안서**: RFP(제안요청서) 기반
   - **마케팅 제안서**: 마케팅 플랜/브리핑 기반

2. 스마트 시작 — 기존 산출물 감지:
   - `output/$ARGUMENTS/proposal_slides.json` **있으면** → Step 5 (HTML 렌더링)부터
   - `output/$ARGUMENTS/visualization_strategy.md` **있으면** → Step 5 (JSON 변환)부터
   - `output/$ARGUMENTS/proposal_script.md` **있으면** → Step 4 (디자인 전략)부터
   - `output/$ARGUMENTS/rfp_analysis.md` 또는 `mkt_analysis.md` **있으면** → Step 2 (리서치)부터
   - **아무것도 없으면** → Step 1부터 전체 실행

3. 입력 폴더 파일 목록 제시:
   - `제안요청서/$ARGUMENTS/` 내 모든 파일 나열

---

## Step 1: 킥오프 & 분석 → `analyst` 스킬

- (입찰) `제안요청서/$ARGUMENTS/` 내 모든 PDF 분석 → `output/$ARGUMENTS/rfp_analysis.md`
- (마케팅) PDF 분석 또는 사용자 브리핑 수집 → `output/$ARGUMENTS/mkt_analysis.md`

**체크리스트 제시 후 컨펌 요청**

---

## Step 2: 리서치 → `research` 스킬

- 분석 결과 기반 5대 영역 웹 리서치
- 출력: `output/$ARGUMENTS/research_brief.md`

**체크리스트 제시 후 컨펌 요청**

---

## Step 3: 콘텐츠 기획 → `script` 스킬

- SPARK-6 프레임워크 + Win Theme + S-E-P + Action Title
- 출력: `output/$ARGUMENTS/proposal_script.md`

**★ 반드시 사용자 승인 필요 ★**
- 목차, Win Theme, 슬라이드 수, KPI 요약 제시
- "승인" 또는 "진행해" → Step 4로
- 수정 요청 시 반영 후 재확인

---

## Step 4: 디자인 전략 → `design-analyzer` + `visualizer` 스킬

- (4a) `디자인 레퍼런스/` 폴더 확인 → `output/$ARGUMENTS/design_analysis.md`
  - 파일 있으면: 분석
  - 비어있으면: 기본 디자인 시스템 적용
- (4b) 도식화 전략 수립 → `output/$ARGUMENTS/visualization_strategy.md`

**체크리스트 제시 후 컨펌 요청**

---

## Step 5: 제작 → `convert` 스킬 + HTML 렌더러

```bash
python3 src/converters/script_to_json.py "output/$ARGUMENTS/proposal_script.md" \
    --viz-strategy "output/$ARGUMENTS/visualization_strategy.md" \
    --design-analysis "output/$ARGUMENTS/design_analysis.md"
```

```bash
python3 src/generators/html_slide_renderer.py "output/$ARGUMENTS/proposal_slides.json" \
    --output-dir "output/$ARGUMENTS/"
```

출력:
- `output/$ARGUMENTS/proposal_slides.json`
- `output/$ARGUMENTS/slides/slide_01.html` ~ `slide_NN.html`
- `output/$ARGUMENTS/preview.html`

**preview.html 열기 + 체크리스트 제시 후 컨펌 요청**

---

## Step 6: 검수 → `qc` 스킬

- Stage 1: 스크립트 콘텐츠 검수
- Stage 1.5: 도식화 파이프라인 검수
- Stage 2: JSON 변환 정확성
- Stage 3: HTML 시각 품질
- 검수 리포트 출력

**검수 결과 제시 → 수정 여부 컨펌 요청**

---

## Step 7: 수정 & 최종 납품

- CRITICAL 이슈 즉시 수정
- WARNING 사용자 판단 후 수정
- 최종 결과물 열기

**최종 컨펌 → 완료**
