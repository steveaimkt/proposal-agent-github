#!/usr/bin/env python3
"""
pipeline.py — HTML 후처리 파이프라인 (Gemini 디벨롭 + Figma 변환)

Claude Code가 slide_kit_html.py로 생성한 HTML을:
1. Gemini로 CSS 디자인 폴리시
2. Figma 편집 가능 파일로 변환

Usage:
    from src.orchestrators.pipeline import PostProcessor
    import asyncio

    post = PostProcessor()
    result = asyncio.run(post.run("output/테스트 01/proposal.html", format="figma"))
    print(result.summary())

CLI:
    python3 -m src.orchestrators.pipeline "output/테스트 01/proposal.html" --format figma
"""

import asyncio
import os
import sys
import time

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
sys.path.insert(0, PROJECT_ROOT)


# ═══════════════════════════════════════════════════════════════
#  결과 데이터 클래스
# ═══════════════════════════════════════════════════════════════

class PipelineResult:
    """파이프라인 실행 결과"""

    def __init__(self):
        self.html_path = None
        self.enhanced_html_path = None
        self.figma_json_path = None
        self.figma_pushed = False
        self.errors = []
        self.timings = {}

    @property
    def success(self):
        return len(self.errors) == 0 and (
            self.enhanced_html_path or self.html_path
        )

    def summary(self):
        lines = ["=" * 60, "  후처리 파이프라인 결과", "=" * 60]
        if self.html_path:
            lines.append(f"  HTML (원본):   {self.html_path}")
        if self.enhanced_html_path:
            lines.append(f"  Enhanced HTML: {self.enhanced_html_path}")
        if self.figma_json_path:
            lines.append(f"  Figma JSON:    {self.figma_json_path}")
        if self.figma_pushed:
            lines.append(f"  Figma:         전송 완료")
        if self.errors:
            lines.append("")
            lines.append("  [오류]")
            for err in self.errors:
                lines.append(f"    - {err}")
        if self.timings:
            lines.append("")
            lines.append("  [소요 시간]")
            for step, sec in self.timings.items():
                lines.append(f"    {step}: {sec:.1f}초")
            total = sum(self.timings.values())
            lines.append(f"    합계: {total:.1f}초")
        lines.append("=" * 60)
        return "\n".join(lines)


# ═══════════════════════════════════════════════════════════════
#  후처리 파이프라인
# ═══════════════════════════════════════════════════════════════

