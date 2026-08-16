import React, { useEffect, useState } from 'react'
import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import { FileText, Loader2, Plus } from 'lucide-react'
import Shell from '../components/Shell.jsx'
import { listReports, generateReport, listDocuments } from '../lib/api'

export default function Reports() {
  const [reports, setReports] = useState([])
  const [documents, setDocuments] = useState([])
  const [active, setActive] = useState(null)
  const [topic, setTopic] = useState('')
  const [reportType, setReportType] = useState('summary')
  const [docIds, setDocIds] = useState([])
  const [generating, setGenerating] = useState(false)
  const [showForm, setShowForm] = useState(false)

  useEffect(() => {
    listReports().then(setReports)
    listDocuments().then((d) => setDocuments(d.filter((x) => x.status === 'ready')))
  }, [])

  const submit = async (e) => {
    e.preventDefault()
    if (!topic.trim()) return
    setGenerating(true)
    try {
      const report = await generateReport({
        topic,
        report_type: reportType,
        document_ids: docIds.length ? docIds : null,
      })
      setReports((r) => [report, ...r])
      setActive(report)
      setShowForm(false)
      setTopic('')
    } finally {
      setGenerating(false)
    }
  }

  return (
    <Shell>
      <div className="flex flex-1 min-h-0">
        <div className="w-80 shrink-0 border-r border-ink-800 p-4 flex flex-col">
          <div className="flex items-center justify-between mb-3">
            <h2 className="text-xs uppercase tracking-wider text-ink-500 font-medium">Reports</h2>
            <button onClick={() => setShowForm((s) => !s)} className="text-ink-400 hover:text-signal-400">
              <Plus size={16} />
            </button>
          </div>

          {showForm && (
            <form onSubmit={submit} className="mb-4 space-y-2 bg-ink-900 border border-ink-800 rounded-lg p-3">
              <input
                value={topic}
                onChange={(e) => setTopic(e.target.value)}
                placeholder="Report topic"
                className="w-full bg-ink-950 border border-ink-800 rounded-md px-2.5 py-1.5 text-xs text-ink-100 placeholder:text-ink-600 focus:outline-none focus:ring-1 focus:ring-signal-400"
              />
              <select
                value={reportType}
                onChange={(e) => setReportType(e.target.value)}
                className="w-full bg-ink-950 border border-ink-800 rounded-md px-2.5 py-1.5 text-xs text-ink-100"
              >
                <option value="summary">Summary</option>
                <option value="comparison">Comparison</option>
                <option value="literature_review">Literature review</option>
              </select>
              <div className="max-h-24 overflow-y-auto space-y-1">
                {documents.map((d) => (
                  <label key={d.id} className="flex items-center gap-1.5 text-xs text-ink-400">
                    <input
                      type="checkbox"
                      checked={docIds.includes(d.id)}
                      onChange={() =>
                        setDocIds((ids) => ids.includes(d.id) ? ids.filter((x) => x !== d.id) : [...ids, d.id])
                      }
                    />
                    <span className="truncate">{d.title || d.filename}</span>
                  </label>
                ))}
              </div>
              <button
                type="submit"
                disabled={generating}
                className="w-full bg-signal-500 hover:bg-signal-600 disabled:opacity-50 text-ink-950 text-xs font-medium rounded-md py-1.5 flex items-center justify-center gap-1.5"
              >
                {generating && <Loader2 size={12} className="animate-spin" />}
                Generate
              </button>
            </form>
          )}

          <div className="space-y-1 overflow-y-auto flex-1">
            {reports.map((r) => (
              <button
                key={r.id}
                onClick={() => setActive(r)}
                className={`w-full text-left flex items-center gap-2 px-2.5 py-2 rounded-md text-xs transition-colors ${
                  active?.id === r.id ? 'bg-ink-800 text-ink-50' : 'text-ink-400 hover:bg-ink-900'
                }`}
              >
                <FileText size={13} className="shrink-0" />
                <span className="truncate">{r.title}</span>
              </button>
            ))}
          </div>
        </div>

        <div className="flex-1 overflow-y-auto p-8">
          {active ? (
            <div className="max-w-2xl mx-auto prose-source prose prose-invert prose-sm">
              <ReactMarkdown remarkPlugins={[remarkGfm]}>{active.content_markdown}</ReactMarkdown>
            </div>
          ) : (
            <div className="h-full flex items-center justify-center text-sm text-ink-600">
              Select a report, or generate a new one.
            </div>
          )}
        </div>
      </div>
    </Shell>
  )
}
