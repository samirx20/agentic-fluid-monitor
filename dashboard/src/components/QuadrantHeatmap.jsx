import { useMemo } from 'react'

const QUADRANT_POSITIONS = {
  Q1: { row: 0, col: 1 },
  Q2: { row: 0, col: 0 },
  Q3: { row: 1, col: 0 },
  Q4: { row: 1, col: 1 },
}

const QUADRANT_LABELS = {
  Q1: 'Top-Right',
  Q2: 'Top-Left',
  Q3: 'Bottom-Left',
  Q4: 'Bottom-Right',
}

export default function QuadrantHeatmap({ timeseries, selectedT, onSelectT }) {
  const maxVel = useMemo(
    () => Math.max(...timeseries.map(t => t.max_velocity)),
    [timeseries]
  )

  const current = timeseries[selectedT] || timeseries[0]

  const quadrantColors = useMemo(() => {
    if (!current?.quadrant_max_velocities) return {}
    const qv = current.quadrant_max_velocities
    const colors = {}
    for (const [q, v] of Object.entries(qv)) {
      const intensity = Math.min(v / (maxVel || 1), 1)
      colors[q] = `rgba(79, 195, 247, ${0.15 + intensity * 0.85})`
    }
    return colors
  }, [current, maxVel])

  return (
    <div>
      <div className="quadrant-grid">
        {[0, 1].map(row =>
          [0, 1].map(col => {
            const q = Object.entries(QUADRANT_POSITIONS).find(
              ([, pos]) => pos.row === row && pos.col === col
            )?.[0]
            const isActive = q === current?.quadrant_analysis
            return (
              <div
                key={`${row}-${col}`}
                className="quadrant-cell"
                style={{
                  background: quadrantColors[q] || 'rgba(255,255,255,0.05)',
                  border: isActive ? '2px solid #ef5350' : '1px solid #2a2a4a',
                  fontWeight: isActive ? 800 : 400,
                  color: isActive ? '#fff' : '#888',
                }}
              >
                {q}
              </div>
            )
          })
        )}
      </div>
      <div style={{ textAlign: 'center', marginTop: 12, fontSize: 12, color: '#a0a0b0' }}>
        Active hotspot: <strong style={{ color: '#ef5350' }}>{current?.quadrant_analysis}</strong>
        {current?.quadrant_max_velocities && (
          <div style={{ marginTop: 6 }}>
            {Object.entries(current.quadrant_max_velocities).map(([q, v]) => (
              <span key={q} style={{ marginRight: 10 }}>
                {q}: {v.toFixed(4)}
              </span>
            ))}
          </div>
        )}
      </div>
      <div style={{ textAlign: 'center', marginTop: 8, fontSize: 11, color: '#666' }}>
        {QUADRANT_LABELS[current?.quadrant_analysis] || ''}
      </div>
    </div>
  )
}
