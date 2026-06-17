# MQTT Telemetry Monitoring Software README

## 1. Project Introduction

This project is a simple MQTT telemetry monitoring software developed in Python, targeting the common application scenario of "warehouse/server room environment temperature and humidity monitoring". It implements MQTT telemetry data acquisition, processing, visualization, and storage.

The software has relatively low overall complexity and a clear code structure, making it suitable for course design, basic IoT projects, MQTT communication experiments, or simple data acquisition demonstration systems.

Core features of this project include:

- Connect to MQTT broker;
- Subscribe to specified topics;
- Receive MQTT telemetry data in real time;
- Parse data fields such as temperature, humidity, and voltage;
- Calculate current value, average, maximum, minimum;
- Plot real-time telemetry data curves;
- Save collected data as CSV files;
- Save visualization charts as PNG images;
- Support simulated data testing without real devices.

## 2. Application Scenario Description

The monitoring target assumed by this project is: **Small warehouse or server room environment temperature and humidity monitoring system**.

In this scenario, an environmental acquisition node is installed inside the warehouse or server room. The node periodically collects the following data:

- temperature, unit: ℃;
- humidity, unit: %RH;
- equipment supply voltage, unit: V;
- equipment status, e.g., normal, warning.

The acquisition node publishes data to a specified topic via the MQTT protocol. The host software subscribes to that topic, receives data in real time, and performs display, statistics, and plotting.

Example topic:

```text
warehouse/room1/telemetry
```

Example MQTT Payload：

```json
{
  "temperature": 25.6,
  "humidity": 60.2,
  "voltage": 220.5,
  "status": "normal"
}
```

## 3. Project Directory Structure

text
mqtt_telemetry_monitor/
│
├─ main.py                          # GUI main program entry
├─ gui_app.py                       # Tkinter GUI module
├─ mqtt_client.py                   # MQTT connection, subscription, publishing module
├─ data_handler.py                  # Data parsing, statistics, CSV saving module
├─ plotter.py                       # Matplotlib visualization module
├─ simulator.py                     # Simulated telemetry data generation module
├─ run_cli_demo.py                  # Command line test script
├─ requirements.txt                 # Python dependencies
├─ config_example.json              # Configuration example
├─ README.md                        # User manual
│
├─ docs/
│  └─ Application Scenario and Development Plan.md   # Application scenario and development plan description
│
├─ data/
│  └─ .gitkeep                      # Data output directory
│
└─ outputs/
   └─ .gitkeep                      # Charts output directory

## 4. Module Function

### 4.1 main.py

Software startup entry.

Running this file will start the GUI program.

```
python main.py
```

### 4.2 gui_app.py

GUI module, implemented using Tkinter.

Main functions:

- Input broker, port, username, password, client ID, topic;
- Control MQTT connection, subscription, disconnection;
- Start local simulation data;
- Start MQTT simulated publishing;
- Display received telemetry data;
- Display statistical information;
- Display real-time curves;
- Save CSV data
- Save visualization charts.

### 4.3 mqtt_client.py

MQTT communication module, based on paho-mqtt.

Main functions：

- Create MQTT Client；
- Connect to Broker；
- Subscribe to Topic；
- Publish messages；
- Handle connection, disconnection, and message reception callbacks.

### 4.4 data_handler.py

Data processing module.
Main functions：

- Parse JSON format payload；
- Extract temperature, humidity, voltage, status fields；
- Compatible with plain numeric strings；
- Save data records；
- Calculate statistical indicators；
- Export CSV files。

### 4.5 plotter.py

Visualization module, based on matplotlib.

Main functions：

- Plot temperature curve;
- Plot humidity curve;
- Plot voltage curve;
- Refresh in real time within GUI;
- Save charts as PNG images.

### 4.6 simulator.py

Simulated data generation module.

Main functions：

- Periodically generate temperature, humidity, voltage data;
- Simulate smooth variation and random disturbance;
- Support local simulation display;
- Support publishing simulated data via MQTT broker.

### 4.7 run_cli_demo.py

Command line demonstration script.

Used to verify data processing and CSV saving functionality without starting the GUI.

## 5. Runtime Environment

Recommended environment:

- Operating system：Windows 10 / Windows 11;
- Python：3.8 or higher；
- Development language:Python；
- Main dependencies:
  - paho-mqtt；
  - matplotlib；
  - pandas；
  - tkinter。

Notes:

- tkinter is generally included with Python by default;
- If using Anaconda, it can also run in a conda environment;
- pandas is mainly used for extension in this project; basic CSV saving can also be done using Python's built-in csv module.

## 6. Installing Dependencies

Navigate to the project root directory:

