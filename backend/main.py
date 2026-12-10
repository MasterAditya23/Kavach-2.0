import os

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

load_dotenv()

from routers.chat import router as chat_router
from routers.qr import router as qr_router
from routers.apk import router as apk_router

app = FastAPI(
    title="Kavach 2.0 API",
    description="Multi-vector fraud detection: QR, APK and chat analysis",
    version="2.0.0",
)

# Comma-separated list of websites allowed to call this backend.
# Locally this uses the default. On Render, we set ALLOWED_ORIGINS to include the Vercel link.
DEFAULT_ORIGINS = "http://localhost:5173,http://127.0.0.1:5173"
ALLOWED_ORIGINS = [
    origin.strip()
    for origin in os.getenv("ALLOWED_ORIGINS", DEFAULT_ORIGINS).split(",")
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(chat_router)
app.include_router(qr_router)
app.include_router(apk_router)


@app.get("/")
def root():
    return {"app": "Kavach 2.0", "status": "running"}


@app.get("/api/health")
def health():
    return {"status": "ok"}