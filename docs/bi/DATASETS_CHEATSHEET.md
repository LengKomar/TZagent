# Шпаргалка: Датасеты для BI дашбордов Bitrix24

## 📊 Основные датасеты CRM

### 1. crm_deal (Сделки) 🎯
**Назначение**: Основная таблица для B2C аналитики

**Ключевые поля**:
- `id` - ID сделки
- `title` - Название сделки
- `category_id` - Категория (`'11'` = B2C)
- `stage_id` - Статус (например, `'C11:WON'`)
- `stage_semantic_id` - Семантический статус (`'S'` = Success, `'P'` = Process, `'F'` = Fail)
- `opportunity` - Сумма сделки
- `begindate` - Дата начала (TEMPORAL для графиков)
- `closedate` - Дата закрытия
- `assigned_by_id` - ID ответственного менеджера
- `contact_id` - ID контакта
- `source_id` - ID источника привлечения
- `modify_date` - Дата последнего изменения

**Когда использовать**:
- ✅ Все отчеты по продажам
- ✅ Анализ конверсии
- ✅ Выручка и средний чек
- ✅ Динамика по времени

**Пример**:
```sql
SELECT * FROM crm_deal WHERE category_id = '11' LIMIT 5
```

---

### 2. crm_source (Источники привлечения) 📢
**Назначение**: Справочник источников (реклама, сайт, соцсети)

**Ключевые поля**:
- `status_id` - ID источника (используется в JOIN)
- `name` - Название источника (для отображения)
- `entity_id` - Тип сущности (`'SOURCE'`)

**Когда использовать**:
- ✅ Анализ эффективности каналов
- ✅ ROI по источникам
- ✅ Сравнение источников

**Пример JOIN**:
```sql
SELECT d.title, s.name as "Источник"
FROM crm_deal d
LEFT JOIN crm_source s ON d.source_id = s.status_id
WHERE d.category_id = '11'
```

---

### 3. user (Пользователи/Менеджеры) 👥
**Назначение**: Информация о сотрудниках

**Ключевые поля**:
- `id` - ID пользователя
- `name` - Имя
- `last_name` - Фамилия
- `work_department` - Отдел
- `active` - Активен ли (`Y`/`N`)
- `email` - Email

**Когда использовать**:
- ✅ Рейтинг менеджеров
- ✅ Анализ по отделам
- ✅ Производительность сотрудников

**Пример JOIN**:
```sql
SELECT 
    CONCAT(u.last_name, ' ', u.name) as "Менеджер",
    COUNT(*) as "Сделок"
FROM crm_deal d
LEFT JOIN user u ON d.assigned_by_id = u.id
WHERE d.category_id = '11'
GROUP BY u.last_name, u.name
```

---

### 4. crm_contact (Контакты/Клиенты) 🙋
**Назначение**: Информация о клиентах

**Ключевые поля**:
- `id` - ID контакта
- `full_name` - ФИО клиента
- `phone` - Телефон
- `email` - Email
- `date_create` - Дата создания
- `date_modify` - Дата изменения

**Когда использовать**:
- ✅ LTV анализ (Lifetime Value)
- ✅ Повторные покупки
- ✅ Сегментация клиентов

**Пример JOIN**:
```sql
SELECT 
    c.full_name as "Клиент",
    COUNT(d.id) as "Сделок",
    SUM(d.opportunity) as "LTV"
FROM crm_deal d
LEFT JOIN crm_contact c ON d.contact_id = c.id
WHERE d.category_id = '11' AND d.stage_semantic_id = 'S'
GROUP BY c.id, c.full_name
HAVING COUNT(d.id) >= 2
ORDER BY "LTV" DESC
```

---

### 5. crm_status (Статусы) 🏷️
**Назначение**: Справочник всех статусов

**Ключевые поля**:
- `status_id` - ID статуса (например, `'C11:WON'`)
- `name` - Название статуса
- `entity_id` - К чему относится (например, `'DEAL_STAGE_11'`)
- `sort` - Порядок сортировки

**Когда использовать**:
- ✅ Получение названий статусов
- ✅ Анализ воронки по всем этапам
- ✅ Детализация причин отказов

