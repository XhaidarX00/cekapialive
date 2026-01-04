# Uptime Monitor

A robust, asynchronous uptime monitoring service built with FastAPI. This application allows users to monitor the availability of services, utilizing PostgreSQL for persistence and efficient background scheduling.

## Features

- **Service Monitoring**: Schedule and run checks on your services to ensure they are online.
- **Asynchronous Architecture**: Built on top of FastAPI and asyncpg for high performance.
- **Background Tasks**: Uses APScheduler for reliable periodic monitoring tasks.
- **Database Migrations**: Integrated Yoyo migrations for database schema management.
- **Docker Ready**: Fully containerized setup for easy deployment.

## Tech Stack

- **Framework**: [FastAPI](https://fastapi.tiangolo.com/)
- **Database**: PostgreSQL (with [asyncpg](https://github.com/MagicStack/asyncpg))
- **Migrations**: [Yoyo Migrations](https://oleg-ilyin.github.io/yoyo-migrations/)
- **Scheduling**: [APScheduler](https://apscheduler.readthedocs.io/)
- **Server**: Uvicorn

## Project Structure

```
cekapi/
├── app/
│   ├── core/           # Configuration and core logic
│   ├── db/             # Database connection and helpers
│   ├── domains/        # Business logic domains (e.g., monitors)
│   └── static/         # Static assets
├── migrations/         # Database migration scripts
├── main.py             # Application entry point
├── Dockerfile          # Docker image definition
└── docker-compose.yml  # Docker services orchestration
```

## Getting Started

### Prerequisites

- [Docker](https://www.docker.com/) and [Docker Compose](https://docs.docker.com/compose/)

### Running with Docker (Recommended)

1.  **Build and Start Services**:
    ```bash
    docker-compose up --build
    ```

2.  **Access the Application**:
    - API Documentation (Swagger UI): [http://localhost:8000/docs](http://localhost:8000/docs)
    - Health Check: [http://localhost:8000/health](http://localhost:8000/health)

### Environment Variables

The application is configured using environment variables. These are set automatically in `docker-compose.yml` but can be correctly overridden.

| Variable | Description | Default |
|----------|-------------|---------|
| `SERVER_HOST` | Host to bind the server to | `localhost` |
| `SERVER_PORT` | Port to run the server on | `8000` |
| `SERVER_DEBUG` | Enable debug mode | `True` |
| `DATABASE_URL` | PostgreSQL connection URL | *(Required)* |
| `DATABASE_MIN_SIZE` | DB connection pool min size | `2` |
| `DATABASE_MAX_SIZE` | DB connection pool max size | `10` |

### Local Development (Manual Setup)

If you prefer to run locally without Docker:

1.  **Create a Virtual Environment**:
    ```bash
    python -m venv .venv
    source .venv/bin/activate  # On Windows: .venv\Scripts\activate
    ```

2.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

3.  **Set up Database**:
    Ensure you have a PostgreSQL instance running.

4.  **Run the Application**:
    ```bash
    # Set required env var
    export DATABASE_URL=postgresql://user:password@localhost:5432/uptime_db
    
    # Run
    uvicorn main:app --reload
    ```
