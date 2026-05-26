import { useState, useRef, useCallback, useEffect } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import { getSessionId } from './session'

function Markdown({ content }) {
  return (
    <ReactMarkdown
      remarkPlugins={[remarkGfm]}
      components={{
        code({ className, children, ...props }) {
          const match = /language-(\w+)/.exec(className || '')
          const code = String(children).replace(/\n$/, '')
          if (match) {
            return (
              <div className="relative group my-3">
                <div className="flex items-center justify-between bg-gray-800 text-gray-400 text-xs px-3 py-1.5 rounded-t-lg border-b border-gray-700">
                  <span>{match[1]}</span>
                  <button
                    className="hover:text-white transition flex items-center gap-1"
                    onClick={() => navigator.clipboard.writeText(code)}
                  >
                    <svg className="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 16H6a2 2 0 01-2-2V6a2 2 0 012-2h8a2 2 0 012 2v2m-6 12h8a2 2 0 002-2v-8a2 2 0 00-2-2h-8a2 2 0 00-2 2v8a2 2 0 002 2z" />
                    </svg>
                    Copy
                  </button>
                </div>
                <pre className="bg-gray-900 text-gray-100 text-sm p-4 overflow-x-auto rounded-b-lg !mt-0 border-x border-b border-gray-800"><code>{code}</code></pre>
              </div>
            )
          }
          return <code className="bg-gray-800 text-pink-400 px-1.5 py-0.5 rounded text-sm" {...props}>{children}</code>
        },
        pre({ children }) { return <>{children}</> },
        a({ href, children }) {
          return <a href={href} target="_blank" rel="noopener noreferrer" className="text-blue-400 underline hover:text-blue-300">{children}</a>
        },
      }}
    >
      {content}
    </ReactMarkdown>
  )
}

