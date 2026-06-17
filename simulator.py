"""Module for generating simulated temperature and humidity telemetry data."""

from __future__ import annotations

import json
import math
import random
import threading
import time
from typing import Callable, Optional


PublishCallback = Callable[[str, str], None]
LogCallback = Callable[[str], None]


class TelemetrySimulator:
    """Generate simulated warehouse temperature, humidity and voltage data.

    Simulation target: small warehouse/server room environment monitoring.
    - temperature: unit ℃
    - humidity: relative humidity, unit %RH
    - voltage: acquisition node supply voltage, unit V
    """

    def __init__(self, publish_callback: PublishCallback, log_callback: Optional[LogCallback] = None) -> None:
        self.publish_callback = publish_callback
        self.log_callback = log_callback or (lambda text: None)
        self._stop_event = threading.Event()
        self._thread: Optional[threading.Thread] = None
        self._index = 0

    def start(self, topic: str, interval: float = 2.0) -> None:
        if self._thread and self._thread.is_alive():
            self.log_callback("Simulator is already running")
            return
        self._stop_event.clear()
        self._thread = threading.Thread(target=self._run, args=(topic, interval), daemon=True)
        self._thread.start()
        self.log_callback("Simulated telemetry data started")

    def stop(self) -> None:
        self._stop_event.set()
        self.log_callback("Simulated telemetry data stopped")

    def _run(self, topic: str, interval: float) -> None:
        while not self._stop_event.is_set():
            payload = self.generate_payload()
            self.publish_callback(topic, payload)
            time.sleep(interval)

    def generate_payload(self) -> str:
        self._index += 1
        # Construct smooth variation + random perturbation for better curve display.
        temperature = 25 + 2.5 * math.sin(self._index / 8) + random.uniform(-0.4, 0.4)
        humidity = 60 + 6 * math.sin(self._index / 12 + 1.2) + random.uniform(-1.0, 1.0)
        voltage = 220 + 1.5 * math.sin(self._index / 10 + 0.5) + random.uniform(-0.5, 0.5)

        status = "normal"
        if temperature > 29 or humidity > 70:
            status = "warning"

        data = {
            "temperature": round(temperature, 2),
            "humidity": round(humidity, 2),
            "voltage": round(voltage, 2),
            "status": status,
        }
        return json.dumps(data, ensure_ascii=False)
