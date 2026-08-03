#!/usr/bin/env python3
"""
html_enhancer.py — Gemini 기반 HTML 디자인 디벨롭

slide_kit_html.py가 생성한 HTML을 Gemini에게 보내 디자인 품질을 향상시킵니다.
- CSS 속성만 수정 (텍스트 내용 변경 금지)
- 슬라이드 수/순서 유지
- 시각적 폴리시: 여백, 그림자, 그라디언트, 타이포 미세 조정

Usage:
    from src.generators.html_enhancer import enhance_html
    enhanced = enhance_html("output/proposal.html")
    # 또는
    enhanced = enhance_html("output/proposal.html", design_note="미니멀 블루톤")
"""

import os
import re
import sys

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))


def _load_prompt():
    """Gemini 디자인 디벨롭 프롬프트 로드"""
    prompt_path = os.path.join(PROJECT_ROOT, "config", "prompts", "html_design_enhance.txt")
    if os.path.exists(prompt_path):
        with open(prompt_path, "r", encoding="utf-8") as f:
            return f.read()
    return _DEFAULT_PROMPT


def _call_gemini(prompt, content, api_key=None, model="gemini-2.5-flash"):
    """Gemini API 호출"""
    try:
        import google.generativeai as genai
    except ImportError:
        print("[ERROR] google-generativeai 패키지가 필요합니다:")
        print("  pip3 install google-generativeai")
        return None

    api_key = api_key or os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("[ERROR] GEMINI_API_KEY 환경변수를 설정하세요")
        return None

    genai.configure(api_key=api_key)
    gen_model = genai.GenerativeModel(model)

    full_prompt = f"{prompt}\n\n---\n\n{content}"
    print(f"[INFO] Gemini ({model}) 호출 중... (입력 길이: {len(full_prompt):,}자)")

    response = gen_model.generate_content(
        full_prompt,
        generation_config=genai.types.GenerationConfig(
            temperature=0.15,
            max_output_tokens=65536,
        ),
    )
    return response.text


def _extract_html(response_text):
    """Gemini 응답에서 HTML 추출"""
    # ```html ... ``` 블록 추출
    match = re.search(r'```html\s*(.*?)\s*```', response_text, re.DOTALL)
    if match:
        return match.group(1).strip()
    # <!DOCTYPE 또는 <html 로 시작하는 부분 추출
    match = re.search(r'(<!DOCTYPE.*</html>)', response_text, re.DOTALL | re.IGNORECASE)
    if match:
        return match.group(1).strip()
    # 전체 반환 (마크다운 없이)
    return response_text.strip()


def _strip_html_wrapper(html_text):
    """Gemini 청크 응답에서 HTML/head/body 래퍼를 제거하고 슬라이드만 추출"""
    # <style> 블록 추출 (재사용할 CSS)
    styles = re.findall(r'<style[^>]*>(.*?)</style>', html_text, re.DOTALL)

    # slide-label + section 또는 section만 추출
    slides = re.findall(
        r'(<div class="slide-label">.*?</div>\s*<section class="slide".*?</section>)',
        html_text, re.DOTALL
    )
    if not slides:
        slides = re.findall(r'(<section class="slide".*?</section>)', html_text, re.DOTALL)

    if slides:
        result = "\n".join(slides)
        # 첫 청크의 style만 별도 보존 (나중에 head에 삽입)
        if styles:
            result = f"<style>{styles[-1]}</style>\n{result}"
        return result

    # 슬라이드를 못 찾으면 래퍼만 제거
    text = html_text
    text = re.sub(r'<!DOCTYPE[^>]*>', '', text, flags=re.IGNORECASE)
    text = re.sub(r'</?html[^>]*>', '', text, flags=re.IGNORECASE)
    text = re.sub(r'<head>.*?</head>', '', text, flags=re.DOTALL | re.IGNORECASE)
    text = re.sub(r'</?body[^>]*>', '', text, flags=re.IGNORECASE)
    return text.strip()


