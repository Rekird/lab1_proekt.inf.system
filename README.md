# Лабораторные работы №1, №2 и №3 — Архитектура проекта

Данный документ содержит полную архитектуру проекта управления клиентами, разделенную по лабораторным работам и логическим веткам, а также диаграммы последовательности для ключевых сценариев. Нажмите на название диаграммы, чтобы раскрыть её.

<details>
<summary><b>🌟 СКВОЗНАЯ АРХИТЕКТУРА ПРОЕКТА (ЛР1 + ЛР2 + ЛР3)</b> (нажмите, чтобы развернуть)</summary>

<br>
Полная картина взаимодействия всех компонентов системы: от HTTP-маршрутизации и MVC-контроллеров до репозиториев, декораторов, адаптера БД и доменной модели.

```mermaid
classDiagram
    direction TB

    %% ================== СЛОЙ 1: ВЕБ-СЛОЙ (MVC, ЛР3) ==================
    namespace WebLayer_MVC {
        class Router {
            +ClientManager manager
            +ClientRepositoryObserver observer
            +do_GET()
            +do_POST()
        }
        class MainController {
            +ClientManager manager
            -_latest_clients
            +update(state)
            +do_GET(handler)
            +show_main_page(handler, query)
            +show_details(handler, query)
        }
        class AddController {
            +ClientManager manager
            +ClientRepositoryObserver observer
            +do_GET(handler)
            +do_POST(handler)
        }
        class EditController {
            +ClientManager manager
            +ClientRepositoryObserver observer
            +do_GET(handler)
            +do_POST(handler)
        }
        class DeleteController {
            +ClientManager manager
            +ClientRepositoryObserver observer
            +do_GET(handler)
        }
        class FormView {
            +render(handler, title, action_url, submit_text, data, error_msg)
        }
    }

    Router --> MainController : delegates / and /details
    Router --> AddController : delegates /add
    Router --> EditController : delegates /edit
    Router --> DeleteController : delegates /delete
    AddController ..> FormView : renders HTML
    EditController ..> FormView : renders HTML

    %% ================== СЛОЙ 2: ХРАНЕНИЕ И ДЕКОРАТОРЫ (ЛР2) ==================
    namespace StorageLayer_Repositories {
        class ClientManager {
            -repo
            +open(source)
            +get_k_n_short_list(k, n)
            +get_by_id(client_id)
            +add(client)
            +update(client_id, new_client)
            +delete(client_id)
            +get_count()
        }
        class ClientRepositoryBase {
            <<abstract>>
            +get_all()
            +get_by_id(client_id)
            +get_k_n_short_list(k, n)
            +add(client)
            +update(client_id, new_client)
            +delete(client_id)
            +get_count()
        }
        class ClientRepositoryDecorator {
            <<abstract>>
            #ClientRepositoryBase _wrapped
        }
        class ClientRepositoryFilterSortDecorator {
            +get_k_n_short_list(k, n, filter_by, sort_by, reverse)
            +get_count(filter_by)
            -_validate(filter_by, sort_by)
        }
        class ClientRepositoryDBSortFilterDecorator {
            +get_k_n_short_list(k, n, filter_by, sort_by, reverse)
            +get_count(filter_by)
            -_build_where(filter_by)
            -_build_order(sort_by, reverse)
        }
        class Client_rep_DB_Adapter {
            -Client_rep_DB _db_repo
            +get_all()
            +get_by_id(client_id)
            +get_k_n_short_list(k, n)
            +add(client)
            +update(client_id, new_client)
            +delete(client_id)
            +get_count()
        }
        class Client_rep_DB {
            +get_by_id(client_id)
            +get_all()
            +get_k_n_short_list(k, n)
            +add(client)
            +update(client_id, new_client)
            +delete(client_id)
            +get_count()
        }
        class Client_rep_json {
            -str file_path
            +read_from_file()
            +write_to_file()
            +get_all()
            +get_by_id(client_id)
            +add(client)
            +update(client_id, new_client)
            +delete(client_id)
            +get_count()
        }
        class Client_rep_yaml {
            -str file_path
            +read_from_file()
            +write_to_file()
            +get_all()
            +get_by_id(client_id)
            +add(client)
            +update(client_id, new_client)
            +delete(client_id)
            +get_count()
        }
    }

    MainController ..> ClientRepositoryFilterSortDecorator : wraps manager for UI
    MainController --> ClientManager : requests data
    AddController --> ClientManager : add()
    EditController --> ClientManager : get_by_id() / update()
    DeleteController --> ClientManager : delete()

    ClientRepositoryBase <|-- ClientRepositoryDecorator
    ClientRepositoryDecorator <|-- ClientRepositoryFilterSortDecorator
    ClientRepositoryDecorator <|-- ClientRepositoryDBSortFilterDecorator
    ClientManager o-- Client_rep_json : uses
    ClientManager o-- Client_rep_yaml : uses
    ClientManager o-- Client_rep_DB_Adapter : uses
    Client_rep_DB_Adapter o-- Client_rep_DB : adapts

    %% ================== СЛОЙ 3: ДОМЕН И OBSERVER (ЛР1) ==================
    namespace DomainLayer_LR1 {
        class Client {
            +int client_id
            +str last_name
            +str first_name
            +str passport_data
            +str phone_number
        }
        class ClientShort {
            +int client_id
            +str last_name
            +str initials
            +str phone_number
        }
        class ClientMapper {
            +short_version(client) ClientShort
        }
        class Subject {
            -list _observers
            +attach(observer)
            +detach(observer)
            +notify()
        }
        class ClientRepositoryObserver {
            -manager
            +trigger_update()
        }
        class DBConnection {
            <<Singleton>>
            +get_connection()
            +close()
        }
    }

    Subject <|-- ClientRepositoryObserver
    ClientRepositoryObserver --> ClientManager : observes
    ClientRepositoryObserver --> MainController : notifies update()
    AddController --> ClientRepositoryObserver : trigger_update()
    EditController --> ClientRepositoryObserver : trigger_update()
    DeleteController --> ClientRepositoryObserver : trigger_update()
    Client_rep_DB --> DBConnection : uses
    ClientMapper ..> Client : reads
    ClientMapper ..> ClientShort : creates

    AddController ..> Client : creates/validates
    EditController ..> Client : creates/validates
    ClientManager ..> Client : returns/accepts
    ClientManager ..> ClientShort : returns list
    ClientRepositoryFilterSortDecorator ..> ClientShort : returns page
    Client_rep_json ..> Client : reads/writes
    Client_rep_yaml ..> Client : reads/writes
    Client_rep_DB ..> Client : reads/writes
```

