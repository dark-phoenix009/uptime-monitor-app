# Lightweight Uptime Monitor MVP

A lightweight uptime monitoring application built with a Python FastAPI backend, SQLite persistence, and a Vanilla JavaScript frontend served through Nginx. The project tracks registered target URLs, records their latest HTTP health-check results, and displays the status in a simple live dashboard.

## Features

- Register target URLs through a simple dashboard form.
- Monitor the latest HTTP status code, latency in milliseconds, and current availability state for each target.
- Refresh the frontend automatically every 10 seconds to keep the dashboard updated.
- Persist monitoring data in SQLite using a Docker volume so records survive container restarts.
- Run the full stack locally with Docker Compose using separate backend and frontend services.

## Tech Stack

| Layer | Technology |
|-------|------------|
| Backend | Python 3.11, FastAPI, sqlite3 |
| Frontend | Vanilla JavaScript, Tailwind CSS via CDN, static `index.html` |
| Web Server | Nginx Alpine |
| Database | SQLite persisted through Docker volume |
| Orchestration | Docker Compose |

## Project Structure

```text
.
├── backend/
│   ├── Dockerfile
│   └── ...
├── frontend/
│   ├── Dockerfile
│   └── index.html
└── docker-compose.yml
```

The backend exposes `POST /api/targets` to register a URL and `GET /api/targets` to return all monitored targets along with their latest metric snapshot. The frontend polls the backend and renders each target as UP or DOWN based on the latest health-check result.

## Prerequisites

Before starting the application, make sure the following tools are installed:

- Docker
- Docker Compose

The project is designed to run entirely through containers, so a local Python or Node.js installation is not required for basic setup.

## Start the Application

### 1. Clone the repository

```bash
git clone <your-repository-url>
cd <your-project-folder>
```

### 2. Confirm the project layout

Make sure these paths exist in the repository root before running Docker Compose:

```text
backend/
frontend/
docker-compose.yml
```

The `backend/` directory should contain the FastAPI service and its Dockerfile, while the `frontend/` directory should contain the static dashboard files and its Nginx Dockerfile.

### 3. Build and start the stack

Run the following command from the project root:

```bash
docker-compose up --build
```

This command builds the backend and frontend images, creates the shared `monitor-network` Docker bridge network, and attaches a persistent `db-data` volume for the SQLite database.

### 4. Access the application

Once the containers are running, open the following URLs in your browser:

- Frontend dashboard: `http://localhost`
- Backend API: `http://localhost:8080/api/targets`

The frontend is served on port 80, and the FastAPI backend is exposed on port 8080.

### 5. Add a monitoring target

In the dashboard, enter a valid absolute URL such as:

```text
https://example.com
```

Then click **Add URL**. The target will be stored by the backend and shown in the monitoring table.

### 6. Wait for health-check updates

The frontend refreshes every 10 seconds, while the backend health-check worker runs every 60 seconds. A newly added target may briefly appear without a populated metric until the first background check completes.

## Stop the Application

To stop the running containers:

```bash
docker-compose down
```

To stop the containers and also remove anonymous resources while keeping the named SQLite volume intact:

```bash
docker-compose down --remove-orphans
```

The persistent monitoring data is stored in the named Docker volume, so target and metric data should remain available across normal stop and restart cycles.

## Validation Steps

Use the following quick checks after startup:

1. Open `http://localhost` and confirm the dashboard loads successfully.
2. Open `http://localhost:8080/api/targets` and confirm the API returns JSON.
3. Add `https://example.com` and verify that it eventually shows as `UP` with a `200` response and latency value after the background worker runs.
4. Add an intentionally invalid or unreachable URL and verify that it is reported as `DOWN` in the UI after the health-check cycle completes.
5. Restart the stack with `docker-compose down` followed by `docker-compose up --build` and confirm that previously saved targets still exist, proving SQLite persistence through the Docker volume.

## Notes

- The backend uses CORS middleware to allow frontend requests from the browser.
- The frontend is intentionally lightweight and uses only native JavaScript plus Tailwind CSS from a CDN.
- SQLite persistence is designed for local MVP usage and simple deployment scenarios.   

## Deployment Sketch

A practical AWS sketch for this MVP is to keep the frontend and backend as separate container services and use managed persistence when you move beyond a single local instance. The frontend can be hosted as a lightweight static container, while the FastAPI backend can run as an API container behind a public HTTPS endpoint.

A simple topology would be:

- **Frontend**: AWS App Runner or ECS Fargate service serving the static dashboard container.
- **Backend**: AWS App Runner or ECS Fargate service running the FastAPI API container.
- **Persistence**: Amazon RDS PostgreSQL if the system needs durable, multi-instance persistence beyond local SQLite.
- **Registry**: Push both images to Amazon ECR before deployment.

A concise hypothetical IaC sketch:

```hcl
resource "aws_ecr_repository" "uptime_backend" {
  name = "uptime-monitor-backend"
}

resource "aws_ecr_repository" "uptime_frontend" {
  name = "uptime-monitor-frontend"
}

# Hypothetical MVP flow:
# ECR -> App Runner or ECS Fargate -> RDS PostgreSQL
# Frontend calls backend over public HTTPS
```