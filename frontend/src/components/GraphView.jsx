import { useMemo } from 'react'
import ReactFlow, { Background, Handle, Position } from 'reactflow'
import 'reactflow/dist/style.css'
import { EDGES, NODES } from '../graphShape'

const STATUS_STYLES = {
  pending: 'bg-slate-800 border-slate-600 text-slate-400',
  running: 'bg-amber-500/20 border-amber-400 text-amber-200 animate-pulse',
  done: 'bg-emerald-500/20 border-emerald-400 text-emerald-200',
  error: 'bg-red-500/20 border-red-400 text-red-200',
}

const STATUS_DOT = {
  pending: 'bg-slate-500',
  running: 'bg-amber-400',
  done: 'bg-emerald-400',
  error: 'bg-red-400',
}

function StatusNode({ data }) {
  const status = data.status || 'pending'
  return (
    <div
      className={`rounded-lg border px-3 py-2 text-xs font-medium shadow-sm w-[190px] transition-colors ${STATUS_STYLES[status]}`}
    >
      <Handle type="target" position={Position.Top} className="!bg-slate-500" />
      <div className="flex items-center gap-2">
        <span className={`h-2 w-2 rounded-full ${STATUS_DOT[status]}`} />
        <span>{data.label}</span>
      </div>
      <Handle type="source" position={Position.Bottom} className="!bg-slate-500" />
    </div>
  )
}

const nodeTypes = { statusNode: StatusNode }

export default function GraphView({ nodeStatuses }) {
  const nodes = useMemo(
    () =>
      NODES.map((n) => ({
        id: n.id,
        type: 'statusNode',
        position: { x: n.x, y: n.y },
        data: { label: n.label, status: nodeStatuses[n.id] || 'pending' },
      })),
    [nodeStatuses],
  )

  const edges = useMemo(
    () =>
      EDGES.map((e) => ({
        id: e.id,
        source: e.source,
        target: e.target,
        label: e.label,
        animated: e.dashed,
        style: e.dashed ? { strokeDasharray: '4 4', stroke: '#64748b' } : { stroke: '#475569' },
        labelStyle: { fill: '#94a3b8', fontSize: 10 },
      })),
    [],
  )

  return (
    <div className="h-[560px] w-full rounded-xl border border-slate-800 bg-slate-950">
      <ReactFlow
        nodes={nodes}
        edges={edges}
        nodeTypes={nodeTypes}
        fitView
        proOptions={{ hideAttribution: true }}
        nodesDraggable={false}
        nodesConnectable={false}
        elementsSelectable={false}
      >
        <Background color="#1e293b" gap={20} />
      </ReactFlow>
    </div>
  )
}
