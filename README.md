# TradingApp

A Django REST Framework application for managing trading portfolios, financial instruments, positions, transactions and trades.

TradingApp is designed to run locally, using the computational resources of the machine on which it is installed. The current project does not include cloud hosting or production deployment.

## Project Goals

The main objectives are:

- Local execution and processing.
- Efficient use of local CPU and memory resources.
- Local PostgreSQL database for persistent storage.
- Redis caching for market data.
- Integration with external financial market data providers.
- Automated financial calculations and portfolio performance tracking.
- Secure API access with JWT authentication and role-based permissions.

## Technologies

- Python
- Django 6.1.4
- Django REST Framework
- PostgreSQL
- JWT Authentication (Simple JWT)
- drf-spectacular (OpenAPI, Swagger UI and ReDoc)
- Redis for market price caching
- Twelve Data API
- Finnhub API
- Django Filters

## Features

- User authentication and role-based access control.
- Portfolio management.
- Financial instruments management.
- Deposits and withdrawals.
- Trading positions management.
- Trade creation, modification and closing.
- Realized and unrealized Profit/Loss calculations.
- Portfolio balance and equity calculations.
- Portfolio performance snapshots.
- External market data integration using Twelve Data and Finnhub.
- Redis caching for market prices with configurable TTL.
- API documentation (Swagger / OpenAPI).
- Request logging middleware with HTTP status-based log levels.
- Health check API endpoint.
- Database backup and restore using Django fixtures.
- Custom Django management commands.
- Automated tests for core functionality, permissions and market data caching.

## Project Structure

- `accounts` – user authentication and permissions.
- `core` – core functionality, health check endpoint and custom management commands.
- `instruments` – financial instruments and external market data integration.
- `portfolios` – portfolio management, financial summaries and snapshots.
- `positions` – open trading positions and unrealized P&L.
- `trading` – trade management and realized P&L calculations.
- `transactions` – deposits and withdrawals.
- `middleware` – custom request logging middleware.

## Installation

### Prerequisites

- Python 3.14
- PostgreSQL
- Redis
- Git

### Clone the repository

```bash
git clone https://github.com/jordankageorgieva/TradingApp
cd TradingApp
```

### Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

### Install dependencies

```bash
pip install -r requirements.txt
```

## Environment Configuration

Copy the example environment file and create your local configuration:

```powershell
Copy-Item .env.example .env

Example:

```env
# External market data providers
FINNHUB_API_KEY=your_finnhub_api_key
```

Keep API credentials private. Never commit the `.env` file to Git.

The application loads environment variables using `python-dotenv`.

PostgreSQL connection settings are configured in `TradingApp/settings.py`.

## Database Configuration

TradingApp uses PostgreSQL as its primary database.

Configure the database connection in:

```text
TradingApp/settings.py
```

Create the database and ensure that PostgreSQL is running before starting the application.

### Apply database migrations

```bash
python manage.py migrate
```

## Redis Configuration

Redis is used for caching external market prices.

The application uses a configurable cache time-to-live (TTL) to avoid unnecessary external API requests.

Ensure that the local Redis service is running before using market data functionality.

## Running the Application

Start the local Django development server:

```bash
python manage.py runserver
```

The application is available locally at:

```text
http://127.0.0.1:8000/
```

## API Documentation

After starting the server, access the API documentation:

- Swagger UI: http://127.0.0.1:8000/api/schema/swagger-ui/
- ReDoc: http://127.0.0.1:8000/api/schema/redoc/
- OpenAPI Schema: http://127.0.0.1:8000/api/schema/

## API Endpoints

| Endpoint | Description |
|---|---|
| `/auth/` | User authentication |
| `/auth/users/` | User management |
| `/api/portfolios/` | Portfolio management |
| `/api/portfolios/<id>/summary/` | Portfolio financial summary |
| `/api/trades/` | Trade management |
| `/api/positions/` | Trading positions |
| `/api/transactions/` | Deposits and withdrawals |
| `/api/market-data/` | Market data retrieval |
| `/api/health/` | API health check |
| `/api/schema/` | OpenAPI schema |
| `/admin/` | Django Admin |

All protected API endpoints require authentication.

## Portfolio Snapshots

TradingApp supports daily portfolio snapshots to track historical financial performance.

Each snapshot stores:

- Initial balance.
- Deposits and withdrawals.
- Realized Profit/Loss.
- Unrealized Profit/Loss.
- Balance.
- Equity.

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

The command can be executed manually or scheduled locally using Windows Task Scheduler.

No dedicated background task queue, such as Celery, is currently implemented.

## Running Tests

Run all automated tests:

```bash
python manage.py test
```

Run tests for individual applications:

```bash
python manage.py test accounts
python manage.py test core
python manage.py test portfolios
python manage.py test trading
python manage.py test positions
python manage.py test transactions
```

Django automatically creates a temporary test database and destroys it after the tests finish.

## Database Backup and Restore

TradingApp supports database export and restoration using Django fixtures.

### Export database data

```bash
python manage.py dumpdata --natural-foreign --natural-primary --indent 2 --exclude contenttypes --exclude auth.permission --exclude admin.logentry > data_backup.json
```

### Validate the backup

```bash
python -m json.tool data_backup.json
```

### Restore database data

```bash
python manage.py load_data
```

The custom `load_data` management command loads records from `data_backup.json` located in the project root.

**Note:** Restore fixtures into an empty or appropriately prepared database to avoid duplicate records. The backup includes application data and user records.

## Deployment

**No cloud or production deployment is currently implemented or planned for this project stage.**

TradingApp is designed to run locally, using the computational resources available on the host machine.

The current architecture focuses on:

- Local application execution.
- Local database storage using PostgreSQL.
- Local Redis caching.
- Direct integration with external market data APIs.
- Local processing and financial calculations.

The application is started using Django's development server.

## Background Tasks and Caching

- Django management commands for portfolio snapshots and database operations.
- Redis caching for external market data.
- Configurable cache TTL.
- No dedicated background task queue (e.g. Celery) implemented.

## Project URL

The application is currently available as a local development project.

There is no publicly accessible application URL because cloud deployment has not been implemented.

## License

This project was developed as a personal educational project.