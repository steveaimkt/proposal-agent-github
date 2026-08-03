---
description: 생성된 HTML 제안서에 Gemini 디자인 디벨롭을 적용합니다 (단독 실행)
argument-hint: <테스트 폴더명> [--design-note "디자인 방향"]
allowed-tools: [Read, Bash, Glob]
---

# HTML 제안서 디자인 디벨롭 (Gemini)

사용자가 이 커맨드를 다음 인자와 함께 호출했습니다: $ARGUMENTS

## STEP 1: 인자 파싱

- 첫 번째 인자: 테스트 폴더명 (예: "테스트 01")
- `--design-note`: Gemini에 전달할 디자인 방향 (선택). 예: "미니멀 블루톤", "따뜻한 톤, 부드러운 그라디언트"
- HTML 파일 경로: `output/{폴더명}/proposal.html`

## STEP 2: HTML 파일 존재 확인

```bash
ls "output/{폴더명}/proposal.html"
```

파일이 없으면:
- `generate_제안서_html.py` 스크립트 존재 여부 확인
- 있으면 "먼저 HTML을 생성해야 합니다. `/proposal {폴더명} --format figma`로 생성하세요." 안내
- 없으면 "해당 폴더에 제안서가 없습니다." 안내 후 종료

## STEP 3: PostProcessor로 Gemini 디벨롭 실행

아래 Python 스크립트를 실행합니다:

```bash
cd "<PROJECT_ROOT>"
python3 -c "
import sys, asyncio
sys.path.insert(0, '.')
from src.orchestrators.pipeline import PostProcessor

post = PostProcessor()
result = asyncio.run(post.run(
    html_path='output/{폴더명}/proposal.html',
    format='html',  # Gemini 디벨롭만, Figma 변환 없음
    design_note='{design_note}',  # 사용자 지정 또는 None
))
print(result.summary())
"
```

## STEP 4: 결과 안내

성공 시:
- 원본: `output/{폴더명}/proposal.html`
- 디벨롭: `output/{폴더명}/proposal_enhanced.html`
- `open "output/{폴더명}/proposal_enhanced.html"` 로 브라우저에서 확인

## STEP 5: Figma 변환 (선택)

"Figma에도 전송할까요?" 라고 물어봅니다.

사용자가 동의하면:

```bash
cd "<PROJECT_ROOT>"
python3 -c "
import sys, asyncio
sys.path.insert(0, '.')
from src.orchestrators.pipeline import PostProcessor

post = PostProcessor()
result = asyncio.run(post.run(
    html_path='output/{폴더명}/proposal_enhanced.html',
    format='figma',
))
print(result.summary())
"
```

---

## 디자인 노트 예시

| 키워드 | 효과 |
|--------|------|
| 미니멀 블루톤 | 절제된 디자인, 파란색 계열 강조 |
| 따뜻한 톤 | 오렌지/베이지 계열, 부드러운 그라디언트 |
| 다크 모드 | 어두운 배경, 밝은 텍스트 |
| 고급스러운 | 금색 악센트, 세리프 포인트 |
| 생동감 있는 | 밝은 컬러, 큰 이미지 영역 |

디자인 노트를 생략하면 기본 디자인 가이드(config/prompts/html_design_enhance.txt)가 적용됩니다.
