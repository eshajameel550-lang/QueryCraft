from pathlib import Path
import sys

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

BASE_DIR = Path(__file__).resolve().parent.parent
PROJECT_ROOT = BASE_DIR.parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.app.matcher import FAQMatcher
from backend.app.schemas import ChatRequest, ChatResponse, HealthResponse

FAQ_FILE_PATH = BASE_DIR / "data" / "faqs.json"
FRONTEND_DIR = PROJECT_ROOT / "frontend"

app = FastAPI(
    title="QueryCraft — FrameCraft Studio FAQ Assistant",
    description="NLP-powered FAQ chatbot for FrameCraft Studio photography and videography services.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

_matcher: FAQMatcher | None = None


def get_matcher() -> FAQMatcher:
    global _matcher
    if _matcher is None:
        _matcher = FAQMatcher(faq_file_path=FAQ_FILE_PATH, threshold=0.16)
    return _matcher


if FRONTEND_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR)), name="static")


@app.get("/", include_in_schema=False)
async def serve_frontend() -> FileResponse:
    index_file = FRONTEND_DIR / "index.html"
    if not index_file.exists():
        raise HTTPException(status_code=404, detail="frontend/index.html not found.")
    return FileResponse(str(index_file))


@app.get("/api/health", response_model=HealthResponse)
async def health_check() -> HealthResponse:
    active_matcher = get_matcher()
    return HealthResponse(status="ok", faq_count=len(active_matcher.faqs))


@app.post("/api/chat", response_model=ChatResponse)
async def chat_endpoint(payload: ChatRequest) -> ChatResponse:
    active_matcher = get_matcher()
    result = active_matcher.get_best_match(payload.message)
    return ChatResponse(**result)