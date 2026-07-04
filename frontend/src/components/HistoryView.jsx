import { useEffect, useState } from 'react'
import { getRun, listRuns } from '../api/client'
import ResultsView from './ResultsView'

const STATUS_COLORS = {
  running: 'text-amber-300',
  waiting_for_approval: 'text-indigo-300',
  completed: 'text-emerald-300',
  error: 'text-red-300',
}

export default function HistoryView() {
  const [runs, setRuns] = useState([])
  const [selected, setSelected] = useState(null)
  const [selectedState, setSelectedState] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    listRuns()
      .then(setRuns)
      .finally(() => setLoading(false))
  }, [])

  const openRun = async (runId) => {
    setSelected(runId)
    const { state } = await getRun(runId)
    setSelectedState(state)
  }

  if (loading) return <p className="text-slate-400">Loading run history...</p>

  return (
    <div className="grid grid-cols-1 gap-6 md:grid-cols-3">
      <div className="md:col-span-1">
        <h2 className="mb-3 text-lg font-semibold text-slate-100">Run History</h2>
        <ul className="space-y-2">
          {runs.map((r) => (
            <li key={r.run_id}>
              <button
                onClick={() => openRun(r.run_id)}
                className={`w-full rounded-lg border px-3 py-2 text-left text-sm transition ${
                  selected === r.run_id
                    ? 'border-indigo-400 bg-indigo-500/10'
                    : 'border-slate-800 hover:bg-slate-900'
                }`}
              >
                <div className="truncate text-slate-200">{r.idea}</div>
                <div className={`mt-1 text-xs ${STATUS_COLORS[r.status] || 'text-slate-500'}`}>
                  {r.status}
                </div>
                <div className="text-[10px] text-slate-600">{new Date(r.created_at).toLocaleString()}</div>
              </button>
            </li>
          ))}
          {runs.length === 0 && <p className="text-sm text-slate-500">No runs yet.</p>}
        </ul>
      </div>
      <div className="md:col-span-2">
        {selectedState ? (
          <ResultsView state={selectedState} />
        ) : (
          <p className="text-slate-500">Select a run to view its PRD and artifacts.</p>
        )}
      </div>
    </div>
  )
}