</details>

## Архитектурные решения и взаимодействие компонентов

<details>
<summary><b>Как компоненты взаимодействуют и почему выбраны такие решения</b> (нажмите, чтобы развернуть)</summary>

<br>

### 1. Сквозное взаимодействие слоев
1. **HTTP-уровень (`Router`)**: принимает входящие запросы `GET` и `POST`, разбирает путь (`/`, `/details`, `/add`, `/edit`, `/delete`) и делегирует обработку соответствующему контроллеру, передавая ему `ClientManager`.
2. **Контроллеры (`MainController`, `AddController`, `EditController`, `DeleteController`)**: извлекают параметры запроса/формы, вызывают бизнес-логику и модели, а затем отдают результат пользователю (HTML или `302 Redirect` на `/`).
3. **Представление (`FormView`)**: не содержит бизнес-логики и не обращается к `ClientManager` напрямую — только рендерит HTML-форму по данным, переданным контроллером.
4. **Слой декораторов (`ClientRepositoryFilterSortDecorator`, `ClientRepositoryDBSortFilterDecorator`)**: оборачивает `ClientManager` или репозиторий БД, добавляя фильтрацию, сортировку и пагинацию поверх базовых операций.
5. **Слой хранения (`ClientManager`, `Client_rep_json`, `Client_rep_yaml`, `Client_rep_DB_Adapter`, `Client_rep_DB`, `DBConnection`)**: `ClientManager` выступает единой точкой входа, скрывая конкретный источник данных (файл или БД).
6. **Домен (`Client`, `ClientShort`, `ClientMapper`, `ClientRepositoryObserver`)**: `Client` инкапсулирует валидацию всех полей при создании, `ClientMapper` преобразует `Client` в облегчённый `ClientShort` для таблицы, а `ClientRepositoryObserver` уведомляет подписчиков об изменениях.

### 2. Почему реализовано именно так, а не иначе

- **Отдельные контроллеры вместо одного обработчика в `Router`**:
  Если бы вся логика CRUD находилась в `Router`, класс быстро превратился бы в монолит (нарушение принципа единственной ответственности, SRP). Разделение на `MainController`, `AddController`, `EditController` и `DeleteController` изолирует каждый сценарий.
- **Единый `FormView` для добавления и редактирования (пункт 4)**:
  Вместо дублирования HTML-шаблона формы в двух разных классах представления, создан один `FormView.render(...)`. При этом *логика* того, пустая форма или заполненная, остаётся в `AddController` (`data=None`) и `EditController` (`data=client_dict`), что сохраняет чистоту MVC.
