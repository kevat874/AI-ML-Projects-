import React, { useEffect, useState } from 'react'
import { Users, FileStack, MessageSquare, Activity, Gauge } from 'lucide-react'
import Shell from '../components/Shell.jsx'
import { getAdminStats, listEvaluations } from '../lib/api'

function StatCard({ icon: Icon, label, value }) {
  return (
    <div className="bg-ink-900 border border-ink-800 rounded-xl p-4">
      <div className="flex items-center gap-2 text-ink-500 text-xs mb-2">
        <Icon size={14} />
        {label}
      </div>
      <div className="font-display text-2xl text-ink-50">{value}</div>
    </div>
  )
}

export default function Admin() {
  const [stats, setStats] = useState(null)
  const [evaluations, setEvaluations] = useState([])

  useEffect(() => {
    getAdminStats().then(setStats).catch(() => {})
    listEvaluations().then(setEvaluations).catch(() => {})
  }, [])

  return (
    <Shell>
      <div className="p-8 max-w-4xl mx-auto w-full">
        <h1 className="font-display text-2xl text-ink-50 mb-1">Admin dashboard</h1>
        <p className="text-sm text-ink-500 mb-6">Platform usage and RAG evaluation metrics.</p>

        {stats && (
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 mb-8">
            <StatCard icon={Users} label="Users" value={stats.total_users} />
            <StatCard icon={FileStack} label="Documents" value={stats.total_documents} />
            <StatCard icon={MessageSquare} label="Conversations" value={stats.total_conversations} />
            <StatCard icon={Activity} label="Messages" value={stats.total_messages} />
          </div>
        )}

        <h2 className="text-xs uppercase tracking-wider text-ink-500 font-medium mb-3 flex items-center gap-1.5">
          <Gauge size={13} /> Evaluation runs
        </h2>
        {evaluations.length === 0 ? (
          <p className="text-xs text-ink-600">
            No evaluation runs yet. Run <code className="text-ink-400">python -m app.evaluation.run_eval</code> in the backend.
          </p>
        ) : (
          <div className="space-y-2">
            {evaluations.map((e) => (
              <div key={e.id} className="bg-ink-900 border border-ink-800 rounded-lg p-3 text-xs">
                <div className="flex justify-between text-ink-400 mb-1.5">
                  <span>{e.name}</span>
                  <span>{new Date(e.created_at).toLocaleString()}</span>
                </div>
                <div className="flex flex-wrap gap-3 font-mono text-ink-300">
                  {Object.entries(e.metrics).map(([k, v]) => (
                    <span key={k}>{k}: {typeof v === 'number' ? v.toFixed(3) : v}</span>
                  ))}
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </Shell>
  )
}
