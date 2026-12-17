# TradingApp

A Django REST Framework application for managing trading portfolios, financial instruments, positions, transactions and trades.

## Technologies

- Python
- Django 6.1.4
- Django REST Framework
- PostgreSQL
- JWT Authentication
- drf-spectacular (OpenAPI, Swagger UI and ReDoc)
- Redis for caching market prices
- Twelve Data API for external market data integration
- Finnhub API for external market data integration

## Features

- User authentication
- Portfolio management
- Financial instruments management
- Deposits and withdrawals
- Trading positions
- Trade creation and closing
- Realized and unrealized Profit/Loss calculations
- Portfolio balance and equity summary
- API documentation (Swagger / OpenAPI)
- Request logging middleware with HTTP status-based log levels
- Health check API endpoint
- Redis integration for market price caching with configurable TTL
- External market data integration using Twelve Data API
- Market price API endpoint
- Database backup and restore using Django fixtures
- Custom Django management command for loading database data
- Automated tests for core functionality and market price caching
- External market data integration using Twelve Data and Finnhub APIs
- Market price API endpoint
- Redis caching for market data with configurable TTL

## Project Structure

- `accounts` – user authentication
- `core` – core functionality, health check endpoint and custom management commands
- `instruments` – financial instruments and external market data integration
- `portfolios` – portfolio management and summary
- `positions` – open trading positions
- `trading` – trade management and Profit/Loss calculations
- `transactions` – deposits and withdrawals
- `middleware` – custom request logging middleware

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

| **Endpoint** | **Description** |
|---|---|
| `/auth/` | User authentication |
| `/api/portfolios/` | Portfolio management and summary |
| `/api/portfolios/<id>/performance/` | Portfolio performance and return metrics |
| `/api/trades/` | Trading API |
| `/api/market-data/` | Market data retrieval |
| `/api/schema/` | OpenAPI schema |
| `/api/schema/swagger-ui/` | Swagger UI |
| `/api/schema/redoc/` | ReDoc |
| `/api/health/` | API health check |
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

For production deployment, it can be scheduled using Linux Cron or another external scheduling service.

Background Tasks and Caching

Django management command for portfolio snapshots.

Redis caching for market data with configurable TTL.

No dedicated background task queue (e.g. Celery) implemented.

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

## Database Backup and Restore

The project includes a database export and loading mechanism using Django fixtures.

### Export database data

To export database records into a JSON fixture:

```bash
python manage.py dumpdata --natural-foreign --natural-primary --indent 2 --exclude contenttypes --exclude auth.permission --exclude admin.logentry > data_backup.json
```

### Validate the backup

```bash
python -m json.tool data_backup.json
```

### Load database data

To restore the exported data into the configured database:

```bash
python manage.py load_data
```

The custom `load_data` management command loads records from `data_backup.json` located in the project root.

**Note:** Load the fixture into an empty or appropriately prepared database to avoid duplicate records. The backup includes application data and user records.

### Background Tasks and Caching
- Django management command for portfolio snapshots.
- Redis caching for market data.
- No dedicated background task queue implemented.
