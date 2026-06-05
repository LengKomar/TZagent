# Структура базы данных Битрикс24 портала Оримекс

## ПОЛЬЗОВАТЕЛИ И ОРГАНИЗАЦИОННАЯ СТРУКТУРА

### user - Пользователи системы
- `id` (BIGINT) - Уникальный идентификатор пользователя
- `active` (VARCHAR) - Активность пользователя (Y/N)
- `name` (VARCHAR) - Имя пользователя
- `department` (VARCHAR) - Название департамента
- `department_ids` (VARCHAR) - ID департаментов (может быть несколько)
- `department_id` (VARCHAR) - Основной ID департамента
- `department_name` (VARCHAR) - Название департамента
- `department_id_name` (VARCHAR) - ID и название департамента
- `dep1` (VARCHAR) - Департамент 1-го уровня
- `dep2` (VARCHAR) - Департамент 2-го уровня  
- `dep3` (VARCHAR) - Департамент 3-го уровня
- `dep1_id` (VARCHAR) - ID департамента 1-го уровня
- `dep2_id` (VARCHAR) - ID департамента 2-го уровня
- `dep3_id` (VARCHAR) - ID департамента 3-го уровня
- `dep1_n` (VARCHAR) - Название департамента 1-го уровня
- `dep2_n` (VARCHAR) - Название департамента 2-го уровня
- `dep3_n` (VARCHAR) - Название департамента 3-го уровня

### org_structure - Организационная структура
- `id` (BIGINT) - ID узла структуры
- `active` (VARCHAR) - Активность (Y/N)
- `name` (VARCHAR) - Название подразделения
- `id_name` (VARCHAR) - ID и название
- `type` (VARCHAR) - Тип узла
- `parent_id` (BIGINT) - ID родительского узла
- `id_parent_name` (VARCHAR) - ID и название родителя
- `head_id` (ARRAY) - ID руководителя

### org_structure_relation - Связи в оргструктуре
- `id` (BIGINT) - ID связи
- `parent_id` (BIGINT) - ID родителя
- `child_id` (BIGINT) - ID потомка
- `depth` (BIGINT) - Глубина вложенности
- `parent_node_name` (VARCHAR) - Название родительского узла
- `parent_node` (VARCHAR) - Родительский узел
- `child_node_name` (VARCHAR) - Название дочернего узла
- `child_node` (VARCHAR) - Дочерний узел

## ТРЕКИНГ И АНАЛИТИКА

### tracking_source_expenses - Расходы на источники трафика
- `source_id` (BIGINT) - ID источника
- `expenses` (DOUBLE) - Сумма расходов
- `currency` (VARCHAR) - Валюта
- `date` (DATE) - Дата расхода
- `campaign_name` (VARCHAR) - Название кампании
- `campaign_id` (VARCHAR) - ID кампании
- `group_name` (VARCHAR) - Название группы объявлений
- `group_id` (VARCHAR) - ID группы
- `ad_name` (VARCHAR) - Название объявления
- `ad_id` (VARCHAR) - ID объявления
- `clicks` (BIGINT) - Количество кликов
- `impressions` (BIGINT) - Количество показов
- `actions` (BIGINT) - Количество действий
- `cpm` (DOUBLE) - Стоимость за тысячу показов
- `cpc` (DOUBLE) - Стоимость за клик
- `utm_medium` (VARCHAR) - UTM метка канала
- `utm_source` (VARCHAR) - UTM метка источника
- `utm_campaign` (VARCHAR) - UTM метка кампании
- `utm_content` (VARCHAR) - UTM метка содержания

### tracking_source - Источники трафика
- `id` (BIGINT) - ID источника
- `name` (VARCHAR) - Название источника
- `utm_source_list` (ARRAY) - Список UTM источников

## ТЕЛЕФОНИЯ

### telephony_call - Звонки
- `call_id` (VARCHAR) - ID звонка
- `portal_user_id` (BIGINT) - ID пользователя портала
- `portal_user` (VARCHAR) - Пользователь портала
- `portal_user_department` (VARCHAR) - Департамент пользователя
- `portal_number` (VARCHAR) - Номер портала
- `phone_number` (VARCHAR) - Номер телефона
- `call_type` (VARCHAR) - Тип звонка (входящий/исходящий)
- `call_duration` (DOUBLE) - Длительность звонка в секундах
- `call_start_time` (TIMESTAMP) - Время начала звонка
- `call_status_code` (VARCHAR) - Код статуса звонка
- `call_status_code_id` (VARCHAR) - ID кода статуса
- `call_status_code_name` (VARCHAR) - Название статуса
- `call_status_reason` (VARCHAR) - Причина статуса
- `record_file_id` (VARCHAR) - ID файла записи
- `call_vote` (INTEGER) - Оценка звонка
- `cost` (DOUBLE) - Стоимость звонка
- `cost_currency` (VARCHAR) - Валюта стоимости
- `crm_entity_type` (VARCHAR) - Тип CRM сущности
- `crm_entity_id` (BIGINT) - ID CRM сущности
- `crm_activity_id` (BIGINT) - ID активности CRM
- `rest_app_id` (VARCHAR) - ID REST приложения
- `rest_app_name` (VARCHAR) - Название REST приложения
- `transcript_pending` (VARCHAR) - Ожидание транскрипции
- `transcript_id` (VARCHAR) - ID транскрипции
- `redial_attempt` (INTEGER) - Попытка дозвона
- `comment` (VARCHAR) - Комментарий

## ЗАДАЧИ И ПРОЕКТЫ

