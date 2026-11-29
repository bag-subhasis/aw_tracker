from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from prometheus_fastapi_instrumentator import Instrumentator
import logging
import asyncio

from config.settings import settings
from config.logging import setup_logging
from core.exceptions import setup_exception_handlers
from apps.users.urls import router as users_router


# Setup logging
setup_logging()
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    debug=settings.DEBUG,
    description="Time tracking and productivity monitoring API"
)

# Initialize Prometheus metrics
instrumentator = Instrumentator()
instrumentator.instrument(app).expose(app)

# Setup exception handlers
setup_exception_handlers(app)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(users_router, prefix="/api/v1/users", tags=["Users"])

@app.get("/")
async def root():
    return {
        "message": f"{settings.APP_NAME} is running!",
        "version": settings.APP_VERSION,
        "environment": settings.ENVIRONMENT
    }

@app.get("/health")
async def health_check():
    """Comprehensive health check with detailed diagnostics"""
    
    from config.database import check_database_health, check_database_health_sync
    import redis
    
    health_status = {
        "status": "healthy",
        "version": settings.APP_VERSION,
        "environment": settings.ENVIRONMENT,
        "checks": {}
    }
    
    # Database health check
    try:
        logger.info("Starting database health check...")
        db_healthy = await check_database_health()
        health_status["checks"]["database"] = {
            "status": "connected" if db_healthy else "disconnected",
            "async_connection": db_healthy
        }
        
        # Also try sync connection for comparison
        sync_healthy = check_database_health_sync()
        health_status["checks"]["database"]["sync_connection"] = sync_healthy
        
        if not db_healthy:
            health_status["status"] = "unhealthy"
            
    except Exception as e:
        logger.error(f"Database health check error: {e}")
        health_status["checks"]["database"] = {
            "status": "error",
            "error": str(e)
        }
        health_status["status"] = "unhealthy"
    
    # Redis health check
    try:
        r = redis.Redis.from_url(settings.REDIS_URL)
        redis_ping = r.ping()
        health_status["checks"]["redis"] = {
            "status": "connected" if redis_ping else "disconnected"
        }
    except Exception as e:
        logger.error(f"Redis health check error: {e}")
        health_status["checks"]["redis"] = {
            "status": "disconnected",
            "error": str(e)
        }
    
    # Overall status
    all_healthy = all(
        check.get("status") in ["connected", "healthy"] 
        for check in health_status["checks"].values()
    )
    
    if not all_healthy:
        health_status["status"] = "unhealthy"
    
    return health_status

@app.get("/health/simple")
async def simple_health_check():
    """Simple health check without dependencies"""
    return {
        "status": "healthy",
        "message": "API is running",
        "version": settings.APP_VERSION
    }