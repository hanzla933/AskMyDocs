# PDF text extraction, chunking, and embedding/ingestion into the vector store
import fitz # PyMuPDF
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_core.documents import Document
from app.config import settings
from app.vectorstore import get_vectorstore


def ingest_pdf(file_path: str, filename: str)-> int:
   doc = fitz.open(file_path)
   splitter = RecursiveCharacterTextSplitter(
      chunk_size = settings.chunk_size,
      chunk_overlap = settings.chunk_overlap
   )

   chunks: list[Document] = []
   for page_number, page in enumerate(doc,start=1 ):
      text = page.get_text()
      if not text.strip():
         continue
      for piece in splitter.split_text(text):
         chunks.append(Document(
            page_content=piece,
            metadata={"source": filename, "page": page_number}
         ))
   doc.close()

   if chunks:
      get_vectorstore().add_documents(chunks)
   return len(chunks)