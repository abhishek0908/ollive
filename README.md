# Ollive AI

A powerful AI-driven chat platform built on the **CodFlow Architecture**.

## Quick Start

### Backend
1. `cd backend`
2. `pip install -r requirements.txt`
3. `uvicorn app.main:app --reload`

### Frontend
1. `cd frontend`
2. `npm install`
3. `npm run dev`

### Docker Compose

```bash
# Set up environment variables
cp backend/app/.env.example backend/app/.env
# Edit backend/app/.env to add your OpenRouter API key

# Start all services
docker compose up --build

# Or run in detached mode
docker compose up --build -d
```

### Kubernetes

```bash
# Update k8s/backend/secret.yaml file with OpenRouter key then run below command 
kubectl apply -f namespace.yaml
kubectl apply -f postgres/
kubectl apply -f backend/
kubectl apply -f frontend/
kubectl apply -f ingress.yaml
```

## Documentation

For a detailed breakdown of the system design and data flow, please refer to the [CodFlow Architecture Guide](./CODFLOW_ARCHITECTURE.md).

## Features

- Real-time AI chat with streaming support.
- Multi-turn conversation management.
- Comprehensive observability and metrics tracking.
- Modular, layered architecture for high scalability.