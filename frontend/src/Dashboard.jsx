import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'

function MiniBar({ data, dataKey, color = 'bg-blue-500', height = 48 }) {
  const max = Math.max(...data.map((d) => d[dataKey] || 0), 1)
  return (
    <div className="flex items-end gap-0.5" style={{ height }}>
      {data.map((d, i) => (
        <div
          key={i}
          className={`${color} rounded-t w-full opacity-80 hover:opacity-100 transition-opacity`}
          style={{ height: `${(d[dataKey] / max) * 100}%` }}
          title={`${d.time}: ${d[dataKey]}`}
        />
      ))}
    </div>
  )
}

function Sparkline({ data, dataKey, color = 'text-blue-400', height = 40 }) {
  const max = Math.max(...data.map((d) => d[dataKey] || 0), 1)
  const points = data.map((d, i) => `${i / (data.length - 1) * 100},${(1 - d[dataKey] / max) * height}`).join(' ')
  return (
    <svg viewBox={`0 0 100 ${height}`} className="w-full h-full overflow-visible">
      <polyline
        fill="none"
        stroke="currentColor"
        strokeWidth="2"
        strokeLinecap="round"
        strokeLinejoin="round"
        points={points}
        className={color}
      />
    </svg>
  )
}

function MetricCard({ label, value, unit, trend, icon, color = 'text-gray-100', sub }) {
  return (
    <div className="bg-gray-900/80 border border-gray-800 rounded-xl p-4 hover:border-gray-700/80 transition-all duration-200 group">
      <div className="flex items-center justify-between mb-1.5">
        <div className="flex items-center gap-1.5">
          {icon && <span className="text-gray-500 text-xs">{icon}</span>}
          <p className="text-[11px] text-gray-500 font-medium uppercase tracking-wider">{label}</p>
        </div>
        {trend !== undefined && (
          <span className={`text-[10px] font-medium ${trend >= 0 ? 'text-green-500' : 'text-red-500'}`}>
            {trend >= 0 ? '+' : ''}{trend}%
          </span>
        )}
      </div>
      <p className={`text-xl font-bold ${color} tabular-nums`}>
        {value ?? '—'}
        {unit && <span className="text-xs font-normal text-gray-500 ml-1">{unit}</span>}
      </p>
      {sub && <p className="text-[10px] text-gray-600 mt-0.5">{sub}</p>}
    </div>
  )
}

