import re
import unicodedata
from pathlib import Path
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from pypdf import PdfReader

from app.core.config import get_settings
from app.core.exceptions import DocumentIngestionError


def clean_text(text: str):
    text = unicodedata.normalize("NFKC", text)
    text = text.replace("\u00a0", " ").replace("\u00ad", "")
    text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", "", text)
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"(\w+)-\s*\n\s*(\w+)", r"\1\2", text)  
    text = re.sub(r"[ \t]+", " ", text)                 
    text = re.sub(r"\n{3,}", "\n\n", text)              
    return text.strip()


def load_and_clean_pdf(pdf_path: str | Path) :
    path = Path(pdf_path)
    if not path.exists():
        raise DocumentIngestionError(f"PDF not found: {path}")

    reader = PdfReader(str(path))
    pages: list[Document] = []

    for page_num, page in enumerate(reader.pages, start=1):
        cleaned = clean_text(page.extract_text() or "")
        if len(cleaned) < 30:  
            continue

        pages.append(
            Document(
                page_content=cleaned,
                metadata={"source": path.name, "page": page_num},
            )
        )

    if not pages:
        raise DocumentIngestionError("No readable text found in PDF")
    return pages


def chunk_documents(pages: list[Document]):
    settings = get_settings()
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=settings.CHUNK_SIZE,
        chunk_overlap=settings.CHUNK_OVERLAP,
        separators=["\n\n", "\n", ". ", " ", ""],
    )
    chunks = splitter.split_documents(pages)
    for i, chunk in enumerate(chunks):
        chunk.metadata["chunk_index"] = i
    return chunks