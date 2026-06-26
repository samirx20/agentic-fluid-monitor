import {
  LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip,
  ReferenceLine, ResponsiveContainer, Legend
} from 'recharts'

export default function TimeSeriesChart({ timeseries, selectedT, onSelectT }) {
  const handleClick = (e) => {
    if (e?.activePayload?.[0]) {
      onSelectT(e.activePayload[0].payload.t)
    }
  }

  return (
    <ResponsiveContainer width="100%" height={300}>
      <LineChart
        data={timeseries}
        onClick={handleClick}
        style={{ cursor: 'pointer' }}
      >
        <CartesianGrid strokeDasharray="3 3" stroke="#2a2a4a" />
        <XAxis
          dataKey="t"
          stroke="#666"
          tick={{ fontSize: 11 }}
          label={{ value: 'Timestep', position: 'bottom', offset: -5, fill: '#888' }}
        />
        <YAxis stroke="#666" tick={{ fontSize: 11 }} />
        <Tooltip
          contentStyle={{
            background: '#1a1a2e',
            border: '1px solid #2a2a4a',
            borderRadius: 8,
            fontSize: 12,
          }}
        />
        <Legend wrapperStyle={{ fontSize: 12 }} />
        <ReferenceLine x={selectedT} stroke="#4fc3f7" strokeDasharray="4 4" />
        <Line
          type="monotone"
          dataKey="max_velocity"
          stroke="#ef5350"
          strokeWidth={2}
          dot={false}
          name="Max Velocity"
        />
        <Line
          type="monotone"
          dataKey="mean_ke"
          stroke="#66bb6a"
          strokeWidth={2}
          dot={false}
          name="Mean KE"
        />
        <Line
          type="monotone"
          dataKey="pressure_var"
          stroke="#ffa726"
          strokeWidth={2}
          dot={false}
          name="Pressure Var"
        />
      </LineChart>
    </ResponsiveContainer>
  )
}
