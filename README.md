# TradingApp

A Django REST Framework application for managing trading portfolios, financial instruments, positions, transactions and trades.

## Technologies

- Python
- Django 6.1.4
- Django REST Framework
- PostgreSQL
- JWT Authentication
- drf-spectacular (OpenAPI, Swagger UI and ReDoc)

## Features

- User authentication
- Portfolio management
- Financial instruments management
- Deposits and withdrawals
- Trading positions
- Trade creation and closing
- Realized and unrealized Profit/Loss calculations
- Portfolio balance and equity summary
- API documentation

## Project Structure

- `accounts` – user authentication
- `instruments` – financial instruments
- `portfolios` – portfolio management and summary
- `positions` – open trading positions
- `trading` – trade management and Profit/Loss calculations
- `transactions` – deposits and withdrawals

## Installation

Clone the repository:

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd TradingApp
```

Create and activate a virtual environment:

```bash
python -m venv venv
```

Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Database Configuration

Configure the database connection in `TradingApp/settings.py`.

The project uses PostgreSQL.

## Database Migrations

```bash
python manage.py migrate
```

## Run the Development Server

```bash
python manage.py runserver
```

## API Endpoints

| Endpoint | Description |
|---|---|
| `/auth/` | Authentication |
| `/api/portfolios/` | Portfolio API |
| `/api/trades/` | Trading API |
| `/api/schema/` | OpenAPI schema |
| `/api/schema/swagger-ui/` | Swagger UI |
| `/api/schema/redoc/` | ReDoc |
| `/admin/` | Django Admin |

## API Documentation

After starting the development server, open:

- Swagger: `http://127.0.0.1:8000/api/schema/swagger-ui/`
- ReDoc: `http://127.0.0.1:8000/api/schema/redoc/`

## License

This project was developed as a personal educational project.


## Portfolio Snapshots

TradingApp supports daily portfolio snapshots to track historical portfolio performance.

Each snapshot stores:
- Initial balance
- Deposits and withdrawals
- Realized profit/loss
- Unrealized profit/loss
- Balance
- Equity

### Create Portfolio Snapshots

Snapshots can be generated manually using the Django management command:

```bash
python manage.py create_portfolio_snapshots
```

The command:
- Processes all active portfolios.
- Uses the portfolio summary service to calculate financial values.
- Creates one snapshot per portfolio per day.
- Prevents duplicate snapshots for the same portfolio and date.

### Automated Execution

The management command can be scheduled to run daily.

For local development, it can be executed using Windows Task Scheduler.

For production deployment, it can be scheduled using Linux Cron or Celery Beat.

## Running Tests

To run all automated tests:

```bash
python manage.py test
```

To run tests for a specific application:

```bash
python manage.py test core
python manage.py test trading
python manage.py test portfolios
```

Django automatically creates a temporary test database and destroys it after the tests finish.


