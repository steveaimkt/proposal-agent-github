output/$ARGUMENTS 폴더의 generate_제안서.py 스크립트를 읽고 QC 검수해줘.

## 자동 검증 (2단계)

먼저 자동 검증 도구를 순차 실행하세요:

### Stage 1: 코드 레벨 검증 (PPTX 생성 전)
```bash
python3 tools/validate_script.py "output/$ARGUMENTS/generate_제안서.py"
```
- CRITICAL 있으면 즉시 수정 후 재검증
- WARNING은 수정 권장 사항으로 리포트

### Stage 2: 시각 레벨 검증 (레이아웃 분석)
```bash
python3 tools/visual_check.py "output/$ARGUMENTS/generate_제안서.py"
```
- Y좌표 넘침, Phase별 분량, 레이아웃 다양성 검증

## 수동 검증 (7대 체크리스트)

자동 검증 후 수동으로 7대 체크리스트를 검수하세요:
1. 레이아웃 — 겹침/넘침/공백
2. Impact-8 구조 — Phase 0~7 완성도
3. C-E-I 설득력 — Claim→Evidence→Impact
4. Win Theme 일관성 — 3대 메시지 반복
5. Phase 3 컨셉장표 — 3종 포함 여부
6. 코드규칙 — COLS body list, 함수 시그니처
7. 내러티브 연결 — Bridge 문장, 스토리 흐름

## 결과 리포트
자동 검증 결과 + 수동 검수 결과를 통합하여 리포트를 출력하세요.