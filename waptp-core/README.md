# WAPTP Core

Backend API, database models, orchestration engine, and Celery workers for the Web Application Penetration Testing Platform.

## Architecture

- **API**: FastAPI (async)
- **Database**: PostgreSQL (SQLAlchemy + Alembic)
- **Task Queue**: Celery + Redis
- **Workers**: Core scanning modules (XSS, SQLi) as Celery tasks
- **AI Triage**: Local (Ollama) + Cloud (OpenAI/Anthropic) switch

## Quick Start

```bash
# Start all services
docker-compose up -d

# Run migrations
docker-compose exec api alembic upgrade head

# Create initial data
docker-compose exec api python scripts/init_db.py
```

## API Endpoints

- `POST /api/v1/targets` - Create target
- `GET /api/v1/targets` - List targets
- `POST /api/v1/scans` - Start scan
- `GET /api/v1/scans/{id}` - Get scan status
- `GET /api/v1/scans/{id}/findings` - Get findings
- `POST /api/v1/findings/{id}/triage` - AI triage finding

## Module System

Core modules (XSS, SQLi) run as Celery workers. External modules communicate via gRPC.
