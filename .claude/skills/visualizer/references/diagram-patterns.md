# 도식화 패턴 CSS 레퍼런스

## 2x2 매트릭스

```css
.matrix-2x2 {
  display: grid;
  grid-template-columns: 1fr 1fr;
  grid-template-rows: 1fr 1fr;
  gap: 12px;
  width: 100%;
  aspect-ratio: 16/9;
  position: relative;
}
.matrix-cell {
  border-radius: 12px;
  padding: 24px;
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  font-weight: 600;
  font-size: 20px;
}
.matrix-cell.q1 { background: var(--primary); color: var(--white); }
.matrix-cell.q2 { background: var(--secondary); color: var(--white); }
.matrix-cell.q3 { background: var(--teal); color: var(--white); }
.matrix-cell.q4 { background: var(--light); color: var(--dark); }
.matrix-axis-y {
  position: absolute; left: -40px; top: 50%;
  transform: rotate(-90deg) translateX(-50%);
  font-size: 14px; color: var(--gray);
}
.matrix-axis-x {
  position: absolute; bottom: -30px; left: 50%;
  transform: translateX(-50%);
  font-size: 14px; color: var(--gray);
}
```

## 원형 사이클

```css
.cycle-diagram {
  width: 400px; height: 400px;
  position: relative; margin: 40px auto;
}
.cycle-center {
  position: absolute;
  top: 50%; left: 50%;
  transform: translate(-50%, -50%);
  width: 120px; height: 120px;
  background: var(--primary);
  color: var(--white);
  border-radius: 50%;
  display: flex; align-items: center; justify-content: center;
  font-weight: 700; font-size: 16px; text-align: center;
}
.cycle-item {
  position: absolute;
  width: 100px; height: 100px;
  background: var(--secondary);
  color: var(--white);
  border-radius: 50%;
  display: flex; align-items: center; justify-content: center;
  font-weight: 600; font-size: 14px;
  top: calc(50% + 140px * cos(calc(var(--i) * 90deg - 90deg)) - 50px);
  left: calc(50% + 140px * sin(calc(var(--i) * 90deg - 90deg)) - 50px);
}
```

## 퍼널

```css
.funnel {
  display: flex; flex-direction: column;
  align-items: center; gap: 4px;
  padding: 20px;
}
.funnel-step {
  padding: 16px 24px;
  text-align: center;
  font-weight: 600;
  font-size: 18px;
  color: var(--white);
  border-radius: 4px;
  transition: width 0.3s;
}
.funnel-step:nth-child(1) { background: var(--primary); }
.funnel-step:nth-child(2) { background: var(--secondary); }
.funnel-step:nth-child(3) { background: var(--teal); }
.funnel-step:nth-child(4) { background: var(--accent); }
```

## 피라미드

```css
.pyramid {
  display: flex; flex-direction: column;
  align-items: center; gap: 4px;
  padding: 20px;
}
.pyramid-level {
  padding: 16px 24px;
  text-align: center;
  font-weight: 600;
  color: var(--white);
  clip-path: polygon(5% 0%, 95% 0%, 100% 100%, 0% 100%);
}
.pyramid-level:nth-child(1) { background: var(--primary); }
.pyramid-level:nth-child(2) { background: var(--secondary); }
.pyramid-level:nth-child(3) { background: var(--teal); }
.pyramid-level:nth-child(4) { background: var(--light); color: var(--dark); }
```

## 방사형 (Hub & Spoke)

```css
.hub-spoke {
  width: 500px; height: 500px;
  position: relative; margin: 20px auto;
}
.hub {
  position: absolute;
  top: 50%; left: 50%;
  transform: translate(-50%, -50%);
  width: 140px; height: 140px;
  background: var(--primary);
  color: var(--white);
  border-radius: 50%;
  display: flex; align-items: center; justify-content: center;
  font-weight: 700; font-size: 18px;
  z-index: 2;
}
.spoke {
  position: absolute;
  width: 110px; height: 110px;
  background: var(--light);
  border: 2px solid var(--secondary);
  border-radius: 50%;
  display: flex; align-items: center; justify-content: center;
  font-weight: 600; font-size: 13px;
  text-align: center;
}
```

## 프로그레스/게이지

```css
.progress-bar {
  height: 24px;
  background: var(--light);
  border-radius: 12px;
  overflow: hidden;
  margin: 8px 0;
}
.progress-fill {
  height: 100%;
  background: linear-gradient(90deg, var(--primary), var(--secondary));
  border-radius: 12px;
  display: flex; align-items: center;
  padding-left: 12px;
  color: var(--white);
  font-size: 12px; font-weight: 600;
}
```

