-- =====================================================
-- Диагностика значений поля "Удален в 1С"
-- =====================================================
-- Цель: Найти все уникальные значения поля uf_crm_20_1766918398491
--       и понять, какие именно значения означают "Удален = ДА"
-- =====================================================

-- ЗАПРОС 1: Все уникальные значения поля с примерами ID
SELECT 
    uf_crm_20_1766918398491 AS field_value,
    TYPEOF(uf_crm_20_1766918398491) AS data_type,
    CASE 
        WHEN uf_crm_20_1766918398491 IS NULL THEN 'NULL'
        WHEN uf_crm_20_1766918398491 = '' THEN 'EMPTY_STRING'
        WHEN uf_crm_20_1766918398491 = 'Y' THEN 'Y (Yes)'
        WHEN uf_crm_20_1766918398491 = 'N' THEN 'N (No)'
        WHEN uf_crm_20_1766918398491 = '1' THEN '1 (True)'
        WHEN uf_crm_20_1766918398491 = '0' THEN '0 (False)'
        WHEN uf_crm_20_1766918398491 = 'Да' THEN 'Да (Russian Yes)'
        WHEN uf_crm_20_1766918398491 = 'Нет' THEN 'Нет (Russian No)'
        ELSE 'OTHER: ' || uf_crm_20_1766918398491
    END AS value_description,
    COUNT(*) AS record_count,
    SUM(TRY_CAST(TRIM(uf_crm_20_1764939773534) AS DOUBLE)) AS total_traffic,
    -- Примеры ID записей с таким значением
    ARRAY_AGG(id ORDER BY id LIMIT 5) AS sample_ids
FROM crm_dynamic_items_1032
WHERE uf_crm_20_1764939794 IS NOT NULL
  AND TRIM(uf_crm_20_1764939794) != ''
GROUP BY uf_crm_20_1766918398491
ORDER BY record_count DESC;

-- ЗАПРОС 2: Проверка конкретной записи ID 6112
SELECT 
    id,
    title,
    uf_crm_20_1764939794 AS manager_field,
    uf_crm_20_1766918398491 AS deleted_field_raw,
    TYPEOF(uf_crm_20_1766918398491) AS deleted_field_type,
    LENGTH(uf_crm_20_1766918398491) AS deleted_field_length,
    uf_crm_20_1764939773534 AS traffic_field_raw,
    TRY_CAST(TRIM(uf_crm_20_1764939773534) AS DOUBLE) AS traffic_numeric,
    created_time,
    begindate,
    -- Тест фильтра
    CASE 
        WHEN uf_crm_20_1766918398491 IS NULL THEN 'ВКЛЮЧИТЬ (NULL)'
        WHEN uf_crm_20_1766918398491 = 'Y' THEN 'ИСКЛЮЧИТЬ (= Y)'
        WHEN uf_crm_20_1766918398491 = 'N' THEN 'ВКЛЮЧИТЬ (= N)'
        WHEN uf_crm_20_1766918398491 = '1' THEN 'ИСКЛЮЧИТЬ (= 1)'
        WHEN uf_crm_20_1766918398491 = '0' THEN 'ВКЛЮЧИТЬ (= 0)'
        ELSE 'ПРОВЕРИТЬ: [' || uf_crm_20_1766918398491 || ']'
    END AS filter_decision
FROM crm_dynamic_items_1032
WHERE id = 6112;

-- ЗАПРОС 3: Записи где поле может означать "Удален = ДА"
-- Проверим разные возможные значения
SELECT 
    id,
    title,
    uf_crm_20_1766918398491 AS deleted_field,
    uf_crm_20_1764939773534 AS traffic_value,
    TRY_CAST(TRIM(uf_crm_20_1764939773534) AS DOUBLE) AS traffic_numeric
FROM crm_dynamic_items_1032
WHERE uf_crm_20_1764939794 IS NOT NULL
  AND TRIM(uf_crm_20_1764939794) != ''
  AND (
      uf_crm_20_1766918398491 = 'Y' 
      OR uf_crm_20_1766918398491 = '1'
      OR uf_crm_20_1766918398491 = 'Да'
      OR uf_crm_20_1766918398491 = 'TRUE'
      OR uf_crm_20_1766918398491 = 'true'
  )
ORDER BY id
LIMIT 20;

-- ЗАПРОС 4: Сравнение трафика ДО и ПОСЛЕ применения фильтров
WITH 
all_traffic AS (
    SELECT 
        'БЕЗ ФИЛЬТРА' AS filter_type,
        COUNT(*) AS records,
        SUM(TRY_CAST(TRIM(uf_crm_20_1764939773534) AS DOUBLE)) AS total_traffic
    FROM crm_dynamic_items_1032
    WHERE uf_crm_20_1764939794 IS NOT NULL
      AND TRIM(uf_crm_20_1764939794) != ''
),
filtered_Y AS (
    SELECT 
        'ФИЛЬТР: != Y' AS filter_type,
        COUNT(*) AS records,
        SUM(TRY_CAST(TRIM(uf_crm_20_1764939773534) AS DOUBLE)) AS total_traffic
    FROM crm_dynamic_items_1032
    WHERE uf_crm_20_1764939794 IS NOT NULL
      AND TRIM(uf_crm_20_1764939794) != ''
      AND (uf_crm_20_1766918398491 IS NULL OR uf_crm_20_1766918398491 != 'Y')
),
filtered_1 AS (
    SELECT 
        'ФИЛЬТР: != 1' AS filter_type,
        COUNT(*) AS records,
        SUM(TRY_CAST(TRIM(uf_crm_20_1764939773534) AS DOUBLE)) AS total_traffic
    FROM crm_dynamic_items_1032
    WHERE uf_crm_20_1764939794 IS NOT NULL
      AND TRIM(uf_crm_20_1764939794) != ''
      AND (uf_crm_20_1766918398491 IS NULL OR uf_crm_20_1766918398491 != '1')
),
filtered_N AS (
    SELECT 
        'ФИЛЬТР: = N' AS filter_type,
        COUNT(*) AS records,
        SUM(TRY_CAST(TRIM(uf_crm_20_1764939773534) AS DOUBLE)) AS total_traffic
    FROM crm_dynamic_items_1032
    WHERE uf_crm_20_1764939794 IS NOT NULL
      AND TRIM(uf_crm_20_1764939794) != ''
      AND uf_crm_20_1766918398491 = 'N'
)
SELECT * FROM all_traffic
UNION ALL SELECT * FROM filtered_Y
UNION ALL SELECT * FROM filtered_1
UNION ALL SELECT * FROM filtered_N
ORDER BY filter_type;