### task - Задачи
- `id` (BIGINT) - ID задачи
- `parent_id` (BIGINT) - ID родительской задачи
- `title` (VARCHAR) - Название задачи
- `description` (VARCHAR) - Описание
- `mark` (VARCHAR) - Оценка
- `priority` (VARCHAR) - Приоритет
- `status` (VARCHAR) - Статус
- `group_id` (BIGINT) - ID группы/проекта
- `group_name` (VARCHAR) - Название группы
- `group_info` (VARCHAR) - Информация о группе
- `multitask` (VARCHAR) - Множественная задача
- `stage_id` (BIGINT) - ID стадии
- `stage_name` (VARCHAR) - Название стадии
- `stage` (VARCHAR) - Стадия
- `created_by_id` (BIGINT) - ID создателя
- `created_by_name` (VARCHAR) - Имя создателя
- `created_by` (VARCHAR) - Создатель
- `created_date` (TIMESTAMP) - Дата создания
- `responsible_id` (BIGINT) - ID ответственного
- `responsible_name` (VARCHAR) - Имя ответственного
- `responsible` (VARCHAR) - Ответственный
- `accomplices_ids` (VARCHAR) - ID соисполнителей
- `accomplices_names` (VARCHAR) - Имена соисполнителей
- `accomplices` (VARCHAR) - Соисполнители
- `auditors_ids` (VARCHAR) - ID наблюдателей
- `auditors_names` (VARCHAR) - Имена наблюдателей
- `auditors` (VARCHAR) - Наблюдатели
- `changed_by_id` (BIGINT) - ID изменившего
- `changed_by_name` (VARCHAR) - Имя изменившего
- `changed_by` (VARCHAR) - Изменивший
- `changed_date` (TIMESTAMP) - Дата изменения
- `status_changed_by_id` (BIGINT) - ID изменившего статус
- `status_changed_by_name` (VARCHAR) - Имя изменившего статус
- `status_changed_by` (VARCHAR) - Изменивший статус
- `status_changed_date` (TIMESTAMP) - Дата изменения статуса
- `closed_by_id` (BIGINT) - ID закрывшего
- `closed_by_name` (VARCHAR) - Имя закрывшего
- `closed_by` (VARCHAR) - Закрывший
- `closed_date` (TIMESTAMP) - Дата закрытия
- `activity_date` (TIMESTAMP) - Дата активности
- `date_start` (TIMESTAMP) - Дата начала
- `deadline` (TIMESTAMP) - Крайний срок
- `start_date_plan` (TIMESTAMP) - Плановая дата начала
- `end_date_plan` (TIMESTAMP) - Плановая дата окончания
- `allow_change_deadline` (VARCHAR) - Разрешить изменение дедлайна
- `allow_time_tracking` (VARCHAR) - Разрешить учет времени
- `task_control` (VARCHAR) - Контроль задачи
- `add_in_report` (VARCHAR) - Добавить в отчет
- `time_estimate` (BIGINT) - Планируемое время (сек)
- `match_work_time` (VARCHAR) - Учитывать рабочее время
- `duration_plan` (BIGINT) - Планируемая длительность
- `duration_type` (VARCHAR) - Тип длительности
- `crm_task` (VARCHAR) - CRM задача
- `tags` (VARCHAR) - Теги
- `depends_on` (VARCHAR) - Зависит от
- `flow_id` (BIGINT) - ID потока
- `time_spent_in_logs` (BIGINT) - Затраченное время (сек)
- `comments_count` (BIGINT) - Количество комментариев

### task_stages - Стадии задач
- `id` (BIGINT) - ID стадии
- `title` (VARCHAR) - Название стадии
- `sort` (BIGINT) - Порядок сортировки
- `color` (VARCHAR) - Цвет стадии
- `group_id` (BIGINT) - ID группы
- `group_name` (VARCHAR) - Название группы
- `group_info` (VARCHAR) - Информация о группе

### task_elapsed_time - Учет времени по задачам
- `id` (BIGINT) - ID записи
- `task_id` (BIGINT) - ID задачи
- `user_id` (BIGINT) - ID пользователя
- `user_name` (VARCHAR) - Имя пользователя
- `user` (VARCHAR) - Пользователь
- `date_start` (TIMESTAMP) - Дата начала
- `comment_text` (VARCHAR) - Комментарий
- `elapsed_time` (BIGINT) - Затраченное время (сек)

### task_efficiency - Эффективность задач
- `id` (BIGINT) - ID записи
- `task_id` (BIGINT) - ID задачи
- `datetime` (TIMESTAMP) - Дата и время
- `datetime_repair` (TIMESTAMP) - Дата восстановления
- `is_violation` (VARCHAR) - Есть нарушение

### task_uf - Пользовательские поля задач
- `task_id` (BIGINT) - ID задачи
- `task_created_date` (TIMESTAMP) - Дата создания задачи
- `uf_crm_task` (VARCHAR) - CRM задача
- `uf_auto_*` (VARCHAR) - Автоматические пользовательские поля
- `uf_mail_message` (BIGINT) - ID почтового сообщения

### socialnetwork_group - Группы/Проекты
- `id` (BIGINT) - ID группы
- `site_id` (VARCHAR) - ID сайта
- `name` (VARCHAR) - Название группы
- `description` (VARCHAR) - Описание
- `date_create` (TIMESTAMP) - Дата создания
- `date_modify` (TIMESTAMP) - Дата изменения
- `opened` (VARCHAR) - Открытая группа
- `subject` (VARCHAR) - Тема
- `owner_id` (BIGINT) - ID владельца
- `owner_name` (VARCHAR) - Имя владельца
- `owner` (VARCHAR) - Владелец
- `keywords` (VARCHAR) - Ключевые слова
- `moderators_ids` (VARCHAR) - ID модераторов
- `members_ids` (VARCHAR) - ID участников
- `type` (VARCHAR) - Тип группы
- `number_of_members` (INTEGER) - Количество участников
- `date_activity` (TIMESTAMP) - Дата активности
- `closed` (VARCHAR) - Закрытая группа
- `project` (VARCHAR) - Проект
- `project_date_start` (TIMESTAMP) - Дата начала проекта
- `project_date_finish` (TIMESTAMP) - Дата окончания проекта
- `scrum_master_id` (BIGINT) - ID скрам-мастера
- `scrum_master_name` (VARCHAR) - Имя скрам-мастера
- `scrum_master` (VARCHAR) - Скрам-мастер
- `scrum_sprint_duration` (BIGINT) - Длительность спринта
- `scrum_task_responsible` (VARCHAR) - Ответственный за скрам-задачи

### flow - Потоки задач
- `id` (BIGINT) - ID потока
- `name` (VARCHAR) - Название потока
- `flow` (VARCHAR) - Поток
- `creator_id` (BIGINT) - ID создателя
- `creator_name` (VARCHAR) - Имя создателя
- `creator` (VARCHAR) - Создатель
- `owner_id` (BIGINT) - ID владельца
- `owner_name` (VARCHAR) - Имя владельца
- `owner` (VARCHAR) - Владелец
- `planned_completion_time` (BIGINT) - Плановое время выполнения
- `distribution_type` (VARCHAR) - Тип распределения
- `has_template` (VARCHAR) - Есть шаблон
- `active` (VARCHAR) - Активный
- `group_id` (BIGINT) - ID группы
- `group_name` (VARCHAR) - Название группы
- `group_info` (VARCHAR) - Информация о группе
- `tasks_ids` (VARCHAR) - ID задач
- `expired_tasks_ids` (VARCHAR) - ID просроченных задач

