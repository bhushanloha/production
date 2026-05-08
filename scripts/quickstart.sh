#!/bin/bash
# Quick start script for E-Commerce API

set -e

echo "🚀 E-Commerce API - Quick Start"
echo "================================"

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 not found. Please install Python 3.12+"
    exit 1
fi

# Check Docker
if ! command -v docker &> /dev/null; then
    echo "ℹ️  Docker not found. Continuing with local setup..."
    LOCAL_SETUP=true
else
    read -p "Use Docker? (y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        DOCKER_SETUP=true
    else
        LOCAL_SETUP=true
    fi
fi

if [[ $DOCKER_SETUP == true ]]; then
    echo "\n📦 Docker Setup"
    echo "==============="
    
    # Create .env if not exists
    if [ ! -f .env ]; then
        cp .env.example .env
        echo "✓ Created .env file (edit with your settings)"
    fi
    
    # Build and start
    echo "Building Docker images..."
    docker-compose build
    
    echo "Starting services..."
    docker-compose up -d
    
    echo "Running migrations..."
    docker-compose exec web python manage.py migrate
    
    echo "Creating superuser..."
    docker-compose exec web python manage.py createsuperuser
    
    echo "Loading sample data..."
    docker-compose exec web python manage.py shell < scripts/seed_data.py
    
    echo "\n✅ Setup complete!"
    echo "📍 API: http://localhost:8000/api/"
    echo "📍 Admin: http://localhost:8000/admin/"
    echo "📍 Docs: http://localhost:8000/api/docs/"
    
else
    echo "\n🐍 Local Python Setup"
    echo "====================="
    
    # Create virtual environment
    if [ ! -d venv ]; then
        echo "Creating virtual environment..."
        python3 -m venv venv
    fi
    
    # Activate venv
    source venv/bin/activate
    
    # Install dependencies
    echo "Installing dependencies..."
    pip install --upgrade pip
    pip install -r requirements.txt
    
    # Create .env
    if [ ! -f .env ]; then
        cp .env.example .env
        echo "✓ Created .env file (update database settings)"
    fi
    
    # Run migrations
    echo "Running migrations..."
    python manage.py migrate
    
    # Create superuser
    echo "Creating superuser..."
    python manage.py createsuperuser
    
    # Load sample data
    echo "Loading sample data..."
    python manage.py shell < scripts/seed_data.py
    
    echo "\n✅ Setup complete!"
    echo "🏃 Start server: python manage.py runserver"
    echo "📍 API: http://localhost:8000/api/"
    echo "📍 Admin: http://localhost:8000/admin/"
    echo "📍 Docs: http://localhost:8000/api/docs/"
fi

echo ""
