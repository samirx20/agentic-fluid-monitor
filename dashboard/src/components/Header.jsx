export default function Header({ metadata }) {
  return (
    <div className="header">
      <h1>Agentic Fluid Dynamics Monitor</h1>
      <p className="subtitle">
        {metadata.source} &mdash; {metadata.timesteps} timesteps &mdash; Grid {metadata.grid}
      </p>
    </div>
  )
}
