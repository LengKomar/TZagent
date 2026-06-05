"""
Реформатирование ТЗ_Оримекс_Интернет_магазин_v2.docx
под стиль КФХ_техническое задание v.2.1.docx

КФХ-стиль:
  - Шрифт: Arial (основной), Segoe UI (заголовок документа и метки)
  - Цвета: 0166A2 (синий акцент), 2B3D4F (тёмно-синий), 333333 (серый)
  - Таблицы (обычные): заголовок ECECFF, чередование FFFFFF/F1F1F1, рамка 936FDA
  - Таблицы (метаинфо): рамка DEE3E6, чередование None/F7F9FA
"""

import copy
import sys
from pathlib import Path
from docx import Document
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from lxml import etree

# ─── Палитра КФХ ───────────────────────────────────────────────────────────────
COLOR_DARK       = "2B3D4F"   # основной тёмный текст
COLOR_BLUE       = "0166A2"   # синий акцент (подзаголовки)
COLOR_GREY       = "333333"   # таблицы — тело
COLOR_RED        = "C0392B"   # предупреждения (оставляем)
COLOR_SUBTLE     = "888888"   # примечания
COLOR_WARN_BG    = "F7F9FA"   # чередующийся фон (крупные таблицы)
COLOR_TBL_HEADER = "ECECFF"   # фон заголовка таблицы
COLOR_TBL_ODD    = "FFFFFF"   # нечётные строки
COLOR_TBL_EVEN   = "F1F1F1"   # чётные строки
COLOR_BORDER_DAT = "936FDA"   # рамка обычных таблиц (фиолетовая)
COLOR_BORDER_INF = "DEE3E6"   # рамка крупных/инфо таблиц

FONT_BODY  = "Arial"
FONT_TITLE = "Segoe UI"

# ─── Хелперы XML ───────────────────────────────────────────────────────────────

def set_attr(el, tag, val):
    if el is None:
        return
    el.set(qn(tag), val)


def get_or_create(parent, tag):
    child = parent.find(qn(tag))
    if child is None:
        child = OxmlElement(tag)
        parent.append(child)
    return child


