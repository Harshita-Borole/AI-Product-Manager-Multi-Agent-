import DOMPurify from 'dompurify'
import { marked } from 'marked'
import { useMemo, useState } from 'react'

const TABS = ['PRD', 'Research', 'Features', 'Stories', 'Sprints', 'Risks', 'Roadmap']

function downloadMarkdown(markdown) {
  const blob = new Blob([markdown || ''], { type: 'text/markdown' })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = 'PRD.md'
  a.click()
  URL.revokeObjectURL(url)
}

export default function ResultsView({ state }) {
  const [tab, setTab] = useState('PRD')
  const prdHtml = useMemo(() => {
    if (!state?.prd_document) return ''
    return DOMPurify.sanitize(marked.parse(state.prd_document))
  }, [state?.prd_document])

  if (!state) return null

  const competitors = state.market_research?.competitors || []
  const marketTrends = state.market_research?.market_trends || []
  const opportunities = state.market_research?.opportunities || []
  const sources = state.market_research?.sources || []
  const personas = state.personas?.personas || []
  const features = state.prioritized_features?.features || []
  const stories = state.user_stories?.stories || []
  const sprints = state.sprint_plan?.sprints || []
  const risks = state.risks?.risks || []
  const phases = state.roadmap?.phases || []

  return (
    <div className="rounded-xl border border-slate-800 bg-slate-950">
      <div className="flex items-center justify-between border-b border-slate-800 px-4">
        <div className="flex gap-1">
          {TABS.map((t) => (
            <button
              key={t}
              onClick={() => setTab(t)}
              className={`px-3 py-2.5 text-sm font-medium transition ${
                tab === t
                  ? 'border-b-2 border-indigo-400 text-indigo-200'
                  : 'text-slate-400 hover:text-slate-200'
              }`}
            >
              {t}
            </button>
          ))}
        </div>
        {tab === 'PRD' && state.prd_document && (
          <button
            onClick={() => downloadMarkdown(state.prd_document)}
            className="rounded-md border border-slate-700 px-3 py-1.5 text-xs text-slate-300 hover:bg-slate-800"
          >
            Download .md
          </button>
        )}
      </div>

      <div className="max-h-[600px] overflow-y-auto p-5">
        {tab === 'PRD' && (
          <div
            className="prose prose-invert prose-sm max-w-none prose-headings:text-slate-100 prose-p:text-slate-300 prose-li:text-slate-300 prose-table:text-slate-300"
            dangerouslySetInnerHTML={{ __html: prdHtml }}
          />
        )}

        {tab === 'Research' && (
          <div className="space-y-6">
            <div>
              <h3 className="mb-2 text-xs font-semibold uppercase tracking-wide text-slate-500">
                Competitors
              </h3>
              <div className="space-y-3">
                {competitors.map((c, i) => (
                  <div key={i} className="rounded-lg border border-slate-800 p-3">
                    <div className="font-medium text-slate-100">{c.name}</div>
                    <div className="text-sm text-slate-400">{c.description}</div>
                    {(c.strengths?.length > 0 || c.weaknesses?.length > 0) && (
                      <div className="mt-2 grid grid-cols-2 gap-3 text-xs">
                        {c.strengths?.length > 0 && (
                          <div>
                            <span className="text-emerald-400">Strengths:</span>{' '}
                            <span className="text-slate-400">{c.strengths.join(', ')}</span>
                          </div>
                        )}
                        {c.weaknesses?.length > 0 && (
                          <div>
                            <span className="text-red-400">Weaknesses:</span>{' '}
                            <span className="text-slate-400">{c.weaknesses.join(', ')}</span>
                          </div>
                        )}
                      </div>
                    )}
                  </div>
                ))}
                {competitors.length === 0 && <p className="text-sm text-slate-500">None found.</p>}
              </div>
            </div>

            {marketTrends.length > 0 && (
              <div>
                <h3 className="mb-2 text-xs font-semibold uppercase tracking-wide text-slate-500">
                  Market Trends
                </h3>
                <ul className="list-inside list-disc space-y-1 text-sm text-slate-300">
                  {marketTrends.map((t, i) => (
                    <li key={i}>{t}</li>
                  ))}
                </ul>
              </div>
            )}

            {opportunities.length > 0 && (
              <div>
                <h3 className="mb-2 text-xs font-semibold uppercase tracking-wide text-slate-500">
                  Opportunities
                </h3>
                <ul className="list-inside list-disc space-y-1 text-sm text-slate-300">
                  {opportunities.map((o, i) => (
                    <li key={i}>{o}</li>
                  ))}
                </ul>
              </div>
            )}

            {sources.length > 0 && (
              <div>
                <h3 className="mb-2 text-xs font-semibold uppercase tracking-wide text-slate-500">
                  Sources (live via Tavily)
                </h3>
                <ul className="space-y-1 text-sm">
                  {sources.map((s, i) => (
                    <li key={i}>
                      <a
                        href={s}
                        target="_blank"
                        rel="noreferrer"
                        className="break-all text-indigo-300 hover:underline"
                      >
                        {s}
                      </a>
                    </li>
                  ))}
                </ul>
              </div>
            )}

            <div>
              <h3 className="mb-2 text-xs font-semibold uppercase tracking-wide text-slate-500">
                Personas
              </h3>
              <div className="space-y-3">
                {personas.map((p, i) => (
                  <div key={i} className="rounded-lg border border-slate-800 p-3">
                    <div className="font-medium text-slate-100">
                      {p.name} <span className="font-normal text-slate-500">-- {p.role}</span>
                    </div>
                    {p.goals?.length > 0 && (
                      <div className="mt-1 text-xs">
                        <span className="text-emerald-400">Goals:</span>{' '}
                        <span className="text-slate-400">{p.goals.join(', ')}</span>
                      </div>
                    )}
                    {p.pain_points?.length > 0 && (
                      <div className="mt-1 text-xs">
                        <span className="text-amber-400">Pain points:</span>{' '}
                        <span className="text-slate-400">{p.pain_points.join(', ')}</span>
                      </div>
                    )}
                    {p.demographics && (
                      <div className="mt-1 text-xs text-slate-500">{p.demographics}</div>
                    )}
                  </div>
                ))}
                {personas.length === 0 && <p className="text-sm text-slate-500">None generated.</p>}
              </div>
            </div>
          </div>
        )}

        {tab === 'Features' && (
          <table className="w-full text-left text-sm text-slate-300">
            <thead className="text-slate-500">
              <tr>
                <th className="pb-2">ID</th>
                <th className="pb-2">Name</th>
                <th className="pb-2">RICE</th>
                <th className="pb-2">Justification</th>
              </tr>
            </thead>
            <tbody>
              {features.map((f) => (
                <tr key={f.id} className="border-t border-slate-800">
                  <td className="py-2 pr-2 font-mono text-xs text-slate-500">{f.id}</td>
                  <td className="py-2 pr-2 font-medium text-slate-100">{f.name}</td>
                  <td className="py-2 pr-2 text-emerald-300">{f.rice_score?.toFixed?.(1)}</td>
                  <td className="py-2 text-slate-400">{f.justification}</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}

        {tab === 'Stories' && (
          <ul className="space-y-3">
            {stories.map((s) => (
              <li key={s.id} className="rounded-lg border border-slate-800 p-3">
                <div className="mb-1 font-mono text-xs text-slate-500">
                  {s.id} -&gt; {s.feature_id}
                </div>
                <div className="text-sm text-slate-200">
                  As a <span className="font-semibold">{s.as_a}</span>, I want {s.i_want}, so that{' '}
                  {s.so_that}.
                </div>
                <ul className="mt-2 list-inside list-disc text-xs text-slate-400">
                  {(s.acceptance_criteria || []).map((ac, i) => (
                    <li key={i}>{ac}</li>
                  ))}
                </ul>
              </li>
            ))}
          </ul>
        )}

        {tab === 'Sprints' && (
          <div className="space-y-3">
            {sprints.map((sp) => (
              <div key={sp.sprint_number} className="rounded-lg border border-slate-800 p-3">
                <div className="mb-1 flex items-center justify-between">
                  <span className="font-semibold text-slate-100">Sprint {sp.sprint_number}</span>
                  <span className="text-xs text-slate-500">{sp.estimated_effort_points} pts</span>
                </div>
                <div className="text-sm text-slate-400">{sp.goal}</div>
                <div className="mt-1 font-mono text-xs text-slate-500">{(sp.story_ids || []).join(', ')}</div>
              </div>
            ))}
          </div>
        )}

        {tab === 'Risks' && (
          <div className="space-y-3">
            {risks.map((r) => (
              <div key={r.id} className="rounded-lg border border-slate-800 p-3">
                <div className="mb-1 flex items-center gap-2 text-xs">
                  <span className="rounded bg-slate-800 px-2 py-0.5 uppercase text-slate-400">
                    {r.category}
                  </span>
                  <span
                    className={`rounded px-2 py-0.5 uppercase ${
                      r.severity === 'high'
                        ? 'bg-red-500/20 text-red-300'
                        : r.severity === 'medium'
                          ? 'bg-amber-500/20 text-amber-300'
                          : 'bg-slate-700 text-slate-300'
                    }`}
                  >
                    {r.severity}
                  </span>
                </div>
                <div className="text-sm text-slate-200">{r.description}</div>
                <div className="mt-1 text-xs text-slate-500">Mitigation: {r.mitigation}</div>
              </div>
            ))}
          </div>
        )}

        {tab === 'Roadmap' && (
          <div className="space-y-3">
            {phases.map((p, i) => (
              <div key={i} className="rounded-lg border border-slate-800 p-3">
                <div className="mb-1 flex items-center justify-between">
                  <span className="font-semibold text-slate-100">{p.phase_name}</span>
                  <span className="text-xs text-slate-500">{p.timeframe}</span>
                </div>
                <div className="font-mono text-xs text-slate-500">{(p.feature_ids || []).join(', ')}</div>
                {p.milestones?.length > 0 && (
                  <ul className="mt-1 list-inside list-disc text-xs text-slate-400">
                    {p.milestones.map((m, j) => (
                      <li key={j}>{m}</li>
                    ))}
                  </ul>
                )}
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}
