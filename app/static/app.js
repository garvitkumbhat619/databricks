const { useState, useEffect, useRef } = React;
const crisisTypes = ["All Types", "flood", "accident", "riot", "medical"];
const locations = ["All Locations", "Mumbai", "Delhi", "Kolkata", "Chennai"];

const cityCoords = {
  Mumbai: [19.076, 72.8777],
  Delhi: [28.7041, 77.1025],
  Kolkata: [22.5726, 88.3639],
  Chennai: [13.0827, 80.2707],
  India: [22.9734, 78.6569],
  Unknown: [22.9734, 78.6569],
};

const MapView = ({ alerts }) => {
  const mapRef = useRef(null);
  const leafletMapRef = useRef(null);
  const markerLayerRef = useRef(null);

  useEffect(() => {
    if (!mapRef.current || leafletMapRef.current) return;

    leafletMapRef.current = L.map(mapRef.current, {
      center: [22.9734, 78.6569],
      zoom: 5,
      scrollWheelZoom: false,
    });

    L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
      maxZoom: 19,
      attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',
    }).addTo(leafletMapRef.current);

    markerLayerRef.current = L.layerGroup().addTo(leafletMapRef.current);
  }, []);

  useEffect(() => {
    const map = leafletMapRef.current;
    const markerLayer = markerLayerRef.current;
    if (!map || !markerLayer) return;

    markerLayer.clearLayers();
    alerts.slice(0, 6).forEach((alert) => {
      const coords = cityCoords[alert.location] || cityCoords.India;
      const marker = L.marker(coords).addTo(markerLayer);
      marker.bindPopup(`<strong>${alert.crisis_type}</strong><br/>${alert.location}<br/>Priority: ${alert.priority}`);
    });
  }, [alerts]);

  return <div className="map-view" ref={mapRef}></div>;
};

