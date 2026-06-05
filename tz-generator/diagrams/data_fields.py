"""
Генератор PlantUML-диаграммы: Поля данных (схема сущностей).
"""
import os


def generate_data_fields(data: dict) -> str:
    """
    Генерирует PlantUML-код для схемы полей данных сущностей.
    Избегает вложенных note внутри rectangle-блоков.
    """
    lines = []
    lines.append("@startuml")
    lines.append("skinparam backgroundColor #FFFFFF")
    lines.append("skinparam defaultFontName \"Segoe UI\"")
    lines.append("skinparam defaultFontSize 9")
    lines.append("skinparam rectangleBorderColor #bdc3c7")
    lines.append("skinparam ArrowColor #95a5a6")
    lines.append("")
    lines.append(f"title {data.get('title', 'Поля данных')}")
    lines.append("")

    entity_colors = ["#d6eaf8", "#d5f5e3", "#fdebd0"]

    entities = data.get("entities", [])
    for ei, entity in enumerate(entities):
        entity_name = entity.get("name", f"Сущность {ei+1}")
        entity_color = entity_colors[ei % len(entity_colors)]
        entity_id = f"entity_{ei}"

        lines.append(f'package "{entity_name}" <<entity>> as {entity_id} #{entity_color} {{')
        lines.append("")

        groups = entity.get("groups", [])
        for gi, group in enumerate(groups):
            group_name = group.get("name", f"Группа {gi+1}")
            group_id = f"{entity_id}_g{gi}"

            # Build list of fields as text
            field_texts = []
            fields = group.get("fields", [])
            for fi, field in enumerate(fields):
                field_name = field.get("name", f"Поле {fi+1}")
                field_type = field.get("type", "")
                required = field.get("required", False)
                note = field.get("note", "")
                enum_values = field.get("enum_values", [])

                prefix = "* " if required else "  "
                line = f"{prefix}{field_name} ({field_type})"
                if required:
                    line += " (обяз.)"
                if note:
                    line += f"  [{note}]"
                field_texts.append(line)

                if enum_values:
                    for ev in enum_values:
                        field_texts.append(f"    - {ev}")

            body = f"**{group_name}**\\n\\n" + "\\n".join(field_texts)
            lines.append(f'  rectangle "{body}" as {group_id} #FFFFFF')

        lines.append("")
        lines.append("}")
        lines.append("")

    lines.append("@enduml")
    return "\n".join(lines)


def render_diagram(puml_content: str, output_path: str, plantuml_jar: str) -> str:
    import subprocess
    import tempfile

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
