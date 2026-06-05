# Подготовка Технических Заданий для порталов

Инструментарий для автоматизации подготовки Технических Заданий (ТЗ) для корпоративных порталов на платформе Bitrix24.

## Возможности

- **Подключение к порталу** — MCP-сервер для аудита через REST API
- **Аудит портала** — SQL-запросы для сбора структуры, полей, статусов
- **Транскрибация встреч** — запись, расшифровка и анализ требований
- **Генерация ТЗ** — автоматическое создание PDF с диаграммами из YAML

## Быстрый старт

### 1. Подключение к порталу клиента

Отредактируй `.vscode/mcp.json` — укажи вебхук клиента:

```json
"env": {
  "BITRIX_WEBHOOK_URL": "https://<портал>.bitrix24.ru/rest/<user_id>/<webhook_key>/"
}
```

### 2. Аудит портала

```bash
# Запустить SQL-запросы аудита через BI Connector
# Скопировать схему портала
cp database/schema_template.md database/<клиент>_portal_schema.md
```

### 3. Создание ТЗ

```bash
cd tz-generator
cp tz_schema.yaml <клиент>.yaml
# ... заполнить YAML ...
python build_tz.py <клиент>.yaml -o output/ТЗ_<клиент>.pdf
```

## Структура проекта

```
├── .vscode/mcp.json          # MCP-конфигурация
├── Claude.md                 # Контекст для AI
├── AGENTS.md                 # Инструкции для Kilo
├── sql-queries/              # SQL для аудита
├── database/                 # Схемы БД
├── data/audit_templates/     # Шаблоны данных
├── docs/
│   ├── TZ/                   # Шаблоны ТЗ
│   ├── analysis/             # Анализ встреч
│   ├── technical/            # Технические заметки
│   └── bi/                   # BI-документация
└── tz-generator/             # Генератор PDF-ТЗ
```

## Зависимости для генератора ТЗ

- Python 3.10+
- Java (PlantUML)
- `pip install pyyaml jinja2 playwright`
- `playwright install chromium`
