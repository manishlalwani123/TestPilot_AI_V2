import { useEffect, useMemo, useState } from 'react'
import { Activity, ArrowDownToLine, ArrowUpRight, Bot, Check, CheckCircle2, ChevronRight, CircleHelp, Clock3, Code2, FileText, Globe2, LayoutDashboard, Link2, LoaderCircle, Menu, Play, Plus, Search, Settings2, ShieldCheck, Sparkles, XCircle, Zap } from 'lucide-react'
import { api } from './services/api'

const initialRows = [
  { label: 'Broken links', value: '—', hint: 'Detected during scan', icon: Link2 },
  { label: 'Buttons detected', value: '—', hint: 'Interactive elements', icon: Zap },
  { label: 'Forms detected', value: '—', hint: 'Input workflows', icon: FileText },
  { label: 'Latest run', value: 'Ready', hint: 'Start your first scan', icon: Clock3 },
]

function App() {
  const [url, setUrl] = useState('https://the-internet.herokuapp.com/')
  const [activeRun, setActiveRun] = useState(null)
  const [history, setHistory] = useState([])
  const [apiOnline, setApiOnline] = useState(false)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [tab, setTab] = useState('Overview')
  const [search, setSearch] = useState('')

  const refreshHistory = async () => { try { setHistory(await api.getScans()) } catch { /* API status is shown separately */ } }
  useEffect(() => {
    api.health().then(() => setApiOnline(true)).catch(() => setApiOnline(false))
    refreshHistory()
  }, [])
  useEffect(() => {
    if (!activeRun || !['queued', 'running'].includes(activeRun.status)) return
    const timer = setInterval(async () => {
      try {
        const next = await api.getScan(activeRun.run_id)
        setActiveRun(next)
        if (['completed', 'failed'].includes(next.status)) { setBusy(false); refreshHistory() }
      } catch (e) { setError(e.message); setBusy(false) }
    }, 1800)
    return () => clearInterval(timer)
  }, [activeRun?.run_id, activeRun?.status])

  const result = activeRun?.result
  const summary = result?.summary
  const rows = useMemo(() => [
    { label: 'Broken links', value: summary ? summary.failed : '—', hint: 'Failed or unreachable', icon: Link2 },
    { label: 'Buttons detected', value: summary ? summary.buttons : '—', hint: 'Interactive elements', icon: Zap },
    { label: 'Forms detected', value: summary ? summary.forms : '—', hint: 'Input workflows', icon: FileText },
    { label: 'Latest run', value: activeRun?.status === 'completed' ? 'Complete' : activeRun?.status || 'Ready', hint: activeRun?.stage || 'Start a website scan', icon: Clock3 },
  ], [summary, activeRun])

  async function runScan(event) {
    event.preventDefault(); setError(''); setBusy(true); setActiveRun(null)
    try {
      const response = await api.startScan(url)
      setActiveRun({ run_id: response.run_id, status: response.status, stage: 'Queued' })
      refreshHistory()
    } catch (e) { setError(e.message); setBusy(false) }
  }
  async function openHistory(item) {
    try { setActiveRun(await api.getScan(item.run_id)); setTab('Overview'); setError('') }
    catch (e) { setError(e.message) }
  }
  const linkRows = result?.link_results?.filter(x => `${x.url} ${x.status}`.toLowerCase().includes(search.toLowerCase())) || []

  return <div className="shell">
    <aside className="sidebar">
      <div className="brand"><div className="brand-mark"><Activity size={21}/></div><div><b>TestPilot<span> AI</span></b><small>QUALITY ENGINE</small></div></div>
      <div className="workspace-label">WORKSPACE</div>
      <nav>{[['Overview', LayoutDashboard], ['Test history', Clock3], ['Reports', FileText]].map(([name, Icon]) => <button key={name} className={`nav-item ${tab === name ? 'selected' : ''}`} onClick={() => setTab(name)}><Icon size={17}/>{name}{name === 'Test history' && <span className="nav-count">{history.length}</span>}</button>)}</nav>
      <div className="sidebar-bottom"><div className="help-card"><div className="help-icon"><CircleHelp size={17}/></div><b>Need a hand?</b><p>Run your first scan and discover issues before your users do.</p><a href="https://www.selenium.dev/documentation/" target="_blank" rel="noreferrer">Selenium docs <ArrowUpRight size={13}/></a></div><button className="nav-item muted"><Settings2 size={17}/> Settings</button><div className="profile"><div className="avatar">TP</div><div><b>TestPilot Workspace</b><small>Personal workspace</small></div><ChevronRight size={16}/></div></div>
    </aside>

    <main className="main">
      <header className="topbar"><div className="crumb"><span>Workspace</span><ChevronRight size={14}/><b>{tab}</b></div><div className="top-actions"><div className={`api-status ${apiOnline ? 'online' : 'offline'}`}><i/>{apiOnline ? 'API connected' : 'API disconnected'}</div><div className="top-avatar">TP</div></div></header>
      <div className="content">
        <div className="page-heading"><div><div className="eyebrow"><Sparkles size={13}/> AUTOMATED WEBSITE QA</div><h1>{tab === 'Overview' ? 'Testing overview' : tab}</h1><p>Find broken links, inspect page elements and understand website health.</p></div><div className="date-chip"><ShieldCheck size={15}/> Safe scan mode</div></div>

        {tab === 'Overview' && <>
          <section className="hero-card"><div className="hero-copy"><div className="hero-kicker"><span className="pulse-dot"/> YOUR TESTING COMMAND CENTER</div><h2>Ship with confidence.<br/><em>Catch issues earlier.</em></h2><p>Run a browser-powered website scan and get a clear report of links, buttons, forms and potential failures.</p><div className="hero-points"><span><Check size={14}/> Selenium powered</span><span><Check size={14}/> Actionable reports</span><span><Check size={14}/> AI-ready analysis</span></div></div><div className="hero-art"><div className="orbit orbit-one"/><div className="orbit orbit-two"/><div className="core"><Code2 size={39}/></div><div className="float-card float-top"><CheckCircle2 size={16}/> Browser scan <b>Ready</b></div><div className="float-card float-bottom"><Zap size={16}/> Smart QA <b>Live</b></div></div></section>

          <section className="scan-panel"><div className="section-title"><div><h3>Start a new test</h3><p>Enter a public website URL you own or have permission to test.</p></div><span className="step-tag">01 <span>/</span> TARGET</span></div><form className="scan-form" onSubmit={runScan}><div className="url-input"><Globe2 size={19}/><input type="url" value={url} onChange={e => setUrl(e.target.value)} placeholder="https://yourwebsite.com" required/><span className="https-tag">HTTPS</span></div><button className="run-button" disabled={busy || !apiOnline}><Play size={16} fill="currentColor"/>{busy ? 'Scanning…' : 'Run website test'}</button></form>{!apiOnline && <div className="inline-note warning">Start the backend API to enable website scans. See the README setup steps.</div>}{error && <div className="inline-note error"><XCircle size={15}/>{error}</div>}</section>

          {activeRun && <section className="run-panel"><div className="run-heading"><div><span className="section-kicker">CURRENT EXECUTION</span><h3>{activeRun.status === 'completed' ? 'Scan completed' : activeRun.status === 'failed' ? 'Scan failed' : 'Testing in progress'}</h3><p>{activeRun.url}</p></div><span className={`status-pill ${activeRun.status}`}>{activeRun.status}</span></div>{['queued','running'].includes(activeRun.status) ? <div className="progress-wrap"><div className="progress-line"><span/></div><div className="progress-caption"><LoaderCircle className="spin" size={14}/>{activeRun.stage || 'Working'}<span>Keep this page open</span></div></div> : activeRun.status === 'failed' ? <div className="inline-note error">{activeRun.error || 'The scan could not complete.'}</div> : <><div className="result-stats"><div><b>{summary?.total_links ?? 0}</b><small>Links checked</small></div><div className="good"><b>{summary?.passed ?? 0}</b><small>Passed</small></div><div className="bad"><b>{summary?.failed ?? 0}</b><small>Failed</small></div><div><b>{summary?.skipped ?? 0}</b><small>Skipped</small></div></div><div className="report-links">{Object.entries(result?.reports || {}).map(([kind, file]) => <a key={kind} href={api.file(file)} target="_blank" rel="noreferrer"><ArrowDownToLine size={15}/> {kind.toUpperCase()} report</a>)}<a href={api.screenshot(result.scan.screenshot)} target="_blank" rel="noreferrer"><ArrowUpRight size={15}/> Screenshot</a></div><div className="ai-box"><div className="ai-title"><Bot size={17}/> AI failure analysis</div><p>{result?.ai_analysis}</p></div></>}</section>}

          <section className="metrics-grid">{rows.map(({label,value,hint,icon:Icon}) => <div className="metric-card" key={label}><div className="metric-top"><span>{label}</span><div className="metric-icon"><Icon size={17}/></div></div><strong>{value}</strong><small>{hint}</small></div>)}</section>

          {result && <section className="table-panel"><div className="table-heading"><div><h3>Link test results</h3><p>HTTP response checks for discovered links</p></div><div className="table-search"><Search size={15}/><input placeholder="Filter links…" value={search} onChange={e => setSearch(e.target.value)}/></div></div><div className="table-scroll"><table><thead><tr><th>STATUS</th><th>LINK</th><th>HTTP</th><th>DETAILS</th></tr></thead><tbody>{linkRows.slice(0,100).map((row,i)=><tr key={`${row.url}-${i}`}><td><span className={`table-status ${row.status}`}>{row.status}</span></td><td className="url-cell">{row.url}</td><td>{row.status_code || '—'}</td><td className="details-cell">{row.details}</td></tr>)}</tbody></table>{linkRows.length === 0 && <div className="empty-state">No link results match this filter.</div>}</div></section>}
          <section className="bottom-grid"><div className="mini-panel"><div className="mini-icon purple"><Link2 size={18}/></div><div><b>Link health</b><p>HTTP status checks across discovered links.</p></div></div><div className="mini-panel"><div className="mini-icon blue"><FileText size={18}/></div><div><b>Element discovery</b><p>Inspect buttons, forms and input fields.</p></div></div><div className="mini-panel"><div className="mini-icon green"><Bot size={18}/></div><div><b>AI assistance</b><p>Optional plain-language failure analysis.</p></div></div></section>
        </>}

        {tab === 'Test history' && <section className="table-panel history-panel"><div className="table-heading"><div><h3>Recent executions</h3><p>Scan history available in this running backend session.</p></div><button className="small-action" onClick={refreshHistory}>Refresh</button></div>{history.length ? history.map(item => <button className="history-row" key={item.run_id} onClick={() => openHistory(item)}><div className="history-icon"><Globe2 size={17}/></div><div className="history-main"><b>{item.url}</b><small>{new Date(item.created_at).toLocaleString()} · {item.run_id}</small></div><span className={`status-pill ${item.status}`}>{item.status}</span><ChevronRight size={16}/></button>) : <div className="empty-state">No scans yet. Start a website test from Overview.</div>}</section>}
        {tab === 'Reports' && <section className="table-panel"><div className="table-heading"><div><h3>Generated reports</h3><p>Open a completed scan to download its HTML, CSV and JSON files.</p></div></div>{history.filter(x => x.status === 'completed' && x.result?.reports).map(item => <div className="history-row" key={item.run_id}><div className="history-icon"><FileText size={17}/></div><div className="history-main"><b>{item.url}</b><small>{item.run_id}</small></div>{Object.entries(item.result.reports).map(([k,v])=><a className="report-mini-link" key={k} href={api.file(v)} target="_blank" rel="noreferrer">{k.toUpperCase()}</a>)}</div>)}{!history.some(x => x.status === 'completed') && <div className="empty-state">Your reports will appear here after the first successful scan.</div>}</section>}
        <footer>© 2026 TestPilot AI <span>Built for reliable website quality checks.</span></footer>
      </div>
    </main>
  </div>
}
export default App
