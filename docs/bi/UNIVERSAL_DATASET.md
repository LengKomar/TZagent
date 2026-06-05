# Универсальный датасет для дашбордов B2C

Ниже приведён единый SQL-запрос, который формирует насыщенный датасет для всех пяти дашбордов. Набор полей покрывает источники, менеджеров, клиентов, статусы, даты, товары, скидки и производные метрики, поэтому любые графики из `BI_DASHBOARDS_MANUAL.md` можно строить поверх одной таблицы (рекомендуем создать отдельный dataset в BI-конструкторе с этим запросом). По умолчанию Битрикс публикует CRM-таблицы без префиксов (`crm_deal`, `crm_contact` и т.д.). Если в вашем BI-коннекторе используется дополнительный префикс (например, `deal_crm_deal`), замените имена таблиц ниже или оберните их в шаблон `{{schema_prefix}}crm_deal`.

## SQL: all_dashboards_dataset
```sql
WITH base_deals AS (
    SELECT
        d.id AS deal_id,
        d.title AS deal_title,
        d.category_id,
        d.stage_id,
        d.stage_semantic_id,
        COALESCE(ds.name, d.stage_id) AS stage_name,
        ds.sort AS stage_sort,
        CASE 
            WHEN d.stage_id IN ('C11:NEW') THEN '0. Новый клиент'
            WHEN d.stage_id = 'C11:PREPARATION' THEN '0. Предварительный расчёт'
            WHEN d.stage_id = 'C11:PREPAYMENT_INVOIC' THEN '1. Наработка'
            WHEN d.stage_id IN ('C11:EXECUTING','C11:FINAL_INVOICE') THEN '2. Документы/Оплата'
            WHEN d.stage_id IN ('C11:UC_H01KOY','C11:UC_3G46YI','C11:UC_4WLFRK','C11:UC_QX40B6') THEN '2. Производство/Доставка'
            WHEN d.stage_id = 'C11:UC_FYDW83' THEN 'Отложено'
            WHEN d.stage_semantic_id = 'S' THEN '3. Завершено'
            WHEN d.stage_id = 'C11:LOSE' OR d.stage_semantic_id = 'F' THEN 'Отменено'
            ELSE '2. В работе'
        END AS stage_bucket,
        CASE 
            WHEN d.stage_id IN ('C11:NEW','C11:PREPARATION') THEN 0
            WHEN d.stage_id = 'C11:PREPAYMENT_INVOIC' THEN 1
            WHEN d.stage_id IN ('C11:EXECUTING','C11:FINAL_INVOICE') THEN 2
            WHEN d.stage_id IN ('C11:UC_H01KOY','C11:UC_3G46YI','C11:UC_4WLFRK','C11:UC_QX40B6') THEN 3
            WHEN d.stage_id = 'C11:UC_FYDW83' THEN 4
            WHEN d.stage_semantic_id = 'S' THEN 5
            WHEN d.stage_id = 'C11:LOSE' OR d.stage_semantic_id = 'F' THEN 6
            ELSE 3
        END AS stage_bucket_order,
        d.assigned_by_id AS manager_id,
        u.name AS manager_name,
        COALESCE(u.department_name, 'Отдел не указан') AS manager_department,
        u.work_position AS manager_position,
        d.contact_id,
        COALESCE(
            NULLIF(TRIM(CONCAT_WS(' ', c.last_name, c.name, c.second_name)), ''),
            'Без имени'
        ) AS contact_name,
        c.full_name AS contact_full_name,
        c.type_id AS contact_type,
        d.company_id,
        d.source_id,
        COALESCE(d.source_name, 'Не указано') AS source_name,
        d.begindate,
        DATE(d.begindate) AS begindate_date,
        format_datetime(d.begindate, 'yyyy-MM') AS begindate_month,
        date_trunc('week', d.begindate) AS begindate_week,
        date_trunc('quarter', d.begindate) AS begindate_quarter,
        d.closedate,
        d.modify_date,
        date_diff('day', d.begindate, COALESCE(d.closedate, current_timestamp)) AS days_in_pipe,
        date_diff('day', d.modify_date, current_timestamp) AS days_since_activity,
        d.opportunity,
        d.currency_id,
        d.probability,
        CASE WHEN d.stage_semantic_id = 'S' THEN 1 ELSE 0 END AS is_won,
        CASE WHEN d.stage_semantic_id = 'P' THEN 1 ELSE 0 END AS is_in_work,
        CASE WHEN d.stage_id = 'C11:PREPAYMENT_INVOIC' THEN 1 ELSE 0 END AS is_prework,
        CASE WHEN d.stage_id = 'C11:UC_FYDW83' THEN 1 ELSE 0 END AS is_postponed,
        CASE WHEN d.stage_id = 'C11:LOSE' THEN 1 ELSE 0 END AS is_lost,
        CASE WHEN d.stage_semantic_id = 'S' THEN d.opportunity ELSE 0 END AS revenue_fact,
        CASE WHEN d.stage_id = 'C11:PREPAYMENT_INVOIC' THEN d.opportunity ELSE 0 END AS revenue_prework,
        CASE WHEN d.stage_id = 'C11:UC_FYDW83' THEN d.opportunity ELSE 0 END AS revenue_postponed,
        CASE 
            WHEN d.stage_semantic_id = 'P'
                 AND d.stage_id NOT IN ('C11:PREPAYMENT_INVOIC','C11:UC_FYDW83')
            THEN d.opportunity 
            ELSE 0 
        END AS revenue_active_other,
    CASE WHEN d.begindate >= current_timestamp - INTERVAL '7' DAY THEN 1 ELSE 0 END AS is_new_7d,
    CASE WHEN d.modify_date < current_timestamp - INTERVAL '14' DAY THEN 1 ELSE 0 END AS is_cold_14d,
    COALESCE(uf.uf_crm_1761413272946, 'Причина не указана') AS loss_reason,
    COALESCE(uf.uf_crm_1761417882128, 'Причина (ОПТ) не указана') AS loss_reason_opt,
    uf.uf_crm_68fcd0fbb684f AS deal_type_segment,
    uf.uf_crm_1761409741658 AS next_contact_date,
    uf.uf_crm_1761409860038 AS order_number_1c,
    uf.uf_crm_1761409895636 AS current_state_text,
    uf.uf_crm_1761409937094 AS factory_status,
    uf.uf_crm_1761410486150 AS region,
    uf.uf_crm_1761410189102 AS prepayment_percent_text,
    uf.uf_crm_1761410777275 AS prepayment_amount,
    uf.uf_crm_1761410807981 AS postpayment_amount,
    uf.uf_crm_1761411772314 AS shipment_weight
    FROM crm_deal d
    LEFT JOIN "user" u ON d.assigned_by_id = u.id
    LEFT JOIN crm_contact c ON d.contact_id = c.id
    LEFT JOIN crm_deal_uf uf ON d.id = uf.deal_id
    LEFT JOIN crm_status ds 
        ON ds.entity_id = 'DEAL_STAGE_11'
       AND ds.status_id = d.stage_id
    WHERE d.category_id = '11'
),
product_rows AS (
    SELECT 
            pr.deal_id,
            pr.id AS product_row_id,
            pr.product_id,
            pr.product_name,
            pr.product_xml_id,
            pr.measure_name,
            pr.quantity,
            pr.price,
            COALESCE(pr.discount_sum, 0) AS discount_sum,
            pr.discount_rate,
            pr.price * pr.quantity AS product_gross_amount,
            pr.price * pr.quantity - COALESCE(pr.discount_sum, 0) AS product_net_amount
    FROM crm_deal_product_row pr
),
deal_discounts AS (
    SELECT 
        deal_id,
        SUM(pr.price * pr.quantity) AS deal_gross_amount,
        SUM(pr.price * pr.quantity - COALESCE(pr.discount_sum, 0)) AS deal_net_amount,
        SUM(COALESCE(pr.discount_sum, 0)) AS deal_discount_sum,
        AVG(NULLIF(pr.discount_rate, 0)) AS deal_avg_discount_rate
    FROM crm_deal_product_row pr
    GROUP BY deal_id
)
SELECT
    b.deal_id,
    b.deal_title,
    b.category_id,
    b.stage_id,
    b.stage_name,
    b.stage_sort,
    b.stage_semantic_id,
    b.stage_bucket,
    b.stage_bucket_order,
    b.manager_id,
    b.manager_name,
    b.manager_department,
    b.manager_position,
    b.contact_id,
    b.contact_name,
    b.contact_full_name,
    b.source_id,
    b.source_name,
    b.begindate,
    b.begindate_date,
    b.begindate_week,
    b.begindate_month,
    b.begindate_quarter,
    b.closedate,
    b.modify_date,
    b.days_in_pipe,
    b.days_since_activity,
    b.opportunity,
    b.currency_id,
    b.probability,
    b.is_won,
    b.is_in_work,
    b.is_prework,
    b.is_postponed,
    b.is_lost,
    b.revenue_fact,
    b.revenue_prework,
    b.revenue_postponed,
    b.revenue_active_other,
    b.is_new_7d,
    b.is_cold_14d,
    b.loss_reason,
    b.loss_reason_opt,
    b.deal_type_segment,
    b.next_contact_date,
    b.order_number_1c,
    b.current_state_text,
    b.factory_status,
    b.region,
    b.prepayment_percent_text,
    b.prepayment_amount,
    b.postpayment_amount,
    b.shipment_weight,
    COALESCE(dd.deal_gross_amount, b.opportunity) AS deal_gross_amount,
    COALESCE(dd.deal_net_amount, b.opportunity) AS deal_net_amount,
    COALESCE(dd.deal_discount_sum, 0) AS deal_discount_sum,
    COALESCE(dd.deal_avg_discount_rate, 0) AS deal_avg_discount_rate,
    pr.product_row_id,
    pr.product_id,
    COALESCE(pr.product_name, 'Товар не указан') AS product_name,
    pr.product_xml_id,
    pr.measure_name,
    pr.quantity AS product_quantity,
    pr.price AS product_price,
    pr.product_gross_amount,
    pr.product_net_amount,
    pr.discount_sum AS product_discount_sum,
    pr.discount_rate AS product_discount_rate,
    COALESCE(pr.quantity, 0) > 0 AS has_product,
    ROW_NUMBER() OVER (PARTITION BY b.deal_id ORDER BY pr.product_row_id) AS product_row_rank
FROM base_deals b
LEFT JOIN product_rows pr ON pr.deal_id = b.deal_id
LEFT JOIN deal_discounts dd ON dd.deal_id = b.deal_id;
```