function MessageBubble({ role, content, isStreaming }) {
  const isUser = role === 'user'
  const isPlaceholder = role === 'assistant' && !content

  return (
    <div className={`flex items-start gap-3 ${isUser ? 'flex-row-reverse' : ''} animate-in fade-in duration-300`}>
      <div className={`w-8 h-8 rounded-xl flex items-center justify-center text-xs font-bold shrink-0 shadow-lg ${isUser ? 'bg-gradient-to-br from-blue-500 to-blue-600 text-white shadow-blue-500/20' : 'bg-gradient-to-br from-gray-600 to-gray-700 text-gray-200'}`}>
        {isUser ? (
          <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z" />
          </svg>
        ) : (
          <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 10V3L4 14h7v7l9-11h-7z" />
          </svg>
        )}
      </div>
      <div className={`max-w-[75%] ${isUser ? 'items-end' : 'items-start'}`}>
        <div className={`rounded-2xl px-4 py-3 leading-relaxed text-sm ${isUser
            ? 'bg-gradient-to-br from-blue-600 to-blue-700 text-white rounded-tr-md shadow-lg shadow-blue-600/20'
            : 'bg-gray-800/80 text-gray-100 rounded-tl-md border border-gray-700/50 shadow-lg'
          }`}>
          {isPlaceholder ? (
            <div className="flex items-center gap-2 text-gray-400">
              <div className="flex gap-1">
                <span className="w-1.5 h-1.5 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0ms' }} />
                <span className="w-1.5 h-1.5 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '150ms' }} />
                <span className="w-1.5 h-1.5 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '300ms' }} />
              </div>
              <span className="italic text-xs">Thinking...</span>
            </div>
          ) : isUser ? (
            <p className="whitespace-pre-wrap">{content}</p>
          ) : (
            <div className="prose prose-sm max-w-none prose-p:my-1 prose-ul:my-1 prose-li:my-0.5 prose-code:bg-gray-700 prose-code:text-pink-400 prose-code:px-1 prose-code:py-0.5 prose-code:rounded prose-pre:!bg-transparent prose-pre:!p-0">
              <Markdown content={content} />
            </div>
          )}
        </div>
        {!isUser && content && !isStreaming && (
          <p className="text-[10px] text-gray-500 mt-1 px-1">
            {new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
          </p>
        )}
      </div>
    </div>
  )
}

const SUGGESTIONS = [
  'What is a variable in Python?',
  'Explain for loops with an example',
  'What are Python decorators?',
  'How does a list comprehension work?',
]

function WelcomeScreen({ onSelect }) {
  return (
    <div className="flex flex-col items-center justify-center h-full px-6 text-center">
      <div className="w-16 h-16 rounded-2xl bg-gradient-to-br from-blue-500 to-purple-600 flex items-center justify-center mb-5 shadow-xl shadow-blue-500/20">
        <svg className="w-8 h-8 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M13 10V3L4 14h7v7l9-11h-7z" />
        </svg>
      </div>
      <h2 className="text-xl font-semibold text-gray-100 mb-1">Ollive AI Chat</h2>
      <p className="text-sm text-gray-500 mb-8 max-w-sm">Ask me anything about Python programming.</p>
      <div className="flex flex-wrap justify-center gap-2">
        {SUGGESTIONS.map((s) => (
          <button
            key={s}
            className="px-4 py-2 rounded-xl border border-gray-700 text-sm text-gray-400 hover:text-gray-200 hover:bg-gray-800 hover:border-gray-600 transition-all duration-200 cursor-pointer"
            onClick={() => onSelect(s)}
          >
            {s}
          </button>
        ))}
      </div>
    </div>
  )
}

function AutoTextarea({ value, onChange, onKeyDown, disabled, placeholder }) {
  const taRef = useRef(null)
  useEffect(() => {
    if (taRef.current) {
      taRef.current.style.height = 'auto'
      taRef.current.style.height = Math.min(taRef.current.scrollHeight, 160) + 'px'
    }
  }, [value])

  return (
    <textarea
      ref={taRef}
      className="flex-1 resize-none rounded-xl border border-gray-700 bg-gray-900 px-4 py-3 text-sm outline-none focus:border-blue-500 focus:ring-1 focus:ring-blue-500/50 disabled:opacity-50 placeholder:text-gray-600 leading-relaxed transition-all duration-200"
      placeholder={placeholder}
      value={value}
      onChange={onChange}
      onKeyDown={onKeyDown}
      disabled={disabled}
      rows={1}
    />
  )
}

function Sidebar({ conversations, activeId, onSelect, onDelete, onNew }) {
  const sorted = [...conversations].sort((a, b) => new Date(b.last_activity) - new Date(a.last_activity))

  return (
    <div className="w-64 bg-gray-900/60 border-r border-gray-800 flex flex-col h-full backdrop-blur-sm">
      <div className="p-3 border-b border-gray-800">
        <button
          className="w-full py-2.5 px-3 rounded-xl bg-gradient-to-r from-blue-600 to-purple-600 text-white text-sm font-medium hover:from-blue-500 hover:to-purple-500 transition-all duration-200 flex items-center justify-center gap-2 shadow-lg shadow-blue-600/20 cursor-pointer"
          onClick={onNew}
        >
          <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 4v16m8-8H4" />
          </svg>
          New Chat
        </button>
      </div>

      <div className="flex-1 overflow-y-auto py-2">
        {sorted.length === 0 ? (
          <p className="text-xs text-gray-600 text-center py-8">No conversations yet</p>
        ) : (
          sorted.map((c) => (
            <div
              key={c.id}
              className={`group flex items-center gap-1 px-3 py-2.5 mx-2 rounded-lg cursor-pointer transition-all duration-200 ${c.id === activeId
                  ? 'bg-blue-500/10 text-blue-300 shadow-sm shadow-blue-500/5'
                  : 'text-gray-400 hover:text-gray-200 hover:bg-gray-800/50'
                }`}
              onClick={() => onSelect(c.id)}
            >
              <div className="flex-1 min-w-0">
                <p className="text-sm truncate">
                  {c.title || c.preview || 'New chat'}
                </p>
                <p className="text-[10px] text-gray-600 mt-0.5">
                  {c.msg_count} message{c.msg_count !== 1 ? 's' : ''}
                </p>
              </div>
              <button
                className="shrink-0 p-1 rounded text-gray-600 opacity-0 group-hover:opacity-100 hover:text-red-400 hover:bg-red-500/10 transition-all duration-200 cursor-pointer"
                onClick={(e) => { e.stopPropagation(); onDelete(c.id) }}
                title="Delete conversation"
              >
                <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
                </svg>
              </button>
            </div>
          ))
        )}
      </div>
    </div>
  )
}

const sid = getSessionId()

async function apiFetch(url, opts = {}) {
  const res = await fetch(url, {
    ...opts,
    headers: { ...opts.headers, 'X-Session-ID': sid },
  })
  if (!res.ok) throw new Error(`Request failed: ${res.status}`)
  return res.json()
}

function useConversations() {
  const [list, setList] = useState([])

  const refresh = useCallback(() => {
    apiFetch('/conversations')
      .then((res) => { if (res.success) setList(res.data) })
      .catch(() => { })
  }, [])

  const create = useCallback(() => {
    return apiFetch('/conversations', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({}),
    })
      .then((res) => { if (res.success) refresh(); return res.data })
      .catch(() => null)
  }, [refresh])

  const remove = useCallback((convId) => {
    apiFetch(`/conversations/${convId}`, { method: 'DELETE' })
      .then((res) => { if (res.success) refresh() })
      .catch(() => { })
  }, [refresh])

  useEffect(() => { refresh() }, [refresh])

  return { conversations: list, refresh, create, remove }
}

