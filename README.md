# ADK Example Project

This repository is an example of how to build a conversational agent using Google's **Agent Development Kit (ADK)**.

![System Architecture](docs/images/system-architecture.jpg)

Next, you will find two ways to run this project:
1.  **Locally on your machine:** Great for quick development and testing.
2.  **With Podman/Docker:** The recommended way to simulate a production environment and ensure consistency.

---

## Option 1: Run Locally on Your Machine (Without Containers)

This section will guide you through running the application directly on your computer.

### 1. Create and Activate a Virtual Environment

To keep our project organized and avoid conflicts with other Python libraries on your system, we will use a "virtual environment." This is a dedicated folder that will hold all the dependencies for this specific project.

```bash
# Create the virtual environment folder (named 'venv')
python3 -m venv venv

# Activate it. The command is different depending on your operating system.
# En macOS o Linux:
source venv/bin/activate

# En Windows (usando Git Bash o PowerShell):
# venv\Scripts\activate
```

### 2. Install Dependencies
```bash
pip install -r backend/requirements.txt
pip install -r frontend/requirements.txt
```

### 3. Set Up Environment Variables

Copy the example environment file and add your API key.

```bash
cd backend
cp .env.example .env
```

Now, open `.env` and replace `PASTE_YOUR_ACTUAL_API_KEY_HERE` with your actual `GOOGLE_API_KEY`.

## Running the Application Locally

To run the agent and the Streamlit UI, you will need **two separate terminal windows**. Make sure the virtual environment is activated in both.

### 1. Start the ADK API Server (Terminal 1)

This server runs your agent and exposes it via an API. In your first terminal, run:
```bash
adk api_server --env .env --port 8080
```
more examples of avaible commands https://google.github.io/adk-docs/api-reference/cli/cli.html#adk
### 2. Start the Streamlit UI (Terminal 2)

Once the API server is running, open a new terminal (with the virtual environment activated) and run:
```bash
cd frontend
#streamlit run apps/capital_agent.py
streamlit run app.py --server.port 8502
```

### (Alternative) Running the Test Script

As an alternative to the UI, you can test the API directly. Make sure the API server is running in one terminal, then in a second terminal, run:
```bash
./tests/agent.sh
```
*Note: You may need to make the script executable first with `chmod +x ./tests/agent.sh`.*

## Option 2: Run Locally on Your Machine With Containers

### Running with Dockerfile one by one

Commands to build the container image for the backend application:
```bash
cd backend
podman build -t adk_agent .
podman run -d --name adk_agent --env-file .env -e PORT=8080 -p 8080:8080 adk_agent
podman logs adk_agent
```
Commands to build the container image for the frontend application:
```bash
cd frontend
podman build -t frontend_agent .
podman run -d --name frontend_agent -p 8501:8501 frontend_agent
podman logs frontend_agent
```

### Running with Docker Compose file

This is the recommended way to run both the backend and frontend services together.

1.  Make sure you have a `.env` file with your `GOOGLE_API_KEY` as described in the "Set Up Environment Variables" section.
2.  Edit the name of the agent of you want to deploy ussing the `APP_NAME` in the [docker-compose.yaml](docker-compose.yaml) file.
3.  Run the following command from the root of the project:

```bash
podman compose up -d
podman logs adk_agent
podman logs frontend_agent
```

This command will:
- Build the Docker images for both the `backend` and `frontend`.
- Start both services.
- The Streamlit UI will be available at `http://localhost:8501`.
- The ADK API server will be available at `http://localhost:8080`.

To stop the services, press `Ctrl+C` in the terminal where `docker-compose` is running, and then run:

```bash
docker-compose down
```

---
## Option 3:  Deploying to Google Cloud Run

This section guides you through deploying the application to Google Cloud Run, a fully managed platform for running containerized applications.

### Prerequisites

Before you can run the deployment script, you need to set up your Google Cloud environment.

#### 1. Install and Configure the `gcloud` CLI

The `gcloud` command-line tool is essential for interacting with your Google Cloud resources.

- **Install the `gcloud` CLI:** Follow the official installation instructions for your operating system.

- **Authenticate and set your project:** Log in with your Google account and set your default project.
  ```bash
  # This will open a browser window for you to log in
  gcloud auth login

  # Set your project ID, replacing YOUR_PROJECT_ID
  gcloud config set project YOUR_PROJECT_ID
  ```

#### 2️⃣ Create a Service Account and Grant Permissions 🔑

The backend service runs with its own identity, a **Service Account**, to securely access other Google Cloud services (like Vertex AI).

- **Create the Service Account:**
  ```bash
  gcloud iam service-accounts create adk-service-account --display-name="ADK Service Account"
  ```

- **Grant the necessary role:** For an agent using Google's AI services, the `AI Platform User` role is a common requirement. The following commands grant this role to the new service account.
  ```bash
  export PROJECT_ID=$(gcloud config get-value project)
  export SERVICE_ACCOUNT_EMAIL="adk-service-account@${PROJECT_ID}.iam.gserviceaccount.com"

  gcloud projects add-iam-policy-binding "${PROJECT_ID}" \
    --member="serviceAccount:${SERVICE_ACCOUNT_EMAIL}" \
    --role="roles/aiplatform.user"
  ```

### Running the Deployment Script

Once you have completed the prerequisites, you can run the deployment script.
You can choose to deploy only the `backend`, the `frontend`, or `all` services (default).

**Run the script:**
Execute the script from your terminal, providing your Google Cloud Project ID and the email of the Service Account you just created.

```bash
# Usage: ./deploy.sh <GCP_PROJECT_ID> <SERVICE_ACCOUNT_EMAIL> [backend|frontend|all]

# Example for deploying everything:
./deploy.sh $PROJECT_ID $SERVICE_ACCOUNT_EMAIL all
gcloud run services update frontend-agent --region us-central1 --set-env-vars STREAMLIT_SERVER_ENABLE_REPORTING=false

# Example for deploying only the backend:
./deploy.sh $PROJECT_ID $SERVICE_ACCOUNT_EMAIL backend
```

The script will handle the entire deployment process and output the public URL for your frontend application upon completion.
