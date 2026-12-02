import os
import time
import logging
import platform

import psutil
import requests


API_URL = os.getenv("NEXUSEDGE_API_URL", "http://localhost:8000").rstrip("/")
DEVICE_ID = int(os.getenv("NEXUSEDGE_DEVICE_ID", "1"))
INTERVAL = int(os.getenv("NEXUSEDGE_INTERVAL", "15"))

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)

session = requests.Session()


def get_temperature():
    try:
        sensors = psutil.sensors_temperatures()

        for readings in sensors.values():
            for reading in readings:
                if reading.current is not None:
                    return float(reading.current)

    except (AttributeError, OSError):
        pass

    return None


def collect_metrics():
    memory = psutil.virtual_memory()
    disk = psutil.disk_usage("/")

    return {
        "cpu_percent": psutil.cpu_percent(interval=1),
        "memory_percent": memory.percent,
        "memory_used_mb": round(memory.used / (1024 * 1024), 2),
        "disk_percent": disk.percent,
        "uptime_seconds": round(time.time() - psutil.boot_time(), 2),
        "temperature_c": get_temperature(),
    }


def send_heartbeat():
    response = session.post(
        f"{API_URL}/devices/{DEVICE_ID}/heartbeat",
        timeout=10,
    )
    response.raise_for_status()


def send_telemetry(metrics):
    response = session.post(
        f"{API_URL}/devices/{DEVICE_ID}/telemetry",
        json=metrics,
        timeout=10,
    )
    response.raise_for_status()


def run_agent():
    logging.info("NeXusEdge agent starting")
    logging.info("Device ID: %s", DEVICE_ID)
    logging.info("Operating system: %s", platform.platform())
    logging.info("API: %s", API_URL)
    logging.info("Reporting interval: %s seconds", INTERVAL)

    while True:
        try:
            send_heartbeat()

            metrics = collect_metrics()
            send_telemetry(metrics)

            logging.info(
                "Telemetry sent | CPU: %.1f%% | RAM: %.1f%% | Disk: %.1f%%",
                metrics["cpu_percent"],
                metrics["memory_percent"],
                metrics["disk_percent"],
            )

        except requests.RequestException as error:
            logging.error("API communication failed: %s", error)

        except Exception:
            logging.exception("Unexpected agent error")

        time.sleep(INTERVAL)


if __name__ == "__main__":
    run_agent()
