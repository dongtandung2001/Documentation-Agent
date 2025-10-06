"""Vector database endpoints"""
from fastapi import APIRouter, HTTPException, status, Request
from typing import List

from ..middleware.validator import (
    VectorSearchRequest,
    VectorUpsertRequest,
    BaseResponse
)
from ..grpc_clients import GRPCClientManager
from ..utils.logger import logger

router = APIRouter()


@router.post("/search", response_model=BaseResponse)
async def vector_search(request_data: VectorSearchRequest, request: Request):
    """
    Semantic search using vector similarity

    Calls Agentic Core for vector search via gRPC
    """
    user_id = request.state.user_id

    try:
        # TODO: Call Agentic Core Service (which interfaces with Vector DB) via gRPC
        # async with get_grpc_client("agentic_core") as client:
        #     results = await client.VectorSearch(
        #         project_id=request_data.project_id,
        #         query=request_data.query,
        #         top_k=request_data.top_k,
        #         filters=request_data.filters,
        #         user_id=user_id
        #     )

        logger.info(
            f"Vector search performed",
            user_id=user_id,
            project_id=request_data.project_id,
            top_k=request_data.top_k
        )

        # Placeholder response
        return BaseResponse(
            success=True,
            message="Search completed",
            data={
                "query": request_data.query,
                "results": [
                    {
                        "id": "vec_123",
                        "score": 0.92,
                        "metadata": {
                            "file_path": "src/utils/helper.py",
                            "function_name": "process_data",
                            "line_number": 45
                        },
                        "content": "def process_data(input_data): ..."
                    },
                    {
                        "id": "vec_456",
                        "score": 0.87,
                        "metadata": {
                            "file_path": "src/core/processor.py",
                            "function_name": "transform",
                            "line_number": 120
                        },
                        "content": "async def transform(data, options): ..."
                    }
                ]
            }
        )

    except Exception as e:
        logger.error(f"Vector search failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Vector search failed"
        )


@router.post("/upsert", response_model=BaseResponse)
async def upsert_vectors(request_data: VectorUpsertRequest, request: Request):
    """
    Insert or update vectors

    Sends vectors to Agentic Core for storage via gRPC
    """
    user_id = request.state.user_id

    try:
        # TODO: Call Agentic Core Service via gRPC
        # async with get_grpc_client("agentic_core") as client:
        #     result = await client.UpsertVectors(
        #         project_id=request_data.project_id,
        #         vectors=request_data.vectors,
        #         namespace=request_data.namespace,
        #         user_id=user_id
        #     )

        logger.info(
            f"Vectors upserted",
            user_id=user_id,
            project_id=request_data.project_id,
            vector_count=len(request_data.vectors)
        )

        return BaseResponse(
            success=True,
            message="Vectors upserted successfully",
            data={
                "project_id": request_data.project_id,
                "vector_count": len(request_data.vectors),
                "namespace": request_data.namespace
            }
        )

    except Exception as e:
        logger.error(f"Vector upsert failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Vector upsert failed"
        )


@router.delete("/{project_id}", response_model=BaseResponse)
async def delete_project_vectors(project_id: str, request: Request):
    """
    Delete all vectors for a project

    Calls Agentic Core to delete vectors via gRPC
    """
    user_id = request.state.user_id

    try:
        # TODO: Call Agentic Core Service via gRPC
        # async with get_grpc_client("agentic_core") as client:
        #     await client.DeleteProjectVectors(
        #         project_id=project_id,
        #         user_id=user_id
        #     )

        logger.info(
            f"Project vectors deleted",
            user_id=user_id,
            project_id=project_id
        )

        return BaseResponse(
            success=True,
            message="Project vectors deleted successfully"
        )

    except Exception as e:
        logger.error(f"Vector deletion failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Vector deletion failed"
        )


@router.get("/stats/{project_id}", response_model=BaseResponse)
async def get_vector_stats(project_id: str, request: Request):
    """
    Get vector database statistics for a project

    Retrieves stats from Agentic Core via gRPC
    """
    user_id = request.state.user_id

    try:
        # TODO: Call Agentic Core Service via gRPC
        # async with get_grpc_client("agentic_core") as client:
        #     stats = await client.GetVectorStats(
        #         project_id=project_id,
        #         user_id=user_id
        #     )

        logger.info(
            f"Vector stats retrieved",
            user_id=user_id,
            project_id=project_id
        )

        # Placeholder response
        return BaseResponse(
            success=True,
            message="Stats retrieved",
            data={
                "project_id": project_id,
                "total_vectors": 15420,
                "namespaces": ["default", "functions", "classes"],
                "dimension": 1536,
                "index_size_mb": 245.6
            }
        )

    except Exception as e:
        logger.error(f"Failed to retrieve vector stats: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve vector stats"
        )