### Подтверждённые стадии категории 11
Через `crm.status.list (ENTITY_ID='DEAL_STAGE_11')` получили фактический состав воронки. Эти статусы уже пришиты к полю `stage_name`, а кастомные бакеты рассчитываются по тому же списку.

| Stage ID            | Название из CRM             | Наш бакет |
|---------------------|-----------------------------|-----------|
| `C11:NEW`           | Новый клиент                | 0. Новый клиент |
| `C11:PREPARATION`   | Предварительный расчёт      | 0. Предварительный расчёт |
| `C11:PREPAYMENT_INVOIC` | Наработки               | 1. Наработка |
| `C11:EXECUTING`     | Создание заказа             | 2. Документы/Оплата |
| `C11:FINAL_INVOICE` | Оплата получена             | 2. Документы/Оплата |
| `C11:UC_H01KOY`     | Принят в производство       | 2. Производство/Доставка |
| `C11:UC_3G46YI`     | В производстве              | 2. Производство/Доставка |
| `C11:UC_4WLFRK`     | Готов к отгрузке            | 2. Производство/Доставка |
| `C11:UC_QX40B6`     | Статус доставки             | 2. Производство/Доставка |
| `C11:UC_FYDW83`     | Отложено                    | Отложено |
| `C11:WON`           | Завершен                    | 3. Завершено |
| `C11:LOSE`          | Отмена                      | Отменено |

