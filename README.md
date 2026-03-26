# Text Summarizer Agent

Production-ready FastAPI microservice that turns raw text into concise, structured bullet-point summaries using Google Gemini on Vertex AI.

## Overview

Text Summarizer Agent is an AI-powered summarization service built as a lightweight HTTP microservice. It accepts arbitrary text, sends a summarization prompt to Gemini 2.5 Flash through Vertex AI, and returns a clean JSON response that is easy to integrate into web apps, internal tools, and automation workflows.

The project is designed around practical production concerns: input validation, environment-based configuration, health checks, deployability, and a simple API surface that is easy to consume from any client.

## Architecture

The request flow is intentionally simple:

1. A client sends text to the `POST /summarize` endpoint.
2. FastAPI validates the request payload with Pydantic.
3. The service submits the prompt to Gemini 2.5 Flash through the Google GenAI SDK using Vertex AI.
4. The model returns a concise multi-line summary.
5. The API responds with structured JSON suitable for downstream applications.

```text
Client Request
    -> FastAPI /summarize
    -> Pydantic validation
    -> Gemini 2.5 Flash via Vertex AI
    -> JSON response
```

## Tech Stack

- FastAPI for the API layer
- Python for service implementation
- Google GenAI SDK for Gemini access through Vertex AI
- Uvicorn as the ASGI server
- Pydantic for request and response validation
- Google Cloud Run for serverless deployment
- Docker / Google Buildpacks via `gcloud run deploy --source`

## Features

- `POST /summarize` endpoint for AI-powered text summarization
- `GET /health` endpoint for health monitoring and uptime checks
- Input validation that rejects empty text
- Structured JSON responses for simple client integration
- Concise bullet-point summaries in a consistent 3 to 5 point format
- Request ID tracking for debugging and observability
- Environment-based configuration for model, project, and region settings
- Public deployment on Google Cloud Run

## API Endpoints

### `GET /health`

Simple health endpoint for readiness checks and operational monitoring.

```bash
curl https://text-summarizer-agent-978469602564.us-central1.run.app/health
```

Example response:

```json
{
  "status": "ok"
}
```

### `POST /summarize`

Summarizes input text into concise bullet points.

```bash
curl -X POST https://text-summarizer-agent-978469602564.us-central1.run.app/summarize \
  -H "Content-Type: application/json" \
  -d '{
    "text": "AI is transforming industries by automating processes and improving efficiency."
  }'
```

Example request:

```json
{
  "text": "AI is transforming industries by automating processes and improving efficiency."
}
```

Example response:

```json
{
  "request_id": "uuid",
  "summary": "- AI transforms industries.\n- It automates processes.\n- It improves efficiency."
}
```

## Live Demo

Live API:
[https://text-summarizer-agent-978469602564.us-central1.run.app](https://text-summarizer-agent-978469602564.us-central1.run.app)

Try the health check directly:
[https://text-summarizer-agent-978469602564.us-central1.run.app/health](https://text-summarizer-agent-978469602564.us-central1.run.app/health)

## Local Setup

### Prerequisites

- Python 3.11+
- Google Cloud project with Vertex AI enabled
- Authenticated Google Cloud credentials for local testing

### Installation

```bash
git clone <your-repository-url>
cd text-summarizer-agent
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Run Locally

Create a local `.env` file if you want environment variables loaded automatically during development:

```env
GOOGLE_GENAI_USE_VERTEXAI=TRUE
GOOGLE_CLOUD_PROJECT=apac-gen-ai
GOOGLE_CLOUD_LOCATION=us-central1
MODEL=gemini-2.5-flash
```

Start the service:

```bash
uvicorn summarizer_agent.agent:app --host 0.0.0.0 --port 8080
```

The API will be available at `http://localhost:8080`.

## Environment Variables

| Variable | Required | Description |
| --- | --- | --- |
| `GOOGLE_GENAI_USE_VERTEXAI` | Yes | Enables Vertex AI routing in the Google GenAI SDK. |
| `GOOGLE_CLOUD_PROJECT` | Yes | Google Cloud project ID used for Vertex AI requests. |
| `GOOGLE_CLOUD_LOCATION` | Yes | Region for Vertex AI, such as `us-central1`. |
| `MODEL` | No | Gemini model name. Defaults to `gemini-2.5-flash`. |
| `PORT` | No | Runtime port used by Cloud Run or local Uvicorn startup. |

## Deployment

This service is deployed to Google Cloud Run using source-based deployment with Google Buildpacks. Cloud Run builds the container image from the repository, injects runtime configuration through environment variables, and exposes a scalable HTTPS endpoint without requiring server management.

Example deployment command:

```bash
gcloud run deploy text-summarizer-agent \
  --source . \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars GOOGLE_GENAI_USE_VERTEXAI=TRUE,GOOGLE_CLOUD_PROJECT=apac-gen-ai,GOOGLE_CLOUD_LOCATION=us-central1,MODEL=gemini-2.5-flash
```

## Project Structure

```text
text-summarizer-agent/
├── .gcloudignore
├── .gitignore
├── Procfile
├── README.md
├── requirements.txt
└── summarizer_agent/
    ├── __init__.py
    └── agent.py
```

## Future Improvements

- Add API authentication to protect public access and enforce tenant boundaries
- Introduce rate limiting to guard against abuse and control operational cost
- Add response caching for repeated inputs and lower inference latency
- Expand structured logging and tracing for stronger observability in production
- Support streaming or incremental responses for longer summarization workflows

## Why This Project Matters

This project demonstrates practical AI service engineering rather than a notebook-only prototype. It shows how to wrap a foundation model behind a clean API, validate inputs, structure responses, and deploy the result as a public cloud microservice that is straightforward to integrate into real applications.