## 체크리스트/상태 표시

```css
.checklist { list-style: none; padding: 0; }
.checklist li {
  padding: 12px 16px 12px 48px;
  position: relative;
  font-size: 16px;
  border-bottom: 1px solid var(--light-gray);
}
.checklist li::before {
  content: '✓';
  position: absolute; left: 16px; top: 12px;
  width: 24px; height: 24px;
  background: var(--teal);
  color: var(--white);
  border-radius: 50%;
  display: flex; align-items: center; justify-content: center;
  font-size: 14px; font-weight: 700;
}
.checklist li.pending::before {
  content: ''; background: var(--light-gray);
}
```

---

## 대형 수치 통계 카드 (Stat Callout)

레퍼런스: 세이브더칠드런 제안서 p.7 — 다크 배경 위 초대형 숫자

```css
.stat-callout-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 24px;
  padding: 40px;
}
.stat-callout {
  text-align: center;
  padding: 32px 24px;
}
.stat-callout .stat-label {
  font-size: 14px;
  color: var(--muted, #9B9B9B);
  font-weight: 500;
  margin-bottom: 8px;
  text-transform: uppercase;
  letter-spacing: 1px;
}
.stat-callout .stat-number {
  font-size: 64px;
  font-weight: 900;
  color: var(--white, #fff);
  line-height: 1.1;
}
.stat-callout .stat-unit {
  font-size: 28px;
  font-weight: 700;
  color: var(--secondary);
}
.stat-callout .stat-desc {
  font-size: 16px;
  color: var(--muted, #9B9B9B);
  margin-top: 8px;
}
```

## 데이터→인사이트 플로우 (Data-to-Insight Flow)

레퍼런스: 세이브더칠드런 p.8 — 통계 박스 → 화살표 → 해석 박스 가로 흐름

```css
.data-insight-flow {
  display: flex;
  flex-direction: column;
  gap: 20px;
  padding: 32px;
}
.data-insight-row {
  display: grid;
  grid-template-columns: 200px 60px 1fr;
  align-items: center;
  gap: 0;
}
.data-box {
  background: var(--light, #F5F5F5);
  border-radius: 12px;
  padding: 20px 24px;
  text-align: center;
}
.data-box .data-value {
  font-size: 36px;
  font-weight: 900;
  color: var(--primary);
}
.data-box .data-label {
  font-size: 14px;
  color: var(--dark);
  margin-top: 4px;
}
.data-arrow {
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 24px;
  color: var(--accent, #E63312);
}
.insight-box {
  background: var(--accent, #E63312);
  color: var(--white);
  border-radius: 12px;
  padding: 20px 24px;
}
.insight-box .insight-title {
  font-size: 20px;
  font-weight: 700;
  margin-bottom: 4px;
}
.insight-box .insight-desc {
  font-size: 15px;
  opacity: 0.9;
}
```

## Before/After 비교 (AS-IS / TO-BE)

레퍼런스: 국가유산교육 pp.4-6, 세이브더칠드런 p.42

```css
.before-after {
  display: grid;
  grid-template-columns: 1fr 60px 1fr;
  gap: 0;
  height: 100%;
}
.ba-panel {
  padding: 40px 32px;
  display: flex;
  flex-direction: column;
  gap: 20px;
}
.ba-panel.before {
  background: var(--light, #F5F5F5);
  color: var(--dark);
}
.ba-panel.after {
  background: var(--primary);
  color: var(--white);
}
.ba-panel .ba-year {
  font-size: 18px;
  font-weight: 700;
  opacity: 0.7;
  text-transform: uppercase;
}
.ba-panel .ba-title {
  font-size: 28px;
  font-weight: 900;
}
.ba-arrow {
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--dark, #1A1A1A);
}
.ba-arrow::after {
  content: '▶';
  font-size: 32px;
  color: var(--secondary);
}
```

## 3-원 벤 다이어그램 (Venn 3-Circle)

레퍼런스: 세이브더칠드런 p.6, 국가유산교육 pp.9-10

