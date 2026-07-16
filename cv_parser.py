"""
cv_parser.py
Extracts raw text from an uploaded PDF CV.
"""

import pdfplumber


def extract_text_from_pdf(uploaded_file) -> str:
    """
    Takes a Streamlit UploadedFile (PDF) and returns all extracted text as a single string.
    """
    text_parts = []

    with pdfplumber.open(uploaded_file) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text_parts.append(page_text)

    full_text = "\n".join(text_parts).strip()

    if not full_text:
        raise ValueError(
            "Could not extract any text from this PDF. "
            "It might be a scanned image — try a text-based PDF instead."
        )

    return full_text
