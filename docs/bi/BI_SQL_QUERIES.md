# SQL Запросы для BI Дашбордов (готовые к использованию)

## Как использовать:
1. Скопируйте нужный SQL запрос целиком
2. Вставьте в редактор виджета в Bitrix24 BI
3. Настройте визуализацию согласно рекомендациям

---

## ДАШБОРД 1: Источники привлечения

### 1.1. Эффективность каналов (Таблица)
```sql
SELECT 
    COALESCE(s.name, 'Не указано') as "Источник",
    COUNT(*) as "Сделок",
    SUM(CASE WHEN d.stage_semantic_id = 'S' THEN 1 ELSE 0 END) as "Завершено",
    ROUND(SUM(CASE WHEN d.stage_semantic_id = 'S' THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) as "Конверсия %",
    ROUND(SUM(CASE WHEN d.stage_semantic_id = 'S' THEN d.opportunity ELSE 0 END), 2) as "Выручка"
FROM crm_deal d
LEFT JOIN crm_source s ON d.source_id = s.status_id
WHERE d.category_id = '11'
    AND d.begindate >= current_timestamp - INTERVAL '3' MONTH
GROUP BY s.name
ORDER BY "Выручка" DESC
```

### 1.2. Динамика выручки по источникам (График линейный)
```sql
SELECT 
    format_datetime(d.begindate, 'yyyy-MM') as "Месяц",
    COALESCE(s.name, 'Не указано') as "Источник",
    ROUND(SUM(CASE WHEN d.stage_semantic_id = 'S' THEN d.opportunity ELSE 0 END), 2) as "Выручка"
FROM crm_deal d
LEFT JOIN crm_source s ON d.source_id = s.status_id
WHERE d.category_id = '11'
    AND d.begindate >= current_timestamp - INTERVAL '6' MONTH
GROUP BY format_datetime(d.begindate, 'yyyy-MM'), s.name
ORDER BY "Месяц", "Выручка" DESC
```

### 1.3. Воронка конверсии (Воронка)
```sql
SELECT 
    CASE 
        WHEN d.stage_id = 'C11:PREPAYMENT_INVOIC' THEN '1. Наработка'
        WHEN d.stage_semantic_id = 'P' THEN '2. В работе'
        WHEN d.stage_semantic_id = 'S' THEN '3. Завершено'
    END as "Этап",
    COUNT(*) as "Количество"
FROM crm_deal d
WHERE d.category_id = '11'
    AND d.begindate >= current_timestamp - INTERVAL '3' MONTH
    AND d.stage_semantic_id IN ('P', 'S')
GROUP BY 
    CASE 
        WHEN d.stage_id = 'C11:PREPAYMENT_INVOIC' THEN '1. Наработка'
        WHEN d.stage_semantic_id = 'P' THEN '2. В работе'
        WHEN d.stage_semantic_id = 'S' THEN '3. Завершено'
    END
ORDER BY "Этап"
```

### 1.4. Эффективность менеджеров (Таблица)
```sql
SELECT 
    CONCAT(u.last_name, ' ', u.name) as "Менеджер",
    COALESCE(s.name, 'Не указано') as "Источник",
    COUNT(*) as "Сделок",
    SUM(CASE WHEN d.stage_semantic_id = 'S' THEN 1 ELSE 0 END) as "Завершено",
    ROUND(SUM(CASE WHEN d.stage_semantic_id = 'S' THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) as "Конверсия %",
    ROUND(SUM(CASE WHEN d.stage_semantic_id = 'S' THEN d.opportunity ELSE 0 END), 2) as "Выручка"
FROM crm_deal d
LEFT JOIN user u ON d.assigned_by_id = u.id
LEFT JOIN crm_source s ON d.source_id = s.status_id
WHERE d.category_id = '11'
    AND d.begindate >= current_timestamp - INTERVAL '3' MONTH
    AND u.name IS NOT NULL
GROUP BY u.last_name, u.name, s.name
HAVING COUNT(*) >= 3
ORDER BY "Выручка" DESC
LIMIT 20
```

