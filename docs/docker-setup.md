# Docker Setup for Instagram Ad Generation Integration

This document outlines the Docker configuration for the enhanced Instagram Ad Generation system.

## Environment Variables

Create a `.env` file in the project root with the following variables:

```bash
# Required: Google Gemini API Key for AI-powered features
GEMINI_API_KEY=your_gemini_api_key_here

# Optional: LangSmith for observability and debugging
LANGSMITH_API_KEY=your_langsmith_api_key_here

# Instagram Ad Generation Configuration
MAX_UPLOAD_SIZE=10485760          # Maximum file upload size in bytes (10MB)
MAX_CONCURRENT_JOBS=10            # Maximum concurrent ad generation jobs
EXPORT_TIMEOUT=300                # Export timeout in seconds (5 minutes)
WEBSOCKET_ENABLED=true            # Enable real-time WebSocket updates
LOG_LEVEL=INFO                    # Logging level (DEBUG, INFO, WARNING, ERROR)
```

## Docker Configuration

### Updated docker-compose.yml Features

The enhanced docker-compose.yml includes:

- **Health Checks**: Automatic container health monitoring
- **Volume Mounts**: Persistent storage for uploads and exports
- **Environment Configuration**: Optimized settings for ad generation
- **Resource Management**: Proper restart policies and dependencies

### Key Enhancements

1. **System Dependencies**: Added image processing libraries (libjpeg, libpng, etc.)
2. **Directory Structure**: Automatic creation of upload/export directories
3. **Environment Variables**: Pre-configured settings for optimal performance
4. **Health Monitoring**: Container health checks and automatic restarts

## Building and Running

```bash
# Build the Docker image
docker-compose build

# Start all services
docker-compose up -d

# View logs
docker-compose logs -f langgraph-api

# Stop services
docker-compose down
```

## Service Configuration

### API Service (langgraph-api)
- **Port**: 8123 (maps to container port 8000)
- **Health Check**: Automatic monitoring every 30 seconds
- **Environment**: Optimized for concurrent ad generation jobs
- **Volumes**: Mounted directories for file storage

### Database Services
- **Redis**: In-memory storage for session management
- **PostgreSQL**: Persistent storage for job metadata

## Performance Optimization

The Docker configuration includes:

- **Memory Management**: Proper resource allocation
- **Concurrent Processing**: Support for multiple ad generation jobs
- **File Handling**: Optimized upload and export directories
- **Health Monitoring**: Automatic service recovery

## Troubleshooting

### Common Issues

1. **Port Conflicts**: Ensure port 8123 is available
2. **Memory Issues**: Monitor container resource usage
3. **File Permissions**: Check volume mount permissions
4. **API Keys**: Verify environment variables are loaded

### Monitoring Commands

```bash
# Check container status
docker-compose ps

# View resource usage
docker stats

# Check logs
docker-compose logs langgraph-api

# Restart specific service
docker-compose restart langgraph-api
```

## Production Deployment

For production deployment:

1. Use external database services (AWS RDS, etc.)
2. Configure proper SSL certificates
3. Set up monitoring and alerting
4. Configure backup strategies
5. Optimize resource limits based on usage patterns

## Security Considerations

- API keys stored securely in environment variables
- File upload size limits enforced
- Input validation on all endpoints
- Proper CORS configuration for production
- Regular security updates for base images