function useChat(conversationId) {
  const [messages, setMessages] = useState([])
  const [input, setInput] = useState('')
  const [status, setStatus] = useState('connecting')
  const [isStreaming, setIsStreaming] = useState(false)
  const wsRef = useRef(null)
  const botTextRef = useRef('')

  useEffect(() => {
    if (!conversationId) return
    if (wsRef.current) wsRef.current.close()
    setMessages([])
    setStatus('connecting')

    apiFetch(`/conversations/${conversationId}/messages`)
      .then((res) => {
        if (res.success && res.data?.length) setMessages(res.data.map((m) => ({ ...m, ts: Date.now() })))
      })
      .catch(() => { })

    const proto = location.protocol === 'https:' ? 'wss:' : 'ws:'
    const ws = new WebSocket(`${proto}//${location.host}/ws/chat/${conversationId}?session_id=${sid}`)
    wsRef.current = ws

    ws.onopen = () => setStatus('connected')
    ws.onclose = () => setStatus('disconnected')
    ws.onerror = () => setStatus('error')

    ws.onmessage = (e) => {
      setIsStreaming(true)
      botTextRef.current += e.data
      setMessages((prev) => {
        const next = [...prev]
        if (next.length && next[next.length - 1].role === 'assistant') {
          next[next.length - 1] = { role: 'assistant', content: botTextRef.current }
        } else {
          next.push({ role: 'assistant', content: botTextRef.current, ts: Date.now() })
        }
        return next
      })
    }

    return () => {
      if (wsRef.current) wsRef.current.close()
    }
  }, [conversationId])

  useEffect(() => {
    if (!isStreaming) return
    const timer = setTimeout(() => {
      setIsStreaming(false)
    }, 800)
    return () => clearTimeout(timer)
  }, [messages, isStreaming])

  const send = useCallback(() => {
    const text = input.trim()
    if (!text || wsRef.current?.readyState !== WebSocket.OPEN) return
    setMessages((prev) => [...prev, { role: 'user', content: text, ts: Date.now() }, { role: 'assistant', content: '', ts: Date.now() }])
    setInput('')
    botTextRef.current = ''
    setIsStreaming(true)
    wsRef.current.send(text)
  }, [input])

  return { messages, input, setInput, send, status, isStreaming }
}

