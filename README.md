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

## Запуск

Потрібні Docker Compose та запущений Docker Desktop. Створи локальний `.env` зі зразка:

```powershell
Copy-Item .env.example .env
```

Заповни в `.env` усі значення `PASTE_...` і `REPLACE_...`. Для `FERNET_KEY` згенеруй ключ командою з коментаря в `.env.example`. Не додавай `.env` до Git і не видаляй його, якщо в Docker volumes уже є дані.

Збери образ Airflow та запусти сервіси:

```powershell
docker compose up -d --build
```

Бібліотеки парсера перелічені в кореневому `requirements.txt`; Dockerfile встановить їх в образ Airflow із сумісними обмеженнями версій. Окремо встановлювати їх у Windows Python для DAG не потрібно. Для запуску парсера без Docker встанови залежності локально командою `python -m pip install -r requirements.txt`.

Перевірити стан контейнерів:

```powershell
docker compose ps
```

Airflow доступний за адресою [http://localhost:8080](http://localhost:8080). Ім'я та пароль першого локального користувача задаються у `.env` змінними `AIRFLOW_ADMIN_USERNAME` і `AIRFLOW_ADMIN_PASSWORD`.

Щоб зупинити сервіси, зберігши дані у Docker volumes:

```powershell
docker compose stop
```

Щоб знову запустити зупинені сервіси:

```powershell
docker compose start
```

## Створення таблиці ігор

Після першого запуску контейнерів створи таблицю командою з кореня проєкту в PowerShell:

```powershell
Get-Content -Raw .\sql\001_create_games.sql | docker compose exec -T games-postgres psql -U games -d epic_games
```

## Підключення Airflow до PostgreSQL з іграми

Для Airflow автоматично налаштовується Connection із такими параметрами:

| Поле | Значення |
|---|---|
| Connection ID | `games_postgres` |
| Connection Type | `Postgres` |
| Host | `games-postgres` |
| Database | `epic_games` |
| Login | `games` |
| Password | значення `GAMES_POSTGRES_PASSWORD` із локального `.env` |
| Port | `5432` |

Connection `games_postgres` автоматично формується з `.env` для Airflow через Compose. Його не потрібно створювати вручну в UI; env-з'єднання може не відображатися у списку **Admin → Connections**. Пароль бази зберігається у `.env` в одному місці.

Для підключення клієнта баз даних на комп'ютері використовуйте `localhost:5433`, базу `epic_games`, користувача `games` і той самий пароль.
В середині мережі Compose контейнери мають підключатися за адресою `games-postgres:5432`.

## DAG і розклад

DAG `epic_free_games` складається з двох задач:

1. `parse_games` запускає `dags/epic-games-parser/airflow_export.py`, який викликає асинхронний парсер і повертає JSON через XCom.
2. `save_games` читає `sql/002_insert_games.sql`, передає параметри через psycopg і записує ігри в PostgreSQL.

Розклад — **щочетверга о 20:00 за київським часом**. Для негайного запуску відкрийте DAG у Airflow UI та натисніть **Trigger**. Новий DAG за замовчуванням може бути призупинений; увімкніть перемикач DAG у UI, щоб Airflow запускав його за розкладом.

SQL-файл `002_insert_games.sql` містить `%s` як параметри запиту psycopg. Його призначено для виконання з Python-коду DAG; не запускайте цей файл окремо в SQL-консолі без значень параметрів.
