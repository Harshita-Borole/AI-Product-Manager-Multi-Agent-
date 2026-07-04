import { useState } from 'react'

export default function IdeaInput({ onSubmit, submitting }) {
  const [idea, setIdea] = useState('')

  const handleSubmit = (e) => {
    e.preventDefault()
    if (!idea.trim() || submitting) return
    onSubmit(idea.trim())
  }

  return (
    <div className="mx-auto max-w-2xl">
      <h1 className="mb-2 text-3xl font-semibold text-slate-100">AI Product Manager</h1>
      <p className="mb-6 text-slate-400">
        Describe a raw product idea. A multi-agent LangGraph pipeline will turn it into a full PRD,
        prioritized features, user stories, sprint plan, risks, and a roadmap -- with a human
        approval gate before it's final.
      </p>
      <form onSubmit={handleSubmit} className="space-y-3">
        <textarea
          className="h-40 w-full resize-none rounded-lg border border-slate-700 bg-slate-900 p-4 text-slate-100 outline-none focus:border-indigo-400"
          placeholder="e.g. A mobile app that helps busy parents coordinate household chores and grocery lists with their kids..."
          value={idea}
          onChange={(e) => setIdea(e.target.value)}
        />
        <button
          type="submit"
          disabled={submitting || !idea.trim()}
          className="rounded-lg bg-indigo-500 px-5 py-2.5 font-medium text-white transition hover:bg-indigo-400 disabled:cursor-not-allowed disabled:opacity-50"
        >
          {submitting ? 'Starting run...' : 'Generate PRD'}
        </button>
      </form>
    </div>
  )
}
