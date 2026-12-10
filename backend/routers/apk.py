from fastapi import APIRouter, File, HTTPException, UploadFile

from services.apk_service import analyze_apk_bytes
from services.ai_analysis import explain_evidence

router = APIRouter(prefix="/api/analyze", tags=["APK Analyzer"])

MAX_BYTES = 50 * 1024 * 1024  # 50 MB


@router.post("/apk")
async def analyze_apk(file: UploadFile = File(...)):
    if not file.filename or not file.filename.lower().endswith(".apk"):
        raise HTTPException(status_code=400, detail="Upload a file ending in .apk")

    data = await file.read()
    if len(data) > MAX_BYTES:
        raise HTTPException(status_code=413, detail="APK is too large (max 50 MB)")

    try:
        evidence = analyze_apk_bytes(data)
    except Exception:
        raise HTTPException(status_code=422, detail="This file could not be read as an Android app")

    analysis = explain_evidence("Android app (APK)", evidence)
    return {"input_type": "apk", "evidence": evidence, "analysis": analysis}