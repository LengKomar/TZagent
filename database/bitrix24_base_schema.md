# Основные таблицы Битрикс24

## CRM - Система управления взаимоотношениями с клиентами

### b_crm_deal - Сделки
- `ID` (int) - Уникальный ID сделки
- `TITLE` (varchar) - Название сделки
- `STAGE_ID` (varchar) - Стадия сделки (например: NEW, PREPARATION, PREPAYMENT_INVOICE)
- `OPPORTUNITY` (decimal) - Сумма сделки
- `CURRENCY_ID` (varchar) - Валюта (RUB, USD, EUR)
- `ASSIGNED_BY_ID` (int) - ID ответственного сотрудника
- `DATE_CREATE` (datetime) - Дата создания
- `DATE_MODIFY` (datetime) - Дата последнего изменения
- `CLOSED` (char) - Закрыта ли сделка (Y/N)
- `PROBABILITY` (int) - Вероятность закрытия в %
- `CATEGORY_ID` (int) - Категория/направление сделки
- `SOURCE_ID` (varchar) - Источник (WEB, CALL, EMAIL)
- `COMPANY_ID` (int) - ID связанной компании
- `CONTACT_ID` (int) - ID основного контакта

### b_crm_contact - Контакты
- `ID` (int) - ID контакта
- `NAME` (varchar) - Имя
- `LAST_NAME` (varchar) - Фамилия
- `SECOND_NAME` (varchar) - Отчество
- `BIRTHDATE` (date) - Дата рождения
- `PHONE` (varchar) - Телефон
- `EMAIL` (varchar) - Email
- `COMPANY_TITLE` (varchar) - Название компании
- `POST` (varchar) - Должность
- `ASSIGNED_BY_ID` (int) - ID ответственного
- `DATE_CREATE` (datetime) - Дата создания
- `DATE_MODIFY` (datetime) - Дата изменения
- `SOURCE_ID` (varchar) - Источник

### b_crm_company - Компании
- `ID` (int) - ID компании
- `TITLE` (varchar) - Название компании
- `COMPANY_TYPE` (varchar) - Тип компании (CUSTOMER, PARTNER, SUPPLIER)
- `INDUSTRY` (varchar) - Отрасль
- `EMPLOYEES` (varchar) - Количество сотрудников
- `REVENUE` (varchar) - Годовой оборот
- `PHONE` (varchar) - Телефон
- `EMAIL` (varchar) - Email
- `WEB` (varchar) - Веб-сайт
- `ASSIGNED_BY_ID` (int) - ID ответственного
- `DATE_CREATE` (datetime) - Дата создания
- `DATE_MODIFY` (datetime) - Дата изменения

### b_crm_lead - Лиды
- `ID` (int) - ID лида
- `TITLE` (varchar) - Название лида
- `NAME` (varchar) - Имя клиента
- `LAST_NAME` (varchar) - Фамилия клиента
- `COMPANY_TITLE` (varchar) - Компания
- `STATUS_ID` (varchar) - Статус лида (NEW, IN_PROCESS, PROCESSED, JUNK)
- `SOURCE_ID` (varchar) - Источник лида
- `OPPORTUNITY` (decimal) - Предполагаемая сумма
- `CURRENCY_ID` (varchar) - Валюта
- `ASSIGNED_BY_ID` (int) - ID ответственного
- `DATE_CREATE` (datetime) - Дата создания
- `DATE_MODIFY` (datetime) - Дата изменения
- `PHONE` (varchar) - Телефон
- `EMAIL` (varchar) - Email

## Задачи и проекты

### b_tasks - Задачи
- `ID` (int) - ID задачи
- `TITLE` (varchar) - Название задачи
- `DESCRIPTION` (text) - Описание
- `STATUS` (int) - Статус (1-Новая, 2-Ждет выполнения, 3-Выполняется, 4-Ждет контроля, 5-Завершена)
- `PRIORITY` (int) - Приоритет (1-Низкий, 2-Обычный, 3-Высокий)
- `CREATED_BY` (int) - ID создателя
- `RESPONSIBLE_ID` (int) - ID ответственного
- `CREATED_DATE` (datetime) - Дата создания
- `DEADLINE` (datetime) - Крайний срок
- `CLOSED_DATE` (datetime) - Дата закрытия
- `TIME_ESTIMATE` (int) - Планируемое время в секундах
- `TIME_SPENT_IN_LOGS` (int) - Затраченное время в секундах
- `GROUP_ID` (int) - ID проекта/группы
- `PARENT_ID` (int) - ID родительской задачи

