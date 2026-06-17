"""MQTT telemetry monitoring software GUI module."""

from __future__ import annotations

import os
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime
from pathlib import Path

from data_handler import TelemetryDataStore
from mqtt_client import MQTTClientWrapper
from plotter import TelemetryPlotter
from simulator import TelemetrySimulator


class TelemetryApp(tk.Tk):
    """MQTT telemetry monitoring software main interface."""

    def __init__(self) -> None:
        super().__init__()
        self.title("MQTT Telemetry Monitoring Software - Temperature and Humidity Scenario")
        self.geometry("1180x760")
        self.minsize(1000, 680)

        self.data_store = TelemetryDataStore()
        self.mqtt_client = MQTTClientWrapper(on_message=self.handle_message, on_log=self.log)
        self.simulator = TelemetrySimulator(publish_callback=self.publish_or_local, log_callback=self.log)

        self._build_ui()
        self.protocol("WM_DELETE_WINDOW", self.on_close)

    def _build_ui(self) -> None:
        self.columnconfigure(0, weight=0)
        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=1)

        left = ttk.Frame(self, padding=10)
        left.grid(row=0, column=0, sticky="ns")

        right = ttk.Frame(self, padding=(0, 10, 10, 10))
        right.grid(row=0, column=1, sticky="nsew")
        right.rowconfigure(1, weight=1)
        right.columnconfigure(0, weight=1)

        # Connection Settings
        conn_box = ttk.LabelFrame(left, text="MQTT Connection Settings", padding=10)
        conn_box.pack(fill="x", pady=(0, 10))

        self.broker_var = tk.StringVar(value="broker.hivemq.com")
        self.port_var = tk.StringVar(value="1883")
        self.username_var = tk.StringVar(value="")
        self.password_var = tk.StringVar(value="")
        self.client_id_var = tk.StringVar(value="")
        self.topic_var = tk.StringVar(value="warehouse/room1/telemetry")

        self._add_labeled_entry(conn_box, "Broker address", self.broker_var)
        self._add_labeled_entry(conn_box, "Port", self.port_var)
        self._add_labeled_entry(conn_box, "Username", self.username_var)
        self._add_labeled_entry(conn_box, "Password", self.password_var, show="*")
        self._add_labeled_entry(conn_box, "Client ID", self.client_id_var)
        self._add_labeled_entry(conn_box, "Topic", self.topic_var)

        ttk.Button(conn_box, text="Connect", command=self.connect_mqtt).pack(fill="x", pady=(8, 3))
        ttk.Button(conn_box, text="Subscribe Topic", command=self.subscribe_topic).pack(fill="x", pady=3)
        ttk.Button(conn_box, text="Disconnect", command=self.disconnect_mqtt).pack(fill="x", pady=3)

        # Simulation Data Area
        sim_box = ttk.LabelFrame(left, text="Simulated telemetry data", padding=10)
        sim_box.pack(fill="x", pady=(0, 10))
        ttk.Label(sim_box, text=" no real device, can use simulated data", wraplength=260).pack(anchor="w")
        ttk.Button(sim_box, text="Start local simulation", command=self.start_local_simulation).pack(fill="x", pady=(8, 3))
        ttk.Button(sim_box, text="Start MQTT simulated publishing", command=self.start_mqtt_simulation).pack(fill="x", pady=3)
        ttk.Button(sim_box, text="Stop simulating", command=self.stop_simulation).pack(fill="x", pady=3)

        # Control Area
        action_box = ttk.LabelFrame(left, text="Data manipulation", padding=10)
        action_box.pack(fill="x", pady=(0, 10))
        ttk.Button(action_box, text="Save CSV", command=self.save_csv).pack(fill="x", pady=3)
        ttk.Button(action_box, text="Save Chart", command=self.save_plot).pack(fill="x", pady=3)
        ttk.Button(action_box, text="Clear data", command=self.clear_data).pack(fill="x", pady=3)

        # Statistical area
        stats_box = ttk.LabelFrame(left, text="Statistics", padding=10)
        stats_box.pack(fill="x")
        self.stats_text = tk.StringVar(value="No data available")
        ttk.Label(stats_box, textvariable=self.stats_text, justify="left", wraplength=260).pack(anchor="w")

        # Top info area
        top_box = ttk.LabelFrame(right, text="Receiving data", padding=8)
        top_box.grid(row=0, column=0, sticky="ew")
        top_box.columnconfigure(0, weight=1)
        self.message_text = tk.Text(top_box, height=10, wrap="none")
        self.message_text.grid(row=0, column=0, sticky="ew")
        msg_scroll = ttk.Scrollbar(top_box, orient="vertical", command=self.message_text.yview)
        msg_scroll.grid(row=0, column=1, sticky="ns")
        self.message_text.configure(yscrollcommand=msg_scroll.set)

        # Plot area
        plot_box = ttk.LabelFrame(right, text="Data Visualization", padding=8)
        plot_box.grid(row=1, column=0, sticky="nsew", pady=8)
        self.plotter = TelemetryPlotter(plot_box)

        # Log area
        log_box = ttk.LabelFrame(right, text="Run Log", padding=8)
        log_box.grid(row=2, column=0, sticky="ew")
        log_box.columnconfigure(0, weight=1)
        self.log_text = tk.Text(log_box, height=8, wrap="word")
        self.log_text.grid(row=0, column=0, sticky="ew")
        log_scroll = ttk.Scrollbar(log_box, orient="vertical", command=self.log_text.yview)
        log_scroll.grid(row=0, column=1, sticky="ns")
        self.log_text.configure(yscrollcommand=log_scroll.set)

        self.log("Software started. Application scenario: warehouse/server room temperature and humidity telemetry monitoring")

    @staticmethod
    def _add_labeled_entry(parent, label: str, var: tk.StringVar, show: str | None = None) -> None:
        ttk.Label(parent, text=label).pack(anchor="w")
        ttk.Entry(parent, textvariable=var, show=show).pack(fill="x", pady=(0, 5))

    def connect_mqtt(self) -> None:
        try:
            self.mqtt_client.connect(
                broker=self.broker_var.get(),
                port=int(self.port_var.get()),
                username=self.username_var.get(),
                password=self.password_var.get(),
                client_id=self.client_id_var.get(),
            )
        except Exception as exc:
            messagebox.showerror("Connection failed", str(exc))
            self.log(f"Connection failed: {exc}")

    def subscribe_topic(self) -> None:
        try:
            self.mqtt_client.subscribe(self.topic_var.get())
        except Exception as exc:
            messagebox.showerror("Subscription failed", str(exc))
            self.log(f"Subscription failed: {exc}")

    def disconnect_mqtt(self) -> None:
        self.stop_simulation()
        self.mqtt_client.disconnect()

    def start_local_simulation(self) -> None:
        """Local simulation: directly into acquisition processing without going through the broker."""
        self.simulator.publish_callback = lambda topic, payload: self.handle_message(topic, payload)
        self.simulator.start(self.topic_var.get(), interval=2.0)

    def start_mqtt_simulation(self) -> None:
        """MQTT simulation: publish via broker, then the subscriber receives and displays."""
        if not self.mqtt_client.connected:
            messagebox.showwarning("Warning", "Please connect to MQTT Broker first before starting MQTT simulated publishing.")
            return
        self.simulator.publish_callback = self.publish_or_local
        self.simulator.start(self.topic_var.get(), interval=2.0)

    def publish_or_local(self, topic: str, payload: str) -> None:
        if self.mqtt_client.connected:
            try:
                self.mqtt_client.publish(topic, payload)
            except Exception as exc:
                self.log(f"MQTT publish failed, switching to local display: {exc}")
                self.handle_message(topic, payload)
        else:
            self.handle_message(topic, payload)

    def stop_simulation(self) -> None:
        self.simulator.stop()

    def handle_message(self, topic: str, payload: str) -> None:
        record = self.data_store.add_message(topic, payload)
        line = (
            f"[{record.timestamp}] topic={record.topic} | "
            f"temperature={record.temperature} | humidity={record.humidity} | "
            f"voltage={record.voltage} | status={record.status} | raw={record.raw_payload}\n"
        )
        # MQTT callback may come from a child thread; use after to ensure GUI thread safety.
        self.after(0, self._append_message_and_update, line)

    def _append_message_and_update(self, line: str) -> None:
        self.message_text.insert("end", line)
        self.message_text.see("end")
        self.update_stats()
        self.update_plot()

    def update_stats(self) -> None:
        lines = []
        for field, name in [("temperature", "Temperature"), ("humidity", "Humidity"), ("voltage", "Voltage")]:
            stats = self.data_store.get_stats(field)
            if stats["count"] == 0:
                lines.append(f"{name}: No data")
            else:
                lines.append(
                    f"{name}: current {stats['current']:.2f}, mean {stats['mean']:.2f}, "
                    f"min {stats['min']:.2f}, max {stats['max']:.2f}, count {stats['count']}"
                )
        lines.append(f"Total messages: {len(self.data_store.records)}")
        self.stats_text.set("\n".join(lines))

    def update_plot(self) -> None:
        self.plotter.update(
            self.data_store.get_series("temperature", limit=100),
            self.data_store.get_series("humidity", limit=100),
            self.data_store.get_series("voltage", limit=100),
        )

    def save_csv(self) -> None:
        default_path = Path("data") / "telemetry_data.csv"
        path = filedialog.asksaveasfilename(
            title="Save CSV file",
            initialfile=str(default_path),
            defaultextension=".csv",
            filetypes=[("CSV file", "*.csv")],
        )
        if not path:
            return
        try:
            saved_path = self.data_store.export_csv(path)
            self.log(f"Data saved: {saved_path}")
            messagebox.showinfo("Save successful", f"Data saved: {saved_path}")
        except Exception as exc:
            messagebox.showerror("Save failed", str(exc))

    def save_plot(self) -> None:
        default_name = f"telemetry_plot_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        path = filedialog.asksaveasfilename(
            title="Save chart",
            initialfile=default_name,
            defaultextension=".png",
            filetypes=[("PNG image", "*.png")],
        )
        if not path:
            return
        try:
            self.plotter.save(path)
            self.log(f"Chart saved: {path}")
            messagebox.showinfo("Save successful", f"Chart saved: {path}")
        except Exception as exc:
            messagebox.showerror("Save failed", str(exc))

    def clear_data(self) -> None:
        self.data_store.clear()
        self.message_text.delete("1.0", "end")
        self.update_stats()
        self.update_plot()
        self.log("Data cleared")

    def log(self, text: str) -> None:
        now = datetime.now().strftime("%H:%M:%S")
        line = f"[{now}] {text}\n"
        try:
            self.after(0, self._append_log, line)
        except RuntimeError:
            pass

    def _append_log(self, line: str) -> None:
        self.log_text.insert("end", line)
        self.log_text.see("end")

    def on_close(self) -> None:
        try:
            self.stop_simulation()
            self.mqtt_client.disconnect()
        except Exception:
            pass
        self.destroy()