> Если добавляются новые стадии, достаточно обновить список в CASE-выражении или перенести mapping в отдельную справочную таблицу.

### Как найти правильные имена таблиц, если снова появится `NO_TABLE`
1. Выполните проверочный запрос `SHOW TABLES LIKE '%crm_deal%';` — он покажет фактическое имя таблицы (`crm_deal`, `deal_crm_deal`, `orimex.crm_deal` и т.д.).
2. Повторите для `crm_contact`, `crm_deal_product_row`, `crm_deal_uf`, `crm_status` и замените имена в SQL или оберните в алиасы/CTE.
3. Если BI-коннектор снова вернёт Issue 1002, сохраните Request ID (например, `20251203_131711_81263_yd3gs`) и проверьте журналы портала: чаще всего ошибка связана с опечаткой в имени объекта или отсутствием прав.

### Ключевые поля
- **Дата измерения**: `begindate`, `begindate_month`, `begindate_week`, `begindate_quarter`.
- **Статусы**: `stage_id`, `stage_name`, `stage_sort`, `stage_bucket`, `stage_bucket_order`, флаги `is_prework`, `is_postponed`, `is_in_work`, `is_won`, `is_lost`.
- **Менеджеры и отделы**: `manager_id`, `manager_name`, `manager_department`, `manager_position`.
- **Источники**: `source_id`, `source_name`.
- **Клиенты**: `contact_id`, `contact_name`, `contact_full_name`.
- **Финансы**: `opportunity`, `deal_gross_amount`, `deal_net_amount`, `deal_discount_sum`, `deal_avg_discount_rate`, `revenue_*` поля, `prepayment_amount`, `postpayment_amount`, `prepayment_percent_text`.
- **Товары**: `product_name`, `product_quantity`, `product_price`, `product_gross_amount`, `product_net_amount`, `product_discount_sum`, `product_row_rank`.
- **Активность**: `days_in_pipe`, `days_since_activity`, `is_new_7d`, `is_cold_14d`, `loss_reason`, `loss_reason_opt`, `next_contact_date`.
- **Производство и логистика**: `current_state_text`, `factory_status`, `region`, `shipment_weight`.
- **Сегментация**: `deal_type_segment`, `order_number_1c` (внутренний ID/номер).

