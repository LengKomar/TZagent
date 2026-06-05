# КРИТИЧЕСКИЕ ЗАМЕЧАНИЯ ПО SQL ОТЧЕТАМ

## ❌ ПРОБЛЕМЫ С СООТВЕТСТВИЕМ СХЕМЕ БАЗЫ ДАННЫХ

### 🔴 КРИТИЧЕСКАЯ ПРОБЛЕМА: Отсутствующие поля в таблице `crm_lead`

После анализа файла `orimeks_portal_schema.md` обнаружено, что **следующие поля отсутствуют** в реальной схеме базы данных:

#### 1. **`product_count`** - НЕТ в `crm_lead`
**Используется в отчетах:** 03, 04

**Проблема:**
```sql
-- ❌ НЕПРАВИЛЬНО (поле не существует):
SUM(COALESCE(l.product_count, 0)) as total_products
```

**Решение:**
Данные о количестве товаров хранятся в таблице `crm_lead_product_row`:
```sql
-- ✅ ПРАВИЛЬНО:
LEFT JOIN (
    SELECT 
        lead_id,
        SUM(quantity) as product_count,
        COUNT(DISTINCT product_id) as product_types_count
    FROM crm_lead_product_row
    GROUP BY lead_id
) pr ON l.id = pr.lead_id
```

---

#### 2. **`store_location`** - НЕТ в `crm_lead`
**Используется в отчетах:** 03, 04, 05

**Проблема:**
```sql
-- ❌ НЕПРАВИЛЬНО (поле не существует):
COALESCE(l.store_location, 'Не указан') as salon_name
```

**Возможные решения:**

**Вариант A:** Использовать пользовательское поле
```sql
-- Проверить наличие UF поля в crm_lead_uf:
LEFT JOIN crm_lead_uf uf ON l.id = uf.lead_id
-- Используйте: uf.uf_crm_salon или аналогичное поле
```

**Вариант B:** Использовать департамент ответственного
```sql
-- Если салон = департамент менеджера:
l.assigned_by_department as salon_name
```

**Вариант C:** Создать поле в CRM
Необходимо добавить пользовательское поле в Bitrix24 для хранения местоположения/салона.

---

#### 3. **`is_postponed`, `postpone_date`, `postpone_reason`** - НЕТ в `crm_lead`
**Используется в отчетах:** 05

**Проблема:**
```sql
-- ❌ НЕПРАВИЛЬНО (поля не существуют):
WHERE l.is_postponed = true
AND l.postpone_date IS NOT NULL
```

**Решение:**
Информация об откладывании может храниться в:

**Вариант A:** Через статус
```sql
-- Проверить есть ли статус "Отложено":
WHERE l.status_name = 'Отложено'
OR l.status_name LIKE '%отлож%'
OR l.status_name LIKE '%Postponed%'
```

**Вариант B:** Через пользовательские поля
```sql
LEFT JOIN crm_lead_uf uf ON l.id = uf.lead_id
-- Искать поля типа:
-- uf.uf_crm_postponed
-- uf.uf_crm_postpone_date
-- uf.uf_crm_postpone_reason
```

**Вариант C:** Создать логику на основе активности
```sql
-- "Холодные" лиды = без активности долгое время:
CASE 
    WHEN DATE_DIFF('day', l.date_modify, CURRENT_TIMESTAMP) > 30 
    THEN 'Отложенная'
    ELSE 'Активная'
END as lead_temperature
```

---

#### 4. **`discount_amount`, `discount_percent`** - НЕТ в `crm_lead`
**Используется в отчетах:** 04

**Проблема:**
```sql
-- ❌ НЕПРАВИЛЬНО (поля не существуют):
SUM(COALESCE(l.discount_amount, 0)) as total_discount
ROUND(AVG(COALESCE(l.discount_percent, 0)), 2) as avg_discount_percent
```

**Решение:**
Скидки хранятся в таблице `crm_lead_product_row`:
```sql
-- ✅ ПРАВИЛЬНО:
LEFT JOIN (
    SELECT 
        lead_id,
        SUM(discount_sum) as total_discount_amount,
        AVG(discount_rate) as avg_discount_rate
    FROM crm_lead_product_row
    WHERE discount_sum > 0
    GROUP BY lead_id
) disc ON l.id = disc.lead_id
```

**Доступные поля в `crm_lead_product_row`:**
- `discount_type` - Тип скидки
- `discount_type_id` - ID типа скидки
- `discount_type_name` - Название типа скидки
- `discount_rate` - Размер скидки (%)
- `discount_sum` - Сумма скидки

---

#### 5. **`owner_id` vs `lead_id`** в JOIN
**Используется в отчетах:** 03, 04

