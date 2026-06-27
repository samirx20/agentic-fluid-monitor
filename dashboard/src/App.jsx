import { useState, useEffect } from 'react'
import { AreaChart, Area, XAxis, YAxis, Tooltip, ResponsiveContainer, ReferenceLine } from 'recharts'

const BADGE = {
  deploy_boundary_damper: { cls: 'damper', label: 'Boundary Damper', color: 'var(--orange)' },
  alert_cooling_system: { cls: 'cooling', label: 'Cooling Alert', color: 'var(--red)' },
  reduce_inflow_pressure: { cls: 'pressure', label: 'Reduce Pressure', color: 'var(--purple)' },
}

const Tip = ({ active, payload, label }) => {
  if (!active || !payload?.length) return null
  return (
    <div style={{
      background:'#15151e',border:'1px solid #1e1e2a',borderRadius:8,padding:'8px 10px',
      fontSize:11,fontFamily:'JetBrains Mono',lineHeight:1.6
    }}>
      <div style={{color:'#5c5c72'}}>t = {label}</div>
      {payload.map((p,i) => (
        <div key={i} style={{color:p.color}}>{p.name}: {p.value.toFixed(5)}</div>
      ))}
    </div>
  )
}

export default function App() {
  const [data, setData] = useState(null)

  useEffect(() => {
    fetch('./results.json').then(r => r.json()).then(setData)
  }, [])

  if (!data) return <div className="app"><div className="empty">Loading...</div></div>

  const { meta, ts, int } = data
  const anomalies = ts.filter(s => s.a).length
  const maxV = meta.vmax

  return (
    <div className="app">
      <div className="hero">
        <h1><span>Agentic</span> Fluid Dynamics Monitor</h1>
        <div className="sub">{meta.src} &middot; {meta.w}x{meta.h} grid &middot; {meta.n} timesteps</div>
      </div>

      <div className="stats">
        <div className="stat s1"><div className="label">Timesteps</div><div className="value">{meta.n}</div></div>
        <div className="stat s2"><div className="label">Anomalies</div><div className="value">{anomalies}</div></div>
        <div className="stat s3"><div className="label">Interventions</div><div className="value">{int.length}</div></div>
        <div className="stat s4"><div className="label">Peak Velocity</div><div className="value">{maxV.toFixed(4)}</div></div>
      </div>

      <div className="card" style={{marginBottom:16}}>
        <h2 style={{fontSize:14,fontWeight:600,color:'var(--cyan)',marginBottom:12}}>System Metrics Over Time</h2>
        <div style={{height:180}}>
          <ResponsiveContainer width="100%" height="100%">
            <AreaChart data={ts}>
              <defs>
                <linearGradient id="gV" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="#f87171" stopOpacity={0.2}/>
                  <stop offset="95%" stopColor="#f87171" stopOpacity={0}/>
                </linearGradient>
                <linearGradient id="gK" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="#4ade80" stopOpacity={0.2}/>
                  <stop offset="95%" stopColor="#4ade80" stopOpacity={0}/>
                </linearGradient>
              </defs>
              <XAxis dataKey="t" stroke="#2a2a3a" tick={{fontSize:9,fill:'#5c5c72'}} />
              <YAxis stroke="#2a2a3a" tick={{fontSize:9,fill:'#5c5c72'}} width={50} />
              <Tooltip content={<Tip />} />
              {int.map((item, i) => (
                <ReferenceLine key={i} x={item.t} stroke={BADGE[item.type]?.color || '#666'} strokeDasharray="3 3" strokeWidth={1} />
              ))}
              <Area type="monotone" dataKey="v" stroke="#f87171" fill="url(#gV)" strokeWidth={1.5} dot={false} name="Velocity" />
              <Area type="monotone" dataKey="ke" stroke="#4ade80" fill="url(#gK)" strokeWidth={1.5} dot={false} name="KE" />
            </AreaChart>
          </ResponsiveContainer>
        </div>
        <div style={{display:'flex',gap:16,marginTop:8,fontSize:11,color:'var(--muted)'}}>
          <span style={{color:'#f87171'}}>&#9644; Velocity</span>
          <span style={{color:'#4ade80'}}>&#9644; Kinetic Energy</span>
          <span style={{color:'var(--muted)'}}>&#9644; Dashed lines = intervention points</span>
        </div>
      </div>

      <div className="card">
        <h2 style={{fontSize:14,fontWeight:600,color:'var(--purple)',marginBottom:16}}>
          Agent Decision Log ({int.length} interventions)
        </h2>
        {int.length === 0 && <div className="empty">No interventions - system remained stable</div>}
        <div style={{display:'flex',flexDirection:'column',gap:12}}>
          {int.map((item, i) => {
            const badge = BADGE[item.type] || { cls:'', label:item.type, color:'var(--muted)' }
            return (
              <div key={i} style={{
                display:'grid',gridTemplateColumns:'60px 1fr',gap:14,padding:'14px 16px',
                background:'var(--surface)',border:'1px solid var(--border)',borderRadius:10,
                borderLeft:`3px solid ${badge.color}`
              }}>
                <div style={{fontFamily:'JetBrains Mono',fontSize:13,fontWeight:600,color:'var(--blue)',paddingTop:2}}>
                  t = {item.t}
                </div>
                <div>
                  <div style={{display:'flex',alignItems:'center',gap:8,marginBottom:6}}>
                    <span className={`d-action ${badge.cls}`} style={{
                      fontSize:11,fontWeight:600,padding:'3px 8px',borderRadius:4,
                      background:`${badge.color}15`,color:badge.color
                    }}>{badge.label}</span>
                    <span style={{fontSize:11,color:'var(--dim)'}}>
                      Target: {item.target} &middot; Reduction: {(item.value*100).toFixed(0)}%
                    </span>
                  </div>
                  <div style={{fontSize:12,color:'var(--muted)',lineHeight:1.6}}>{item.reasoning}</div>
                </div>
              </div>
            )
          })}
        </div>
      </div>
    </div>
  )
}
