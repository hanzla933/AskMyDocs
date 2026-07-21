# Question embedding, similarity search, and LLM answer generation with citations
from langchain_google_genai import ChatGoogleGenerativeAI

from app.config import settings
from app.vectorstore import get_vectorstore
from app.models import AskRequest, AskResponse, Citation

llm = ChatGoogleGenerativeAI(
    model=settings.llm_model,
    google_api_key=settings.gemini_api_key,
)

PROMPT_TEMPLATE = """You are a helpful assistant answering questions using only the context below.
If the answer isn't in the context, say you don't know — do not make anything up.

Context:
{context}
Question: {question}
Answer:"""

def ask_question(question: str) -> AskResponse:
    vectorstore = get_vectorstore()
    docs = vectorstore.similarity_search(question, k=settings.top_k)

    if not docs:
        return AskResponse(
            answer="I couldn't find anything relevant in the uploaded documents.",
            citations=[],
        )
    
    context = "\n\n".join(doc.page_content for doc in docs)
    prompt = PROMPT_TEMPLATE.format(context=context, question=question)

    response = llm.invoke(prompt)
    citations = [
        Citation(
            snippet=doc.page_content[:200],
            source=doc.metadata.get("source", "unknown"),
            page=doc.metadata.get("page", 0),
        )
        for doc in docs
    ]

    return AskResponse(answer=response.content, citations=citations)