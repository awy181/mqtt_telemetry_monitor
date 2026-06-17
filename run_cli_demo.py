"""Command line simulation demo script.

Used to test the data processing module without opening the GUI.
Run:
    python run_cli_demo.py
"""

from data_handler import TelemetryDataStore
from simulator import TelemetrySimulator


def main() -> None:
    store = TelemetryDataStore()

    def receive(topic: str, payload: str) -> None:
        record = store.add_message(topic, payload)
        print(record)

    simulator = TelemetrySimulator(publish_callback=receive, log_callback=print)
    topic = "warehouse/room1/telemetry"

    print("Generate 10 simulated telemetry data entries:")
    for _ in range(10):
        receive(topic, simulator.generate_payload())

    print("\nTemperature statistics:")
    print(store.get_stats("temperature"))
    out = store.export_csv("data/cli_demo_data.csv")
    print(f"\nCSV saved: {out}")


if __name__ == "__main__":
    main()