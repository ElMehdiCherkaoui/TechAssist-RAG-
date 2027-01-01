import hashlib
from langchain_chroma import Chroma
from langchain_core.documents import Document

from app.core.config import get_settings
from app.modules.rag.embeddings import get_embedding_model


def get_vectorstore():
    settings = get_settings()
    return Chroma(
        collection_name=settings.CHROMA_COLLECTION_NAME,
        embedding_function=get_embedding_model(),
        persist_directory=settings.CHROMA_PERSIST_DIR,
    )


def save_chunks_to_chroma(chunks: list[Document]):
    if not chunks:
        return 0
    vectorstore = get_vectorstore()
    ids = [
        hashlib.sha256(
            f"{c.metadata['source']}:{c.metadata['page']}:{c.metadata['chunk_index']}".encode()
        ).hexdigest()
        for c in chunks
    ]
    vectorstore.add_documents(documents=chunks, ids=ids)
    return len(chunks)