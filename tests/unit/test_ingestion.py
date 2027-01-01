from unittest.mock import MagicMock, patch
import pytest
from langchain_core.documents import Document

from app.core.exceptions import DocumentIngestionError
from app.modules.rag.ingestion import chunk_documents, clean_text, load_and_clean_pdf


def test_clean_text_fixes_hyphenation_and_spaces():
    raw = "Check   the   net-\nwork   connec-\n  tivity.\n\n\n\n\nStep 2:  Ping."
    cleaned = clean_text(raw)
    assert cleaned == "Check the network connectivity.\n\nStep 2: Ping."


def test_clean_text_normalizes_special_and_control_characters():
    cleaned = clean_text("The ﬁrst\u00a0line.\x00")
    assert cleaned == "The first line."


def test_load_and_clean_pdf_missing_file():
    with pytest.raises(DocumentIngestionError):
        load_and_clean_pdf("non_existent_handbook.pdf")


@patch("app.modules.rag.ingestion.PdfReader")
def test_load_and_clean_pdf_skips_blank_pages_and_keeps_metadata(mock_reader_cls, tmp_path):
    fake_pdf = tmp_path / "handbook.pdf"
    fake_pdf.write_bytes(b"%PDF-1.4 fake")

    blank_page = MagicMock()
    blank_page.extract_text.return_value = "   \n  "

    valid_page = MagicMock()
    valid_page.extract_text.return_value = "Troubleshooting DNS issues requires flushing the local resolver cache first."

    mock_reader = MagicMock()
    mock_reader.pages = [blank_page, valid_page]
    mock_reader_cls.return_value = mock_reader

    docs = load_and_clean_pdf(fake_pdf)
    assert len(docs) == 1
    assert docs[0].metadata == {"source": "handbook.pdf", "page": 2}


def test_chunk_documents_preserves_metadata_and_adds_index():
    long_text = ("Step 1: Verify physical link and NIC status. " * 30).strip()
    pages = [Document(page_content=long_text, metadata={"source": "handbook.pdf", "page": 7})]

    chunks = chunk_documents(pages)
    assert len(chunks) >= 2
    for idx, chunk in enumerate(chunks):
        assert chunk.metadata["source"] == "handbook.pdf"
        assert chunk.metadata["page"] == 7
        assert chunk.metadata["chunk_index"] == idx