- **Паттерн Декоратор для фильтрации и сортировки (пункты 6–7)**:
  Добавление параметров фильтрации и сортировки напрямую в `Client_rep_json`, `Client_rep_yaml` и `Client_rep_DB` привело бы к дублированию кода и нарушению принципа открытости/закрытости (OCP). Декораторы (`ClientRepositoryFilterSortDecorator` и `ClientRepositoryDBSortFilterDecorator`) позволяют подключать фильтрацию и сортировку к любому репозиторию без изменения его кода.
- **Паттерн Адаптер (`Client_rep_DB_Adapter`) и Singleton (`DBConnection`)**:
  `Client_rep_DB` работает с SQL-запросами, а `ClientManager` ожидает единый интерфейс репозитория. Адаптер приводи́т интерфейс БД к общему виду, а `DBConnection` гарантирует единственное подключение к базе без повторного создания соединений.
- **`ClientShort` + `ClientMapper` отдельно от `Client`**:
  Для главной таблицы не нужны паспортные данные и полная модель — достаточно `ClientShort` (ID, фамилия, инициалы, телефон). Это уменьшает объём передаваемых данных в представлении, оставляя полную модель `Client` для `/details` и валидации при создании/редактировании.
- **Валидация внутри `Client`, а не в контроллерах**:
  Проверка ФИО, паспорта и телефона в конструкторе/сеттерах `Client` гарантирует, что невалидный объект невозможно создать ни через веб-форму, ни через тесты, ни при чтении из файла/БД.

</details>

## Лабораторная работа №1 (Домен)

<details>
<summary><b>1. Ядро: Доменная модель, Маппер</b> (нажмите, чтобы развернуть)</summary>

<br>
На этой диаграмме показаны сущность `Client` с валидацией полей, облегченная модель `ClientShort`, маппер `ClientMapper`, а также реализация паттерна `Observer` (`Subject` и `ClientRepositoryObserver`).

```mermaid
classDiagram
    class Client {
        -int _client_id
        -str _last_name
        -str _first_name
        -str _passport_data
        -str _phone_number
        +client_id : int
        +last_name : str
        +first_name : str
        +passport_data : str
        +phone_number : str
        -_init_from_dict(data)
        -_validate_string(value, field_name)
        -_validate_passport(value)
        -_validate_phone(value)
        -_validate_client_id(value)
    }
    class ClientShort {
        +int client_id
        +str last_name
        +str initials
        +str phone_number
    }
    class ClientMapper {
        +short_version(client) ClientShort$
    }
    <!-- class Subject {
        -list _observers
        -_state
        +attach(observer)
        +detach(observer)
        +notify()
    }
    class ClientRepositoryObserver {
        -manager
        +trigger_update()
    } -->

    ClientMapper ..> Client : converts
    ClientMapper ..> ClientShort : creates
    <!-- Subject <|-- ClientRepositoryObserver -->
```

</details>

## Лабораторная работа №2 (Репозитории, Адаптер и Декораторы)

<details>
<summary><b>1. Ветка работы с файлами и единый менеджер</b> (нажмите, чтобы развернуть)</summary>

<br>
Показывает базовый абстрактный репозиторий `ClientRepositoryBase`, in-memory реализацию `ClientRepositoryInMemory`, файловые репозитории `Client_rep_json` и `Client_rep_yaml`, а также `ClientManager`, который выбирает источник данных.

```mermaid
classDiagram
    class ClientRepositoryBase {
        <<abstract>>
        +get_all() list
        +get_by_id(client_id) Client
        +get_k_n_short_list(k, n) list
        +add(client)
        +update(client_id, new_client)
        +delete(client_id)
        +get_count() int
        #_validate_page(k, n)
    }
    class ClientRepositoryInMemory {
        -list _clients
        +get_all() list
        +get_by_id(client_id) Client
        +get_k_n_short_list(k, n) list
        +add(client)
        +update(client_id, new_client)
        +delete(client_id)
        +get_count() int
    }
    class Client_rep_json {
        -str file_path
        +read_from_file()
        +write_to_file()
        +get_all()
        +get_by_id(client_id)
        +get_k_n_short_list(k, n)
        +add(client)
        +update(client_id, new_client)
        +delete(client_id)
        +get_count()
    }
    class Client_rep_yaml {
        -str file_path
        +read_from_file()
        +write_to_file()
        +get_all()
        +get_by_id(client_id)
        +get_k_n_short_list(k, n)
        +add(client)
        +update(client_id, new_client)
        +delete(client_id)
        +get_count()
    }
    class ClientManager {
        -repo
        +open(source)
        +get_k_n_short_list(k, n)
        +get_all()
        +get_by_id(client_id)
        +add(client)
        +update(client_id, new_client)
        +delete(client_id)
        +get_count()
    }

    ClientRepositoryBase <|-- ClientRepositoryInMemory
    ClientManager o-- Client_rep_json : opens .json
    ClientManager o-- Client_rep_yaml : opens .yaml
```

