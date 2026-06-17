"""Telemetry data parsing, statistics, and storage module."""

from __future__ import annotations

import csv
import json
from dataclasses import dataclass, asdict
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any


@dataclass
class TelemetryRecord:
    timestamp: str
    topic: str
    raw_payload: str
    temperature: Optional[float] = None
    humidity: Optional[float] = None
    voltage: Optional[float] = None
    status: str = "normal"


class TelemetryDataStore:
    """Save the received telemetry data and provide functions for parsing, statistics, and exporting."""

    def __init__(self) -> None:
        self.records: List[TelemetryRecord] = []

    @staticmethod
    def _to_float(value: Any) -> Optional[float]:
        if value is None or value == "":
            return None
        try:
            return float(value)
        except (TypeError, ValueError):
            return None

    def parse_payload(self, topic: str, payload: str) -> TelemetryRecord:
        """Parse the MQTT payload into a TelemetryRecord.
        
        Supports JSON data, for example:
            {"temperature": 25.3, "humidity": 60.1, "voltage": 220.5}

        It also supports regular numeric strings, for example:
            25.3
       At this point, it’s treated as temperature by default.
        """
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        temperature = humidity = voltage = None
        status = "normal"

        try:
            data = json.loads(payload)
            if isinstance(data, dict):
                temperature = self._to_float(data.get("temperature"))
                humidity = self._to_float(data.get("humidity"))
                voltage = self._to_float(data.get("voltage"))
                status = str(data.get("status", "normal"))
            elif isinstance(data, (int, float)):
                temperature = float(data)
        except json.JSONDecodeError:
            # When it's not JSON, try handling it as a single value.
            temperature = self._to_float(payload)

        return TelemetryRecord(
            timestamp=now,
            topic=topic,
            raw_payload=payload,
            temperature=temperature,
            humidity=humidity,
            voltage=voltage,
            status=status,
        )

    def add_message(self, topic: str, payload: str) -> TelemetryRecord:
        record = self.parse_payload(topic, payload)
        self.records.append(record)
        return record

    def get_series(self, field: str, limit: int = 100) -> List[float]:
        values: List[float] = []
        for rec in self.records[-limit:]:
            value = getattr(rec, field, None)
            if value is not None:
                values.append(value)
        return values

    def get_stats(self, field: str) -> Dict[str, Optional[float]]:
        values = [getattr(rec, field) for rec in self.records if getattr(rec, field) is not None]
        if not values:
            return {"count": 0, "current": None, "mean": None, "min": None, "max": None}
        return {
            "count": len(values),
            "current": values[-1],
            "mean": sum(values) / len(values),
            "min": min(values),
            "max": max(values),
        }

    def export_csv(self, path: str | Path) -> Path:
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        fieldnames = list(asdict(TelemetryRecord("", "", "")).keys())
        with path.open("w", newline="", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            for rec in self.records:
                writer.writerow(asdict(rec))
        return path

    def clear(self) -> None:
        self.records.clear()
