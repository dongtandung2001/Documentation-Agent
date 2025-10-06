"""Chat/RAG endpoints"""
from fastapi import APIRouter, HTTPException, status, Request
from fastapi.responses import StreamingResponse
from typing import AsyncGenerator
import json

from ..middleware.validator import ChatRequest, ChatResponse, BaseResponse
from ..middleware.circuit_breaker import agentic_core_cb
from ..grpc_clients import GRPCClientManager
from ..utils.logger import logger

router = APIRouter()


@router.post("/message", response_model=ChatResponse)
async def send_chat_message(request_data: ChatRequest, request: Request):
    """
    Send chat message for RAG-based response

    Calls Agentic Core via gRPC for context retrieval and LLM response
    """
    user_id = request.state.user_id

    try:
        # TODO: Call Agentic Core Service via gRPC
        # async with get_grpc_client("agentic_core") as client:
        #     response = await agentic_core_cb.call_async(
        #         client.ProcessChatMessage,
        #         project_id=request_data.project_id,
        #         message=request_data.message,
        #         conversation_id=request_data.conversation_id,
        #         context_files=request_data.context_files,
        #         max_tokens=request_data.max_tokens,
        #         temperature=request_data.temperature,
        #         user_id=user_id
        #     )

        logger.info(
            f"Chat message processed",
            user_id=user_id,
            project_id=request_data.project_id,
            conversation_id=request_data.conversation_id
        )

        # Placeholder response
        return ChatResponse(
            message="This is a placeholder response. Agentic Core integration pending.",
            conversation_id=request_data.conversation_id or "new_conversation_123",
            sources=[
                {
                    "file_path": "example.py",
                    "line_start": 10,
                    "line_end": 20,
                    "relevance_score": 0.95
                }
            ],
            tokens_used=150
        )

    except Exception as e:
        logger.error(f"Chat message processing failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to process chat message"
        )


@router.post("/stream")
async def stream_chat_message(request_data: ChatRequest, request: Request):
    """
    Stream chat response (Server-Sent Events)

    Uses gRPC server-side streaming for real-time responses
    """
    user_id = request.state.user_id

    async def generate_response() -> AsyncGenerator[str, None]:
        try:
            # TODO: Call Agentic Core Service with streaming via gRPC
            # async with get_grpc_client("agentic_core") as client:
            #     async for chunk in client.StreamChatMessage(
            #         project_id=request_data.project_id,
            #         message=request_data.message,
            #         conversation_id=request_data.conversation_id,
            #         user_id=user_id
            #     ):
            #         yield f"data: {json.dumps({'chunk': chunk.text})}\n\n"

            # Placeholder streaming response
            words = "This is a placeholder streaming response from the RAG system.".split()
            for word in words:
                yield f"data: {json.dumps({'chunk': word + ' '})}\n\n"

            yield f"data: {json.dumps({'done': True})}\n\n"

        except Exception as e:
            logger.error(f"Streaming failed: {e}")
            yield f"data: {json.dumps({'error': str(e)})}\n\n"

    return StreamingResponse(
        generate_response(),
        media_type="text/event-stream"
    )


@router.get("/conversations/{conversation_id}", response_model=BaseResponse)
async def get_conversation_history(conversation_id: str, request: Request):
    """
    Get conversation history

    Retrieves conversation from Database Service via gRPC
    """
    user_id = request.state.user_id

    try:
        # TODO: Call Database Service via gRPC
        # async with get_grpc_client("database") as client:
        #     history = await client.GetConversationHistory(
        #         conversation_id=conversation_id,
        #         user_id=user_id
        #     )

        logger.info(
            f"Conversation history retrieved",
            user_id=user_id,
            conversation_id=conversation_id
        )

        # Placeholder response
        return BaseResponse(
            success=True,
            message="Conversation history retrieved",
            data={
                "conversation_id": conversation_id,
                "messages": [
                    {
                        "role": "user",
                        "content": "What does this function do?",
                        "timestamp": "2025-01-15T10:00:00Z"
                    },
                    {
                        "role": "assistant",
                        "content": "This function handles...",
                        "timestamp": "2025-01-15T10:00:05Z"
                    }
                ]
            }
        )

    except Exception as e:
        logger.error(f"Failed to retrieve conversation history: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve conversation history"
        )


@router.delete("/conversations/{conversation_id}", response_model=BaseResponse)
async def delete_conversation(conversation_id: str, request: Request):
    """
    Delete conversation

    Removes conversation from Database Service via gRPC
    """
    user_id = request.state.user_id

    try:
        # TODO: Call Database Service via gRPC
        # async with get_grpc_client("database") as client:
        #     await client.DeleteConversation(
        #         conversation_id=conversation_id,
        #         user_id=user_id
        #     )

        logger.info(
            f"Conversation deleted",
            user_id=user_id,
            conversation_id=conversation_id
        )

        return BaseResponse(
            success=True,
            message="Conversation deleted successfully"
        )

    except Exception as e:
        logger.error(f"Failed to delete conversation: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete conversation"
        )