def _sanitize_final_html(html_text):
    """최종 조립된 HTML에서 중복 구조 및 overflow:hidden 제거"""
    # body의 overflow: hidden 제거
    html_text = re.sub(r'(body\s*\{[^}]*?)overflow\s*:\s*hidden\s*;?', r'\1', html_text)
    # 중복 <!DOCTYPE>, <html>, <head>, </html>, </head> 제거 (첫 번째만 유지)
    parts = html_text.split('<!DOCTYPE', 1)
    if len(parts) == 2:
        first_part = '<!DOCTYPE' + parts[1]
        # 두 번째 이후 <!DOCTYPE 제거
        first_part = re.sub(r'<!DOCTYPE[^>]*>\s*<html[^>]*>\s*<head>.*?</head>\s*<body[^>]*>',
                            '', first_part, count=10, flags=re.DOTALL | re.IGNORECASE)
        first_part = re.sub(r'</body>\s*</html>', '', first_part, count=10,
                            flags=re.IGNORECASE)
        # 마지막에 </body></html> 하나만 추가
        if not first_part.rstrip().endswith('</html>'):
            first_part = first_part.rstrip() + '\n</body>\n</html>'
        html_text = first_part
    return html_text


def _count_slides(html_content):
    """HTML에서 슬라이드 수 카운트"""
    return len(re.findall(r'<section\s+class="slide"', html_content))


def _chunk_slides(html_content, chunk_size=8):
    """HTML을 슬라이드 청크로 분할 (Gemini 토큰 관리)"""
    # <section class="slide" ... </section> 단위로 분리
    pattern = r'(<div class="slide-label">.*?</div>\s*<section class="slide".*?</section>)'
    slides = re.findall(pattern, html_content, re.DOTALL)

    if not slides:
        # slide-label 없이 section만 있는 경우
        slides = re.findall(r'(<section class="slide".*?</section>)', html_content, re.DOTALL)

    if not slides:
        return [html_content]

    chunks = []
    for i in range(0, len(slides), chunk_size):
        chunks.append("\n".join(slides[i:i+chunk_size]))
    return chunks


def enhance_html(html_path, design_note=None, api_key=None, model="gemini-2.5-flash",
                 chunk_size=8, output_path=None):
    """HTML 디자인 디벨롭 메인 함수

    Args:
        html_path: 입력 HTML 파일 경로
        design_note: 추가 디자인 지시사항 (예: "미니멀 블루톤, 여백 많이")
        api_key: Gemini API 키 (없으면 환경변수 사용)
        model: Gemini 모델명
        chunk_size: 한 번에 처리할 슬라이드 수
        output_path: 출력 경로 (없으면 _enhanced 접미사)

    Returns:
        강화된 HTML 파일 경로
    """
    with open(html_path, "r", encoding="utf-8") as f:
        html_content = f.read()

    original_count = _count_slides(html_content)
    print(f"[INFO] 원본 슬라이드 수: {original_count}")

    prompt = _load_prompt()
    if design_note:
        prompt += f"\n\n추가 디자인 지시사항:\n{design_note}"

    # HTML이 200KB 이하면 한 번에 처리
    if len(html_content) < 200_000:
        result = _call_gemini(prompt, html_content, api_key, model)
        if result:
            enhanced = _extract_html(result)
            enhanced_count = _count_slides(enhanced)
            if enhanced_count == original_count:
                print(f"[OK] 디자인 디벨롭 완료 (슬라이드 {enhanced_count}장 유지)")
            else:
                print(f"[WARN] 슬라이드 수 변경: {original_count} → {enhanced_count}")
                if enhanced_count == 0:
                    print("[WARN] Gemini 출력에 슬라이드가 없습니다. 원본 유지.")
                    enhanced = html_content
        else:
            print("[WARN] Gemini 호출 실패. 원본 유지.")
            enhanced = html_content
    else:
        # 청크 처리
        print(f"[INFO] 대용량 HTML ({len(html_content):,}자) → {chunk_size}장씩 분할 처리")
        # head/body 분리
        head_match = re.search(r'(<!DOCTYPE.*?<body[^>]*>)', html_content, re.DOTALL)
        tail_match = re.search(r'(</body>\s*</html>)', html_content, re.DOTALL)
        head = head_match.group(1) if head_match else ""
        tail = tail_match.group(1) if tail_match else "</body></html>"

        chunks = _chunk_slides(html_content, chunk_size)
        enhanced_chunks = []

        for i, chunk in enumerate(chunks):
            print(f"[INFO] 청크 {i+1}/{len(chunks)} 처리 중...")
            chunk_prompt = prompt + """

주의: 이것은 전체 프레젠테이션의 일부(청크)입니다.
- 슬라이드 구조와 순서를 유지하세요.
- <!DOCTYPE>, <html>, <head>, <body> 태그를 포함하지 마세요. 슬라이드 <section> 태그만 반환하세요.
- overflow: hidden을 절대 추가하지 마세요.
- 텍스트가 너무 작으면 키우고, 공백이 과도하면 요소 크기를 확대하세요."""
            result = _call_gemini(chunk_prompt, chunk, api_key, model)
            if result:
                extracted = _extract_html(result)
                enhanced_chunks.append(_strip_html_wrapper(extracted))
            else:
                enhanced_chunks.append(chunk)

        # 재조립: Gemini가 추가한 <style>을 head에 삽입
        gemini_styles = []
        clean_chunks = []
        for chunk in enhanced_chunks:
            style_match = re.search(r'<style>(.*?)</style>', chunk, re.DOTALL)
            if style_match:
                gemini_styles.append(style_match.group(1))
                chunk = re.sub(r'<style>.*?</style>\s*', '', chunk, flags=re.DOTALL)
            clean_chunks.append(chunk)

        title_match = re.search(r'<h1[^>]*>.*?</h1>', html_content, re.DOTALL)
        title_el = title_match.group(0) if title_match else ""

        # Gemini CSS를 head에 한 번만 삽입
        gemini_style_block = ""
        if gemini_styles:
            gemini_style_block = f"\n<style>\n{gemini_styles[0]}\n</style>"

        enhanced = f"{head}{gemini_style_block}\n{title_el}\n" + "\n".join(clean_chunks) + f"\n{tail}"
        enhanced = _sanitize_final_html(enhanced)

    # 저장
    if not output_path:
        base, ext = os.path.splitext(html_path)
        output_path = f"{base}_enhanced{ext}"

    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(enhanced)

    print(f"[OK] 디자인 디벨롭 결과 저장: {output_path}")
    return output_path


