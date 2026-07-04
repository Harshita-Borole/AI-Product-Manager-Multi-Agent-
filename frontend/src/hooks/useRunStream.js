import { useEffect, useRef, useState } from 'react'
import { getRun, streamUrl } from '../api/client'

const TERMINAL_TYPES = new Set(['interrupt', 'done', 'run_error'])

export function useRunStream(runId, generation) {
  const [nodeStatuses, setNodeStatuses] = useState({})
  const [interrupt, setInterrupt] = useState(null)
  const [latestState, setLatestState] = useState(null)
  const [runStatus, setRunStatus] = useState('idle')
  const [error, setError] = useState(null)
  const esRef = useRef(null)

  useEffect(() => {
    if (!runId) return undefined

    setInterrupt(null)
    setError(null)
    setRunStatus('running')

    const es = new EventSource(streamUrl(runId))
    esRef.current = es

    es.onmessage = (e) => {
      const event = JSON.parse(e.data)
      if (event.type === 'node_started') {
        setNodeStatuses((prev) => ({ ...prev, [event.node]: 'running' }))
      } else if (event.type === 'node_completed') {
        setNodeStatuses((prev) => ({ ...prev, [event.node]: 'done' }))
      } else if (event.type === 'node_error') {
        setNodeStatuses((prev) => ({ ...prev, [event.node]: 'error' }))
      } else if (event.type === 'interrupt') {
        setInterrupt(event.payload)
        setRunStatus('waiting_for_approval')
        getRun(runId).then((r) => setLatestState(r.state))
      } else if (event.type === 'done') {
        setInterrupt(null)
        setRunStatus('completed')
        getRun(runId).then((r) => setLatestState(r.state))
      } else if (event.type === 'run_error') {
        setInterrupt(null)
        setRunStatus('error')
        setError(event.error)
      }

      if (!event._replay && TERMINAL_TYPES.has(event.type)) {
        es.close()
      }
    }

    es.onerror = () => {
      es.close()
    }

    return () => es.close()
  }, [runId, generation])

  return { nodeStatuses, interrupt, latestState, runStatus, error }
}
