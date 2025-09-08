# mypy: disable - error - code = "no-untyped-def,misc"
import pathlib
import sys
import os
from pathlib import Path
from fastapi import FastAPI, Response
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
import logging

# Configure logging
logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO"),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Suppress noisy Redis/CoreDis lock warnings
logging.getLogger('coredis').setLevel(logging.ERROR)
logging.getLogger('coredis.recipes.locks').setLevel(logging.ERROR)

# Ensure the agent package can be imported when loaded via file path
current_dir = Path(__file__).parent
if str(current_dir) not in sys.path:
    sys.path.insert(0, str(current_dir))

# Import routes using absolute imports for Docker compatibility
from agent.routes.ad_generation import router as ad_generation_router

# Define the FastAPI app with enhanced configuration
app = FastAPI(
    title="Instagram Ad Generation API - Enhanced",
    description="AI-powered Instagram ad generation with comprehensive market analysis, competitor intelligence, and trend forecasting",
    version="1.1.0",
    timeout=300,  # 5 minute timeout for long-running requests
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware with environment-based configuration
cors_origins = os.getenv("CORS_ORIGINS", "*")
if cors_origins == "*":
    allow_origins = ["*"]
else:
    allow_origins = [origin.strip() for origin in cors_origins.split(",")]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allow_origins,
    allow_credentials=os.getenv("SECURE_COOKIES", "false").lower() == "true",
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)

# Include routers
app.include_router(ad_generation_router)

# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint for monitoring."""
    return {
        "status": "healthy",
        "version": "1.1.0",
        "service": "Instagram Ad Generation API - Enhanced",
        "features": [
            "market_analysis",
            "competitor_intelligence",
            "trend_forecasting",
            "audience_insights",
            "risk_assessment",
            "performance_prediction"
        ]
    }

# Note: Startup/shutdown events are managed by LangGraph
# Removed @app.on_event decorators to avoid conflicts with LangGraph's lifecycle management


def create_frontend_router(build_dir="../frontend/dist"):
    """Creates a router to serve the React frontend with enhanced error handling.

    Args:
        build_dir: Path to the React build directory relative to this file.

    Returns:
        A Starlette application serving the frontend.
    """
    build_path = pathlib.Path(__file__).parent.parent.parent / build_dir

    if not build_path.is_dir() or not (build_path / "index.html").is_file():
        logger.warning(
            f"Frontend build directory not found or incomplete at {build_path}. "
            "Serving basic frontend placeholder."
        )
        # Return a dummy router if build isn't ready
        from starlette.routing import Route

        async def dummy_frontend(request):
            return Response(
                "Frontend not built. Run 'npm run build' in the frontend directory.\n\n"
                "API is running at /docs for testing.",
                media_type="text/plain",
                status_code=503,
            )

        return Route("/{path:path}", endpoint=dummy_frontend)

    logger.info(f"Serving frontend from: {build_path}")
    return StaticFiles(directory=build_path, html=True)


# Mount the frontend under /app to not conflict with the LangGraph API routes
app.mount(
    "/app",
    create_frontend_router(),
    name="frontend",
)
