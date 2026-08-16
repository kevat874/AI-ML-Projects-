import React, { useEffect, useRef, useState } from 'react'
import { Send, Loader2, Sparkles } from 'lucide-react'
import Shell from '../components/Shell.jsx'
import ChatMessage from '../components/ChatMessage.jsx'
import DocumentPanel from '../components/DocumentPanel.jsx'
import {
  listDocuments, uploadDocument, deleteDocument, sendChatMessage,
} from '../lib/api'

const SUGGESTIONS = [
  'Summarize the key findings across my uploaded papers',
  'Compare the methodologies in these documents',
  'What are the limitations mentioned, and are they consistent?',
  'Draft a short literature review on this topic',
]

export default function Workspace() {
  const [documents, setDocuments] = useState([])
  const [selectedIds, setSelectedIds] = useState([])
  const [messages, setMessages] = useState([])
  const [conversationId, setConversationId] = useState(null)
  const [input, setInput] = useState('')
  const [sending, setSending] = useState(false)
  const [uploading, setUploading] = useState(false)
  const scrollRef = useRef(null)

  const refreshDocuments = async () => {
    const docs = await listDocuments()
    setDocuments(docs)
  }

  useEffect(() => {
    refreshDocuments()
    const interval = setInterval(refreshDocuments, 4000) // poll while PDFs process
    return () => clearInterval(interval)
  }, [])

  useEffect(() => {
    scrollRef.current?.scrollTo({ top: scrollRef.current.scrollHeight, behavior: 'smooth' })
  }, [messages, sending])

  const handleUpload = async (file) => {
    setUploading(true)
    try {
      await uploadDocument(file)
      await refreshDocuments()
    } finally {
      setUploading(false)
    }
  }

  const handleDelete = async (id) => {
    await deleteDocument(id)
    setSelectedIds((ids) => ids.filter((x) => x !== id))
    await refreshDocuments()
  }

  const toggleSelect = (id) => {
    setSelectedIds((ids) => (ids.includes(id) ? ids.filter((x) => x !== id) : [...ids, id]))
  }

  const send = async (text) => {
    const content = (text ?? input).trim()
    if (!content || sending) return
    setInput('')
    setMessages((m) => [...m, { role: 'user', content }])
    setSending(true)
    try {
      const res = await sendChatMessage({
        conversation_id: conversationId,
        message: content,
        document_ids: selectedIds.length ? selectedIds : null,
      })
      setConversationId(res.conversation_id)
      setMessages((m) => [...m, {
        role: 'assistant', content: res.answer, citations: res.citations, agent_trace: res.agent_trace,
      }])
    } catch (err) {
      setMessages((m) => [...m, {
        role: 'assistant',
        content: `I ran into an error reaching the research pipeline: ${err.response?.data?.detail || err.message}`,
        citations: [], agent_trace: [],
      }])
    } finally {
      setSending(false)
    }
  }

  return (
    <Shell>
      <div className="flex flex-1 min-h-0">
        <div className="w-72 shrink-0 border-r border-ink-800 p-4">
          <h2 className="text-xs uppercase tracking-wider text-ink-500 font-medium mb-3">Sources</h2>
          <DocumentPanel
            documents={documents}
            onUpload={handleUpload}
            onDelete={handleDelete}
            selectedIds={selectedIds}
            onToggleSelect={toggleSelect}
            uploading={uploading}
          />
        </div>

        <div className="flex-1 flex flex-col min-w-0">
          <div ref={scrollRef} className="flex-1 overflow-y-auto px-6 py-6">
            {messages.length === 0 ? (
              <div className="h-full flex flex-col items-center justify-center text-center max-w-lg mx-auto">
                <Sparkles size={26} className="text-signal-400 mb-4" />
                <h1 className="font-display text-2xl text-ink-50 mb-2">What are we researching today?</h1>
                <p className="text-sm text-ink-500 mb-6">
                  Upload papers on the left, or just ask — I can search the web,
                  read your PDFs, and cite everything I use.
                </p>
                <div className="grid grid-cols-1 gap-2 w-full">
                  {SUGGESTIONS.map((s) => (
                    <button
                      key={s}
                      onClick={() => send(s)}
                      className="text-left text-sm text-ink-300 border border-ink-800 rounded-lg px-3.5 py-2.5 hover:border-ink-600 hover:bg-ink-900 transition-colors"
                    >
                      {s}
                    </button>
                  ))}
                </div>
              </div>
            ) : (
              <div className="max-w-3xl mx-auto space-y-6">
                {messages.map((m, i) => <ChatMessage key={i} message={m} />)}
                {sending && (
                  <div className="flex items-center gap-2 text-xs text-ink-500">
                    <Loader2 size={13} className="animate-spin" />
                    Routing through the agent pipeline…
                  </div>
                )}
              </div>
            )}
          </div>

          <form
            onSubmit={(e) => { e.preventDefault(); send() }}
            className="border-t border-ink-800 p-4"
          >
            <div className="max-w-3xl mx-auto flex items-end gap-2">
              <textarea
                value={input}
                onChange={(e) => setInput(e.target.value)}
                onKeyDown={(e) => {
                  if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); send() }
                }}
                placeholder="Ask a question, or request a summary, comparison, or report…"
                rows={1}
                className="flex-1 resize-none bg-ink-900 border border-ink-800 rounded-lg px-3.5 py-2.5 text-sm text-ink-100 placeholder:text-ink-600 focus:outline-none focus:ring-1 focus:ring-signal-400 max-h-40"
              />
              <button
                type="submit"
                disabled={sending || !input.trim()}
                className="shrink-0 bg-signal-500 hover:bg-signal-600 disabled:opacity-40 text-ink-950 rounded-lg p-2.5 transition-colors"
              >
                <Send size={16} />
              </button>
            </div>
          </form>
        </div>
      </div>
    </Shell>
  )
}
