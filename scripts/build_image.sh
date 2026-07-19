#!/usr/bin/env bash
set -e

IMAGE_NAME=${DOCKERHUB_USERNAME:-yourusername}/qdrant-deploy-rag:latest

docker build -f infrastructure/docker/Dockerfile.rag -t "$IMAGE_NAME" .

echo "Built $IMAGE_NAME"
