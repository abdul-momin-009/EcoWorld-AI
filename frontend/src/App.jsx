import { useCallback, useEffect, useMemo, useState } from "react";
import {
  Activity,
  AlertTriangle,
  ArrowRight,
  BrainCircuit,
  CheckCircle2,
  Clock3,
  CloudRain,
  Database,
  Droplets,
  FlaskConical,
  Gauge,
  Globe2,
  Leaf,
  LoaderCircle,
  Mountain,
  Play,
  RefreshCw,
  ShieldCheck,
  Sprout,
  Thermometer,
  TrendingUp,
  Waves,
  Wind,
  Zap
} from "lucide-react";
import "./App.css";

const API_URL = "http://127.0.0.1:5000";

const BIOME_ICONS = {
  Mountain,
  Forest: Leaf,
  Desert: Wind,
  Ocean: Waves,
  Grassland: Sprout,
  Wetland: Droplets
};

function FlameIcon(props) {
  return <Zap {...props} />;
}

const EVENTS = [
  {
    id: "forest_fire",
    name: "Forest fire",
    biome: "Forest",
    description: "Reduces vegetation and wildlife health and increases pollution.",
    icon: FlameIcon,
    severity: "High"
  },
  {
    id: "desert_drought",
    name: "Desert drought",
    biome: "Desert",
    description: "Reduces water availability, soil moisture and vegetation.",
    icon: Wind,
    severity: "High"
  },
  {
    id: "ocean_pollution",
    name: "Ocean pollution",
    biome: "Ocean",
    description: "Damages water quality and marine wildlife.",
    icon: Waves,
    severity: "High"
  },
  {
    id: "grassland_overgrazing",
    name: "Grassland overgrazing",
    biome: "Grassland",
    description: "Reduces grass coverage, vegetation and soil moisture.",
    icon: Sprout,
    severity: "Moderate"
  },
  {
    id: "wetland_drying",
    name: "Wetland drying",
    biome: "Wetland",
    description: "Reduces water levels, water availability and habitat health.",
    icon: Droplets,
    severity: "High"
  },
  {
    id: "mountain_snowmelt",
    name: "Mountain snowmelt",
    biome: "Mountain",
    description: "Rapidly reduces mountain snowpack and snowfall, affecting future water supplies.",
    icon: Mountain,
    severity: "High"
  }
];

function calculateHealth(biome) {
  const values = [
    biome.vegetation_health,
    biome.wildlife_health,
    biome.water_availability
  ].filter(value => typeof value === "number");

  if (!values.length) return 0;

  return values.reduce((sum, value) => sum + value, 0) / values.length;
}

function getConditionClass(condition) {
  const value = String(condition || "Unknown").toLowerCase();

  if (value === "critical") return "critical";
  if (value === "warning") return "warning";
  if (value === "normal") return "normal";

  return "unknown";
}

function formatEventName(eventName) {
  return String(eventName || "")
    .split("_")
    .map(word => word.charAt(0).toUpperCase() + word.slice(1))
    .join(" ");
}

