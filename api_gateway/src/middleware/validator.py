"""Request/Response validation middleware and models"""
from pydantic import BaseModel, Field, field_validator
from typing import Optional, List, Dict, Any
from datetime import datetime


# Base models
class BaseResponse(BaseModel):
    """Base response model"""
    success: bool = True
    message: Optional[str] = None
    data: Optional[Any] = None


class ErrorResponse(BaseModel):
    """Error response model"""
    success: bool = False
    error: str
    details: Optional[Dict[str, Any]] = None
    request_id: Optional[str] = None


# Authentication models
class LoginRequest(BaseModel):
    """Login request model"""
    email: str = Field(..., description="User email address")
    password: str = Field(..., min_length=8, description="User password")


class RegisterRequest(BaseModel):
    """User registration request model"""
    email: str = Field(..., description="User email address")
    password: str = Field(..., min_length=8, description="User password")
    full_name: str = Field(..., min_length=2, description="User full name")


class TokenResponse(BaseModel):
    """JWT token response model"""
    access_token: str
    token_type: str = "bearer"
    expires_in: int
    user_id: str


# Document models
class DocumentUploadRequest(BaseModel):
    """Document upload request model"""
    project_id: str = Field(..., description="Project identifier")
    file_path: str = Field(..., description="File path in codebase")
    content: str = Field(..., description="File content")
    language: Optional[str] = Field(None, description="Programming language")


class DocumentAnalysisRequest(BaseModel):
    """Document analysis request model"""
    project_id: str
    file_paths: List[str] = Field(..., min_items=1)
    analysis_type: str = Field(
        default="full",
        description="Analysis type: full, quick, or incremental"
    )

    @field_validator('analysis_type')
    @classmethod
    def validate_analysis_type(cls, v):
        allowed = ['full', 'quick', 'incremental']
        if v not in allowed:
            raise ValueError(f'analysis_type must be one of {allowed}')
        return v


class DocumentGenerationRequest(BaseModel):
    """Document generation request model"""
    project_id: str
    file_paths: Optional[List[str]] = None
    template: str = Field(default="default", description="Documentation template")
    format: str = Field(default="markdown", description="Output format")

    @field_validator('format')
    @classmethod
    def validate_format(cls, v):
        allowed = ['markdown', 'html', 'pdf', 'json']
        if v not in allowed:
            raise ValueError(f'format must be one of {allowed}')
        return v


# Chat/RAG models
class ChatRequest(BaseModel):
    """Chat request model for RAG"""
    project_id: str
    message: str = Field(..., min_length=1, max_length=2000)
    conversation_id: Optional[str] = None
    context_files: Optional[List[str]] = None
    max_tokens: int = Field(default=500, ge=1, le=4000)
    temperature: float = Field(default=0.7, ge=0.0, le=2.0)


class ChatResponse(BaseModel):
    """Chat response model"""
    message: str
    conversation_id: str
    sources: List[Dict[str, Any]] = []
    tokens_used: int
    timestamp: datetime = Field(default_factory=datetime.utcnow)


# Vector database models
class VectorSearchRequest(BaseModel):
    """Vector similarity search request"""
    project_id: str
    query: str = Field(..., min_length=1)
    top_k: int = Field(default=5, ge=1, le=50)
    filters: Optional[Dict[str, Any]] = None


class VectorUpsertRequest(BaseModel):
    """Vector upsert request"""
    project_id: str
    vectors: List[Dict[str, Any]] = Field(..., min_items=1)
    namespace: Optional[str] = None


# Health check models
class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    version: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    services: Dict[str, str] = {}


class ServiceHealth(BaseModel):
    """Individual service health status"""
    name: str
    status: str  # healthy, degraded, unhealthy
    latency_ms: Optional[float] = None
    last_check: datetime = Field(default_factory=datetime.utcnow)
