import io
import pymupdf


def extract_pdf(pdf_bytes: bytes) -> dict:
    """Extract selectable text from a PDF. OCR is not included."""
    if not pdf_bytes:
        raise ValueError("The uploaded PDF is empty.")

    try:
        document = pymupdf.open(stream=io.BytesIO(pdf_bytes), filetype="pdf")
    except Exception as exc:
        raise ValueError(f"Could not open PDF: {exc}") from exc

    if document.is_encrypted:
        document.close()
        raise ValueError("This PDF is password-protected. Upload an unlocked PDF.")

    pages = []
    try:
        for index, page in enumerate(document, start=1):
            text = page.get_text("text").strip()
            if text:
                pages.append(f"[Source page {index}]\n{text}")
        page_count = document.page_count
    finally:
        document.close()

    extracted = "\n\n".join(pages).strip()
    if not extracted:
        raise ValueError("No selectable text found. This may be a scanned PDF; OCR is not implemented in this MVP.")

    if len(extracted) < 300:
        raise ValueError("Very little text was extracted. Check whether the PDF contains readable text.")

    return {"text": extracted, "page_count": page_count}