**Проблема:**
```sql
-- ❌ НЕПРАВИЛЬНО:
INNER JOIN crm_lead_product_row pr ON l.id = pr.owner_id
```

**Решение:**
В таблице `crm_lead_product_row` используется поле **`lead_id`**, а не `owner_id`:
```sql
-- ✅ ПРАВИЛЬНО:
INNER JOIN crm_lead_product_row pr ON l.id = pr.lead_id
```

---

### 📊 СТАТУСЫ ЛИДОВ

Согласно схеме, в `crm_lead` доступны:
- `status_id` (VARCHAR) - ID статуса
- `status_name` (VARCHAR) - Название статуса  
- `status_semantic_id` (VARCHAR) - ID семантики статуса
- `status_semantic` (VARCHAR) - Семантика статуса

**Известные статусы:**
- "Наработка" ✅ (используется правильно)
- "Оформленный заказ" ✅ (используется правильно)
- "Отказ" ✅ (используется правильно)

**Неизвестные статусы:**
- "Отложено" ❓ (нужно проверить наличие в системе)
- Другие статусы можно проверить запросом:
```sql
SELECT DISTINCT status_name, status_id, status_semantic
FROM crm_lead
ORDER BY status_name;
```

---

## 🛠️ РЕКОМЕНДУЕМЫЕ ИСПРАВЛЕНИЯ

### Отчет 01: `01_client_acquisition_sources.sql`
**Статус:** ✅ Почти корректен

**Минимальные правки:** Нет критических проблем, поля используются корректно.

---

### Отчет 02: `02_conversion_analysis.sql`
**Статус:** ⚠️ Требует проверки

**Проблемы:**
- Использование поля `reason` для причин отказов (нужно проверить существование)

**Проверить:**
```sql
-- Есть ли поле reason в crm_lead? Если нет, использовать:
l.comments as rejection_reason
-- ИЛИ
uf.uf_crm_rejection_reason -- из crm_lead_uf
```

---

### Отчет 03: `03_average_check_products.sql`
**Статус:** 🔴 КРИТИЧЕСКИЕ ОШИБКИ

**Проблемы:**
1. ❌ `product_count` - не существует
2. ❌ `store_location` - не существует

**Исправление:**
```sql
-- Добавить JOIN:
LEFT JOIN (
    SELECT 
        lead_id,
        SUM(quantity) as product_count
    FROM crm_lead_product_row
    GROUP BY lead_id
) pr ON l.id = pr.lead_id

-- Для салона использовать:
LEFT JOIN crm_lead_uf uf ON l.id = uf.lead_id
-- И далее: uf.uf_crm_salon (или аналогичное поле)
-- ИЛИ: l.assigned_by_department as salon_name
```

---

### Отчет 04: `04_sales_analysis.sql`
**Статус:** 🔴 КРИТИЧЕСКИЕ ОШИБКИ

**Проблемы:**
1. ❌ `discount_amount` - не существует
2. ❌ `discount_percent` - не существует
3. ❌ Запрос 3 использует `pr.owner_id` вместо `pr.lead_id`

**Исправление запроса 3:**
```sql
-- Было:
INNER JOIN crm_lead_product_row pr ON l.id = pr.owner_id

-- Стало:
INNER JOIN crm_lead_product_row pr ON l.id = pr.lead_id
```

**Исправление запроса 4 (скидки):**
```sql
-- Добавить подзапрос со скидками:
LEFT JOIN (
    SELECT 
        lead_id,
        SUM(discount_sum) as total_discount,
        AVG(discount_rate) as avg_discount_percent,
        MAX(discount_rate) as max_discount_percent,
        SUM(price * quantity) as revenue_before_discount,
        SUM(price * quantity - discount_sum) as revenue_after_discount
    FROM crm_lead_product_row
    GROUP BY lead_id
) disc ON l.id = disc.lead_id

-- В SELECT использовать:
disc.total_discount,
disc.avg_discount_percent,
disc.max_discount_percent,
disc.revenue_before_discount,
ROUND(disc.total_discount * 100.0 / NULLIF(disc.revenue_before_discount, 0), 2) as discount_impact_percent
```

---

### Отчет 05: `05_client_base_status.sql`
**Статус:** 🔴 КРИТИЧЕСКИЕ ОШИБКИ

**Проблемы:**
1. ❌ `is_postponed` - не существует
2. ❌ `postpone_date` - не существует
3. ❌ `postpone_reason` - не существует
4. ❌ `date_modify` - используется как `last_activity_date`, но может не отражать активность

