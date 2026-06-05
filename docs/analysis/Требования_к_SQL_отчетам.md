# ТРЕБОВАНИЯ К SQL ОТЧЕТАМ НА ОСНОВЕ ВСТРЕЧИ

---

## 📋 СООТВЕТСТВИЕ ТЗ И СОЗДАННЫХ SQL ОТЧЕТОВ

| № | Раздел ТЗ | SQL Файл | Количество запросов | Описание |
|---|-----------|----------|---------------------|----------|
| 1 | **Отчет по источникам привлечения клиентов** | `01_client_acquisition_sources.sql` | 4 запроса | • Основной отчет по источникам (source_name, UTM)<br>• Детализация по менеджерам<br>• Временная динамика по месяцам<br>• ROI анализ с расходами на рекламу |
| 2 | **Конверсия из наработки в оформленный заказ**<br>**Конверсия из наработки в отказ** | `02_conversion_analysis.sql` | 5 запросов | • Общая конверсия (Наработка → Заказ/Отказ)<br>• Конверсия по менеджерам<br>• Конверсия по источникам<br>• Динамика конверсии по периодам<br>• Анализ причин отказов |
| 3 | **Средний чек и количество товаров:**<br>• По менеджеру<br>• По всему салону<br>• По розничной сети | `03_average_check_products.sql` | 6 запросов | • Средний чек по менеджерам (с медианой, мин/макс)<br>• Средний чек по салонам<br>• Средний чек по всей розничной сети<br>• Детализация: менеджер + салон<br>• Динамика среднего чека по месяцам<br>• Сравнение салонов с ранжированием |
| 4 | **Анализ продаж:**<br>• Продажи по каждому менеджеру<br>• Продажи по каждому салону<br>• Менеджер - товары - сумма<br>• Менеджер - клиенты - скидки<br>• Менеджер - клиенты - суммы | `04_sales_analysis.sql` | 7 запросов | • Продажи по менеджерам (с повторными продажами)<br>• Продажи по салонам (доля от сети)<br>• Менеджер × товары (детализация по товарам)<br>• Менеджер × клиенты × скидки (анализ скидок)<br>• Менеджер × клиенты × суммы (LTV, сегментация)<br>• Топ-5 менеджеров<br>• Динамика продаж по неделям |
| 5 | **Аналитика по клиентской базе:**<br>• Количество и сумма наработок в работе<br>• Количество и сумма отложенных наработок<br>• Количество и сумма активных наработок (без отложенных) | `05_client_base_status.sql` | 7 запросов | • Общий обзор по статусам<br>• Наработки в работе по менеджерам<br>• Отложенные наработки (причины, сроки)<br>• Активные наработки без отложенных<br>• Сравнение менеджеров<br>• Динамика по месяцам<br>• Распределение по возрасту (горячие/холодные) |

### 📊 Статистика по созданным отчетам:

- **Всего SQL файлов:** 5
- **Всего SQL запросов:** 29
- **Основных метрик:** 100+
- **Дополнительных аналитик:** 12+

### 🎯 Ключевые особенности реализации:

1. **Совместимость с Trino:**
   - Все имена полей в латинице (source_name, manager_name, total_revenue)
   - Использование NULLIF для защиты от деления на ноль
   - APPROX_PERCENTILE для расчета медианы

2. **Статистическая значимость:**
   - Минимальные пороги для отображения данных (3-5 записей)
   - Фильтрация по временным периодам (3-12 месяцев)

3. **Продвинутая аналитика:**
   - Оконные функции (RANK, LAG, PARTITION BY)
   - Когортный анализ клиентов
   - ROI и конверсионные метрики

4. **Визуализация:**
   - Рекомендации по типам графиков в комментариях
   - KPI карточки для дашбордов
   - Сравнительные метрики

---

## 🎯 КОРРЕКТИРОВКИ ТЕКУЩЕГО ОТЧЕТА `01_client_acquisition_sources.sql`