## CRM - ЛИДЫ

### crm_lead - Лиды
- `id` (BIGINT) - ID лида
- `date_modify` (TIMESTAMP) - Дата изменения
- `date_create` (TIMESTAMP) - Дата создания
- `created_by_id` (BIGINT) - ID создателя
- `created_by` (VARCHAR) - Создатель
- `modify_by_id` (BIGINT) - ID изменившего
- `modified_by_name` (VARCHAR) - Имя изменившего
- `modified_by` (VARCHAR) - Изменивший
- `assigned_by_id` (BIGINT) - ID ответственного
- `assigned_by_name` (VARCHAR) - Имя ответственного
- `assigned_by` (VARCHAR) - Ответственный
- `assigned_by_department` (VARCHAR) - Департамент ответственного
- `opened` (VARCHAR) - Открытый
- `company_id` (BIGINT) - ID компании
- `company_name` (VARCHAR) - Название компании
- `company` (VARCHAR) - Компания
- `contact_id` (BIGINT) - ID контакта
- `contact_name` (VARCHAR) - Имя контакта
- `contact` (VARCHAR) - Контакт
- `status_id` (VARCHAR) - ID статуса
- `status_name` (VARCHAR) - Название статуса
- `status` (VARCHAR) - Статус
- `status_description` (VARCHAR) - Описание статуса
- `status_semantic_id` (VARCHAR) - ID семантики статуса
- `status_semantic` (VARCHAR) - Семантика статуса
- `crm_product_id` (VARCHAR) - ID CRM товара
- `crm_product_name` (VARCHAR) - Название CRM товара
- `crm_product` (VARCHAR) - CRM товар
- `crm_product_count` (VARCHAR) - Количество товара
- `opportunity` (DOUBLE) - Сумма сделки
- `currency_id` (VARCHAR) - ID валюты
- `source_id` (VARCHAR) - ID источника
- `source_name` (VARCHAR) - Название источника
- `source` (VARCHAR) - Источник
- `source_description` (VARCHAR) - Описание источника
- `title` (VARCHAR) - Заголовок
- `full_name` (VARCHAR) - Полное имя
- `name` (VARCHAR) - Имя
- `last_name` (VARCHAR) - Фамилия
- `second_name` (VARCHAR) - Отчество
- `company_title` (VARCHAR) - Название компании
- `post` (VARCHAR) - Должность
- `address_1` (VARCHAR) - Адрес 1
- `address_2` (VARCHAR) - Адрес 2
- `address_city` (VARCHAR) - Город
- `address_postal_code` (VARCHAR) - Почтовый индекс
- `address_region` (VARCHAR) - Регион
- `address_province` (VARCHAR) - Область
- `address_country` (VARCHAR) - Страна
- `address_country_code` (VARCHAR) - Код страны
- `comments` (VARCHAR) - Комментарии
- `originator_id` (VARCHAR) - ID источника
- `origin_id` (VARCHAR) - ID происхождения
- `date_closed` (TIMESTAMP) - Дата закрытия
- `birthdate` (TIMESTAMP) - Дата рождения
- `honorific` (VARCHAR) - Обращение
- `is_return_customer` (VARCHAR) - Возвращающийся клиент
- `utm_source` (VARCHAR) - UTM источник
- `utm_medium` (VARCHAR) - UTM канал
- `utm_campaign` (VARCHAR) - UTM кампания
- `utm_content` (VARCHAR) - UTM содержание
- `utm_term` (VARCHAR) - UTM термин
- `phone` (VARCHAR) - Телефон
- `web` (VARCHAR) - Веб-сайт
- `email` (VARCHAR) - Email
- `im` (VARCHAR) - Мессенджер
- `contact_ids` (ARRAY) - ID контактов

### crm_lead_uf - Пользовательские поля лидов
- `lead_id` (BIGINT) - ID лида
- `date_modify` (TIMESTAMP) - Дата изменения
- `date_create` (TIMESTAMP) - Дата создания
- `date_closed` (TIMESTAMP) - Дата закрытия
- `uf_crm_*` (VARCHAR) - Пользовательские поля (множество полей с UTM, трекингом и др.)

### crm_lead_status_history - История статусов лидов
- `id` (BIGINT) - ID записи
- `type_id` (INTEGER) - ID типа
- `lead_id` (BIGINT) - ID лида
- `date_create` (TIMESTAMP) - Дата создания
- `assigned_by_id` (BIGINT) - ID ответственного
- `assigned_by_name` (VARCHAR) - Имя ответственного
- `assigned_by` (VARCHAR) - Ответственный
- `assigned_by_department` (VARCHAR) - Департамент ответственного
- `status_semantic_id` (VARCHAR) - ID семантики статуса
- `status_semantic` (VARCHAR) - Семантика статуса
- `status_id` (VARCHAR) - ID статуса
- `status_name` (VARCHAR) - Название статуса
- `status` (VARCHAR) - Статус

### crm_lead_product_row - Товары в лидах
- `id` (BIGINT) - ID строки
- `lead_id` (BIGINT) - ID лида
- `lead_date_modify` (TIMESTAMP) - Дата изменения лида
- `lead_date_create` (TIMESTAMP) - Дата создания лида
- `lead_date_closed` (TIMESTAMP) - Дата закрытия лида
- `product` (VARCHAR) - Товар
- `product_id` (BIGINT) - ID товара
- `product_name` (VARCHAR) - Название товара
- `price` (DECIMAL) - Цена
- `price_exclusive` (DECIMAL) - Цена без НДС
- `price_netto` (DECIMAL) - Цена нетто
- `price_brutto` (DECIMAL) - Цена брутто
- `quantity` (DECIMAL) - Количество
- `discount_type` (VARCHAR) - Тип скидки
- `discount_type_id` (INTEGER) - ID типа скидки
- `discount_type_name` (VARCHAR) - Название типа скидки
- `discount_rate` (DOUBLE) - Размер скидки
- `discount_sum` (DECIMAL) - Сумма скидки
- `tax_rate` (DOUBLE) - Налоговая ставка
- `tax_included` (VARCHAR) - НДС включен
- `customized` (VARCHAR) - Кастомизированный
- `measure` (VARCHAR) - Единица измерения
- `measure_code` (INTEGER) - Код единицы измерения
- `measure_name` (VARCHAR) - Название единицы измерения
- `sort` (INTEGER) - Сортировка

