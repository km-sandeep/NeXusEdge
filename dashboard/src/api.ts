const API_URL =
  import.meta.env.VITE_API_URL || "http://localhost:8000";

export interface Device {
  id: number;
  name: string;
  device_type: string;
  location: string | null;
  ip_address: string | null;
  status: string;
  last_seen: string | null;
}

export interface Telemetry {
  id: number;
  device_id: number;
  cpu_percent: number;
  memory_percent: number;
  memory_used_mb: number;
  disk_percent: number;
  uptime_seconds: number;
  temperature_c: number | null;
  timestamp: string;
}

async function request<T>(path: string): Promise<T> {
  const response = await fetch(`${API_URL}${path}`);

  if (!response.ok) {
    throw new Error(`API error: ${response.status}`);
  }

  return response.json() as Promise<T>;
}

export const api = {
  getDevices: () => request<Device[]>("/devices/"),

  getDevice: (id: number) =>
    request<Device>(`/devices/${id}`),

  getTelemetry: (id: number) =>
    request<Telemetry[]>(`/devices/${id}/telemetry?limit=50`),

  getHealth: () =>
    request<{ status: string }>("/health"),
};
