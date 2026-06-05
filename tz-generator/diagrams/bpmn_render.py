"""
Рендерер BPMN XML → PNG.
Пайплайн:
  1. Playwright + bpmn-js → экспортируем SVG через viewer.saveSVG()
  2. Применяем StormBPMN-стиль через CSS-инъекцию в SVG
  3. Playwright открывает стилизованный SVG → скриншот → PNG
"""

from __future__ import annotations
import json
import re
import tempfile
from pathlib import Path

TEMPLATE_PATH = Path(__file__).parent.parent / "templates" / "bpmn_viewer.html"

# ── StormBPMN-палитра ────────────────────────────────────────────────────────
STYLE_CSS = """
<style>
  svg { background: #ffffff; font-family: Arial, sans-serif; }

  /* Все rect внутри djs-visual — задачи и дорожки */
  .djs-visual rect {
    stroke: #1a56b0 !important;
    stroke-width: 1.5px !important;
    fill: #f4f8ff !important;
    fill-opacity: 1 !important;
  }
  /* Задачи (не дорожки) — чуть светлее */
  .djs-shape:not([data-element-id^="lane_"]):not([data-element-id^="Participant"]) .djs-visual rect {
    fill: #ffffff !important;
    stroke: #1a56b0 !important;
  }
  /* Участник (пул) */
  [data-element-id^="Participant"] .djs-visual rect {
    fill: #e8f2ff !important;
    stroke: #1a56b0 !important;
    stroke-width: 2px !important;
  }

  /* Весь текст */
  .djs-label text, text {
    fill: #1e2d3d !important;
    font-family: Arial, sans-serif !important;
    font-size: 12px !important;
  }
  /* Названия дорожек */
  [data-element-id^="lane_"] .djs-label text {
    fill: #1a56b0 !important;
    font-weight: 600 !important;
  }
  /* Название участника (пула) */
  [data-element-id^="Participant"] .djs-label text {
    fill: #1a56b0 !important;
    font-weight: 700 !important;
    font-size: 14px !important;
  }

  /* Start event */
  .djs-visual circle {
    fill: #cce5ff !important;
    stroke: #1a56b0 !important;
    stroke-width: 2px !important;
  }
  /* End event (последний) */
  [data-element-id$="end1"] .djs-visual circle,
  [data-element-id$="_end"] .djs-visual circle {
    fill: #1a56b0 !important;
  }

  /* Gateway */
  .djs-visual polygon {
    fill: #fffae6 !important;
    stroke: #d4930a !important;
    stroke-width: 1.5px !important;
  }

  /* Стрелки */
  .djs-connection .djs-visual path {
    stroke: #6a8fb8 !important;
    stroke-width: 1.5px !important;
    fill: none !important;
  }
  .djs-connection .djs-label text {
    fill: #5a7fa8 !important;
    font-style: italic !important;
    font-size: 11px !important;
  }
  marker path { fill: #6a8fb8 !important; }
</style>
"""


def _extract_svg(bpmn_xml: str) -> str:
    """Запускает bpmn-js в headless Chromium и возвращает экспортированный SVG."""
    from playwright.sync_api import sync_playwright

    template_html = TEMPLATE_PATH.read_text(encoding="utf-8")
    xml_json = json.dumps(bpmn_xml)
    html = template_html.replace(
        "var xml = window.__BPMN_XML__;",
        f"var xml = {xml_json};\nwindow.__BPMN_XML__ = xml;"
    )

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1600, "height": 1000})
        page.set_content(html, wait_until="networkidle")
        try:
            page.wait_for_function("window.__RENDER_DONE__ === true", timeout=20000)
        except Exception:
            err = page.evaluate("window.__RENDER_ERROR__")
            browser.close()
            raise RuntimeError(f"bpmn-js ошибка: {err}")
        svg_str = page.evaluate("window.__BPMN_SVG__")
        browser.close()

    if not svg_str:
        raise RuntimeError("bpmn-js вернул пустой SVG")
    return svg_str


def _inject_style(svg: str) -> str:
    """Вставляет StormBPMN CSS в SVG."""
    # Вставляем <style> сразу после открывающего тега <svg ...>
    return re.sub(r'(<svg[^>]*>)', r'\1' + STYLE_CSS, svg, count=1)


def _svg_to_png(svg: str, output_path: Path, scale: float = 2.0) -> Path:
    """Рендерит SVG → PNG через Playwright (нативный рендеринг браузера)."""
    from playwright.sync_api import sync_playwright

    # Оборачиваем SVG в HTML для корректного рендеринга
    html = f"""<!DOCTYPE html>
<html><head><meta charset='UTF-8'>
<style>* {{margin:0;padding:0}} body {{background:#fff}}</style>
</head><body>{svg}</body></html>"""

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(
            viewport={"width": 4000, "height": 3000},
            device_scale_factor=scale,
        )
        page.set_content(html, wait_until="domcontentloaded")

        # Ждём рендеринга SVG
        page.wait_for_timeout(500)

        # Размеры SVG через его viewBox или size
        dims = page.evaluate("""() => {
            var svg = document.querySelector('svg');
            if (!svg) return {w:800, h:600};
            var vb = svg.viewBox.baseVal;
            if (vb && vb.width > 0) return {w: vb.width, h: vb.height};
            return {
                w: parseFloat(svg.getAttribute('width')  || svg.clientWidth  || 800),
                h: parseFloat(svg.getAttribute('height') || svg.clientHeight || 600)
            };
        }""")

        w = max(10, dims['w'])
        h = max(10, dims['h'])
        pad = 20

        page.screenshot(
            path=str(output_path),
            clip={"x": -pad, "y": -pad, "width": w + 2*pad, "height": h + 2*pad}
        )
        browser.close()

    return output_path


def render_bpmn_to_png(bpmn_xml: str, output_path: Path, scale: float = 2.0) -> Path:
    """
    Полный пайплайн BPMN XML → PNG со StormBPMN-стилем.
    """
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    svg     = _extract_svg(bpmn_xml)
    svg_styled = _inject_style(svg)
    return _svg_to_png(svg_styled, output_path, scale=scale)
