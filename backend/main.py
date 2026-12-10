from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

load_dotenv()

from services.gemini import ask_gemini

app = FastAPI(
    title="Kavach 2.0 API",
    description="Multi-vector fraud detection: QR, APK and chat analysis",
    version="2.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

from routers.chat import router as chat_router
from routers.qr import router as qr_router
from routers.apk import router as apk_router
app.include_router(chat_router)
app.include_router(qr_router)
app.include_router(apk_router)

@app.get("/")
def root():
    return {"app": "Kavach 2.0", "status": "running"}


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.get("/api/test-gemini")
def test_gemini():
    try:
        reply = ask_gemini('Reply only in JSON like {"message": "Kavach is working"}')
        return {"gemini_reply": reply}
    except Exception as e:
        return {"error": str(e)}