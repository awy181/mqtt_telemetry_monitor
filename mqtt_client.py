"""MQTT client wrapper module."""

from __future__ import annotations

import uuid
from typing import Callable, Optional

try:
    import paho.mqtt.client as mqtt
except ImportError:  # provide friendly hint when dependency is not installed
    mqtt = None  # type: ignore


MessageCallback = Callable[[str, str], None]
LogCallback = Callable[[str], None]


class MQTTClientWrapper:
    """Simple wrapper for paho-mqtt for GUI calls."""

    def __init__(self, on_message: MessageCallback, on_log: Optional[LogCallback] = None) -> None:
        self.on_message_user = on_message
        self.on_log_user = on_log or (lambda text: None)
        self.client = None
        self.connected = False
        self.current_topic = ""

    def log(self, text: str) -> None:
        self.on_log_user(text)

    def _create_client(self, client_id: str):
        if mqtt is None:
            raise RuntimeError("paho-mqtt not installed, please run: pip install paho-mqtt")

        # Compatible with paho-mqtt 2.x and older versions.
        try:
            client = mqtt.Client(
                callback_api_version=mqtt.CallbackAPIVersion.VERSION2,
                client_id=client_id,
            )
        except Exception:
            client = mqtt.Client(client_id=client_id)
        return client

    def connect(
        self,
        broker: str,
        port: int,
        username: str = "",
        password: str = "",
        client_id: str = "",
        keepalive: int = 60,
    ) -> None:
        """Connect to MQTT broker."""
        client_id = client_id.strip() or f"mqtt-telemetry-{uuid.uuid4().hex[:8]}"
        self.client = self._create_client(client_id)
        self.client.on_connect = self._on_connect
        self.client.on_disconnect = self._on_disconnect
        self.client.on_message = self._on_message

        if username.strip():
            self.client.username_pw_set(username.strip(), password)

        self.log(f"Connecting to broker: {broker}:{port}, Client ID: {client_id}")
        self.client.connect(broker.strip(), int(port), keepalive)
        self.client.loop_start()

    def disconnect(self) -> None:
        """Disconnect from MQTT broker."""
        if self.client is not None:
            self.client.loop_stop()
            self.client.disconnect()
        self.connected = False
        self.log("MQTT disconnection requested")

    def subscribe(self, topic: str, qos: int = 0) -> None:
        """Subscribe to a topic."""
        if not self.client or not self.connected:
            raise RuntimeError("Please connect to MQTT broker first")
        self.current_topic = topic.strip()
        if not self.current_topic:
            raise ValueError("Subscription topic cannot be empty")
        self.client.subscribe(self.current_topic, qos=qos)
        self.log(f"Subscribed to topic: {self.current_topic}")

    def publish(self, topic: str, payload: str, qos: int = 0) -> None:
        """Publish an MQTT message."""
        if not self.client or not self.connected:
            raise RuntimeError("Please connect to MQTT broker first")
        topic = topic.strip()
        if not topic:
            raise ValueError("Publishing topic cannot be empty")
        self.client.publish(topic, payload, qos=qos)
        self.log(f"Published simulated data to {topic}: {payload}")

    def _on_connect(self, client, userdata, flags, reason_code, properties=None):
        # reason_code is a ReasonCode in paho 2.x, but an int in older versions.
        code_text = str(reason_code)
        success = code_text == "Success" or code_text == "0" or reason_code == 0
        self.connected = bool(success)
        if self.connected:
            self.log("MQTT broker connected successfully")
        else:
            self.log(f"MQTT broker connection failed, return code: {reason_code}")

    def _on_disconnect(self, client, userdata, reason_code=None, properties=None, *args):
        self.connected = False
        self.log(f"MQTT connection disconnected: {reason_code}")

    def _on_message(self, client, userdata, msg):
        try:
            payload = msg.payload.decode("utf-8", errors="replace")
        except Exception:
            payload = str(msg.payload)
        self.on_message_user(msg.topic, payload)
