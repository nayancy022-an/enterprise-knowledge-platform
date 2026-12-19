import { useEffect, useRef, useState } from 'react'
import {
  UploadCloud,
  FileText,
  Trash2,
  Send,
  Bot,
  LoaderCircle,
  RefreshCw,
} from 'lucide-react'

import api from '../api/axios'
import Navbar from '../components/Navbar'
import { useAuth } from '../context/useAuth'

function Dashboard() {
  const { user } = useAuth()

  const [documents, setDocuments] = useState([])
  const [loading, setLoading] = useState(true)
  const [uploading, setUploading] = useState(false)
  const [deletingFile, setDeletingFile] = useState('')
  const [question, setQuestion] = useState('')
  const [chatLoading, setChatLoading] = useState(false)
  const [messages, setMessages] = useState([])
  const [error, setError] = useState('')

  const fileInputRef = useRef(null)

  const fetchDocuments = async () => {
    setLoading(true)

    try {
      const response = await api.get('/documents/')
      setDocuments(response.data.documents || [])
      setError('')
    } catch (err) {
      setError(
        err.response?.data?.detail || 'Could not load documents.'
      )
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchDocuments()
  }, [])

  const handleUpload = async (event) => {
    const file = event.target.files?.[0]

    if (!file) return

    if (!file.name.toLowerCase().endsWith('.pdf')) {
      setError('Only PDF files are supported.')
      event.target.value = ''
      return
    }

    const formData = new FormData()
    formData.append('file', file)

    setUploading(true)
    setError('')

    try {
      const response = await api.post(
        '/documents/upload',
        formData,
        {
          headers: {
            'Content-Type': 'multipart/form-data',
          },
        }
      )

      await fetchDocuments()

      setMessages((previous) => [
        ...previous,
        {
          role: 'assistant',
          answer: `${response.data.filename} uploaded successfully. ${response.data.processed_pages} pages processed and ${response.data.stored_chunks} chunks stored.`,
          sources: [],
        },
      ])
    } catch (err) {
      setError(
        err.response?.data?.detail || 'PDF upload failed.'
      )
    } finally {
      setUploading(false)
      event.target.value = ''
    }
  }

  const handleDelete = async (filename) => {
    const confirmed = window.confirm(
      `Are you sure you want to delete ${filename}?`
    )

    if (!confirmed) return

    setDeletingFile(filename)
    setError('')

    try {
      await api.delete(
        `/documents/${encodeURIComponent(filename)}`
      )
      await fetchDocuments()
    } catch (err) {
      setError(
        err.response?.data?.detail || 'Could not delete document.'
      )
    } finally {
      setDeletingFile('')
    }
  }

  const handleAskAI = async (event) => {
    event.preventDefault()

    const userQuestion = question.trim()

    if (!userQuestion || chatLoading) return

    setMessages((previous) => [
      ...previous,
      {
        role: 'user',
        answer: userQuestion,
        sources: [],
      },
    ])

    setQuestion('')
    setChatLoading(true)

    try {
      const response = await api.post('/rag-chat', {
        question: userQuestion,
        top_k: 3,
      })

      setMessages((previous) => [
        ...previous,
        {
          role: 'assistant',
          answer: response.data.answer,
          sources: response.data.sources || [],
        },
      ])
    } catch (err) {
      setMessages((previous) => [
        ...previous,
        {
          role: 'assistant',
          answer:
            err.response?.data?.detail ||
            'Sorry, I could not process your question. Please try again.',
          sources: [],
        },
      ])
    } finally {
      setChatLoading(false)
    }
  }

  const totalChunks = documents.reduce(
    (total, document) => total + document.total_chunks,
    0
  )

  return (
    <div className="app-layout">
      <Navbar />

      <main className="dashboard-main">
        <header className="topbar">
          <div>
            <span className="topbar-label">
              WORKSPACE / OVERVIEW
            </span>
            <h2>Dashboard</h2>
          </div>

          <div className="topbar-profile">
            <div className="profile-avatar">
              {user?.email?.charAt(0).toUpperCase() || 'U'}
            </div>
            <span>{user?.email || 'User'}</span>
          </div>
        </header>

        <section className="welcome-section">
          <div>
            <span className="welcome-label">
              YOUR KNOWLEDGE WORKSPACE
            </span>
            <h1>Welcome back!</h1>
            <p>
              Everything you need to manage and explore your knowledge.
            </p>
          </div>
        </section>

        {error && (
          <div className="dashboard-error">
            {error}
          </div>
        )}

        <section className="stats-grid">
          <div className="stat-card">
            <div className="stat-icon blue">
              <FileText size={21} />
            </div>
            <span>Total Documents</span>
            <h2>{loading ? '...' : documents.length}</h2>
          </div>

          <div className="stat-card">
            <div className="stat-icon purple">
              <Bot size={21} />
            </div>
            <span>Knowledge Chunks</span>
            <h2>{loading ? '...' : totalChunks}</h2>
          </div>
        </section>

        <section className="dashboard-grid">
          <div className="dashboard-left">
            <section className="content-card upload-card">
              <div className="section-heading">
                <div>
                  <h3>Upload documents</h3>
                  <p>Add PDFs to your knowledge base.</p>
                </div>
                <UploadCloud size={23} />
              </div>

              <div className="upload-area">
                <div className="upload-icon">
                  <UploadCloud size={30} />
                </div>

                <h4>
                  {uploading
                    ? 'Uploading document...'
                    : 'Drop your PDF here'}
                </h4>

                <p>or browse files from your computer</p>

                <button
                  className="primary-button"
                  onClick={() => fileInputRef.current?.click()}
                  disabled={uploading}
                >
                  {uploading ? (
                    <LoaderCircle className="spin" size={17} />
                  ) : (
                    <UploadCloud size={17} />
                  )}

                  {uploading ? 'Processing...' : 'Choose PDF'}
                </button>

                <input
                  ref={fileInputRef}
                  type="file"
                  accept=".pdf,application/pdf"
                  hidden
                  onChange={handleUpload}
                />

                <span className="upload-note">
                  PDF files only · All pages processed by default
                </span>
              </div>
            </section>

            <section className="content-card documents-card">
              <div className="section-heading">
                <div>
                  <h3>Recent documents</h3>
                  <p>Your uploaded knowledge files.</p>
                </div>

                <button
                  className="icon-button"
                  onClick={fetchDocuments}
                  title="Refresh documents"
                  disabled={loading}
                >
                  <RefreshCw size={17} />
                </button>
              </div>

              {loading ? (
                <p className="empty-state">
                  Loading documents...
                </p>
              ) : documents.length === 0 ? (
                <div className="empty-state">
                  <FileText size={30} />
                  <p>No documents uploaded yet.</p>
                  <span>Upload a PDF to get started.</span>
                </div>
              ) : (
                <div className="document-list">
                  {documents.map((document) => (
                    <div
                      className="document-row"
                      key={document.filename}
                    >
                      <div className="document-file-icon">
                        <FileText size={21} />
                      </div>

                      <div className="document-info">
                        <strong>{document.filename}</strong>
                        <span>
                          {document.total_chunks} chunks
                        </span>
                      </div>

                      <button
                        className="delete-button"
                        title="Delete document"
                        disabled={
                          deletingFile === document.filename
                        }
                        onClick={() =>
                          handleDelete(document.filename)
                        }
                      >
                        {deletingFile === document.filename ? (
                          <LoaderCircle
                            className="spin"
                            size={17}
                          />
                        ) : (
                          <Trash2 size={17} />
                        )}
                      </button>
                    </div>
                  ))}
                </div>
              )}
            </section>
          </div>

          <section className="content-card assistant-card">
            <div className="assistant-heading">
              <div className="assistant-icon">
                <Bot size={23} />
              </div>

              <div>
                <h3>AI Assistant</h3>
                <span>
                  Ask questions from your documents
                </span>
              </div>
            </div>

            <div className="chat-messages">
              {messages.length === 0 ? (
                <div className="chat-welcome">
                  <div className="chat-bot-icon">
                    <Bot size={29} />
                  </div>

                  <h4>How can I help you?</h4>

                  <p>
                    Ask anything about your uploaded documents.
                    I'll find relevant information and show its sources.
                  </p>
                </div>
              ) : (
                messages.map((message, index) => (
                  <div
                    className={`chat-message ${message.role}`}
                    key={index}
                  >
                    <div className="message-bubble">
                      {message.answer}
                    </div>

                    {message.sources?.length > 0 && (
                      <div className="source-list">
                        <strong>Sources</strong>

                        {message.sources.map(
                          (source, sourceIndex) => (
                            <div
                              className="source-item"
                              key={sourceIndex}
                            >
                              <FileText size={14} />
                              <span>
                                {source.document_name} · Page{' '}
                                {source.page_number} · {source.source}
                              </span>
                            </div>
                          )
                        )}
                      </div>
                    )}
                  </div>
                ))
              )}

              {chatLoading && (
                <div className="chat-loading">
                  <LoaderCircle className="spin" size={17} />
                  <span>AI is thinking...</span>
                </div>
              )}
            </div>

            <form
              className="chat-input-area"
              onSubmit={handleAskAI}
            >
              <input
                type="text"
                placeholder="Ask a question..."
                value={question}
                onChange={(event) =>
                  setQuestion(event.target.value)
                }
                disabled={chatLoading}
              />

              <button
                type="submit"
                disabled={!question.trim() || chatLoading}
                title="Send question"
              >
                <Send size={18} />
              </button>
            </form>

            <p className="assistant-note">
              AI responses are generated using your uploaded documents.
            </p>
          </section>
        </section>
      </main>
    </div>
  )
}

export default Dashboard
