export default function SummaryCards({ data }) {
  const anomalies = data.timeseries.filter(t => t.action !== null).length
  const maxV = data.metadata.max_velocity_reached

  return (
    <div className="stats-grid">
      <div className="stat-card blue">
        <div className="label">Timesteps</div>
        <div className="value">{data.metadata.timesteps}</div>
      </div>
      <div className="stat-card orange">
        <div className="label">Anomalies</div>
        <div className="value">{anomalies}</div>
      </div>
      <div className="stat-card red">
        <div className="label">Interventions</div>
        <div className="value">{data.interventions.length}</div>
      </div>
      <div className="stat-card green">
        <div className="label">Max Velocity</div>
        <div className="value">{maxV.toFixed(4)}</div>
      </div>
    </div>
  )
}