```css
.venn-3 {
  width: 500px;
  height: 440px;
  position: relative;
  margin: 20px auto;
}
.venn-circle {
  position: absolute;
  width: 260px;
  height: 260px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 700;
  font-size: 18px;
  text-align: center;
  opacity: 0.85;
}
.venn-circle:nth-child(1) {
  top: 0; left: 50%;
  transform: translateX(-50%);
  background: var(--primary);
  color: var(--white);
}
.venn-circle:nth-child(2) {
  bottom: 0; left: 10%;
  background: var(--secondary);
  color: var(--white);
}
.venn-circle:nth-child(3) {
  bottom: 0; right: 10%;
  background: var(--teal);
  color: var(--white);
}
.venn-center-label {
  position: absolute;
  top: 55%; left: 50%;
  transform: translate(-50%, -50%);
  font-size: 14px;
  font-weight: 900;
  color: var(--white);
  z-index: 2;
  text-align: center;
  background: rgba(0,0,0,0.3);
  padding: 8px 16px;
  border-radius: 8px;
}
```

## 3단 스텝 카드 (Step Cards 3-Column)

레퍼런스: 세이브더칠드런 pp.26-32 — STEP 1/2/3 반복 패턴

```css
.step-cards-3 {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 24px;
  padding: 20px;
}
.step-card {
  border-radius: 16px;
  overflow: hidden;
  background: var(--white, #fff);
  box-shadow: 0 4px 20px rgba(0,0,0,0.08);
}
.step-card .step-image {
  width: 100%;
  height: 200px;
  object-fit: cover;
  background: var(--light, #F5F5F5);
}
.step-card .step-label {
  background: var(--accent, #E63312);
  color: var(--white);
  padding: 8px 16px;
  font-size: 14px;
  font-weight: 700;
  text-transform: uppercase;
}
.step-card .step-body {
  padding: 20px;
}
.step-card .step-title {
  font-size: 20px;
  font-weight: 800;
  color: var(--dark);
  margin-bottom: 8px;
}
.step-card .step-desc {
  font-size: 15px;
  color: var(--dark);
  line-height: 1.6;
}
```

## 적층 기반 블록 (Stacked Foundation Blocks)

레퍼런스: 세이브더칠드런 p.10 — 건축 메타포로 개념 계층 표현

```css
.foundation-blocks {
  display: flex;
  flex-direction: column-reverse;
  align-items: center;
  gap: 8px;
  padding: 40px;
}
.foundation-block {
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 24px 32px;
  border-radius: 12px;
  font-weight: 700;
  font-size: 20px;
  text-align: center;
  transition: width 0.3s;
}
.foundation-block:nth-child(1) {
  width: 100%;
  background: var(--primary);
  color: var(--white);
  font-size: 24px;
}
.foundation-block:nth-child(2) {
  width: 75%;
  background: var(--secondary);
  color: var(--white);
}
.foundation-block:nth-child(3) {
  width: 50%;
  background: var(--teal);
  color: var(--white);
}
.foundation-block .block-sub {
  display: flex;
  gap: 12px;
  margin-top: 8px;
}
.foundation-block .block-sub span {
  background: rgba(255,255,255,0.2);
  padding: 4px 12px;
  border-radius: 6px;
  font-size: 14px;
}
```

## 아이콘 대시보드 행 (Icon Dashboard Row)

레퍼런스: 국가유산교육 pp.43, 55, 65 — 네이비 아이콘 뱃지 + 라벨 행

```css
.icon-dashboard {
  display: flex;
  justify-content: center;
  gap: 40px;
  padding: 32px;
}
.icon-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12px;
  max-width: 140px;
}
.icon-badge {
  width: 72px;
  height: 72px;
  background: var(--primary);
  border-radius: 16px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 32px;
  color: var(--white);
}
.icon-item .icon-label {
  font-size: 15px;
  font-weight: 700;
  color: var(--dark);
  text-align: center;
  line-height: 1.3;
}
.icon-item .icon-desc {
  font-size: 13px;
  color: var(--muted, #9B9B9B);
  text-align: center;
}
```

## 수렴 다이어그램 (Convergence Diagram)

레퍼런스: 세이브더칠드런 p.9 — 여러 요소가 하나로 수렴