def set_cell_shading(cell, fill_hex):
    tc = cell._tc
    tcPr = get_or_create(tc, "w:tcPr")
    shd = get_or_create(tcPr, "w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    if fill_hex:
        shd.set(qn("w:fill"), fill_hex)
    else:
        shd.set(qn("w:fill"), "auto")


def set_table_borders(table, color, sz="4"):
    tbl = table._tbl
    tblPr = get_or_create(tbl, "w:tblPr")
    borders = get_or_create(tblPr, "w:tblBorders")
    for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
        b = get_or_create(borders, f"w:{side}")
        b.set(qn("w:val"), "single")
        b.set(qn("w:sz"), sz)
        b.set(qn("w:space"), "0")
        b.set(qn("w:color"), color)


def set_run_font(run, font_name):
    rPr = get_or_create(run._r, "w:rPr")
    fonts = rPr.find(qn("w:rFonts"))
    if fonts is None:
        fonts = OxmlElement("w:rFonts")
        rPr.insert(0, fonts)
    fonts.set(qn("w:ascii"), font_name)
    fonts.set(qn("w:hAnsi"), font_name)
    fonts.set(qn("w:cs"), font_name)


def set_run_color(run, color_hex):
    rPr = get_or_create(run._r, "w:rPr")
    color_el = rPr.find(qn("w:color"))
    if color_el is None:
        color_el = OxmlElement("w:color")
        rPr.append(color_el)
    color_el.set(qn("w:val"), color_hex)


def get_run_color(run):
    rPr = run._r.find(qn("w:rPr"))
    if rPr is None:
        return None
    color_el = rPr.find(qn("w:color"))
    if color_el is None:
        return None
    return color_el.get(qn("w:val"))


def get_run_sz(run):
    rPr = run._r.find(qn("w:rPr"))
    if rPr is None:
        return None
    sz_el = rPr.find(qn("w:sz"))
    if sz_el is None:
        return None
    val = sz_el.get(qn("w:val"))
    return int(val) if val else None


def get_run_font(run):
    rPr = run._r.find(qn("w:rPr"))
    if rPr is None:
        return None
    fonts = rPr.find(qn("w:rFonts"))
    if fonts is None:
        return None
    return fonts.get(qn("w:ascii"))


def is_run_bold(run):
    rPr = run._r.find(qn("w:rPr"))
    if rPr is None:
        return False
    return rPr.find(qn("w:b")) is not None


# ─── Переформатирование параграфов ─────────────────────────────────────────────

def reformat_paragraph(p):
    for run in p.runs:
        sz = get_run_sz(run)
        color = get_run_color(run)
        bold = is_run_bold(run)
        font = get_run_font(run)

        # Не трогаем предупреждения красным — это значимая семантика
        if color == "C0392B":
            set_run_font(run, FONT_BODY)
            continue

        # Тонкие примечания (серые, мелкие)
        if color == "888888":
            set_run_font(run, FONT_BODY)
            continue

        # ─── Заголовок документа: "Техническое задание" (sz=48, bold)
        if sz == 48 and bold:
            set_run_font(run, FONT_TITLE)
            set_run_color(run, COLOR_DARK)
            continue

        # ─── Подзаголовок документа (sz=28)
        if sz == 28:
            set_run_font(run, FONT_TITLE)
            set_run_color(run, COLOR_DARK)
            continue

        # ─── Мета-строки (Клиент/Версия/Дата/Автор — sz=22, bold, color=555555)
        if sz == 22 and bold and color == "555555":
            set_run_font(run, FONT_BODY)
            set_run_color(run, COLOR_DARK)
            continue

        # ─── СОДЕРЖАНИЕ (sz=30, bold, color=1A1A2E)
        if sz == 30 and bold and color == "1A1A2E" and p.text.strip().upper() == "СОДЕРЖАНИЕ":
            set_run_font(run, FONT_BODY)
            set_run_color(run, COLOR_BLUE)
            continue

        # ─── Разделы верхнего уровня (sz=30, bold, color=1A1A2E)
        if sz == 30 and bold and color == "1A1A2E":
            set_run_font(run, FONT_BODY)
            set_run_color(run, COLOR_DARK)
            continue

        # ─── Подзаголовки (sz=24, bold, color=2C3E50)
        if sz == 24 and bold and (color == "2C3E50" or color is None):
            set_run_font(run, FONT_BODY)
            set_run_color(run, COLOR_BLUE)
            continue

        # ─── Под-подзаголовки (sz=22, bold, без цвета)
        if sz == 22 and bold and color not in ("555555", "888888", "C0392B"):
            set_run_font(run, FONT_BODY)
            if color is None or color == "1A1A2E":
                set_run_color(run, COLOR_DARK)
            continue

        # ─── Основной текст (sz=21, не жирный)
        if sz == 21 and not bold:
            set_run_font(run, FONT_BODY)
            continue

        # ─── Записи оглавления (sz=20)
        if sz == 20:
            set_run_font(run, FONT_BODY)
            continue

        # ─── Всё остальное: просто меняем шрифт с Calibri на Arial
        if font == "Calibri":
            set_run_font(run, FONT_BODY)


# ─── Переформатирование таблицы ────────────────────────────────────────────────

def reformat_table(table, ti):
    n_cols = len(table.columns)

    # Широкие таблицы (>= 4 столбцов): стиль метаинфо КФХ — лёгкие рамки
    # Узкие/средние таблицы (2-3 столбца): стиль полей данных — фиолетовые рамки
    if n_cols >= 4:
        border_color = COLOR_BORDER_INF
        border_sz = "6"
    else:
        border_color = COLOR_BORDER_DAT
        border_sz = "4"

    set_table_borders(table, border_color, border_sz)

    for ri, row in enumerate(table.rows):
        for ci, cell in enumerate(row.cells):
            if ri == 0:
                # Заголовочная строка
                set_cell_shading(cell, COLOR_TBL_HEADER)
                for p in cell.paragraphs:
                    for run in p.runs:
                        set_run_font(run, FONT_BODY)
                        set_run_color(run, COLOR_GREY)
                        # Убираем жирность у заголовков таблиц (стиль КФХ: не жирный)
                        rPr = run._r.find(qn("w:rPr"))
                        if rPr is not None:
                            b_el = rPr.find(qn("w:b"))
                            if b_el is not None:
                                rPr.remove(b_el)
            else:
                # Чередующиеся строки данных
                if n_cols >= 4:
                    # Крупные таблицы: None/F7F9FA (стиль КФХ table 4)
                    bg = COLOR_WARN_BG if ri % 2 == 1 else None
                else:
                    # Мелкие таблицы: FFFFFF/F1F1F1 (стиль КФХ tables 1-3)
                    bg = COLOR_TBL_EVEN if ri % 2 == 0 else COLOR_TBL_ODD

                set_cell_shading(cell, bg)
                for p in cell.paragraphs:
                    for run in p.runs:
                        cur_color = get_run_color(run)
                        set_run_font(run, FONT_BODY)
                        if cur_color != "C0392B":  # не трогаем красный
                            set_run_color(run, COLOR_GREY)


# ─── Основная функция ──────────────────────────────────────────────────────────

def main():
    input_path  = Path(__file__).parent / "output" / "ТЗ_Оримекс_Интернет_магазин_v2.docx"
    output_path = Path(__file__).parent / "output" / "ТЗ_Оримекс_Интернет_магазин_v3.docx"

    print(f"Читаю: {input_path}")
    doc = Document(str(input_path))

    # Меняем базовый шрифт Normal стиля
    normal_style = doc.styles["Normal"]
    normal_el = normal_style.element
    rPr_default = normal_el.find(".//" + qn("w:rPr"))
    if rPr_default is None:
        from docx.oxml import OxmlElement
        rPr_default = OxmlElement("w:rPr")
        normal_el.append(rPr_default)
    fonts_el = rPr_default.find(qn("w:rFonts"))
    if fonts_el is None:
        fonts_el = OxmlElement("w:rFonts")
        rPr_default.insert(0, fonts_el)
    fonts_el.set(qn("w:ascii"), FONT_BODY)
    fonts_el.set(qn("w:hAnsi"), FONT_BODY)
    fonts_el.set(qn("w:cs"), FONT_BODY)
    fonts_el.set(qn("w:eastAsia"), FONT_BODY)

    # Параграфы
    total_p = len(doc.paragraphs)
    print(f"Форматирую {total_p} параграфов...")
    for p in doc.paragraphs:
        reformat_paragraph(p)

    # Таблицы
    total_t = len(doc.tables)
    print(f"Форматирую {total_t} таблиц...")
    for ti, table in enumerate(doc.tables):
        reformat_table(table, ti)

    doc.save(str(output_path))
    print(f"\nГотово! Сохранено: {output_path}")
    print(f"Размер файла: {output_path.stat().st_size:,} байт")


if __name__ == "__main__":
    main()
