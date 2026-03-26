import logging
import os
import uuid

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel
from google import genai

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("text_summarizer_api")

app = FastAPI(title="Text Summarizer API")

PROJECT_ID = os.getenv("GOOGLE_CLOUD_PROJECT")
LOCATION = os.getenv("GOOGLE_CLOUD_LOCATION", "us-central1")
MODEL = os.getenv("MODEL", "gemini-2.5-flash")

if not PROJECT_ID:
    raise ValueError("GOOGLE_CLOUD_PROJECT is not set.")

client = genai.Client(
    vertexai=True,
    project=PROJECT_ID,
    location=LOCATION,
)

class SummarizeRequest(BaseModel):
    text: str

class SummarizeResponse(BaseModel):
    request_id: str
    summary: str

@app.middleware("http")
async def add_request_id(request: Request, call_next):
    request_id = str(uuid.uuid4())
    request.state.request_id = request_id
    response = await call_next(request)
    response.headers["X-Request-ID"] = request_id
    return response

@app.get("/health")
def health():
    return {"status": "ok", "model": MODEL}

@app.post("/summarize", response_model=SummarizeResponse)
def summarize(req: SummarizeRequest, request: Request):
    request_id = request.state.request_id

    if not req.text.strip():
        raise HTTPException(status_code=400, detail="Input text cannot be empty.")

    logger.info("request_id=%s event=summarize_start input_chars=%s", request_id, len(req.text))

    prompt = (
        "You are a concise text summarization system.\n"
        "Return ONLY 3 to 5 bullet points.\n"
        "Each bullet must start with '- '.\n"
        "Do not return paragraphs.\n"
        "Do not add introductions or conclusions.\n\n"
        f"Text:\n{req.text}"
    )

    try:
        response = client.models.generate_content(
            model=MODEL,
            contents=prompt,
        )
    except Exception as e:
        logger.exception("request_id=%s event=model_error error=%s", request_id, str(e))
        raise HTTPException(status_code=500, detail="Failed to generate summary.")

    summary = response.text.strip() if response.text else ""
    if not summary:
        raise HTTPException(status_code=500, detail="Model returned empty response.")

    lines = [line.strip() for line in summary.splitlines() if line.strip()]
    bullet_lines = [line if line.startswith("- ") else f"- {line.lstrip('- ').strip()}" for line in lines]
    cleaned_summary = "\n".join(bullet_lines[:5])

    logger.info("request_id=%s event=summarize_success output_chars=%s", request_id, len(cleaned_summary))

    return SummarizeResponse(
        request_id=request_id,
        summary=cleaned_summary,
    )