import { useState } from 'react'

export default function ApprovalPanel({ interrupt, onResume, resuming }) {
  const [feedback, setFeedback] = useState('')

  if (!interrupt) return null

  if (interrupt.type === 'clarify_request') {
    return (
      <div className="rounded-xl border border-amber-500/40 bg-amber-500/5 p-5">
        <h3 className="mb-1 text-lg font-semibold text-amber-200">Feedback needs clarification</h3>
        <p className="mb-1 text-sm text-slate-300">{interrupt.message}</p>
        {interrupt.analyzer_reasoning && (
          <p className="mb-3 text-xs text-slate-500">Analyzer's reasoning: {interrupt.analyzer_reasoning}</p>
        )}
        <p className="mb-3 rounded bg-slate-900 p-2 text-sm text-slate-300">"{interrupt.feedback}"</p>
        <div className="flex gap-2">
          {(interrupt.options || []).map((opt) => (
            <button
              key={opt}
              disabled={resuming}
              onClick={() => onResume({ category: opt })}
              className="rounded-lg border border-amber-400 px-4 py-2 text-sm font-medium text-amber-100 hover:bg-amber-400/10 disabled:opacity-50"
            >
              {opt}
            </button>
          ))}
        </div>
      </div>
    )
  }

  return (
    <div className="rounded-xl border border-indigo-500/40 bg-indigo-500/5 p-5">
      <h3 className="mb-1 text-lg font-semibold text-indigo-200">Human approval required</h3>
      <p className="mb-4 text-sm text-slate-300">{interrupt.message}</p>
      <textarea
        className="mb-3 h-24 w-full resize-none rounded-lg border border-slate-700 bg-slate-900 p-3 text-sm text-slate-100 outline-none focus:border-indigo-400"
        placeholder="Feedback (required if rejecting) -- e.g. 'the roadmap timeline is unrealistic' or 'we're missing an offline mode requirement'"
        value={feedback}
        onChange={(e) => setFeedback(e.target.value)}
      />
      <div className="flex gap-3">
        <button
          disabled={resuming}
          onClick={() => onResume({ decision: 'approved' })}
          className="rounded-lg bg-emerald-500 px-4 py-2 text-sm font-medium text-white hover:bg-emerald-400 disabled:opacity-50"
        >
          Approve
        </button>
        <button
          disabled={resuming || !feedback.trim()}
          onClick={() => onResume({ decision: 'rejected', feedback: feedback.trim() })}
          className="rounded-lg bg-red-500 px-4 py-2 text-sm font-medium text-white hover:bg-red-400 disabled:opacity-50"
        >
          Reject with feedback
        </button>
      </div>
    </div>
  )
}
