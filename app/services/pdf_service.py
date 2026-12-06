import io
import pdfplumber


def extract_pdf_content(pdf_bytes: bytes) -> list:
    pages = []
    with pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:
        for page_number, page in enumerate(pdf.pages,start=1):
            pages.append({"page_number": page_number,"text": page.extract_text() or "",
                          "tables": page.extract_tables()})
            return pages