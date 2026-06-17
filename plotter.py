"""Tkinter embeds the matplotlib visualization module."""

from __future__ import annotations

from typing import Sequence

from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg


class TelemetryPlotter:
    """Responsible for drawing temperature, humidity, and voltage curves in the GUI."""

    def __init__(self, parent) -> None:
        self.figure = Figure(figsize=(7.2, 3.6), dpi=100)
        self.ax = self.figure.add_subplot(111)
        self.ax.set_title("Telemetry Trend")
        self.ax.set_xlabel("Sample Index")
        self.ax.set_ylabel("Value")
        self.ax.grid(True, alpha=0.3)

        self.canvas = FigureCanvasTkAgg(self.figure, master=parent)
        self.widget = self.canvas.get_tk_widget()
        self.widget.pack(fill="both", expand=True)

    def update(self, temperature: Sequence[float], humidity: Sequence[float], voltage: Sequence[float]) -> None:
        self.ax.clear()
        self.ax.set_title("Telemetry Trend")
        self.ax.set_xlabel("Sample Index")
        self.ax.set_ylabel("Value")
        self.ax.grid(True, alpha=0.3)

        if temperature:
            self.ax.plot(range(len(temperature)), temperature, label="Temperature (°C)")
        if humidity:
            self.ax.plot(range(len(humidity)), humidity, label="Humidity (%RH)")
        if voltage:
            self.ax.plot(range(len(voltage)), voltage, label="Voltage (V)")

        if temperature or humidity or voltage:
            self.ax.legend(loc="best")
        self.figure.tight_layout()
        self.canvas.draw_idle()

    def save(self, path: str) -> None:
        self.figure.savefig(path, dpi=150, bbox_inches="tight")
