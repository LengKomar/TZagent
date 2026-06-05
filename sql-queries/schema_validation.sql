/*
 * СКРИПТ ПРОВЕРКИ СХЕМЫ БАЗЫ ДАННЫХ
 * Портал: Оримекс
 * Дата: 22 ноября 2025
 * Назначение: Проверить наличие всех необходимых полей для работы отчетов
 */

-- =====================================================
-- 1. ПРОВЕРКА ПОЛЕЙ В ТАБЛИЦЕ crm_lead
-- =====================================================

-- Получить первую запись для проверки структуры
SELECT *
FROM crm_lead
LIMIT 1;

-- Проверить наличие ключевых полей
SELECT 
    COUNT(*) as total_leads,
    COUNT(DISTINCT id) as unique_ids,
    COUNT(DISTINCT status_name) as unique_statuses,
    COUNT(DISTINCT source_name) as unique_sources,
    COUNT(DISTINCT assigned_by_id) as unique_managers
FROM crm_lead
WHERE date_create >= current_timestamp - INTERVAL '1' MONTH;

-- Получить все возможные статусы
SELECT DISTINCT 
    status_id,
    status_name,
    status_semantic_id,
    status_semantic,
    COUNT(*) as count
FROM crm_lead
WHERE date_create >= current_timestamp - INTERVAL '3' MONTH
GROUP BY status_id, status_name, status_semantic_id, status_semantic
ORDER BY count DESC;

-- =====================================================
-- 2. ПРОВЕРКА ПОЛЬЗОВАТЕЛЬСКИХ ПОЛЕЙ crm_lead_uf
-- =====================================================

-- Получить первую запись для просмотра всех UF полей
SELECT *
FROM crm_lead_uf
LIMIT 1;

-- Искать поля связанные с салоном/местоположением
-- Примечание: замените этот запрос после просмотра полей выше
/*
SELECT 
    lead_id,
    uf_crm_salon,           -- если есть
    uf_crm_location,        -- если есть
    uf_crm_store,           -- если есть
    uf_crm_shop             -- если есть
FROM crm_lead_uf
LIMIT 10;
*/

-- Искать поля связанные с откладыванием
/*
SELECT 
    lead_id,
    uf_crm_postponed,       -- если есть
    uf_crm_postpone_date,   -- если есть
    uf_crm_postpone_reason  -- если есть
FROM crm_lead_uf
WHERE uf_crm_postponed IS NOT NULL
LIMIT 10;
*/

-- =====================================================
-- 3. ПРОВЕРКА ТАБЛИЦЫ crm_lead_product_row
-- =====================================================

-- Проверить структуру и связь с лидами
SELECT *
FROM crm_lead_product_row
LIMIT 1;

-- Проверить наличие поля lead_id (не owner_id!)
SELECT 
    COUNT(DISTINCT lead_id) as unique_leads_with_products,
    COUNT(*) as total_product_rows,
    SUM(quantity) as total_quantity,
    SUM(discount_sum) as total_discounts
FROM crm_lead_product_row
WHERE lead_date_create >= current_timestamp - INTERVAL '1' MONTH;

-- Статистика по товарам в лидах
SELECT 
    l.id as lead_id,
    l.status_name,
    COUNT(pr.id) as products_count,
    SUM(pr.quantity) as total_quantity,
    SUM(pr.price * pr.quantity) as revenue_before_discount,
    SUM(pr.discount_sum) as total_discount,
    AVG(pr.discount_rate) as avg_discount_rate
FROM crm_lead l
LEFT JOIN crm_lead_product_row pr ON l.id = pr.lead_id
WHERE l.date_create >= current_timestamp - INTERVAL '1' MONTH
    AND l.status_name IN ('Наработка', 'Оформленный заказ')
GROUP BY l.id, l.status_name
LIMIT 20;

-- =====================================================
-- 4. ПРОВЕРКА ИСТОРИИ СТАТУСОВ
-- =====================================================

-- Проверить наличие статуса "Отложено" или похожих
SELECT DISTINCT 
    status_id,
    status_name,
    COUNT(*) as transitions_count
FROM crm_lead_status_history
WHERE date_create >= current_timestamp - INTERVAL '3' MONTH
    AND (
        status_name LIKE '%тлож%'
        OR status_name LIKE '%Postpone%'
        OR status_name LIKE '%Hold%'
        OR status_name LIKE '%Wait%'
    )
GROUP BY status_id, status_name
ORDER BY transitions_count DESC;

-- История изменений статусов для примера лида
SELECT 
    lead_id,
    status_name,
    date_create,
    assigned_by_name
FROM crm_lead_status_history
WHERE lead_id IN (
    SELECT id 
    FROM crm_lead 
    WHERE status_name = 'Наработка'
    LIMIT 5
)
ORDER BY lead_id, date_create DESC;

-- =====================================================
-- 5. ПРОВЕРКА АКТИВНОСТЕЙ (для определения "холодных" лидов)
-- =====================================================

-- Последняя активность по лидам
SELECT 
    l.id,
    l.title,
    l.status_name,
    l.date_create,
    l.date_modify,
    MAX(a.date_create) as last_activity_date,
    COUNT(a.id) as activities_count,
    DATE_DIFF('day', MAX(a.date_create), CURRENT_TIMESTAMP) as days_since_activity