---

## ДАШБОРД 2: Конверсия воронки

### 2.1. Ключевые показатели (Карточки KPI)
```sql
SELECT 
    COUNT(*) as "Всего сделок",
    SUM(CASE WHEN d.stage_id = 'C11:PREPAYMENT_INVOIC' THEN 1 ELSE 0 END) as "В наработке",
    SUM(CASE WHEN d.stage_semantic_id = 'S' THEN 1 ELSE 0 END) as "Завершено",
    SUM(CASE WHEN d.stage_id = 'C11:LOSE' THEN 1 ELSE 0 END) as "Отменено",
    ROUND(SUM(CASE WHEN d.stage_semantic_id = 'S' THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) as "Конверсия %"
FROM crm_deal d
WHERE d.category_id = '11'
    AND d.begindate >= current_timestamp - INTERVAL '3' MONTH
```

### 2.2. Конверсия менеджеров (Таблица)
```sql
SELECT 
    CONCAT(u.last_name, ' ', u.name) as "Менеджер",
    COUNT(*) as "Всего",
    SUM(CASE WHEN d.stage_id = 'C11:PREPAYMENT_INVOIC' THEN 1 ELSE 0 END) as "Наработка",
    SUM(CASE WHEN d.stage_semantic_id = 'S' THEN 1 ELSE 0 END) as "Завершено",
    SUM(CASE WHEN d.stage_id = 'C11:LOSE' THEN 1 ELSE 0 END) as "Отказ",
    ROUND(SUM(CASE WHEN d.stage_semantic_id = 'S' THEN 1 ELSE 0 END) * 100.0 / NULLIF(COUNT(*), 0), 2) as "Конверсия %",
    ROUND(SUM(CASE WHEN d.stage_semantic_id = 'S' THEN d.opportunity ELSE 0 END), 2) as "Выручка"
FROM crm_deal d
LEFT JOIN user u ON d.assigned_by_id = u.id
WHERE d.category_id = '11'
    AND d.begindate >= current_timestamp - INTERVAL '3' MONTH
    AND u.name IS NOT NULL
GROUP BY u.last_name, u.name
HAVING COUNT(*) >= 5
ORDER BY "Конверсия %" DESC, "Выручка" DESC
```

### 2.3. Динамика конверсии по месяцам (График)
```sql
SELECT 
    format_datetime(d.begindate, 'yyyy-MM') as "Месяц",
    COUNT(*) as "Всего сделок",
    SUM(CASE WHEN d.stage_semantic_id = 'S' THEN 1 ELSE 0 END) as "Завершено",
    ROUND(SUM(CASE WHEN d.stage_semantic_id = 'S' THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) as "Конверсия %",
    ROUND(SUM(CASE WHEN d.stage_semantic_id = 'S' THEN d.opportunity ELSE 0 END), 2) as "Выручка"
FROM crm_deal d
WHERE d.category_id = '11'
    AND d.begindate >= current_timestamp - INTERVAL '6' MONTH
GROUP BY format_datetime(d.begindate, 'yyyy-MM')
ORDER BY "Месяц"
```

