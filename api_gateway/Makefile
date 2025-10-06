.PHONY: help install proto run test lint format clean docker-build docker-run k8s-deploy

help:
	@echo "Available commands:"
	@echo "  make install       - Install dependencies"
	@echo "  make proto         - Generate gRPC code from proto files"
	@echo "  make run           - Run the application locally"
	@echo "  make test          - Run tests"
	@echo "  make lint          - Run linters"
	@echo "  make format        - Format code"
	@echo "  make clean         - Clean generated files"
	@echo "  make docker-build  - Build Docker image"
	@echo "  make docker-run    - Run with Docker Compose"
	@echo "  make k8s-deploy    - Deploy to Kubernetes"

install:
	pip install -r requirements.txt

proto:
	mkdir -p src/generated
	python -m grpc_tools.protoc \
		-I./proto \
		--python_out=./src/generated \
		--grpc_python_out=./src/generated \
		proto/*.proto
	touch src/generated/__init__.py

run:
	uvicorn src.main:app --reload --port 8000

test:
	pytest --cov=src tests/ -v

lint:
	flake8 src/
	mypy src/

format:
	black src/
	isort src/

clean:
	rm -rf src/generated/
	rm -rf __pycache__
	rm -rf .pytest_cache
	rm -rf .mypy_cache
	rm -rf .coverage
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete

docker-build:
	docker build -t doc-agent/api-gateway:latest .

docker-run:
	docker-compose up -d

docker-stop:
	docker-compose down

k8s-deploy:
	kubectl create namespace doc-agent --dry-run=client -o yaml | kubectl apply -f -
	kubectl apply -f k8s/secrets.yaml
	kubectl apply -f k8s/deployment.yaml

k8s-delete:
	kubectl delete -f k8s/deployment.yaml
	kubectl delete -f k8s/secrets.yaml
