# AskMyDocs — RAG Chatbot on PDFs

Ask plain-English questions over private PDF documents (policy manuals, contracts,
handbooks, catalogs) and get answers grounded in and cited to those documents.

## Flow

```
PDF -> Extract Text -> Split into Chunks -> Embeddings -> Vector DB
                                                              |
User Question -> Embedding -> Similar Chunks -> LLM -> Answer + Page Citations
```

## Stack

- PDF extraction: PyMuPDF
- Chunking: LangChain
- Embeddings: OpenAI `text-embedding-3-small`
- Vector DB: Chroma (local)
- LLM: OpenAI GPT-4o mini (or Claude/Ollama)
- Backend: FastAPI
- Frontend: HTML/CSS/JS

## Structure

```
backend/
  app/
    main.py          FastAPI entrypoint
    config.py         Settings / env vars
    ingest.py          PDF extraction + chunking + embedding
    vectorstore.py    Chroma client
    query.py            Retrieval + LLM answer generation
    models.py         Request/response schemas
  data/
    uploads/            Uploaded PDFs (gitignored)
    chroma/              Vector DB persistence (gitignored)
  requirements.txt
  .env.example
frontend/
  index.html
  style.css
  script.js
```

## Status

Project scaffolding only — implementation in progress.