```css
.convergence {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 16px;
  padding: 32px;
}
.convergence-inputs {
  display: flex;
  gap: 16px;
  justify-content: center;
}
.convergence-input {
  background: var(--accent, #E63312);
  color: var(--white);
  padding: 12px 24px;
  border-radius: 24px;
  font-weight: 700;
  font-size: 16px;
}
.convergence-arrow {
  font-size: 32px;
  color: var(--muted, #9B9B9B);
}
.convergence-output {
  background: var(--light, #F5F5F5);
  border-radius: 20px;
  padding: 32px 48px;
  max-width: 600px;
  text-align: center;
  position: relative;
}
.convergence-output::before {
  content: '';
  position: absolute;
  top: -12px;
  left: 50%;
  transform: translateX(-50%);
  border-left: 12px solid transparent;
  border-right: 12px solid transparent;
  border-bottom: 12px solid var(--light, #F5F5F5);
}
.convergence-output .conv-text {
  font-size: 18px;
  line-height: 1.6;
  color: var(--dark);
}
.convergence-result {
  background: var(--primary);
  color: var(--white);
  padding: 16px 40px;
  border-radius: 12px;
  font-size: 22px;
  font-weight: 900;
}
```

## 벤토 그리드 2×2 (Bento Grid)

레퍼런스: 이미지 레퍼런스 (다운로드 4,5) + template-slide-generator

```css
.bento-grid-2x2 {
  display: grid;
  grid-template-columns: 1fr 1fr;
  grid-template-rows: 1fr 1fr;
  gap: 24px;
  padding: 20px;
  height: 100%;
}
.bento-card {
  border-radius: 20px;
  overflow: hidden;
  position: relative;
  background: var(--light, #F5F5F5);
}
.bento-card .bento-image {
  width: 100%;
  height: 60%;
  object-fit: cover;
  background: var(--dark);
}
.bento-card .bento-body {
  padding: 20px 24px;
}
.bento-card .bento-title {
  font-size: 22px;
  font-weight: 800;
  color: var(--dark);
  margin-bottom: 6px;
}
.bento-card .bento-desc {
  font-size: 15px;
  color: var(--muted, #9B9B9B);
  line-height: 1.5;
}
```

## 벤토 그리드 비대칭 (Bento Grid Asymmetric)

레퍼런스: template-slide-generator + 이미지 레퍼런스

```css
.bento-grid-asym {
  display: grid;
  grid-template-columns: 1.4fr 1fr;
  grid-template-rows: repeat(3, 1fr);
  gap: 24px;
  padding: 20px;
  height: 100%;
}
.bento-card-wide {
  grid-row: 1 / -1;
  border-radius: 20px;
  overflow: hidden;
  background: var(--dark, #1A1A1A);
  color: var(--white);
  padding: 40px 32px;
  display: flex;
  flex-direction: column;
  justify-content: flex-end;
}
.bento-card-wide .bento-title {
  font-size: 28px;
  font-weight: 900;
  margin-bottom: 8px;
}
.bento-card-wide .bento-desc {
  font-size: 16px;
  opacity: 0.8;
}
.bento-card-small {
  border-radius: 16px;
  background: var(--light, #F5F5F5);
  padding: 24px;
  display: flex;
  flex-direction: column;
  justify-content: center;
}
.bento-card-small .bento-title {
  font-size: 18px;
  font-weight: 800;
  color: var(--dark);
}
.bento-card-small .bento-desc {
  font-size: 14px;
  color: var(--muted, #9B9B9B);
  margin-top: 4px;
}
```

## 수평 타임라인 (Horizontal Timeline with Nodes)

레퍼런스: 세이브더칠드런 p.22, 52, 국가유산교육 p.24

```css
.h-timeline {
  display: flex;
  align-items: flex-start;
  position: relative;
  padding: 60px 40px 40px;
}
.h-timeline::before {
  content: '';
  position: absolute;
  top: 80px;
  left: 60px;
  right: 60px;
  height: 4px;
  background: var(--primary);
}
.timeline-node {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  position: relative;
  z-index: 1;
}
.timeline-dot {
  width: 20px;
  height: 20px;
  background: var(--primary);
  border: 4px solid var(--white, #fff);
  border-radius: 50%;
  box-shadow: 0 0 0 3px var(--primary);
  margin-bottom: 16px;
}
.timeline-node .tl-date {
  font-size: 14px;
  font-weight: 700;
  color: var(--primary);
  margin-bottom: 4px;
}
.timeline-node .tl-title {
  font-size: 16px;
  font-weight: 800;
  color: var(--dark);
  text-align: center;
  margin-bottom: 4px;
}
.timeline-node .tl-desc {
  font-size: 13px;
  color: var(--muted, #9B9B9B);
  text-align: center;
  max-width: 160px;
}
.timeline-node.active .timeline-dot {
  background: var(--accent, #E63312);
  box-shadow: 0 0 0 3px var(--accent, #E63312);
  width: 28px;
  height: 28px;
}
```