## CRM - СДЕЛКИ

### crm_deal - Сделки
- `id` (BIGINT) - ID сделки
- `date_create` (TIMESTAMP) - Дата создания
- `date_modify` (TIMESTAMP) - Дата изменения
- `created_by_id` (BIGINT) - ID создателя
- `created_by_name` (VARCHAR) - Имя создателя
- `created_by` (VARCHAR) - Создатель
- `modify_by_id` (BIGINT) - ID изменившего
- `modified_by_name` (VARCHAR) - Имя изменившего
- `modified_by` (VARCHAR) - Изменивший
- `assigned_by_id` (BIGINT) - ID ответственного
- `assigned_by_name` (VARCHAR) - Имя ответственного
- `assigned_by` (VARCHAR) - Ответственный
- `assigned_by_department` (VARCHAR) - Департамент ответственного
- `opened` (VARCHAR) - Открытая
- `lead_id` (BIGINT) - ID лида
- `company_id` (BIGINT) - ID компании
- `company_name` (VARCHAR) - Название компании
- `company` (VARCHAR) - Компания
- `contact_id` (BIGINT) - ID контакта
- `contact_name` (VARCHAR) - Имя контакта
- `contact` (VARCHAR) - Контакт
- `title` (VARCHAR) - Название сделки
- `crm_product_id` (VARCHAR) - ID CRM товара
- `crm_product` (VARCHAR) - CRM товар
- `crm_product_count` (VARCHAR) - Количество товара
- `category_id` (VARCHAR) - ID категории
- `category_name` (VARCHAR) - Название категории
- `category` (VARCHAR) - Категория
- `stage_id` (VARCHAR) - ID стадии
- `stage_name` (VARCHAR) - Название стадии
- `stage` (VARCHAR) - Стадия
- `stage_semantic_id` (VARCHAR) - ID семантики стадии
- `stage_semantic` (VARCHAR) - Семантика стадии
- `is_new` (VARCHAR) - Новая сделка
- `is_recurring` (VARCHAR) - Повторяющаяся сделка
- `is_return_customer` (VARCHAR) - Возвращающийся клиент
- `closed` (VARCHAR) - Закрыта
- `type_id` (VARCHAR) - ID типа
- `opportunity` (DOUBLE) - Сумма сделки
- `is_manual_opportunity` (VARCHAR) - Ручная сумма
- `tax_value` (DOUBLE) - Сумма налога
- `currency_id` (VARCHAR) - ID валюты
- `opportunity_account` (DOUBLE) - Сумма в учетной валюте
- `tax_value_account` (DOUBLE) - Налог в учетной валюте
- `account_currency_id` (VARCHAR) - ID учетной валюты
- `probability` (DOUBLE) - Вероятность
- `comments` (VARCHAR) - Комментарии
- `begindate` (TIMESTAMP) - Дата начала
- `closedate` (TIMESTAMP) - Дата закрытия
- `location_id` (BIGINT) - ID местоположения
- `webform_id` (BIGINT) - ID веб-формы
- `webform_name` (VARCHAR) - Название веб-формы
- `webform` (VARCHAR) - Веб-форма
- `source_id` (VARCHAR) - ID источника
- `source_name` (VARCHAR) - Название источника
- `source` (VARCHAR) - Источник
- `source_description` (VARCHAR) - Описание источника
- `originator_id` (VARCHAR) - ID источника
- `origin_id` (VARCHAR) - ID происхождения
- `additional_info` (VARCHAR) - Дополнительная информация
- `moved_by_id` (BIGINT) - ID переместившего
- `moved_by_name` (VARCHAR) - Имя переместившего
- `moved_by` (VARCHAR) - Переместивший
- `moved_time` (TIMESTAMP) - Время перемещения
- `utm_source` (VARCHAR) - UTM источник
- `utm_medium` (VARCHAR) - UTM канал
- `utm_campaign` (VARCHAR) - UTM кампания
- `utm_content` (VARCHAR) - UTM содержание
- `utm_term` (VARCHAR) - UTM термин
- `bank_detail_id` (VARCHAR) - ID банковских реквизитов
- `contact_ids` (ARRAY) - ID контактов

### crm_deal_uf - Пользовательские поля сделок
- `deal_id` (BIGINT) - ID сделки
- `date_create` (TIMESTAMP) - Дата создания
- `closedate` (TIMESTAMP) - Дата закрытия
- `uf_crm_*` (VARCHAR) - Пользовательские поля (множество полей)

### crm_deal_stage_history - История стадий сделок
- `id` (BIGINT) - ID записи
- `type_id` (INTEGER) - ID типа
- `deal_id` (BIGINT) - ID сделки
- `date_create` (TIMESTAMP) - Дата создания
- `start_date` (DATE) - Дата начала
- `end_date` (DATE) - Дата окончания
- `assigned_by_id` (BIGINT) - ID ответственного
- `assigned_by_name` (VARCHAR) - Имя ответственного
- `assigned_by` (VARCHAR) - Ответственный
- `assigned_by_department` (VARCHAR) - Департамент ответственного
- `category_id` (BIGINT) - ID категории
- `category_name` (VARCHAR) - Название категории
- `category` (VARCHAR) - Категория
- `stage_semantic_id` (VARCHAR) - ID семантики стадии
- `stage_semantic` (VARCHAR) - Семантика стадии
- `stage_id` (VARCHAR) - ID стадии
- `stage_name` (VARCHAR) - Название стадии
- `stage` (VARCHAR) - Стадия

### crm_deal_product_row - Товары в сделках
- `id` (BIGINT) - ID строки
- `deal_id` (BIGINT) - ID сделки
- `deal_date_create` (TIMESTAMP) - Дата создания сделки
- `deal_closedate` (TIMESTAMP) - Дата закрытия сделки
- `product` (VARCHAR) - Товар
- `product_id` (BIGINT) - ID товара
- `product_name` (VARCHAR) - Название товара
- `price` (DECIMAL) - Цена
- `price_exclusive` (DECIMAL) - Цена без НДС
- `price_netto` (DECIMAL) - Цена нетто
- `price_brutto` (DECIMAL) - Цена брутто
- `quantity` (DECIMAL) - Количество
- `discount_type` (VARCHAR) - Тип скидки
- `discount_type_id` (INTEGER) - ID типа скидки
- `discount_type_name` (VARCHAR) - Название типа скидки
- `discount_rate` (DOUBLE) - Размер скидки
- `discount_sum` (DECIMAL) - Сумма скидки
- `tax_rate` (DOUBLE) - Налоговая ставка
- `tax_included` (VARCHAR) - НДС включен
- `customized` (VARCHAR) - Кастомизированный
- `measure` (VARCHAR) - Единица измерения
- `measure_code` (INTEGER) - Код единицы измерения
- `measure_name` (VARCHAR) - Название единицы измерения
- `sort` (INTEGER) - Сортировка
- `category` (VARCHAR) - Категория
- `category_name` (VARCHAR) - Название категории
- `parent` (VARCHAR) - Родитель
- `superparent` (VARCHAR) - Суперродитель
- `supersuperparent` (VARCHAR) - Суперсуперродитель

