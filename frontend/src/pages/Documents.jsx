import React, { useEffect, useState } from 'react'
import Shell from '../components/Shell.jsx'
import { listDocuments, uploadDocument, deleteDocument } from '../lib/api'
import DocumentPanel from '../components/DocumentPanel.jsx'

export default function Documents() {
  const [documents, setDocuments] = useState([])
  const [uploading, setUploading] = useState(false)

  const refresh = async () => setDocuments(await listDocuments())

  useEffect(() => {
    refresh()
    const interval = setInterval(refresh, 4000)
    return () => clearInterval(interval)
  }, [])

  const handleUpload = async (file) => {
    setUploading(true)
    try {
      await uploadDocument(file)
      await refresh()
    } finally {
      setUploading(false)
    }
  }

  const handleDelete = async (id) => {
    await deleteDocument(id)
    await refresh()
  }

  return (
    <Shell>
      <div className="p-8 max-w-3xl mx-auto w-full">
        <h1 className="font-display text-2xl text-ink-50 mb-1">Sources</h1>
        <p className="text-sm text-ink-500 mb-6">
          Every PDF you upload is chunked, embedded, and indexed for hybrid search
          (semantic + keyword) so the research agent can find and cite the right passages.
        </p>
        <div className="bg-ink-900 border border-ink-800 rounded-xl p-4 h-[60vh]">
          <DocumentPanel
            documents={documents}
            onUpload={handleUpload}
            onDelete={handleDelete}
            selectedIds={[]}
            onToggleSelect={() => {}}
            uploading={uploading}
          />
        </div>
      </div>
    </Shell>
  )
}