</details>

<details>
<summary><b>2. Ветка работы с БД (Синглтон и Адаптер)</b> (нажмите, чтобы развернуть)</summary>

<br>
`DBConnection` (Singleton) управляет единственным подключением к БД. `Client_rep_DB_Adapter` (Adapter) адаптирует интерфейс `Client_rep_DB` для работы через `ClientManager`.

```mermaid
classDiagram
    class DBConnection {
        <<Singleton>>
        -_instance
        +get_connection()
        +close()
        +reset()
    }
    class Client_rep_DB {
        -dict db_config
        +get_by_id(client_id) Client
        +get_all() list
        +get_k_n_short_list(k, n) list
        +get_page_short(k, n, where_sql, where_params, order_sql) list
        +get_filtered_count(where_sql, where_params) int
        +add(client)
        +update(client_id, new_client)
        +delete(client_id)
        +get_count() int
    }
    class Client_rep_DB_Adapter {
        -Client_rep_DB _db_repo
        +get_all() list
        +get_by_id(client_id) Client
        +get_k_n_short_list(k, n) list
        +get_page_short(k, n, where_sql, where_params, order_sql) list
        +get_filtered_count(where_sql, where_params) int
        +add(client)
        +update(client_id, new_client)
        +delete(client_id)
        +get_count() int
    }

    Client_rep_DB_Adapter o-- Client_rep_DB : delegates to
    Client_rep_DB --> DBConnection : uses
```

</details>

<details>
<summary><b>3. Ветка Декораторов (Фильтрация и Сортировка)</b> (нажмите, чтобы развернуть)</summary>

<br>
Паттерн Декоратор позволяет добавлять фильтрацию и сортировку поверх любого репозитория (в памяти/файле или в БД), не изменяя код самого репозитория.

```mermaid
classDiagram
    class ClientRepositoryBase {
        <<abstract>>
        +get_k_n_short_list(k, n)
        +get_count()
    }
    class ClientRepositoryDecorator {
        <<abstract>>
        #ClientRepositoryBase _wrapped
        #_filter_sort_in_memory(clients, filter_by, sort_by, reverse)
        #_matches_dict(client, conditions)
    }
    class ClientRepositoryFilterSortDecorator {
        +get_k_n_short_list(k, n, filter_by, sort_by, reverse)
        +get_count(filter_by)
        -_validate(filter_by, sort_by)
    }
    class ClientRepositoryDBSortFilterDecorator {
        +get_k_n_short_list(k, n, filter_by, sort_by, reverse)
        +get_count(filter_by)
        -_build_where(filter_by)
        -_build_order(sort_by, reverse)
    }

    ClientRepositoryBase <|-- ClientRepositoryDecorator
    ClientRepositoryDecorator <|-- ClientRepositoryFilterSortDecorator
    ClientRepositoryDecorator <|-- ClientRepositoryDBSortFilterDecorator
```

</details>

## Лабораторная работа №3 (Веб-слой MVC: пункты 1–7)

<details>
<summary><b>Пункт 1. Открытие программы, просмотр деталей (/details) и Наблюдатель</b> (нажмите, чтобы развернуть)</summary>

<br>
Вся логика вынесена в `MainController`, классы представления не содержат бизнес-логики. Получение данных для главной страницы и вкладки деталей (`/details`) связано с репозиторием и паттерном Наблюдатель (`Subject` / `ClientRepositoryObserver`).

```mermaid
classDiagram
    class Router {
        +ClientManager manager
        +do_GET()
    }
    class MainController {
        +ClientManager manager
        +do_GET(handler)
        +show_main_page(handler, query)
        +show_details(handler, query)
    }
    class ClientManager {
        +get_k_n_short_list(k, n)
        +get_by_id(client_id)
        +get_all()
    }
    class Subject {
        -list _observers
        +attach(observer)
        +detach(observer)
        +notify()
    }
    class ClientRepositoryObserver {
        -manager
        +trigger_update()
    }

    Router --> MainController : delegates / and /details
    MainController --> ClientManager : requests data
    Subject <|-- ClientRepositoryObserver
    ClientRepositoryObserver --> ClientManager : observes
    ClientRepositoryObserver --> MainController : notifies update()
    AddController --> ClientRepositoryObserver : trigger_update()
    EditController --> ClientRepositoryObserver : trigger_update()
    DeleteController --> ClientRepositoryObserver : trigger_update()
```