## CRM - КОНТАКТЫ

### crm_contact - Контакты
- `id` (BIGINT) - ID контакта
- `date_create` (TIMESTAMP) - Дата создания
- `date_modify` (TIMESTAMP) - Дата изменения
- `created_by_id` (BIGINT) - ID создателя
- `created_by_name` (VARCHAR) - Имя создателя
- `created_by` (VARCHAR) - Создатель
- `modify_by_id` (BIGINT) - ID изменившего
- `modified_by_name` (VARCHAR) - Имя изменившего
- `modified_by` (VARCHAR) - Изменивший
- `assigned_by_id` (BIGINT) - ID ответственного
- `assigned_by_name` (VARCHAR) - Имя ответственного
- `assigned_by` (VARCHAR) - Ответственный
- `opened` (VARCHAR) - Открытый
- `company_id` (BIGINT) - ID компании
- `source_id` (VARCHAR) - ID источника
- `source_description` (VARCHAR) - Описание источника
- `name` (VARCHAR) - Имя
- `last_name` (VARCHAR) - Фамилия
- `second_name` (VARCHAR) - Отчество
- `post` (VARCHAR) - Должность
- `address_1` (VARCHAR) - Адрес 1
- `address_2` (VARCHAR) - Адрес 2
- `address_city` (VARCHAR) - Город
- `address_postal_code` (VARCHAR) - Почтовый индекс
- `address_region` (VARCHAR) - Регион
- `address_province` (VARCHAR) - Область
- `address_country` (VARCHAR) - Страна
- `address_country_code` (VARCHAR) - Код страны
- `comments` (VARCHAR) - Комментарии
- `lead_id` (BIGINT) - ID лида
- `export` (VARCHAR) - Экспорт
- `type_id` (VARCHAR) - ID типа
- `originator_id` (VARCHAR) - ID источника
- `origin_id` (VARCHAR) - ID происхождения
- `origin_version` (VARCHAR) - Версия происхождения
- `birthdate` (TIMESTAMP) - Дата рождения
- `honorific` (VARCHAR) - Обращение
- `face_id` (VARCHAR) - ID лица
- `phone` (VARCHAR) - Телефон
- `web` (VARCHAR) - Веб-сайт
- `email` (VARCHAR) - Email
- `im` (VARCHAR) - Мессенджер
- `utm_source` (VARCHAR) - UTM источник
- `utm_medium` (VARCHAR) - UTM канал
- `utm_campaign` (VARCHAR) - UTM кампания
- `utm_content` (VARCHAR) - UTM содержание
- `utm_term` (VARCHAR) - UTM термин

### crm_contact_uf - Пользовательские поля контактов
- `contact_id` (BIGINT) - ID контакта
- `date_create` (TIMESTAMP) - Дата создания
- `uf_crm_*` (VARCHAR) - Пользовательские поля (множество полей)

## CRM - КОМПАНИИ

### crm_company - Компании
- `id` (BIGINT) - ID компании
- `date_create` (TIMESTAMP) - Дата создания
- `date_modify` (TIMESTAMP) - Дата изменения
- `created_by_id` (BIGINT) - ID создателя
- `created_by_name` (VARCHAR) - Имя создателя
- `created_by` (VARCHAR) - Создатель
- `modify_by_id` (BIGINT) - ID изменившего
- `modified_by_name` (VARCHAR) - Имя изменившего
- `modified_by` (VARCHAR) - Изменивший
- `assigned_by_id` (BIGINT) - ID ответственного
- `assigned_by_name` (VARCHAR) - Имя ответственного
- `assigned_by` (VARCHAR) - Ответственный
- `opened` (VARCHAR) - Открытая
- `title` (VARCHAR) - Название
- `address_1` (VARCHAR) - Адрес 1
- `address_2` (VARCHAR) - Адрес 2
- `address_city` (VARCHAR) - Город
- `address_postal_code` (VARCHAR) - Почтовый индекс
- `address_region` (VARCHAR) - Регион
- `address_province` (VARCHAR) - Область
- `address_country` (VARCHAR) - Страна
- `address_country_code` (VARCHAR) - Код страны
- `banking_details` (VARCHAR) - Банковские реквизиты
- `comments` (VARCHAR) - Комментарии
- `company_type_id` (VARCHAR) - ID типа компании
- `company_type_name` (VARCHAR) - Название типа компании
- `company_type` (VARCHAR) - Тип компании
- `industry_id` (VARCHAR) - ID отрасли
- `industry_name` (VARCHAR) - Название отрасли
- `industry` (VARCHAR) - Отрасль
- `revenue` (DOUBLE) - Доход
- `currency_id` (VARCHAR) - ID валюты
- `employees` (VARCHAR) - Количество сотрудников
- `lead_id` (BIGINT) - ID лида
- `originator_id` (VARCHAR) - ID источника
- `origin_id` (VARCHAR) - ID происхождения
- `origin_version` (VARCHAR) - Версия происхождения
- `is_my_company` (VARCHAR) - Моя компания
- `utm_source` (VARCHAR) - UTM источник
- `utm_medium` (VARCHAR) - UTM канал
- `utm_campaign` (VARCHAR) - UTM кампания
- `utm_content` (VARCHAR) - UTM содержание
- `utm_term` (VARCHAR) - UTM термин
- `phone` (VARCHAR) - Телефон
- `web` (VARCHAR) - Веб-сайт
- `email` (VARCHAR) - Email
- `im` (VARCHAR) - Мессенджер

### crm_company_uf - Пользовательские поля компаний
- `company_id` (BIGINT) - ID компании
- `date_create` (TIMESTAMP) - Дата создания
- `uf_logo` (VARCHAR) - Логотип
- `uf_crm_*` (VARCHAR) - Пользовательские поля (множество полей)
- `uf_stamp` (VARCHAR) - Печать
- `uf_director_sign` (VARCHAR) - Подпись директора
- `uf_accountant_sign` (VARCHAR) - Подпись бухгалтера

