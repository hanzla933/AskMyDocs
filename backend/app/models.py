# Pydantic request/response schemas (UploadResponse, AskRequest, AskResponse, etc.)
from pydantic import BaseModel

class UploadResponse(BaseModel):
    filename: str
    chunks_indexed: int
    message: str

class AskRequest(BaseModel):
    question: str 

class Citation(BaseModel):
    snippet: str
    source: str
    page: int

class AskResponse(BaseModel):
    answer: str
    citations: list[Citation]

class DocumentInfo(BaseModel):
    filename: str
    chunk_count: int

class DocumentResponse(BaseModel):
    documents: list[DocumentInfo]

class HealthResponse(BaseModel):
    status: str        
  