export default function Chat() {
  const { convId } = useParams()
  const navigate = useNavigate()
  const [loading, setLoading] = useState(true)
  const { conversations, create, remove } = useConversations()
  const { messages, input, setInput, send, status, isStreaming } = useChat(convId || null)
  const bottomRef = useRef(null)
  const creatingRef = useRef(false)

  const activeConvId = convId || null

  useEffect(() => {
    if (loading) {
      setLoading(false)
    }
  }, [conversations, loading])

  useEffect(() => {
    if (loading) return
    if (convId) return
    if (creatingRef.current) return
    creatingRef.current = true
    if (conversations.length > 0) {
      navigate(`/chat/${conversations[0].id}`, { replace: true })
    } else {
      create().then((c) => { if (c) navigate(`/chat/${c.id}`, { replace: true }) })
    }
  }, [conversations, loading, convId])

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  const handleNew = () => {
    create().then((c) => { if (c) navigate(`/chat/${c.id}`) })
  }

  const handleSelect = (id) => {
    navigate(`/chat/${id}`)
  }

  const handleDelete = (id) => {
    remove(id)
    if (id === activeConvId) {
      const remaining = conversations.filter((c) => c.id !== id)
      if (remaining.length > 0) {
        navigate(`/chat/${remaining[0].id}`, { replace: true })
      } else {
        navigate('/chat', { replace: true })
      }
    }
  }

  const hasMessages = messages.length > 0

  return (
    <div className="flex flex-1 h-full">
      <Sidebar
        conversations={conversations}
        activeId={activeConvId}
        onSelect={handleSelect}
        onDelete={handleDelete}
        onNew={handleNew}
      />

      <div className="flex-1 flex flex-col bg-gray-950 min-w-0">
        <div className={`flex items-center justify-between gap-1.5 text-xs py-1.5 px-4 border-b ${status === 'connected'
            ? 'bg-gray-900/50 text-green-400 border-gray-800'
            : 'bg-gray-900/50 text-yellow-400 border-gray-800'
          }`}>
          <div className="flex items-center gap-2">
            <span className={`w-1.5 h-1.5 rounded-full ${status === 'connected' ? 'bg-green-500 shadow-sm shadow-green-500/50' : 'bg-yellow-500 animate-pulse shadow-sm shadow-yellow-500/50'}`} />
            {status === 'connected' ? (isStreaming ? 'Receiving...' : 'Connected') : 'Connecting...'}
          </div>
        </div>

        <div className="flex-1 overflow-y-auto px-4 py-6 space-y-5 scroll-smooth">
          {!hasMessages && <WelcomeScreen onSelect={(s) => setInput(s)} />}
          {messages.map((m, i) => (
            <MessageBubble key={i} role={m.role} content={m.content} isStreaming={i === messages.length - 1 && isStreaming} />
          ))}
          <div ref={bottomRef} />
        </div>

        <div className="border-t border-gray-800 px-4 py-3 bg-gray-950/80 backdrop-blur-sm">
          <div className="max-w-4xl mx-auto flex gap-2 items-end">
            <AutoTextarea
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={(e) => { if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); send() } }}
              disabled={status !== 'connected'}
              placeholder={status === 'connected' ? 'Ask about Python...' : 'Waiting...'}
            />
            <button
              className="rounded-xl bg-gradient-to-r from-blue-600 to-purple-600 text-white px-4 py-3 text-sm font-medium hover:from-blue-500 hover:to-purple-500 disabled:opacity-40 disabled:cursor-not-allowed transition-all duration-200 shrink-0 flex items-center gap-2 shadow-lg shadow-blue-600/20 cursor-pointer"
              onClick={send}
              disabled={status !== 'connected' || !input.trim()}
            >
              <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 19V5m0 0l-7 7m7-7l7 7" />
              </svg>
              Send
            </button>
          </div>
        </div>
      </div>
    </div>
  )
}
