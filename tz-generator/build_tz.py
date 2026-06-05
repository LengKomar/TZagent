#!/usr/bin/env python3
"""
Генератор PDF Технического Задания.

Использование:
    python build_tz.py <tz_file.yaml> [-o output.pdf]

Читает YAML с описанием ТЗ, генерирует PlantUML-диаграммы,
собирает HTML через Jinja2 и рендерит в PDF через WeasyPrint.

Зависимости:
    pip install weasyprint pyyaml jinja2
    + Java (для PlantUML)
    + PlantUML JAR (скачивается автоматически в папку скрипта)
"""

import argparse
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml
from jinja2 import Environment, FileSystemLoader


SCRIPT_DIR = Path(__file__).parent.resolve()
PLANTUML_JAR = SCRIPT_DIR / "plantuml.jar"
TEMPLATES_DIR = SCRIPT_DIR / "templates"
OUTPUT_DIR = SCRIPT_DIR / "output"
DIAGRAMS_SRC_DIR = SCRIPT_DIR / "diagrams"

PAGE_SIZES = {
    "a4": {"width": "210mm", "height": "297mm"},
    "a3": {"width": "297mm", "height": "420mm"},
    "a4_landscape": {"width": "297mm", "height": "210mm"},
}


def download_plantuml():
    """Скачивает PlantUML JAR если отсутствует."""
    if PLANTUML_JAR.exists():
        return
    import urllib.request
    url = "https://github.com/plantuml/plantuml/releases/download/v1.2024.8/plantuml-1.2024.8.jar"
    print(f"[...] Скачиваю PlantUML...")
    urllib.request.urlretrieve(url, PLANTUML_JAR)
    print(f"[OK] PlantUML загружен ({PLANTUML_JAR.stat().st_size} байт)")


def render_diagram(puml_content: str, output_path: Path) -> Path:
    """Рендерит PlantUML код в PNG используя локальный JAR."""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".puml", delete=False, encoding="utf-8") as f:
        f.write(puml_content)
        puml_path = Path(f.name)

    try:
        result = subprocess.run(
            ["java", "-jar", str(PLANTUML_JAR), "-tpng", "-charset", "UTF-8",
             "-output", str(output_path.parent), str(puml_path)],
            capture_output=True, text=True, timeout=120,
        )
        if result.returncode != 0:
            print(f"[!] PlantUML error: {result.stderr[:500]}")

        # PlantUML outputs <name>.png in output directory
        expected = output_path.parent / puml_path.with_suffix(".png").name
        if expected.exists() and expected != output_path:
            shutil.move(str(expected), str(output_path))
    finally:
        if puml_path.exists():
            puml_path.unlink()
        expected_check = output_path.parent / puml_path.with_suffix(".png").name
        if expected_check.exists():
            expected_check.unlink()

    if not output_path.exists():
        print(f"[!] Диаграмма не создана: {output_path}")
    return output_path


