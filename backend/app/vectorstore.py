# Chroma vector store setup + embeddings client
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_chroma import Chroma

from app.config import settings

embeddings = GoogleGenerativeAIEmbeddings(
    model=settings.embedding_model,
    google_api_key=settings.gemini_api_key,
)

def get_vectorstore() -> Chroma:
    return Chroma(
        collection_name = "askmydocs",
        embedding_function = embeddings,
        persist_directory = settings.chroma_persist_dir,
    )