## 좌우 비교 (Left-Right Comparison)

레퍼런스: template-slide-generator + 세이브더칠드런 p.42

```css
.lr-comparison {
  display: grid;
  grid-template-columns: 1fr auto 1fr;
  gap: 0;
  height: 100%;
}
.lr-panel {
  padding: 40px 32px;
  display: flex;
  flex-direction: column;
  gap: 16px;
}
.lr-panel .lr-header {
  font-size: 24px;
  font-weight: 900;
  padding-bottom: 12px;
  border-bottom: 3px solid currentColor;
}
.lr-panel .lr-item {
  padding: 12px 0;
  font-size: 16px;
  line-height: 1.6;
}
.lr-divider {
  width: 2px;
  background: var(--border, #E8E8E8);
  position: relative;
}
.lr-divider .vs-badge {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  background: var(--dark, #1A1A1A);
  color: var(--white);
  width: 48px;
  height: 48px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 900;
  font-size: 14px;
}
```

## 플로우차트 3단계 (Flowchart 3-Stage with Arrows)

레퍼런스: template-slide-generator + 국가유산교육 pp.23, 36, 38

```css
.flowchart-3 {
  display: grid;
  grid-template-columns: 1fr 80px 1fr 80px 1fr;
  align-items: center;
  gap: 0;
  padding: 32px;
}
.flow-card {
  background: var(--white, #fff);
  border: 2px solid var(--border, #E8E8E8);
  border-top: 4px solid var(--primary);
  border-radius: 16px;
  padding: 32px 24px;
  text-align: center;
}
.flow-card .flow-step {
  font-size: 14px;
  font-weight: 700;
  color: var(--primary);
  margin-bottom: 8px;
  text-transform: uppercase;
}
.flow-card .flow-title {
  font-size: 22px;
  font-weight: 900;
  color: var(--dark);
  margin-bottom: 8px;
}
.flow-card .flow-desc {
  font-size: 15px;
  color: var(--muted, #9B9B9B);
  line-height: 1.5;
}
.flow-arrow {
  display: flex;
  align-items: center;
  justify-content: center;
}
.flow-arrow::after {
  content: '';
  width: 40px;
  height: 40px;
  border-top: 3px solid var(--primary);
  border-right: 3px solid var(--primary);
  transform: rotate(45deg);
}
```

## 다크 내러티브 슬라이드 (Dark Narrative)

레퍼런스: 세이브더칠드런 pp.11-14 — 시네마틱 페이싱

```css
.dark-narrative {
  background: var(--dark, #1A1A1A);
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  min-height: 100%;
  padding: 80px 120px;
  text-align: center;
}
.dark-narrative .dn-text {
  font-size: 28px;
  font-weight: 500;
  color: var(--white, #fff);
  line-height: 1.8;
}
.dark-narrative .dn-text .dn-highlight {
  color: var(--accent, #E63312);
  font-weight: 800;
}
.dark-narrative .dn-number {
  font-size: 72px;
  font-weight: 900;
  color: var(--white);
  margin: 24px 0;
}
```

## 프라이싱/비교 카드 (Pricing Comparison)

레퍼런스: 이미지 레퍼런스 (다운로드 5) — 2-tier 가격 카드

```css
.pricing-cards {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 32px;
  padding: 40px;
  align-items: start;
}
.pricing-card {
  border-radius: 20px;
  padding: 40px 32px;
  border: 2px solid var(--border, #E8E8E8);
}
.pricing-card.featured {
  background: var(--dark, #1A1A1A);
  color: var(--white);
  border-color: transparent;
}
.pricing-card .price-label {
  font-size: 14px;
  font-weight: 700;
  color: var(--primary);
  text-transform: uppercase;
  margin-bottom: 12px;
}
.pricing-card .price-amount {
  font-size: 48px;
  font-weight: 900;
  margin-bottom: 16px;
}
.pricing-card .price-desc {
  font-size: 15px;
  line-height: 1.6;
  margin-bottom: 24px;
  opacity: 0.8;
}
.pricing-card .price-features {
  list-style: none;
  padding: 0;
}
.pricing-card .price-features li {
  padding: 8px 0;
  font-size: 15px;
  border-bottom: 1px solid rgba(128,128,128,0.2);
}
.pricing-card .price-features li::before {
  content: '•';
  margin-right: 8px;
  color: var(--primary);
}
.pricing-card .price-cta {
  display: block;
  margin-top: 24px;
  padding: 14px 32px;
  border-radius: 40px;
  font-weight: 700;
  font-size: 16px;
  text-align: center;
  border: 2px solid currentColor;
  text-decoration: none;
}
```

