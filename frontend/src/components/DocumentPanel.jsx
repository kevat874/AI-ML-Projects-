import React, { useRef, useState } from 'react'
import { Upload, FileText, Loader2, CheckCircle2, XCircle, Trash2 } from 'lucide-react'

const statusMeta = {
  processing: { icon: Loader2, className: 'text-ember-400 animate-spin', label: 'Processing' },
  ready: { icon: CheckCircle2, className: 'text-signal-400', label: 'Ready' },
  failed: { icon: XCircle, className: 'text-red-400', label: 'Failed' },
}

export default function DocumentPanel({ documents, onUpload, onDelete, selectedIds, onToggleSelect, uploading }) {
  const inputRef = useRef(null)
  const [dragOver, setDragOver] = useState(false)

  const handleFiles = (files) => {
    Array.from(files).forEach((f) => {
      if (f.type === 'application/pdf' || f.name.toLowerCase().endsWith('.pdf')) onUpload(f)
    })
  }

  return (
    <div className="flex flex-col h-full">
      <div
        onDragOver={(e) => { e.preventDefault(); setDragOver(true) }}
        onDragLeave={() => setDragOver(false)}
        onDrop={(e) => { e.preventDefault(); setDragOver(false); handleFiles(e.dataTransfer.files) }}
        onClick={() => inputRef.current?.click()}
        className={`cursor-pointer border border-dashed rounded-lg px-4 py-6 text-center transition-colors ${
          dragOver ? 'border-signal-400 bg-signal-400/5' : 'border-ink-700 hover:border-ink-600'
        }`}
      >
        <Upload size={18} className="mx-auto mb-2 text-ink-400" />
        <p className="text-xs text-ink-400">
          {uploading ? 'Uploading…' : 'Drop a PDF or click to upload'}
        </p>
        <input
          ref={inputRef}
          type="file"
          accept="application/pdf"
          multiple
          className="hidden"
          onChange={(e) => { handleFiles(e.target.files); e.target.value = '' }}
        />
      </div>

      <div className="mt-4 space-y-1.5 overflow-y-auto flex-1">
        {documents.length === 0 && (
          <p className="text-xs text-ink-600 px-1">No documents yet. Upload a PDF to start.</p>
        )}
        {documents.map((doc) => {
          const meta = statusMeta[doc.status] || statusMeta.processing
          const Icon = meta.icon
          const selected = selectedIds.includes(doc.id)
          return (
            <div
              key={doc.id}
              className={`group flex items-center gap-2 px-2.5 py-2 rounded-md text-xs cursor-pointer transition-colors ${
                selected ? 'bg-signal-400/10 border border-signal-400/30' : 'border border-transparent hover:bg-ink-900'
              }`}
              onClick={() => doc.status === 'ready' && onToggleSelect(doc.id)}
            >
              <FileText size={13} className="text-ink-500 shrink-0" />
              <span className="flex-1 truncate text-ink-200" title={doc.title || doc.filename}>
                {doc.title || doc.filename}
              </span>
              <Icon size={13} className={meta.className} />
              <button
                onClick={(e) => { e.stopPropagation(); onDelete(doc.id) }}
                className="opacity-0 group-hover:opacity-100 text-ink-600 hover:text-red-400 transition-opacity"
              >
                <Trash2 size={12} />
              </button>
            </div>
          )
        })}
      </div>
      {selectedIds.length > 0 && (
        <p className="text-[11px] text-ink-500 mt-2 px-1">
          {selectedIds.length} selected — answers will focus on these sources.
        </p>
      )}
    </div>
  )
}
