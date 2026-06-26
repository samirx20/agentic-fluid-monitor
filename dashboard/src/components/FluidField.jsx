import { useRef, useEffect, useState } from 'react'

export default function FluidField({ snapshots, timeseries, selectedT, onSelectT }) {
  const canvasRef = useRef(null)
  const [snapshotMap] = useState(() => {
    const map = {}
    snapshots.forEach(s => { map[s.t] = s })
    return map
  })

  const currentSnapshot = snapshotMap[selectedT] || snapshots[0]
  const totalSteps = timeseries.length

  useEffect(() => {
    if (!currentSnapshot) return
    const img = new Image()
    img.onload = () => {
      const canvas = canvasRef.current
      canvas.width = img.width
      canvas.height = img.height
      canvas.getContext('2d').drawImage(img, 0, 0)
    }
    img.src = `data:image/png;base64,${currentSnapshot.image_base64}`
  }, [currentSnapshot])

  const isIntervention = currentSnapshot?.label === 'Intervention'

  return (
    <div>
      <div className="fluid-canvas-wrapper">
        <canvas ref={canvasRef} />
        {currentSnapshot && (
          <span className={`snapshot-label ${isIntervention ? 'intervention' : ''}`}>
            {currentSnapshot.label} (t={currentSnapshot.t})
          </span>
        )}
      </div>
      <div className="slider-row">
        <label>Timestep</label>
        <input
          type="range"
          min={0}
          max={totalSteps - 1}
          value={selectedT}
          onChange={e => onSelectT(Number(e.target.value))}
        />
        <span className="t-value">{selectedT}</span>
      </div>
    </div>
  )
}
