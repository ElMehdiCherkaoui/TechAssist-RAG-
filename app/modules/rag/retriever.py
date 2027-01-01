from langchain_core.documents import Document
from app.core.config import get_settings
from app.modules.rag.vectorstore import get_vectorstore


def get_relevant_chunks(query: str, top_k: int | None = None):
    settings = get_settings()
    k = top_k or settings.TOP_K
    retriever = get_vectorstore().as_retriever(search_kwargs={"k": k})
    return retriever.invoke(query)