---
paths:
  - "output/**/generate_*.py"
  - "src/generators/slide_kit*.py"
---

# PPTX 모드 규칙 (slide_kit.py)

## 필수 import
```python
import sys; sys.path.insert(0, "<PROJECT_ROOT>")
from src.generators.slide_kit import *
```

## 핵심 규칙
- 모든 PPTX 스크립트는 반드시 `slide_kit.py` import
- VStack으로 Y좌표 관리, 겹침 방지
- `C["primary"]` 컬러 상수, `FONT` 폰트 상수 사용
- Pretendard 폰트만 사용

## 절대 하지 말 것
- 헬퍼 함수를 스크립트 내에 재정의
- RGBColor 직접 하드코딩
- 폰트명 직접 쓰기
- COLS body에 문자열 전달 (list[str] 필수)
