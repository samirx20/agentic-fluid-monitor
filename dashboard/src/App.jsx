import { useState, useEffect } from 'react'
import Header from './components/Header'
import SummaryCards from './components/SummaryCards'
import FluidField from './components/FluidField'
import TimeSeriesChart from './components/TimeSeriesChart'
import QuadrantHeatmap from './components/QuadrantHeatmap'
import DecisionTimeline from './components/DecisionTimeline'

function App() {
  const [data, setData] = useState(null)
  const [selectedT, setSelectedT] = useState(0)

  useEffect(() => {
    fetch('./results.json')
      .then(r => r.json())
      .then(setData)
      .catch(console.error)
  }, [])

  if (!data) return <div className="app"><div className="no-data">Loading results...</div></div>

  return (
    <div className="app">
      <Header metadata={data.metadata} />
      <SummaryCards data={data} />
      <div className="main-grid">
        <div className="panel full-width">
          <h2>Velocity Field</h2>
          <FluidField
            snapshots={data.field_snapshots}
            timeseries={data.timeseries}
            selectedT={selectedT}
            onSelectT={setSelectedT}
          />
        </div>
        <div className="panel">
          <h2>Time Series</h2>
          <TimeSeriesChart
            timeseries={data.timeseries}
            selectedT={selectedT}
            onSelectT={setSelectedT}
          />
        </div>
        <div className="panel">
          <h2>Quadrant Hotspot</h2>
          <QuadrantHeatmap
            timeseries={data.timeseries}
            selectedT={selectedT}
            onSelectT={setSelectedT}
          />
        </div>
        <div className="panel full-width">
          <h2>Decision Timeline</h2>
          <DecisionTimeline interventions={data.interventions} />
        </div>
      </div>
    </div>
  )
}

export default App