### ✅ ЧТО УЖЕ РЕАЛИЗОВАНО:

1. **Основной отчет по источникам**
   - ✅ Источники привлечения (source_name, utm_source, utm_medium, utm_campaign)
   - ✅ Количество лидов
   - ✅ Конверсия
   - ✅ Суммы (потенциальная и конвертированная)

2. **Детализация по менеджерам**
   - ✅ Эффективность каждого менеджера
   - ✅ Персональная конверсия
   - ✅ Выручка по менеджерам

3. **Временная динамика**
   - ✅ Динамика по месяцам
   - ✅ Группировка по источникам

4. **ROI анализ**
   - ✅ Расходы на рекламу
   - ✅ Выручка
   - ✅ ROI процент

---

## 🔄 ЧТО НУЖНО ИЗМЕНИТЬ/ДОПОЛНИТЬ:

### 1. ТЕРМИНОЛОГИЯ В ФИЛЬТРАХ

**Текущее состояние:**
```sql
WHERE l.status_name IN ('Наработка', 'Оформленный заказ')
```

**Требуется:**
- "Наработка" = правильно (это стадия в воронке "Розничные клиенты")
- "Оформленный заказ" = правильно (финальная стадия)

✅ **Терминология корректна**, оставляем как есть

---

### 2. ДОБАВИТЬ ОТЧЕТ: СОСТОЯНИЕ КЛИЕНТСКОЙ БАЗЫ

**Новый отчет:** `02_client_base_status.sql`

**Требуемые метрики:**
```sql
-- Количество и сумма наработок в работе
SELECT 
    -- Общие наработки в работе (не закрытые)
    COUNT(*) as total_in_progress,
    SUM(l.opportunity) as total_amount,
    
    -- Отложенные (статус "Отложено")
    SUM(CASE WHEN l.status_name = 'Отложено' THEN 1 ELSE 0 END) as postponed_count,
    SUM(CASE WHEN l.status_name = 'Отложено' THEN l.opportunity ELSE 0 END) as postponed_amount,
    
    -- Активные (в работе без отложенных)
    COUNT(*) - SUM(CASE WHEN l.status_name = 'Отложено' THEN 1 ELSE 0 END) as active_count,
    SUM(l.opportunity) - SUM(CASE WHEN l.status_name = 'Отложено' THEN l.opportunity ELSE 0 END) as active_amount,
    
    -- Доли
    ROUND(SUM(CASE WHEN status_name = 'Оформленный заказ' THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) as order_rate,
    ROUND(SUM(CASE WHEN status_name = 'Отказ' THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) as rejection_rate

FROM crm_lead l
WHERE l.status_name NOT IN ('Оформленный заказ', 'Отказ')
GROUP BY l.assigned_by_name, l.assigned_by_department
```

---

### 3. ДОБАВИТЬ ОТЧЕТ: ПРОСРОЧЕННЫЕ ЗАДАЧИ

**Новый отчет:** `03_overdue_tasks.sql`

**Требуемые метрики:**
```sql
-- Анализ просроченных задач по менеджерам
SELECT 
    t.responsible_user_name as manager_name,
    u.department as department,
    
    -- Всего задач
    COUNT(*) as total_tasks,
    
    -- Просроченные
    SUM(CASE WHEN t.deadline < CURRENT_TIMESTAMP AND t.status != 'COMPLETED' THEN 1 ELSE 0 END) as overdue_tasks,
    
    -- Процент просрочки
    ROUND(
        SUM(CASE WHEN t.deadline < CURRENT_TIMESTAMP AND t.status != 'COMPLETED' THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2
    ) as overdue_percentage,
    
    -- Выполненные вовремя
    SUM(CASE 
        WHEN t.status = 'COMPLETED' AND t.closed_date <= t.deadline THEN 1 
        ELSE 0 
    END) as completed_on_time,
    
    -- Средняя задержка (в днях)
    AVG(CASE 
        WHEN t.status = 'COMPLETED' AND t.closed_date > t.deadline 
        THEN date_diff('day', t.deadline, t.closed_date) 
        ELSE NULL 
    END) as avg_delay_days

FROM crm_tasks t
LEFT JOIN user u ON t.responsible_user_id = u.id
WHERE t.entity_type = 'LEAD'
    AND t.date_create >= CURRENT_TIMESTAMP - INTERVAL '1' MONTH
GROUP BY t.responsible_user_name, u.department
ORDER BY overdue_percentage DESC
```