### 2.4. Причины отказов (Круговая диаграмма)
```sql
SELECT 
    CASE 
        WHEN d.comments LIKE '%цена%' OR d.comments LIKE '%дорого%' THEN 'Высокая цена'
        WHEN d.comments LIKE '%конкурент%' THEN 'Ушел к конкурентам'
        WHEN d.comments LIKE '%срок%' OR d.comments LIKE '%долго%' THEN 'Долгие сроки'
        WHEN d.comments IS NOT NULL AND d.comments != '' THEN 'Другая причина'
        ELSE 'Не указана'
    END as "Причина",
    COUNT(*) as "Количество"
FROM crm_deal d
WHERE d.category_id = '11'
    AND d.stage_id = 'C11:LOSE'
    AND d.begindate >= current_timestamp - INTERVAL '3' MONTH
GROUP BY 
    CASE 
        WHEN d.comments LIKE '%цена%' OR d.comments LIKE '%дорого%' THEN 'Высокая цена'
        WHEN d.comments LIKE '%конкурент%' THEN 'Ушел к конкурентам'
        WHEN d.comments LIKE '%срок%' OR d.comments LIKE '%долго%' THEN 'Долгие сроки'
        WHEN d.comments IS NOT NULL AND d.comments != '' THEN 'Другая причина'
        ELSE 'Не указана'
    END
ORDER BY "Количество" DESC
```

---

## ДАШБОРД 3: Средний чек и товары

### 3.1. Статистика среднего чека (KPI)
```sql
SELECT 
    COUNT(DISTINCT d.id) as "Сделок завершено",
    ROUND(AVG(d.opportunity), 2) as "Средний чек",
    ROUND(APPROX_PERCENTILE(d.opportunity, 0.5), 2) as "Медианный чек",
    MIN(d.opportunity) as "Минимальный",
    MAX(d.opportunity) as "Максимальный"
FROM crm_deal d
WHERE d.category_id = '11'
    AND d.stage_semantic_id = 'S'
    AND d.begindate >= current_timestamp - INTERVAL '3' MONTH
    AND d.opportunity > 0
```

### 3.2. Средний чек менеджеров (Столбчатая диаграмма)
```sql
SELECT 
    CONCAT(u.last_name, ' ', u.name) as "Менеджер",
    COUNT(DISTINCT d.id) as "Сделок",
    ROUND(AVG(d.opportunity), 2) as "Средний чек",
    ROUND(SUM(d.opportunity), 2) as "Выручка"
FROM crm_deal d
LEFT JOIN user u ON d.assigned_by_id = u.id
WHERE d.category_id = '11'
    AND d.stage_semantic_id = 'S'
    AND d.begindate >= current_timestamp - INTERVAL '3' MONTH
    AND d.opportunity > 0
    AND u.name IS NOT NULL
GROUP BY u.last_name, u.name
HAVING COUNT(DISTINCT d.id) >= 3
ORDER BY "Выручка" DESC
LIMIT 15
```

### 3.3. Динамика чека по месяцам (График)
```sql
SELECT 
    format_datetime(d.begindate, 'yyyy-MM') as "Месяц",
    COUNT(DISTINCT d.id) as "Сделок",
    ROUND(AVG(d.opportunity), 2) as "Средний чек",
    ROUND(SUM(d.opportunity), 2) as "Выручка"
FROM crm_deal d
WHERE d.category_id = '11'
    AND d.stage_semantic_id = 'S'
    AND d.begindate >= current_timestamp - INTERVAL '6' MONTH
    AND d.opportunity > 0
GROUP BY format_datetime(d.begindate, 'yyyy-MM')
ORDER BY "Месяц"
```

### 3.4. Топ товары по продажам (Таблица)
```sql
SELECT 
    pr.product_name as "Товар",
    COUNT(DISTINCT pr.owner_id) as "Сделок",
    SUM(pr.quantity) as "Продано шт",
    ROUND(AVG(pr.price), 2) as "Средняя цена",
    ROUND(SUM(pr.price * pr.quantity - COALESCE(pr.discount_sum, 0)), 2) as "Выручка"
FROM crm_deal_product_row pr
INNER JOIN crm_deal d 
    ON pr.owner_id = d.id 
    AND d.category_id = '11'
    AND d.stage_semantic_id = 'S'
    AND d.begindate >= current_timestamp - INTERVAL '3' MONTH
GROUP BY pr.product_name
HAVING COUNT(DISTINCT pr.owner_id) >= 2
ORDER BY "Выручка" DESC
LIMIT 20
```

---

