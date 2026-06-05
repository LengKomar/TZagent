"""
Генератор PlantUML-диаграммы: Организационная структура компании.
"""
import os

def generate_org_structure(data: dict) -> str:
    """
    Генерирует PlantUML-код для иерархической оргструктуры.

    Ожидаемый формат data:
    {
        "title": "Структура компании",
        "root": {
            "title": "Генеральный директор",
            "name": "Иванов И.И.",
            "children": [...]
        }
    }
    """
    lines = []
    lines.append("@startuml")
    lines.append("skinparam backgroundColor #FFFFFF")
    lines.append("skinparam defaultFontName \"Segoe UI\"")
    lines.append("skinparam defaultFontSize 11")
    lines.append("")
    lines.append(f"title {data.get('title', 'Оргструктура')}")
    lines.append("")

    lines.append("skinparam rectangle {")
    lines.append("  BackgroundColor<<root>> #2c3e50")
    lines.append("  FontColor<<root>> #FFFFFF")
    lines.append("  FontStyle<<root>> Bold")
    lines.append("  BackgroundColor<<dept>> #2980b9")
    lines.append("  FontColor<<dept>> #FFFFFF")
    lines.append("  BackgroundColor<<staff>> #ecf0f1")
    lines.append("  FontColor<<staff>> #2c3e50")
    lines.append("  BorderColor #bdc3c7")
    lines.append("  RoundCorner 6")
    lines.append("}")
    lines.append("")

    counter = [0]

    def add_node(node: dict, parent_id: str | None, level: int = 0) -> str:
        node_id = f"node_{counter[0]}"
        counter[0] += 1

        title = node.get("title", "")
        name = node.get("name", "")

        if level == 0:
            stereotype = "root"
            display = f"**{title}**\\n{name}" if name else f"**{title}**"
        elif level == 1:
            stereotype = "dept"
            display = f"**{title}**\\n{name}" if name else f"**{title}**"
        else:
            stereotype = "staff"
            display = f"{title}\\n{name}" if name else title

        lines.append(f'rectangle "{display}" <<{stereotype}>> as {node_id}')

        if parent_id:
            lines.append(f"{parent_id} --> {node_id}")

        children = node.get("children", [])
        for child in children:
            add_node(child, node_id, level + 1)

        return node_id

    root = data.get("root", {})
    if root:
        add_node(root, None, 0)

    lines.append("")
    lines.append("@enduml")
    return "\n".join(lines)


def render_diagram(puml_content: str, output_path: str, plantuml_jar: str) -> str:
    """Рендерит PlantUML в PNG."""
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
        # PlantUML names output after the .puml file; rename to desired name
        expected = puml_path.replace('.puml', '.png')
        if os.path.exists(expected) and expected != output_path:
            import shutil
            shutil.move(expected, output_path)
    finally:
        if os.path.exists(puml_path):
            os.unlink(puml_path)
        # Clean up any leftover
        expected = puml_path.replace('.puml', '.png')
        if os.path.exists(expected):
            os.unlink(expected)

    return output_path if os.path.exists(output_path) else ""