```mermaid
sequenceDiagram
    actor User as Пользователь
    participant R as Router
    participant MC as MainController
    participant CM as ClientManager
    participant Obs as ClientRepositoryObserver

    User->>R: GET /
    R->>MC: do_GET(handler)
    MC->>CM: get_k_n_short_list(k, n)
    CM-->>MC: list[ClientShort]
    MC-->>User: 200 OK (Таблица краткой информации)

    User->>R: GET /details?id=1
    R->>MC: do_GET(handler)
    MC->>CM: get_by_id(1)
    CM-->>MC: Client
    MC-->>User: 200 OK (Полная информация во вкладке)

    Note over CM,Obs: При изменении данных в репозитории
    Obs->>CM: get_all()
    Obs->>Obs: notify()
```

</details>

<details>
<summary><b>Пункт 2. Добавление записи в новом окне/вкладке (AddController)</b> (нажмите, чтобы развернуть)</summary>

<br>
Для окна добавления создан отдельный контроллер `AddController`. При отправке формы выполняется валидация в модели `Client`; при успехе происходит редирект на главную страницу с обновлением списка, при ошибке — повторный рендер формы с сообщением.

```mermaid
classDiagram
    class Router {
        +do_GET()
        +do_POST()
    }
    class AddController {
        +ClientManager manager
        +do_GET(handler)
        +do_POST(handler)
    }
    class Client {
        +__init__(id, last_name, first_name, passport, phone)
    }
    class ClientManager {
        +add(client)
    }

    Router --> AddController : delegates /add
    AddController ..> Client : validates & creates
    AddController --> ClientManager : add()
```

```mermaid
sequenceDiagram
    actor User as Пользователь
    participant R as Router
    participant AC as AddController
    participant C as Client
    participant CM as ClientManager

    User->>R: GET /add
    R->>AC: do_GET(handler)
    AC-->>User: 200 OK (Пустая форма добавления)

    User->>R: POST /add (данные формы)
    R->>AC: do_POST(handler)
    AC->>C: Client(1, last_name, first_name, passport, phone)
    alt Данные валидны
        C-->>AC: new_client
        AC->>CM: add(new_client)
        CM-->>AC: OK
        AC->>Obs: trigger_update()
        Obs->>MC: update(clients)
        AC-->>User: 302 Redirect -> / (обновление главной)
    else Ошибка валидации (ValueError)
        C-->>AC: raises ValueError
        AC-->>User: 200 OK (Форма с текстом ошибки)
    end
```

</details>

<details>
<summary><b>Пункт 3. Редактирование записи в новой вкладке/окне (EditController)</b> (нажмите, чтобы развернуть)</summary>

<br>
Для редактирования используется `EditController`: при `GET /edit?id=...` загружаются текущие данные клиента, при `POST /edit` выполняется валидация и обновление записи через `ClientManager.update()`.

```mermaid
classDiagram
    class Router {
        +do_GET()
        +do_POST()
    }
    class EditController {
        +ClientManager manager
        +do_GET(handler)
        +do_POST(handler)
    }
    class Client {
        +__init__(id, last_name, first_name, passport, phone)
    }
    class ClientManager {
        +get_by_id(client_id)
        +update(client_id, new_client)
    }

    Router --> EditController : delegates /edit
    EditController ..> Client : validates & creates
    EditController --> ClientManager : get_by_id() / update()
```

```mermaid
sequenceDiagram
    actor User as Пользователь
    participant R as Router
    participant EC as EditController
    participant C as Client
    participant CM as ClientManager

    User->>R: GET /edit?id=1
    R->>EC: do_GET(handler)
    EC->>CM: get_by_id(1)
    CM-->>EC: client
    EC-->>User: 200 OK (Заполненная форма)

    User->>R: POST /edit (обновленные данные)
    R->>EC: do_POST(handler)
    EC->>C: Client(id, last_name, first_name, passport, phone)
    alt Данные валидны
        C-->>EC: updated_client
        EC->>CM: update(id, updated_client)
        CM-->>EC: OK
        EC->>Obs: trigger_update()
        Obs->>MC: update(clients)
        EC-->>User: 302 Redirect -> / (обновление главной)
    else Ошибка валидации (ValueError)
        C-->>EC: raises ValueError
        EC-->>User: 200 OK (Форма с ошибкой)
    end
```

</details>

<details>
<summary><b>Пункт 4. Рефакторинг: единое представление FormView для AddController и EditController</b> (нажмите, чтобы развернуть)</summary>

<br>
Выделен единый класс представления `FormView`, который отвечает только за рендеринг HTML-формы. Логика пустого отображения (добавление) и предзаполненного отображения (редактирование) остается в разных контроллерах (`AddController` и `EditController`).

