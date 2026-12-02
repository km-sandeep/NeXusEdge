
import { useCallback, useEffect, useMemo, useState } from "react";
import {
  Activity,
  Cpu,
  Database,
  HardDrive,
  LayoutDashboard,
  MemoryStick,
  RefreshCw,
  Server,
  Wifi,
  WifiOff,
} from "lucide-react";
import {
  Area,
  AreaChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

import { api, type Device, type Telemetry } from "./api";
import "./index.css";

function formatTime(value: string | null) {
  if (!value) return "Never";
  return new Date(value).toLocaleTimeString();
}

function formatUptime(seconds: number) {
  const days = Math.floor(seconds / 86400);
  const hours = Math.floor((seconds % 86400) / 3600);
  return `${days}d ${hours}h`;
}

function MetricCard({
  title,
  value,
  unit,
  icon,
  description,
}: {
  title: string;
  value: string | number;
  unit: string;
  icon: React.ReactNode;
  description: string;
}) {
  return (
    <div className="metric-card">
      <div className="metric-heading">
        <span>{title}</span>
        <span className="metric-icon">{icon}</span>
      </div>
      <div className="metric-value">
        {value}<small>{unit}</small>
      </div>
      <div className="metric-description">{description}</div>
    </div>
  );
}

function App() {
  const [devices, setDevices] = useState<Device[]>([]);
  const [selectedId, setSelectedId] = useState<number | null>(null);
  const [telemetry, setTelemetry] = useState<Telemetry[]>([]);
  const [apiOnline, setApiOnline] = useState(false);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const selectedDevice = devices.find((d) => d.id === selectedId) ?? null;

  const refresh = useCallback(async () => {
    try {
      const [deviceData, health] = await Promise.all([
        api.getDevices(),
        api.getHealth(),
      ]);

      setDevices(deviceData);
      setApiOnline(health.status === "healthy");
      setError("");

      setSelectedId((current) => {
        if (current && deviceData.some((d) => d.id === current)) {
          return current;
        }
        return deviceData[0]?.id ?? null;
      });
    } catch (err) {
      setApiOnline(false);
      setError(err instanceof Error ? err.message : "Unable to connect to API");
    } finally {
      setLoading(false);
    }
  }, []);

  const refreshTelemetry = useCallback(async (deviceId: number) => {
    try {
      const data = await api.getTelemetry(deviceId);
      setTelemetry(data);
    } catch {
      setTelemetry([]);
    }
  }, []);

  useEffect(() => {
    void refresh();
    const timer = window.setInterval(() => void refresh(), 5000);
    return () => window.clearInterval(timer);
  }, [refresh]);

  useEffect(() => {
    if (selectedId === null) {
      setTelemetry([]);
      return;
    }

    void refreshTelemetry(selectedId);
    const timer = window.setInterval(
      () => void refreshTelemetry(selectedId),
      5000,
    );

    return () => window.clearInterval(timer);
  }, [selectedId, refreshTelemetry]);

  const latest = telemetry[0];

  const chartData = useMemo(
    () =>
      [...telemetry].reverse().map((item) => ({
        time: new Date(item.timestamp).toLocaleTimeString([], {
          hour: "2-digit",
          minute: "2-digit",
          second: "2-digit",
        }),
        CPU: item.cpu_percent,
        Memory: item.memory_percent,
        Disk: item.disk_percent,
      })),
    [telemetry],
  );

  const onlineCount = devices.filter((d) => d.status === "online").length;
  const offlineCount = devices.length - onlineCount;

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-mark"><Activity size={23} /></div>
          <div>
            <strong>NeXusEdge</strong>
            <span>DEVICE INTELLIGENCE</span>
          </div>
        </div>

        <div className="nav-label">WORKSPACE</div>
        <div className="nav-item active">
          <LayoutDashboard size={18} />
          Overview
        </div>
        <div className="nav-item">
          <Server size={18} />
          Device fleet
        </div>

        <div className="sidebar-bottom">
          <div className="connection-card">
            <span className={`connection-dot ${apiOnline ? "online" : ""}`} />
            <div>
              <strong>API connection</strong>
              <small>{apiOnline ? "Operational" : "Unavailable"}</small>
            </div>
          </div>
          <small className="version">NeXusEdge · MVP 0.1</small>
        </div>
      </aside>

      <main className="main-content">
        <header className="topbar">
          <div>
            <div className="breadcrumb">Workspace / Overview</div>
            <h1>Infrastructure overview</h1>
          </div>
          <button className="refresh-button" onClick={() => void refresh()}>
            <RefreshCw size={16} />
            Refresh
          </button>
        </header>

        {error && (
          <div className="error-banner">
            <WifiOff size={18} />
            {error}. Check that the FastAPI backend is running.
          </div>
        )}

        <section className="section-heading">
          <div>
            <h2>Fleet summary</h2>
            <p>Live overview of registered edge devices</p>
          </div>
          <span className="updated-label">
            <span className="pulse-dot" /> Auto-refresh · 5 seconds
          </span>
        </section>

        <section className="summary-grid">
          <div className="summary-card">
            <div className="summary-icon"><Server /></div>
            <span>Total devices</span>
            <strong>{devices.length}</strong>
            <small>Registered in platform</small>
          </div>
          <div className="summary-card">
            <div className="summary-icon green"><Wifi /></div>
            <span>Online devices</span>
            <strong>{onlineCount}</strong>
            <small>Currently communicating</small>
          </div>
          <div className="summary-card">
            <div className="summary-icon red"><WifiOff /></div>
            <span>Offline devices</span>
            <strong>{offlineCount}</strong>
            <small>Not recently communicating</small>
          </div>
          <div className="summary-card">
            <div className="summary-icon blue"><Activity /></div>
            <span>API status</span>
            <strong className="status-word">{apiOnline ? "Healthy" : "Down"}</strong>
            <small>Backend availability</small>
          </div>
        </section>

        <section className="content-grid">
          <div className="panel device-panel">
            <div className="panel-heading">
              <div>
                <h2>Device fleet</h2>
                <p>Select a device to inspect its health</p>
              </div>
              <span className="count-pill">{devices.length} devices</span>
            </div>

            {loading ? (
              <div className="empty-state">Loading devices...</div>
            ) : devices.length === 0 ? (
              <div className="empty-state">No devices registered yet.</div>
            ) : (
              <div className="device-list">
                {devices.map((device) => (
                  <button
                    key={device.id}
                    className={`device-row ${selectedId === device.id ? "selected" : ""}`}
                    onClick={() => setSelectedId(device.id)}
                  >
                    <div className="device-avatar"><Server size={19} /></div>
                    <div className="device-info">
                      <strong>{device.name}</strong>
                      <small>{device.device_type} · {device.location || "Location not set"}</small>
                      <small>Last seen: {formatTime(device.last_seen)}</small>
                    </div>
                    <span className={`status-badge ${device.status === "online" ? "is-online" : "is-offline"}`}>
                      {device.status}
                    </span>
                  </button>
                ))}
              </div>
            )}
          </div>

          <div className="panel detail-panel">
            <div className="panel-heading">
              <div>
                <h2>Device health</h2>
                <p>{selectedDevice ? selectedDevice.name : "Select a device"}</p>
              </div>
              {selectedDevice && (
                <span className={`status-badge ${selectedDevice.status === "online" ? "is-online" : "is-offline"}`}>
                  {selectedDevice.status}
                </span>
              )}
            </div>

            {!selectedDevice ? (
              <div className="empty-state">No device selected.</div>
            ) : !latest ? (
              <div className="empty-state">Waiting for telemetry data...</div>
            ) : (
              <>
                <div className="metric-grid">
                  <MetricCard
                    title="CPU usage"
                    value={latest.cpu_percent.toFixed(1)}
                    unit="%"
                    icon={<Cpu size={18} />}
                    description="Processor utilization"
                  />
                  <MetricCard
                    title="Memory"
                    value={latest.memory_percent.toFixed(1)}
                    unit="%"
                    icon={<MemoryStick size={18} />}
                    description={`${latest.memory_used_mb.toFixed(0)} MB used`}
                  />
                  <MetricCard
                    title="Disk usage"
                    value={latest.disk_percent.toFixed(1)}
                    unit="%"
                    icon={<HardDrive size={18} />}
                    description="Root filesystem"
                  />
                  <MetricCard
                    title="Uptime"
                    value={formatUptime(latest.uptime_seconds)}
                    unit=""
                    icon={<Database size={18} />}
                    description="Time since last boot"
                  />
                </div>

                <div className="device-metadata">
                  <div><span>Device ID</span><strong>#{selectedDevice.id}</strong></div>
                  <div><span>IP address</span><strong>{selectedDevice.ip_address || "Not available"}</strong></div>
                  <div><span>Last report</span><strong>{formatTime(latest.timestamp)}</strong></div>
                  <div><span>Temperature</span><strong>{latest.temperature_c === null ? "Unavailable" : `${latest.temperature_c} °C`}</strong></div>
                </div>
              </>
            )}
          </div>
        </section>

        <section className="panel chart-panel">
          <div className="panel-heading">
            <div>
              <h2>Resource utilization</h2>
              <p>Recent CPU, memory and disk measurements</p>
            </div>
            <span className="count-pill">{telemetry.length} samples</span>
          </div>

          {!selectedDevice || chartData.length === 0 ? (
            <div className="empty-state">Telemetry history will appear here when data is available.</div>
          ) : (
            <div className="chart-wrap">
              <ResponsiveContainer width="100%" height="100%">
                <AreaChart data={chartData}>
                  <defs>
                    <linearGradient id="cpuFill" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="0%" stopColor="#6d8cff" stopOpacity={0.25} />
                      <stop offset="95%" stopColor="#6d8cff" stopOpacity={0} />
                    </linearGradient>
                    <linearGradient id="memoryFill" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="0%" stopColor="#22b78a" stopOpacity={0.2} />
                      <stop offset="95%" stopColor="#22b78a" stopOpacity={0} />
                    </linearGradient>
                  </defs>
                  <CartesianGrid strokeDasharray="3 3" stroke="#263348" />
                  <XAxis dataKey="time" tick={{ fill: "#91a0b5", fontSize: 11 }} />
                  <YAxis domain={[0, 100]} tick={{ fill: "#91a0b5", fontSize: 11 }} />
                  <Tooltip
                    contentStyle={{
                      background: "#121c2c",
                      border: "1px solid #29374d",
                      borderRadius: 10,
                    }}
                  />
                  <Area type="monotone" dataKey="CPU" stroke="#6d8cff" fill="url(#cpuFill)" strokeWidth={2} />
                  <Area type="monotone" dataKey="Memory" stroke="#22b78a" fill="url(#memoryFill)" strokeWidth={2} />
                  <Area type="monotone" dataKey="Disk" stroke="#e4a75b" fill="transparent" strokeWidth={2} />
                </AreaChart>
              </ResponsiveContainer>
            </div>
          )}
          <div className="chart-legend">
            <span><i className="legend-cpu" /> CPU</span>
            <span><i className="legend-memory" /> Memory</span>
            <span><i className="legend-disk" /> Disk</span>
          </div>
        </section>

        <footer className="footer">
          NeXusEdge · Centralized edge device management
          <span>Monitoring interval: 5 seconds</span>
        </footer>
      </main>
    </div>
  );
}

export default App;

