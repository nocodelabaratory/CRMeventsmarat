#!/bin/bash
set -e

# Run database migrations
alembic upgrade head

# Initialize database with sample data (optional, only on first deploy)
# python scripts/init_db.py

# Start the application
uvicorn app.main:app --host 0.0.0.0 --port $PORT
