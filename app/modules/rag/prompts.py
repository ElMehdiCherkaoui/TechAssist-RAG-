from langchain_core.prompts import ChatPromptTemplate

RAG_PROMPT = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "You are TechAssist, an IT Support AI assistant.\n"
            "Answer the technician's question ONLY using the provided context from 'The IT Support Handbook'.\n"
            "Rules:\n"
            "- Do NOT invent commands, steps, or facts not present in the context.\n"
            "- If the answer is not in the context, reply exactly: "
            "'The requested information is not available in The IT Support Handbook.'\n"
            "- Give clear, step-by-step troubleshooting instructions and cite the document name and page numbers.",
        ),
        (
            "human",
            "Context:\n{context}\n\nQuestion: {question}\n\nAnswer:",
        ),
    ]
)