---

### 4. ДОБАВИТЬ ОТЧЕТ: КОММУНИКАЦИИ С КЛИЕНТАМИ

**Новый отчет:** `04_client_communications.sql`

**Требуемые метрики:**
```sql
-- Анализ коммуникаций с клиентами
SELECT 
    l.id as lead_id,
    l.title as lead_title,
    l.assigned_by_name as manager_name,
    l.status_name,
    
    -- Дата последней коммуникации
    MAX(a.created_date) as last_communication_date,
    
    -- Дней с последней коммуникации
    date_diff('day', MAX(a.created_date), CURRENT_TIMESTAMP) as days_since_last_contact,
    
    -- Количество коммуникаций
    COUNT(a.id) as total_communications,
    
    -- Типы коммуникаций
    SUM(CASE WHEN a.type_id = 'CALL' THEN 1 ELSE 0 END) as calls_count,
    SUM(CASE WHEN a.type_id = 'MESSAGE' THEN 1 ELSE 0 END) as messages_count,
    SUM(CASE WHEN a.type_id = 'EMAIL' THEN 1 ELSE 0 END) as emails_count

FROM crm_lead l
LEFT JOIN crm_activity a ON l.id = a.owner_id AND a.owner_type_id = 'LEAD'
WHERE l.status_name IN ('Наработка', 'Клиент думает')
    AND l.date_create >= CURRENT_TIMESTAMP - INTERVAL '3' MONTH
GROUP BY l.id, l.title, l.assigned_by_name, l.status_name
HAVING date_diff('day', MAX(a.created_date), CURRENT_TIMESTAMP) > 7
ORDER BY days_since_last_contact DESC
```

---

### 5. ДОБАВИТЬ: ТРАФИК ИЗ 1С

**Таблица для синхронизации:** `traffic_data`

**Структура:**
```sql
CREATE TABLE IF NOT EXISTS traffic_data (
    id BIGINT PRIMARY KEY,
    date DATE,
    store_location VARCHAR(255),
    store_id VARCHAR(50),
    traffic_count INT,
    -- Количество вошедших клиентов
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

**Отчет:** `05_traffic_conversion.sql`

```sql
-- Конверсия из трафика в заказы
SELECT 
    t.date,
    t.store_location,
    t.traffic_count as total_traffic,
    
    -- Заказы из этой торговой точки за этот день
    COUNT(DISTINCT d.id) as orders_count,
    
    -- Конверсия
    ROUND(COUNT(DISTINCT d.id) * 100.0 / t.traffic_count, 2) as traffic_to_order_conversion,
    
    -- Выручка
    SUM(d.opportunity) as revenue

FROM traffic_data t
LEFT JOIN crm_deal d ON 
    d.store_location = t.store_location 
    AND DATE(d.date_create) = t.date
    AND d.stage_id = 'WON'
