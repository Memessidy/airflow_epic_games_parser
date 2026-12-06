# Epic Games Free Games Parser

Навчальний проєкт, який щочетверга отримує дані про поточні та майбутні безкоштовні ігри Epic Games Store і зберігає їх у PostgreSQL за допомогою Apache Airflow.

## Архітектура

- **Apache Airflow 3.4.0** керує розкладом і виконанням DAG `epic_free_games`.
- **Epic Games parser** отримує дані з API Epic Games і передає результат до Airflow у форматі JSON.
- **PostgreSQL `games-postgres`** зберігає ігри в базі `epic_games`, таблиця `public.games`.
- Окрема база PostgreSQL у Compose використовується Airflow для службових метаданих. Дані про ігри зберігаються в іншому контейнері.

Потік даних:

```text
Epic Games API → parse_games → save_games → PostgreSQL (public.games)
```

## Вимоги

- Windows із Docker Desktop та увімкненим WSL 2, або Linux із Docker Engine.
- Docker Compose v2.
- Для редагування коду можна відкрити цю папку в PyCharm.

## Запуск

У PowerShell або терміналі PyCharm перейдіть до папки `airflow-docker` і запустіть:

```powershell
docker compose up -d
```

Перевірити стан контейнерів:

```powershell
docker compose ps
```

Airflow доступний за адресою [http://localhost:8080](http://localhost:8080). У стандартному локальному Compose-файлі облікові дані Airflow — `airflow` / `airflow`, якщо їх не змінювали.

Щоб зупинити сервіси, зберігши дані у Docker volumes:

```powershell
docker compose stop
```

Щоб знову запустити зупинені сервіси:

```powershell
docker compose start
```

## Підготовка таблиці ігор

Якщо таблиця ще не створена, виконайте з кореня проєкту в PowerShell:

```powershell
Get-Content -Raw .\sql\001_create_games.sql | docker compose exec -T games-postgres psql -U games -d epic_games
```

Схема містить `epic_id` як первинний ключ. DAG виконує `UPSERT`: повторне завантаження тієї самої гри оновлює її дані, а не створює дублікат.

## Підключення Airflow до PostgreSQL з іграми

У Airflow має бути Connection з такими параметрами:

| Поле | Значення |
|---|---|
| Connection ID | `games_postgres` |
| Connection Type | `Postgres` |
| Host | `games-postgres` |
| Database | `epic_games` |
| Login | `games` |
| Password | значення `POSTGRES_PASSWORD` із локального `.games-postgres.env` |
| Port | `5432` |

Створіть або перевірте його в Airflow UI у розділі **Admin → Connections**. Файл `.games-postgres.env` містить локальний пароль і не додається до Git.

Для підключення клієнта баз даних на комп'ютері використовуйте `localhost:5433`, базу `epic_games`, користувача `games` і той самий пароль. Усередині мережі Compose контейнери мають підключатися за адресою `games-postgres:5432`.

## DAG і розклад

DAG `epic_free_games` складається з двох задач:

1. `parse_games` запускає `dags/epic-games-parser/airflow_export.py`, який викликає асинхронний парсер і повертає JSON через XCom.
2. `save_games` читає `sql/002_insert_games.sql`, передає параметри через psycopg і записує ігри в PostgreSQL.

Розклад — **щочетверга о 20:00 за київським часом**. Для негайного запуску відкрийте DAG у Airflow UI та натисніть **Trigger**. Новий DAG за замовчуванням може бути призупинений; увімкніть перемикач DAG у UI, щоб Airflow запускав його за розкладом.

SQL-файл `002_insert_games.sql` містить `%s` як параметри запиту psycopg. Його призначено для виконання з Python-коду DAG; не запускайте цей файл окремо в SQL-консолі без значень параметрів.

## Структура

```text
.
├── dags/
│   ├── epic_free_games_dag.py
│   └── epic-games-parser/
│       ├── parser/                 # отримання та розбір пропозицій Epic Games
│       ├── app_logging/            # логування парсера
│       ├── main.py                 # запуск парсера як звичайного Python-модуля
│       └── airflow_export.py       # JSON-адаптер для Airflow XCom
├── sql/
│   ├── 001_create_games.sql        # створення таблиці
│   └── 002_insert_games.sql        # параметризований INSERT/UPSERT
├── docker-compose.yaml
├── .env                            # локальні налаштування Airflow, не в Git
└── .games-postgres.env             # пароль PostgreSQL, не в Git
```

## Налаштування безпеки

Цей Compose-файл призначений для локального навчання. Не публікуйте `.env` або `.games-postgres.env`; не використовуйте стандартні паролі чи локальну конфігурацію як налаштування виробничого середовища.
