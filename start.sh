#!/bin/bash
# WAPTP Startup Script

echo "Starting WAPTP Platform..."
echo ""

# Check if running with sudo
if [ "$EUID" -ne 0 ]; then 
    echo "Please run with sudo: sudo ./start.sh"
    exit 1
fi

cd /home/aayan/Workspace

# Start services
echo "Starting Docker services..."
docker-compose up -d

# Wait for database
echo "Waiting for PostgreSQL..."
sleep 5

# Initialize database
echo "Initializing database..."
docker-compose exec -T api python -c "
import asyncio
from app.database import init_db
asyncio.run(init_db())
print('Database initialized!')
"

# Check status
echo ""
echo "Services status:"
docker-compose ps

echo ""
echo "==================================="
echo "WAPTP Platform is running!"
echo "==================================="
echo ""
echo "Frontend: http://localhost:3000"
echo "API Docs: http://localhost:8000/docs"
echo "API:      http://localhost:8000"
echo ""
echo "To stop: docker-compose down"
echo "To view logs: docker-compose logs -f"
