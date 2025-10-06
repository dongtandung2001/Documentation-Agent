"""Document processing endpoints"""
from fastapi import APIRouter, HTTPException, status, Request
from typing import List

from ..middleware.validator import (
    DocumentUploadRequest,
    DocumentAnalysisRequest,
    DocumentGenerationRequest,
    BaseResponse
)
from ..middleware.circuit_breaker import codebase_analysis_cb, document_generation_cb
from ..grpc_clients import GRPCClientManager
from ..utils.logger import logger

router = APIRouter()


@router.post("/upload", response_model=BaseResponse)
async def upload_document(request_data: DocumentUploadRequest, request: Request):
    """
    Upload document for processing

    Sends document to Codebase Analysis Service via gRPC
    """
    user_id = request.state.user_id

    try:
        # TODO: Call Codebase Analysis Service via gRPC
        # async with get_grpc_client("codebase_analysis") as client:
        #     result = await codebase_analysis_cb.call_async(
        #         client.UploadDocument,
        #         project_id=request_data.project_id,
        #         file_path=request_data.file_path,
        #         content=request_data.content,
        #         language=request_data.language,
        #         user_id=user_id
        #     )

        logger.info(
            f"Document uploaded",
            user_id=user_id,
            project_id=request_data.project_id,
            file_path=request_data.file_path
        )

        return BaseResponse(
            success=True,
            message="Document uploaded successfully",
            data={
                "project_id": request_data.project_id,
                "file_path": request_data.file_path
            }
        )

    except Exception as e:
        logger.error(f"Document upload failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Document upload failed"
        )


@router.post("/analyze", response_model=BaseResponse)
async def analyze_documents(request_data: DocumentAnalysisRequest, request: Request):
    """
    Analyze documents

    Triggers analysis via Codebase Analysis Service (gRPC)
    """
    user_id = request.state.user_id

    try:
        # TODO: Call Codebase Analysis Service via gRPC
        # async with get_grpc_client("codebase_analysis") as client:
        #     result = await codebase_analysis_cb.call_async(
        #         client.AnalyzeDocuments,
        #         project_id=request_data.project_id,
        #         file_paths=request_data.file_paths,
        #         analysis_type=request_data.analysis_type,
        #         user_id=user_id
        #     )

        logger.info(
            f"Document analysis triggered",
            user_id=user_id,
            project_id=request_data.project_id,
            file_count=len(request_data.file_paths)
        )

        return BaseResponse(
            success=True,
            message="Analysis started",
            data={
                "project_id": request_data.project_id,
                "file_count": len(request_data.file_paths),
                "analysis_type": request_data.analysis_type
            }
        )

    except Exception as e:
        logger.error(f"Document analysis failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Document analysis failed"
        )


@router.post("/generate", response_model=BaseResponse)
async def generate_documentation(
    request_data: DocumentGenerationRequest,
    request: Request
):
    """
    Generate documentation

    Calls Document Generation Service via gRPC
    """
    user_id = request.state.user_id

    try:
        # TODO: Call Document Generation Service via gRPC
        # async with get_grpc_client("document_generation") as client:
        #     result = await document_generation_cb.call_async(
        #         client.GenerateDocumentation,
        #         project_id=request_data.project_id,
        #         file_paths=request_data.file_paths,
        #         template=request_data.template,
        #         format=request_data.format,
        #         user_id=user_id
        #     )

        logger.info(
            f"Documentation generation triggered",
            user_id=user_id,
            project_id=request_data.project_id,
            template=request_data.template,
            format=request_data.format
        )

        return BaseResponse(
            success=True,
            message="Documentation generation started",
            data={
                "project_id": request_data.project_id,
                "template": request_data.template,
                "format": request_data.format
            }
        )

    except Exception as e:
        logger.error(f"Documentation generation failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Documentation generation failed"
        )


@router.get("/status/{project_id}", response_model=BaseResponse)
async def get_document_status(project_id: str, request: Request):
    """
    Get document processing status

    Queries Database Service for project status
    """
    user_id = request.state.user_id

    try:
        # TODO: Call Database Service via gRPC to get status
        # async with get_grpc_client("database") as client:
        #     result = await client.GetProjectStatus(
        #         project_id=project_id,
        #         user_id=user_id
        #     )

        logger.info(
            f"Document status retrieved",
            user_id=user_id,
            project_id=project_id
        )

        # Placeholder response
        return BaseResponse(
            success=True,
            message="Status retrieved",
            data={
                "project_id": project_id,
                "status": "processing",
                "progress": 50
            }
        )

    except Exception as e:
        logger.error(f"Failed to get document status: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve status"
        )