## Настройка графиков на основе датасета
Используя одну таблицу `all_dashboards_dataset`, создаём все виджеты из руководства. Ниже кратко перечислены поля и агрегаты для каждого.

### Глобальные фильтры (общие для всех дашбордов)
1. **Период** — поле `begindate` (тип «Диапазон дат»). 
2. **Менеджер** — `manager_name` (множественный выбор). 
3. **Источник** — `source_name`. 
4. **Отдел/Салон** — `manager_department`. 
5. **Этап сделки** — `stage_id` или `stage_bucket` в зависимости от уровня.

### Дашборд 1 «Источники привлечения»
- **1.1 Таблица «Эффективность каналов»**: группировка по `source_name`, поле даты `begindate`, метрики `COUNT(DISTINCT deal_id)`, `SUM(is_won)`, `SUM(revenue_fact)`, `SUM(revenue_fact) / COUNT`.
- **1.2 Линейный график «Динамика выручки»**: ось X `begindate_month`, серии по `source_name`, значения `SUM(revenue_fact)`.
- **1.3 Воронка**: используем `stage_bucket` (предварительно отфильтровав `stage_bucket IN ('1. Наработка','2. В работе','3. Завершено')`) и `COUNT(DISTINCT deal_id)`.
- **1.4 Таблица «Эффективность менеджеров»**: группировка `manager_name` + `source_name`, даты `MIN(begindate)`, метрики `COUNT(DISTINCT deal_id)`, `SUM(is_won)`, `AVG`, `SUM(revenue_fact)`.

### Дашборд 2 «Конверсия воронки»
- **2.1 KPI**: агрегаты по всему датасету — `COUNT(DISTINCT deal_id)`, `SUM(is_prework)`, `SUM(is_won)`, `SUM(is_lost)`, `ROUND(SUM(is_won)*100.0/NULLIF(COUNT(...),0),2)`.
- **2.2 Таблица «Конверсия менеджеров»**: группировка `manager_name`, вывод `manager_department`, подсчёты флагов (`SUM(is_prework)` и т.п.), `SUM(revenue_fact)`.
- **2.3 Линейный график «Динамика конверсии»**: X = `begindate_month`, значение `SUM(is_won) / NULLIF(COUNT(...),0)` как линия, вторичная ось `SUM(revenue_fact)` как столбцы. Группировать можно по менеджеру или источнику.
- **2.4 Pie «Причины отказов»**: фильтр `is_lost = 1`, группировка `loss_reason`, метрика `COUNT(DISTINCT deal_id)`.

### Дашборд 3 «Средний чек и товары»
- **3.1 KPI «Статистика чека»**: фильтр `is_won=1`, метрики `COUNT(DISTINCT deal_id)`, `AVG(opportunity)`, `APPROX_PERCENTILE(opportunity,0.5)`, `MIN/MAX(opportunity)`.
- **3.2 Горизонтальные столбцы «Чек менеджеров»**: группировка `manager_name`, фильтр `is_won=1`, метрики `AVG(opportunity)`, `SUM(revenue_fact)`, `COUNT(DISTINCT deal_id)`; цветовая шкала по среднему чеку.
- **3.3 Комбинированный график «Динамика чека»**: X = `begindate_month`, метрики `AVG(opportunity)` (линия) и `SUM(revenue_fact)` (столбцы), дополнительная линия `COUNT(DISTINCT deal_id)`.
- **3.4 Таблица «Продажи по салонам»**: группировка `manager_department`, метрики `COUNT(DISTINCT manager_id)`, `COUNT(DISTINCT deal_id)`, `SUM(revenue_fact)`, `AVG(opportunity)`, `SUM(revenue_fact)/COUNT(DISTINCT manager_id)`, `% от общей` = `SUM(revenue_fact) / SUM(SUM(revenue_fact)) OVER ()`.

