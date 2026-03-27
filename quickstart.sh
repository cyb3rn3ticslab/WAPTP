#!/bin/bash
# Quick Start Script for WAPTP
# Run this after logging out and back in (to apply docker group changes)

cd /home/aayan/Workspace

echo "Starting WAPTP Platform..."
docker-compose up -d

echo "Waiting for services to start..."
sleep 10

echo "Initializing database..."
docker-compose exec api python -c "
import asyncio
from app.database import init_db
asyncio.run(init_db())
print('Database initialized!')
"

echo ""
echo "========================================"
echo "WAPTP Platform is running!"
echo "========================================"
echo ""
echo "Dashboard:  http://localhost:3000"
echo "API Docs:   http://localhost:8000/docs"
echo "API:        http://localhost:8000"
echo ""
echo "Commands:"
echo "  View logs:  docker-compose logs -f"
echo "  Stop:       docker-compose down"
echo "  Restart:    docker-compose restart"