export default function Dashboard() {
  const [summary, setSummary] = useState(null)
  const [timeline, setTimeline] = useState([])
  const [models, setModels] = useState([])
  const [hours, setHours] = useState(24)

  useEffect(() => {
    const ctrl = new AbortController()
    const opts = { signal: ctrl.signal }
    fetch(`/metrics?hours=${hours}&bucket=hour`, opts)
      .then(r => r.json())
      .then(res => {
        if (res.success) {
          setSummary(res.data.summary)
          setTimeline(res.data.timeline)
          setModels(res.data.models)
        }
      }).catch(() => {})
    return () => ctrl.abort()
  }, [hours])

  return (
    <div className="flex-1 overflow-y-auto bg-gray-950">
      <div className="max-w-6xl mx-auto p-4 md:p-8">
        <div className="flex items-center justify-between mb-8">
          <div>
            <div className="flex items-center gap-3 mb-0.5">
              <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-purple-500 to-pink-600 flex items-center justify-center shadow-lg shadow-purple-500/20">
                <svg className="w-5 h-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M4 6a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2H6a2 2 0 01-2-2V6zm10 0a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2h-2a2 2 0 01-2-2V6zM4 16a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2H6a2 2 0 01-2-2v-2zm10 0a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2h-2a2 2 0 01-2-2v-2z" />
                </svg>
              </div>
              <div>
                <h1 className="text-xl font-bold text-gray-100">Metrics</h1>
                <p className="text-xs text-gray-500">Latency &middot; Throughput &middot; Tokens</p>
              </div>
            </div>
          </div>
          <select
            className="text-sm border border-gray-800 rounded-lg px-3 py-1.5 bg-gray-900 text-gray-300 focus:outline-none focus:border-blue-500 cursor-pointer"
            value={hours}
            onChange={(e) => setHours(Number(e.target.value))}
          >
            <option value={1}>Last hour</option>
            <option value={6}>Last 6 hours</option>
            <option value={24}>Last 24 hours</option>
            <option value={72}>Last 3 days</option>
          </select>
        </div>

        {summary && (
          <>
            <div className="grid grid-cols-2 md:grid-cols-4 gap-3 mb-6">
              <MetricCard
                label="Total Requests"
                value={summary.total_requests}
                icon={<svg className="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 7h8m0 0v8m0-8l-8 8-4-4-6 6" /></svg>}
              />
              <MetricCard
                label="Throughput"
                value={summary.throughput_rph}
                unit="req/h"
                icon={<svg className="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 10V3L4 14h7v7l9-11h-7z" /></svg>}
              />
              <MetricCard
                label="Success Rate"
                value={summary.success_rate}
                unit="%"
                color={summary.success_rate >= 99 ? 'text-green-400' : summary.success_rate >= 95 ? 'text-yellow-400' : 'text-red-400'}
                icon={<svg className="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" /></svg>}
              />
              <MetricCard
                label="Error Rate"
                value={summary.error_rate}
                unit="%"
                color={summary.error_rate === 0 ? 'text-green-400' : summary.error_rate > 5 ? 'text-red-400' : 'text-yellow-400'}
                icon={<svg className="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-2.5L13.732 4c-.77-.833-1.964-.833-2.732 0L4.082 16.5c-.77.833.192 2.5 1.732 2.5z" /></svg>}
              />
            </div>

            <div className="grid grid-cols-2 md:grid-cols-4 gap-3 mb-6">
              <MetricCard
                label="Avg Latency"
                value={summary.avg_latency_ms}
                unit="ms"
                color="text-blue-400"
                icon={<svg className="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" /></svg>}
              />
              <MetricCard
                label="Max Latency"
                value={summary.max_latency_ms}
                unit="ms"
                color="text-orange-400"
                icon={<svg className="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 10V3L4 14h7v7l9-11h-7z" /></svg>}
              />
              <MetricCard
                label="Latency / Token"
                value={summary.latency_per_token_ms}
                unit="ms/tok"
                color="text-emerald-400"
                sub={`${summary.avg_tokens} avg tokens`}
                icon={<svg className="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" /></svg>}
              />
            </div>

            <div className="grid grid-cols-2 md:grid-cols-4 gap-3 mb-6">
              <MetricCard
                label="Avg Tokens"
                value={summary.avg_tokens}
                color="text-sky-400"
                icon={<svg className="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 8h10M7 12h4m1 8l-4-4H5a2 2 0 01-2-2V6a2 2 0 012-2h14a2 2 0 012 2v8a2 2 0 01-2 2h-3l-4 4z" /></svg>}
              />
              <MetricCard
                label="Total Tokens"
                value={summary.total_tokens?.toLocaleString()}
                color="text-cyan-400"
                icon={<svg className="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 8h10M7 12h4m1 8l-4-4H5a2 2 0 01-2-2V6a2 2 0 012-2h14a2 2 0 012 2v8a2 2 0 01-2 2h-3l-4 4z" /></svg>}
              />
              <MetricCard
                label="Error Count"
                value={summary.error_count}
                color={summary.error_count === 0 ? 'text-green-400' : 'text-red-400'}
                icon={<svg className="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 9v2m0 4h.01" /></svg>}
              />
              <MetricCard
                label="Range"
                value={summary.range_hours}
                unit="hours"
                icon={<svg className="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" /></svg>}
              />
            </div>
          </>
        )}

        <div className="grid md:grid-cols-3 gap-4 mb-6">
          <div className="bg-gray-900/80 border border-gray-800 rounded-xl p-4">
            <h2 className="text-xs font-semibold text-gray-400 uppercase tracking-wider mb-3 flex items-center gap-2">
              <svg className="w-3.5 h-3.5 text-blue-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 7h8m0 0v8m0-8l-8 8-4-4-6 6" />
              </svg>
              Requests
            </h2>
            {timeline.length > 0 ? (
              <>
                <MiniBar data={timeline} dataKey="requests" color="bg-blue-500" height={64} />
                <div className="flex justify-between text-[10px] text-gray-600 mt-1.5">
                  <span>{timeline[0]?.time?.slice(5) ?? ''}</span>
                  <span>{timeline[timeline.length - 1]?.time?.slice(5) ?? ''}</span>
                </div>
              </>
            ) : (
              <p className="text-sm text-gray-600">No data yet</p>
            )}
          </div>

          <div className="bg-gray-900/80 border border-gray-800 rounded-xl p-4">
            <h2 className="text-xs font-semibold text-gray-400 uppercase tracking-wider mb-3 flex items-center gap-2">
              <svg className="w-3.5 h-3.5 text-red-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-2.5L13.732 4c-.77-.833-1.964-.833-2.732 0L4.082 16.5c-.77.833.192 2.5 1.732 2.5z" />
              </svg>
              Errors
            </h2>
            {timeline.length > 0 ? (
              <>
                <MiniBar data={timeline} dataKey="errors" color="bg-red-500" height={64} />
                <div className="flex justify-between text-[10px] text-gray-600 mt-1.5">
                  <span>{timeline[0]?.time?.slice(5) ?? ''}</span>
                  <span>{timeline[timeline.length - 1]?.time?.slice(5) ?? ''}</span>
                </div>
              </>
            ) : (
              <p className="text-sm text-gray-600">No data yet</p>
            )}
          </div>

          <div className="bg-gray-900/80 border border-gray-800 rounded-xl p-4">
            <h2 className="text-xs font-semibold text-gray-400 uppercase tracking-wider mb-3 flex items-center gap-2">
              <svg className="w-3.5 h-3.5 text-emerald-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
              Avg Latency
            </h2>
            {timeline.length > 0 ? (
              <>
                <Sparkline data={timeline} dataKey="avg_latency_ms" color="text-emerald-400" height={64} />
                <div className="flex justify-between text-[10px] text-gray-600 mt-1.5">
                  <span>{timeline[0]?.time?.slice(5) ?? ''}</span>
                  <span>{timeline[timeline.length - 1]?.time?.slice(5) ?? ''}</span>
                </div>
              </>
            ) : (
              <p className="text-sm text-gray-600">No data yet</p>
            )}
          </div>
        </div>

        {models.length > 0 && (
          <div className="bg-gray-900/80 border border-gray-800 rounded-xl p-4 mb-6">
            <h2 className="text-xs font-semibold text-gray-400 uppercase tracking-wider mb-4 flex items-center gap-2">
              <svg className="w-3.5 h-3.5 text-purple-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 3v2m6-2v2M5 9H3m2 6H3m18-6h-2m2 6h-2M7 19h10a2 2 0 002-2V7a2 2 0 00-2-2H7a2 2 0 00-2 2v10a2 2 0 002 2zM9 9h6v6H9V9z" />
              </svg>
              Models
            </h2>
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead>
                  <tr className="text-left text-gray-600 text-xs border-b border-gray-800">
                    <th className="pb-2.5 font-medium uppercase tracking-wider">Model</th>
                    <th className="pb-2.5 font-medium uppercase tracking-wider">Requests</th>
                    <th className="pb-2.5 font-medium uppercase tracking-wider">Errors</th>
                    <th className="pb-2.5 font-medium uppercase tracking-wider">Avg Latency</th>
                    <th className="pb-2.5 font-medium uppercase tracking-wider">Total Tokens</th>
                    <th className="pb-2.5 font-medium uppercase tracking-wider">ms / token</th>
                  </tr>
                </thead>
                <tbody>
                  {models.map((m) => (
                    <tr key={m.model} className="border-b border-gray-800/40 text-gray-300 hover:bg-gray-800/20 transition-colors">
                      <td className="py-2.5 font-mono text-xs text-gray-400">{m.model}</td>
                      <td className="py-2.5 tabular-nums">{m.requests}</td>
                      <td className={`py-2.5 tabular-nums ${m.errors > 0 ? 'text-red-400' : 'text-gray-300'}`}>{m.errors}</td>
                      <td className="py-2.5 tabular-nums">{m.avg_latency_ms} ms</td>
                      <td className="py-2.5 tabular-nums">{m.total_tokens?.toLocaleString()}</td>
                      <td className="py-2.5 tabular-nums text-emerald-400">
                        {m.avg_latency_ms && m.total_tokens
                          ? (m.avg_latency_ms / (m.total_tokens / m.requests)).toFixed(2)
                          : '—'} ms
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}

        <div className="text-center">
          <Link
            to="/chat"
            className="inline-flex items-center gap-2 px-4 py-2 rounded-xl bg-gray-800/60 border border-gray-800 text-sm text-gray-500 hover:text-gray-200 hover:border-gray-700 transition-all duration-200"
          >
            <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 12h.01M12 12h.01M16 12h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z" />
            </svg>
            Back to Chat
          </Link>
        </div>
      </div>
    </div>
  )
}
