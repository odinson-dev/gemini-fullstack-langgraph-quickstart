#!/bin/bash

# Test script for Instagram Ad Generation Docker setup
# This script verifies that the Docker configuration works with our enhancements

set -e

echo "🚀 Testing Instagram Ad Generation Docker Setup"
echo "==============================================="

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to print status messages
print_status() {
    echo -e "${GREEN}✅ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

print_error() {
    echo -e "${RED}❌ $1${NC}"
}

# Check if Docker is installed and running
echo "Checking Docker installation..."
if ! command -v docker &> /dev/null; then
    print_error "Docker is not installed. Please install Docker first."
    exit 1
fi

if ! docker info &> /dev/null; then
    print_error "Docker is not running. Please start Docker service."
    exit 1
fi

print_status "Docker is installed and running"

# Check if docker-compose is available
echo "Checking Docker Compose..."
if ! command -v docker-compose &> /dev/null && ! docker compose version &> /dev/null; then
    print_error "Docker Compose is not available. Please install Docker Compose."
    exit 1
fi

print_status "Docker Compose is available"

# Check if required files exist
echo "Checking configuration files..."
required_files=("docker-compose.yml" "Dockerfile" "backend/pyproject.toml" "frontend/package.json")

for file in "${required_files[@]}"; do
    if [ ! -f "$file" ]; then
        print_error "Required file $file is missing"
        exit 1
    fi
done

print_status "All required configuration files are present"

# Check environment variables
echo "Checking environment setup..."
if [ ! -f ".env" ]; then
    print_warning ".env file not found. Creating template..."
    cat > .env << EOF
# Instagram Ad Generation Environment Configuration
GEMINI_API_KEY=your_gemini_api_key_here
LANGSMITH_API_KEY=your_langsmith_api_key_here
MAX_UPLOAD_SIZE=10485760
MAX_CONCURRENT_JOBS=10
EXPORT_TIMEOUT=300
WEBSOCKET_ENABLED=true
LOG_LEVEL=INFO
EOF
    print_warning "Please edit .env file with your actual API keys"
else
    print_status ".env file exists"
fi

# Validate docker-compose.yml syntax
echo "Validating Docker Compose configuration..."
if ! docker-compose config --quiet 2>/dev/null; then
    print_error "docker-compose.yml has invalid syntax"
    exit 1
fi

print_status "Docker Compose configuration is valid"

# Check if required Python dependencies are in pyproject.toml
echo "Checking Python dependencies..."
required_deps=("pillow" "aiohttp" "python-multipart" "beautifulsoup4")

for dep in "${required_deps[@]}"; do
    if ! grep -q "$dep" backend/pyproject.toml; then
        print_error "Required dependency $dep not found in pyproject.toml"
        exit 1
    fi
done

print_status "All required Python dependencies are configured"

# Check if required Node.js dependencies are in package.json
echo "Checking Node.js dependencies..."
required_node_deps=("@radix-ui/react-progress" "@radix-ui/react-slider" "@radix-ui/react-checkbox")

for dep in "${required_node_deps[@]}"; do
    if ! grep -q "$dep" frontend/package.json; then
        print_error "Required Node.js dependency $dep not found in package.json"
        exit 1
    fi
done

print_status "All required Node.js dependencies are configured"

# Test Docker build (optional - can be slow)
echo "Testing Docker build (this may take a few minutes)..."
read -p "Do you want to test the Docker build? (y/N): " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    if docker-compose build --no-cache; then
        print_status "Docker build completed successfully"
    else
        print_error "Docker build failed"
        exit 1
    fi
fi

echo ""
echo "🎉 Docker Setup Validation Complete!"
echo "==================================="
print_status "All checks passed! Your Docker setup is ready for Instagram Ad Generation."
echo ""
echo "Next steps:"
echo "1. Edit .env file with your actual API keys"
echo "2. Run: docker-compose up -d"
echo "3. Access the application at http://localhost:8123"
echo "4. Check logs with: docker-compose logs -f langgraph-api"
echo ""
echo "For production deployment, see docs/docker-setup.md for additional configuration options."
