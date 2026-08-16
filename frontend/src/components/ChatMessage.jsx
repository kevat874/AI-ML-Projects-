import React, { useState } from 'react'
import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import { ChevronDown, ChevronUp, Quote, Workflow } from 'lucide-react'

function CitationChip({ citation, index }) {
  return (
    <div className="border border-ink-800 rounded-md px-3 py-2 text-xs bg-ink-900/60">
      <div className="flex items-center gap-1.5 text-signal-400 font-mono mb-1">
        <Quote size={11} />
        [{index + 1}] {citation.title || citation.source || 'Source'}
        {citation.page ? <span className="text-ink-500">· p.{citation.page}</span> : null}
      </div>
      <p className="text-ink-400 leading-relaxed">{citation.snippet}</p>
    </div>
  )
}

export default function ChatMessage({ message }) {
  const [showCitations, setShowCitations] = useState(false)
  const [showTrace, setShowTrace] = useState(false)
  const isUser = message.role === 'user'
  const citations = message.citations || []
  const trace = message.agent_trace || []

  if (isUser) {
    return (
      <div className="flex justify-end">
        <div className="max-w-2xl bg-ink-800 text-ink-50 rounded-2xl rounded-br-sm px-4 py-2.5 text-sm">
          {message.content}
        </div>
      </div>
    )
  }

  return (
    <div className="flex justify-start">
      <div className="max-w-3xl w-full">
        {trace.length > 0 && (
          <button
            onClick={() => setShowTrace((s) => !s)}
            className="flex items-center gap-1.5 text-[11px] font-mono text-ink-500 hover:text-ink-300 mb-2 transition-colors"
          >
            <Workflow size={11} />
            agent pipeline
            {showTrace ? <ChevronUp size={11} /> : <ChevronDown size={11} />}
          </button>
        )}
        {showTrace && (
          <div className="mb-3 flex flex-wrap gap-1.5">
            {trace.map((step, i) => (
              <span key={i} className="text-[11px] font-mono px-2 py-1 rounded bg-ink-900 border border-ink-800 text-ink-400">
                {step}
              </span>
            ))}
          </div>
        )}

        <div className="prose-source prose prose-invert prose-sm max-w-none text-ink-100 leading-relaxed">
          <ReactMarkdown remarkPlugins={[remarkGfm]}>{message.content}</ReactMarkdown>
        </div>

        {citations.length > 0 && (
          <div className="mt-3">
            <button
              onClick={() => setShowCitations((s) => !s)}
              className="flex items-center gap-1.5 text-xs text-signal-400 hover:text-signal-500 transition-colors"
            >
              <Quote size={12} />
              {citations.length} source{citations.length > 1 ? 's' : ''} cited
              {showCitations ? <ChevronUp size={12} /> : <ChevronDown size={12} />}
            </button>
            {showCitations && (
              <div className="mt-2 grid gap-2 sm:grid-cols-2">
                {citations.map((c, i) => (
                  <CitationChip key={i} citation={c} index={i} />
                ))}
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  )
}
