# API Gateway - Doc-Agent

The API Gateway is the entry point for the Doc-Agent documentation generation system. It provides a REST API for external clients and communicates with backend services via gRPC.

## Architecture

The API Gateway follows the design specified in `ARCHITECTURE_DESIGN.md`:

- **Technology**: Python (FastAPI) with gRPC client support
- **Protocol**: REST (JSON) for external clients, gRPC for internal services
- **Features**: Authentication, rate limiting, circuit breakers, request validation

## Features

### Core Functionality
- **REST API** for external clients (HTTP/JSON)
- **gRPC clients** for internal service communication
- **JWT authentication** with python-jose
- **Redis-backed rate limiting** using token bucket algorithm
- **Circuit breaker** pattern for fault tolerance
- **Request/Response validation** with Pydantic models
- **Structured logging** with JSON formatting
- **Health checks** for Kubernetes probes
- **Auto-generated OpenAPI documentation** at `/docs`

### Security
- JWT token-based authentication
- Rate limiting per user/IP address
- CORS configuration
- Input validation at all endpoints

### Scalability
- Horizontal scaling (stateless design)
- Connection pooling to gRPC services
- Redis for distributed rate limiting
- Circuit breakers for graceful degradation

## Project Structure

```
api-gateway/
├── src/
│   ├── main.py                 # FastAPI application entry point
│   ├── config.py              # Configuration management
│   ├── grpc_clients/          # gRPC client managers
│   ├── middleware/            # Custom middleware
│   │   ├── auth.py           # JWT authentication
│   │   ├── rate_limiter.py   # Rate limiting
│   │   ├── circuit_breaker.py # Circuit breaker
│   │   ├── logging.py        # Request logging
│   │   └── validator.py      # Pydantic models
│   ├── routes/               # API route handlers
│   │   ├── health.py        # Health check endpoints
│   │   ├── auth.py          # Authentication endpoints
│   │   ├── documents.py     # Document processing
│   │   ├── chat.py          # Chat/RAG endpoints
│   │   └── vector.py        # Vector search endpoints
│   └── utils/               # Utility functions
│       └── logger.py        # Structured logging
├── proto/                   # Protocol Buffer definitions
│   ├── common.proto
│   ├── codebase_analysis.proto
│   ├── document_generation.proto
│   ├── database.proto
│   └── agentic_core.proto
├── k8s/                    # Kubernetes manifests
│   ├── deployment.yaml
│   └── secrets.yaml
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── README.md
```

## Getting Started

### Prerequisites

- Python 3.11+
- Redis (for rate limiting)
- Docker (optional, for containerized deployment)

### Installation

