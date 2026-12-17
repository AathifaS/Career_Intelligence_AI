
from io import BytesIO

from pypdf import PdfReader
from docx import Document


MAX_PAGES = 2


def extract_text_from_pdf(file):
    """Extract text from a PDF and enforce the page limit."""

    file.seek(0)
    reader = PdfReader(file)

    if len(reader.pages) > MAX_PAGES:
        return "ERROR: Your resume exceeds the 2-page limit. Please upload a resume of no more than 2 pages."

    text_parts = []

    for page in reader.pages:
        page_text = page.extract_text()

        if page_text:
            text_parts.append(page_text)

    text = "\n".join(text_parts).strip()

    if not text:
        return "ERROR: No readable text could be extracted. Your PDF may be scanned or image-based. Please upload a text-based PDF."

    return text


def extract_text_from_docx(file):
    """Extract text from a DOCX document."""

    file.seek(0)
    document = Document(BytesIO(file.getvalue()))

    text_parts = []

    for paragraph in document.paragraphs:
        if paragraph.text.strip():
            text_parts.append(paragraph.text)

    # Include text inside tables, which are common in resumes.
    for table in document.tables:
        for row in table.rows:
            for cell in row.cells:
                if cell.text.strip():
                    text_parts.append(cell.text)

    text = "\n".join(text_parts).strip()

    if not text:
        return "ERROR: No readable text could be extracted from this Word document."

    return text


def extract_resume_text(file):
    """Extract resume text based on the uploaded file type."""

    file_name = file.name.lower()

    try:
        if file_name.endswith(".pdf"):
            return extract_text_from_pdf(file)

        elif file_name.endswith(".docx"):
            return extract_text_from_docx(file)

        else:
            return "ERROR: Unsupported file type. Please upload a PDF or DOCX file."

    except Exception:
        return (
            "ERROR: The file could not be read. "
            "Please upload a valid, unprotected PDF or DOCX document."
        )