class PostProcessor:
    """
    HTML 후처리 파이프라인: Gemini 디벨롭 + Figma 변환

    format 옵션:
        "html"  — Gemini 디자인 디벨롭만
        "figma" — Gemini 디벨롭 + Figma 변환
    """

    VALID_FORMATS = ("html", "figma")

    def __init__(self, gemini_api_key=None, gemini_model="gemini-2.0-flash"):
        self.gemini_api_key = gemini_api_key or os.getenv("GEMINI_API_KEY")
        self.gemini_model = gemini_model

    async def run(self, html_path, format="figma", design_note=None):
        """후처리 파이프라인 실행

        Args:
            html_path: slide_kit_html.py로 생성된 HTML 파일 경로
            format: "html" (Gemini만) 또는 "figma" (Gemini + Figma)
            design_note: Gemini 디자인 추가 지시사항 (예: "미니멀 블루톤")

        Returns:
            PipelineResult
        """
        if format not in self.VALID_FORMATS:
            raise ValueError(f"Invalid format: {format}. Use: {self.VALID_FORMATS}")

        html_path = os.path.abspath(html_path)
        if not os.path.exists(html_path):
            raise FileNotFoundError(f"HTML 파일 없음: {html_path}")

        result = PipelineResult()
        result.html_path = html_path

        print(f"\n{'='*60}")
        print(f"  후처리 파이프라인 시작")
        print(f"  입력: {html_path}")
        print(f"  형식: {format}")
        if design_note:
            print(f"  디자인 노트: {design_note}")
        print(f"{'='*60}\n")

        # ── STEP 1: Gemini 디자인 디벨롭 ──
        t0 = time.time()
        print("[STEP 1/2] Gemini 디자인 디벨롭 중...")
        try:
            enhanced = self._enhance_html(html_path, design_note)
            result.enhanced_html_path = enhanced
            print(f"  Enhanced HTML: {enhanced}")
        except Exception as e:
            result.errors.append(f"디자인 디벨롭 실패 (원본 HTML 사용): {e}")
            print(f"  [WARN] {e}")
            result.enhanced_html_path = html_path
        result.timings["Gemini 디벨롭"] = time.time() - t0

        # ── STEP 2: Figma 변환 (format=figma일 때만) ──
        if format == "figma" and result.enhanced_html_path:
            t0 = time.time()
            print("\n[STEP 2/2] Figma 변환 중...")
            try:
                figma_result = await self._export_to_figma(result.enhanced_html_path)
                result.figma_json_path = figma_result.get("json_path")
                result.figma_pushed = figma_result.get("pushed", False)
                if result.figma_pushed:
                    print(f"  Figma 전송 완료")
                elif result.figma_json_path:
                    print(f"  Figma JSON 저장: {result.figma_json_path}")
            except Exception as e:
                result.errors.append(f"Figma 변환 실패: {e}")
                print(f"  [ERROR] {e}")
            result.timings["Figma 변환"] = time.time() - t0

        # ── 결과 요약 ──
        print(f"\n{result.summary()}")
        return result

    def _enhance_html(self, html_path, design_note=None):
        """Gemini 디자인 디벨롭"""
        from src.generators.html_enhancer import enhance_html

        if not self.gemini_api_key:
            print("  [WARN] GEMINI_API_KEY 미설정 — 디자인 디벨롭 건너뜀")
            return html_path

        return enhance_html(
            html_path,
            design_note=design_note,
            api_key=self.gemini_api_key,
            model=self.gemini_model,
        )

    async def _export_to_figma(self, html_path):
        """HTML → Figma 변환"""
        from src.generators.figma_exporter import export_to_figma_json, push_to_figma

        json_path = export_to_figma_json(html_path)
        if not json_path:
            raise RuntimeError("Figma JSON 추출 실패")

        pushed = False
        try:
            pushed = await push_to_figma(json_path)
        except Exception as e:
            print(f"  [WARN] Figma 전송 실패 (JSON 파일 보존): {e}")

        return {"json_path": json_path, "pushed": pushed}


# ═══════════════════════════════════════════════════════════════
#  하위 호환: ProposalPipeline (기존 import 지원)
# ═══════════════════════════════════════════════════════════════

# 기존 코드에서 `from src.orchestrators.pipeline import ProposalPipeline` 사용 시
ProposalPipeline = PostProcessor


# ═══════════════════════════════════════════════════════════════
#  편의 함수
# ═══════════════════════════════════════════════════════════════

async def run_pipeline(html_path, format="figma", **kwargs):
    """파이프라인 실행 헬퍼"""
    post = PostProcessor(
        gemini_api_key=kwargs.pop("gemini_api_key", None),
        gemini_model=kwargs.pop("gemini_model", "gemini-2.0-flash"),
    )
    return await post.run(html_path, format=format, **kwargs)


def run_pipeline_sync(html_path, format="figma", **kwargs):
    """동기 버전 파이프라인"""
    return asyncio.run(run_pipeline(html_path, format=format, **kwargs))


# ═══════════════════════════════════════════════════════════════
#  CLI
# ═══════════════════════════════════════════════════════════════

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="HTML 후처리 파이프라인 (Gemini + Figma)")
    parser.add_argument("html_path", help="입력 HTML 파일 경로")
    parser.add_argument("--format", choices=PostProcessor.VALID_FORMATS,
                        default="figma", help="출력 형식 (기본: figma)")
    parser.add_argument("--design-note", default=None, help="Gemini 디자인 추가 지시사항")
    parser.add_argument("--gemini-model", default="gemini-2.0-flash", help="Gemini 모델")

    args = parser.parse_args()

    result = run_pipeline_sync(
        args.html_path,
        format=args.format,
        design_note=args.design_note,
        gemini_model=args.gemini_model,
    )

    sys.exit(0 if result.success else 1)
