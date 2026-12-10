from fastapi import APIRouter
from pydantic import BaseModel, Field

from services.chat_service import analyze_chat_evidence
from services.ai_analysis import explain_evidence

router = APIRouter(prefix="/api/analyze", tags=["Chat Analyzer"])


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=5000)


@router.post("/chat")
def analyze_chat(body: ChatRequest):
    evidence = analyze_chat_evidence(body.message)
    analysis = explain_evidence("chat message", evidence)
    return {"input_type": "chat", "evidence": evidence, "analysis": analysis}