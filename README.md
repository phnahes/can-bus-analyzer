# CAN Analyzer

[![Version](https://img.shields.io/badge/version-1.3.0-blue.svg)](CHANGELOG.md)
[![License](https://img.shields.io/badge/license-GPL--3.0-blue.svg)](LICENSE)

A comprehensive CAN bus analyzer with SLCAN support, protocol decoders, and real-time analysis. Built with Python and PyQt6. **Runs on macOS and Linux.**

---

## Table of Contents

- [Quick Start](#quick-start)
- [Screenshots](#screenshots)
- [Supported Operating Systems](#supported-operating-systems)
- [Requirements](#requirements)
- [Features](#features)
- [CAN FD](#can-fd)
- [Protocol Decoders](#protocol-decoders)
- [Project Structure](#project-structure)
- [Hardware Support](#hardware-support)
- [Advanced Features](#advanced-features)
- [Usability](#usability)
- [Configuration](#configuration)
- [Documentation](#documentation)
- [Tools & Utilities](#tools--utilities)
- [Troubleshooting](#troubleshooting)
- [Contributing](#contributing)
- [Changelog](#changelog)
- [License](#license)
- [Project Status](#project-status)
- [Technical Notes](#technical-notes)

---

## Quick Start

**macOS / Linux:**
```bash
./run.sh
```

Or run manually:
```bash
python -m venv venv
source venv/bin/activate  # macOS/Linux
pip install -r requirements.txt
python can_analyzer.py
```

---

## Screenshots

### Monitor & Tracer Modes
| | |
|:---:|:---:|
| ![Monitor Mode](docs/images/image1.png) | ![Tracer Mode](docs/images/image2.png) |
| *Monitor Mode - Grouped by ID* | *Tracer Mode - Chronological List* |

### Configuration & Tools
| | |
|:---:|:---:|
| ![CAN Bus Config](docs/images/image3.png) | ![Bit Viewer](docs/images/image4.png) |
| *Multi-CAN Bus Configuration* | *Bit Field Viewer* |
| ![Dual Device Connection](docs/images/image16.png) | |
| *Connected to Two CAN Devices Simultaneously* | |

### Split-Screen Monitor (Dual Channel View)
| | |
|:---:|:---:|
| ![Split with TX Panel](docs/images/image5.png) | ![Split Clean View](docs/images/image6.png) |
| *Split-Screen + Transmit Panel* | *Split-Screen (TX Hidden)* |
| ![Multi-CAN View](docs/images/image7.png) | ![Split Channel Selection](docs/images/image8.png) |
| *Multi-CAN Without Split* | *Split-Screen Channel Selection Dialog* |
| ![Split with Active TX](docs/images/image9.png) | ![Tracer Multi-CAN](docs/images/image10.png) |
| *Split-Screen + Active Transmission* | *Tracer Mode with Multi-CAN* |
| ![Multi-Channel Tracer](docs/images/image17.png) | |
| *Tracer Mode - Multiple Channels with Gateway Indicators* | |

### Linux CAN FD (SocketCAN)
| |
|:---:|
| ![Linux CAN FD with SocketCAN](docs/images/image18.png) |
| *Linux + SocketCAN: split-screen Monitor with 64-byte CAN FD frames and the FD/BRS columns* |

### CAN Gateway (Message Routing & Modification)
| | |
|:---:|:---:|
| ![Gateway Configuration](docs/images/image11.png) | ![Message Modification Editor](docs/images/image12.png) |
| *Gateway Basic Configuration* | *Bit-Level Message Modification* |
| ![Modified Message Result](docs/images/image13.png) | ![Gateway Visual Indicators](docs/images/image15.png) |
| *Original vs Modified Message Result* | *Gateway Action Indicators (🚫 blocked, ➡️ forwarded, ✏️ modified)* |

---

## Supported Operating Systems

| OS        | Status   | Notes |
|----------|----------|--------|
| **macOS**  | ✅ Supported | Use `/dev/cu.usbserial*` or `/dev/cu.usbmodem*`. (Packaged with **py2app**.) |
| **Linux**  | ✅ Supported | Use `/dev/ttyUSB*`, `/dev/ttyACM*`, or SocketCAN (`can0`, `vcan0`). (Packaged with **PyInstaller**.) |

- **PyQt6**, **python-can**, and **pyserial** are cross-platform.
- Device detection uses `pyserial` list_ports on all platforms.
- Serial (SLCAN) and SocketCAN interfaces are auto-detected from the channel name.

---

## Requirements

### Runtime Dependencies (included in packaged app)
- **Python 3.9+**
- **python-can** >= 4.3.1
- **pyserial** >= 3.5
- **PyQt6** >= 6.6.0

### System Requirements
- **macOS**: 10.14+ (for running from source) or any recent version (for .app bundle)
- **Linux**: Modern distribution with Python 3.9+ and Qt/GUI support

---

## Features

### Core Features

#### **Interface & Visualization**
- **Monitor Mode**: Groups messages by (ID, Channel, frame format) with counter
- **Tracer Mode**: Chronological list of all messages
- **Multi-CAN Support**: Work with multiple CAN buses simultaneously
- **Split-Screen Mode**: View messages from different channels side-by-side
- **Device scan**: Lists SocketCAN interfaces, SLCAN ports and gs_usb/candle channels with the detected driver

#### **Message Reception**
- Reception panel columns: ID (frame counter), Count, Channel, PID (CAN ID), DLC, Data, Period, ASCII, Comment, FD, BRS
- **Monitor Mode**: Groups by (PID, Channel, format), updating Count and Period (ms between messages) in place
- **Tracer Mode**: Chronological list with timestamps
- **High-rate safe display**: bounded per-tick updates, indexed monitor rows and a Tracer ring buffer (`max_tracer_rows`, default 20000) — the status bar counts every received frame and reports dropped ones if the RX queue saturates
- **Protocol Decoders**: Automatic decoding of FTCAN 2.0, OBD-II, and VAG BAP messages

#### **Message Transmission**
- Complete CAN message configuration
- Support for 11 and 29-bit IDs
- RTR (Remote Transmission Request)
- CAN FD frames up to 64 bytes, with optional BRS
- Configurable transmission period
- TX Mode: off, on, trigger
- Trigger ID and Trigger Data for conditional transmission
- Delete key support: select TX row(s) and press `Delete`/`Backspace` (macOS)

#### **CAN FD**
- Up to **64-byte payloads**, **BRS** and legal-length zero padding on the `gs_usb`/candle backend (macOS) and SocketCAN (Linux)
- **FD** and **BRS** columns in Monitor and Tracer; Monitor keeps Classical, FD and FD+BRS rows apart
- FD flags survive the transmit list, JSON/CSV logs, playback, gateway forwarding and load/save
- Per-bus **CAN FD** and **data bitrate** in Settings; on SocketCAN the kernel link state is authoritative
- Classical CAN continues to work on the same application and on an FD-configured bus

#### **Advanced Features**
- **Bit Field Viewer**: Detailed bit-by-bit visualization
- **Diff Mode (Monitor)**: Reduce noise by hiding repeats and/or highlighting data deltas (Diff is suspended in Tracer mode and **restored automatically** when you switch back to Monitor if it was enabled before)
- **Software Filters**: Message filtering by ID and data
- **Trigger-based TX**: Automatic transmission on received messages
- **Playback**: Reproduce recorded traces
- **CAN Gateway**: Bridge and filter messages between buses
- **Protocol Decoders**: FTCAN 2.0, OBD-II, and VAG BAP support

---

## CAN FD

CAN FD is supported end to end on the `gs_usb`/candle backend (macOS) and on
SocketCAN (Linux). Classical CAN 2.0B keeps working unchanged, including on
the same FD-configured bus.

| Capability | Detail |
|---|---|
| Frames | Up to 64 bytes, zero-padded to legal CAN FD lengths (e.g. 9 → 12) |
| Bit rate switch | Optional **BRS** per frame; the data phase uses the configured data bitrate |
| Transmit | **FD** checkbox, 64-byte hex payload and **BRS** in the transmit panel; saved with the transmit list |
| Receive | **FD** and **BRS** columns in Monitor and Tracer; Monitor groups by ID + interface + frame format |
| Logs & replay | `is_fd` / `bitrate_switch` preserved in JSON/CSV, playback, gateway and load/save |
| Backends | `gs_usb`/candle on macOS, SocketCAN on Linux; SLCAN FD is not wired yet |
| Data bitrates | 1/2/4/5/8 Mbit/s on SocketCAN, 1/4/5/8 on candle |

Enable it per bus in **Settings → CAN bus**: tick **CAN FD** and pick the
**Data bitrate**. On SocketCAN the app configures the link with
`dbitrate … fd on` (or shows the command), and if the kernel link is already
FD it opens the socket in FD mode even when the checkbox is off, so FD frames
are never silently dropped.

Validated on the [can-module USBCANFD DUAL](https://can-module.com/): 20,000
64-byte FD frames with BRS per data rate, with no lost or corrupted frames —
1/4/5/8 Mbit/s on macOS and 1/5 Mbit/s (plus 2 Mbit/s) on Linux SocketCAN.

---

## Protocol Decoders

The CAN Analyzer includes **modular protocol decoders** for automatic message interpretation:

### FTCAN 2.0 (FuelTech CAN Protocol)

**Description:** Proprietary protocol from FuelTech for ECUs and sensors.

**Features:**
- **Broadcast Protocol**: Automatic transmission; ECUs use 4 priority streams (Critical, High, Medium, Low)
- **29-bit Extended IDs**: Product ID, Data Field, Message ID
- **100+ Measures**: Lambda, RPM, TPS, MAP, temperatures, pressures, injection, ignition
- **Supported Devices**: WB-O2 Nano (wideband), FT500/FT600 ECUs, FTSwitchPanel (button/LED), EGT-8 (exhaust gas temperature)
- **Bitrate**: 1 Mbps (fixed) — required for FTCAN
- **Byte Order**: Big-endian; segmented ECU streams use reverse byte order during reassembly

**Interface — FTCAN Analyzer** (shortcut: **Ctrl+1** or Tools → FTCAN 2.0 Analyzer):
- **Live Measures** (first tab): Real-time sensor values; best for monitoring
- **Decoded Messages**: Full decoding of each frame; product-type filter and auto-scroll; may be slower under high message load
- **Diagnostics**: Stream statistics (per-priority message/measure counts, update rate) and device list

**Usability:** Open the FTCAN Analyzer only after connecting at 1 Mbps, or use Simulation mode. For high traffic, use the product filter (e.g. “O2 Sensors” or “ECUs”) to reduce clutter.

**Documentation:**
- [FTCAN Protocol & Decoder Documentation](docs/decoders/FTCAN.md) — Protocol, ECU streams, SwitchPanel, EGT-8, implementation
- [Official FuelTech Specification](https://files.fueltech.net/manuals/Protocol_FTCAN20_Public_R026.pdf)

**Tools:**
- `tools/ftcan/ftcan_simulator.py` — Message simulator for testing
- `tools/ftcan/ftcan_config_capture.py` — Configuration capture tool

---

### OBD-II (On-Board Diagnostics II)

**Description:** Standardized automotive diagnostic protocol (ISO 15765-4).

**Features:**
- **Request/Response Protocol**: Polling required for data access
- **11-bit Standard IDs**: 0x7DF (request), 0x7E8-0x7EF (responses)
- **60+ PIDs**: Engine, fuel, air intake, lambda/O2 sensors, advanced parameters
- **Services**: Current data, freeze frame, DTCs, vehicle info
- **Bitrate**: 500 kbps (most common) or 250 kbps
- **Byte Order**: Big-endian
- **Universal**: Works with all vehicles 1996+ (US/EU/Japan)

**Interface:**
- **OBD-II Monitor** (Ctrl+Shift+O): Dedicated UI for OBD-II diagnostics
  - PID Selection: Choose parameters to monitor
  - Quick Presets: Basic, Extended, Lambda, Fuel
  - Automatic Polling: Configurable interval (100ms-10s)
  - Live Values: Real-time data display
  - DTC Reading: Read and decode diagnostic trouble codes
  - VIN Detection: Request VIN (Service 09 PID 02, ISO-TP) and display it in the header
  - Raw Messages: Request/response log
  - Statistics: Success rate, response time

**Documentation:**
- [OBD-II Protocol Documentation](docs/decoders/OBD2.md) - Complete technical specification
- [ISO 15765-4 Standard](https://www.iso.org/standard/66574.html)
- [SAE J1979 Standard](https://www.sae.org/standards/content/j1979_201702/)
- [Wikipedia: OBD-II PIDs](https://en.wikipedia.org/wiki/OBD-II_PIDs)

**Tools:**
- `tools/general/obd2_poller.py` - CLI polling tool
- `tools/arduino/arduino_obd2_ecu_simulator.ino` - Arduino ECU simulator

---

### VAG BAP (Bedien- und Anzeigeprotokoll)

**Description:** Volkswagen Group's bidirectional communication protocol for control units and display units.

**Features:**
- **Bidirectional Protocol**: Two-way communication between FSG (Function Control Unit) and ASG (Display Control Unit)
- **Multi-Frame Support**: Messages up to 4095 bytes across multiple CAN frames
- **Parallel Streams**: Up to 4 simultaneous streams per CAN ID
- **Event-Driven**: Reduces bus load vs constant polling
- **Platform Flexibility**: Works with both 11-bit and 29-bit CAN IDs
- **Logical Addressing**: LSG (Logical Service Group) and FCT (Function ID) for routing

**Interface — VAG BAP Analyzer** (shortcut: **Ctrl+3** or Tools → VAG BAP Analyzer):
- **Reassembled Messages**: Complete multi-frame payloads with header parsing (opcode/lsg/fct)
- **Raw Frames**: Individual CAN frames (start/continuation) with progress indicators
- **Visual Grouping**: Link raw frames to their reassembled packets
- **Detection Modes**: Conservative (multi-frame only) or Aggressive (includes single-frame)
- **Export/Import**: Save/load captures as JSON for offline analysis
- **Replay**: Resend captured packets with optional timing preservation

**Usability:** 
- Open the BAP Analyzer to capture and analyze BAP traffic in real-time
- Use filters (CAN ID, LSG, Source) to focus on specific conversations
- Export captures for offline analysis or sharing
- Replay packets to reproduce captured behavior

**Documentation:**
- [VAG BAP Protocol & Decoder Documentation](docs/decoders/BAP.md) — Protocol structure, multi-frame reassembly, implementation details

**References:**
- [norly/revag-bap](https://github.com/norly/revag-bap) — C implementation (GPLv2)
- [tmbinc/kisim](https://github.com/tmbinc/kisim) — Python implementation (BSD-3)
- [MIGINC/BAP_RE](https://github.com/MIGINC/BAP_RE) — Reverse engineering documentation
- [e-golf-comfort-can](https://github.com/thomasakarlsen/e-golf-comfort-can) — Protocol explanation

---

### Protocol Decoder Manager

**Access:** Tools → Protocol Decoders → Manage Decoders (Ctrl+Shift+D)

**Features:**
- Enable/disable decoders independently
- View decoding statistics (decoded/failed messages)
- Configure decoder priority
- Reset statistics

**Automatic Decoding:**
- Messages are automatically identified and decoded when decoders are active
- Decoded information appears in tooltips and dedicated interfaces
- Multiple decoders can be active simultaneously

---

## Project Structure

```
can-bus-analyzer/
├── can_analyzer.py             # Application entry point (run this to start the app)
├── can_analyzer.spec           # PyInstaller spec for Linux builds
├── setup.py                    # py2app configuration for macOS builds
├── requirements.txt            # Runtime Python dependencies (included in packaged app)
├── requirements-dev.txt        # Build and dev dependencies (py2app, PyInstaller, Pillow)
├── run.sh                      # Quick start: creates venv, installs deps, runs the app
├── LICENSE                     # GNU GPL v3.0 (see License section)
├── config.json                 # Saved settings (created at first run)
├── icon.icns / icon.ico        # App icons (macOS / Linux); generated from icon.png via extras
├── docs/                       # Documentation
│   ├── images/                 # Screenshots and app images (used in README)
│   ├── BUILD.md                # Packaging and standalone build instructions
│   ├── INTERNATIONALIZATION.md # Adding and editing translations
│   ├── RELEASE_MANUAL.md       # How to create a release manually on GitHub
│   ├── TOOLS.md                # Overview of tools and scripts
│   ├── ftcan/                  # FTCAN protocol documentation
│   │   └── README.md           # Complete FTCAN 2.0 specification
│   └── decoders/               # Protocol decoder documentation
│       ├── FTCAN.md            # FTCAN decoder implementation details
│       └── OBD2.md             # OBD-II decoder implementation details
├── extras/                     # Build and icon helper scripts (run from project root)
│   ├── build.sh                # Build standalone app (macOS or Linux)
│   └── create_icon.sh          # Generate icon.icns / icon.ico from a PNG
├── tools/                      # Testing and utility scripts
│   ├── README.md               # Overview of all tools
│   ├── general/                # General CAN tools
│   │   ├── README.md           # Documentation for general tools
│   │   ├── send_can_message.py # Send CAN messages via command line
│   │   ├── stress_candle.py    # gs_usb/CAN FD loopback stress test
│   │   ├── baudrate_detect.py  # Auto-detect CAN baudrate
│   │   └── obd2_poller.py      # OBD-II polling tool
│   ├── arduino/                # Arduino examples and simulators
│   │   ├── README.md           # Arduino tools documentation
│   │   ├── arduino_msg_generator.ino # CAN message generator
│   │   ├── arduino_msg_receiver.ino  # CAN message receiver
│   │   └── arduino_obd2_ecu_simulator.ino # OBD-II ECU simulator
│   └── ftcan/                  # FTCAN-specific tools
│       ├── README.md           # FTCAN tools documentation
│       ├── ftcan_simulator.py  # FTCAN message simulator
│       └── ftcan_config_capture.py # Configuration capture tool
├── src/                        # Application source code
│   ├── __init__.py
│   ├── main_window.py          # Main window, reception/transmission UI, modes (orchestrator)
│   ├── storage_paths.py        # Default save paths and QFileDialog initial paths
│   ├── version_checker.py      # Optional GitHub release compare for update notifications
│   ├── models.py               # Data models (CANMessage, CANFilter, TransmitMessage, etc.)
│   ├── dialogs.py              # General dialogs: Settings, Filters, Triggers, Bit Field Viewer
│   ├── dialogs_ftcan.py        # FTCAN Analyzer dialog (Live Measures, Decoded Messages, Diagnostics)
│   ├── dialogs_obd2.py         # OBD-II Monitor dialog
│   ├── file_operations.py      # Save/load logs and transmit lists (JSON, CSV, TRC)
│   ├── logger.py               # Logging to files and UI
│   ├── i18n.py                 # Internationalization (EN, PT, ES, DE, FR)
│   ├── utils.py                # Helpers (formatting, filtering)
│   ├── can_interface.py        # CAN bus connection and message send/receive
│   ├── can_bus_manager.py      # Multi-CAN bus management
│   ├── candle_backend.py       # gs_usb / candleLight channel discovery
│   ├── candle_session.py       # Shared CandleBus + per-channel multiplexing
│   ├── config_manager.py       # Configuration file management
│   ├── protocol_decoder.py     # Protocol decoder base class
│   ├── theme.py                # UI theme management
│   ├── usb_device_monitor.py   # USB/serial device detection
│   ├── config/                 # Centralized configuration
│   │   ├── app_info.py         # APP_NAME, GitHub repo / release URLs
│   │   ├── shortcuts.py       # Keyboard shortcuts (platform-aware)
│   │   └── ...
│   ├── handlers/               # Business logic (connection, playback, filters, gateway, etc.)
│   │   ├── connection_manager.py
│   │   ├── playback_handler.py
│   │   ├── recording_handler.py
│   │   ├── filter_manager.py
│   │   ├── dialog_manager.py
│   │   ├── ui_state_manager.py
│   │   ├── gateway_manager.py
│   │   ├── transmit_handler.py
│   │   ├── file_handler.py
│   │   └── ...
│   ├── ui/                     # Reusable UI components
│   │   ├── menu_bar.py         # Menu bar builder
│   │   ├── about_menu.py       # About dialog (version, license, repository link)
│   │   ├── table_helpers.py    # Table formatting helpers
│   │   ├── receive_table.py    # Receive table component
│   │   └── ...
│   └── decoders/               # Protocol decoders
│       ├── __init__.py
│       ├── base.py             # Decoder base and manager
│       ├── decoder_ftcan.py    # FTCAN core (streams, measures, SwitchPanel, EGT-8)
│       ├── adapter_ftcan.py    # FTCAN protocol adapter
│       ├── decoder_obd2.py     # OBD-II core decoder
│       └── adapter_obd2.py     # OBD-II protocol adapter
└── logs/                       # Application log files (created at runtime)
```

---

## Hardware Support

### Supported CAN Adapters

- USB-CAN adapters (via python-can SLCAN)
- gs_usb / candleLight adapters (candleLight, CANnectivity, CANable 2.x) via
  `python-can-candle` — no kernel driver needed on macOS
- Serial CAN adapters (via pyserial)
- SocketCAN (Linux)
- Virtual CAN (vcan) for testing

### Tested and recommended boards

A reference list of commercial adapters that work with the application, with
the connection each one uses. The USBCANFD DUAL, USBtin and the Arduino +
MCP2515 sketch were validated here on real hardware; the others use a backend
the app speaks (SLCAN, `gs_usb`/candle or SocketCAN). Boards not listed here
work the same way; for software-only testing, use a virtual CAN interface
(`vcan`).

| Adapter | Connection | CAN FD |
|---------|------------|:------:|
| **can-module USBCANFD DUAL** (STM32G473) — [can-module.com](https://can-module.com/) | `gs_usb`/candle on macOS, SocketCAN on Linux | ✅ up to 8 Mbit/s with BRS |
| **USBtin** — [fischl.de/usbtin](https://www.fischl.de/usbtin/) | SLCAN over USB CDC | — |
| **CANable 1.x / 2.x** — [canable.io](https://canable.io/) | `gs_usb`/candle or SLCAN firmware | 2.x with candleLight 2.5 |
| **LAWICEL CANUSB** — [canusb.com](https://www.canusb.com/) | SLCAN over USB serial | — |
| **Arduino + MCP2515** | SLCAN, sketch in [`tools/arduino`](tools/arduino/README.md) | — |
| **Raspberry Pi / Linux SBC** (MCP2515, SPI or native CAN) | SocketCAN (`canN`) | Depends on the controller |
| **Other commercial SLCAN / `gs_usb` adapters** | SLCAN over USB serial or `gs_usb`/candle | Depends on the firmware |

The **USBCANFD DUAL** was donated by
[can-module.com](https://can-module.com/) for the gs_usb / CAN FD work (listed
at US$25 at the time of writing) and is the board behind the macOS and Linux
validation: dual channel, 64-byte FD frames with BRS, 20,000 frames per data
rate with **0 lost and 0 corrupted**. It ships with candleLight 2.5 /
CANnectivity FD / SLCAN 2.5 firmware, so it appears as `canN` on Linux and as
`<serial>:<index>` on macOS. See the gs_usb section below for setup and the
2 Mbit/s firmware caveat. Thanks to the can-module team for the hardware.

Other boards speaking the same protocols work the same way. If you have a
commercial adapter that is not listed, open an issue with the VID:PID and
firmware and we will add it once it is confirmed.

### USB / Serial Device Detection (Cross-Platform)

The application includes **automatic device detection** on all supported OSes:

- **Scan Devices** in Settings: Opens device selection dialog
- **Auto-detection**: Monitors USB/serial connections in real-time
- **Hot-swap support**: Automatically disconnects if device is removed
- **Simulation Mode**: Test without hardware

**Device paths by OS:**

| OS      | Serial (SLCAN) examples      | SocketCAN |
|---------|------------------------------|-----------|
| **macOS**  | `/dev/cu.usbserial*`, `/dev/cu.usbmodem*` | — |
| **Linux**  | `/dev/ttyUSB0`, `/dev/ttyACM0`           | `can0`, `vcan0` |

### gs_usb / candleLight adapters (macOS)

Adapters running candleLight, CANnectivity or CANable 2.x firmware speak the
`gs_usb` protocol. On Linux the kernel driver exposes them as `canN`; on macOS
there is no such driver (and Windows is not packaged yet), so the app talks to
the adapter directly through python-can's `candle` backend
(`python-can-candle`, installed with the requirements).

Press **Scan Devices** and each channel appears as `<serial>:<index>` (for
example `ABC123:0`). Select it, set the **Nominal bitrate** (shown as
**Baudrate** for classical CAN), and **Connect**. No serial port is created, so
the adapter does not show up under `/dev/cu.*`. The Settings dialog shows the
detected driver under the device (`gs_usb / candleLight`) and disables the
serial-only fields (COM Baudrate, RTS HS).

On Linux these adapters are listed only as their SocketCAN interface (`canN`):
the kernel driver claims the USB device, so the direct USB path cannot open it.
*macOS* is the platform where the app talks to the adapter directly; Windows is
not packaged yet.

CAN FD is enabled per bus with **CAN FD** plus a **Data bitrate**. The presets
are driver-aware: SocketCAN offers **1/2/4/5/8 Mbit/s**, while the native
gs_usb/candle backend keeps **1/4/5/8 Mbit/s**. This setting is honored by the
candle and SocketCAN backends; SLCAN FD still needs a `BitTimingFd` and is not
wired yet. In the transmit panel, tick **FD** and type the payload in the hex
field (up to 64 bytes); **BRS** enables the data-phase bitrate switch. Payloads
are zero-padded to the next legal CAN FD length (e.g. 9 bytes → 12). Monitor
and Tracer show separate **FD** and **BRS** columns, so an FD frame is
identifiable even with 8 bytes or without BRS.

Both channels of a dual adapter can be used at the same time (for example
CAN1 on channel 0 and CAN2 on channel 1, or a gateway between them): the app
opens the USB device once and multiplexes the channels internally.

On the CANable 2.5 firmware used for validation with the **candle backend on
macOS**, 1, 4, 5 and 8 Mbit/s data phases ran clean. **2 Mbit/s produced bit
errors and rebooted the adapter** (FW 38.3.4), so candle keeps 1/4/5/8. On
**Linux the kernel owns the FD timing** and 2 Mbit/s completed 20,000 frames
with 0 lost and 0 errors, so SocketCAN offers 1/2/4/5/8.

### SocketCAN on Linux (interface state)

SocketCAN bit timing belongs to the kernel, not to the application: python-can
silently ignores `bitrate` for this backend. On macOS/SLCAN the bitrate and
listen-only flag *are* sent to the adapter, so the setting works as shown in
the UI.

On Linux the app therefore:

- lists the real interfaces (`ip -j -d link show type can`) when you press
  **Scan Devices**, including their state and current bitrates;
- **checks** the link on connect and, if it is down, shows the exact command:
  ```bash
  sudo ip link set dev can2 up type can bitrate 500000
  ```
  with a copy button and an opt-in **Bring up now** (runs through `pkexec`, so
  you get the normal desktop authorization prompt — the app never runs sudo
  silently);
- with **Bring interface up on connect** enabled per bus, it configures and
  brings the link up for you;
- reports the bitrate the kernel is really using in the status bar
  (`500k→1000k` when they differ).

CAN FD on SocketCAN is configured on the link:

```bash
sudo ip link set dev can0 up type can bitrate 500000 dbitrate 5000000 fd on
```

With **CAN FD** enabled, the app includes `dbitrate ... fd on` when it brings
the interface up (or shows that command), and opens the socket in FD mode.
Received FD frames (up to 64 bytes) are displayed by the monitor and tracer,
and the transmit panel can send 64-byte FD frames with optional BRS.

The kernel link is authoritative for FD: if `can0` is already configured as FD
but **CAN FD** is not ticked for that bus, the app still opens the socket in FD
mode so FD frames are not silently dropped (it logs a notice). Ticking **CAN FD**
on a classical link is either fixed on bring-up (when **Bring interface up on
connect** is enabled) or reported as an error with the command that would fix it.

### Connection Settings

Configure in **Settings** dialog (Ctrl+,):

**Device Configuration:**
- **CAN Device**: Select your adapter (e.g., `/dev/tty.usbserial`, `can0`)
- **COM Baudrate**: Serial communication speed (default: 115200 bps). SLCAN only; disabled for SocketCAN and gs_usb/candle
- **CAN Baudrate**: CAN bus speed (125K, 250K, 500K, 1M). With **CAN FD** ticked the label becomes **Nominal bitrate**, and the FD **Data bitrate** is configured separately (driver-aware presets: 1/2/4/5/8 Mbit/s on SocketCAN, 1/4/5/8 on the native candle backend)

**Operating Modes:**
- **Normal Mode**: Receive and Transmit messages
- **Listen Only**: Receive-only mode (no ACK); transmissions to that bus are refused by the application
- **Simulation Mode**: Use simulated data instead of real hardware

---

## Advanced Features

### **Bit Field Viewer**

Inspect a received CAN message byte-by-byte and bit-by-bit. For each byte you see its value in hex and decimal, and each of the 8 bits (0 or 1) with color highlighting. You can attach custom labels to bits (e.g. "Engine ON", "Brake") and save/load them to JSON for documentation or decoding. Open it from the reception table context menu (right-click a message → Bit Field Viewer).

### **Software Filters**

Reduce clutter by showing only the messages you care about. Filters can be by **CAN ID** (whitelist or blacklist, with ranges like `0x300-0x310`) and by **data content** (byte index, value, and mask in hex). Enable/disable filters and configure them in **Filters** (Ctrl+F). Filtering is applied in real time to the reception panel.

### **Trigger-based TX**

Automatically send a CAN message when a specific message is received. You define a **trigger** (ID and optional data pattern); when a matching message appears on the bus, the app sends a configured **response message** (ID and data). Useful for automated replies, testing, or simulating ECUs. Configure in **Triggers** (Ctrl+G) and enable "Trigger-based Transmission".

### **Playback**

Replay previously recorded traffic back onto the bus. In **Tracer** mode, use **Record** to capture messages; then **Play All** or **Play Selected** sends them with the same timing. Requires an active connection. Use it to reproduce scenarios, test other nodes, or repeat a sequence without manual retyping.

### **CAN Gateway** 🌉

Bridge and filter messages between multiple CAN buses with intelligent routing and real-time control. The Gateway feature allows you to:

**Core Features:**
- **Bidirectional Routes**: Configure message flow in both directions (CAN1↔CAN2) with automatic loop prevention
- **Static Blocking**: Block specific message IDs from being forwarded
- **Dynamic Blocking**: Automatically cycle through ID ranges, blocking each for a specified period
- **Message Modification**: Modify message IDs and data bytes as they pass through
- **Directional Rules**: Apply different rules based on route direction
- **Visual Indicators**: Real-time feedback showing gateway actions (🚫 blocked, ➡️ forwarded, ✏️ modified, 🔄 loop prevented)
- **Loop Prevention**: Automatic detection and prevention of infinite message loops
- **Statistics**: Track forwarded, blocked, modified, and loop-prevented messages in real-time
- **Configuration Save/Load**: Save gateway setups as JSON files for reuse

**How to Use:**

1. Configure at least 2 CAN buses in Settings
2. Open **Tools → Gateway** (Ctrl+Shift+W)
3. Click **"⇄ Add Bidirectional"** for quick bidirectional setup
4. Enable **"Enable Gateway"** and **"Enable loop prevention"** (recommended)
5. Add blocking rules or modification rules as needed
6. Monitor statistics and visual indicators to verify operation

**Visual Indicators in UI:**
- `CAN1 🚫` - Message blocked (not forwarded)
- `CAN1 ➡️` - Message forwarded to destination
- `CAN1 ✏️` - Message modified before forwarding
- `CAN1 🔄` - Loop detected and prevented

**Important**: All received messages **always appear in the UI**, regardless of gateway actions. The gateway only controls forwarding, not display.

**Use Cases:**
- Bridge two isolated CAN networks with selective filtering
- Test ECU behavior by blocking specific messages
- Simulate automotive gateway ECUs
- Protocol translation between networks
- Debug multi-network vehicle architectures
- Test network resilience by blocking messages dynamically

**Documentation:** See [docs/GATEWAY.md](docs/GATEWAY.md) for complete gateway documentation

### **Split-Screen Monitor**

View messages from different CAN channels simultaneously in a split-screen layout.

**How to Use:**

1. Configure at least 2 CAN buses in Settings
2. Enable **View → Split-Screen Mode** (Ctrl+D)
3. Select which channel to display in each panel (left/right)
4. Messages are automatically filtered by channel

**Benefits:**
- Compare message traffic between two networks
- Monitor gateway operation in real-time
- Analyze timing differences between channels
- Simplify multi-network debugging

### **Multi-CAN Support**

Work with multiple CAN buses simultaneously. Configure up to multiple CAN interfaces (e.g., two USB adapters, or one adapter with multiple channels) and monitor/transmit on all of them at once.

#### **Configuration**

1. Open **Settings** (Ctrl+,)
2. Navigate to **Multi-CAN Configuration** section
3. For each CAN bus:
   - **Name**: Identifier for the bus (e.g., "CAN1", "CAN2", "Engine", "Body")
   - **Device**: Physical device path (e.g., `/dev/ttyUSB0`, `can0`, `/dev/cu.usbserial-1`, or a gs_usb channel such as `ABC123:0`)
   - **Baudrate / Nominal bitrate**: CAN bus speed (125k, 250k, 500k, 1000k, or custom). The label changes to **Nominal bitrate** when **CAN FD** is ticked. On SocketCAN this is set by the kernel: the app reads the real value back and shows it in the status bar
   - **CAN FD + Data bitrate**: FD frames with up to 64 bytes and optional BRS; the data phase uses driver-aware presets (1/2/4/5/8 Mbit/s on SocketCAN, 1/4/5/8 on candle)
   - **Listen Only**: Enable for passive monitoring (no ACK, no transmission). For a two-channel loopback with no other node, leave **both** channels in Normal mode — Listen Only does not ACK and the transmitter will go bus-off
   - **Bring interface up on connect**: (SocketCAN, opt-in) configure and bring the link up with `pkexec` when connecting
   - **COM Baudrate**: Serial port speed for SLCAN adapters (115200, 230400, etc.); disabled automatically for SocketCAN and gs_usb/candle
   - **RTS HS**: Hardware handshake for serial adapters; disabled automatically for non-serial interfaces
4. Click **Add CAN** to add more buses
5. Use **Scan Devices** to auto-detect available devices
6. Click **OK** to save

#### **Interface Auto-Detection**

The application automatically detects the interface type based on the device name:
- **SocketCAN**: any `can*` or `vcan*` channel (e.g. `can0`, `can2`, `vcan0`) → uses `socketcan` interface
- **SLCAN**: `/dev/ttyUSB*`, `/dev/cu.usbserial*`, `COM*` → uses `slcan` interface

#### **Usage**

**Monitor/Tracer:**
- Messages from all connected buses appear in the reception table
- **Channel** column shows which bus received each message (CAN1, CAN2, etc.)
- Messages are grouped by **(ID, Channel)** in Monitor mode
- Each (ID, Channel) combination has independent counters and period tracking

**Transmit:**
- Select target **Channel** from dropdown in TX panel
- Send messages to specific bus or broadcast to all
- TX list saves the channel for each message

**Status Bar:**
- Shows detailed status for each channel:
  - **Real mode**: `CAN1: ✓ 500k | CAN2: ✓ 250k` (✓ = connected, ✗ = failed)
  - **Simulation mode**: `CAN1: SIM 500k | CAN2: SIM 250k`
- Device info shows mapping: `CAN1→/dev/ttyUSB0 | CAN2→can0`

#### **Use Cases**

- **Multi-network vehicles**: Monitor engine CAN and body CAN simultaneously
- **Gateway testing**: Send on one bus, verify on another
- **Dual-adapter setups**: Use two USB-CAN adapters for isolated testing
- **Channel comparison**: Compare same ID on different buses
- **Protocol mixing**: FTCAN on one bus, OBD-II on another

---

## Usability

Tips for day-to-day use and common workflows.

### General

- **Connect before protocol tools:** For **FTCAN Analyzer**, connect to the bus first (or enable Simulation mode). FTCAN requires **1 Mbps**; if no bus is at 1 Mbps, the analyzer will show a clear message.
- **Simulation mode:** In **Settings** → **CAN Bus Settings**, enable “Simulation Mode” to run without hardware. Useful for learning the UI, testing filters/triggers, and trying decoders.
- **Multi-CAN:** To use **Gateway** or **Split-Screen**, configure at least two CAN buses in **Settings** and connect.
- **Save dialogs:** Save/load dialogs open under a default folder (see [Configuration](#configuration)). You can set a custom base directory in **Settings** → **General Settings** → **Save Directory**.
- **Updates:** In **General Settings**, you can enable or disable **Check for updates on startup** (compares your app version to the latest release on GitHub; optional notification if a newer version exists).
- **Transmit panel:** **General Settings** lets you choose whether the TX panel is shown or hidden when the app starts (the toolbar button still toggles it at any time).

### FTCAN Analyzer

- **Live Measures** is the first tab: use it for real-time sensor values (lambda, RPM, etc.).
- **Decoded Messages** can be slower under very high message rates; a note appears next to “Auto-Decode”. Use the **product type filter** (e.g. “O2 Sensors”, “ECUs”) to reduce rows and improve responsiveness.
- **Auto-scroll** in Decoded Messages can be turned on/off; status (cache, workers) is shown at the bottom-left of the dialog.
- **Diagnostics** tab shows stream statistics (messages/measures per priority) and devices.

### Keyboard Shortcuts (Platform)

- On **macOS**, the shortcut modifier is **Command (⌘)** for the actions in the table (the app uses Qt’s “Ctrl” for both Command on macOS and Control on Windows/Linux).
- Shortcuts are centralized in `src/config/shortcuts.py` and can be adjusted there.

### Saving and Loading

- **Receive:** Save/Load Monitor or Tracer log (JSON, CSV, or trace format) from the File menu or toolbar. JSON and CSV preserve the CAN FD/BRS flags; the ASC-like trace export is classical-only. JSON logs are written with one message per line (still a single valid JSON document), which keeps diffs/grep readable; fully-indented logs saved by older versions still load unchanged
- **Transmit:** Save/Load the transmit list (JSON) to reuse message sets.
- **Default folders:** Open/save dialogs start in per-feature subfolders under `~/CAN Analyzer/saves/` (or under your custom **Save Directory** in Settings). See [Configuration](#configuration).
- **Settings** (including multi-CAN, theme, saves path, and startup options) are stored in `config.json` and persist between runs.

---

## Configuration

### Configuration File

Settings are **automatically saved** to `config.json` in the application directory and persist across sessions:

**Location:** `./config.json`

**Settings dialog** is split into **General Settings** (language, theme, default save folder, update check, TX panel on startup) and **CAN Bus Settings** (simulation mode, multi-CAN, performance limits).

**Performance limits** (CAN Bus tab) exist because a bus can be faster than the screen:

| Key | Default | Meaning |
|-----|---------|---------|
| `max_tracer_rows` | `20000` | Tracer rows kept on screen. Oldest rows are dropped when the limit is reached; `0` = unlimited. Saving/exporting still uses every received frame. |
| `rx_queue_size` | `50000` | Frames buffered while the UI catches up. When full, new frames are dropped and counted as `Dropped` in the status bar. |

**Default save folders:** Unless you set **Save Directory** (key `saves_base_dir`), the app uses subfolders under `~/CAN Analyzer/saves/` — for example `traces/`, `monitor/`, `tx/`, and feature-specific folders for exports (Gateway, FTCAN, OBD-II, BAP, Bit Field, etc.). An empty `saves_base_dir` means “use the default root” (`~/CAN Analyzer/saves`).

**Format:**
```json
{
  "language": "en",
  "theme": "system",
  "saves_base_dir": "",
  "check_updates_on_startup": true,
  "show_tx_panel_on_startup": true,
  "timestamp": true,
  "simulation_mode": false,
  "max_tracer_rows": 20000,
  "rx_queue_size": 50000,
  "can_buses": [
    {
      "name": "CAN1",
      "channel": "/dev/ttyUSB0",
      "baudrate": 500000,
      "interface": "slcan",
      "listen_only": false,
      "com_baudrate": "115200 bit/s",
      "rts_hs": false
    },
    {
      "name": "CAN2",
      "channel": "can0",
      "baudrate": 250000,
      "interface": "socketcan",
      "listen_only": true,
      "bring_up": true
    }
  ]
}
```

**Legacy single-CAN format** is still supported for backward compatibility:
```json
{
  "language": "en",
  "baudrate": 500000,
  "channel": "can0",
  "listen_only": true
}
```

**Manual editing:**
You can manually edit `config.json` if needed (application must be closed).

### Keyboard Shortcuts

On **macOS**, the modifier is shown and works as **Command (⌘)**. Shortcuts are centralized in `src/config/shortcuts.py` and can be adjusted there.

| Action | Shortcut |
|--------|----------|
| Connect | `Ctrl+O` |
| Reset | `Ctrl+R` |
| Save Receive Log | `Ctrl+Shift+M` |
| Load Receive Log | `Ctrl+Alt+M` |
| Save Tracer Log | `Ctrl+S` |
| Load Tracer Log | `Ctrl+Alt+L` |
| Save Transmit List | `Ctrl+Shift+S` |
| Load Transmit List | `Ctrl+Alt+T` |
| Clear Receive | `Ctrl+K` |
| Tracer Mode | `Ctrl+T` |
| Filters | `Ctrl+F` |
| Triggers | `Ctrl+Alt+G` |
| **Diff Mode Settings** | `Ctrl+D` |
| **Gateway** | `Ctrl+Shift+W` |
| Split-Screen Mode | `Ctrl+Alt+D` |
| **FTCAN Analyzer** | `Ctrl+1` |
| **OBD-II Monitor** | `Ctrl+2` |
| **VAG BAP Analyzer** | `Ctrl+3` |
| **Decoder Manager** | `Ctrl+Shift+D` |
| Close Active Dialog | `Ctrl+W` |
| Settings | `Ctrl+,` |
| Exit | `Ctrl+Q` |

---

## Documentation

### Main Documentation

| Document | Description |
|----------|-------------|
| [docs/BUILD.md](docs/BUILD.md) | Packaging and standalone build (py2app, PyInstaller, icons) |
| [docs/GATEWAY.md](docs/GATEWAY.md) | **CAN Gateway** — Complete documentation: bidirectional routes, blocking, modification, loop prevention |
| [docs/INTERNATIONALIZATION.md](docs/INTERNATIONALIZATION.md) | Internationalization (i18n): adding and editing translations |
| [docs/MONITOR_AND_PLAYBACK.md](docs/MONITOR_AND_PLAYBACK.md) | **Monitor & Tracer** — FD/BRS columns, Monitor grouping, split-screen, playback, 20k test trace |
| [docs/RELEASE_MANUAL.md](docs/RELEASE_MANUAL.md) | How to create a release manually on GitHub |
| [docs/TESTING.md](docs/TESTING.md) | Test suite: headless Qt, virtual CAN, scaling guards, load benchmark |
| [docs/TOOLS.md](docs/TOOLS.md) | Overview of tools and scripts in the repository |

### Protocol Documentation

| Document | Description |
|----------|-------------|
| [docs/decoders/FTCAN.md](docs/decoders/FTCAN.md) | **FTCAN 2.0** — Protocol, ECU 4-stream broadcast, SwitchPanel, EGT-8, decoder implementation |
| [docs/decoders/OBD2.md](docs/decoders/OBD2.md) | **OBD-II Protocol** — Complete technical specification |
| [docs/decoders/BAP.md](docs/decoders/BAP.md) | **VAG BAP** — Protocol structure, multi-frame reassembly, implementation details |

### Tools Documentation

| Document | Description |
|----------|-------------|
| [tools/README.md](tools/README.md) | Overview of all testing and utility tools |
| [tools/general/README.md](tools/general/README.md) | General CAN tools (send, baudrate detect, OBD-II poller) |
| [tools/arduino/README.md](tools/arduino/README.md) | Arduino examples and simulators (CAN, OBD-II) |
| [tools/ftcan/README.md](tools/ftcan/README.md) | FTCAN-specific tools (simulator, config capture) |

---

## Tools & Utilities

### General CAN Tools

**Location:** `tools/general/`

- **send_can_message.py** - Send CAN messages via command line
- **baudrate_detect.py** - Auto-detect CAN baudrate (trial and error)
- **obd2_poller.py** - OBD-II polling tool with interactive PID selection

**Documentation:** [tools/general/README.md](tools/general/README.md)

### Arduino Tools

**Location:** `tools/arduino/`

- **arduino_msg_generator.ino** - CAN message generator (MCP2515)
- **arduino_msg_receiver.ino** - CAN message receiver (MCP2515)
- **arduino_obd2_ecu_simulator.ino** - OBD-II ECU simulator with animated data

**Documentation:** [tools/arduino/README.md](tools/arduino/README.md)

### FTCAN Tools

**Location:** `tools/ftcan/`

- **ftcan_simulator.py** - FTCAN message simulator (WB-O2 Nano, ECU)
- **ftcan_config_capture.py** - Capture and replay configuration commands

**Documentation:** [tools/ftcan/README.md](tools/ftcan/README.md)

---

## Troubleshooting

### Application won't start

When running from source, verify the environment:

```bash
# Check Python version
python3 --version  # Should be 3.9+

# Recreate virtual environment
rm -rf venv
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### CAN adapter not detected

1. Check device connection: `ls /dev/tty.*`
2. Verify permissions: `sudo chmod 666 /dev/tty.usbserial*`
3. Try simulation mode (no hardware needed)

### Language not changing

1. Ensure you selected language in Settings
2. **Restart the application** (required for full effect)
3. Check logs for errors: `grep "language\|idioma" logs/*.log`

### Messages not appearing

1. Check connection status (should show "Connected")
2. Verify CAN baudrate matches your network
3. Check software filters (disable if enabled)
4. Try clearing and reconnecting

### Protocol Decoder Issues

**FTCAN not decoding:**
1. Verify baudrate is exactly **1 Mbps** (required for FTCAN)
2. Connect to the bus before opening FTCAN Analyzer, or use Simulation mode
3. Check that FTCAN decoder is enabled (Decoder Manager: Ctrl+Shift+D)
4. Open FTCAN Analyzer (Ctrl+1) and check the **Diagnostics** tab for stream/device info
5. Ensure messages use 29-bit Extended IDs

**FTCAN Decoded Messages tab slow:**
- At high message rates the Decoded Messages tab can be slower; use the **product type filter** (e.g. O2 Sensors, ECUs) to reduce rows. Prefer the **Live Measures** tab for real-time values.

**OBD-II not responding:**
1. Verify baudrate is 500 kbps (or 250 kbps)
2. Turn vehicle ignition to ON position
3. Check that OBD-II decoder is enabled (Ctrl+Shift+D)
4. Open OBD-II Monitor (Ctrl+Shift+O) and try "Check Available PIDs"
5. Increase polling interval to 500-1000ms

---

## Contributing

Contributions are welcome! Here's how you can help:

### Adding Translations

1. Edit `src/i18n.py`
2. Add your language to `LANGUAGES`
3. Translate all keys in `TRANSLATIONS`
4. Test thoroughly
5. Submit PR

### Reporting Bugs

1. Check existing issues
2. Provide detailed description
3. Include log files (`logs/`)
4. Specify OS version and Python version

### Feature Requests

1. Open an issue
2. Describe the feature
3. Explain use case

---

## Changelog

See [CHANGELOG.md](CHANGELOG.md) for detailed version history and release notes.

**Latest Release: v1.3.0** - CAN FD, gs_usb/candleLight and Linux SocketCAN
- **CAN FD end to end**: 64-byte frames, BRS and legal-length padding on the `gs_usb`/candle backend (macOS) and SocketCAN (Linux), plus FD/BRS columns, FD transmit, JSON/CSV logs, playback and gateway forwarding
- **gs_usb / candleLight backend on macOS**: candleLight, CANnectivity and CANable 2.x firmware work without a kernel driver; *Scan Devices* lists channels as `<serial>:<index>`, both channels of a dual adapter can run at once, and TX echoes are filtered
- **Linux SocketCAN**: discovery lists only `canN`/`vcanN` with the adapter model/serial, optional link bring-up through `pkexec` (including the classical → FD upgrade), and sockets that follow the kernel link instead of dropping FD frames
- **Monitor & playback**: rows grouped by ID + interface + frame format, split-screen rebuilt from received frames, loaded traces feed the playback buffer, and playback UI updates throttled to 20 Hz
- **Validation**: 209 headless tests; CAN FD over SocketCAN validated on the can-module USBCANFD DUAL with 20,000 frames per rate, 0 lost and 0 corrupted
- **Fixed**: FD/BRS flags lost on copy, Monitor repopulation and transmit-list load; `vcan` discovery; stale listen-only links; split-screen freezing on long traces; CAN FD bring-up on an already-configured link

**Previous Releases:**

**v1.2.5** - UI performance, SocketCAN link setup and honest Listen Only
- **No more UI stalls under high-rate traffic**: frames are drained in bounded per-tick batches, monitor rows are indexed, and the Tracer keeps a ring buffer of the newest rows (configurable, default 20000)
- **Frame counter that keeps counting**: the Tracer ID column no longer stops at the ring-buffer limit, and the status bar counts every received frame
- **SocketCAN interface discovery**: *Scan Devices* lists the real `can*`/`vcan*` interfaces with state and bitrates (`ip -j -d link show type can`)
- **Bring interface up on connect** (opt-in, per bus): shows the exact `ip link set … up type can …` command with a copy button, or runs it through `pkexec` — the app never runs sudo silently
- **Honest settings**: SocketCAN bitrate is now read from the kernel (`500k→1000k` in the status bar), and `Listen Only` plus the SLCAN COM baudrate are really applied to the adapter
- **Listen Only never fakes a send**: transmission is refused per bus and reported once, while the other interfaces of a multi-CAN setup keep sending
- **Hardware-free test suite**: 125 headless tests (Qt offscreen, virtual buses, injected `ip`/`pkexec`), scaling guards, CI on Ubuntu + macOS, and a load benchmark (`tools/general/bench_ui_feed.py`)
- **Fixed**: CSV log export/import and trace export, duplicate row numbers in the receive table, and split-screen columns drifting from the main table

**v1.2.4** - VAG UDS diagnostics
- Read/clear DTCs (UDS `0x19`/`0x14`), ECU/module scan and VAG→SAE DTC mapping
- OBD-II monitor in VAG UDS mode; `tools/general/vw/read_dtc.py` CLI

**v1.2.3** - Cumulative release (v1.2.1 + v1.2.2 + v1.2.3)
- **Settings rework**: General / CAN bus tabs, per-feature save folders (`saves_base_dir`), startup update check, About dialog
- **FTCAN**: devices tab, WB-O2 scale config and the `wbo2_nano_config_tx.py` tool
- **Tooling and docs**: `docs/BUILD.md`, centralized app identity, Diff mode restored when leaving Tracer

**v0.4.0** - Protocol Decoders & Enhanced Documentation
- FTCAN 2.0 and OBD-II protocol decoders
- Dedicated protocol analyzer UIs
- Comprehensive technical documentation

**v0.3.0** - CAN Gateway & Split-Screen
- CAN Gateway for bridging and filtering between two CAN buses
- Split-Screen Monitor for side-by-side channel viewing
- Static and dynamic message blocking
- Message modification capabilities
- Real-time gateway statistics
- Complete internationalization support

---

## License

This project is licensed under the **GNU General Public License v3.0 (GPL-3.0)**.

### What this means:

- **Freedom to use**: You can use this software for any purpose
- **Freedom to study**: You can study how the program works and modify it
- **Freedom to share**: You can redistribute copies of the software
- **Freedom to improve**: You can distribute modified versions

### Key terms:

- If you distribute this software, you must make the source code available
- Any modifications must also be licensed under GPL-3.0
- You must include the original copyright notice and license text
- There is NO WARRANTY for this software

**Attribution:** Although not required by GPL-3.0, we recommend that you **reference and credit the original source** (this project and repository) when you use, redistribute, or build upon this software.

**Full license text**: [LICENSE](LICENSE) (in this repo) · [GNU GPL v3.0](https://www.gnu.org/licenses/gpl-3.0.en.html) (official)

---

## Project Status

**Version**: 1.3.0  
**Status**: In development (latest release: 1.3.0)  
**Last Updated**: December 2026

### Implemented Features
- Monitor & Tracer modes
- Message transmission
- File operations (save/load)
- Bit field viewer
- Software filters
- Trigger-based TX
- Playback functionality
- Multi-language support (5 languages)
- Comprehensive logging
- USB device auto-detection
- Hot-swap device support
- Multi-CAN support (multiple buses simultaneously)
- Per-channel filters and improved terminology (Channel/Device)
- CAN Gateway (bridge and filter between buses)
- Split-Screen Monitor (dual channel view)
- **CAN FD** (64-byte frames, BRS) on `gs_usb`/candle (macOS) and SocketCAN (Linux)
- **gs_usb / candleLight backend** on macOS (no kernel driver)
- **SocketCAN interface discovery and optional link bring-up** (including FD)
- **High-rate UI** (bounded updates, Monitor index, Tracer ring buffer)
- **FTCAN 2.0 Protocol Decoder** (FuelTech devices)
- **OBD-II Protocol Decoder** (universal automotive diagnostics)
- **Protocol Decoder Manager** (enable/disable, statistics)
- **FTCAN Analyzer** (dedicated FTCAN UI)
- **OBD-II Monitor** (interactive diagnostics UI)

### Recently Added / Updated
- **CAN FD** (v1.3.0): 64-byte frames, BRS and legal-length padding on the `gs_usb`/candle backend (macOS) and SocketCAN (Linux); FD/BRS columns, transmit panel, JSON/CSV logs, playback and gateway
- **gs_usb / candleLight backend** (v1.3.0): direct USB support on macOS with one session per adapter, both channels at once and TX-echo filtering
- **Linux SocketCAN** (v1.3.0): discovery lists only `canN`/`vcanN` with the adapter model/serial, optional link bring-up through `pkexec` (including the classical → FD upgrade) and FD sockets that follow the kernel link
- **Monitor & playback** (v1.3.0): grouping by ID + interface + frame format, split-screen rebuilt from received frames, playback UI throttled to 20 Hz
- **Validation** (v1.3.0): 209 headless tests; Linux CAN FD validated with 20,000 frames per rate (0 lost) on the can-module USBCANFD DUAL
- **FTCAN / WB-O2** (v1.2.1): Devices tab in FTCAN analyzer; special IDs for WB-O2 config/association; `tools/ftcan/wbo2_nano_config_tx.py` for scale presets over CAN
- **Packaging docs** (v1.2.2): `docs/BUILD.md` documents local build, version bump, tag push, and CI release builds
- **CAN Gateway Enhancements** (v1.2.5):
  - ✅ **Bidirectional Gateway** with automatic loop prevention
  - ✅ **Visual Indicators** (🚫 blocked, ➡️ forwarded, ✏️ modified, 🔄 loop prevented)
  - ✅ **Directional Rules** for blocking and modification
  - ✅ **Always Show Messages** in UI (gateway only controls forwarding)
  - ✅ **Device Disconnect Detection** with automatic reconnection prompt
  - ✅ **Connection Monitoring** with watchdog for serial devices
  - ✅ **JSON Configuration Files** (`.json` instead of `.gwcfg`)
  - ✅ **Complete Gateway Documentation** ([docs/GATEWAY.md](docs/GATEWAY.md))
- **FTCAN 2.0**: ECU 4-stream broadcast decoding, SwitchPanel (buttons/LED), EGT-8 support; Live Measures as primary tab; product filter and diagnostics
- **Usability**: Centralized shortcuts (`src/config/shortcuts.py`), usability section in README, FTCAN tips (1 Mbps, filters, performance)
- **Architecture**: Handlers (`src/handlers/`) and UI components (`src/ui/`), config module (`src/config/`) for maintainability

### Planned Features
- Hardware filters (28 configurable)
- CAN Bomber (spoofing tool)
- Statistics & analytics
- DBC file support
- Real-time plotting
- Additional protocol decoders (J1939, CANopen)
- Windows packaging for the gs_usb/candle backend
- CAN FD over SLCAN

---

## Technical Notes

### CAN Protocol Implementation

The application uses `python-can` library which abstracts the Lawicel SLCAN protocol:

**Supported Interfaces:**
- **SLCAN** (Serial CAN): For USB-serial adapters implementing Lawicel protocol
- **SocketCAN**: Native Linux CAN interface (macOS uses SLCAN adapters)
- **Virtual CAN**: For testing without hardware

**Why python-can?**
- Handles protocol complexity automatically
- Supports multiple CAN interfaces
- Cross-platform compatibility
- Active development and community support
- No need to implement low-level SLCAN commands manually

The application automatically detects the interface type based on the device path:
- `/dev/tty.*` or `/dev/cu.*` or `COM*` → SLCAN
- `can*` or `vcan*` → SocketCAN

### Protocol Decoder Architecture

**Modular Design:**
- **Core Decoder** (`*_decoder.py`): Pure decoding logic, protocol-specific
- **Protocol Adapter** (`*_protocol_decoder.py`): Integration with app, wraps core decoder
- **Base Class** (`protocol_decoder.py`): Abstract interface for all decoders

**Benefits:**
- Easy to add new protocols
- Clean separation of concerns
- Testable decoder logic
- Consistent API for all protocols

**Supported Protocols:**
- **FTCAN 2.0**: FuelTech proprietary (1 Mbps, 29-bit, broadcast)
- **OBD-II**: ISO 15765-4 (500 kbps, 11-bit, request/response)

---

**Ready to analyze CAN traffic? Start with `./run.sh` or explore the [documentation](docs/)!** 