**Пример JOIN**:
```sql
SELECT 
    ds.name as "Статус",
    COUNT(*) as "Количество"
FROM crm_deal d
LEFT JOIN crm_status ds 
    ON ds.entity_id = 'DEAL_STAGE_11' 
    AND ds.status_id = d.stage_id
WHERE d.category_id = '11'
GROUP BY ds.name
```

---

### 6. crm_deal_product_row (Товары в сделках) 📦
**Назначение**: Товарные позиции в сделках

**Ключевые поля**:
- `id` - ID строки товара
- `owner_id` - ID сделки (для JOIN)
- `product_name` - Название товара
- `quantity` - Количество
- `price` - Цена за единицу
- `discount_rate` - Процент скидки
- `discount_sum` - Сумма скидки

**Когда использовать**:
- ✅ Анализ товарной корзины
- ✅ Топ товаров
- ✅ Анализ скидок
- ✅ Средний чек по товарам

**Пример JOIN**:
```sql
SELECT 
    pr.product_name as "Товар",
    COUNT(DISTINCT pr.owner_id) as "Сделок",
    SUM(pr.quantity) as "Продано",
    ROUND(SUM(pr.price * pr.quantity), 2) as "Выручка"
FROM crm_deal_product_row pr
INNER JOIN crm_deal d ON pr.owner_id = d.id
WHERE d.category_id = '11' AND d.stage_semantic_id = 'S'
GROUP BY pr.product_name
ORDER BY "Выручка" DESC
LIMIT 20
```

---

## 🔗 Типовые JOIN'ы

### Схема связей датасетов:
```
crm_deal (основная)
    ├─ LEFT JOIN crm_source (источники)
    │     ON d.source_id = s.status_id
    │
    ├─ LEFT JOIN user (менеджеры)
    │     ON d.assigned_by_id = u.id
    │
    ├─ LEFT JOIN crm_contact (клиенты)
    │     ON d.contact_id = c.id
    │
    ├─ LEFT JOIN crm_status (статусы)
    │     ON ds.entity_id = 'DEAL_STAGE_11' 
    │     AND ds.status_id = d.stage_id
    │
    └─ INNER JOIN crm_deal_product_row (товары)
          ON pr.owner_id = d.id
```

---

## 📊 Матрица использования датасетов

| Дашборд/Виджет | crm_deal | crm_source | user | crm_contact | crm_status | product_row |
|----------------|----------|------------|------|-------------|------------|-------------|
| **Дашборд 1: Источники** | | | | | | |
| 1.1 Эффективность каналов | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ |
| 1.2 Динамика выручки | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ |
| 1.3 Воронка конверсии | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ |
| 1.4 Эффективность менеджеров | ✅ | ✅ | ✅ | ❌ | ❌ | ❌ |
| **Дашборд 2: Конверсия** | | | | | | |
| 2.1 Ключевые показатели | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ |
| 2.2 Конверсия менеджеров | ✅ | ❌ | ✅ | ❌ | ❌ | ❌ |
| 2.3 Динамика конверсии | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ |
| 2.4 Причины отказов | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ |
| **Дашборд 3: Средний чек** | | | | | | |
| 3.1 Статистика чека | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ |
| 3.2 Чек менеджеров | ✅ | ❌ | ✅ | ❌ | ❌ | ❌ |
| 3.3 Динамика чека | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ |
| 3.4 Топ товары | ✅ | ❌ | ❌ | ❌ | ❌ | ✅ |
| **Дашборд 4: Продажи** | | | | | | |
| 4.1 Рейтинг менеджеров | ✅ | ❌ | ✅ | ❌ | ❌ | ✅ |
| 4.2 Товары со скидками | ✅ | ❌ | ❌ | ❌ | ❌ | ✅ |
| 4.3 Топ клиентов (LTV) | ✅ | ❌ | ❌ | ✅ | ❌ | ❌ |
| 4.4 Динамика продаж | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ |
| **Дашборд 5: Клиентская база** | | | | | | |
| 5.1 Состояние базы | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ |
| 5.2 Наработки менеджеров | ✅ | ❌ | ✅ | ❌ | ❌ | ❌ |
| 5.3 Отложенные клиенты | ✅ | ❌ | ✅ | ❌ | ❌ | ❌ |
| 5.4 Холодные сделки | ✅ | ❌ | ✅ | ✅ | ✅ | ❌ |
| 5.5 Динамика базы | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ |

