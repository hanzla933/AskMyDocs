import { useEffect, useRef, useState } from 'react'
import './App.css'

const API_BASE = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000'

function formatBytes(chunkCount) {
  return `${chunkCount} chunk${chunkCount === 1 ? '' : 's'}`
}

function Citation({ citation }) {
  const [open, setOpen] = useState(false)
  return (
    <div className={`citation ${open ? 'open' : ''}`}>
      <button
        type="button"
        className="citation-toggle"
        onClick={() => setOpen((o) => !o)}
      >
        <span className="citation-source">{citation.source}</span>
        <span className="citation-page">p.{citation.page}</span>
      </button>
      {open && <p className="citation-snippet">{citation.snippet}</p>}
    </div>
  )
}

function Message({ message }) {
  return (
    <div className={`message ${message.role}`}>
      <div className="bubble">
        {message.pending ? (
          <span className="dots">
            <span />
            <span />
            <span />
          </span>
        ) : (
          <>
            <p>{message.text}</p>
            {message.citations && message.citations.length > 0 && (
              <div className="citations">
                {message.citations.map((c, i) => (
                  <Citation key={i} citation={c} />
                ))}
              </div>
            )}
          </>
        )}
      </div>
    </div>
  )
}

function App() {
  const [documents, setDocuments] = useState([])
  const [messages, setMessages] = useState([])
  const [question, setQuestion] = useState('')
  const [isUploading, setIsUploading] = useState(false)
  const [isAsking, setIsAsking] = useState(false)
  const [error, setError] = useState('')
  const fileInputRef = useRef(null)
  const chatLogRef = useRef(null)

  const fetchDocuments = async () => {
    try {
      const res = await fetch(`${API_BASE}/documents`)
      if (!res.ok) return
      const data = await res.json()
      setDocuments(data.documents)
    } catch {
      // backend not reachable yet; silently ignore on initial load
    }
  }

  useEffect(() => {
    fetchDocuments()
  }, [])

  useEffect(() => {
    chatLogRef.current?.scrollTo({ top: chatLogRef.current.scrollHeight, behavior: 'smooth' })
  }, [messages])

  const handleFileChange = async (e) => {
    const file = e.target.files[0]
    if (!file) return
    e.target.value = ''
    setError('')
    setIsUploading(true)

    const formData = new FormData()
    formData.append('file', file)

    try {
      const res = await fetch(`${API_BASE}/upload`, { method: 'POST', body: formData })
      if (!res.ok) {
        const detail = await res.json().catch(() => null)
        throw new Error(detail?.detail || 'Upload failed')
      }
      const data = await res.json()
      await fetchDocuments()
      setMessages((prev) => [
        ...prev,
        {
          role: 'system',
          text: `Uploaded "${data.filename}" — ${data.chunks_indexed} chunks indexed.`,
        },
      ])
    } catch (err) {
      setError(err.message)
    } finally {
      setIsUploading(false)
    }
  }

  const handleAsk = async (e) => {
    e.preventDefault()
    const trimmed = question.trim()
    if (!trimmed || isAsking) return

    setError('')
    setQuestion('')
    setMessages((prev) => [
      ...prev,
      { role: 'user', text: trimmed },
      { role: 'assistant', pending: true },
    ])
    setIsAsking(true)

    try {
      const res = await fetch(`${API_BASE}/ask`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ question: trimmed }),
      })
      if (!res.ok) {
        const detail = await res.json().catch(() => null)
        throw new Error(detail?.detail || 'Failed to get an answer')
      }
      const data = await res.json()
      setMessages((prev) => {
        const next = [...prev]
        next[next.length - 1] = {
          role: 'assistant',
          text: data.answer,
          citations: data.citations,
        }
        return next
      })
    } catch (err) {
      setMessages((prev) => prev.slice(0, -1))
      setError(err.message)
    } finally {
      setIsAsking(false)
    }
  }

  const hasDocuments = documents.length > 0

  return (
    <div className="app">
      <aside className="sidebar">
        <div className="brand">
          <h1>AskMyDocs</h1>
          <p>Chat with your PDFs</p>
        </div>

        <label className={`upload-button ${isUploading ? 'loading' : ''}`}>
          <input
            type="file"
            accept="application/pdf"
            ref={fileInputRef}
            onChange={handleFileChange}
            disabled={isUploading}
            hidden
          />
          {isUploading ? 'Uploading…' : '+ Upload PDF'}
        </label>

        <div className="documents-list">
          <h2>Documents</h2>
          {documents.length === 0 ? (
            <p className="empty-hint">No documents yet.</p>
          ) : (
            <ul>
              {documents.map((doc) => (
                <li key={doc.filename}>
                  <span className="doc-name" title={doc.filename}>
                    {doc.filename}
                  </span>
                  <span className="doc-count">{formatBytes(doc.chunk_count)}</span>
                </li>
              ))}
            </ul>
          )}
        </div>
      </aside>

      <main className="chat">
        <div className="chat-log" ref={chatLogRef}>
          {messages.length === 0 ? (
            <div className="empty-state">
              <p>Upload a PDF, then ask a question about it.</p>
            </div>
          ) : (
            messages.map((m, i) =>
              m.role === 'system' ? (
                <div key={i} className="system-note">
                  {m.text}
                </div>
              ) : (
                <Message key={i} message={m} />
              ),
            )
          )}
        </div>

        {error && <div className="error-banner">{error}</div>}

        <form className="ask-form" onSubmit={handleAsk}>
          <input
            type="text"
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            placeholder={hasDocuments ? 'Ask a question about your document…' : 'Upload a PDF first…'}
            disabled={!hasDocuments || isAsking}
          />
          <button type="submit" disabled={!hasDocuments || isAsking || !question.trim()}>
            Ask
          </button>
        </form>
      </main>
    </div>
  )
}

export default App
