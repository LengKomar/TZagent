# TZ Generator — Генератор PDF Технических Заданий

## Что это

Инструмент для автоматической генерации PDF-документов Технического Задания (ТЗ) из YAML-описания. Создаёт структурированные документы с диаграммами PlantUML.

## Быстрый старт

```bash
cd tz-generator
python build_tz.py examples/trial_service.yaml
# PDF появится в output/ТЗ_trial_service.pdf
```

## Как создать ТЗ

### 1. Скопируй шаблон

```bash
cp tz_schema.yaml <проект>.yaml
```

### 2. Заполни YAML

Схема полей описана в `tz_schema.yaml` (с комментариями). Основные разделы:

| Секция | Назначение | Тип вывода |
|--------|-----------|------------|
| `meta` | Титул: название, компания, контакты | Текст |
| `tasks` | Список задач с подпунктами | Текст |
| `org_structure` | Иерархия должностей | Диаграмма |
| `funnel` | Стадии воронки, действия, автоматизации | Диаграмма |
| `data_fields` | Поля сущностей (Лид/Сделка/Компания) | Диаграмма |
| `integrations` | Обмен данными между системами | Текст + диаграмма |
| `extra_sections` | Произвольные текстовые разделы | Текст |

### 3. Сгенерируй PDF

```bash
python build_tz.py <проект>.yaml -o output/ТЗ_<проект>.pdf
```

## Как это работает

```
YAML-файл
  ├─ txt → Jinja2 HTML-шаблон
  ├─ org_structure → PlantUML (.puml) → Java → PNG
  ├─ funnel → PlantUML (.puml) → Java → PNG
  ├─ data_fields → PlantUML (.puml) → Java → PNG
  └─ HTML + PNGs → Playwright (Chromium) → PDF
```

## Зависимости

- **Python 3.10+** + пакеты: `pyyaml`, `jinja2`, `playwright`
- **Java** (для PlantUML, `java` должен быть в PATH)
- **PlantUML JAR** (скачивается автоматически при первом запуске)
- **Playwright Chromium** (`playwright install chromium`)

## Структура проекта

```
tz-generator/
├── build_tz.py              # Главный сборочный скрипт
├── tz_schema.yaml           # Схема ввода ТЗ (с комментариями)
├── diagrams/
│   ├── org_structure.py     # Генератор оргструктуры
│   ├── funnel.py            # Генератор воронки продаж
│   └── data_fields.py       # Генератор схемы полей
├── templates/
│   └── tz_template.html     # Jinja2 HTML-шаблон документа
├── examples/
│   └── trial_service.yaml   # Пример ТЗ
└── output/                  # Сгенерированные PDF
```

## Ограничения

- PlantUML не поддерживает кириллицу в некоторых элементах диаграмм
- Размеры диаграмм могут требовать ручной корректировки
- Playwright не поддерживает `@page` CSS в полной мере
