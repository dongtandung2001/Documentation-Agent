"""
API Gateway - Entry point for the documentation generation system
Provides REST API for external clients and gRPC clients for internal services
"""
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn

from .config import settings
from .middleware.auth import AuthMiddleware
from .middleware.rate_limiter import RateLimiterMiddleware
from .middleware.logging import LoggingMiddleware
from .routes import health, auth, documents, chat, vector
from .utils.logger import logger
from .grpc_clients import GRPCClientManager


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifecycle management for the application"""
    # Startup
    logger.info("Starting API Gateway...")
    logger.info(f"Environment: {settings.ENVIRONMENT}")
    logger.info(f"Port: {settings.PORT}")

    # Initialize gRPC clients
    await GRPCClientManager.initialize()
    logger.info("gRPC clients initialized")

    yield

    # Shutdown
    logger.info("Shutting down API Gateway...")
    await GRPCClientManager.shutdown()
    logger.info("gRPC clients shut down")


app = FastAPI(
    title="Doc-Agent API Gateway",
    description="API Gateway for documentation generation system with RAG capabilities",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Custom middleware
app.add_middleware(LoggingMiddleware)
app.add_middleware(RateLimiterMiddleware)
app.add_middleware(AuthMiddleware)


# Exception handlers
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Global exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "Internal server error"}
    )


# Routes
app.include_router(health.router, prefix="/health", tags=["Health"])
app.include_router(auth.router, prefix="/api/auth", tags=["Authentication"])
app.include_router(documents.router, prefix="/api/documents", tags=["Documents"])
app.include_router(chat.router, prefix="/api/chat", tags=["Chat"])
app.include_router(vector.router, prefix="/api/vector", tags=["Vector"])


@app.get("/")
async def root():
    return {
        "service": "Doc-Agent API Gateway",
        "version": "1.0.0",
        "status": "running"
    }


if __name__ == "__main__":
    uvicorn.run(
        "src.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.ENVIRONMENT == "development",
        log_level=settings.LOG_LEVEL.lower()
    )
