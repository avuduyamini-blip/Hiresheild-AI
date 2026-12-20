
from fastapi import APIRouter, UploadFile, File, HTTPException
from services.detector import analyze_offer
from services.ocr import extract_text

router = APIRouter()

@router.post("/upload")
async def upload_offer(file: UploadFile = File(...)):
    filename = (file.filename or "").lower()

    is_pdf = (
        filename.endswith(".pdf")
        or file.content_type == "application/pdf"
    )

    allowed_images = {
        "image/png",
        "image/jpeg",
        "image/jpg",
        "image/webp"
    }

    if not is_pdf and file.content_type not in allowed_images:
        raise HTTPException(
            status_code=415,
            detail="Upload a PDF, PNG, JPG or WEBP file."
        )

    content = await file.read()

    if len(content) > 5 * 1024 * 1024:
        raise HTTPException(
            status_code=413,
            detail="File must be smaller than 5 MB."
        )

    try:
        text = extract_text(content, is_pdf=is_pdf)
    except RuntimeError as exc:
        raise HTTPException(status_code=422, detail=str(exc))

    if not text.strip():
        raise HTTPException(
            status_code=422,
            detail="No readable text found in this file."
        )

    result = analyze_offer(text, "")
    result["extracted_text"] = text
    result["input_type"] = "pdf_text" if is_pdf else "screenshot_ocr"

    return result

