# WAPTP - Web Application Penetration Testing Platform

An advanced autonomous bug bounty hunting platform with AI-powered triage, modular architecture, and automated report generation.

## Architecture

```
/home/aayan/Workspace/
├── waptp-shared/          # Shared schemas, contracts, protobuf
├── waptp-core/            # FastAPI backend, Celery workers, AI triage
├── waptp-frontend/        # Next.js dashboard
├── waptp-modules/         # Containerized external scanners
└── docker-compose.yml     # Root orchestration
```

## Quick Start

### Prerequisites
- Docker & Docker Compose
- Git

### 1. Clone and Setup

```bash
cd /home/aayan/Workspace
```

### 2. Configure Environment

Create `.env` file:
```bash
# AI Configuration
AI_PROVIDER=local  # local, openai, anthropic
OPENAI_API_KEY=sk-...  # Optional
ANTHROPIC_API_KEY=sk-...  # Optional

# Database
DATABASE_URL=postgresql+asyncpg://waptp:waptp_secret@postgres:5432/waptp

# Redis
REDIS_URL=redis://redis:6379/0
```

### 3. Start Services

```bash
docker-compose up -d
```

### 4. Initialize Database

```bash
docker-compose exec api python -c "from app.database import init_db; import asyncio; asyncio.run(init_db())"
```

### 5. Pull Ollama Model (for local AI)

```bash
docker-compose exec ollama ollama pull llama2
```

### 6. Access the Platform

- **Frontend**: http://localhost:3000
- **API Docs**: http://localhost:8000/docs
- **API**: http://localhost:8000

## Features

### Core Modules (Built-in)
- **XSS Scanner**: Detects reflected XSS with safe exploitation verification
- **SQLi Scanner**: Error-based and time-based SQL injection detection

### AI Triage
- Local LLM support (Ollama)
- Cloud API support (OpenAI, Anthropic)
- Real-time + batch analysis
- False positive detection
- Severity suggestion

### POC Generation
- Automatic curl command generation
- Python reproduction scripts
- Request/response capture
- Safe exploitation verification

## API Usage

### Create Target
```bash
curl -X POST http://localhost:8000/api/v1/targets \
  -H "Content-Type: application/json" \
  -d '{
    "url": "https://example.com",
    "name": "Example Target",
    "scope_include": ["https://example.com"],
    "rate_limit": 10
  }'
```

### Start Scan
```bash
curl -X POST http://localhost:8000/api/v1/scans \
  -H "Content-Type: application/json" \
  -d '{
    "target_id": "<target-id>",
    "modules": ["xss", "sqli"],
    "config": {
      "enable_exploitation": true,
      "rate_limit": 5
    }
  }'
```

### Get Findings
```bash
curl http://localhost:8000/api/v1/scans/<scan-id>/findings
```

### AI Triage Finding
```bash
curl -X POST http://localhost:8000/api/v1/findings/<finding-id>/triage
```

## Module Development

### Creating a New Core Module

1. Create file in `waptp-core/app/modules/`
2. Inherit from base scanner interface
3. Register in `waptp-core/app/tasks.py`

Example:
```python
class MyScanner:
    def __init__(self):
        self.name = "my-scanner"
        self.owasp_categories = ["A01:2021-BrokenAccessControl"]
    
    async def scan(self, target, config):
        findings = []
        # Your scanning logic
        return findings
```

### Creating External Module

See `waptp-modules/` directory for containerized module examples.

## Roadmap

- [ ] Additional OWASP Top 10 modules
- [ ] API security testing (OpenAPI/Swagger)
- [ ] Authenticated scanning
- [ ] Report generation (PDF, HTML)
- [ ] Webhook notifications
- [ ] CI/CD integration
- [ ] Distributed scanning

## Security Notes

- Always ensure you have **explicit authorization** before scanning
- The platform includes scope validation and rate limiting
- Safe exploitation mode prevents harmful attacks
- All findings include evidence and reproduction steps

## License

MIT License - For educational and authorized security testing only.