## CRM - ПРЕДЛОЖЕНИЯ

### crm_quote - Предложения
- `id` (BIGINT) - ID предложения
- `date_create` (TIMESTAMP) - Дата создания
- `date_modify` (TIMESTAMP) - Дата изменения
- `created_by_id` (BIGINT) - ID создателя
- `created_by_name` (VARCHAR) - Имя создателя
- `created_by` (VARCHAR) - Создатель
- `modify_by_id` (BIGINT) - ID изменившего
- `modified_by_name` (VARCHAR) - Имя изменившего
- `modified_by` (VARCHAR) - Изменивший
- `assigned_by_id` (BIGINT) - ID ответственного
- `assigned_by_name` (VARCHAR) - Имя ответственного
- `assigned_by` (VARCHAR) - Ответственный
- `assigned_by_department` (VARCHAR) - Департамент ответственного
- `opened` (VARCHAR) - Открытое
- `lead_id` (BIGINT) - ID лида
- `deal_id` (BIGINT) - ID сделки
- `company_id` (BIGINT) - ID компании
- `company_name` (VARCHAR) - Название компании
- `company` (VARCHAR) - Компания
- `contact_id` (BIGINT) - ID контакта
- `contact_name` (VARCHAR) - Имя контакта
- `contact` (VARCHAR) - Контакт
- `person_type_id` (BIGINT) - ID типа лица
- `mycompany_id` (BIGINT) - ID моей компании
- `mycompany_name` (VARCHAR) - Название моей компании
- `mycompany` (VARCHAR) - Моя компания
- `title` (VARCHAR) - Название
- `status_id` (BIGINT) - ID статуса
- `status_name` (VARCHAR) - Название статуса
- `status` (VARCHAR) - Статус
- `closed` (VARCHAR) - Закрыто
- `opportunity` (DECIMAL) - Сумма
- `tax_value` (DECIMAL) - Сумма налога
- `currency_id` (VARCHAR) - ID валюты
- `opportunity_account` (DECIMAL) - Сумма в учетной валюте
- `tax_value_account` (DECIMAL) - Налог в учетной валюте
- `account_currency_id` (VARCHAR) - ID учетной валюты
- `comments` (VARCHAR) - Комментарии
- `begindate` (TIMESTAMP) - Дата начала
- `closedate` (TIMESTAMP) - Дата закрытия
- `quote_number` (VARCHAR) - Номер предложения
- `content` (VARCHAR) - Содержание
- `terms` (VARCHAR) - Условия
- `location_id` (BIGINT) - ID местоположения
- `utm_source` (VARCHAR) - UTM источник
- `utm_medium` (VARCHAR) - UTM канал
- `utm_campaign` (VARCHAR) - UTM кампания
- `utm_content` (VARCHAR) - UTM содержание
- `utm_term` (VARCHAR) - UTM термин

### crm_quote_uf - Пользовательские поля предложений
- `quote_id` (BIGINT) - ID предложения
- `date_create` (TIMESTAMP) - Дата создания
- `closedate` (TIMESTAMP) - Дата закрытия
- `uf_crm_*` (VARCHAR) - Пользовательские поля (множество полей)

### crm_quote_product_row - Товары в предложениях
- `id` (BIGINT) - ID строки
- `quote_id` (BIGINT) - ID предложения
- `quote_date_create` (TIMESTAMP) - Дата создания предложения
- `quote_closedate` (TIMESTAMP) - Дата закрытия предложения
- `product` (VARCHAR) - Товар
- `product_id` (BIGINT) - ID товара
- `product_name` (VARCHAR) - Название товара
- `price` (DECIMAL) - Цена
- `price_exclusive` (DECIMAL) - Цена без НДС
- `price_netto` (DECIMAL) - Цена нетто
- `price_brutto` (DECIMAL) - Цена брутто
- `quantity` (DECIMAL) - Количество
- `discount_type` (VARCHAR) - Тип скидки
- `discount_type_id` (BIGINT) - ID типа скидки
- `discount_type_name` (VARCHAR) - Название типа скидки
- `discount_rate` (DECIMAL) - Размер скидки
- `discount_sum` (DECIMAL) - Сумма скидки
- `tax_rate` (DECIMAL) - Налоговая ставка
- `tax_included` (VARCHAR) - НДС включен
- `customized` (VARCHAR) - Кастомизированный
- `measure` (VARCHAR) - Единица измерения
- `measure_code` (BIGINT) - Код единицы измерения
- `measure_name` (VARCHAR) - Название единицы измерения
- `sort` (BIGINT) - Сортировка
- `parent` (VARCHAR) - Родитель
- `superparent` (VARCHAR) - Суперродитель
- `supersuperparent` (VARCHAR) - Суперсуперродитель

## CRM - ТОВАРЫ

### crm_product - Товары
- `id` (BIGINT) - ID товара
- `name` (VARCHAR) - Название товара
- `type` (VARCHAR) - Тип товара
- `parent_id` (BIGINT) - ID родительского товара
- `measure` (VARCHAR) - Единица измерения
- `price` (DECIMAL) - Цена

### crm_product_property - Свойства товаров
- `id` (BIGINT) - ID свойства
- `name` (VARCHAR) - Название свойства

### crm_product_property_value - Значения свойств товаров
- `id` (VARCHAR) - ID значения
- `product_id` (BIGINT) - ID товара
- `property_id` (BIGINT) - ID свойства
- `value` (VARCHAR) - Значение
- `value_name` (VARCHAR) - Название значения

## CRM - СМАРТ-ПРОЦЕССЫ

### crm_smart_proc - Смарт-процессы
- `entity_type_id` (BIGINT) - ID типа сущности
- `title` (VARCHAR) - Название
- `dataset_name` (VARCHAR) - Имя набора данных
- `automated_solution_dataset_name` (VARCHAR) - Имя набора автоматизированного решения
- `custom_section_id` (BIGINT) - ID пользовательского раздела
- `custom_section_title` (VARCHAR) - Название пользовательского раздела
- `product_dataset_name` (VARCHAR) - Имя набора товаров
- `created_at` (TIMESTAMP) - Дата создания
- `user_fields` (ARRAY) - Пользовательские поля

### crm_stages - Стадии CRM
- `id` (BIGINT) - ID стадии
- `entity_type_id` (BIGINT) - ID типа сущности
- `status_id` (VARCHAR) - ID статуса
- `name` (VARCHAR) - Название
- `category_id` (BIGINT) - ID категории
- `category_name` (VARCHAR) - Название категории
- `sort` (BIGINT) - Сортировка
- `semantics` (VARCHAR) - Семантика

