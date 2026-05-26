# Kubernetes Deployment

## Prerequisites

- Kubernetes cluster (v1.19+)
- `kubectl` configured
- Ingress controller (e.g., nginx-ingress)
- Container registry access (or load images locally)

## Build Images

images is already deployed to dockerhub and name is mentuhed in k8s folder 
```bash
# Backend
docker build -t ollive-backend:latest -f backend/Dockerfile .

# Frontend
docker build -t ollive-frontend:latest -f frontend/Dockerfile frontend/

# If using a registry
docker tag ollive-backend:latest <registry>/ollive-backend:latest
docker tag ollive-frontend:latest <registry>/ollive-frontend:latest
docker push <registry>/ollive-backend:latest
docker push <registry>/ollive-frontend:latest

## Deploy

```bash
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/postgres/
kubectl apply -f k8s/backend/
kubectl apply -f k8s/frontend/
kubectl apply -f k8s/ingress.yaml
```

## Verify

```bash
kubectl -n ollive get pods
kubectl -n ollive get svc
kubectl -n ollive get ingress
```

## Update the Ingress Host

Edit `k8s/ingress.yaml` and replace `ollive.local` with your domain, then re-apply:

```bash
kubectl apply -f k8s/ingress.yaml
```

## Clean Up

```bash
kubectl delete namespace ollive
```
