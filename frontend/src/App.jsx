import { useState } from 'react'
import { createRun, resumeRun } from './api/client'
import ApprovalPanel from './components/ApprovalPanel'
import GraphView from './components/GraphView'
import HistoryView from './components/HistoryView'
import IdeaInput from './components/IdeaInput'
import ResultsView from './components/ResultsView'
import { useRunStream } from './hooks/useRunStream'

const RUN_STATUS_LABEL = {
  running: 'Running...',
  waiting_for_approval: 'Waiting for your approval',
  completed: 'Completed',
  error: 'Error',
  idle: '',
}

function RunView({ runId }) {
  const [generation, setGeneration] = useState(0)
  const [resuming, setResuming] = useState(false)
  const { nodeStatuses, interrupt, latestState, runStatus, error } = useRunStream(runId, generation)

  const handleResume = async (payload) => {
    setResuming(true)
    try {
      await resumeRun(runId, payload)
      setGeneration((g) => g + 1)
    } finally {
      setResuming(false)
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-lg font-semibold text-slate-100">Run {runId.slice(0, 8)}</h2>
          <p className="text-sm text-slate-400">{RUN_STATUS_LABEL[runStatus]}</p>
        </div>
        {latestState?.revision_count > 0 && (
          <span className="rounded-full bg-slate-800 px-3 py-1 text-xs text-slate-300">
            Revision #{latestState.revision_count}
          </span>
        )}
      </div>

      <GraphView nodeStatuses={nodeStatuses} />

      {error && (
        <div className="rounded-lg border border-red-500/40 bg-red-500/10 p-4 text-sm text-red-200">
          {error}
        </div>
      )}

      {interrupt && <ApprovalPanel interrupt={interrupt} onResume={handleResume} resuming={resuming} />}

      {latestState && <ResultsView state={latestState} />}
    </div>
  )
}

export default function App() {
  const [view, setView] = useState('landing')
  const [runId, setRunId] = useState(null)
  const [submitting, setSubmitting] = useState(false)

  const handleStart = async (idea) => {
    setSubmitting(true)
    try {
      const { run_id } = await createRun(idea)
      setRunId(run_id)
      setView('run')
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <div className="min-h-full">
      <header className="border-b border-slate-800">
        <div className="mx-auto flex max-w-5xl items-center justify-between px-6 py-4">
          <button
            onClick={() => {
              setView('landing')
              setRunId(null)
            }}
            className="font-semibold text-slate-100"
          >
            AI Product Manager
          </button>
          <nav className="flex gap-4 text-sm">
            <button
              onClick={() => setView('landing')}
              className={view === 'landing' ? 'text-indigo-300' : 'text-slate-400 hover:text-slate-200'}
            >
              New Run
            </button>
            <button
              onClick={() => setView('history')}
              className={view === 'history' ? 'text-indigo-300' : 'text-slate-400 hover:text-slate-200'}
            >
              History
            </button>
          </nav>
        </div>
      </header>

      <main className="mx-auto max-w-5xl px-6 py-10">
        {view === 'landing' && <IdeaInput onSubmit={handleStart} submitting={submitting} />}
        {view === 'run' && runId && <RunView runId={runId} />}
        {view === 'history' && <HistoryView />}
      </main>
    </div>
  )
}
