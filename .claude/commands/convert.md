output/$ARGUMENTS 폴더의 proposal_script.md를 JSON v2.0으로 변환하고 Gemini 디자인을 적용합니다.

`convert` 스킬을 참조하여 아래 절차를 수행하세요.

---

## 절차

### 1. 스크립트 확인
- `output/$ARGUMENTS/proposal_script.md` 존재 여부 확인
- 없으면 사용자에게 안내: "먼저 `/script $ARGUMENTS`로 스크립트를 작성해주세요"

### 2. JSON 변환
```bash
python3 src/converters/script_to_json.py "output/$ARGUMENTS/proposal_script.md"
```
- 사용자가 디자인 노트를 제공했으면 `--design-note` 옵션 추가
- 변환 결과 요약 출력 (슬라이드 수, Win Theme, KPI 등)

### 3. 변환 결과 검증
- 총 슬라이드 수가 스크립트와 일치하는지 확인
- Win Theme, KPI가 올바르게 파싱되었는지 확인
- 오류 있으면 수정 후 재변환

### 4. Gemini 디자인 (선택)
- 사용자가 디자인까지 요청한 경우:
  - `proposal_slides.json`을 기반으로 Gemini API 호출
  - HTML 슬라이드 생성 → `output/$ARGUMENTS/proposal.html`
- 사용자가 JSON만 요청한 경우: 변환 완료 안내

### 5. 결과 안내
- 생성된 파일 경로 안내
- `open` 명령으로 파일 열기
