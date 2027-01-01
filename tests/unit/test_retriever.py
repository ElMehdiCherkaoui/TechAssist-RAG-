from unittest.mock import MagicMock, patch
from langchain_core.documents import Document
from langchain_core.messages import AIMessage
from langchain_core.runnables import RunnableLambda

from app.modules.rag.retriever import get_relevant_chunks
from app.modules.rag.service import FALLBACK_MESSAGE, RAGService
from app.modules.rag.vectorstore import save_chunks_to_chroma


@patch("app.modules.rag.vectorstore.get_vectorstore")
def test_save_chunks_to_chroma_generates_deterministic_ids(mock_get_vs):
    mock_vs = MagicMock()
    mock_get_vs.return_value = mock_vs

    chunks = [
        Document(page_content="Reset TCP/IP stack", metadata={"source": "doc.pdf", "page": 1, "chunk_index": 0}),
        Document(page_content="Flush DNS cache", metadata={"source": "doc.pdf", "page": 2, "chunk_index": 1}),
    ]
    count = save_chunks_to_chroma(chunks)

    assert count == 2
    mock_vs.add_documents.assert_called_once()
    call_kwargs = mock_vs.add_documents.call_args.kwargs
    assert len(call_kwargs["ids"]) == 2
    assert len(set(call_kwargs["ids"])) == 2


@patch("app.modules.rag.retriever.get_vectorstore")
def test_get_relevant_chunks_respects_top_k(mock_get_vs):
    mock_retriever = MagicMock()
    mock_retriever.invoke.return_value = [
        Document(page_content="Chunk A", metadata={"source": "doc.pdf", "page": 3})
    ]
    mock_vs = MagicMock()
    mock_vs.as_retriever.return_value = mock_retriever
    mock_get_vs.return_value = mock_vs

    results = get_relevant_chunks("DNS failure", top_k=3)
    mock_vs.as_retriever.assert_called_once_with(search_kwargs={"k": 3})
    assert len(results) == 1
    assert results[0].metadata["page"] == 3


@patch("app.modules.rag.service.get_relevant_chunks")
def test_rag_service_returns_fallback_when_no_context(mock_retrieve):
    mock_retrieve.return_value = []
    answer, sources = RAGService(llm=MagicMock()).ask("How to bake bread?")
    assert answer == FALLBACK_MESSAGE
    assert sources == []


@patch("app.modules.rag.service.get_relevant_chunks")
def test_rag_service_returns_answer_and_deduplicated_citations(mock_retrieve):
    mock_retrieve.return_value = [
        Document(page_content="Run ipconfig /flushdns", metadata={"source": "manual.pdf", "page": 12}),
        Document(page_content="Restart DNS Client service", metadata={"source": "manual.pdf", "page": 12}),
    ]
    def respond(prompt):
        assert "manual.pdf, page 12" in prompt.to_string()
        return AIMessage(content="Run ipconfig /flushdns (manual.pdf, page 12).")

    fake_llm = RunnableLambda(respond)

    answer, sources = RAGService(llm=fake_llm).ask("How to clear DNS?")
    assert "ipconfig /flushdns" in answer
    assert len(sources) == 1
    assert sources[0].document == "manual.pdf"
    assert sources[0].page == 12