### crm_dynamic_items_* - Динамические элементы CRM
Множество таблиц для разных смарт-процессов (31, 36, 39, 158, 167, 171, 184, 187, 188):
- `id` (BIGINT) - ID элемента
- `xml_id` (VARCHAR) - XML ID
- `title` (VARCHAR) - Название
- `created_by_id` (BIGINT) - ID создателя
- `created_by_name` (VARCHAR) - Имя создателя
- `created_by` (VARCHAR) - Создатель
- `updated_by_id` (BIGINT) - ID обновившего
- `updated_by_name` (VARCHAR) - Имя обновившего
- `updated_by` (VARCHAR) - Обновивший
- `moved_by_id` (BIGINT) - ID переместившего
- `moved_by_name` (VARCHAR) - Имя переместившего
- `moved_by` (VARCHAR) - Переместивший
- `created_time` (TIMESTAMP) - Время создания
- `updated_time` (TIMESTAMP) - Время обновления
- `moved_time` (TIMESTAMP) - Время перемещения
- `category_id` (BIGINT) - ID категории
- `category_name` (VARCHAR) - Название категории
- `category` (VARCHAR) - Категория
- `opened` (VARCHAR) - Открытый
- `stage_id` (VARCHAR) - ID стадии
- `stage_name` (VARCHAR) - Название стадии
- `stage` (VARCHAR) - Стадия
- `previous_stage_id` (VARCHAR) - ID предыдущей стадии
- `begindate` (TIMESTAMP) - Дата начала
- `closedate` (TIMESTAMP) - Дата закрытия
- `company_id` (BIGINT) - ID компании
- `company_name` (VARCHAR) - Название компании
- `company` (VARCHAR) - Компания
- `contact_id` (BIGINT) - ID контакта
- `contact_name` (VARCHAR) - Имя контакта
- `contact` (VARCHAR) - Контакт
- `opportunity` (DECIMAL) - Сумма
- `is_manual_opportunity` (VARCHAR) - Ручная сумма
- `tax_value` (DECIMAL) - Сумма налога
- `currency_id` (VARCHAR) - ID валюты
- `opportunity_account` (DECIMAL) - Сумма в учетной валюте
- `tax_value_account` (DECIMAL) - Налог в учетной валюте
- `account_currency_id` (VARCHAR) - ID учетной валюты
- `mycompany_id` (BIGINT) - ID моей компании
- `mycompany_name` (VARCHAR) - Название моей компании
- `mycompany` (VARCHAR) - Моя компания
- `source_id` (VARCHAR) - ID источника
- `source_name` (VARCHAR) - Название источника
- `source` (VARCHAR) - Источник
- `source_description` (VARCHAR) - Описание источника
- `assigned_by_id` (BIGINT) - ID ответственного
- `assigned_by_name` (VARCHAR) - Имя ответственного
- `assigned_by` (VARCHAR) - Ответственный
- `webform_id` (BIGINT) - ID веб-формы
- `uf_crm_*` (VARCHAR) - Пользовательские поля (специфичные для каждого смарт-процесса)

### crm_dynamic_items_prod_* - Товары в динамических элементах
Товарные позиции для каждого смарт-процесса (31, 36, 39, 158, 167, 171, 184, 187, 188):
- `id` (BIGINT) - ID строки
- `item_id` (BIGINT) - ID элемента
- `product` (VARCHAR) - Товар
- `product_id` (BIGINT) - ID товара
- `product_name` (VARCHAR) - Название товара
- `price` (DOUBLE) - Цена
- `price_exclusive` (DOUBLE) - Цена без НДС
- `price_netto` (DOUBLE) - Цена нетто
- `price_brutto` (DOUBLE) - Цена брутто
- `quantity` (DOUBLE) - Количество
- `discount_type` (VARCHAR) - Тип скидки
- `discount_type_id` (BIGINT) - ID типа скидки
- `discount_type_name` (VARCHAR) - Название типа скидки
- `discount_rate` (DOUBLE) - Размер скидки
- `discount_sum` (DOUBLE) - Сумма скидки
- `tax_rate` (DOUBLE) - Налоговая ставка
- `tax_included` (VARCHAR) - НДС включен
- `customized` (VARCHAR) - Кастомизированный
- `measure` (VARCHAR) - Единица измерения
- `measure_code` (BIGINT) - Код единицы измерения
- `measure_name` (VARCHAR) - Название единицы измерения
- `sort` (BIGINT) - Сортировка
- `parent` (VARCHAR) - Родитель
- `superparent` (VARCHAR) - Суперродитель
- `supersuperparent` (VARCHAR) - Суперсуперродитель

## CRM - АКТИВНОСТИ И СВЯЗИ

### crm_activity - Активности CRM
- `id` (BIGINT) - ID активности
- `type_id` (VARCHAR) - ID типа
- `type_name` (VARCHAR) - Название типа
- `provider_id` (VARCHAR) - ID провайдера
- `provider_type_id` (VARCHAR) - ID типа провайдера
- `owner_id` (BIGINT) - ID владельца
- `owner_type_id` (VARCHAR) - ID типа владельца
- `owner_type_name` (VARCHAR) - Название типа владельца
- `associated_entity_id` (VARCHAR) - ID связанной сущности
- `subject` (VARCHAR) - Тема
- `completed` (VARCHAR) - Завершена
- `status_id` (VARCHAR) - ID статуса
- `status_name` (VARCHAR) - Название статуса
- `responsible_id` (BIGINT) - ID ответственного
- `responsible_name` (VARCHAR) - Имя ответственного
- `responsible` (VARCHAR) - Ответственный
- `priority_id` (VARCHAR) - ID приоритета
- `priority_name` (VARCHAR) - Название приоритета
- `description` (VARCHAR) - Описание
- `description_type_id` (VARCHAR) - ID типа описания
- `description_type_name` (VARCHAR) - Название типа описания
- `direction_id` (VARCHAR) - ID направления
- `direction_name` (VARCHAR) - Название направления
- `date_create` (TIMESTAMP) - Дата создания
- `date_modify` (TIMESTAMP) - Дата изменения
- `start_time` (TIMESTAMP) - Время начала
- `end_time` (TIMESTAMP) - Время окончания
- `deadline` (TIMESTAMP) - Крайний срок
- `originator_id` (VARCHAR) - ID источника
- `origin_id` (VARCHAR) - ID происхождения
- `author_id` (BIGINT) - ID автора
- `author_name` (VARCHAR) - Имя автора
- `author` (VARCHAR) - Автор
- `editor_id` (BIGINT) - ID редактора
- `editor_name` (VARCHAR) - Имя редактора
- `editor` (VARCHAR) - Редактор

