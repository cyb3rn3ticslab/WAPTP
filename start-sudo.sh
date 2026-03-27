#!/bin/bash
# Start WAPTP with sudo workaround

cd /home/aayan/Workspace

echo "Starting WAPTP Platform with sudo..."
sudo docker-compose up -d

echo "Waiting for services..."
sleep 10

echo "Initializing database..."
sudo docker-compose exec -T api python -c "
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
sudo docker-compose ps
