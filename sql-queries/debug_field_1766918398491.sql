-- =====================================================
-- Диагностический запрос для проверки поля "Удален в 1С"
-- =====================================================
-- Цель: Выяснить, почему запись с ID 6112 проходит через фильтр
-- ВАЖНО: Поле uf_crm_20_1766918398491 имеет тип "Да/Нет" (boolean)
--        Значения: 'Y' (Да), 'N' (Нет), NULL
-- =====================================================

-- Вариант 1: Проверка конкретной записи
SELECT
    id,
    title,
    uf_crm_20_1766918398491 AS field_original,
    LENGTH(uf_crm_20_1766918398491) AS field_length,
    TRIM(uf_crm_20_1766918398491) AS field_trimmed,
    CASE 
        WHEN uf_crm_20_1766918398491 IS NULL THEN 'NULL'
        WHEN uf_crm_20_1766918398491 = '' THEN 'EMPTY_STRING'
        WHEN uf_crm_20_1766918398491 = 'Y' THEN 'YES (DELETED)'
        WHEN uf_crm_20_1766918398491 = 'N' THEN 'NO (NOT DELETED)'
        WHEN uf_crm_20_1766918398491 = 'Да' THEN 'TEXT_DA'
        ELSE 'OTHER: [' || uf_crm_20_1766918398491 || ']'
    END AS field_analysis,
    uf_crm_20_1764939773534 AS traffic_value,
    TRY_CAST(TRIM(uf_crm_20_1764939773534) AS DOUBLE) AS traffic_numeric,
    -- Проверка фильтра
    CASE 
        WHEN uf_crm_20_1766918398491 IS NULL THEN 'PASS (NULL)'
        WHEN uf_crm_20_1766918398491 != 'Y' THEN 'PASS (!= Y)'
        ELSE 'BLOCKED (= Y)'
    END AS filter_result
FROM crm_dynamic_items_1032
WHERE id = 6112;

-- Вариант 2: Проверка всех значений поля "Удален в 1С"
SELECT
    uf_crm_20_1766918398491 AS field_value,
    LENGTH(uf_crm_20_1766918398491) AS value_length,
    COUNT(*) AS records_count,
    SUM(TRY_CAST(TRIM(uf_crm_20_1764939773534) AS DOUBLE)) AS total_traffic
FROM crm_dynamic_items_1032
WHERE uf_crm_20_1764939794 IS NOT NULL
  AND TRIM(uf_crm_20_1764939794) != ''
GROUP BY uf_crm_20_1766918398491
ORDER BY records_count DESC;

-- Вариант 3: Проверка типа данных поля
SELECT
    TYPEOF(uf_crm_20_1766918398491) AS field_type,
    uf_crm_20_1766918398491 AS field_value,
    COUNT(*) AS count
FROM crm_dynamic_items_1032
WHERE uf_crm_20_1764939794 IS NOT NULL
GROUP BY TYPEOF(uf_crm_20_1766918398491), uf_crm_20_1766918398491
ORDER BY count DESC
LIMIT 20;
