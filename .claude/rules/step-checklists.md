# 7-Step 체크리스트 통합 관리

오케스트레이터(generate 스킬)가 각 Step 완료 시 검증하는 체크리스트.
심각도: **MUST** (필수) / **SHOULD** (권장) / **NICE** (참고)

---

## Step 1: 킥오프 & 분석

| # | 항목 | 심각도 | 자동검증 |
|---|------|--------|---------|
| 1-1 | 프로젝트명 추출 | MUST | - |
| 1-2 | 발주처/클라이언트 추출 | MUST | - |
| 1-3 | 과업 범위 완전성 | MUST | - |
| 1-4 | (입찰) 평가 기준 배점표 정확성 | MUST | - |
| 1-5 | (마케팅) 마케팅 목표 + 타겟 정의 | MUST | - |
| 1-6 | Pain Point 3개 근거 기반 식별 | MUST | - |
| 1-7 | 프로젝트 유형 판별 (5종) | MUST | - |
| 1-8 | 예산 추출 | SHOULD | - |
| 1-9 | 일정 추출 | SHOULD | - |

---

## Step 2: 리서치

| # | 항목 | 심각도 | 자동검증 |
|---|------|--------|---------|
| 2-1 | 5대 영역 각각 2+ 데이터 포인트 | MUST | - |
| 2-2 | 모든 데이터에 출처 (기관명/URL/연도) | MUST | - |
| 2-3 | 경쟁사/벤치마킹 사례 3건+ | SHOULD | - |
| 2-4 | KPI 벤치마크 수치 포함 | SHOULD | - |
| 2-5 | 데이터 신뢰성 (최근 2년 이내) | SHOULD | - |

---

## Step 3: 콘텐츠 기획 (★ 핵심)

| # | 항목 | 심각도 | 자동검증 |
|---|------|--------|---------|
| 3-1 | SPARK-6 6-Part 구조 완성 | MUST | Part 수 확인 |
| 3-2 | Part별 비중 = 프로젝트 유형 가중치 | MUST | 비율 계산 |
| 3-3 | Win Theme 3개 → Pain Point 대응 | MUST | - |
| 3-4 | 모든 콘텐츠 슬라이드에 S-E-P 존재 | MUST | 필드 존재 확인 |
| 3-5 | Evidence에 출처 포함 | MUST | 출처 파싱 |
| 3-6 | Action Title: 인사이트 기반 (15~35자) | MUST | 길이 체크 |
| 3-7 | Part 3 필수 장표: Concept Reveal + Strategy Framework | MUST | - |
| 3-8 | Bridge: 모든 Part 전환점(5개)에 존재 | MUST | 카운트 |
| 3-9 | KPI 산출근거 + 출처 포함 | MUST | - |
| 3-10 | 패턴 다양성: 10종+ 패턴 사용 | SHOULD | 패턴 카운트 |
| 3-11 | 분위기 리듬: white 5장 연속 금지 | SHOULD | 연속 체크 |
| 3-12 | 총 슬라이드 수: 40~80장 범위 | SHOULD | 카운트 |
| 3-13 | Placeholder: [대괄호] 표준 | NICE | regex 검색 |

---

## Step 4: 디자인 전략

| # | 항목 | 심각도 | 자동검증 |
|---|------|--------|---------|
| 4-1 | (레퍼런스 있으면) design_analysis.md 생성 | MUST | 파일 존재 |
| 4-2 | 컬러 팔레트: Primary, Secondary 2색+ | SHOULD | - |
| 4-3 | 레이아웃 패턴 빈도순 3+ 분석 | SHOULD | - |
| 4-4 | visualization_strategy.md 생성 | MUST | 파일 존재 |
| 4-5 | 슬라이드 70%+ 에 권장 layout 지정 | MUST | 비율 계산 |
| 4-6 | 레이아웃 다양성: 10종+ 서로 다른 layout | SHOULD | 카운트 |
| 4-7 | title_body ≤ 30% | SHOULD | 비율 계산 |
| 4-8 | Dark/White 교대 패턴 유지 | NICE | - |

---

## Step 5: 제작

| # | 항목 | 심각도 | 자동검증 |
|---|------|--------|---------|
| 5-1 | JSON 슬라이드 수 = 스크립트 슬라이드 수 | MUST | 카운트 비교 |
| 5-2 | Win Theme 3개 파싱 | MUST | JSON 필드 확인 |
| 5-3 | S-E-P 분리 (story/evidence[]/promise) | MUST | 구조 확인 |
| 5-4 | Evidence 출처 분리 (text + source) | MUST | 필드 확인 |
| 5-5 | design_intent 채움률 80%+ | MUST | 비율 계산 |
| 5-6 | 도식화 전략 반영 (layout_hint 매칭) | MUST | 매칭 비교 |
| 5-7 | Bridge 보존 | SHOULD | 카운트 |
| 5-8 | HTML 슬라이드 수 일치 | MUST | 파일 카운트 |
| 5-9 | 텍스트 보존 (Action Title, S-E-P) | MUST | - |
| 5-10 | 레이아웃 적용 (design_intent 반영) | SHOULD | - |
| 5-11 | 16:9 비율 (1920×1080) | MUST | - |
| 5-12 | Pretendard 폰트 | NICE | - |

---

## Step 6: 검수

| # | 항목 | 심각도 | 자동검증 |
|---|------|--------|---------|
| 6-1 | Stage 1 (스크립트) 실행 | MUST | - |
| 6-2 | Stage 1.5 (도식화) 실행 | MUST | - |
| 6-3 | Stage 2 (JSON) 실행 | MUST | - |
| 6-4 | Stage 3 (HTML) 실행 | MUST | - |
| 6-5 | CRITICAL 건수 보고 | MUST | - |
| 6-6 | WARNING 건수 보고 | MUST | - |

---

## Step 7: 수정 & 최종

| # | 항목 | 심각도 | 자동검증 |
|---|------|--------|---------|
| 7-1 | CRITICAL 0건 | MUST | - |
| 7-2 | WARNING: 해결 또는 사용자 승인 | MUST | - |
| 7-3 | 최종 preview.html 열기 | MUST | - |
| 7-4 | 산출물 전체 목록 제시 | SHOULD | - |

---

## 컨펌 요청 포맷 (통일)

```
═══ Step N 완료: [Step 이름] ═══

📋 업무 완료 내역:
- [완료된 작업 1]
- [완료된 작업 2]

✅ 체크리스트 (N/M 달성):
[x] 항목 1 — 달성
[x] 항목 2 — 달성
[ ] 항목 3 — 미달성 (사유)

📊 핵심 결과:
- [핵심 수치/결과]

🔍 확인 사항:
- [사용자가 검토할 사항]

💬 요청 사항:
- [사용자에게 요청할 사항]

→ 다음 단계: Step N+1 [이름]
→ 진행하시겠습니까?
```

## PASS/FAIL 기준

- **PASS**: 모든 MUST 항목 달성
- **WARNING**: MUST 달성, SHOULD 1개+ 미달성
- **FAIL**: MUST 1개+ 미달성 → 수정 후 재검증
