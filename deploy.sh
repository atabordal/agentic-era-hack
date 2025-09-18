#!/bin/bash

# -----------------------------------------------------------------------------
# Script to deploy the backend and frontend services to Google Cloud Run.
#
# Usage:
#   ./deploy.sh <GCP_PROJECT_ID> <SERVICE_ACCOUNT_EMAIL> [backend|frontend|all]
#
# Example:
#   ./deploy.sh my-gcp-project my-account@...iam.gserviceaccount.com all
#   ./deploy.sh my-gcp-project my-account@...iam.gserviceaccount.com backend
# -----------------------------------------------------------------------------

# Stop execution if a command fails, if an undefined variable is used,
# or if a command in a pipe fails.
set -euo pipefail

# --- Script Arguments & Configuration ---
if [ "$#" -lt 2 ] || [ "$#" -gt 3 ]; then
    echo "Error: Invalid number of arguments."
    echo "Usage: $0 <GCP_PROJECT_ID> <SERVICE_ACCOUNT_EMAIL> [backend|frontend|all]"
    exit 1
fi

# You can customize these variables if needed.
REGION="us-central1"
REPO_NAME="adk-repo"
BACKEND_SERVICE_NAME="adk-agent"
FRONTEND_SERVICE_NAME="frontend-agent"
BACKEND_DIR="./backend"
FRONTEND_DIR="./frontend"

PROJECT_ID="$1"
SERVICE_ACCOUNT_EMAIL="$2"
SERVICE_TO_DEPLOY="${3:-all}" # Default to 'all' if not provided

if [[ "${SERVICE_TO_DEPLOY}" != "backend" && "${SERVICE_TO_DEPLOY}" != "frontend" && "${SERVICE_TO_DEPLOY}" != "all" ]]; then
    echo "Error: Invalid service specified. Must be 'backend', 'frontend', or 'all'."
    echo "Usage: $0 <GCP_PROJECT_ID> <SERVICE_ACCOUNT_EMAIL> [backend|frontend|all]"
    exit 1
fi

# --- Helper Function ---
info() {
    echo "[INFO] $1"
}

# --- Main Script ---

info "Step 1: Configuring project and enabling APIs..."
gcloud config set project "${PROJECT_ID}"
gcloud services enable \
    run.googleapis.com \
    artifactregistry.googleapis.com \
    cloudbuild.googleapis.com

info "Step 2: Creating repository '${REPO_NAME}' in Artifact Registry..."
# Check if the repository already exists to avoid errors.
if ! gcloud artifacts repositories describe "${REPO_NAME}" --location="${REGION}" --project="${PROJECT_ID}" &>/dev/null; then
    gcloud artifacts repositories create "${REPO_NAME}" \
        --repository-format=docker \
        --location="${REGION}" \
        --description="Repository for the ADK application"
    info "Repository '${REPO_NAME}' created."
else
    info "Repository '${REPO_NAME}' already exists."
fi

BACKEND_IMAGE_TAG="${REGION}-docker.pkg.dev/${PROJECT_ID}/${REPO_NAME}/backend:latest"
FRONTEND_IMAGE_TAG="${REGION}-docker.pkg.dev/${PROJECT_ID}/${REPO_NAME}/frontend:latest"

info "Step 3: Building and uploading image(s) with Cloud Build..."
if [[ "${SERVICE_TO_DEPLOY}" == "backend" || "${SERVICE_TO_DEPLOY}" == "all" ]]; then
    info "Building backend image: ${BACKEND_IMAGE_TAG}"
    gcloud builds submit "${BACKEND_DIR}" --tag "${BACKEND_IMAGE_TAG}"
fi

if [[ "${SERVICE_TO_DEPLOY}" == "frontend" || "${SERVICE_TO_DEPLOY}" == "all" ]]; then
    info "Building frontend image: ${FRONTEND_IMAGE_TAG}"
    gcloud builds submit "${FRONTEND_DIR}" --tag "${FRONTEND_IMAGE_TAG}"
fi

if [[ "${SERVICE_TO_DEPLOY}" == "backend" || "${SERVICE_TO_DEPLOY}" == "all" ]]; then
    info "Step 4: Deploying backend service '${BACKEND_SERVICE_NAME}'..."
    # This command filters out comments and empty lines from .env, and joins the rest with commas.
    ENV_VARS=$(grep -v '^#' "${BACKEND_DIR}/.env" | grep -v '^$' | tr '\n' ',' | sed 's/,$//')
    gcloud run deploy "${BACKEND_SERVICE_NAME}" --image "${BACKEND_IMAGE_TAG}" --platform managed --region "${REGION}" --port 8080 --service-account "${SERVICE_ACCOUNT_EMAIL}" --set-env-vars="${ENV_VARS}" --allow-unauthenticated
fi

if [[ "${SERVICE_TO_DEPLOY}" == "frontend" || "${SERVICE_TO_DEPLOY}" == "all" ]]; then
    info "Getting backend service URL to link frontend..."
    # Attempt to get the URL of the backend service. It must exist to deploy the frontend.
    BACKEND_URL=$(gcloud run services describe "${BACKEND_SERVICE_NAME}" --platform managed --region "${REGION}" --format='value(status.url)' 2>/dev/null || true)
    if [ -z "${BACKEND_URL}" ]; then
        echo "Error: Backend service '${BACKEND_SERVICE_NAME}' not found or has no URL. Deploy the backend first."
        exit 1
    fi
    info "Found backend at: ${BACKEND_URL}"

    info "Step 5: Deploying frontend service '${FRONTEND_SERVICE_NAME}'..."
    gcloud run deploy "${FRONTEND_SERVICE_NAME}" --image "${FRONTEND_IMAGE_TAG}" --platform managed --region "${REGION}" --port 8501 --set-env-vars="API_BASE_URL=${BACKEND_URL},APP_NAME=capital_agent" --allow-unauthenticated
fi

info "--- Deployment Summary ---"
if [[ "${SERVICE_TO_DEPLOY}" == "backend" || "${SERVICE_TO_DEPLOY}" == "all" ]]; then
    BACKEND_URL=$(gcloud run services describe "${BACKEND_SERVICE_NAME}" --platform managed --region "${REGION}" --format='value(status.url)')
    info "Backend service '${BACKEND_SERVICE_NAME}' is available at: ${BACKEND_URL}"
fi

if [[ "${SERVICE_TO_DEPLOY}" == "frontend" || "${SERVICE_TO_DEPLOY}" == "all" ]]; then
    FRONTEND_URL=$(gcloud run services describe "${FRONTEND_SERVICE_NAME}" --platform managed --region "${REGION}" --format='value(status.url)')
    info "Frontend service '${FRONTEND_SERVICE_NAME}' is available at: ${FRONTEND_URL}"
fi