---

## 레이더/스파이더 차트 (Radar Chart)

레퍼런스: 웹 리서치 — 컨설팅 제안서 다차원 비교 (McKinsey/BCG 스타일)

```css
.radar-chart {
  width: 400px;
  height: 400px;
  position: relative;
  margin: 20px auto;
}
.radar-bg {
  position: absolute;
  top: 50%; left: 50%;
  transform: translate(-50%, -50%);
  border-radius: 50%;
  border: 1px solid var(--light-gray, #DFE6E9);
}
.radar-bg:nth-child(1) { width: 100%; height: 100%; }
.radar-bg:nth-child(2) { width: 75%; height: 75%; }
.radar-bg:nth-child(3) { width: 50%; height: 50%; }
.radar-bg:nth-child(4) { width: 25%; height: 25%; }
.radar-axis {
  position: absolute;
  top: 50%; left: 50%;
  width: 1px;
  height: 50%;
  background: var(--light-gray);
  transform-origin: top center;
}
.radar-label {
  position: absolute;
  font-size: 13px;
  font-weight: 700;
  color: var(--dark);
  text-align: center;
  width: 100px;
  margin-left: -50px;
}
.radar-polygon {
  position: absolute;
  top: 0; left: 0;
  width: 100%; height: 100%;
}
.radar-polygon svg { width: 100%; height: 100%; }
.radar-polygon polygon {
  fill: rgba(0, 170, 210, 0.2);
  stroke: var(--secondary);
  stroke-width: 2;
}
.radar-polygon.compare polygon {
  fill: rgba(0, 44, 95, 0.15);
  stroke: var(--primary);
  stroke-width: 2;
  stroke-dasharray: 6 3;
}
```

## 게이지/스피도미터 (Gauge Meter)

레퍼런스: 웹 리서치 — KPI 대시보드, 프로젝트 상태 표시

```css
.gauge-grid {
  display: flex;
  justify-content: center;
  gap: 40px;
  padding: 32px;
  flex: 1;
  align-items: center;
}
.gauge-item {
  text-align: center;
}
.gauge-meter {
  width: 180px;
  height: 90px;
  position: relative;
  overflow: hidden;
  margin: 0 auto 16px;
}
.gauge-bg {
  width: 180px;
  height: 180px;
  border-radius: 50%;
  background: conic-gradient(
    var(--accent) 0deg,
    var(--secondary) 120deg,
    var(--teal) 240deg,
    var(--light-gray) 240deg
  );
  mask: radial-gradient(circle at center, transparent 60px, black 61px);
  -webkit-mask: radial-gradient(circle at center, transparent 60px, black 61px);
}
.gauge-needle {
  position: absolute;
  bottom: 0;
  left: 50%;
  width: 3px;
  height: 70px;
  background: var(--dark);
  transform-origin: bottom center;
  border-radius: 3px 3px 0 0;
}
.gauge-value {
  font-size: 32px;
  font-weight: 900;
  color: var(--primary);
}
.gauge-label {
  font-size: 14px;
  color: var(--gray);
  margin-top: 4px;
}
```

## 동심원/타겟 다이어그램 (Concentric Rings)

레퍼런스: 웹 리서치 — TAM/SAM/SOM, 전략 우선순위 계층

```css
.concentric-rings {
  position: relative;
  width: 500px;
  height: 500px;
  margin: 20px auto;
  display: flex;
  align-items: center;
  justify-content: center;
}
.ring {
  position: absolute;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  border: 3px solid;
}
.ring:nth-child(1) {
  width: 100%; height: 100%;
  background: rgba(0, 44, 95, 0.05);
  border-color: var(--primary);
}
.ring:nth-child(2) {
  width: 66%; height: 66%;
  background: rgba(0, 170, 210, 0.08);
  border-color: var(--secondary);
}
.ring:nth-child(3) {
  width: 33%; height: 33%;
  background: rgba(0, 161, 156, 0.12);
  border-color: var(--teal);
}
.ring-label {
  position: absolute;
  font-weight: 700;
  font-size: 14px;
  color: var(--dark);
  background: var(--white);
  padding: 4px 12px;
  border-radius: 20px;
}
.ring:nth-child(1) .ring-label { top: 8%; }
.ring:nth-child(2) .ring-label { top: 20%; }
.ring:nth-child(3) .ring-label { font-size: 16px; }
```

