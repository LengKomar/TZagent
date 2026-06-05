# Маппинг статусов сделок для B2C отчетов (Категория 11)

## Источник данных
**Таблица**: `crm_deal` с фильтром `CATEGORY_ID = '11'` (Розничные клиенты B2C)

## Статусы воронки B2C (Категория 11)

### ✅ Активные статусы (в работе)

| STATUS_ID | Название | Семантика | Описание |
|-----------|----------|-----------|----------|
| `C11:NEW` | Новый клиент | process | Первичное обращение |
| `C11:PREPARATION` | Предварительный расчёт | process | Подготовка КП |
| `C11:PREPAYMENT_INVOIC` | **Наработка** | process | Клиент заинтересован, ведутся переговоры |
| `C11:EXECUTING` | Создание заказа | process | Заказ оформляется |
| `C11:UC_H01KOY` | Принят в производство | process | В производстве |
| `C11:UC_3G46YI` | В производстве | process | Изготовление |
| `C11:UC_4WLFRK` | Готов к отгрузке | process | Готовится отгрузка |
| `C11:FINAL_INVOICE` | Оплата получена | process | Оплачено, готовится к отгрузке |
| `C11:UC_QX40B6` | Статус доставки | process | В доставке |

### ⏸️ Отложенные статусы

| STATUS_ID | Название | Семантика | Описание |
|-----------|----------|-----------|----------|
| `C11:UC_FYDW83` | **Отложено** | process | Клиент отложил решение |

### ✅ Успешные статусы (завершено)

| STATUS_ID | Название | Семантика | Описание |
|-----------|----------|-----------|----------|
| `C11:WON` | **Завершен** | success | Сделка успешно закрыта |

### ❌ Провальные статусы (отказ)

| STATUS_ID | Название | Семантика | Описание |
|-----------|----------|-----------|----------|
| `C11:LOSE` | **Отмена** | failure | Клиент отказался от сделки |

---

## Использование в SQL запросах

### Фильтр категории B2C
```sql
WHERE d.category_id = '11'
```

### Статусы для анализа конверсии

#### "Наработка" (активные лиды)
```sql
WHERE d.stage_id = 'C11:PREPAYMENT_INVOIC'
```

#### "Оформленный заказ" (успешные сделки)
```sql
WHERE d.stage_id IN ('C11:WON', 'C11:FINAL_INVOICE')
-- ИЛИ через семантику:
WHERE d.stage_semantic_id = 'S'  -- Success
```

#### "Отказ" (провальные сделки)
```sql
WHERE d.stage_id = 'C11:LOSE'
-- ИЛИ через семантику:
WHERE d.stage_semantic_id = 'F'  -- Failure
```

#### "Отложено" (временно приостановленные)
```sql
WHERE d.stage_id = 'C11:UC_FYDW83'
```

#### Все активные (в работе)
```sql
WHERE d.stage_semantic_id = 'P'  -- Process
  AND d.category_id = '11'
```

---

## Маппинг для отчетов

### Отчет 1: Источники привлечения
```sql
CASE 
    WHEN ds.semantics = 'process' THEN 'Наработка'
    WHEN ds.semantics = 'success' THEN 'Оформленный заказ'
    WHEN ds.semantics = 'failure' THEN 'Отказ'
END as status_name
```

### Отчет 2: Анализ конверсии
```sql
-- Конверсия из наработки в заказ
leads_count = COUNT(*) WHERE stage_id = 'C11:PREPAYMENT_INVOIC'
orders_count = COUNT(*) WHERE stage_semantic_id = 'S'
rejection_count = COUNT(*) WHERE stage_id = 'C11:LOSE'
```

### Отчет 5: Статус клиентской базы
```sql
-- Активные клиенты
WHERE stage_semantic_id = 'P' 
  AND stage_id != 'C11:UC_FYDW83'

-- Отложенные клиенты
WHERE stage_id = 'C11:UC_FYDW83'

-- В работе (конкретные этапы)
WHERE stage_id IN ('C11:NEW', 'C11:PREPARATION', 'C11:PREPAYMENT_INVOIC')
```

---

## JOIN с таблицей статусов

```sql
LEFT JOIN crm_status ds 
  ON ds.entity_id = 'DEAL_STAGE_11' 
  AND ds.status_id = d.stage_id
```

Или для всех категорий:
```sql
LEFT JOIN crm_status ds 
  ON ds.entity_id = CONCAT('DEAL_STAGE_', d.category_id)
  AND ds.status_id = d.stage_id
```

---

## Важные замечания

1. **Всегда добавляйте фильтр** `CATEGORY_ID = '11'` для B2C отчетов
2. **Используйте `stage_semantic_id`** для группировки по успеху/провалу/процессу
3. **Статус "Отложено"** (`C11:UC_FYDW83`) имеет семантику `process`, но должен учитываться отдельно
4. **Таблица product_row** для сделок: `crm_deal_product_row` (не crm_lead_product_row!)
5. **JOIN поле**: `pr.owner_id = d.id` (для сделок owner_id корректно)

---

## Альтернатива для лидов (crm_lead)

Если нужен аналогичный отчет по лидам:

| Статус лида | Аналог в сделках |
|-------------|------------------|
| `NEW`, `3`, `6` | "Наработка" (активные) |
| `CONVERTED` | "Оформленный заказ" (конвертирован в сделку) |
| `JUNK` | "Отказ" (некачественный лид) |

```sql
-- Лиды не имеют категорий и детальной воронки
-- Лиды не имеют статуса "Отложено"
-- Лиды используют STATUS_ID вместо STAGE_ID
```