function App() {
  const [activePage, setActivePage] = useState("Overview");
  const [worldData, setWorldData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [isAnalysing, setIsAnalysing] = useState(false);
  const [isAdvancing, setIsAdvancing] = useState(false);
  const [activeEvent, setActiveEvent] = useState("");
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [analysis, setAnalysis] = useState(null);
  const [mlForecast, setMlForecast] = useState(null);
  const [isForecasting, setIsForecasting] = useState(false);
  const [lastUpdated, setLastUpdated] = useState(null);

  const pages = [
    { name: "Overview", icon: Globe2 },
    { name: "Scenario Lab", icon: FlaskConical },
    { name: "AI Insights", icon: BrainCircuit },
    { name: "ML Forecast", icon: TrendingUp },
    { name: "Data & Methods", icon: Database }
  ];

  const loadWorld = useCallback(async (showLoading = false) => {
    if (showLoading) setLoading(true);

    try {
      const response = await fetch(`${API_URL}/api/world`);

      if (!response.ok) {
        throw new Error("The simulation data could not be loaded.");
      }

      const data = await response.json();
      setWorldData(data);
      setLastUpdated(new Date());
      setError("");
    } catch (err) {
      setError(
        err.message ||
        "Unable to connect to Flask. Check that the backend is running."
      );
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadWorld(true);
  }, [loadWorld]);

  const biomes = useMemo(() => {
    if (!worldData?.biomes) return [];

    return Object.entries(worldData.biomes).map(([name, data]) => ({
      name,
      ...data,
      health: calculateHealth(data)
    }));
  }, [worldData]);

  const averageHealth = biomes.length
    ? biomes.reduce((sum, biome) => sum + biome.health, 0) / biomes.length
    : 0;

  const warningCount = biomes.filter(
    biome => ["warning", "critical"].includes(
      String(biome.condition).toLowerCase()
    )
  ).length;

  async function handleEvent(eventId) {
    setActiveEvent(eventId);
    setError("");
    setNotice("");

    try {
      const response = await fetch(`${API_URL}/api/event`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ event: eventId })
      });

      const result = await response.json();

      if (!response.ok || !result.success) {
        throw new Error(result.error || "The event could not be triggered.");
      }

      setWorldData(result.world);
      setLastUpdated(new Date());
      setNotice(`${formatEventName(eventId)} was added to the simulation.`);
      setActivePage("Scenario Lab");
    } catch (err) {
      setError(err.message || "Unable to trigger the environmental event.");
    } finally {
      setActiveEvent("");
    }
  }

  async function handleAdvance() {
    setIsAdvancing(true);
    setError("");
    setNotice("");

    try {
      const response = await fetch(`${API_URL}/api/advance`, {
        method: "POST"
      });

      const result = await response.json();

      if (!response.ok || !result.success) {
        throw new Error(result.error || "The simulation could not advance.");
      }

      setWorldData(result.world);
      setLastUpdated(new Date());
      setNotice("The simulation advanced by one month.");
    } catch (err) {
      setError(err.message || "Unable to advance the simulation.");
    } finally {
      setIsAdvancing(false);
    }
  }

  async function handleMLForecast() {
    setIsForecasting(true);
    setError("");
    setNotice("");

    try {
      const response = await fetch(`${API_URL}/api/ml/predict`, { method: "POST" });
      const result = await response.json();

      if (!response.ok || !result.success) {
        throw new Error(result.error || "The ML forecast could not be generated.");
      }

      setMlForecast({ ...result, completedAt: new Date() });
      setNotice("The machine-learning model generated its next-month forecast.");
    } catch (err) {
      setError(err.message || "Unable to generate the ML forecast.");
    } finally {
      setIsForecasting(false);
    }
  }

  async function handleAIAnalysis() {
    setIsAnalysing(true);
    setError("");
    setNotice("");

    try {
      const response = await fetch(`${API_URL}/api/analyse`, {
        method: "POST"
      });

      const result = await response.json();

      if (!response.ok || !result.success) {
        throw new Error(result.error || "AI analysis failed.");
      }

      setWorldData(result.world);
      setAnalysis({
        summary: result.summary || "Analysis completed.",
        recommendations: result.recommendations || [],
        appliedDecisions: result.applied_decisions || [],
        completedAt: new Date()
      });
      setLastUpdated(new Date());
      setActivePage("AI Insights");
      setNotice("Gemini completed its environmental analysis.");
    } catch (err) {
      setError(err.message || "Something went wrong during AI analysis.");
    } finally {
      setIsAnalysing(false);
    }
  }

  const eventHistory = [...(worldData?.event_history || [])].reverse();
  const seasonInfo = worldData?.season_info;

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-mark">
            <Globe2 size={23} />
          </div>
          <div>
            <div className="brand-name">EcoWorld <span>AI</span></div>
            <div className="brand-caption">ENVIRONMENTAL OPERATIONS</div>
          </div>
        </div>

        <div className="nav-caption">WORKSPACE</div>
        <nav className="navigation">
          {pages.map(page => {
            const Icon = page.icon;

            return (
              <button
                key={page.name}
                type="button"
                className={`nav-item ${activePage === page.name ? "active" : ""}`}
                onClick={() => setActivePage(page.name)}
              >
                <Icon size={18} />
                <span>{page.name}</span>
                {activePage === page.name && <span className="nav-indicator" />}
              </button>
            );
          })}
        </nav>

        <div className="sidebar-bottom">
          <div className="sidebar-note">
            <div className="sidebar-note-icon"><ShieldCheck size={17} /></div>
            <div>
              <strong>Simulation environment</strong>
              <span>Educational prototype</span>
            </div>
          </div>

          <div className="connection-status">
            <span className={`connection-dot ${worldData ? "online" : ""}`} />
            <div>
              <strong>{worldData ? "Backend connected" : "Connecting..."}</strong>
              <span>Python simulation engine</span>
            </div>
          </div>
        </div>
      </aside>

      <main className="main-area">
        <header className="topbar">
          <div className="breadcrumb">
            EcoWorld AI <span>/</span> {activePage}
          </div>
          <div className="topbar-right">
            <div className="period-pill">
              <Clock3 size={15} />
              {worldData?.season_info
                ? `${worldData.season_info.month_name} · ${worldData.season_info.season}`
                : `Simulation month ${worldData?.month ?? "--"}`}
            </div>
            <div className="profile-chip">
              <div className="profile-avatar">EW</div>
              <div>
                <strong>Environmental team</strong>
                <span>Project workspace</span>
              </div>
            </div>
          </div>
        </header>

        <div className="page-content">
          <section className="welcome-row">
            <div>
              <div className="eyebrow">FUTUREVISION TECH · ENVIRONMENTAL AI</div>
              <h1>
                {activePage === "Overview"
                  ? "Environmental Operations Centre"
                  : activePage}
              </h1>
              <p className="page-description">
                {activePage === "Overview" &&
                  "Monitor ecosystem health, investigate environmental events and understand how ecosystems respond."}
                {activePage === "Scenario Lab" &&
                  "Introduce environmental scenarios and observe how connected ecosystems respond."}
                {activePage === "AI Insights" &&
                  "Review Gemini's environmental analysis and the interventions applied by the Python decision engine."}
                {activePage === "ML Forecast" &&
                  "Use the trained Random Forest model to estimate next-month conditions for all six biomes."}
                {activePage === "Data & Methods" &&
                  "Explore the simulated environmental indicators and understand how EcoWorld AI processes them."}
              </p>
            </div>

            <button
              className="secondary-button"
              type="button"
              onClick={() => loadWorld(true)}
              disabled={loading}
            >
              <RefreshCw size={15} className={loading ? "spin" : ""} />
              Refresh data
            </button>
          </section>

          {error && (
            <div className="feedback error-feedback">
              <AlertTriangle size={17} />
              <span>{error}</span>
            </div>
          )}

          {notice && (
            <div className="feedback success-feedback">
              <CheckCircle2 size={17} />
              <span>{notice}</span>
            </div>
          )}

          {loading && !worldData ? (
            <div className="loading-panel">
              <LoaderCircle className="spin" size={27} />
              <strong>Connecting to EcoWorld...</strong>
              <span>Retrieving the latest simulation data</span>
            </div>
          ) : (
            <>
              {activePage === "Overview" && (
                <>
                  <section className="metric-grid">
                    <MetricCard
                      icon={Globe2}
                      label="ECOSYSTEMS MONITORED"
                      value={String(biomes.length).padStart(2, "0")}
                      detail="Connected simulated biomes"
                    />
                    <MetricCard
                      icon={Gauge}
                      label="AVERAGE BIOME HEALTH"
                      value={`${averageHealth.toFixed(1)}%`}
                      detail="Mean of three core indicators"
                    />
                    <MetricCard
                      icon={AlertTriangle}
                      label="BIOMES NEEDING ATTENTION"
                      value={String(warningCount).padStart(2, "0")}
                      detail="Based on backend condition"
                    />
                    <MetricCard
                      icon={BrainCircuit}
                      label="AI ANALYST"
                      value={isAnalysing ? "Working" : "Ready"}
                      detail="Gemini analysis service"
                      compact
                    />
                  </section>

                  <section className="section-block">
                    <div className="section-title-row">
                      <div>
                        <div className="eyebrow">LIVE MONITORING</div>
                        <h2>Ecosystem conditions</h2>
                        <p>Current indicators from the Python simulation.</p>
                      </div>
                      <span className="live-label"><span /> LIVE DATA</span>
                    </div>

                    <div className="biome-grid">
                      {biomes.map(biome => (
                        <BiomeCard key={biome.name} biome={biome} />
                      ))}
                    </div>
                  </section>

                  <section className="overview-bottom">
                    <div className="content-panel">
                      <div className="section-title-row compact-title">
                        <div>
                          <h2>Recent environmental events</h2>
                          <p>Events recorded by the simulation.</p>
                        </div>
                        <button
                          className="inline-link"
                          onClick={() => setActivePage("Scenario Lab")}
                          type="button"
                        >
                          Open Scenario Lab <ArrowRight size={14} />
                        </button>
                      </div>

                      {eventHistory.length ? (
                        <div className="event-list">
                          {eventHistory.slice(0, 4).map((event, index) => (
                            <EventHistoryItem
                              key={`${event.month}-${event.event}-${index}`}
                              event={event}
                            />
                          ))}
                        </div>
                      ) : (
                        <EmptyState
                          icon={CloudRain}
                          title="No environmental events yet"
                          description="Run a scenario to see how an environmental event affects the world."
                        />
                      )}
                    </div>

                    <div className="content-panel river-panel">
                      <div className="eyebrow">CONNECTED ECOSYSTEM</div>
                      <h2>Mountain river system</h2>
                      <p>
                        Snowpack in the Mountain biome influences river water,
                        which supports water availability in connected ecosystems.
                      </p>
                      <div className="river-value">
                        <Droplets size={21} />
                        <strong>{Number(worldData?.river_water ?? 0).toFixed(1)}</strong>
                        <span>/ 100 river water index</span>
                      </div>
                      <div className="progress-track">
                        <div
                          className="progress-fill"
                          style={{
                            width: `${Math.max(0, Math.min(100, worldData?.river_water ?? 0))}%`
                          }}
                        />
                      </div>
                    </div>
                  </section>
                </>
              )}

              {activePage === "Scenario Lab" && (
                <section className="section-block">
                  <div className="section-title-row">
                    <div>
                      <div className="eyebrow">CONTROLLED SIMULATION</div>
                      <h2>Environmental scenario controls</h2>
                      <p>
                        Select an event to introduce a simulated environmental
                        pressure into the ecosystem.
                      </p>
                    </div>
                    <div className="month-badge">MONTH {worldData?.month ?? 1}</div>
                  </div>

                  <div className="scenario-intro">
                    <div className="scenario-intro-icon"><FlaskConical size={24} /></div>
                    <div>
                      <h3>Experiment with environmental events</h3>
                      <p>
                        These scenarios change the selected biome's indicators.
                        The simulation then recalculates environmental conditions.
                        They are controlled examples, not real-world forecasts.
                      </p>
                    </div>
                  </div>

                  <div className="scenario-grid">
                    {EVENTS.map(event => {
                      const Icon = event.icon;
                      const isActive = activeEvent === event.id;

                      return (
                        <article className="scenario-card" key={event.id}>
                          <div className="scenario-card-top">
                            <div className="scenario-icon"><Icon size={21} /></div>
                            <span className={`severity ${event.severity.toLowerCase()}`}>
                              {event.severity} impact
                            </span>
                          </div>
                          <div className="scenario-biome">{event.biome.toUpperCase()} BIOME</div>
                          <h3>{event.name}</h3>
                          <p>{event.description}</p>
                          <button
                            className="scenario-button"
                            type="button"
                            disabled={Boolean(activeEvent)}
                            onClick={() => handleEvent(event.id)}
                          >
                            {isActive ? (
                              <><LoaderCircle size={15} className="spin" /> Applying...</>
                            ) : (
                              <><Play size={15} /> Run scenario</>
                            )}
                          </button>
                        </article>
                      );
                    })}
                  </div>

                  <div className="content-panel seasonal-panel">
                    <div className="section-title-row">
                      <div>
                        <div className="eyebrow">SIMULATION CALENDAR</div>
                        <h2>
                          {seasonInfo?.month_name || `Month ${worldData?.month ?? 1}`}
                        </h2>
                        <p>
                          {seasonInfo?.description ||
                            "Seasonal information will appear when the simulation data loads."}
                        </p>
                      </div>
                      <div className="month-badge">
                        {seasonInfo?.season || "SEASON"}
                      </div>
                    </div>

                    <div className="scenario-intro">
                      <div className="scenario-intro-icon">
                        <Clock3 size={22} />
                      </div>
                      <div>
                        <h3>What changes during this season?</h3>
                        <p>
                          Seasonal temperature changes are calculated by the
                          simulation. The biome outlooks below describe expected
                          seasonal patterns. They are informational and do not
                          independently change environmental indicators.
                        </p>
                      </div>
                    </div>

                    <div className="section-title-row compact-title">
                      <div>
                        <h2>Seasonal biome outlook</h2>
                        <p>Expected seasonal conditions across the six ecosystems.</p>
                      </div>
                    </div>

                    <div className="method-grid">
                      {Object.entries(seasonInfo?.biome_outlook || {}).map(
                        ([biomeName, outlook]) => (
                          <article className="method-card" key={biomeName}>
                            <h3>{biomeName}</h3>
                            <p>{outlook}</p>
                          </article>
                        )
                      )}
                    </div>

                    {seasonInfo?.simulation_note && (
                      <div className="method-note">
                        <AlertTriangle size={17} />
                        <p>{seasonInfo.simulation_note}</p>
                      </div>
                    )}
                  </div>

                  <div className="advance-panel">
                    <div>
                      <div className="eyebrow">SIMULATION TIMELINE</div>
                      <h3>Advance the ecosystem by one month</h3>
                      <p>
                        Current period: {seasonInfo?.month_name || `Month ${worldData?.month ?? 1}`}
                        {seasonInfo?.season ? ` · ${seasonInfo.season}` : ""}.
                        Advancing applies seasonal temperature changes, biome
                        connections and natural recovery rules.
                      </p>
                    </div>
                    <button
                      className="primary-button"
                      type="button"
                      onClick={handleAdvance}
                      disabled={isAdvancing || Boolean(activeEvent)}
                    >
                      {isAdvancing
                        ? <LoaderCircle size={16} className="spin" />
                        : <Clock3 size={16} />}
                      {isAdvancing ? "Advancing..." : "Advance one month"}
                    </button>
                  </div>

                  <div className="content-panel history-panel">
                    <div className="section-title-row compact-title">
                      <div>
                        <h2>Event history</h2>
                        <p>Recorded scenario activity.</p>
                      </div>
                      <span className="history-count">{eventHistory.length} events</span>
                    </div>
                    {eventHistory.length ? (
                      <div className="event-list">
                        {eventHistory.map((event, index) => (
                          <EventHistoryItem
                            key={`${event.month}-${event.event}-${index}`}
                            event={event}
                          />
                        ))}
                      </div>
                    ) : (
                      <EmptyState
                        icon={Activity}
                        title="The event log is empty"
                        description="Environmental scenarios will appear here after they are run."
                      />
                    )}
                  </div>
                </section>
              )}

              {activePage === "AI Insights" && (
                <section className="section-block">
                  <div className="section-title-row">
                    <div>
                      <div className="eyebrow">GENERATIVE AI ANALYSIS</div>
                      <h2>AI Environmental Analyst</h2>
                      <p>
                        Gemini analyses the current simulation and proposes
                        interventions for the Python decision engine to validate.
                      </p>
                    </div>
                    <button
                      className="primary-button"
                      type="button"
                      onClick={handleAIAnalysis}
                      disabled={isAnalysing}
                    >
                      {isAnalysing
                        ? <LoaderCircle size={16} className="spin" />
                        : <BrainCircuit size={16} />}
                      {isAnalysing ? "Analysing..." : "Run AI analysis"}
                    </button>
                  </div>

                  <div className="ai-explainer">
                    <div className="ai-explainer-icon"><BrainCircuit size={25} /></div>
                    <div>
                      <h3>How the AI decision process works</h3>
                      <p>
                        The current implementation sends the simulated world
                        state to Gemini. Gemini returns a summary and proposed
                        decisions. The Python decision layer checks and applies
                        permitted actions.
                      </p>
                    </div>
                  </div>

                  {analysis ? (
                    <>
                      <div className="content-panel analysis-panel">
                        <div className="section-title-row compact-title">
                          <div>
                            <div className="eyebrow">LATEST RESULT</div>
                            <h2>Environmental analysis</h2>
                          </div>
                          <span className="analysis-time">
                            {analysis.completedAt.toLocaleTimeString()}
                          </span>
                        </div>
                        <p className="analysis-summary">{analysis.summary}</p>
                      </div>

                      <div className="insight-grid">
                        <div className="content-panel">
                          <div className="section-title-row compact-title">
                            <div>
                              <h2>AI recommendations</h2>
                              <p>Actions proposed by Gemini.</p>
                            </div>
                            <span className="history-count">
                              {analysis.recommendations.length}
                            </span>
                          </div>
                          {analysis.recommendations.length ? (
                            <div className="decision-list">
                              {analysis.recommendations.map((item, index) => (
                                <DecisionItem key={index} item={item} />
                              ))}
                            </div>
                          ) : (
                            <EmptyState
                              icon={CheckCircle2}
                              title="No recommendations returned"
                              description="Gemini did not propose any actions in this analysis."
                            />
                          )}
                        </div>

                        <div className="content-panel">
                          <div className="section-title-row compact-title">
                            <div>
                              <h2>Applied interventions</h2>
                              <p>Actions accepted by Python validation.</p>
                            </div>
                            <span className="history-count">
                              {analysis.appliedDecisions.length}
                            </span>
                          </div>
                          {analysis.appliedDecisions.length ? (
                            <div className="decision-list">
                              {analysis.appliedDecisions.map((item, index) => (
                                <DecisionItem key={index} item={item} applied />
                              ))}
                            </div>
                          ) : (
                            <EmptyState
                              icon={ShieldCheck}
                              title="No interventions applied"
                              description="No proposed actions passed validation or no action was needed."
                            />
                          )}
                        </div>
                      </div>
                    </>
                  ) : (
                    <div className="empty-analysis">
                      <div className="empty-analysis-icon"><BrainCircuit size={30} /></div>
                      <h3>No AI analysis has been run in this session</h3>
                      <p>
                        Run an analysis to ask Gemini to assess the current
                        environmental conditions and recommend possible actions.
                      </p>
                      <button
                        className="primary-button"
                        onClick={handleAIAnalysis}
                        disabled={isAnalysing}
                        type="button"
                      >
                        <BrainCircuit size={16} /> Run first analysis
                      </button>
                    </div>
                  )}
                </section>
              )}

              {activePage === "ML Forecast" && (
                <section className="section-block">
                  <div className="section-title-row">
                    <div>
                      <div className="eyebrow">SUPERVISED MACHINE LEARNING</div>
                      <h2>Next-month condition forecast</h2>
                      <p>Random Forest classification trained on independent simulated scenarios.</p>
                    </div>
                    <button
                      className="primary-button"
                      type="button"
                      onClick={handleMLForecast}
                      disabled={isForecasting || !worldData}
                    >
                      {isForecasting ? <LoaderCircle size={16} className="spin" /> : <TrendingUp size={16} />}
                      {isForecasting ? "Generating forecast..." : "Generate forecast"}
                    </button>
                  </div>

                  <div className="ai-explainer">
                    <div className="ai-explainer-icon"><TrendingUp size={25} /></div>
                    <div>
                      <h3>How the predictive model works</h3>
                      <p>EcoWorld uses a Random Forest classifier trained on 28,800 synthetic observations from 400 separate simulation scenarios. It learns patterns between current biome indicators and the next month's simulated condition. Entire scenarios were held out during testing to reduce data leakage.</p>
                    </div>
                  </div>

                  {mlForecast ? (
                    <>
                      <div className="forecast-metrics-grid">
                        <MetricCard icon={Gauge} label="Test accuracy" value={`${(mlForecast.model_accuracy * 100).toFixed(1)}%`} detail="Held-out scenarios" compact />
                        <MetricCard icon={ShieldCheck} label="Macro F1 score" value={`${(mlForecast.model_macro_f1 * 100).toFixed(1)}%`} detail="Balances all condition classes" compact />
                        <MetricCard icon={AlertTriangle} label="Critical recall" value={`${(mlForecast.critical_recall * 100).toFixed(1)}%`} detail="Critical cases correctly identified" compact />
                        <MetricCard icon={Clock3} label="Forecast period" value={mlForecast.prediction_season} detail={`Month ${mlForecast.prediction_month}`} compact />
                      </div>

                      <div className="content-panel data-table-panel">
                        <div className="section-title-row compact-title">
                          <div>
                            <h2>Biome predictions</h2>
                            <p>Estimated condition for the next simulation month.</p>
                          </div>
                          <span className="history-count">{mlForecast.predictions.length} predictions</span>
                        </div>
                        <div className="table-scroll">
                          <table className="data-table">
                            <thead><tr><th>Biome</th><th>Predicted condition</th><th>Confidence</th><th>Class probabilities</th></tr></thead>
                            <tbody>
                              {mlForecast.predictions.map(item => (
                                <tr key={item.biome}>
                                  <td className="table-biome">{item.biome}</td>
                                  <td><ConditionBadge condition={item.predicted_condition} /></td>
                                  <td>{(item.confidence * 100).toFixed(1)}%</td>
                                  <td className="probability-cell">{Object.entries(item.probabilities).map(([label, value]) => `${label}: ${(value * 100).toFixed(1)}%`).join(" · ")}</td>
                                </tr>
                              ))}
                            </tbody>
                          </table>
                        </div>
                      </div>
                      <div className="method-note">
                        <AlertTriangle size={17} />
                        <p>{mlForecast.disclaimer} Confidence is the model's estimated class probability, not a guarantee that the prediction will occur.</p>
                      </div>
                    </>
                  ) : (
                    <div className="empty-analysis">
                      <div className="empty-analysis-icon"><TrendingUp size={30} /></div>
                      <h3>No forecast generated yet</h3>
                      <p>Generate a forecast to see the model's predictions for all six biomes.</p>
                      <button className="primary-button" type="button" onClick={handleMLForecast} disabled={isForecasting}>Generate first forecast</button>
                    </div>
                  )}
                </section>
              )}

              {activePage === "Data & Methods" && (
                <section className="section-block">
                  <div className="section-title-row">
                    <div>
                      <div className="eyebrow">SIMULATION DATA</div>
                      <h2>Environmental data and indicators</h2>
                      <p>
                        Current values supplied by the EcoWorld Python simulation.
                      </p>
                    </div>
                    <div className="month-badge">MONTH {worldData?.month ?? 1}</div>
                  </div>

                  <div className="method-grid">
                    <MethodCard
                      icon={Database}
                      title="Data source"
                      description="Simulated environmental measurements stored in the Python biome definitions and modified by simulation rules."
                    />
                    <MethodCard
                      icon={BrainCircuit}
                      title="Generative AI"
                      description="Gemini analyses the current world state and generates a natural-language summary and intervention suggestions."
                    />
                    <MethodCard
                      icon={ShieldCheck}
                      title="Decision validation"
                      description="A Python decision layer checks proposed actions against the permitted intervention rules."
                    />
                    <MethodCard
                      icon={TrendingUp}
                      title="Predictive machine learning"
                      description="A supervised Random Forest classifier estimates next-month biome conditions using current indicators and a held-out scenario test set."
                    />
                  </div>

                  <div className="content-panel data-table-panel">
                    <div className="section-title-row compact-title">
                      <div>
                        <h2>Biome indicator values</h2>
                        <p>Values are from the current simulation state.</p>
                      </div>
                      <span className="history-count">{biomes.length} biomes</span>
                    </div>

                    <div className="table-scroll">
                      <table className="data-table">
                        <thead>
                          <tr>
                            <th>Biome</th>
                            <th>Temperature</th>
                            <th>Water</th>
                            <th>Vegetation</th>
                            <th>Wildlife</th>
                            <th>Pollution</th>
                            <th>Condition</th>
                          </tr>
                        </thead>
                        <tbody>
                          {biomes.map(biome => (
                            <tr key={biome.name}>
                              <td className="table-biome">{biome.name}</td>
                              <td>{biome.temperature ?? "--"}°C</td>
                              <td>{biome.water_availability ?? "--"}</td>
                              <td>{biome.vegetation_health ?? "--"}</td>
                              <td>{biome.wildlife_health ?? "--"}</td>
                              <td>{biome.pollution ?? "--"}</td>
                              <td>
                                <ConditionBadge condition={biome.condition} />
                              </td>
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>
                  </div>

                  <div className="method-note">
                    <AlertTriangle size={17} />
                    <p>
                      These are simulated values, not measurements from real
                      environmental sensors. The health percentage shown in
                      the overview is a simple average of vegetation health,
                      wildlife health and water availability. It is an
                      illustrative indicator, not a scientifically validated
                      ecosystem-health score.
                    </p>
                  </div>
                </section>
              )}
            </>
          )}

          <footer className="app-footer">
            <span>EcoWorld AI · FutureVision Tech prototype</span>
            <span>
              {lastUpdated
                ? `Last updated ${lastUpdated.toLocaleTimeString()}`
                : "Waiting for simulation data"}
            </span>
          </footer>
        </div>
      </main>
    </div>
  );
}

function MetricCard({ icon: Icon, label, value, detail, compact = false }) {
  return (
    <article className="metric-card">
      <div className="metric-top">
        <span>{label}</span>
        <Icon size={18} />
      </div>
      <div className={`metric-value ${compact ? "compact-value" : ""}`}>
        {value}
      </div>
      <p>{detail}</p>
    </article>
  );
}

function BiomeCard({ biome }) {
  const Icon = BIOME_ICONS[biome.name] || Globe2;
  const health = Math.max(0, Math.min(100, biome.health));

  return (
    <article className="biome-card">
      <div className="biome-card-header">
        <div className="biome-symbol"><Icon size={19} /></div>
        <ConditionBadge condition={biome.condition} />
      </div>
      <h3>{biome.name}</h3>
      <div className="health-row">
        <span>Indicator average</span>
        <strong>{health.toFixed(1)}%</strong>
      </div>
      <div className="progress-track">
        <div
          className={`progress-fill ${getConditionClass(biome.condition)}`}
          style={{ width: `${health}%` }}
        />
      </div>
      <div className="biome-card-footer">
        <span><Thermometer size={13} /> {biome.temperature ?? "--"}°C</span>
        <span><Droplets size={13} /> {biome.water_availability ?? "--"} water</span>
      </div>
    </article>
  );
}

function ConditionBadge({ condition }) {
  return (
    <span className={`condition-badge ${getConditionClass(condition)}`}>
      {condition || "Unknown"}
    </span>
  );
}

function EventHistoryItem({ event }) {
  return (
    <div className="event-history-item">
      <div className="history-icon"><Activity size={16} /></div>
      <div className="history-description">
        <strong>{formatEventName(event.event)}</strong>
        <span>Environmental event recorded</span>
      </div>
      <span className="history-month">Month {event.month}</span>
    </div>
  );
}

function DecisionItem({ item, applied = false }) {
  const action = typeof item === "string"
    ? item
    : item.action || item.intervention || item.type || "Environmental action";

  const biome = typeof item === "object"
    ? item.biome || item.target_biome || ""
    : "";

  const explanation = typeof item === "object"
    ? item.reason || item.explanation || item.description || ""
    : "";

  return (
    <div className="decision-item">
      <div className={`decision-icon ${applied ? "applied" : ""}`}>
        {applied ? <CheckCircle2 size={16} /> : <ArrowRight size={16} />}
      </div>
      <div>
        <strong>{formatEventName(action)}</strong>
        {biome && <span className="decision-biome">{biome}</span>}
        {explanation && <p>{explanation}</p>}
      </div>
    </div>
  );
}

function MethodCard({ icon: Icon, title, description }) {
  return (
    <article className="method-card">
      <div className="method-icon"><Icon size={19} /></div>
      <h3>{title}</h3>
      <p>{description}</p>
    </article>
  );
}

function EmptyState({ icon: Icon, title, description }) {
  return (
    <div className="empty-state">
      <Icon size={22} />
      <strong>{title}</strong>
      <p>{description}</p>
    </div>
  );
}

export default App;