1. **Clone the repository**
   ```bash
   cd api-gateway
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Generate gRPC code from proto files**
   ```bash
   python -m grpc_tools.protoc \
     -I./proto \
     --python_out=./src/generated \
     --grpc_python_out=./src/generated \
     proto/*.proto
   ```

5. **Configure environment**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

6. **Run the application**
   ```bash
   uvicorn src.main:app --reload --port 8000
   ```

### Docker Deployment

1. **Using Docker Compose**
   ```bash
   docker-compose up -d
   ```

2. **Build and run manually**
   ```bash
   docker build -t doc-agent/api-gateway .
   docker run -p 8000:8000 --env-file .env doc-agent/api-gateway
   ```

### Kubernetes Deployment

1. **Apply manifests**
   ```bash
   kubectl create namespace doc-agent
   kubectl apply -f k8s/secrets.yaml
   kubectl apply -f k8s/deployment.yaml
   ```

2. **Verify deployment**
   ```bash
   kubectl get pods -n doc-agent
   kubectl get svc -n doc-agent
   ```

## API Documentation

Once running, access the interactive API documentation:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI JSON**: http://localhost:8000/openapi.json

## API Endpoints

### Health & Status
- `GET /health` - Basic health check
- `GET /health/detailed` - Detailed health including backend services
- `GET /health/ready` - Kubernetes readiness probe
- `GET /health/live` - Kubernetes liveness probe

### Authentication
- `POST /api/auth/login` - User login
- `POST /api/auth/register` - User registration
- `POST /api/auth/refresh` - Refresh JWT token
- `POST /api/auth/logout` - User logout

### Document Processing
- `POST /api/documents/upload` - Upload document
- `POST /api/documents/analyze` - Analyze documents
- `POST /api/documents/generate` - Generate documentation
- `GET /api/documents/status/{project_id}` - Get processing status

### Chat/RAG
- `POST /api/chat/message` - Send chat message
- `POST /api/chat/stream` - Stream chat response (SSE)
- `GET /api/chat/conversations/{conversation_id}` - Get conversation history
- `DELETE /api/chat/conversations/{conversation_id}` - Delete conversation

### Vector Search
- `POST /api/vector/search` - Semantic search
- `POST /api/vector/upsert` - Upsert vectors
- `DELETE /api/vector/{project_id}` - Delete project vectors
- `GET /api/vector/stats/{project_id}` - Get vector stats

## Configuration

### Environment Variables

Key configuration options (see `.env.example` for full list):

```bash
# Application
ENVIRONMENT=development
PORT=8000
LOG_LEVEL=INFO

# Security
JWT_SECRET_KEY=your-secret-key
JWT_EXPIRATION_MINUTES=60

# Redis
REDIS_HOST=localhost
REDIS_PORT=6379

# Rate Limiting
RATE_LIMIT_PER_MINUTE=60

# gRPC Services
CODEBASE_ANALYSIS_GRPC_HOST=localhost
CODEBASE_ANALYSIS_GRPC_PORT=50051
# ... (other services)
```

### gRPC Service Configuration

The gateway connects to the following backend services:

1. **Codebase Analysis Service** (Rust) - Port 50051
2. **Document Generation Service** (Rust) - Port 50052
3. **Database Service** (Python) - Port 50053
4. **Agentic Core Service** (Python) - Port 50054

## Development

### Running Tests
```bash
pytest
pytest --cov=src tests/
```

### Code Formatting
```bash
black src/
flake8 src/
mypy src/
```

### Adding New Endpoints

1. Create route handler in `src/routes/`
2. Define Pydantic models in `src/middleware/validator.py`
3. Add route to `src/main.py`
4. Update this README

### Protocol Buffers

When modifying `.proto` files:

1. Edit proto file in `proto/`
2. Regenerate Python code:
   ```bash
   python -m grpc_tools.protoc -I./proto \
     --python_out=./src/generated \
     --grpc_python_out=./src/generated \
     proto/*.proto
   ```

## Monitoring

### Metrics
- Prometheus metrics exposed at `/metrics` (when enabled)
- OpenTelemetry tracing support
- Structured JSON logging

### Health Checks
- `/health/live` - Returns 200 if service is running
- `/health/ready` - Returns 200 if service can handle requests
- `/health/detailed` - Returns status of all backend services

## Troubleshooting

### Common Issues

1. **gRPC connection failed**
   - Verify backend services are running
   - Check network connectivity
   - Verify port configurations

2. **Rate limiting not working**
   - Ensure Redis is running
   - Check Redis connection settings
   - Verify REDIS_HOST and REDIS_PORT

3. **JWT authentication failed**
   - Check JWT_SECRET_KEY is set
   - Verify token expiration settings
   - Ensure Authorization header format: `Bearer <token>`

## Performance

- **Horizontal scaling**: Stateless design allows multiple instances
- **Connection pooling**: gRPC channels are reused
- **Rate limiting**: Protects against abuse
- **Circuit breakers**: Prevents cascading failures
- **Async I/O**: Non-blocking operations throughout

## Security Considerations

1. **Change default secrets** in production
2. **Use HTTPS** in production
3. **Configure CORS** appropriately
4. **Set strong JWT_SECRET_KEY**
5. **Enable rate limiting**
6. **Use secret management** (Vault, AWS Secrets Manager)

## Next Steps

After setting up the API Gateway:

1. Implement **Codebase Analysis Service** (Rust)
2. Implement **Document Generation Service** (Rust)
3. Implement **Database Service** (Python)
4. Implement **Agentic Core Service** (Python)
5. Set up **Message Queue** infrastructure
6. Deploy to **Kubernetes**

## License

[Add your license here]

## Contributing

[Add contribution guidelines here]
