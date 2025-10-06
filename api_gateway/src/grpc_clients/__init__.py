"""gRPC Client Manager for internal service communication"""
import grpc
from typing import Optional, Dict
from contextlib import asynccontextmanager

from ..config import settings
from ..utils.logger import logger


class GRPCClientManager:
    """Manages gRPC client connections to backend services"""

    _channels: Dict[str, grpc.aio.Channel] = {}
    _stubs: Dict[str, any] = {}

    @classmethod
    async def initialize(cls):
        """Initialize all gRPC client connections"""
        try:
            # Codebase Analysis Service
            cls._channels["codebase_analysis"] = grpc.aio.insecure_channel(
                f"{settings.CODEBASE_ANALYSIS_GRPC_HOST}:{settings.CODEBASE_ANALYSIS_GRPC_PORT}",
                options=[
                    ('grpc.keepalive_time_ms', 30000),
                    ('grpc.keepalive_timeout_ms', 10000),
                    ('grpc.keepalive_permit_without_calls', True),
                    ('grpc.http2.max_pings_without_data', 0),
                ]
            )

            # Document Generation Service
            cls._channels["document_generation"] = grpc.aio.insecure_channel(
                f"{settings.DOCUMENT_GENERATION_GRPC_HOST}:{settings.DOCUMENT_GENERATION_GRPC_PORT}",
                options=[
                    ('grpc.keepalive_time_ms', 30000),
                    ('grpc.keepalive_timeout_ms', 10000),
                ]
            )

            # Database Service
            cls._channels["database"] = grpc.aio.insecure_channel(
                f"{settings.DATABASE_SERVICE_GRPC_HOST}:{settings.DATABASE_SERVICE_GRPC_PORT}",
                options=[
                    ('grpc.keepalive_time_ms', 30000),
                    ('grpc.keepalive_timeout_ms', 10000),
                ]
            )

            # Agentic Core Service
            cls._channels["agentic_core"] = grpc.aio.insecure_channel(
                f"{settings.AGENTIC_CORE_GRPC_HOST}:{settings.AGENTIC_CORE_GRPC_PORT}",
                options=[
                    ('grpc.keepalive_time_ms', 30000),
                    ('grpc.keepalive_timeout_ms', 10000),
                ]
            )

            logger.info("gRPC channels initialized successfully")

            # TODO: Initialize stubs once protobuf definitions are ready
            # from ..proto import codebase_analysis_pb2_grpc, document_generation_pb2_grpc
            # cls._stubs["codebase_analysis"] = codebase_analysis_pb2_grpc.CodebaseAnalysisStub(
            #     cls._channels["codebase_analysis"]
            # )

        except Exception as e:
            logger.error(f"Failed to initialize gRPC clients: {e}")
            raise

    @classmethod
    async def shutdown(cls):
        """Shutdown all gRPC connections"""
        for name, channel in cls._channels.items():
            await channel.close()
            logger.info(f"Closed gRPC channel: {name}")

        cls._channels.clear()
        cls._stubs.clear()

    @classmethod
    def get_channel(cls, service_name: str) -> grpc.aio.Channel:
        """Get a gRPC channel for a specific service"""
        if service_name not in cls._channels:
            raise ValueError(f"Unknown service: {service_name}")
        return cls._channels[service_name]

    @classmethod
    def get_stub(cls, service_name: str):
        """Get a gRPC stub for a specific service"""
        if service_name not in cls._stubs:
            raise ValueError(f"Stub not initialized for service: {service_name}")
        return cls._stubs[service_name]


@asynccontextmanager
async def get_grpc_client(service_name: str):
    """Context manager for getting a gRPC client with automatic cleanup"""
    try:
        stub = GRPCClientManager.get_stub(service_name)
        yield stub
    except Exception as e:
        logger.error(f"Error in gRPC client for {service_name}: {e}")
        raise
