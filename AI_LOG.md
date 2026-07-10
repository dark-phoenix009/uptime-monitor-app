# AI Collaboration Log

## AI Tech Stack

- **Planning Assistant**: Gemini chat
- **Planning Model**: Gemini 3.5 Flash
- **Primary Coding IDE**: Cursor IDE
- **Cursor Model Used Initially**: Composer 2.5
- **Fallback Assistant for Completion and Fixes**: Perplexity
- **Fallback Model Used During Final Build/Test Iterations**: ChatGPT 5.6 - Terra

The project was planned first and then implemented in phases across multiple AI tools because the initial Cursor workflow hit its free usage limit before the full stack could be completed and tested. The assignment explicitly asks for transparency on how AI tools were used to build and connect the full application. [file:12][file:1]

## Prompts That Shipped It

### Prompt 1: Planning Prompt in Gemini 3.5 Flash

> Reading the requirements file and create an implementation plan in a phase-wise manner for an AI agent which will develop the project. Analyze multiple solutions ranked by lowest complexity and lightweight solution first, ensuring ease of deployment across platforms, whether in local or cloud and put in a markdown file. Abide by the submission format and prepare steps for creating relevant artifacts. Ask me any clarification questions before finalizing the plan.

This prompt produced the phase-wise implementation plan and framed the solution around low complexity, lightweight deployment, and assignment-aligned deliverables. [file:1]

### Prompt 2: Clarification Reply in Gemini 3.5 Flash

> 1. Keep lower footprint profile and code complexity
> 2. This application has to be created in such a way that if required it can be deployed to cloud, so pick the optimal solution favoring compatibility.
> 3. AWS is preferred, since I have some background on that

This clarification narrowed the plan toward a lightweight MVP with simple deployment characteristics and cloud portability. [file:1]

### Prompt 3: Backend Generation in Cursor

The next step was to move into Cursor and provide the `Phase-1.md` prompt file to generate the backend implementation.

> Act as an expert Cloud Infrastructure and Backend Engineer. I need to build a strict, lightweight MVP for an uptime monitor inside a folder named backend.
>
> Requirements
> 1. Tech Stack
> Python 3.11-slim, FastAPI, and standard library sqlite3 using an async loop or standard background threads.
> 2. Database
> Initialize an SQLite database at `appdata/monitor.db`. Create two tables:
> - `targets`: `id INTEGER PRIMARY KEY`, `url TEXT UNIQUE`, `created_at TIMESTAMP`
> - `metrics`: `id INTEGER PRIMARY KEY`, `target_id INTEGER`, `status_code INTEGER`, `latency_ms INTEGER`, `is_up BOOLEAN`, `timestamp TIMESTAMP`
> 3. API Endpoints
> - `POST /api/targets`
> - Accepts a JSON payload `{ "url": "..." }`, validates it, stores it, and returns the record.
> - `GET /api/targets`
> - Returns all targets accompanied by their latest health metric payload.
> 4. Background Worker
> A persistent async task that triggers every 60 seconds. It must loop through all registered URLs and perform an HTTP GET request.
> - CRITICAL: Implement a strict 5-second timeout on the HTTP client so broken URLs do not hang the loop.
> - Compute latency in milliseconds, extract the HTTP status code, judge if it is active (2xx/3xx), and log everything to the metrics table.
> 5. CORS
> Explicitly inject `CORSMiddleware` configured to allow incoming requests from all origins.
> 6. Containerization
> Write a production-ready Dockerfile that creates the `appdata` directory, exposes port `8080`, and runs the application via `uvicorn`. Ensure the code is robust, explicitly logs errors, and stays cleanly inside the `backend` directory.

This prompt generated the backend API, SQLite persistence, and periodic health-check worker. [file:3]

### Prompt 4: Frontend Generation in Cursor

After the backend was created, the next prompt file used was `Phase-2.md` to generate the frontend.

> Act as a Frontend Developer. I need a single-page monitoring dashboard inside a folder named `frontend`.
>
> Requirements
> 1. No compilation frameworks, bundlers, or heavy `node_modules`. Use a single `index.html` file utilizing Tailwind CSS via CDN and native modern JavaScript.
> 2. Layout UI
> - A clean layout with a text input field and an Add URL button at the top.
> - A dynamic monitoring grid/table displaying all registered targets.
> - Active targets should display a bright green pill badge reading `UP`.
> - Failed, timed-out, or unreachable targets must show a bright red pill badge reading `DOWN`.
> - Include columns for the target URL, the last recorded HTTP response code, and the latest latency in milliseconds.
> 3. Live Updates
> Write native `fetch` logic that queries `http://localhost:8080/api/targets` on page load, and sets a 10-second polling interval using `setInterval` to keep the dashboard up-to-date in real time.
> 4. Containerization
> Provide a lightweight Dockerfile utilizing `nginx:alpine` to host this static dashboard on port `80`.

This prompt was used to generate the static monitoring dashboard and polling behavior. [file:2]

### Prompt 5: Orchestration Prompt

The final build prompt for local orchestration came from the `Phase-3.md` file.

> Create a `docker-compose.yml` file in the root directory to orchestrate our uptime monitoring stack.
>
> Requirements
> 1. Define two services: `backend` built from `./backend` and `frontend` built from `./frontend`.
> 2. Map host port `8080` to backend port `8080`, and host port `80` to frontend port `80`.
> 3. Configure a shared local Docker bridge network named `monitor-network` so the services can discover each other.
> 4. Set up a persistent local named volume named `db-data` mounted to `appdata` inside the backend container. This ensures our SQLite database persists between `docker-compose down` and `up` cycles.

This prompt created the local multi-container layout required for the assignment. [file:7]

## Cursor Limit and Handoff

Cursor was used first for generating the project in phases, but the free usage limit for Composer 2.5 was exhausted before the complete flow could be finished and validated. Because of that limit, the workflow moved to Perplexity, where the remaining implementation and debugging steps were completed using ChatGPT 5.6 - Terra until the application worked end to end.

This tool handoff is part of the real implementation history and is included because the assignment asks for a transparent collaboration log rather than a cleaned-up summary. [file:12]

## Issue Identified and Fixed

After Phase 3 was completed, the application was started with Docker Compose and the frontend loaded correctly, but the healthy test URL was not being shown as `UP` in the dashboard even though the backend was already returning a valid success response. The issue was narrowed down using the browser network response and then corrected in the frontend field-mapping logic so the UI could read the backend's metric payload correctly. [file:2][file:7]

The exact prompt used at that point was:

> The backend's path is correct but the test url `https://example.com` is not reporting as up in the UI. This is the exact response from the Chrome Developer Console Network logs:
> ```json
> [
>   {
>     "id": 1,
>     "url": "https://example.com/",
>     "created_at": "2026-07-10T09:21:55.134904+00:00",
>     "latest_metric": {
>       "status_code": 200,
>       "latency_ms": 53,
>       "is_up": true,
>       "timestamp": "2026-07-10T09:25:44.929964+00:00"
>     }
>   }
> ]
> ```

The fix was to update the frontend parsing logic so it correctly handled the backend response fields inside `latest_metric`, especially `status_code`, `latency_ms`, and `is_up`. Once that mapping was corrected, the healthy URL displayed properly as `UP` in the UI. [file:2]

## Outcome

The final working copy delivered a lightweight uptime monitor matching the assignment's MVP requirements: a Python FastAPI backend for URL registration and metric logging, a Vanilla JavaScript frontend for live status visibility, and a Docker Compose setup to run the full environment locally with one command. [file:12][file:3][file:2][file:7]