```mermaid
classDiagram
    class AddController {
        +do_GET(handler)
        +do_POST(handler)
    }
    class EditController {
        +do_GET(handler)
        +do_POST(handler)
    }
    class FormView {
        +render(handler, title, action_url, submit_text, data, error_msg)$
    }

    AddController ..> FormView : render(data=None)
    EditController ..> FormView : render(data=client_dict)
```

```mermaid
sequenceDiagram
    actor User as Пользователь
    participant AC as AddController
    participant EC as EditController
    participant FV as FormView

    User->>AC: GET /add
    AC->>FV: render(handler, "Добавить клиента", "/add", "Сохранить", data=None)
    FV-->>User: 200 OK (Пустая форма)

    User->>EC: GET /edit?id=1
    EC->>FV: render(handler, "Редактировать клиента", "/edit", "Обновить", data=client_data)
    FV-->>User: 200 OK (Заполненная форма)
```

</details>

<details>
<summary><b>Пункт 5. Удаление записи (DeleteController)</b> (нажмите, чтобы развернуть)</summary>

<br>
Удаление клиента обрабатывается отдельным контроллером `DeleteController`, который вызывает `ClientManager.delete(client_id)` и перенаправляет на главную страницу.

```mermaid
classDiagram
    class Router {
        +do_GET()
    }
    class DeleteController {
        +ClientManager manager
        +do_GET(handler)
    }
    class ClientManager {
        +delete(client_id)
    }

    Router --> DeleteController : delegates /delete
    DeleteController --> ClientManager : delete()
```

```mermaid
sequenceDiagram
    actor User as Пользователь
    participant R as Router
    participant DC as DeleteController
    participant CM as ClientManager

    User->>R: GET /delete?id=1
    R->>DC: do_GET(handler)
    DC->>CM: delete(1)
    CM-->>DC: OK
    DC->>Obs: trigger_update()
    Obs->>MC: update(clients)
    DC-->>User: 302 Redirect -> /
```

</details>

<details>
<summary><b>Пункт 6. Фильтрация с использованием декоратора из ЛР2</b> (нажмите, чтобы развернуть)</summary>

<br>
`MainController` оборачивает `ClientManager` в `ClientRepositoryFilterSortDecorator`, передавая параметры фильтрации (`filter_by`) из строки запроса.

```mermaid
classDiagram
    class MainController {
        +show_main_page(handler, query)
    }
    class ClientRepositoryFilterSortDecorator {
        -ClientRepositoryBase _wrapped
        +get_k_n_short_list(k, n, filter_by, sort_by, reverse)
        +get_count(filter_by)
        -_matches_dict(client, conditions)
    }
    class ClientManager {
        +get_all()
    }

    MainController ..> ClientRepositoryFilterSortDecorator : uses filter_by
    ClientRepositoryFilterSortDecorator o-- ClientManager : wraps
```

```mermaid
sequenceDiagram
    actor User as Пользователь
    participant MC as MainController
    participant Dec as ClientRepositoryFilterSortDecorator
    participant CM as ClientManager

    User->>MC: GET /?search=...
    MC->>Dec: new(manager)
    MC->>Dec: get_k_n_short_list(k, n, filter_by=...)
    Dec->>CM: get_all()
    CM-->>Dec: list[Client]
    Dec->>Dec: _filter_sort_in_memory(filter_by)
    Dec-->>MC: отфильтрованный list[ClientShort]
    MC->>Dec: get_count(filter_by=...)
    Dec-->>MC: filtered_count
    MC-->>User: 200 OK (Отфильтрованная таблица)
```

</details>

<details>
<summary><b>Пункт 7. Сортировка с использованием декоратора из ЛР2</b> (нажмите, чтобы развернуть)</summary>

<br>
`MainController` передает параметры сортировки (`sort_by`, `reverse`) в `ClientRepositoryFilterSortDecorator` для упорядочивания записей перед пагинацией.

```mermaid
classDiagram
    class MainController {
        +show_main_page(handler, query)
    }
    class ClientRepositoryFilterSortDecorator {
        -ClientRepositoryBase _wrapped
        +get_k_n_short_list(k, n, filter_by, sort_by, reverse)
        -_validate(filter_by, sort_by)
        #_filter_sort_in_memory(clients, filter_by, sort_by, reverse)
    }
    class ClientManager {
        +get_all()
    }

    MainController ..> ClientRepositoryFilterSortDecorator : uses sort_by, reverse
    ClientRepositoryFilterSortDecorator o-- ClientManager : wraps
```

