# Money Tracker

![Tests](https://github.com/JarsH-Con/Money-tracker/actions/workflows/tests.yml/badge.svg)

A command-line income and expense tracker built with Python, SQLAlchemy and PostgreSQL.
Record transactions with the exact date and time of purchase, check your balance, and see reports on how much you earn and spend, and when you spend it.

## Screenshots

**Main menu**

<img width="800" alt="Main menu" src="https://github.com/user-attachments/assets/4441645a-2a20-4b8d-bda8-526286daf535" />



**View transactions logged in**

<img width="800" alt="View transactions" src="https://github.com/user-attachments/assets/b9cb1c55-be80-4bad-84fb-db75d2aa8253" />



**Period Report(month)**

<img width="800" alt="Period report" src="https://github.com/user-attachments/assets/051e494f-5dd2-4708-9e2d-072c30d43851" />



**Spending patterns**

<img width="800" alt="Spending patterns" src="https://github.com/user-attachments/assets/5722ff96-cf38-4769-baaf-173da9ff51b9" />



**pg Transaction table**

<img width="800" alt="pg Transaction table" src="https://github.com/user-attachments/assets/07389d30-f031-48e0-a4e2-8ebeda317bdd" />



## Features

- Track **income and expenses** in one place, with an all-time balance
- Record the **purchase date and time**, plus an automatic **logged-at** timestamp for every entry
- **Period reports:** today, this week, this month, last month, or custom dates, with totals per category
- **Monthly overview:** income, expenses and net for each month
- **Spending patterns:** how much you spend by time of day (morning, afternoon, evening, night) and by weekday
- **Input validation:** amounts, dates, times and transaction types are checked, and bad input is asked for again instead of crashing
- **Data-integrity rules in the database:** transaction type is limited to income or expense, amounts must be greater than zero, and the date column is indexed for fast reports

## Tech stack

- Python 3
- SQLAlchemy 2 (ORM)
- PostgreSQL
- psycopg 3 (database driver)
- python-dotenv (reads secrets from a `.env` file)

## Project structure

```
money-tracker/
    database.py        connection and session setup
    models.py          the Transaction table
    services.py        database logic: add, list, delete, totals, reports
    main.py            the command-line menu and input checks
    requirements.txt   Python dependencies
    .env.example       template for your database settings
```

The logic in `services.py` is kept separate from the menu in `main.py`, so the same functions can later power a web API.

## Setup

**1. Install the requirements**

- Python 3
- PostgreSQL (the installer also includes pgAdmin, a visual tool for the database)

**2. Get the code**

```
git clone https://github.com/JarsH-Con/money-tracker.git
cd money-tracker
```

**3. Create the database**

In pgAdmin (or `psql`), create an empty database named `money_tracker`.

Optional but recommended: create a dedicated user instead of using the `postgres` superuser. Run this in the Query Tool:

```sql
CREATE USER money_app WITH PASSWORD 'choose_a_strong_password';
ALTER DATABASE money_tracker OWNER TO money_app;
GRANT ALL ON SCHEMA public TO money_app;
```

**4. Create a virtual environment and install packages**

On Windows (PowerShell):

```
python -m venv venv
venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

On macOS or Linux:

```
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

**5. Add your database settings**

Copy `.env.example` to a new file named `.env` and fill in your details:

```
DATABASE_URL=postgresql+psycopg://money_app:your_password_here@localhost:5432/money_tracker
```

If your password contains special characters, encode them in this link: `@` becomes `%40`, `:` becomes `%3A`, `/` becomes `%2F` and `#` becomes `%23`. The `.env` file is ignored by Git and must never be uploaded.

**6. Run it**

```
python main.py
```

The `transactions` table is created automatically the first time you run the program.

## Usage

```
1. Add transaction
2. View transactions
3. Delete transaction
4. Balance (all time)
5. Report for a period
6. Monthly overview
7. Spending patterns
8. Quit
```

When adding a transaction you choose income or expense, then enter the amount, category, description, date (press Enter for today) and the time of purchase in 24-hour format (press Enter for now).

## What the time fields mean

| Column | Meaning |
|---|---|
| `transaction_date` | The day the money moved. It can be backdated. |
| `transaction_time` | The clock time of the purchase. It is empty for entries where the time is unknown. |
| `created_at` | The exact moment the entry was logged, set automatically by PostgreSQL and stored in UTC. |
| `updated_at` | Set automatically by PostgreSQL. It will start changing once an edit feature is added. |

## Design decisions

- **`Numeric` for money, not floats.** Floats can drift (0.1 + 0.2 gives 0.30000000000000004), so amounts use exact decimal types.
- **Exact moments stored in UTC.** `created_at` is stored as a timestamp with time zone and shown in local time, so it stays correct when the computer or time zone changes.
- **Rules live in the database too.** An enum and a check constraint reject invalid types and non-positive amounts even if the application code has a bug.
- **Secrets stay out of the code.** Connection details come from a `.env` file that is ignored by Git, with a safe `.env.example` template in the repo.

## Known limitations

- There is no edit feature yet, only add and delete.
- Tables are created with `create_all`, which does not change an existing table. Schema changes currently need manual SQL, and database migrations are on the roadmap.
- There are no automated tests yet.

## Roadmap

- [ ] Edit transactions
- [ ] Database migrations with Alembic
- [ ] Automated tests with pytest
- [ ] FastAPI web API on top of the same service layer
- [ ] Scheduled daily, weekly and monthly reports by email and Telegram

## Tested with

Python 3.12 and PostgreSQL 19 on Windows.