## 스윔레인 다이어그램 (Swimlane)

레퍼런스: 웹 리서치 — 부서간 협업 프로세스, RACI

```css
.swimlane {
  display: flex;
  flex-direction: column;
  gap: 0;
  flex: 1;
  border: 1px solid var(--light-gray);
  border-radius: 12px;
  overflow: hidden;
}
.swimlane-row {
  display: grid;
  grid-template-columns: 160px 1fr;
  min-height: 80px;
  border-bottom: 1px solid var(--light-gray);
}
.swimlane-row:last-child { border-bottom: none; }
.swimlane-label {
  background: var(--primary);
  color: var(--white);
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 700;
  font-size: 15px;
  padding: 16px;
  text-align: center;
}
.swimlane-label:nth-child(odd) { background: var(--primary); }
.swimlane-content {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 20px;
  flex-wrap: wrap;
}
.swimlane-task {
  background: var(--light);
  border-radius: 8px;
  padding: 8px 16px;
  font-size: 14px;
  font-weight: 600;
  color: var(--dark);
  border-left: 3px solid var(--secondary);
}
.swimlane-arrow {
  color: var(--gray);
  font-size: 18px;
}
```

## 계단형 성장 (Staircase Progression)

레퍼런스: 웹 리서치 — 성숙도 모델, 성장 단계, 역량 진화

```css
.staircase {
  display: flex;
  align-items: flex-end;
  justify-content: center;
  gap: 4px;
  padding: 40px 32px;
  flex: 1;
}
.stair-step {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: flex-end;
  flex: 1;
}
.stair-block {
  width: 100%;
  background: var(--primary);
  color: var(--white);
  border-radius: 12px 12px 0 0;
  padding: 20px 16px;
  text-align: center;
  display: flex;
  flex-direction: column;
  justify-content: flex-end;
}
.stair-step:nth-child(1) .stair-block { height: 120px; opacity: 0.5; }
.stair-step:nth-child(2) .stair-block { height: 200px; opacity: 0.65; }
.stair-step:nth-child(3) .stair-block { height: 280px; opacity: 0.8; }
.stair-step:nth-child(4) .stair-block { height: 360px; opacity: 0.9; }
.stair-step:nth-child(5) .stair-block { height: 440px; }
.stair-level {
  font-size: 13px;
  font-weight: 700;
  opacity: 0.7;
  margin-bottom: 4px;
}
.stair-title {
  font-size: 16px;
  font-weight: 800;
}
.stair-desc {
  font-size: 12px;
  opacity: 0.8;
  margin-top: 4px;
}
```

## 지그재그 프로세스 (Zigzag / Serpentine)

레퍼런스: 웹 리서치 — 7~12단계 장기 프로세스, 구현 로드맵

```css
.zigzag-process {
  display: flex;
  flex-direction: column;
  gap: 16px;
  padding: 20px 32px;
  flex: 1;
  justify-content: center;
}
.zigzag-row {
  display: flex;
  gap: 16px;
  align-items: center;
}
.zigzag-row.reverse { flex-direction: row-reverse; }
.zigzag-step {
  flex: 1;
  background: var(--white);
  border: 2px solid var(--light-gray);
  border-left: 4px solid var(--primary);
  border-radius: 12px;
  padding: 16px 20px;
}
.zigzag-step .zz-num {
  font-size: 13px;
  font-weight: 700;
  color: var(--primary);
  margin-bottom: 4px;
}
.zigzag-step .zz-title {
  font-size: 17px;
  font-weight: 800;
  color: var(--dark);
}
.zigzag-step .zz-desc {
  font-size: 13px;
  color: var(--gray);
  margin-top: 4px;
}
.zigzag-turn {
  font-size: 24px;
  color: var(--secondary);
  text-align: center;
  padding: 4px 0;
}
```

## 히트맵 그리드 (Heat Map Grid)

레퍼런스: 웹 리서치 — 리스크 평가, 역량 진단, 우선순위 매트릭스