```mermaid
sequenceDiagram
    actor User as Пользователь
    participant MC as MainController
    participant Dec as ClientRepositoryFilterSortDecorator
    participant CM as ClientManager

    User->>MC: GET /?sort=last_name&order=asc
    MC->>Dec: new(manager)
    MC->>Dec: get_k_n_short_list(k, n, sort_by="last_name", reverse=False)
    Dec->>CM: get_all()
    CM-->>Dec: list[Client]
    Dec->>Dec: _validate() & sort()
    Dec-->>MC: отсортированный list[ClientShort]
    MC-->>User: 200 OK (Отсортированная таблица)
```

</details>


## Лабораторная работа №4 (Предметная область: Ломбард)

<details>
<summary><b>0. УК-диаграмма (ER-диаграмма) предметной области «Ломбард»</b> (нажмите, чтобы развернуть)</summary>

<br>
Модель данных предметной области: связи между клиентами, залоговыми товарами и договорами залога.

```mermaid
erDiagram
    CLIENT ||--o{ CONTRACT : "оформляет (client_id)"
    PLEDGED_ITEM ||--o{ CONTRACT : "передается в залог (item_id)"

    CLIENT {
        int client_id PK
        string last_name
        string first_name
        string passport_data
        string phone_number
    }
    PLEDGED_ITEM {
        int item_id PK
        string item_name
        string description
        float app_value
    }
    CONTRACT {
        int contract_id PK
        int client_id FK
        int item_id FK
        float loan_amount
        float commission
        string due_date
        bool is_confiscated
    }
```

</details>

<details>
<summary><b>1. Объектно-ориентированная модель предметной области «Ломбард»</b> (нажмите, чтобы развернуть)</summary>

<br>
Расширение архитектуры проекта под предметную область «Ломбард» с сохранением классов и паттернов из ЛР1–ЛР3 (`Client`, `ClientRepositoryInMemory`, `Router`, MVC).

```mermaid
classDiagram
    class Client {
        +int client_id
        +str last_name
        +str first_name
        +str passport_data
        +str phone_number
    }
    class PledgedItem {
        +int item_id
        +str item_name
        +str description
        +float app_value
    }
    class Contract {
        +int contract_id
        +int client_id
        +int item_id
        +float loan_amount
        +float commission
        +str due_date
        +bool is_confiscated
        +is_overdue(today) bool
        +confiscate()
        +total_repayment() float
    }
    class PledgedItem_rep_json {
        -str file_path
        +read_from_file()
        +write_to_file()
        +get_by_id(item_id)
        +add(item)
        +update(item_id, new_item)
        +delete(item_id)
    }
    class Contract_rep_json {
        -str file_path
        +read_from_file()
        +write_to_file()
        +get_by_id(contract_id)
        +add(contract)
        +update(contract_id, new_contract)
        +delete(contract_id)
    }
    class ItemController {
        +repo
        +do_GET(handler)
        +do_POST(handler)
        +show_list(handler)
    }
    class ContractController {
        +repo
        +client_manager
        +item_repo
        +do_GET(handler)
        +do_POST(handler)
        +show_list(handler)
    }

    Client "1" -- "*" Contract : оформляет
    PledgedItem "1" -- "*" Contract : передается в залог
    ClientRepositoryInMemory <|-- PledgedItem_rep_json
    ClientRepositoryInMemory <|-- Contract_rep_json
    PledgedItem_rep_json ..> PledgedItem : хранит
    Contract_rep_json ..> Contract : хранит
    Router --> MainController : / и /details
    Router --> ItemController : /items*
    Router --> ContractController : /contracts*
    Router o-- ClientManager : передает
    Router o-- PledgedItem_rep_json : передает
    Router o-- Contract_rep_json : передает
    MainController --> ClientManager : запрашивает клиентов
    ItemController --> PledgedItem_rep_json : использует
    ItemController ..> PledgedItem : создает/валидирует
    ContractController --> Contract_rep_json : использует
    ContractController --> ClientManager : проверяет клиента
    ContractController --> PledgedItem_rep_json : проверяет товар
    ContractController ..> Contract : создает/валидирует
    ContractController ..> MainController : использует общие стили/модалки
    ItemController ..> MainController : использует общие стили/модалки
```

</details>

<details>
<summary><b>2. Сценарий: Оформление договора залога и конфискация просроченного товара</b> (нажмите, чтобы развернуть)</summary>

<br>
Показывает проверку существования клиента и товара при оформлении договора (`POST /contracts/add`) и перевод просроченного товара в собственность ломбарда (`GET /contracts/confiscate`).

