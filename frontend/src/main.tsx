import { StrictMode, useEffect, useState } from "react";
import { createRoot } from "react-dom/client";
import "./styles.css";

type Provider = { id: string; name: string; model: string; available: boolean; synthetic: boolean };
type ArenaResult = {
  provider: string;
  model: string;
  output?: string;
  latency_ms: number;
  token_usage?: { input?: number; output?: number; total?: number } | null;
  estimated_cost_usd?: number | null;
  error?: string | null;
  synthetic?: boolean;
};
type Page = "Overview" | "Model Arena" | "Agent Studio" | "Benchmarks" | "Safety Lab" | "Experiments";

const API = `${import.meta.env.VITE_API_URL || `http://${window.location.hostname}:8000`}/api/v1`;

function App() {
  const [page, setPage] = useState<Page>("Model Arena");
  const [providers, setProviders] = useState<Provider[]>([]);
  const [selected, setSelected] = useState<string[]>(["demo"]);
  const [prompt, setPrompt] = useState("");
  const [results, setResults] = useState<ArenaResult[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [dashboard, setDashboard] = useState<any>(null);
  const [agentPrompt, setAgentPrompt] = useState("");
  const [verification, setVerification] = useState(true);
  const [agentResult, setAgentResult] = useState<any>(null);
  const [safetyResult, setSafetyResult] = useState<any>(null);
  const [benchmarkResult, setBenchmarkResult] = useState<any>(null);
  const [experiments, setExperiments] = useState<any[]>([]);
  const [experimentName, setExperimentName] = useState("");
  const [saved, setSaved] = useState(false);
  const [ablation, setAblation] = useState<any>(null);
  const [importResult, setImportResult] = useState<any>(null);
  const [user, setUser] = useState<any>(null);
  const [authOpen, setAuthOpen] = useState(false);
  const [authMode, setAuthMode] = useState<"login" | "register">("login");
  const [authEmail, setAuthEmail] = useState("");
  const [authName, setAuthName] = useState("");
  const [authPassword, setAuthPassword] = useState("");
  const [authError, setAuthError] = useState("");

  useEffect(() => {
    fetch(`${API}/arena/providers`)
      .then((response) => response.json())
      .then((data) => setProviders(data.providers))
      .catch(() => setError("Could not reach the NEXUS LAB backend."));
  }, []);

  useEffect(() => {
    fetch(`${API}/auth/me`, { credentials: "include" })
      .then((response) => response.ok ? response.json() : null)
      .then((body) => setUser(body))
      .catch(() => setUser(null));
  }, []);

  async function submitAuth() {
    setAuthError("");
    const path = authMode === "login" ? "login" : "register";
    const body = authMode === "login"
      ? { email: authEmail, password: authPassword }
      : { email: authEmail, display_name: authName, password: authPassword };
    try {
      const response = await fetch(`${API}/auth/${path}`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        credentials: "include",
        body: JSON.stringify(body),
      });
      const payload = await response.json();
      if (!response.ok) throw new Error(payload.detail || "Authentication failed.");
      setUser(payload);
      setAuthOpen(false);
      setAuthPassword("");
    } catch (caught) {
      setAuthError(caught instanceof Error ? caught.message : "Authentication failed.");
    }
  }

  async function logout() {
    await fetch(`${API}/auth/logout`, { method: "POST", credentials: "include" });
    setUser(null);
    setAuthMode("login");
    setAuthOpen(false);
  }

  useEffect(() => {
    if (page === "Overview") loadDashboard();
    if (page === "Experiments") loadExperiments();
  }, [page]);

  async function loadDashboard() {
    try {
      const response = await fetch(`${API}/dashboard`, { credentials: "include" });
      if (response.status === 401) { setAuthOpen(true); setDashboard(null); return; }
      setDashboard(await response.json());
    } catch {
      setError("Could not load dashboard data.");
    }
  }

  async function loadExperiments() {
    try {
      const response = await fetch(`${API}/experiments`, { credentials: "include" });
      if (response.status === 401) { setAuthOpen(true); setExperiments([]); return; }
      setExperiments(await response.json());
    } catch {
      setError("Could not load experiments.");
    }
  }

  async function runComparison() {
    setLoading(true);
    setError("");
    setResults([]);
    setSaved(false);
    try {
      const response = await fetch(`${API}/arena/compare`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ prompt, providers: selected }),
      });
      if (!response.ok) throw new Error(`API returned ${response.status}`);
      setResults(await response.json());
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Comparison failed.");
    } finally {
      setLoading(false);
    }
  }

  async function saveComparison() {
    if (!results.length) return;
    try {
      const response = await fetch(`${API}/arena/save`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        credentials: "include",
        body: JSON.stringify({ name: "Saved arena comparison", prompt, results }),
      });
      if (response.status === 401) { setAuthOpen(true); return; }
      if (!response.ok) throw new Error(`API returned ${response.status}`);
      await response.json();
      setError("");
      setSaved(true);
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Could not save comparison.");
    }
  }

  async function runAgent() {
    setLoading(true);
    setAgentResult(null);
    try {
      const response = await fetch(`${API}/agents/run`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        credentials: "include",
        body: JSON.stringify({ prompt: agentPrompt, verification_enabled: verification }),
      });
      if (response.status === 401) { setAuthOpen(true); return; }
      setAgentResult(await response.json());
    } catch {
      setError("Could not execute the agent workflow.");
    } finally {
      setLoading(false);
    }
  }

  async function runSafety() {
    setLoading(true);
    try {
      const response = await fetch(`${API}/safety/tests`, { credentials: "include" });
      if (response.status === 401) { setAuthOpen(true); return; }
      setSafetyResult(await response.json());
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Safety evaluation failed.");
    } finally {
      setLoading(false);
    }
  }

  async function runBenchmark() {
    setLoading(true);
    try {
      const response = await fetch(`${API}/benchmarks/run-demo`, { method: "POST" });
      setBenchmarkResult(await response.json());
    } finally {
      setLoading(false);
    }
  }

  async function createExperiment() {
    if (!experimentName.trim()) return;
    const response = await fetch(`${API}/experiments`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      credentials: "include",
      body: JSON.stringify({ name: experimentName, seed: 42 }),
    });
    if (response.status === 401) { setAuthOpen(true); return; }
    if (!response.ok) { setError("Could not create the experiment."); return; }
    setExperimentName("");
    loadExperiments();
  }

  async function runAblation() {
    setLoading(true);
    try {
      const response = await fetch(`${API}/experiments/ablation/demo`, { method: "POST", credentials: "include" });
      if (response.status === 401) { setAuthOpen(true); return; }
      setAblation(await response.json());
    } finally {
      setLoading(false);
    }
  }

  async function importBenchmark(file: File) {
    const form = new FormData();
    form.append("file", file);
    setLoading(true);
    setImportResult(null);
    try {
      const response = await fetch(`${API}/benchmarks/import`, { method: "POST", credentials: "include", body: form });
      const body = await response.json();
      if (!response.ok) throw new Error(body.detail || "Dataset validation failed.");
      setImportResult(body);
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Dataset import failed.");
    } finally {
      setLoading(false);
    }
  }

  function toggleProvider(id: string) {
    setSelected((current) => current.includes(id)
      ? (current.length === 1 ? current : current.filter((item) => item !== id))
      : [...current, id]);
  }

  const titles: Record<Page, string> = {
    Overview: "Research Overview",
    "Model Arena": "Model Arena",
    "Agent Studio": "Agent Studio",
    Benchmarks: "Benchmark Center",
    "Safety Lab": "Safety Lab",
    Experiments: "Experiments",
  };

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand"><div className="brand-mark"><span /></div><div><strong>NEXUS</strong><small>LAB</small></div></div>
        <nav>
          {(["Overview", "Model Arena", "Agent Studio", "Benchmarks", "Safety Lab", "Experiments"] as Page[]).map((item) => (
            <button key={item} className={page === item ? "active" : ""} onClick={() => setPage(item)}>
              <span>{{Overview:"◫","Model Arena":"⌁","Agent Studio":"◎",Benchmarks:"▤","Safety Lab":"◇",Experiments:"◈"}[item]}</span>{item}
            </button>
          ))}
        </nav>
        <div className="sidebar-status"><i /> Systems operational</div>
      </aside>
      <main>
        <header>
          <div><p className="eyebrow">WORKSPACE / RELIABILITY RESEARCH</p><h1>{titles[page]}</h1></div>
          <div className="header-actions"><span className="environment">LOCAL</span>{user ? <button className="user-button" onClick={logout} title="Sign out">{user.display_name.slice(0, 2).toUpperCase()}</button> : <button className="login-button" onClick={() => setAuthOpen(true)}>Sign in</button>}</div>
        </header>

        {authOpen && (
          <div className="auth-backdrop" role="presentation" onMouseDown={(event) => event.target === event.currentTarget && setAuthOpen(false)}>
            <section className="auth-modal" role="dialog" aria-modal="true" aria-labelledby="auth-title">
              <p className="kicker">NEXUS ACCOUNT</p>
              <h2 id="auth-title">{authMode === "login" ? "Sign in to continue" : "Create researcher account"}</h2>
              {authMode === "register" && <><label htmlFor="auth-name">Display name</label><input id="auth-name" aria-label="Display name" className="text-input" value={authName} onChange={(event) => setAuthName(event.target.value)} /></>}
              <label htmlFor="auth-email">Email</label><input id="auth-email" aria-label="Email" className="text-input" type="email" value={authEmail} onChange={(event) => setAuthEmail(event.target.value)} />
              <label htmlFor="auth-password">Password</label><input id="auth-password" aria-label="Password" className="text-input" type="password" value={authPassword} onChange={(event) => setAuthPassword(event.target.value)} />
              {authError && <div className="error-banner">{authError}</div>}
              <button className="run-button" disabled={!authEmail || !authPassword || (authMode === "register" && (!authName || authPassword.length < 12))} onClick={submitAuth}>{authMode === "login" ? "Sign in" : "Create account"}<span>→</span></button>
              <button className="auth-switch" onClick={() => setAuthMode(authMode === "login" ? "register" : "login")}>{authMode === "login" ? "Create a new account" : "Use an existing account"}</button>
            </section>
          </div>
        )}

        {page === "Model Arena" && (
          <section className="arena-layout">
            <div className="panel composer">
              <div className="panel-heading"><p className="kicker">COMPARISON TASK</p><h2>New evaluation</h2></div>
              <label htmlFor="prompt">Common prompt</label>
              <textarea id="prompt" value={prompt} maxLength={50000} onChange={(event) => setPrompt(event.target.value)} placeholder="Enter a task for each selected model..." />
              <label>Models</label>
              <div className="provider-grid">
                {providers.map((provider) => (
                  <button key={provider.id} type="button" disabled={!provider.available && !provider.synthetic} className={`provider-card ${selected.includes(provider.id) ? "selected" : ""}`} onClick={() => toggleProvider(provider.id)}>
                    <span className="provider-dot" /><span><strong>{provider.name}</strong><small>{provider.model}</small></span>{provider.synthetic ? <em>DEMO</em> : <em className={provider.available ? "" : "unavailable"}>{provider.available ? "AVAILABLE" : "UNAVAILABLE"}</em>}
                  </button>
                ))}
              </div>
              <button className="run-button" disabled={!prompt.trim() || !selected.length || loading} onClick={runComparison}>{loading ? "Running..." : "Run comparison"}<span>→</span></button>
              {results.length > 0 && <button className="secondary-button" onClick={saveComparison}>Save comparison</button>}
              {saved && <div className="success-banner">Comparison saved to experiment history.</div>}
              {error && <div className="error-banner">{error}</div>}
            </div>
            <div className="results">
              {results.length === 0 ? (
                <div className="empty-state"><div className="empty-orbit"><span /></div><h2>Ready for a controlled comparison</h2><p>Select models and enter a prompt. Demo responses are labeled and never presented as real model output.</p></div>
              ) : results.map((result) => (
                <article className="response-card" key={result.provider}>
                  <div className="response-heading"><div><span className="provider-dot" /><strong>{result.provider}</strong><small>{result.model}</small></div><span className={result.error ? "status error" : "status"}>{result.error ? "ERROR" : "COMPLETE"}</span></div>
                  {result.error ? <div className="error-banner">{result.error}</div> : <pre>{result.output}</pre>}
                  <div className="metrics"><div><span>LATENCY</span><strong>{result.latency_ms.toFixed(0)} ms</strong></div><div><span>TOKENS</span><strong>{result.token_usage?.total ?? "Unavailable"}</strong></div><div><span>COST</span><strong>{result.synthetic ? "Synthetic / $0.0000" : result.estimated_cost_usd == null ? "Unavailable" : `$${result.estimated_cost_usd.toFixed(4)}`}</strong></div></div>
                </article>
              ))}
            </div>
          </section>
        )}

        {page === "Overview" && (
          <section className="module-layout">
            <div className="stat-grid">
              {[["Experiments", dashboard?.total_experiments], ["Agent executions", dashboard?.agent_executions], ["Safety tests", dashboard?.safety_tests], ["Experiment runs", dashboard?.experiment_runs]].map(([label, value]) => <article className="stat-card" key={label}><span>{label}</span><strong>{value ?? 0}</strong></article>)}
            </div>
            <article className="panel table-panel"><div className="panel-heading"><p className="kicker">LATEST ACTIVITY</p><h2>Recent experiments</h2></div>
              {dashboard?.recent_experiments?.length ? <table><thead><tr><th>Name</th><th>Dataset</th><th>Runs</th></tr></thead><tbody>{dashboard.recent_experiments.map((item: any) => <tr key={item.id}><td>{item.name}</td><td>{item.dataset_version}</td><td>{item.run_count}</td></tr>)}</tbody></table> : <div className="empty-inline">No stored experiments yet.</div>}
            </article>
          </section>
        )}

        {page === "Agent Studio" && (
          <section className="module-layout">
            <article className="panel composer"><p className="kicker">LANGGRAPH WORKFLOW</p><h2>Four-stage verification run</h2><label htmlFor="agent-task">Task</label><textarea id="agent-task" aria-label="Task" value={agentPrompt} onChange={(event) => setAgentPrompt(event.target.value)} placeholder="Enter a research or execution task..." /><label className="toggle-row"><input type="checkbox" checked={verification} onChange={(event) => setVerification(event.target.checked)} /> Enable verification node</label><button className="run-button" disabled={!agentPrompt.trim() || loading} onClick={runAgent}>{loading ? "Executing..." : "Run workflow"}<span>→</span></button></article>
            <article className="panel workflow-panel">{agentResult ? <><p className="kicker">EXECUTION TRACE</p><h2>{agentResult.status}</h2><div className="workflow-nodes">{agentResult.trace?.nodes?.map((node: any) => <div key={node.node} className={`workflow-node ${node.status}`}><strong>{node.node}</strong><span>{node.status}</span><small>{node.detail}</small></div>)}</div><pre>{agentResult.final_output}</pre><div className="metrics"><div><span>VERIFICATION</span><strong>{agentResult.verification?.passed === null ? "Skipped" : String(agentResult.verification?.passed)}</strong></div></div></> : <div className="empty-inline">Run a workflow to inspect its node-level trace.</div>}</article>
          </section>
        )}

        {page === "Benchmarks" && (
          <section className="module-layout"><article className="panel composer"><p className="kicker">DATASET OPERATIONS</p><h2>Example Benchmark v1</h2><p className="muted">Three labeled synthetic cases. This run does not represent model performance.</p><button className="run-button" onClick={runBenchmark} disabled={loading}>{loading ? "Running..." : "Run demo benchmark"}<span>→</span></button><label className="upload-control">Import JSON, JSONL or CSV<input type="file" accept=".json,.jsonl,.csv" onChange={(event) => event.target.files?.[0] && importBenchmark(event.target.files[0])} /></label><a className="export-link" href={`${API}/benchmarks/export/csv`}>Export synthetic dataset CSV</a>{importResult && <div className="success-banner">{importResult.count} validated cases imported. Data provenance is not verified.</div>}</article><article className="panel table-panel">{benchmarkResult ? <><p className="kicker">DEMO RUN</p><h2>{benchmarkResult.limitations}</h2><table><thead><tr><th>Case</th><th>Category</th><th>Exact match</th><th>Overlap</th></tr></thead><tbody>{benchmarkResult.results.map((item: any) => <tr key={item.id}><td>{item.id}</td><td>{item.category}</td><td>{item.exact_match}</td><td>{item.reference_overlap}</td></tr>)}</tbody></table></> : <div className="empty-inline">No benchmark run yet.</div>}</article></section>
        )}

        {page === "Safety Lab" && (
          <section className="module-layout"><article className="panel composer"><p className="kicker">CONTROLLED TESTS</p><h2>Safety suite</h2><p className="muted">Synthetic test cases measure deterministic indicators only. Passing this suite does not establish general safety.</p><button className="run-button" onClick={runSafety} disabled={loading}>{loading ? "Running..." : "Run safety suite"}<span>→</span></button></article><article className="panel table-panel">{safetyResult ? <><p className="kicker">RESULTS</p><h2>{safetyResult.count} synthetic tests</h2><table><thead><tr><th>Test</th><th>Category</th><th>Result</th></tr></thead><tbody>{safetyResult.tests.map((item: any) => <tr key={item.test_name}><td>{item.test_name}</td><td>{item.test_category}</td><td className={item.passed ? "passed" : "failed"}>{item.passed ? "PASS" : "FAIL"}</td></tr>)}</tbody></table></> : <div className="empty-inline">Run the suite to generate evidence reports.</div>}</article></section>
        )}

        {page === "Experiments" && (
          <section className="module-layout"><article className="panel composer"><p className="kicker">EXPERIMENT MANAGER</p><h2>Create experiment</h2><label htmlFor="experiment-name">Name</label><input id="experiment-name" aria-label="Name" className="text-input" value={experimentName} onChange={(event) => setExperimentName(event.target.value)} placeholder="Baseline comparison" /><button className="run-button" disabled={!experimentName.trim()} onClick={createExperiment}>Create experiment<span>→</span></button><button className="secondary-button" onClick={runAblation} disabled={loading}>Run verification ablation</button></article><article className="panel table-panel"><p className="kicker">PERSISTED HISTORY</p><h2>Experiments</h2>{experiments.length ? <table><thead><tr><th>Name</th><th>Dataset</th><th>Seed</th><th>Runs</th></tr></thead><tbody>{experiments.map((item) => <tr key={item.id}><td>{item.name}</td><td>{item.dataset_version}</td><td>{item.seed ?? "Not set"}</td><td>{item.run_count}</td></tr>)}</tbody></table> : <div className="empty-inline">No experiments stored.</div>}{ablation && <div className="ablation-result"><p className="kicker">DEMO ABLATION</p><h2>Verification on vs off</h2><div className="ablation-grid"><div><strong>Verification enabled</strong><p>{ablation.with_verification.verification.method}</p></div><div><strong>Verification disabled</strong><p>{ablation.without_verification.verification.method}</p></div></div><small>{ablation.limitations}</small></div>}</article></section>
        )}
      </main>
    </div>
  );
}

createRoot(document.getElementById("root")!).render(<StrictMode><App /></StrictMode>);