```css
.heatmap-grid {
  width: 100%;
  border-collapse: collapse;
  font-size: 14px;
  flex: 1;
}
.heatmap-grid th {
  padding: 12px 16px;
  font-weight: 700;
  text-align: center;
  background: var(--dark);
  color: var(--white);
  font-size: 13px;
}
.heatmap-grid td {
  padding: 16px;
  text-align: center;
  font-weight: 600;
  border: 2px solid var(--white);
}
.heatmap-grid .heat-5 { background: var(--primary); color: var(--white); }
.heatmap-grid .heat-4 { background: var(--secondary); color: var(--white); }
.heatmap-grid .heat-3 { background: var(--teal); color: var(--white); }
.heatmap-grid .heat-2 { background: rgba(0, 170, 210, 0.3); color: var(--dark); }
.heatmap-grid .heat-1 { background: var(--light); color: var(--gray); }
.heatmap-grid .row-header {
  text-align: left;
  background: var(--light);
  color: var(--dark);
  font-weight: 700;
}
```

## 카드 인 슬라이드 (Card-in-Slide)

레퍼런스: 현대자동차 KPR 제안서 — 라벤더 배경 위 라운드 카드

```css
.card-in-slide {
  background: var(--white);
  border-radius: 24px;
  padding: 48px;
  box-shadow: 0 8px 32px rgba(0,0,0,0.08);
  flex: 1;
  display: flex;
  flex-direction: column;
}
.card-in-slide .cis-label {
  font-size: 13px;
  font-weight: 700;
  color: var(--secondary);
  text-transform: uppercase;
  letter-spacing: 2px;
  margin-bottom: 16px;
}
.card-in-slide .cis-title {
  font-size: 32px;
  font-weight: 900;
  color: var(--dark);
  margin-bottom: 16px;
}
.card-in-slide .cis-body {
  font-size: 18px;
  color: var(--dark);
  line-height: 1.7;
  flex: 1;
}
/* 슬라이드 배경을 라벤더로 설정 시 */
.slide.card-bg {
  background: #E8E0F0;
  padding: 60px 80px;
}
```

## SWOT 분석 (SWOT Quadrant)

레퍼런스: 웹 리서치 — 전략 분석, 시장 진입 제안

```css
.swot-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  grid-template-rows: 1fr 1fr;
  gap: 12px;
  flex: 1;
}
.swot-cell {
  border-radius: 16px;
  padding: 24px;
  display: flex;
  flex-direction: column;
}
.swot-cell .swot-header {
  font-size: 18px;
  font-weight: 900;
  margin-bottom: 12px;
  display: flex;
  align-items: center;
  gap: 8px;
}
.swot-cell .swot-items {
  font-size: 15px;
  line-height: 1.7;
}
.swot-cell.strength {
  background: rgba(0, 44, 95, 0.08);
  border: 2px solid var(--primary);
}
.swot-cell.strength .swot-header { color: var(--primary); }
.swot-cell.weakness {
  background: rgba(230, 51, 18, 0.06);
  border: 2px solid var(--accent);
}
.swot-cell.weakness .swot-header { color: var(--accent); }
.swot-cell.opportunity {
  background: rgba(0, 161, 156, 0.08);
  border: 2px solid var(--teal);
}
.swot-cell.opportunity .swot-header { color: var(--teal); }
.swot-cell.threat {
  background: rgba(99, 110, 114, 0.08);
  border: 2px solid var(--gray);
}
.swot-cell.threat .swot-header { color: var(--gray); }
```

## 도넛 차트 클러스터 (Donut Cluster)

레퍼런스: 웹 리서치 — 다중 메트릭 비율 표시

```css
.donut-cluster {
  display: flex;
  justify-content: center;
  gap: 48px;
  padding: 32px;
  flex: 1;
  align-items: center;
}
.donut-item {
  text-align: center;
}
.donut-ring {
  width: 160px;
  height: 160px;
  border-radius: 50%;
  position: relative;
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 0 auto 16px;
}
.donut-ring::before {
  content: '';
  position: absolute;
  inset: 0;
  border-radius: 50%;
  /* override with inline style: background: conic-gradient(var(--primary) 0% 75%, var(--light-gray) 75% 100%); */
  background: conic-gradient(var(--primary) 0% 75%, var(--light-gray) 75% 100%);
  mask: radial-gradient(circle, transparent 55px, black 56px);
  -webkit-mask: radial-gradient(circle, transparent 55px, black 56px);
}
.donut-value {
  font-size: 36px;
  font-weight: 900;
  color: var(--primary);
  z-index: 1;
}
.donut-label {
  font-size: 15px;
  font-weight: 700;
  color: var(--dark);
}
.donut-desc {
  font-size: 13px;
  color: var(--gray);
  margin-top: 4px;
}
```