### b_sonet_group - Проекты/Группы
- `ID` (int) - ID проекта
- `NAME` (varchar) - Название проекта
- `DESCRIPTION` (text) - Описание
- `OWNER_ID` (int) - ID владельца
- `DATE_CREATE` (datetime) - Дата создания
- `DATE_UPDATE` (datetime) - Дата обновления
- `ACTIVE` (char) - Активность (Y/N)
- `VISIBLE` (char) - Видимость (Y/N)
- `OPENED` (char) - Открытость (Y/N)

## Пользователи и департаменты

### b_user - Пользователи
- `ID` (int) - ID пользователя
- `LOGIN` (varchar) - Логин
- `EMAIL` (varchar) - Email
- `NAME` (varchar) - Имя
- `LAST_NAME` (varchar) - Фамилия
- `SECOND_NAME` (varchar) - Отчество
- `WORK_POSITION` (varchar) - Должность
- `ACTIVE` (char) - Активность (Y/N)
- `DATE_REGISTER` (datetime) - Дата регистрации
- `LAST_LOGIN` (datetime) - Последняя авторизация
- `UF_DEPARTMENT` (varchar) - ID департамента

### b_iblock_section - Департаменты
- `ID` (int) - ID департамента
- `NAME` (varchar) - Название департамента
- `IBLOCK_SECTION_ID` (int) - ID родительского департамента
- `SORT` (int) - Порядок сортировки
- `ACTIVE` (char) - Активность (Y/N)

## Календарь и события

### b_calendar_event - События календаря
- `ID` (int) - ID события
- `NAME` (varchar) - Название события
- `DESCRIPTION` (text) - Описание
- `DATE_FROM` (datetime) - Дата начала
- `DATE_TO` (datetime) - Дата окончания
- `CREATED_BY` (int) - ID создателя
- `DATE_CREATE` (datetime) - Дата создания
- `LOCATION` (varchar) - Место проведения
- `CAL_TYPE` (varchar) - Тип календаря (user, group, company)
- `OWNER_ID` (int) - ID владельца календаря

## Документооборот

### b_bp_workflow_instance - Экземпляры бизнес-процессов
- `ID` (int) - ID экземпляра БП
- `WORKFLOW_TEMPLATE_ID` (int) - ID шаблона БП
- `DOCUMENT_ID` (varchar) - ID документа
- `STARTED` (datetime) - Дата запуска
- `STARTED_BY` (int) - ID запустившего
- `STATUS` (int) - Статус (0-Создан, 1-Запущен, 2-Завершен, 3-Отменен)

## Диск и файлы

### b_disk_object - Объекты диска
- `ID` (int) - ID объекта
- `NAME` (varchar) - Название файла/папки
- `TYPE` (varchar) - Тип (FILE, FOLDER)
- `SIZE` (bigint) - Размер в байтах
- `CREATE_TIME` (datetime) - Время создания
- `UPDATE_TIME` (datetime) - Время обновления
- `CREATED_BY` (int) - ID создателя
- `UPDATED_BY` (int) - ID обновившего
- `STORAGE_ID` (int) - ID хранилища
- `PARENT_ID` (int) - ID родительской папки

## Чаты и сообщения

### b_im_chat - Чаты
- `ID` (int) - ID чата
- `TITLE` (varchar) - Название чата
- `AUTHOR_ID` (int) - ID создателя
- `TYPE` (char) - Тип чата (O-открытый, P-приватный, C-чат, G-групповой)
- `DATE_CREATE` (datetime) - Дата создания
- `MESSAGE_COUNT` (int) - Количество сообщений
- `USER_COUNT` (int) - Количество участников

### b_im_message - Сообщения
- `ID` (int) - ID сообщения
- `CHAT_ID` (int) - ID чата
- `AUTHOR_ID` (int) - ID автора
- `MESSAGE` (text) - Текст сообщения
- `DATE_CREATE` (datetime) - Дата создания
- `MESSAGE_TYPE` (varchar) - Тип сообщения

## Пользовательские поля

### b_uts_crm_deal - Пользовательские поля сделок
### b_uts_crm_contact - Пользовательские поля контактов  
### b_uts_crm_company - Пользовательские поля компаний
### b_uts_crm_lead - Пользовательские поля лидов