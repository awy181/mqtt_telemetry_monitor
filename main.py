"""MQTT Telemetry Monitoring Software Main Entry

Operating mode：
    python main.py
"""

from gui_app import TelemetryApp


def main() -> None:
    app = TelemetryApp()
    app.mainloop()


if __name__ == "__main__":
    main()
