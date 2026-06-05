/*
 * СКРИПТ ДЛЯ ПРОВЕРКИ СТРУКТУРЫ ТАБЛИЦ BITRIX24
 * Портал: Оримекс
 * Дата: 22 ноября 2025
 * 
 * ИНСТРУКЦИЯ:
 * 1. Скопируйте каждый запрос в BI-коннектор Bitrix24
 * 2. Выполните запрос
 * 3. Сохраните результат в формате CSV или скопируйте в текст
 * 4. Результаты всех запросов поместите в один файл
 */

-- =====================================================
-- ЗАПРОС 1: СТРУКТУРА ТАБЛИЦЫ crm_lead
-- =====================================================
-- Назначение: Получить все поля таблицы с реальными данными
-- Сохранить как: 01_crm_lead_structure.csv

SELECT *
FROM crm_lead
WHERE date_create >= CURRENT_DATE - INTERVAL '7' DAY
LIMIT 1;

-- =====================================================
-- ЗАПРОС 2: СТАТУСЫ ЛИДОВ
-- =====================================================
-- Назначение: Узнать все возможные статусы в системе
-- Сохранить как: 02_lead_statuses.csv

SELECT DISTINCT 
    status_id,
    status_name,
    status_semantic_id,
    status_semantic,
    COUNT(*) as leads_count
FROM crm_lead
WHERE date_create >= CURRENT_DATE - INTERVAL '30' DAY
GROUP BY status_id, status_name, status_semantic_id, status_semantic
ORDER BY leads_count DESC;

-- =====================================================
-- ЗАПРОС 3: СТРУКТУРА ТАБЛИЦЫ crm_lead_uf (ПОЛЬЗОВАТЕЛЬСКИЕ ПОЛЯ)
-- =====================================================
-- Назначение: Найти все UF поля для определения salon/postponed
-- Сохранить как: 03_crm_lead_uf_structure.csv

SELECT *
FROM crm_lead_uf
WHERE lead_id IN (
    SELECT id 
    FROM crm_lead 
    WHERE date_create >= CURRENT_DATE - INTERVAL '7' DAY
    LIMIT 1
)
LIMIT 1;

-- =====================================================
-- ЗАПРОС 4: СТРУКТУРА ТАБЛИЦЫ crm_lead_product_row
-- =====================================================
-- Назначение: Проверить правильность связи и наличие полей
-- Сохранить как: 04_crm_lead_product_row_structure.csv

SELECT *
FROM crm_lead_product_row
WHERE lead_date_create >= CURRENT_DATE - INTERVAL '7' DAY
LIMIT 1;

-- =====================================================
-- ЗАПРОС 5: ПРОВЕРКА СВЯЗИ crm_lead + crm_lead_product_row
-- =====================================================
-- Назначение: Убедиться что JOIN работает через lead_id
-- Сохранить как: 05_lead_products_join_test.csv

SELECT 
    l.id as lead_id,
    l.status_name,
    l.opportunity,
    COUNT(pr.id) as products_count,
    SUM(pr.quantity) as total_quantity,
    SUM(pr.price * pr.quantity) as total_amount,
    SUM(pr.discount_sum) as total_discount
FROM crm_lead l
LEFT JOIN crm_lead_product_row pr ON l.id = pr.lead_id
WHERE l.date_create >= CURRENT_DATE - INTERVAL '7' DAY
GROUP BY l.id, l.status_name, l.opportunity
LIMIT 5;

-- =====================================================
-- ЗАПРОС 6: ИСТОРИЯ СТАТУСОВ (поиск "Отложено")
-- =====================================================
-- Назначение: Найти есть ли статус "Отложено" в системе
-- Сохранить как: 06_status_history_postponed.csv

SELECT DISTINCT 
    status_id,
    status_name,
    COUNT(*) as transitions_count
FROM crm_lead_status_history
WHERE date_create >= CURRENT_DATE - INTERVAL '30' DAY
GROUP BY status_id, status_name
ORDER BY status_name;

