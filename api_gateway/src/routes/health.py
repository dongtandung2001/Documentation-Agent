"""Health check endpoints"""
from fastapi import APIRouter, status
from datetime import datetime
import grpc

from ..middleware.validator import HealthResponse, ServiceHealth
from ..grpc_clients import GRPCClientManager
from ..utils.logger import logger

router = APIRouter()


@router.get("/", response_model=HealthResponse)
async def health_check():
    """Basic health check endpoint"""
    return HealthResponse(
        status="healthy",
        version="1.0.0",
        timestamp=datetime.utcnow()
    )


@router.get("/detailed", response_model=HealthResponse)
async def detailed_health_check():
    """Detailed health check including backend services"""
    services = {}

    # Check gRPC services
    service_names = [
        "codebase_analysis",
        "document_generation",
        "database",
        "agentic_core"
    ]

    for service_name in service_names:
        try:
            channel = GRPCClientManager.get_channel(service_name)
            # Perform health check (simplified - actual implementation would use health proto)
            await channel.channel_ready()
            services[service_name] = "healthy"
        except Exception as e:
            logger.error(f"Health check failed for {service_name}: {e}")
            services[service_name] = "unhealthy"

    overall_status = "healthy" if all(
        s == "healthy" for s in services.values()
    ) else "degraded"

    return HealthResponse(
        status=overall_status,
        version="1.0.0",
        timestamp=datetime.utcnow(),
        services=services
    )


@router.get("/ready")
async def readiness_check():
    """Kubernetes readiness probe"""
    # Check if critical services are available
    try:
        # Verify gRPC clients are initialized
        GRPCClientManager.get_channel("database")
        return {"status": "ready"}
    except Exception as e:
        logger.error(f"Readiness check failed: {e}")
        return {"status": "not ready"}, status.HTTP_503_SERVICE_UNAVAILABLE


@router.get("/live")
async def liveness_check():
    """Kubernetes liveness probe"""
    return {"status": "alive"}
