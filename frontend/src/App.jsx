import { Routes, Route, NavLink } from 'react-router-dom'
import Chat from './Chat'
import Dashboard from './Dashboard'

function Sidebar() {
  return (
    <div className="w-16 bg-gray-900/80 border-r border-gray-800 flex flex-col items-center py-4 gap-2 shrink-0">
      <div className="mb-2">
        <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-blue-500 to-purple-600 flex items-center justify-center shadow-lg shadow-blue-500/20">
          <svg className="w-5 h-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 10V3L4 14h7v7l9-11h-7z" />
          </svg>
        </div>
      </div>

      <NavLink
        to="/chat"
        className={({ isActive }) =>
          `w-10 h-10 rounded-xl flex items-center justify-center transition-all duration-200 ${
            isActive
              ? 'bg-blue-500/20 text-blue-400 shadow-sm shadow-blue-500/10'
              : 'text-gray-500 hover:text-gray-300 hover:bg-gray-800'
          }`
        }
        title="Chat"
      >
        <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M8 12h.01M12 12h.01M16 12h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z" />
        </svg>
      </NavLink>

      <NavLink
        to="/dashboard"
        className={({ isActive }) =>
          `w-10 h-10 rounded-xl flex items-center justify-center transition-all duration-200 ${
            isActive
              ? 'bg-blue-500/20 text-blue-400 shadow-sm shadow-blue-500/10'
              : 'text-gray-500 hover:text-gray-300 hover:bg-gray-800'
          }`
        }
        title="Dashboard"
      >
        <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M4 6a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2H6a2 2 0 01-2-2V6zm10 0a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2h-2a2 2 0 01-2-2V6zM4 16a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2H6a2 2 0 01-2-2v-2zm10 0a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2h-2a2 2 0 01-2-2v-2z" />
        </svg>
      </NavLink>
    </div>
  )
}

export default function App() {
  return (
    <div className="h-dvh flex bg-gray-950">
      <Sidebar />
      <Routes>
        <Route path="/" element={<Chat />} />
        <Route path="/chat" element={<Chat />} />
        <Route path="/chat/:convId" element={<Chat />} />
        <Route path="/dashboard" element={<Dashboard />} />
      </Routes>
    </div>
  )
}