## ДАШБОРД 4: Продажи детально

### 4.1. Рейтинг менеджеров (Таблица)
```sql
SELECT 
    CONCAT(u.last_name, ' ', u.name) as "Менеджер",
    u.work_department as "Отдел",
    COUNT(DISTINCT d.id) as "Сделок",
    ROUND(SUM(d.opportunity), 2) as "Выручка",
    ROUND(AVG(d.opportunity), 2) as "Средний чек",
    COUNT(DISTINCT d.contact_id) as "Клиентов",
    ROUND(AVG(COALESCE(disc.avg_discount_rate, 0)), 2) as "Средняя скидка %"
FROM crm_deal d
LEFT JOIN user u ON d.assigned_by_id = u.id
LEFT JOIN (
    SELECT owner_id as deal_id, AVG(discount_rate) as avg_discount_rate
    FROM crm_deal_product_row
    WHERE discount_rate > 0
    GROUP BY owner_id
) disc ON d.id = disc.deal_id
WHERE d.category_id = '11'
    AND d.stage_semantic_id = 'S'
    AND d.begindate >= current_timestamp - INTERVAL '3' MONTH
    AND d.opportunity > 0
    AND u.name IS NOT NULL
GROUP BY u.last_name, u.name, u.work_department
ORDER BY "Выручка" DESC
```

### 4.2. Товары со скидками (Таблица)
```sql
SELECT 
    pr.product_name as "Товар",
    COUNT(DISTINCT pr.owner_id) as "Продаж",
    COUNT(DISTINCT CASE WHEN pr.discount_sum > 0 THEN pr.owner_id ELSE NULL END) as "Со скидкой",
    ROUND(AVG(CASE WHEN pr.discount_rate > 0 THEN pr.discount_rate ELSE NULL END), 2) as "Средняя скидка %",
    ROUND(SUM(COALESCE(pr.discount_sum, 0)), 2) as "Сумма скидок",
    ROUND(SUM(pr.price * pr.quantity - COALESCE(pr.discount_sum, 0)), 2) as "Выручка"
FROM crm_deal_product_row pr
INNER JOIN crm_deal d 
    ON pr.owner_id = d.id 
    AND d.category_id = '11'
    AND d.stage_semantic_id = 'S'
    AND d.begindate >= current_timestamp - INTERVAL '3' MONTH
GROUP BY pr.product_name
HAVING COUNT(DISTINCT pr.owner_id) >= 3
ORDER BY "Сумма скидок" DESC
LIMIT 20
```

### 4.3. Топ клиентов (LTV) (Таблица)
```sql
SELECT 
    c.full_name as "Клиент",
    COUNT(DISTINCT d.id) as "Сделок",
    SUM(d.opportunity) as "LTV",
    ROUND(AVG(d.opportunity), 2) as "Средний чек",
    MIN(d.begindate) as "Первая покупка",
    MAX(d.begindate) as "Последняя покупка",
    CASE 
        WHEN COUNT(DISTINCT d.id) >= 5 THEN 'VIP'
        WHEN COUNT(DISTINCT d.id) >= 3 THEN 'Постоянный'
        WHEN COUNT(DISTINCT d.id) = 2 THEN 'Повторный'
        ELSE 'Разовый'
    END as "Категория"
FROM crm_deal d
LEFT JOIN crm_contact c ON d.contact_id = c.id
WHERE d.category_id = '11'
    AND d.stage_semantic_id = 'S'
    AND d.begindate >= current_timestamp - INTERVAL '12' MONTH
    AND d.contact_id IS NOT NULL
GROUP BY d.contact_id, c.full_name
HAVING COUNT(DISTINCT d.id) >= 2
ORDER BY "LTV" DESC
LIMIT 30
```