### crm_activity_relation - Связи активностей
- `activity_id` (BIGINT) - ID активности
- `owner_id` (BIGINT) - ID владельца
- `owner_type_id` (BIGINT) - ID типа владельца
- `created_at` (TIMESTAMP) - Дата создания

### crm_entity_relation - Связи сущностей CRM
- `src_entity_type_id` (BIGINT) - ID типа исходной сущности
- `src_entity_id` (BIGINT) - ID исходной сущности
- `src_entity_dataset_name` (VARCHAR) - Имя набора данных исходной сущности
- `dst_entity_type_id` (BIGINT) - ID типа целевой сущности
- `dst_entity_id` (BIGINT) - ID целевой сущности
- `dst_entity_dataset_name` (VARCHAR) - Имя набора данных целевой сущности

### crm_ai_quality_assessment - Оценка качества ИИ
- `id` (BIGINT) - ID оценки
- `created_at` (TIMESTAMP) - Дата создания
- `activity_id` (BIGINT) - ID активности
- `assessment_setting_id` (BIGINT) - ID настройки оценки
- `assessment` (BIGINT) - Оценка
- `use_in_rating` (VARCHAR) - Использовать в рейтинге
- `rated_user_id` (BIGINT) - ID оцениваемого пользователя

### crm_copilot_call_assessment - Оценка звонков Copilot
- `id` (BIGINT) - ID оценки
- `title` (VARCHAR) - Название
- `prompt` (VARCHAR) - Подсказка
- `is_enabled` (VARCHAR) - Включена
- `status` (VARCHAR) - Статус
- `created_at` (TIMESTAMP) - Дата создания
- `updated_at` (TIMESTAMP) - Дата обновления
- `created_by_id` (BIGINT) - ID создателя
- `updated_by_id` (BIGINT) - ID обновившего
- `low_border` (BIGINT) - Нижняя граница
- `high_border` (BIGINT) - Верхняя граница

## БИЗНЕС-ПРОЦЕССЫ

### bizproc_workflow_template - Шаблоны бизнес-процессов
- `id` (BIGINT) - ID шаблона
- `workflow_template` (VARCHAR) - Шаблон
- `module_id` (VARCHAR) - ID модуля
- `entity` (VARCHAR) - Сущность
- `document_type` (VARCHAR) - Тип документа
- `document_status` (VARCHAR) - Статус документа
- `name` (VARCHAR) - Название
- `modified` (TIMESTAMP) - Дата изменения
- `is_modified` (VARCHAR) - Изменен
- `user_id` (BIGINT) - ID пользователя
- `user_name` (VARCHAR) - Имя пользователя
- `user` (VARCHAR) - Пользователь
- `system_code` (VARCHAR) - Системный код
- `is_system` (VARCHAR) - Системный
- `active` (VARCHAR) - Активный
- `type` (VARCHAR) - Тип

### bizproc_workflow_state - Состояния бизнес-процессов
- `id` (VARCHAR) - ID состояния
- `started_by_id` (BIGINT) - ID запустившего
- `started_by_name` (VARCHAR) - Имя запустившего
- `started_by` (VARCHAR) - Запустивший
- `started` (TIMESTAMP) - Время запуска
- `completed` (VARCHAR) - Завершен
- `document_id` (VARCHAR) - ID документа
- `duration` (BIGINT) - Длительность
- `start_duration` (BIGINT) - Длительность запуска
- `workflow_template_id` (BIGINT) - ID шаблона
- `workflow_template_name` (VARCHAR) - Название шаблона
- `module_id` (VARCHAR) - ID модуля
- `module_id_name` (VARCHAR) - Название модуля
- `entity_id` (VARCHAR) - ID сущности
- `entity_id_name` (VARCHAR) - Название сущности
- `modified_by_id` (BIGINT) - ID изменившего
- `modified_by_name` (VARCHAR) - Имя изменившего
- `modified_by` (VARCHAR) - Изменивший

### bizproc_task - Задачи бизнес-процессов
- `id` (BIGINT) - ID задачи
- `code_id` (VARCHAR) - ID кода
- `code_name` (VARCHAR) - Название кода
- `code` (VARCHAR) - Код
- `workflow_id` (VARCHAR) - ID бизнес-процесса
- `name` (VARCHAR) - Название
- `created_date` (TIMESTAMP) - Дата создания
- `modified` (TIMESTAMP) - Дата изменения
- `duration` (BIGINT) - Длительность
- `approve_type` (VARCHAR) - Тип утверждения
- `approve_type_name` (VARCHAR) - Название типа утверждения
- `status_id` (BIGINT) - ID статуса
- `status_name` (VARCHAR) - Название статуса
- `status` (BIGINT) - Статус
- `user_id` (BIGINT) - ID пользователя
- `user_name` (VARCHAR) - Имя пользователя
- `user` (VARCHAR) - Пользователь

## ДОПОЛНИТЕЛЬНЫЕ ТАБЛИЦЫ

### test - Тестовая таблица
- `id` (VARCHAR) - Тестовый ID

## СВЯЗИ МЕЖДУ ОСНОВНЫМИ ТАБЛИЦАМИ

### Основные связи:
- `user` ↔ `org_structure` через поля department_id
- `task` ↔ `user` через responsible_id, created_by_id и другие
- `task` ↔ `socialnetwork_group` через group_id
- `crm_lead` ↔ `user` через assigned_by_id
- `crm_deal` ↔ `user` через assigned_by_id  
- `crm_deal` ↔ `crm_lead` через lead_id
- `crm_deal` ↔ `crm_company` через company_id
- `crm_deal` ↔ `crm_contact` через contact_id
- `crm_contact` ↔ `crm_company` через company_id
- `crm_activity` ↔ CRM сущности через owner_id + owner_type_id
- `telephony_call` ↔ `user` через portal_user_id
- `telephony_call` ↔ CRM сущности через crm_entity_id + crm_entity_type
- Все товарные позиции (*_product_row) связаны с основными сущностями через соответствующие ID
- Все пользовательские поля (*_uf) связаны с основными сущностями через соответствующие ID
- История изменений (*_history) связана с основными сущностями через соответствующие ID