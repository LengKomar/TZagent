"""
Генератор PlantUML-диаграммы: Воронка продаж / Бизнес-процесс.
"""
from typing import Optional


def _escape(text: str) -> str:
    """Экранирует двойные кавычки для PlantUML лейблов."""
    return text.replace('"', "'")


def generate_funnel(data: dict) -> str:
    """
    Генерирует PlantUML-код для схемы стадий воронки и действий на стадиях.
    """
    lines = []
    lines.append("@startuml")
    lines.append("skinparam backgroundColor #FFFFFF")
    lines.append("skinparam defaultFontName \"Segoe UI\"")
    lines.append("skinparam defaultFontSize 10")
    lines.append("skinparam ArrowColor #7f8c8d")
    lines.append("")
    lines.append(f"title {data.get('title', 'Воронка продаж')}")
    lines.append("")

    lines.append("!define LIGHTBLUE #d6eaf8")
    lines.append("!define BLUE #2980b9")
    lines.append("!define RED #e74c3c")
    lines.append("!define GREEN #27ae60")
    lines.append("!define ORANGE #f39c12")
    lines.append("!define GRAY #95a5a6")
    lines.append("!define STAGE_GREEN #d5f5e3")
    lines.append("!define LOSS_RED #fadbd8")
    lines.append("!define SOURCE_BG #ecf0f1")
    lines.append("")

    lead_sources = data.get("lead_sources", [])
    deal_stages = data.get("deal_stages", [])

    # Источники лидов — рисуем отдельно, без вложенных note в rectangle
    if lead_sources:
        lines.append("' -- Источники лидов --")
        lines.append("package \"Источники\" as sources SOURCE_BG {")
        for i, src in enumerate(lead_sources):
            name = _escape(src.get("name", f"Источник {i+1}"))
            actions = src.get("actions", [])
            action_texts = []
            for a in actions:
                a_text = _escape(a.get("text", ""))
                notify = _escape(a.get("notify_who", ""))
                when = _escape(a.get("notify_when", ""))
                if notify and when:
                    action_texts.append(f"Уведомление: {a_text}\\nКому: {notify}\\nКогда: {when}")
                else:
                    action_texts.append(a_text)

            label = name
            if action_texts:
                label += "\\n\\n" + "\\n".join(action_texts)

            lines.append(f'  rectangle "{label}" as src_{i} LIGHTBLUE')
        lines.append("}")
        lines.append("")

    # Стадии воронки — горизонтальный поток
    if deal_stages:
        lines.append("' -- Стадии сделки --")
        prev_stage_id: Optional[str] = None
        for i, stage in enumerate(deal_stages):
            name = _escape(stage.get("name", f"Стадия {i+1}"))
            desc = _escape(stage.get("description", ""))
            stage_id = f"stage_{i}"

            # Build stage body text
            body = f"**{name}**\\n{desc}"

            # Actions
            actions = stage.get("actions", [])
            action_lines = []
            for a in actions:
                a_type = a.get("type", "")
                if a_type == "robot":
                    cond = _escape(a.get("condition", ""))
                    notify_who = _escape(a.get("notify_who", ""))
                    notify_text = _escape(a.get("notify_text", ""))
                    al = "Робот:"
                    if cond:
                        al += f"\\n  условие: {cond}"
                    if notify_who:
                        al += f"\\n  кому: {notify_who}"
                    if notify_text:
                        al += f"\\n  текст: {notify_text}"
                    action_lines.append(al)
                elif a_type == "business_process":
                    al = f"БП: {_escape(a.get('name', ''))}\\n  запуск: {_escape(a.get('trigger', ''))}"
                    for sub_a in a.get("actions", []):
                        al += f"\\n  - {_escape(sub_a)}"
                    action_lines.append(al)
                elif a_type == "automation":
                    action_lines.append(f"Авто: {_escape(a.get('text', ''))}")

            if action_lines:
                body += "\\n\\n" + "\\n".join(action_lines)

            if i == 0:
                color = "LIGHTBLUE"
            elif i == len(deal_stages) - 1:
                color = "STAGE_GREEN"
            else:
                color = "STAGE_GREEN"

            lines.append(f'rectangle "{body}" as {stage_id} {color}')
            if prev_stage_id:
                lines.append(f"{prev_stage_id} --> {stage_id}")

            # Loss reasons
            loss = stage.get("loss_reasons") or stage.get("lead_loss_reasons")
            if loss:
                loss_id = f"loss_{i}"
                loss_body = "Причины отказа:\\n\\n" + "\\n".join([f"- {_escape(r)}" for r in loss])
                lines.append(f'rectangle "{loss_body}" as {loss_id} LOSS_RED')
                lines.append(f'{stage_id} ..> {loss_id} : проигрыш')

            prev_stage_id = stage_id

    lines.append("")
    lines.append("@enduml")
    return "\n".join(lines)


def render_diagram(puml_content: str, output_path: str, plantuml_jar: str) -> str:
    import subprocess
    import tempfile
    import os

    with tempfile.NamedTemporaryFile(mode='w', suffix='.puml', delete=False, encoding='utf-8') as f:
        f.write(puml_content)
        puml_path = f.name

    try:
        subprocess.run(
            ["java", "-jar", plantuml_jar, "-tpng", "-charset", "UTF-8",
             "-output", os.path.dirname(output_path), puml_path],
            capture_output=True, text=True, timeout=60
        )
        expected = puml_path.replace('.puml', '.png')
        if os.path.exists(expected) and expected != output_path:
            import shutil
            shutil.move(expected, output_path)
    finally:
        if os.path.exists(puml_path):
            os.unlink(puml_path)
        expected = puml_path.replace('.puml', '.png')
        if os.path.exists(expected):
            os.unlink(expected)

    return output_path if os.path.exists(output_path) else ""