-- =====================================================
-- ЗАПРОС 7: ДЕПАРТАМЕНТЫ МЕНЕДЖЕРОВ (для определения салона)
-- =====================================================
-- Назначение: Проверить можно ли использовать department как salon
-- Сохранить как: 07_departments_as_salons.csv

SELECT DISTINCT 
    assigned_by_department,
    COUNT(*) as leads_count
FROM crm_lead
WHERE date_create >= CURRENT_DATE - INTERVAL '30' DAY
    AND assigned_by_department IS NOT NULL
GROUP BY assigned_by_department
ORDER BY leads_count DESC;

-- =====================================================
-- ЗАПРОС 8: ПРИМЕР ПОЛНОЙ ЗАПИСИ ЛИДА
-- =====================================================
-- Назначение: Получить реальный пример с максимумом данных
-- Сохранить как: 08_full_lead_example.csv

SELECT 
    l.*,
    uf.* 
FROM crm_lead l
LEFT JOIN crm_lead_uf uf ON l.id = uf.lead_id
WHERE l.status_name IN ('Наработка', 'Оформленный заказ', 'Отказ')
    AND l.date_create >= CURRENT_DATE - INTERVAL '7' DAY
LIMIT 1;

-- =====================================================
-- ЗАПРОС 9: TRACKING_SOURCE_EXPENSES
-- =====================================================
-- Назначение: Проверить данные по расходам на рекламу
-- Сохранить как: 09_tracking_expenses.csv

SELECT *
FROM tracking_source_expenses
WHERE date >= CURRENT_DATE - INTERVAL '7' DAY
LIMIT 5;

-- =====================================================
-- ЗАПРОС 10: АКТИВНОСТИ (для определения холодных лидов)
-- =====================================================
-- Назначение: Проверить связь лидов с активностями
-- Сохранить как: 10_activities_check.csv

SELECT 
    owner_id as lead_id,
    owner_type_id,
    type_id,
    type_name,
    date_create,
    completed
FROM crm_activity
WHERE owner_type_id = '1'  -- LEAD
    AND date_create >= CURRENT_DATE - INTERVAL '7' DAY
LIMIT 5;

-- =====================================================
-- ИНСТРУКЦИИ ПО СОХРАНЕНИЮ РЕЗУЛЬТАТОВ
-- =====================================================

/*
ВАРИАНТ 1: Сохранить в один файл

1. Выполните все 10 запросов по очереди
2. Скопируйте результаты каждого запроса
3. Создайте файл "bitrix_schema_data.txt" со структурой:

=== ЗАПРОС 1: crm_lead ===
[вставьте результаты]

=== ЗАПРОС 2: статусы ===
[вставьте результаты]

...и так далее для всех 10 запросов


ВАРИАНТ 2: Создать 10 отдельных CSV файлов

Если BI-коннектор позволяет экспортировать в CSV:
1. Выполните запрос
2. Экспорт -> CSV
3. Сохраните с именем из комментария "Сохранить как"
4. Упакуйте все 10 файлов в ZIP
5. Приложите к сообщению


ВАРИАНТ 3: Скриншоты структуры

Если текстовый формат неудобен:
1. Выполните запросы 1, 3, 4, 8 (самые важные)
2. Сделайте скриншоты результатов
3. Приложите скриншоты


КРИТИЧЕСКИ ВАЖНЫЕ ЗАПРОСЫ (минимум):

Если времени мало, выполните хотя бы эти 4:
- Запрос 1: структура crm_lead
- Запрос 3: структура crm_lead_uf  
- Запрос 4: структура crm_lead_product_row
- Запрос 7: департаменты как салоны


ЧТО НУЖНО УВИДЕТЬ:

1. В crm_lead:
   - Есть ли поля связанные с салоном/местоположением?
   - Какие точно статусы используются?
   
2. В crm_lead_uf:
   - Названия всех UF полей (uf_crm_*)
   - Особенно ищем: salon, shop, store, location, postpone
   
3. В crm_lead_product_row:
   - Подтвердить что связь через lead_id (не owner_id)
   - Наличие полей discount_sum, discount_rate, quantity
   
4. В департаментах:
   - Названия всех департаментов
   - Можно ли их использовать как названия салонов?

*/