def build_tz(yaml_path: Path, output_pdf: Path, page_size: str = "a4"):
    """Основная сборочная функция."""

    # 1. Проверяем PlantUML
    download_plantuml()

    # 2. Читаем YAML
    print(f"[...] Читаю {yaml_path}")
    with open(yaml_path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)

    # 3. Создаем временную рабочую директорию для сборки
    work_dir = Path(tempfile.mkdtemp(prefix="tz_build_"))
    diagrams_out = work_dir / "diagrams"
    diagrams_out.mkdir(exist_ok=True)

    # 4. Генерируем диаграммы
    meta = data.get("meta", {})
    diagrams_generated = []

    # 4a. Оргструктура
    org_structure = data.get("org_structure")
    if org_structure:
        print("[...] Генерирую оргструктуру...")
        from diagrams.org_structure import generate_org_structure
        puml = generate_org_structure(org_structure)
        path = diagrams_out / "org_structure.png"
        if render_diagram(puml, path).exists():
            diagrams_generated.append("org_structure")
            print("[OK] Оргструктура готова")

    # 4b. Воронка
    funnel = data.get("funnel")
    if funnel:
        print("[...] Генерирую воронку продаж...")
        from diagrams.funnel import generate_funnel
        puml = generate_funnel(funnel)
        path = diagrams_out / "funnel.png"
        if render_diagram(puml, path).exists():
            diagrams_generated.append("funnel")
            print("[OK] Воронка готова")

    # 4c. Поля данных — рендерятся HTML-шаблоном напрямую (без PlantUML)
    data_fields = data.get("data_fields")
    if data_fields:
        diagrams_generated.append("data_fields")
        print("[OK] Схема полей данных будет отрендерена в HTML")

    # 4d. BPMN бизнес-процесс
    bpmn_process = data.get("bpmn_process")
    if bpmn_process:
        print("[...] Генерирую BPMN диаграмму процесса...")
        import sys as _sys
        _sys.path.insert(0, str(SCRIPT_DIR))
        try:
            from diagrams.bpmn_process import generate_bpmn
            from diagrams.bpmn_render import render_bpmn_to_png
            bpmn_xml = generate_bpmn(bpmn_process)
            path = diagrams_out / "bpmn_process.png"
            render_bpmn_to_png(bpmn_xml, path, scale=2.0)
            if path.exists():
                diagrams_generated.append("bpmn_process")
                print("[OK] BPMN диаграмма готова")
        except Exception as _e:
            print(f"[!] BPMN ошибка: {_e}")

    # 5. Рендерим HTML
    print("[...] Рендеринг HTML...")
    env = Environment(loader=FileSystemLoader(str(TEMPLATES_DIR)))
    template = env.get_template("tz_template.html")

    # Инжектим в данные флаг о наличии диаграмм
    data["_diagrams"] = diagrams_generated

    html_content = template.render(**data)

    html_path = work_dir / "tz_document.html"
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(html_content)

    # 6. Конвертируем в PDF через Playwright (Chromium headless)
    print("[...] Генерация PDF...")
    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.goto(f"file:///{html_path.as_posix()}", wait_until="networkidle")
        page.pdf(
            path=str(output_pdf),
            format=page_size.upper() if page_size in ("a4", "a3") else "A4",
            print_background=True,
            margin={"top": "15mm", "bottom": "15mm", "left": "12mm", "right": "12mm"},
        )
        browser.close()
    print(f"[OK] PDF создан: {output_pdf}")
    print(f"[OK] Размер: {output_pdf.stat().st_size:,} байт")
    print(f"[OK] Страниц A4: ориентировочно ~{len(data.get('tasks', [])) + len(diagrams_generated) + 1}")

    # 7. Очистка
    shutil.rmtree(work_dir, ignore_errors=True)

    return output_pdf


def main():
    parser = argparse.ArgumentParser(
        description="Генератор PDF Технического Задания",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Пример:
  python build_tz.py examples/trial_service.yaml
  python build_tz.py my_tz.yaml -o output/ТЗ_Проект.pdf
  python build_tz.py my_tz.yaml --page-size a3
        """,
    )
    parser.add_argument("tz_file", type=Path, help="Путь к YAML-файлу с ТЗ")
    parser.add_argument("-o", "--output", type=Path, help="Путь для выходного PDF (по умолчанию: output/ТЗ_<имя_файла>.pdf)")
    parser.add_argument("--page-size", default="a4", choices=list(PAGE_SIZES.keys()), help="Размер страницы")
    args = parser.parse_args()

    if not args.tz_file.exists():
        print(f"[!] Файл не найден: {args.tz_file}")
        sys.exit(1)

    if args.output:
        output_pdf = args.output.resolve()
    else:
        OUTPUT_DIR.mkdir(exist_ok=True)
        stem = args.tz_file.stem
        output_pdf = (OUTPUT_DIR / f"ТЗ_{stem}.pdf").resolve()

    # Добавляем директорию diagrams в sys.path для импортов
    sys.path.insert(0, str(SCRIPT_DIR))

    try:
        build_tz(args.tz_file.resolve(), output_pdf, args.page_size)
    except Exception as e:
        print(f"[!] Ошибка сборки: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
