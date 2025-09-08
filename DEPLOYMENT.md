# 🚀 Instagram Ad Generation - Deployment Guide

This guide provides step-by-step instructions for deploying the Instagram Ad Generation system using Docker.

## 📋 Prerequisites

- **Docker**: Version 20.10 or later
- **Docker Compose**: Version 2.0 or later
- **Google Gemini API Key**: Required for AI-powered features (market analysis, competitive intelligence, ad generation)
- **LangSmith API Key**: Optional, for observability and debugging

## 🏗️ Quick Deploy (Automated)

The easiest way to deploy is using the automated setup script:

```bash
# Make script executable (if not already)
chmod +x setup-and-deploy.sh

# Run the automated deployment
./setup-and-deploy.sh
```

The script will:
- ✅ Check Docker installation and requirements
- ✅ Prompt for API keys securely
- ✅ Create environment configuration
- ✅ Build Docker images
- ✅ Start all services
- ✅ Verify deployment success

## 🎯 Manual Deployment

If you prefer manual setup:

### 1. Environment Setup

```bash
# Copy environment template
cp .env.example .env

# Edit .env with your API keys
nano .env
```

Required environment variables:
```bash
GOOGLE_API_KEY=your_gemini_api_key_here
LANGSMITH_API_KEY=your_langsmith_api_key_here  # Optional
```

### 2. Build and Deploy

```bash
# Build Docker images
docker-compose build

# Start services
docker-compose up -d

# Check status
docker-compose ps
```

## 🌐 Access Your Application

Once deployed, access your application at:
- **Frontend & API**: http://localhost:8123
- **API Documentation**: http://localhost:8123/docs

## 📊 Service Architecture

The deployment includes:

```
Frontend (React) + Backend (FastAPI)
    ├── Port: 8123
    ├── Health checks: Automatic
    └── Auto-restart: Enabled

PostgreSQL Database
    ├── Port: 5433 (external)
    └── Persistent storage: Enabled

Redis Cache
    ├── Port: 6379 (internal)
    └── In-memory caching: Enabled
```

## 🔧 Management Commands

### Basic Operations
```bash
# Check service status
docker-compose ps

# View all logs
docker-compose logs -f

# View API logs only
docker-compose logs -f langgraph-api

# Stop all services
docker-compose down

# Restart API service
docker-compose restart langgraph-api
```

### File Management
```bash
# View uploaded files
ls -la temp/uploads/

# View exported files
ls -la temp/exports/

# Monitor disk usage
docker system df
```

### Resource Monitoring
```bash
# Monitor container resources
docker stats

# Check container health
docker-compose ps

# View detailed logs
docker-compose logs langgraph-api | tail -50
```

## 🛠️ Troubleshooting

### Common Issues

**1. Port 8123 already in use**
```bash
# Find process using port
lsof -i :8123

# Change port in docker-compose.yml
ports:
  - "8124:8000"  # Change 8123 to available port
```

**2. API key issues**
```bash
# Check environment variables
docker-compose exec langgraph-api env | grep API

# Update .env and restart
nano .env
docker-compose up -d
```

**3. Build failures**
```bash
# Clean build
docker-compose build --no-cache

# Check build logs
docker-compose build --progress=plain
```

**4. Database connection issues**
```bash
# Check database logs
docker-compose logs langgraph-postgres

# Reset database
docker-compose down -v
docker-compose up -d
```

### Health Checks

```bash
# Manual health check
curl -f http://localhost:8123/docs

# Check all container health
docker-compose ps

# Restart unhealthy services
docker-compose restart
```

## 🔒 Security Considerations

- **API Keys**: Store securely in `.env` file
- **File Uploads**: Limited to 10MB per file
- **Network**: Services communicate internally
- **Logs**: Monitor for sensitive data exposure

## 📈 Performance Optimization

### Resource Allocation
```yaml
# In docker-compose.yml, adjust as needed
services:
  langgraph-api:
    deploy:
      resources:
        limits:
          memory: 2G
          cpus: '1.0'
```

### Scaling
```bash
# Scale API service
docker-compose up -d --scale langgraph-api=3

# Add more workers
docker-compose up -d --scale langgraph-redis=2
```

## 🔄 Updates and Maintenance

### Update Deployment
```bash
# Pull latest changes
git pull

# Rebuild and restart
docker-compose build --no-cache
docker-compose up -d

# Clean up old images
docker image prune -f
```

### Backup
```bash
# Backup database
docker-compose exec langgraph-postgres pg_dump -U postgres postgres > backup.sql

# Backup uploads
cp -r temp/uploads/ backup/uploads/
```

## 📞 Support

For issues:
1. Check logs: `docker-compose logs -f langgraph-api`
2. Verify environment: `docker-compose exec langgraph-api env`
3. Test API: `curl http://localhost:8123/docs`
4. Review documentation: `docs/docker-setup.md`

## 🎯 Production Deployment

For production environments:
- Use external databases (AWS RDS, etc.)
- Configure SSL certificates
- Set up monitoring (Prometheus, Grafana)
- Configure load balancers
- Set up CI/CD pipelines
- Configure backup strategies

---

**🎉 Happy Deploying!**

Your Instagram Ad Generation system is now ready to create amazing AI-powered advertisements! 🎨✨