FROM crm_lead l
LEFT JOIN crm_activity a ON l.id = a.owner_id AND a.owner_type_id = '1'
WHERE l.status_name IN ('Наработка', 'Оформленный заказ')
    AND l.date_create >= current_timestamp - INTERVAL '1' MONTH
GROUP BY l.id, l.title, l.status_name, l.date_create, l.date_modify
ORDER BY days_since_activity DESC
LIMIT 20;

-- =====================================================
-- 6. ПРОВЕРКА TRACKING_SOURCE_EXPENSES
-- =====================================================

-- Проверить наличие данных по расходам на рекламу
SELECT 
    source_id,
    utm_source,
    utm_campaign,
    DATE_TRUNC('month', date) as month,
    SUM(expenses) as total_expenses,
    SUM(clicks) as total_clicks,
    AVG(cpc) as avg_cpc
FROM tracking_source_expenses
WHERE date >= current_timestamp - INTERVAL '3' MONTH
GROUP BY source_id, utm_source, utm_campaign, DATE_TRUNC('month', date)
ORDER BY total_expenses DESC
LIMIT 20;

-- =====================================================
-- 7. СОЗДАНИЕ ВСПОМОГАТЕЛЬНОГО VIEW (ОПЦИОНАЛЬНО)
-- =====================================================

-- Этот VIEW можно создать для упрощения отчетов
-- Раскомментируйте после проверки всех полей выше

/*
CREATE OR REPLACE VIEW v_lead_enriched AS
SELECT 
    l.*,
    
    -- Товары
    pr.product_count,
    pr.product_types_count,
    pr.total_product_amount,
    
    -- Скидки
    disc.total_discount,
    disc.avg_discount_rate,
    disc.max_discount_rate,
    disc.revenue_before_discount,
    
    -- Пользовательские поля (замените на реальные имена полей)
    uf.uf_crm_salon as store_location,
    uf.uf_crm_postpone_reason as postpone_reason,
    
    -- Вычисляемые поля
    CASE 
        WHEN l.status_name LIKE '%отлож%' 
        OR l.status_name LIKE '%Postpone%'
        THEN true 
        ELSE false 
    END as is_postponed,
    
    CASE 
        WHEN DATE_DIFF('day', l.date_modify, CURRENT_TIMESTAMP) <= 7 THEN 'Горячий'
        WHEN DATE_DIFF('day', l.date_modify, CURRENT_TIMESTAMP) <= 30 THEN 'Теплый'
        WHEN DATE_DIFF('day', l.date_modify, CURRENT_TIMESTAMP) <= 60 THEN 'Холодный'
        ELSE 'Замороженный'
    END as lead_temperature

FROM crm_lead l

-- JOIN с товарами
LEFT JOIN (
    SELECT 
        lead_id,
        COUNT(*) as product_count,
        COUNT(DISTINCT product_id) as product_types_count,
        SUM(price * quantity) as total_product_amount
    FROM crm_lead_product_row
    GROUP BY lead_id
) pr ON l.id = pr.lead_id

-- JOIN со скидками
LEFT JOIN (
    SELECT 
        lead_id,
        SUM(discount_sum) as total_discount,
        AVG(discount_rate) as avg_discount_rate,
        MAX(discount_rate) as max_discount_rate,
        SUM(price * quantity) as revenue_before_discount
    FROM crm_lead_product_row
    WHERE discount_sum > 0
    GROUP BY lead_id
) disc ON l.id = disc.lead_id

-- JOIN с пользовательскими полями
LEFT JOIN crm_lead_uf uf ON l.id = uf.lead_id;
*/

-- =====================================================
-- 8. ТЕСТОВЫЙ ЗАПРОС С VIEW
-- =====================================================

-- После создания VIEW можно использовать:
/*
SELECT 
    store_location,
    COUNT(*) as leads_count,
    SUM(product_count) as total_products,
    ROUND(AVG(opportunity), 2) as avg_check,
    SUM(CASE WHEN is_postponed THEN 1 ELSE 0 END) as postponed_count
FROM v_lead_enriched
WHERE status_name = 'Наработка'
    AND date_create >= current_timestamp - INTERVAL '1' MONTH
GROUP BY store_location
ORDER BY leads_count DESC;
*/

-- =====================================================
-- ИНСТРУКЦИИ ПО ИСПОЛЬЗОВАНИЮ
-- =====================================================

/*
 * 1. Запустите запросы 1-6 последовательно
 * 2. Проверьте результаты и определите:
 *    - Какие UF поля существуют в crm_lead_uf
 *    - Есть ли статус "Отложено" в системе
 *    - Правильно ли используется lead_id в product_row
 * 
 * 3. На основе результатов:
 *    - Обновите CREATE VIEW (раздел 7)
 *    - Исправьте отчеты согласно документу SCHEMA_ISSUES.md
 * 
 * 4. После создания VIEW можно переписать все отчеты,
 *    заменив "FROM crm_lead l" на "FROM v_lead_enriched l"
 */