function App() {
  const [source, setSource] = useState("social_media");
  const [language, setLanguage] = useState("");
  const [locationHint, setLocationHint] = useState("");
  const [message, setMessage] = useState("");
  const [result, setResult] = useState(null);
  const [recent, setRecent] = useState([]);
  const [filterLocation, setFilterLocation] = useState("All Locations");
  const [filterType, setFilterType] = useState("All Types");
  const [alerts, setAlerts] = useState([]);
  const [liveAlerts, setLiveAlerts] = useState([]);
  const [news, setNews] = useState([]);
  const [currentNewsIndex, setCurrentNewsIndex] = useState(0);
  const [status, setStatus] = useState("Ready to send report");

  useEffect(() => {
    const interval = setInterval(async () => {
      try {
        const res = await fetch("/alerts");
        const data = await res.json();
        setLiveAlerts(data);
      } catch (error) {
        console.error("Failed to fetch alerts:", error);
      }
    }, 3000); // fetch every 3 sec

    return () => clearInterval(interval);
  }, []);

  useEffect(() => {
    const fetchNews = async () => {
      try {
        const res = await fetch("/news");
        const data = await res.json();
        setNews(data);
      } catch (error) {
        console.error("Failed to fetch news:", error);
      }
    };
    fetchNews();
  }, []);

  useEffect(() => {
    if (news.length > 0) {
      const interval = setInterval(() => {
        setCurrentNewsIndex((prev) => (prev + 1) % news.length);
      }, 5000); // change news every 5 sec
      return () => clearInterval(interval);
    }
  }, [news]);

  useEffect(() => {
    if (result) {
      setAlerts((prev) => [result, ...prev].slice(0, 4));
      setRecent((prev) => [result, ...prev].slice(0, 4));
    }
  }, [result]);

  const submitReport = async () => {
    if (!message.trim()) {
      setStatus("Enter a report message to continue.");
      return;
    }
    setStatus("Processing report...");
    const payload = {
      source,
      language: language || undefined,
      location_hint: locationHint || undefined,
      message,
      timestamp: new Date().toISOString(),
    };
    try {
      const response = await fetch("/alerts", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      if (!response.ok) {
        throw new Error("Server error");
      }
      const data = await response.json();
      setResult(data);
      setStatus("Report processed successfully.");
    } catch (error) {
      setStatus(`Error: ${error.message}`);
    }
  };

  const filteredAlerts = liveAlerts.filter((item) => {
    if (
      filterLocation !== "All Locations" &&
      item.location !== filterLocation
    ) {
      return false;
    }
    if (
      filterType !== "All Types" &&
      item.crisis_type.toLowerCase() !== filterType
    ) {
      return false;
    }
    return true;
  });

  return (
    <div className="dashboard-shell">
      <div className="topbar">
        <div className="brand">
          <span className="brand-mark">AI</span>
          <div>
            <p>AI Crisis Intelligence Dashboard</p>
            <small>Multilingual incident tracking for India</small>
          </div>
        </div>
        <div className="top-actions">
          <div className="badge">ACTIVE ALERTS</div>
          <div className="social-icons">
            <span>🐦</span>
            <span>📷</span>
            <span>💬</span>
          </div>
        </div>
      </div>

      <div className="main-grid">
        <aside className="sidebar">
          <div className="panel">
            <h3>Filter</h3>
            <div className="field">
              <label>Location</label>
              <select
                value={filterLocation}
                onChange={(e) => setFilterLocation(e.target.value)}
              >
                {locations.map((loc) => (
                  <option key={loc} value={loc}>
                    {loc}
                  </option>
                ))}
              </select>
            </div>
            <div className="field">
              <label>Crisis Type</label>
              <select
                value={filterType}
                onChange={(e) => setFilterType(e.target.value)}
              >
                {crisisTypes.map((type) => (
                  <option key={type} value={type}>
                    {type}
                  </option>
                ))}
              </select>
            </div>
          </div>
        </aside>

        <section className="panel map-card">
          <div className="map-header">
            <h3>India Crisis Map</h3>
            <div className="status-pill">Live</div>
          </div>

          <MapView alerts={liveAlerts} />

          <div className="news-container">
            {news.length > 0 ? (
              <div className="news-card">
                <p className="news-hi">{news[currentNewsIndex]}</p>
                <span className="news-meta">
                  Updated • {new Date().toLocaleString()}
                </span>
              </div>
            ) : (
              <p>Loading news...</p>
            )}
          </div>
        </section>

        <aside className="alerts-panel">
          <div className="panel alert-summary">
            <div>
              <h3>Live Crisis Alerts</h3>
              <p>{status}</p>
            </div>
          </div>

          <div className="panel active-alerts">
            <div className="panel-title">
              <h3>Recent Alerts</h3>
              <span>{filteredAlerts.length}</span>
            </div>
            <div className="alert-list">
              {filteredAlerts.length === 0 ? (
                <p className="empty-state">
                  No alerts yet. Live alerts will appear here automatically.
                </p>
              ) : (
                filteredAlerts.map((alert, index) => (
                  <div key={index} className="status-card">
                    <div>
                      <strong>{alert.crisis_type}</strong>
                      <p>{alert.location}</p>
                    </div>
                    <span
                      className={`priority-chip ${alert.priority.toLowerCase()}`}
                    >
                      {" "}
                      {alert.priority}{" "}
                    </span>
                  </div>
                ))
              )}
            </div>
          </div>

          <div className="panel rank-card">
            <h3>Priority Ranking</h3>
            <div className="rank-row critical">
              <span></span>Immediate Response
            </div>
            <div className="rank-row high">
              <span></span>High Priority
            </div>
            <div className="rank-row medium">
              <span></span>Moderate Priority
            </div>
          </div>

          <div className="panel actions-card">
            <h3>Suggested Actions</h3>
            <ul>
              <li>Send rescue teams to affected zones</li>
              <li>Dispatch medical units for urgent aid</li>
              <li>Notify local authorities and coordinate response</li>
            </ul>
          </div>
        </aside>
      </div>
    </div>
  );
}

ReactDOM.createRoot(document.getElementById("root")).render(<App />);