---

## 🎯 Правила выбора датасетов

### 1. Минимизируйте JOIN'ы
```sql
-- ❌ Плохо: много JOIN'ов
SELECT ... FROM crm_deal d
LEFT JOIN user u ON d.assigned_by_id = u.id
LEFT JOIN crm_source s ON d.source_id = s.status_id
LEFT JOIN crm_contact c ON d.contact_id = c.id
LEFT JOIN crm_status st ON st.status_id = d.stage_id
-- Медленно!

-- ✅ Хорошо: только нужные JOIN'ы
SELECT ... FROM crm_deal d
LEFT JOIN crm_source s ON d.source_id = s.status_id
-- Быстро!
```

### 2. Используйте INNER JOIN для обязательных связей
```sql
-- Для товаров используем INNER JOIN (только сделки с товарами)
SELECT ... FROM crm_deal_product_row pr
INNER JOIN crm_deal d ON pr.owner_id = d.id
WHERE d.category_id = '11'
```

### 3. LEFT JOIN для опциональных данных
```sql
-- Источник может отсутствовать - используем LEFT JOIN
SELECT ... FROM crm_deal d
LEFT JOIN crm_source s ON d.source_id = s.status_id
-- Сделки без источника тоже попадут в результат
```

---

## 🔍 Проверка доступности датасетов

### Шаг 1: Откройте BI Connector
```
Настройки → Интеграции → BI Connector
```

### Шаг 2: Проверьте синхронизацию
- ✅ Статус: "Синхронизировано"
- ✅ Последнее обновление: недавнее

### Шаг 3: Список доступных таблиц
Должны быть доступны:
- ✅ `crm_deal`
- ✅ `crm_source`
- ✅ `user`
- ✅ `crm_contact`
- ✅ `crm_status`
- ✅ `crm_deal_product_row`

### Шаг 4: Тестовый запрос
```sql
-- Проверка доступности и данных
SELECT 
    'crm_deal' as "Таблица", 
    COUNT(*) as "Записей" 
FROM crm_deal 
WHERE category_id = '11'

UNION ALL

SELECT 
    'crm_source' as "Таблица", 
    COUNT(*) as "Записей" 
FROM crm_source

UNION ALL

SELECT 
    'user' as "Таблица", 
    COUNT(*) as "Записей" 
FROM user
WHERE active = 'Y'
```

Ожидаемый результат:
```
Таблица        | Записей
---------------|--------
crm_deal       | 1523
crm_source     | 12
user           | 45
```

---

## 💡 Полезные паттерны SQL

### Паттерн 1: Обработка NULL значений
```sql
COALESCE(s.name, 'Не указано')  -- Замена NULL на текст
COALESCE(d.opportunity, 0)      -- Замена NULL на число
```

### Паттерн 2: Вычисляемые колонки
```sql
CONCAT(u.last_name, ' ', u.name) as "ФИО"
CASE 
    WHEN d.stage_semantic_id = 'S' THEN 'Завершено'
    WHEN d.stage_semantic_id = 'P' THEN 'В работе'
    ELSE 'Другое'
END as "Статус"
```

### Паттерн 3: Условные метрики
```sql
SUM(CASE WHEN d.stage_semantic_id = 'S' THEN 1 ELSE 0 END) as "Завершено"
SUM(CASE WHEN d.stage_semantic_id = 'S' THEN d.opportunity ELSE 0 END) as "Выручка"
```

### Паттерн 4: Временные ряды
```sql
format_datetime(d.begindate, 'yyyy-MM') as "Месяц"
DATE_DIFF('day', d.begindate, current_timestamp) as "Возраст_дней"
```

---

**Версия**: 1.0  
**Дата**: 23.11.2025  
**Статус**: ✅ Готово к использованию
