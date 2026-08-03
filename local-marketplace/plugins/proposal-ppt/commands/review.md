---
description: 생성된 제안서(PPTX/HTML)를 QC 검수합니다 — 겹침, 공백, 설득력, 구조 점검
argument-hint: <테스트 폴더명> [--format pptx|html]
allowed-tools: [Read, Glob, Grep, Bash, Edit]
---

# 제안서 QC 검수

사용자가 이 커맨드를 다음 인자와 함께 호출했습니다: $ARGUMENTS

## STEP 1: 인자 파싱

- 첫 번째 인자: 테스트 폴더명 (예: "테스트 01")
- `--format`: pptx (기본) 또는 html
- 검수 대상 스크립트: `output/{폴더명}/generate_제안서.py` (pptx) 또는 `output/{폴더명}/generate_제안서_html.py` (html)

## STEP 2: 생성 스크립트 전체 읽기

해당 `generate_제안서*.py` 스크립트를 Read로 전체 읽습니다.

## STEP 3: 7대 QC 체크리스트 검수

### CHECK 1: 겹침/공백 방지 (레이아웃)
- [ ] HIGHLIGHT → 다음 요소 간격 ≥ 0.75" (PPTX) / 108px (HTML)
- [ ] COLS → 다음 요소 간격 ≥ 0.30" / 43px
- [ ] MT 높이가 줄 수에 맞음 (3줄=1.1", 4줄=1.4", 5줄=1.7")
- [ ] 44pt 제목 18자 초과 시 2줄 분리
- [ ] 하단 공백 > 0.5" → IMG_PH 또는 HIGHLIGHT로 채움
- [ ] 배경색 ≠ 카드 색상 (충돌 없음)

### CHECK 2: Impact-8 구조 완성도
- [ ] Phase 0~7 모두 포함
- [ ] 각 Phase에 섹션 구분자 (slide_section_divider) 존재
- [ ] Phase별 최소 장수 충족 (총 40~80장)
- [ ] Phase 4 (ACTION)가 전체의 35~45% 차지

### CHECK 3: 설득력 — C-E-I 프레임워크
- [ ] 모든 Action Title이 Claim(인사이트 기반 문장형)
- [ ] Topic Title 사용 없음 ("~~의 현황", "~~에 대하여" 등 금지)
- [ ] Evidence: 각 Phase에 데이터/수치/출처 1개 이상 포함
- [ ] Impact: 발주처 관점 가치 연결

### CHECK 4: Win Theme 일관성
- [ ] WIN dict 3개 키 정의
- [ ] Phase 1에서 Win Theme 명확 정의
- [ ] Phase 3에서 전략-Win Theme 연결
- [ ] Phase 6에서 Win Theme별 증거 제시
- [ ] 섹션 구분자에 win_theme_key 할당

### CHECK 5: Phase 3 필수 컨셉 장표 (3종)
- [ ] Concept Reveal — 다크 배경, 대형 키워드, 순환 카드
- [ ] Strategy Synergy Map — Win Theme 3개 연결 구조
- [ ] Big Idea Reveal — 중앙 컨셉 + 3-Step 카드

### CHECK 6: 코드 규칙 준수
- [ ] `from src.generators.slide_kit import *` (또는 slide_kit_html) 사용
- [ ] RGBColor/HEX 하드코딩 없음 → C["primary"] 등 상수 사용
- [ ] FONT 상수 사용 (맑은 고딕 등 금지)
- [ ] 헬퍼 함수 재정의 없음
- [ ] [대괄호] 플레이스홀더 (OOO/XXX 금지)
- [ ] PPTX: Inches() 좌표 / HTML: px 좌표

### CHECK 7: Phase 간 내러티브 연결
- [ ] 섹션 구분자 story 필드에 브릿지 문장 포함
- [ ] Phase 흐름이 논리적 (문제→전략→실행→관리→증명→투자)

## STEP 4: 검수 결과 리포트

### 출력 형식

```
## 🔍 제안서 QC 검수 결과: {폴더명}

### 총평: ⭐⭐⭐⭐☆ (X/7 통과)

| # | 항목 | 결과 | 비고 |
|---|------|------|------|
| 1 | 레이아웃 (겹침/공백) | ✅/⚠️/❌ | 상세 |
| 2 | Impact-8 구조 | ✅/⚠️/❌ | 상세 |
| 3 | C-E-I 설득력 | ✅/⚠️/❌ | 상세 |
| 4 | Win Theme 일관성 | ✅/⚠️/❌ | 상세 |
| 5 | Phase 3 컨셉 장표 | ✅/⚠️/❌ | 상세 |
| 6 | 코드 규칙 | ✅/⚠️/❌ | 상세 |
| 7 | 내러티브 연결 | ✅/⚠️/❌ | 상세 |

### 수정 필요 사항 (우선순위순)
1. ...
2. ...
```

## STEP 5: 자동 수정 제안

검수에서 발견된 문제점을 사용자에게 보고하고, "수정할까요?"라고 물어봅니다.
사용자가 동의하면 스크립트를 직접 수정하고 재실행합니다.
