
from io import BytesIO

def extract_text(file_bytes: bytes, is_pdf: bool = False) -> str:
    try:
        if is_pdf:
            import fitz
            import pytesseract
            from PIL import Image

            pdf = fitz.open(stream=file_bytes, filetype="pdf")
            pages_text = []

            for page in pdf:
                page_text = page.get_text().strip()

                # If the PDF page is scanned, use OCR
                if not page_text:
                    pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))
                    image = Image.open(
                        BytesIO(pix.tobytes("png"))
                    ).convert("RGB")
                    page_text = pytesseract.image_to_string(image)

                pages_text.append(page_text)

            pdf.close()
            return "\n".join(pages_text)

        from PIL import Image
        import pytesseract

        image = Image.open(BytesIO(file_bytes)).convert("RGB")
        return pytesseract.image_to_string(image)

    except ImportError as exc:
        raise RuntimeError(
            "Missing package. Install PyMuPDF, Pillow and pytesseract."
        ) from exc
    except Exception as exc:
        raise RuntimeError(f"Could not read the uploaded file: {exc}") from exc
