import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.core.config import get_settings
from app.modules.rag.ingestion import chunk_documents, load_and_clean_pdf
from app.modules.rag.vectorstore import save_chunks_to_chroma


def main():
    settings = get_settings()
    pages = load_and_clean_pdf(settings.PDF_PATH)
    chunks = chunk_documents(pages)
    total = save_chunks_to_chroma(chunks)
    print(f"Done! Indexed {total} chunks from {len(pages)} pages into ChromaDB.")


if __name__ == "__main__":
    main()