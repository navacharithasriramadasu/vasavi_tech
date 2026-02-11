#!/bin/bash

# Intelligent Land Registry System (ILRS) Setup Script
# For Indian State Government Deployment

set -e

echo "🚀 Setting up Intelligent Land Registry System (ILRS)..."

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker not found. Please install Docker first."
    exit 1
fi

# Check if Docker Compose is installed
if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose not found. Please install Docker Compose first."
    exit 1
fi

# Create necessary directories
echo "📁 Creating directories..."
mkdir -p logs
mkdir -p media/documents
mkdir -p media/land_documents
mkdir -p static
mkdir -p models/ocr
mkdir -p models/fraud_detection
mkdir -p static/css
mkdir -p static/js

echo "✅ Directories created successfully."

# Check if .env file exists
if [ ! -f .env ]; then
    echo "� Copying .env.example to .env..."
    cp .env.example .env
    echo "✅ .env file created. Please update it with your actual configuration."
fi

# Build Docker images
echo "🐦 Building Docker images..."
docker-compose build

# Start services
echo "🚀 Starting ILRS services..."
docker-compose up -d

echo "� ILRS is now running!"
echo ""
echo "� Access the application at: http://localhost:8000"
echo "� Admin interface: http://localhost:8000/admin/"
echo ""
echo "� API documentation: http://localhost:8000/api/"
echo ""
echo "� Health check: http://localhost:8000/health/"
echo ""
echo ""
echo "� For development, use:"
echo "  python manage.py runserver"
echo "  celery -A ilrs.celery worker -l info"
echo ""
echo "  python manage.py shell"
echo ""
echo ""
echo "� For production deployment:"
echo "  docker-compose -f -d"
echo ""
echo ""

echo "� Setup complete!"
