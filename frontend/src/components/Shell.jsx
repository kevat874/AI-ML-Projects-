import React from 'react'
import { NavLink, useNavigate } from 'react-router-dom'
import { MessageSquare, FileStack, FileText, ShieldCheck, LogOut, BookOpen } from 'lucide-react'
import { useAuth } from '../lib/auth.jsx'

const navItems = [
  { to: '/', label: 'Research', icon: MessageSquare },
  { to: '/documents', label: 'Sources', icon: FileStack },
  { to: '/reports', label: 'Reports', icon: FileText },
]

export default function Shell({ children }) {
  const { user, logout } = useAuth()
  const navigate = useNavigate()

  return (
    <div className="min-h-screen flex bg-ink-950">
      <aside className="w-60 shrink-0 border-r border-ink-800 flex flex-col justify-between py-6 px-4">
        <div>
          <div className="flex items-center gap-2 px-2 mb-8">
            <BookOpen size={20} className="text-signal-400" />
            <span className="font-display text-lg tracking-tight text-ink-50">Athenaeum</span>
          </div>
          <nav className="space-y-1">
            {navItems.map(({ to, label, icon: Icon }) => (
              <NavLink
                key={to}
                to={to}
                end={to === '/'}
                className={({ isActive }) =>
                  `flex items-center gap-2.5 px-3 py-2 rounded-md text-sm transition-colors ${
                    isActive
                      ? 'bg-ink-800 text-ink-50'
                      : 'text-ink-400 hover:text-ink-100 hover:bg-ink-900'
                  }`
                }
              >
                <Icon size={16} />
                {label}
              </NavLink>
            ))}
            {user?.role === 'admin' && (
              <NavLink
                to="/admin"
                className={({ isActive }) =>
                  `flex items-center gap-2.5 px-3 py-2 rounded-md text-sm transition-colors ${
                    isActive ? 'bg-ink-800 text-ink-50' : 'text-ink-400 hover:text-ink-100 hover:bg-ink-900'
                  }`
                }
              >
                <ShieldCheck size={16} />
                Admin
              </NavLink>
            )}
          </nav>
        </div>

        <div className="px-2">
          <div className="text-xs text-ink-500 mb-2 truncate">{user?.email}</div>
          <button
            onClick={() => {
              logout()
              navigate('/login')
            }}
            className="flex items-center gap-2 text-sm text-ink-400 hover:text-ember-400 transition-colors"
          >
            <LogOut size={15} />
            Sign out
          </button>
        </div>
      </aside>

      <main className="flex-1 min-w-0 flex flex-col">{children}</main>
    </div>
  )
}