```bash
cd mqtt_telemetry_monitor
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## 7. Starting the Software

In the project root directory, run:

```bash
python main.py
```

After starting, the GUI will open. The interface mainly includes:

1. MQTT connection configuration area;
2. Simulated telemetry data area;
3. Data operation area;
4. Statistical information area;
5. Received data display area;
6. Data visualization area;
7. Run log area.

## 8. Software Usage Workflow

### 8.1 Testing with Local Simulated Data

If there is no real MQTT device or available broker, you can directly perform local simulation testing.

Steps

1. Broker address enter：`broker.hivemq.com`；
2. Enter portc：`1883`；
3. Username and password left blank；
4. Topic enter：`warehouse/room1/telemetry`；
5. Click 'Connect'；
6. After seeing the log indicate a successful connection, click 'Subscribe Topic';
7. Click 'Start MQTT Simulated Publish'；
8. The software will publish the simulated data to the broker；
9. After the subscriber receives the data, it will display it and plot it.

The local simulation method doesn't need to connect to an MQTT Broker, making it suitable for quickly testing software features.

### 8.2 Test MQTT features using a public broker

For public testing Broker，dor example：

```text
broker.hivemq.com
Port：1883
```

Step：

1. Broker address enter：`broker.hivemq.com`；
2. Port enter：`1883`；
3. Username and password left blank；
4. Topic enter：`warehouse/room1/telemetry`；
5. Click "Connect"；
6. After seeing the log indicate a successful connection, click 'Subscribe Topic'；
7. Click 'Start MQTT Simulated Publish'；
8. The software will publish the simulated data to the broker；
9.After the subscriber receives the data, it will display it and plot it.

### 8.3 Real device data

If you have a real MQTT device, you can have it publish data in the following format:

Topic：

```text
warehouse/room1/telemetry
```

Payload：

```json
{
  "temperature": 26.3,
  "humidity": 58.7,
  "voltage": 219.8,
  "status": "normal"
}
```

Then just enter the same Topic in the software and subscribe, and you'll be able to receive and display the device data.

## 9. Data Format Description

It's recommended to upload telemetry data in JSON format:

```json
{
  "temperature": 25.6,
  "humidity": 60.2,
  "voltage": 220.5,
  "status": "normal"
}
```

Field Description:

| Field Name | Type | Instructions |
|---|---|---|
| temperature | float | Temperature ℃ |
| humidity | float | humidity %RH |
| voltage | float | voltage V |
| status | string | status, for example: normal、warning |

If the Payload isn't JSON, but just a single value, for example:

```text
25.6
```

The software will, by default, treat this value as temperature data.

## 10. Output File Description

### 10.1 CSV data file

After clicking 'Save CSV', you can save the current collected data as a CSV file.

CSV field contain：

| field | Meaning |
|---|---|
| timestamp | Data Reception Time |
| topic | MQTT Topic |
| raw_payload | Original message content |
| temperature | Temperature |
| humidity | humidity |
| voltage | voltage |
| status | status |

### 10.2 PNG graph fiel

After clicking 'Save Chart,' you can save the current line chart as a PNG image.

The chart includes:

- Temperature Curve；
- Humidity Curve；
- Voltage Curve。

## 11. Command line testing method

If you just want to quickly test the data processing module, you can run:

```bash
python run_cli_demo.py
```

This script will automatically generate 10 simulated telemetry data entries, print them to the command line, and save them to:

```text
data/cli_demo_data.csv
```

## 12. Frequently Asked Questions

### 12.1 What should I do if it says paho-mqtt is not installed?

run：

```bash
pip install paho-mqtt
```

Or reinstall all the dependencies:

```bash
pip install -r requirements.txt
```

### 12.2 What should I do if the graphical interface won't open?

Make sure your current Python environment supports tkinter.

you can text：

```bash
python -m tkinter
```

If you can't open the test window, you'll need to reinstall Python with tkinter support.

### 12.3 What should I do if connecting to a public broker fails?

probably problems：

- The network can't access the external MQTT Broker;
- The company or campus network blocks port 1883;
- The broker is temporarily unavailable;
- The firewall is blocking the connection.

Solution:

- Switch to a different network environment;
- Use local simulation mode;
- Use the Mosquitto Broker installed on your computer;
- Check if the port and address are correct.

### 12.4 Why hasn't the curve changed?

Possible reasons include:

- No data received;
- The payload doesn't have temperature, humidity, or voltage fields;
- The data isn't numeric;
- Simulation data hasn't been started.

You can try clicking 'Start Local Simulation' first to check if the software itself is working fine.

### 12.5 What should be done if the Topic does not match when using real devices?

The MQTT subscription topic has to match the topic the device publishes.

For example, device release:

```text
warehouse/room1/telemetry
```

The software should also be subscribed to:

```text
warehouse/room1/telemetry
```

You can also subscribe using wildcards:

```text
warehouse/+/telemetry
```

## 13. Expansion direction

The current project is the basic version, and it can be expanded later:

1. Add database storage, like SQLite or MySQL;
2. Increase the alarm threshold setting;
3. Add management for multiple devices and multiple topics;
4. Add historical data queries;
5. Add a web visualization interface;
6. Increase user login permissions;
7. Add data report export;
8. Add device online status detection;
9. Add secure MQTT over TLS connection.

## 14. Project Conclution

This project focuses on warehouse/server room temperature and humidity monitoring as a specific application scenario, and has completed a basic version of MQTT telemetry software. The software supports data collection, data processing, data visualization, and data storage, with complete functionality but a simple implementation.