# ═══════════════════════════════════════════════════════════════
#  기본 프롬프트 (config/prompts/html_design_enhance.txt 없을 때)
# ═══════════════════════════════════════════════════════════════

_DEFAULT_PROMPT = """당신은 세계적 수준의 프레젠테이션 디자인 디렉터입니다.
아래 HTML 프레젠테이션의 디자인 품질을 향상시켜 주세요.

## 절대 규칙 (위반 시 실패)
1. 텍스트 내용(한글, 영문, 숫자)을 절대 변경하지 마세요
2. 슬라이드 수와 순서를 유지하세요
3. 슬라이드 크기는 정확히 1920×1080px을 유지하세요
4. JavaScript를 추가하지 마세요
5. 외부 이미지 URL을 추가하지 마세요
6. 기존 클래스명을 유지하세요 (.slide, .highlight, .cols-item, .kpi-card 등)

## 개선 허용 범위
- CSS 속성 미세 조정: padding, margin, border-radius, box-shadow 값 ±30%
- 그라디언트 각도/색상 미세 조정 (같은 색 계열 유지)
- 폰트 사이즈 ±2px 범위 내 조정
- 시각적 장식 요소 추가: 미묘한 배경 패턴, 구분선, 악센트 바
- 요소 간 간격 균등화
- 카드/박스 그림자 깊이 조정
- 배경색 명도/채도 미세 조정 (같은 색 계열 유지)

## 디자인 개선 포인트
1. **시각적 위계**: 중요한 정보가 눈에 먼저 들어오도록 크기/무게/색상 대비 강화
2. **여백 균형**: 요소 간 간격을 균등하게 정리, 숨 쉴 공간 확보
3. **카드 깊이감**: box-shadow 일관성, hover 없이도 구분 명확
4. **색상 조화**: 기존 KPR 팔레트(#002C5F, #00AAD2, #00A19C) 기반 명도 조정
5. **타이포 폴리시**: 줄간격, 자간, 무게 미세 조정으로 가독성 향상
6. **구분선/악센트**: 적절한 위치에 미묘한 구분 요소 추가

## 출력 형식
- 완전한 HTML 문서를 ```html 블록으로 반환하세요
- <!DOCTYPE html>부터 </html>까지 포함
"""


# ═══════════════════════════════════════════════════════════════
#  CLI
# ═══════════════════════════════════════════════════════════════

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 html_enhancer.py <input.html> [--design-note '지시사항']")
        sys.exit(1)

    html_path = sys.argv[1]
    design_note = None

    if "--design-note" in sys.argv:
        idx = sys.argv.index("--design-note")
        if idx + 1 < len(sys.argv):
            design_note = sys.argv[idx + 1]

    enhance_html(html_path, design_note=design_note)