```mermaid
sequenceDiagram
    actor User as Сотрудник ломбарда
    participant R as Router
    participant CC as ContractController
    participant CM as ClientManager
    participant IR as PledgedItem_rep_json
    participant CR as Contract_rep_json
    participant C as Contract

    User->>R: POST /contracts/add (client_id, item_id, loan, commission, due_date)
    R->>CC: do_POST(handler)
    CC->>CM: get_by_id(client_id)
    CM-->>CC: Client
    CC->>IR: get_by_id(item_id)
    IR-->>CC: PledgedItem
    CC->>C: Contract(1, client_id, item_id, loan, commission, due_date)
    C-->>CC: contract
    CC->>CR: add(contract)
    CR-->>CC: OK
    CC-->>User: 302 Redirect -> /contracts

    User->>R: GET /contracts/confiscate?id=2
    R->>CC: do_GET(handler)
    CC->>CR: get_by_id(2)
    CR-->>CC: contract
    CC->>C: confiscate()
    CC->>CR: update(2, contract)
    CR-->>CC: OK
    CC-->>User: 302 Redirect -> /contracts
```

</details>

<details>
<summary><b>3. Подробное описание реализации ЛР4 и аудит уязвимостей/недочётов</b> (нажмите, чтобы развернуть)</summary>

<br>

### Что было сделано в ЛР4
1. **Модели предметной области «Ломбард»**:
   - `models/pledged_item.py` (`PledgedItem`, `PledgedItemShort`, `PledgedItemMapper`): инкапсулирует залоговый товар (`item_id`, `item_name`, `description`, `app_value`), проверяет непустоту строк и положительность оценочной стоимости.
   - `models/contract.py` (`Contract`, `ContractShort`, `ContractMapper`): связывает клиента (`client_id`) и товар (`item_id`), хранит сумму выдачи (`loan_amount`), комиссионные (`commission`), срок возврата (`due_date` в формате `ГГГГ-ММ-ДД`) и флаг перехода в собственность ломбарда (`is_confiscated`). Методы `is_overdue()`, `confiscate()` и `total_repayment()` реализуют бизнес-логику ломбарда.
2. **Репозитории на базе ЛР2**:
   - `models/item_rep_json.py` (`PledgedItem_rep_json`) и `models/contract_rep_json.py` (`Contract_rep_json`) наследуются от `ClientRepositoryInMemory` (`models/repository_base.py`), сохраняя единый интерфейс (`get_all`, `get_by_id`, `get_k_n_short_list`, `add`, `update`, `delete`, `get_count`) и сериализуя данные в `items_data.json` и `contracts_data.json`.
3. **MVC-контроллеры, модальный интерфейс и маршрутизация**:
   - `controllers/item_controller.py` (`ItemController`): список товаров (`/items`), добавление через модальное окно `#addItemModal`, удаление (`/items/delete`).
   - `controllers/contract_controller.py` (`ContractController`): список договоров с отображением ФИО клиента и названия товара, расчётом суммы к возврату и статуса просрочки (`/contracts`), оформление договора в модальном окне `#addContractModal` с выпадающими списками и быстрым созданием клиента (`#quickClientModal`) и товара (`#quickItemModal`) без ухода со страницы, конфискация (`/contracts/confiscate`), удаление (`/contracts/delete`).
   - `controllers/main_controller.py` (`MainController`): единая навигация, общие CSS-стили (`get_base_css()`) и скрипты модальных окон (`get_modal_script()`).
   - `server.py` (`Router`): маршрутизирует запросы `/`, `/items*` и `/contracts*`, загружает данные по абсолютным путям относительно `server.py` и корректно завершается по `KeyboardInterrupt`.
4. **Валидация и тестовые данные**:
   - Клиентская HTML5-валидация (`required`, `pattern="[0-9]{4} [0-9]{6}"` для паспорта, `type="number"`, `type="date"`) дополняет серверную валидацию в моделях `Client`, `PledgedItem`, `Contract`.
   - Подготовлены реалистичные тестовые данные (по 6 записей) в `test_data.json`, `items_data.json` и `contracts_data.json`.

### Проверка на уязвимости и недочёты
- **Исправленный баг**: в `PledgedItem_rep_json` и `Contract_rep_json` изначально использовалось поле `self._clients` вместо `self.clients` базового `ClientRepositoryInMemory`, из-за чего `get_all()` и `get_count()` возвращали пустой список и `0`. Исправлено на `self.clients`.
- **XSS (защищено)**: весь пользовательский ввод в `ItemController` и `ContractController` экранируется через `html.escape()`.
- **Операции изменения состояния через `GET`**: маршруты `/delete`, `/items/delete`, `/contracts/delete` и `/contracts/confiscate` выполняют мутацию данных по `GET`-запросу. В production-системах такие действия должны выполняться через `POST` с CSRF-токеном.
- **Отсутствие аутентификации и многопоточности**: учебный `HTTPServer` работает в одном потоке без сессий и разграничения прав, а передача `manager`/`repo` через атрибуты класса контроллеров подходит только для однопоточного режима.

</details>