### Дашборд 4 «Продажи детально»
- **4.1 Таблица «Продажи по менеджерам»**: группировка `manager_name`, аддитивные поля `manager_department`, `source_name`, метрики `COUNT(DISTINCT deal_id)`, `COUNT(DISTINCT contact_id)`, `SUM(revenue_fact)`, `AVG(opportunity)`.
- **4.2 Таблица «Продажи по салонам»**: группировка `manager_department` + `source_name`, аналогичные метрики.
- **4.3 Таблица «Менеджер–Товары»**: использовать продуктовые строки (`product_name`, `product_quantity`, `product_net_amount`). Группировка `manager_name`, `manager_department`, `source_name`, `product_name`. Метрики: `COUNT(DISTINCT deal_id)`, `SUM(product_quantity)`, `SUM(product_net_amount)`, `AVG(product_price)`.
- **4.4 Таблица «Менеджер–Клиенты–Скидки»**: группировка `manager_name`, `manager_department`, `source_name`, `contact_name`. Метрики: `COUNT(DISTINCT deal_id)`, `SUM(deal_discount_sum)` (или `SUM(product_discount_sum)`), `AVG(deal_avg_discount_rate)`, `SUM(revenue_fact)`.
- **4.5 Таблица «Менеджер–Клиенты–Суммы»**: группировка как выше, добавьте `MIN(begindate)` и `MAX(begindate)` для первой/последней сделки, категории клиентов рассчитываются на уровне виджета через `CASE` по `COUNT(DISTINCT deal_id)`.

### Дашборд 5 «Клиентская база»
- **5.1 KPI**: 
  - «Всего активных» = `SUM(is_in_work)`
  - «В наработке» = `SUM(is_prework)`
  - «Отложено» = `SUM(is_postponed)`
  - «Другие этапы» = `SUM(is_in_work) - SUM(is_prework) - SUM(is_postponed)`
  - Потенциалы: `SUM(revenue_prework)`, `SUM(revenue_postponed)`, `SUM(revenue_active_other)`, `SUM(revenue_prework + revenue_postponed + revenue_active_other)`.
- **5.2 Таблица «Наработки менеджеров»**: группировка `manager_name`, метрики флагов и сумм `revenue_*`, `AVG(days_in_pipe)`, `SUM(CASE WHEN is_new_7d=1 THEN 1 END)`.
- **5.3 Таблица «Отложенные клиенты»**: фильтр `is_postponed = 1`, группировка `manager_name`, метрики `COUNT(DISTINCT deal_id)`, `SUM(revenue_postponed)`, `AVG(days_since_activity)`, `SUM(CASE WHEN days_since_activity <= 14 THEN 1 END)` и т.д.
- **5.4 Таблица «Холодные сделки»**: фильтр `is_in_work = 1 AND is_cold_14d = 1`, вывод полей `deal_id`, `deal_title`, `manager_name`, `contact_name`, `stage_name`, `opportunity`, `days_since_activity`, и формула приоритета на уровне виджета по условиям суммы/дней.
- **5.5 Облачный график «Динамика базы»**: X = `begindate_month`, серии `SUM(is_in_work)`, `SUM(is_prework)`, `SUM(is_postponed)`, `SUM(is_won)`, `SUM(is_lost)` для stacked area; дополнительная линия `COUNT(DISTINCT deal_id)`.

## Рекомендации по использованию
- Создайте dataset `all_dashboards_dataset` с этим SQL и включите автообновление (например, каждые 30 минут).
- Для производительности добавьте фильтр по периоду (например, последние 18 месяцев) прямо в BI-конструкторе.
- Если потребуется раздельная детализация по товарам и сделкам, можно создавать два дата-сета из одного запроса: 
  - **Deal-level** — добавьте фильтр `product_row_rank = 1` (чтобы убрать дубли). 
  - **Product-level** — используйте полную выборку, где каждая строка = позиция товара.
- Все ранее описанные запросы из `BI_DASHBOARDS_MANUAL.md` сводятся к агрегациям над этим датасетом, поэтому дальнейшие правки делаются централизованно (добавили поле в запрос → оно автоматически доступно во всех виджетах).