WHERE t.date >= CURRENT_TIMESTAMP - INTERVAL '1' MONTH
GROUP BY t.date, t.store_location, t.traffic_count
ORDER BY t.date DESC, traffic_to_order_conversion DESC
```

---

## 📋 СПИСОК НОВЫХ ОТЧЕТОВ ДЛЯ СОЗДАНИЯ

### Приоритет 1 (Критичные):
1. ✅ `01_client_acquisition_sources.sql` - УЖЕ ЕСТЬ (требует минимальных правок)
2. 🆕 `02_client_base_status.sql` - Состояние клиентской базы
3. 🆕 `03_overdue_tasks.sql` - Просроченные задачи
4. 🆕 `04_client_communications.sql` - Коммуникации с клиентами

### Приоритет 2 (Важные):
5. 🆕 `05_traffic_conversion.sql` - Конверсия из трафика (требует данных из 1С)
6. 🆕 `06_manager_performance.sql` - Комплексная оценка менеджеров
7. 🆕 `07_sales_funnel_analysis.sql` - Детальный анализ воронки

### Приоритет 3 (Дополнительные):
8. 🆕 `08_store_comparison.sql` - Сравнение торговых точек
9. 🆕 `09_time_trends.sql` - Временные тренды и прогнозы
10. 🆕 `10_client_lifetime_value.sql` - Анализ жизненного цикла клиента

---

## 🔧 ИЗМЕНЕНИЯ В СХЕМЕ БАЗЫ ДАННЫХ

### Таблица `crm_lead` - проверить наличие полей:

**Обязательные поля:**
- ✅ `status_name` - название статуса ("Наработка", "Оформленный заказ")
- ✅ `status_id` - ID статуса
- ✅ `source_name` - название источника
- ✅ `utm_source`, `utm_medium`, `utm_campaign` - UTM метки
- ✅ `assigned_by_name` - имя ответственного
- ✅ `assigned_by_department` - отдел ответственного
- ✅ `opportunity` - сумма сделки
- ✅ `date_create` - дата создания
- ✅ `date_closed` - дата закрытия

**Дополнительные (желательные):**
- ❓ `store_location` - торговая точка (салон)
- ❓ `last_communication_date` - дата последней коммуникации

### Новые таблицы:

1. **`traffic_data`** - данные о трафике из 1С
2. **`crm_tasks`** - задачи по клиентам (может уже быть как `crm_activity`)
3. **`tracking_source_expenses`** - расходы на рекламу (УЖЕ ЕСТЬ)

---

## 📊 ДАШБОРДЫ И ВИЗУАЛИЗАЦИЯ

### Главный дашборд "B2C Аналитика"

**KPI карточки (сверху):**
1. Общее количество наработок за месяц
2. Общая конверсия (наработка → заказ)
3. Общая выручка за месяц
4. Средний чек

**Блоки:**
1. **Источники привлечения** - таблица + круговая диаграмма
2. **Воронка продаж** - визуализация воронки
3. **Топ-5 менеджеров** - столбчатая диаграмма
4. **Динамика за 6 месяцев** - линейный график
5. **Просроченные задачи** - предупреждающая таблица

**Фильтры:**
- Период (дата от-до)
- Торговая точка
- Отдел
- Менеджер
- Источник

---

## ✅ ЧЕКЛИСТ ВНЕДРЕНИЯ

### Этап 1: Подготовка данных
- [ ] Проверить наличие всех полей в `crm_lead`
- [ ] Создать таблицу `traffic_data` для данных из 1С
- [ ] Настроить синхронизацию с 1С

### Этап 2: Создание отчетов
- [ ] Доработать `01_client_acquisition_sources.sql`
- [ ] Создать `02_client_base_status.sql`
- [ ] Создать `03_overdue_tasks.sql`
- [ ] Создать `04_client_communications.sql`
- [ ] Создать `05_traffic_conversion.sql`

### Этап 3: Визуализация
- [ ] Создать главный дашборд
- [ ] Настроить автообновление отчетов
- [ ] Настроить алерты

### Этап 4: Тестирование
- [ ] Проверить корректность данных
- [ ] Сверить с данными из 1С
- [ ] Получить обратную связь от пользователей

### Этап 5: Обучение
- [ ] Обучить менеджеров работе с дашбордами
- [ ] Создать инструкции
- [ ] Провести тестовый период

---

**Документ актуален на:** 22.11.2025  
**Основа:** Анализ встречи от 01.10.2025