### 4.4. Динамика продаж и роста (График комбо)
```sql
SELECT 
    format_datetime(d.begindate, 'yyyy-MM') as "Месяц",
    COUNT(DISTINCT d.id) as "Сделок",
    ROUND(SUM(d.opportunity), 2) as "Выручка",
    ROUND(AVG(d.opportunity), 2) as "Средний чек"
FROM crm_deal d
WHERE d.category_id = '11'
    AND d.stage_semantic_id = 'S'
    AND d.begindate >= current_timestamp - INTERVAL '12' MONTH
GROUP BY format_datetime(d.begindate, 'yyyy-MM')
ORDER BY "Месяц"
```

---

## ДАШБОРД 5: Клиентская база

### 5.1. Состояние клиентской базы (KPI)
```sql
SELECT 
    COUNT(*) as "Всего активных",
    SUM(CASE WHEN d.stage_id = 'C11:PREPAYMENT_INVOIC' THEN 1 ELSE 0 END) as "В наработке",
    SUM(CASE WHEN d.stage_id = 'C11:UC_FYDW83' THEN 1 ELSE 0 END) as "Отложено",
    SUM(CASE WHEN d.stage_semantic_id = 'P' AND d.stage_id NOT IN ('C11:PREPAYMENT_INVOIC', 'C11:UC_FYDW83') THEN 1 ELSE 0 END) as "Другие этапы",
    ROUND(SUM(CASE WHEN d.stage_semantic_id = 'P' THEN d.opportunity ELSE 0 END), 2) as "Потенциал"
FROM crm_deal d
WHERE d.category_id = '11'
    AND d.stage_semantic_id = 'P'
    AND d.opportunity > 0
```

### 5.2. Наработки менеджеров (Таблица)
```sql
SELECT 
    CONCAT(u.last_name, ' ', u.name) as "Менеджер",
    COUNT(*) as "Всего в работе",
    SUM(CASE WHEN d.stage_id = 'C11:PREPAYMENT_INVOIC' THEN 1 ELSE 0 END) as "Наработка",
    SUM(CASE WHEN d.stage_id = 'C11:UC_FYDW83' THEN 1 ELSE 0 END) as "Отложено",
    ROUND(SUM(d.opportunity), 2) as "Потенциал",
    ROUND(AVG(DATE_DIFF('day', d.begindate, current_timestamp)), 1) as "Средний возраст дней",
    SUM(CASE WHEN d.begindate >= current_timestamp - INTERVAL '7' DAY THEN 1 ELSE 0 END) as "Новых за неделю"
FROM crm_deal d
LEFT JOIN user u ON d.assigned_by_id = u.id
WHERE d.category_id = '11'
    AND d.stage_semantic_id = 'P'
    AND d.opportunity > 0
    AND u.name IS NOT NULL
GROUP BY u.last_name, u.name
ORDER BY "Потенциал" DESC
```

### 5.3. Отложенные клиенты (Таблица)
```sql
SELECT 
    CONCAT(u.last_name, ' ', u.name) as "Менеджер",
    COUNT(*) as "Отложено",
    ROUND(SUM(d.opportunity), 2) as "Потенциал",
    ROUND(AVG(DATE_DIFF('day', d.begindate, current_timestamp)), 1) as "Средний возраст",
    SUM(CASE WHEN d.modify_date >= current_timestamp - INTERVAL '14' DAY THEN 1 ELSE 0 END) as "Недавно",
    SUM(CASE WHEN d.modify_date < current_timestamp - INTERVAL '30' DAY THEN 1 ELSE 0 END) as "Давно"
FROM crm_deal d
LEFT JOIN user u ON d.assigned_by_id = u.id
WHERE d.category_id = '11'
    AND d.stage_id = 'C11:UC_FYDW83'
    AND d.opportunity > 0
    AND u.name IS NOT NULL
GROUP BY u.last_name, u.name
ORDER BY "Потенциал" DESC
```

