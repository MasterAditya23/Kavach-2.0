from fastapi import APIRouter, File, HTTPException, UploadFile

from services.qr_service import decode_qr_image
from services.url_service import analyze_url
from services.ai_analysis import explain_evidence

router = APIRouter(prefix="/api/analyze", tags=["QR Scanner"])

ALLOWED_TYPES = {"image/png", "image/jpeg", "image/webp"}
MAX_BYTES = 5 * 1024 * 1024  # 5 MB


@router.post("/qr")
async def analyze_qr(file: UploadFile = File(...)):
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(status_code=400, detail="Upload a PNG, JPG or WEBP image")

    data = await file.read()
    if len(data) > MAX_BYTES:
        raise HTTPException(status_code=413, detail="Image is too large (max 5 MB)")

    decoded = decode_qr_image(data)
    if decoded is None:
        raise HTTPException(status_code=422, detail="No QR code found in this image")

    evidence = analyze_url(decoded)
    analysis = explain_evidence("QR code link", evidence)
    return {
        "input_type": "qr",
        "decoded_data": decoded,
        "evidence": evidence,
        "analysis": analysis,
    }