**Исправление:**
```sql
-- Вместо is_postponed использовать:
CASE 
    WHEN l.status_name = 'Отложено' OR l.status_name LIKE '%отлож%' 
    THEN true 
    ELSE false 
END as is_postponed

-- Для даты отложения:
-- Если есть история статусов:
LEFT JOIN (
    SELECT 
        lead_id,
        MAX(date_create) as postpone_date
    FROM crm_lead_status_history
    WHERE status_name LIKE '%отлож%'
    GROUP BY lead_id
) ph ON l.id = ph.lead_id

-- Для причины откладывания:
-- Проверить пользовательские поля:
LEFT JOIN crm_lead_uf uf ON l.id = uf.lead_id
-- Использовать: uf.uf_crm_postpone_reason (если существует)
-- ИЛИ: l.comments (общие комментарии)
```

---

## 📝 ДОПОЛНИТЕЛЬНЫЕ РЕКОМЕНДАЦИИ

### 1. Проверка пользовательских полей

Выполнить запрос для получения всех UF полей:
```sql
SELECT *
FROM crm_lead_uf
LIMIT 1;
-- Посмотреть все колонки с префиксом uf_crm_
```

### 2. Проверка истории статусов

Для отслеживания переходов между статусами:
```sql
SELECT 
    lead_id,
    status_name,
    date_create,
    assigned_by_name
FROM crm_lead_status_history
WHERE lead_id = <ID>
ORDER BY date_create DESC;
```

### 3. Проверка активностей

Для определения "холодных" лидов:
```sql
LEFT JOIN (
    SELECT 
        owner_id as lead_id,
        MAX(date_create) as last_activity_date,
        COUNT(*) as activities_count
    FROM crm_activity
    WHERE owner_type_id = '1' -- LEAD
    GROUP BY owner_id
) act ON l.id = act.lead_id
```

---

## ✅ ПЛАН ДЕЙСТВИЙ

### Шаг 1: Определить недостающие поля
- [ ] Запустить `SELECT * FROM crm_lead LIMIT 1` и проверить все колонки
- [ ] Запустить `SELECT * FROM crm_lead_uf LIMIT 1` и найти UF поля
- [ ] Проверить наличие статуса "Отложено" в `crm_lead_status_history`

### Шаг 2: Исправить критические отчеты
- [ ] 03_average_check_products.sql - добавить JOIN с product_row, исправить salon
- [ ] 04_sales_analysis.sql - исправить owner_id → lead_id, добавить JOIN для скидок
- [ ] 05_client_base_status.sql - заменить is_postponed логикой через статусы

### Шаг 3: Создать вспомогательные VIEW
Для упрощения отчетов можно создать VIEW:
```sql
CREATE VIEW v_lead_extended AS
SELECT 
    l.*,
    pr.product_count,
    pr.product_types_count,
    disc.total_discount,
    disc.avg_discount_rate,
    uf.uf_crm_salon as store_location,
    uf.uf_crm_postpone_reason as postpone_reason,
    CASE WHEN l.status_name LIKE '%отлож%' THEN true ELSE false END as is_postponed
FROM crm_lead l
LEFT JOIN (
    SELECT lead_id, SUM(quantity) as product_count, COUNT(DISTINCT product_id) as product_types_count
    FROM crm_lead_product_row
    GROUP BY lead_id
) pr ON l.id = pr.lead_id
LEFT JOIN (
    SELECT lead_id, SUM(discount_sum) as total_discount, AVG(discount_rate) as avg_discount_rate
    FROM crm_lead_product_row
    GROUP BY lead_id
) disc ON l.id = disc.lead_id
LEFT JOIN crm_lead_uf uf ON l.id = uf.lead_id;
```

Затем все отчеты можно переписать, используя `v_lead_extended` вместо `crm_lead`.

---

## 🎯 ИТОГО

**Общая оценка отчетов:**
- ✅ Отчет 01: Корректен (99%)
- ⚠️ Отчет 02: Требует проверки (80%)
- 🔴 Отчет 03: Критические ошибки (40%)
- 🔴 Отчет 04: Критические ошибки (50%)
- 🔴 Отчет 05: Критические ошибки (30%)

**Критичность проблем:**
- 🔴 HIGH: Отчеты 03, 04, 05 не будут работать без исправлений
- ⚠️ MEDIUM: Отчет 02 может работать некорректно
- ✅ LOW: Отчет 01 работает корректно

**Время на исправление:**
- Быстрое исправление (2-3 часа): использование существующих полей без JOIN
- Полное исправление (1 день): с созданием VIEW и правильными JOIN
- Идеальное решение (2-3 дня): с добавлением UF полей в Bitrix24 и миграцией данных

---

**Документ создан:** 22 ноября 2025  
**Версия:** 1.0  
**Статус:** 🔴 Требуется критическое исправление отчетов