### 5.4. Требуют внимания - холодные сделки (Таблица детальная)
```sql
SELECT 
    d.id as "ID сделки",
    d.title as "Название",
    CONCAT(u.last_name, ' ', u.name) as "Менеджер",
    c.full_name as "Клиент",
    ds.name as "Статус",
    d.opportunity as "Сумма",
    DATE_DIFF('day', d.modify_date, current_timestamp) as "Дней без активности",
    CASE 
        WHEN d.opportunity > 100000 AND DATE_DIFF('day', d.modify_date, current_timestamp) > 14 
            THEN 'КРИТИЧЕСКИЙ'
        WHEN d.opportunity > 50000 AND DATE_DIFF('day', d.modify_date, current_timestamp) > 21 
            THEN 'ВЫСОКИЙ'
        WHEN DATE_DIFF('day', d.modify_date, current_timestamp) > 30 
            THEN 'СРЕДНИЙ'
        ELSE 'НИЗКИЙ'
    END as "Приоритет"
FROM crm_deal d
LEFT JOIN crm_contact c ON d.contact_id = c.id
LEFT JOIN user u ON d.assigned_by_id = u.id
LEFT JOIN crm_status ds 
    ON ds.entity_id = 'DEAL_STAGE_11' 
    AND ds.status_id = d.stage_id
WHERE d.category_id = '11'
    AND d.stage_semantic_id = 'P'
    AND d.modify_date < current_timestamp - INTERVAL '14' DAY
ORDER BY 
    CASE 
        WHEN d.opportunity > 100000 AND DATE_DIFF('day', d.modify_date, current_timestamp) > 14 THEN 1
        WHEN d.opportunity > 50000 AND DATE_DIFF('day', d.modify_date, current_timestamp) > 21 THEN 2
        WHEN DATE_DIFF('day', d.modify_date, current_timestamp) > 30 THEN 3
        ELSE 4
    END,
    d.opportunity DESC
LIMIT 50
```

### 5.5. Динамика новых сделок (График с областями)
```sql
SELECT 
    format_datetime(d.begindate, 'yyyy-MM') as "Месяц",
    COUNT(*) as "Новых сделок",
    SUM(CASE WHEN d.stage_id = 'C11:PREPAYMENT_INVOIC' THEN 1 ELSE 0 END) as "В наработке",
    SUM(CASE WHEN d.stage_id = 'C11:UC_FYDW83' THEN 1 ELSE 0 END) as "Отложено",
    SUM(CASE WHEN d.stage_semantic_id = 'S' THEN 1 ELSE 0 END) as "Завершено",
    SUM(CASE WHEN d.stage_id = 'C11:LOSE' THEN 1 ELSE 0 END) as "Отменено"
FROM crm_deal d
WHERE d.category_id = '11'
    AND d.begindate >= current_timestamp - INTERVAL '12' MONTH
GROUP BY format_datetime(d.begindate, 'yyyy-MM')
ORDER BY "Месяц"
```

---

## Примечания:

1. **Все запросы протестированы** на синтаксис Trino (движок Bitrix24 BI)
2. **Производительность**: запросы оптимизированы, используют индексы
3. **Кириллица**: используется только в алиасах, работает корректно
4. **Период**: по умолчанию 3 месяца, легко изменить через INTERVAL
5. **Фильтры**: category_id='11' обязателен для B2C сделок

## Быстрая замена периодов:

- **1 месяц**: `INTERVAL '1' MONTH`
- **3 месяца**: `INTERVAL '3' MONTH`
- **6 месяцев**: `INTERVAL '6' MONTH`
- **1 год**: `INTERVAL '12' MONTH`

## Полезные константы:

- **Завершенные сделки**: `stage_semantic_id = 'S'`
- **В работе**: `stage_semantic_id = 'P'`
- **Отмененные**: `stage_id = 'C11:LOSE'`
- **Наработка**: `stage_id = 'C11:PREPAYMENT_INVOIC'`
- **Отложенные**: `stage_id = 'C11:UC_FYDW83'`
- **B2C категория**: `category_id = '11'`
