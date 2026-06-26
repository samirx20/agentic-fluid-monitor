export default function DecisionTimeline({ interventions }) {
  if (!interventions.length) {
    return <div className="no-data">No interventions recorded. System remained stable.</div>
  }

  return (
    <div className="timeline-list">
      {interventions.map((item, i) => (
        <div key={i} className="timeline-item">
          <div className="timeline-t">T={item.t}</div>
          <div className="timeline-reasoning">{item.reasoning}</div>
          <div className="timeline-action">
            <span className={`action-type ${item.action_type}`}>
              {item.action_type.replace(/_/g, ' ')}
            </span>
            <div style={{ fontSize: 11, color: '#888', marginTop: 4 }}>
              Target: {item.target} | Value: {(item.value * 100).toFixed(0)}%
            </div>
          </div>
        </div>
      ))}
    </div>
  )
}
