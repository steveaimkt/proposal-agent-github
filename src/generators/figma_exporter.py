#!/usr/bin/env python3
"""
figma_exporter.py — HTML → Figma 변환 오케스트레이터

기존 피그마 MCP/figma-slides-mcp/ 파이프라인을 래핑합니다:
1. html_to_figma_extractor.py (Playwright) → JSON
2. convert_to_figma.py → WebSocket → Figma 플러그인

Usage:
    from src.generators.figma_exporter import export_to_figma
    # Figma 연결 시
    await export_to_figma("output/proposal_enhanced.html")
    # JSON만 저장 (Figma 오프라인)
    export_to_figma_json("output/proposal_enhanced.html")
"""

import asyncio
import json
import os
import subprocess
import sys

# 경로 설정
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
FIGMA_MCP_ROOT = os.path.abspath(os.path.join(PROJECT_ROOT, "..", "피그마 MCP", "figma-slides-mcp"))
EXTRACTOR_PATH = os.path.join(FIGMA_MCP_ROOT, "html_to_figma_extractor.py")
CONVERTER_PATH = os.path.join(FIGMA_MCP_ROOT, "convert_to_figma.py")


def _check_dependencies():
    """필수 파일/패키지 확인"""
    issues = []
    if not os.path.exists(EXTRACTOR_PATH):
        issues.append(f"html_to_figma_extractor.py not found: {EXTRACTOR_PATH}")
    if not os.path.exists(CONVERTER_PATH):
        issues.append(f"convert_to_figma.py not found: {CONVERTER_PATH}")
    try:
        import playwright
    except ImportError:
        issues.append("playwright 패키지 필요: pip3 install playwright && playwright install chromium")
    try:
        import websockets
    except ImportError:
        issues.append("websockets 패키지 필요: pip3 install websockets")
    return issues


def extract_html_to_json(html_path, output_json_path=None):
    """HTML → Figma JSON 추출 (Playwright 사용)

    Args:
        html_path: 입력 HTML 파일 경로
        output_json_path: 출력 JSON 경로 (없으면 자동 생성)

    Returns:
        JSON 파일 경로
    """
    if not output_json_path:
        base, _ = os.path.splitext(html_path)
        output_json_path = f"{base}_figma.json"

    html_path = os.path.abspath(html_path)
    output_json_path = os.path.abspath(output_json_path)

    print(f"[INFO] HTML → Figma JSON 추출 중...")
    print(f"  입력: {html_path}")
    print(f"  출력: {output_json_path}")

    result = subprocess.run(
        [sys.executable, EXTRACTOR_PATH, html_path, output_json_path],
        capture_output=True, text=True, timeout=120,
    )

    if result.returncode != 0:
        print(f"[ERROR] 추출 실패:\n{result.stderr}")
        return None

    if os.path.exists(output_json_path):
        with open(output_json_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        slide_count = len(data.get("slides", []))
        print(f"[OK] {slide_count}개 슬라이드 추출 완료")
        return output_json_path

    print("[ERROR] 출력 JSON 파일이 생성되지 않았습니다")
    return None


def _postprocess_json(json_path):
    """Figma JSON 후처리 — 중복 제거, 요소 수 제한"""
    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    max_elements = 80
    modified = False

    for slide in data.get("slides", []):
        elements = slide.get("elements", [])

        # 중복 텍스트 제거 (같은 위치, 같은 내용)
        seen = set()
        deduped = []
        for el in elements:
            key = (
                el.get("type"),
                round(el.get("x", 0)),
                round(el.get("y", 0)),
                el.get("text", "")[:50],
            )
            if key not in seen:
                seen.add(key)
                deduped.append(el)
            else:
                modified = True

        # 요소 수 제한
        if len(deduped) > max_elements:
            print(f"[WARN] 슬라이드 요소 {len(deduped)}개 → {max_elements}개로 제한")
            deduped = deduped[:max_elements]
            modified = True

        slide["elements"] = deduped

    if modified:
        with open(json_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print("[OK] JSON 후처리 완료 (중복 제거 + 요소 수 제한)")

    return json_path


async def push_to_figma(json_path):
    """JSON → Figma (WebSocket)"""
    print(f"[INFO] Figma에 슬라이드 전송 중...")

    result = subprocess.run(
        [sys.executable, CONVERTER_PATH, json_path],
        capture_output=True, text=True, timeout=300,
    )

    if result.returncode != 0:
        print(f"[ERROR] Figma 전송 실패:\n{result.stderr}")
        return False

    print(f"[OK] Figma 전송 완료")
    if result.stdout:
        print(result.stdout[-500:])  # 마지막 500자
    return True


def export_to_figma_json(html_path, output_json_path=None):
    """HTML → Figma JSON (오프라인 모드, Figma 연결 불필요)

    Returns:
        JSON 파일 경로 또는 None
    """
    issues = _check_dependencies()
    if issues:
        for issue in issues:
            print(f"[ERROR] {issue}")
        return None

    json_path = extract_html_to_json(html_path, output_json_path)
    if json_path:
        _postprocess_json(json_path)
    return json_path


async def export_to_figma(html_path, output_json_path=None):
    """HTML → Figma 전체 파이프라인 (Figma 연결 필요)

    1. HTML → JSON (Playwright)
    2. JSON 후처리
    3. JSON → Figma (WebSocket)

    Returns:
        성공 여부
    """
    json_path = export_to_figma_json(html_path, output_json_path)
    if not json_path:
        return False

    success = await push_to_figma(json_path)
    return success


# ═══════════════════════════════════════════════════════════════
#  CLI
# ═══════════════════════════════════════════════════════════════

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 figma_exporter.py <input.html> [--json-only]")
        sys.exit(1)

    html_path = sys.argv[1]
    json_only = "--json-only" in sys.argv

    if json_only:
        export_to_figma_json(html_path)
    else:
        asyncio.run(export_to_figma(html_path))
