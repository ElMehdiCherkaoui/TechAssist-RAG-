from langchain_core.documents import Document
from langchain_groq import ChatGroq
from langchain_openai import ChatOpenAI

from app.core.config import get_settings
from app.core.exceptions import RAGPipelineError
from app.modules.history.schemas import SourceCitation
from app.modules.rag.prompts import RAG_PROMPT
from app.modules.rag.retriever import get_relevant_chunks

FALLBACK_MESSAGE = "The requested information is not available in The IT Support Handbook."


def _build_llm():
    settings = get_settings()
    if not settings.LLM_API_KEY:
        raise RAGPipelineError("LLM_API_KEY is missing in .env")

    if settings.LLM_PROVIDER.lower() == "groq":
        return ChatGroq(
            api_key=settings.LLM_API_KEY,
            model=settings.LLM_MODEL_NAME,
            temperature=settings.LLM_TEMPERATURE,
        )

    return ChatOpenAI(
        api_key=settings.LLM_API_KEY,
        model=settings.LLM_MODEL_NAME,
        base_url=settings.LLM_BASE_URL or None,
        temperature=settings.LLM_TEMPERATURE,
    )


def _format_docs(docs: list[Document]):
    parts = []
    for doc in docs:
        src = doc.metadata.get("source", "The_IT_Support_Handbook.pdf")
        page = doc.metadata.get("page", "?")
        parts.append(f"[Source: {src}, page {page}]\n{doc.page_content}")
    return "\n\n---\n\n".join(parts)


class RAGService:
    def __init__(self, llm=None):
        self.llm = llm

    def ask(self, question: str):
        docs = get_relevant_chunks(question)
        if not docs:
            return FALLBACK_MESSAGE, []

        context = _format_docs(docs)
        llm = self.llm or _build_llm()
        chain = RAG_PROMPT | llm

        try:
            response = chain.invoke({"context": context, "question": question})
            answer = response.content.strip()
        except Exception as exc:
            raise RAGPipelineError(f"LLM generation error: {exc}") from exc

        seen = set()
        sources: list[SourceCitation] = []
        for doc in docs:
            doc_name = str(doc.metadata.get("source", "The_IT_Support_Handbook.pdf"))
            page_num = int(doc.metadata.get("page", 0))
            if (doc_name, page_num) not in seen:
                seen.add((doc_name, page_num))
                sources.append(
                    SourceCitation(
                        document=doc_name,
                        page=page_num,
                        score=1.0,
                        excerpt=doc.page_content[:180] + "...",
                    )
                )

        return answer, sources