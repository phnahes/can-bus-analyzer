# Changelog

All notable changes to the CAN Analyzer project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [Unreleased]

### Added

### Changed

### Fixed

---

## [1.3.0] - 2026-12-02

### Added
- **gs_usb / candleLight backend** (`candle`, via `python-can-candle`): adapters running candleLight, CANnectivity or CANable 2.x firmware are now usable without a kernel driver on macOS (Windows is not packaged yet). *Scan Devices* lists every channel as `<serial>:<index>`, and the bus is opened with the selected bitrate, listen-only flag and optional CAN FD data bitrate
- **CAN FD transmit**: FD checkbox, 64-byte hex payload field and BRS option in the transmit panel; FD flag and BRS survive add/edit, the transmit list save/load round-trip, playback and gateway forwarding. Payloads are padded to legal CAN FD lengths
- **CAN FD frames in the message model** (`is_fd`, `bitrate_switch`), preserved in JSON and CSV logs and restored when loading (legacy files default to Classical CAN)
- **Multi-channel gs_usb sessions**: both channels of a dual adapter can be connected at once (e.g. CAN1/CAN2 or a gateway between them). One CandleBus is opened per USB device and incoming frames are dispatched per channel; TX echoes are filtered so they are not displayed or forwarded as RX
- **CAN FD controls per bus** in Settings (FD + driver-aware data bitrate presets), honored by the candle and SocketCAN backends
- **FD/BRS columns** in Monitor and Tracer, so FD frames are identifiable even when the payload is ≤ 8 bytes or BRS is off (DLC alone was not enough)
- **`tools/general/stress_candle.py`**: loopback stress tool for gs_usb adapters (classical/FD, BRS, 64-byte payloads, configurable bitrates) with lost/corrupted/throughput reporting
- **Loaded traces fill the playback buffer** even when live recording is not active, and large logs are inserted in one batch; *Load Tracer Log* now enables Play without requiring a prior recording session and also feeds Monitor mode, so switching views after a load shows the same frames instead of an empty table

### Changed
- JSON receive logs are written with **one message per line** (the file is still a single valid JSON document); fully-indented logs saved by older versions continue to load unchanged
- **Backward compatible logs**: JSON without `is_fd`/`bitrate_switch`, CSV without the FD/BRS columns, and transmit lists without those fields load as Classical CAN instead of failing
- **SocketCAN follows the kernel link**: when the interface is already configured for CAN FD but the bus is not ticked as CAN FD, the socket is opened in FD mode (with a notice) instead of silently dropping every FD frame the kernel delivers. Ticking CAN FD on a classical link upgrades it on bring-up (or offers the `ip link ... dbitrate ... fd on` command when bring-up is off)
- *Scan Devices* no longer offers gs_usb/libusb channels on Linux, where the `gs_usb` kernel driver already exposes them as `canN` and libusb cannot open the claimed device
- Settings no longer drop `fd`, `dbitrate` or a manually chosen interface when saving the CAN bus list
- Settings shows the detected driver per bus (SocketCAN, SLCAN or gs_usb/candle) and disables the fields that do not apply: COM Baudrate/RTS HS outside SLCAN, link bring-up outside SocketCAN, and CAN FD on SLCAN
- With **CAN FD** ticked, the classic bitrate field is labelled **Nominal bitrate** (it is the arbitration rate); the label returns to **Baudrate** for classical CAN
- CAN FD data-bitrate presets are now **driver-aware**: SocketCAN (Linux) offers **1/2/4/5/8 Mbit/s** (2 Mbit/s was validated on the gs_usb Linux path with 20,000 frames, 0 errors), while the native gs_usb/candle backend keeps **1/4/5/8 Mbit/s** because 2 Mbit/s produced bit errors and rebooted the validated CANable 2.5 (FW 38.3.4) on macOS. Existing candle configs that already contain 2 Mbit/s are preserved with a warning tooltip
- Playback stops itself after 5 consecutive send failures (bus-off, missing ACK, Listen Only peer) instead of blocking on every frame, and is stopped automatically on disconnect; the per-send timeout is 0.2 s instead of python-can's 1 s default
- **Linux hardware validation**: CAN FD over SocketCAN was validated on a dual-channel gs_usb adapter (20,000 frames at 1 Mbit/s nominal / 5 Mbit/s data with 0 lost and 0 corrupted, plus 2 Mbit/s); the run also found the interface-discovery issues listed under **Fixed**
- The headless suite grew from 125 to **209 tests**, covering the gs_usb session layer, FD link handling, transmit-list round-trips and per-platform device listing
- `README` now has a dedicated **CAN FD** section and a **tested and recommended boards** table (can-module USBCANFD DUAL, USBtin, Arduino + MCP2515, CANable, ESP32, other SLCAN adapters and Linux SBCs)

### Fixed
- FD payloads longer than 8 bytes are sent as FD frames instead of failing or being truncated
- Incoming frames longer than 8 bytes are forwarded by the gateway as FD frames
- Loading a transmit list made only of classical CAN messages raised `UnboundLocalError`; in mixed lists every classical row inherited the previous FD row's DLC. Classical rows now keep their saved DLC and only FD rows derive it from the payload
- Diff highlighting no longer wraps bold (changed) bytes into a second line and spills into the next row; the Data column is painted on one line and elided, with the full payload in the tooltip
- **vcan support on Linux**: interface discovery no longer runs `ip link show type can` (which hides vcan links), and bringing a vcan link up uses a plain `ip link set dev vcanN up` instead of the invalid `type can bitrate …` form
- **SocketCAN control modes**: `ctrlmode` values are compared case-insensitively, so real iproute2 output (`LISTEN-ONLY`, `FD`) is detected instead of silently reported as disabled
- **Stale listen-only link on bring-up**: the kernel keeps `ctrlmode` across bitrate changes, so a link left in listen-only kept discarding TX even when the config asked for normal mode. Bring-up now appends `listen-only off` in that case, and the suggested command/dialog carries the same flag
- **CAN FD bring-up on SocketCAN**: a link already up as Classical CAN is now upgraded to FD when *Bring interface up on connect* is enabled; without it the setup dialog offers the `dbitrate … fd on` command. Previously the check failed before any reconfiguration was attempted
- **RX → transmit copy keeps FD/BRS**: adding a received frame to the transmit list now reads the FD and BRS columns instead of guessing from the DLC, so an 8-byte FD frame (or BRS on a short payload) is copied correctly and the FD payload is padded to a legal length
- **Monitor mode keeps the FD/BRS ticks after a repopulation** (Tracer → Monitor switch, filter reload or split-screen restore): the rebuilt rows only filled the first nine columns, so FD frames lost their ✓ marks. Rows now carry the flags of the frame that created them, and Monitor groups by **ID + interface + frame format** (Classical CAN, FD without BRS, FD with BRS). A CAN ID sent in more than one format gets one row per format, sorted Classical → FD → FD+BRS, with the counter and period tracked per row instead of flipping to whichever frame arrived last
- **Split-screen no longer empties the Monitor panes**: enabling it (or returning from Tracer) ignored the messages already received, so both tables came up blank and the window looked frozen. Each pane is now rebuilt from the received frames for its channel, with counters and FD/BRS preserved
- **Playback UI updates are marshalled to the GUI thread and throttled** (20 Hz): the worker used to touch the table, scroll it and repaint the progress label on every frame, which emitted `QBasicTimer` warnings and locked the interface on long traces, especially with split-screen. Tracer → Monitor with split-screen active also stops repopulating the same messages twice
- **Linux interface discovery no longer lists lo/ethernet/wifi as CAN**: real `ip -j -d link show` omits `linkinfo` for those links, and the parser accepted a missing `info_kind`. It now falls back to `link_type == "can"`, so *Scan Devices* offers only `canN`/`vcanN`
- **Scan Devices on Linux shows the CAN interfaces in the selection dialog**: the modal used to list motherboard `ttyS*` ports while `can0`/`can1` were only added to the combo behind it. It now lists the SocketCAN interfaces (with the USB adapter model/serial in the description) plus real USB-serial SLCAN adapters, and hides the motherboard serial ports

---

## [1.2.5] - 2026-10-27

### Added
- **Headless test suite** (`tests/`, `pytest.ini`, `.github/workflows/ci-test.yml`): Qt `offscreen`, python-can virtual/fake buses and injected `ip`/`pkexec` runners — runs on macOS and Linux without any CAN hardware. Includes ratio-based scaling guards and `docs/TESTING.md`
- **`tools/general/bench_ui_feed.py`**: headless UI load benchmark (tick latency, rows, dropped frames) that reproduces the "cangen freezes the UI" report
- **SocketCAN interface discovery** (`src/can_interface_setup.py`): *Scan Devices* lists real `can*`/`vcan*` interfaces with state (`ip -j -d link show type can`) instead of a fixed list
- **Bring interface up on connect** (per bus, opt-in): the app checks the link state and either shows the exact `ip link set … up type can …` command (copy button) or runs it through `pkexec` — never silent sudo. New `InterfaceSetupDialog`
- **Performance limits** in Settings: `max_tracer_rows` (default 20000, `0` = unlimited) and `rx_queue_size` (default 50000)
- Dropped-frame counter in the status bar when the receive queue saturates

### Changed
- **UI pipeline buffered per tick**: messages are drained with a 20 ms / 1000-frame budget, Tracer rows are inserted once per tick, and the message counter/status bar update once per tick instead of once per frame
- Sequential ID column is painted from the row index (no renumbering of the table)
- Monitor rows are found through a `(can_id, source) → row` index instead of scanning the whole table per frame
- Tracer table keeps a ring buffer of the newest rows; saving/exporting still uses every received frame
- `bitrate` is no longer passed to the SocketCAN backend (python-can ignores it); the status bar shows the kernel bitrate when it differs (`500k→1000k`)
- `listen_only` and the SLCAN serial speed (COM Baudrate) are now actually passed to the backend
- Any `can<N>`/`vcan<N>` channel (not only `can0`/`can1`) now resolves to the SocketCAN backend
- Playback uses the recorded index stored on the row, so selecting a row still plays the right frame after the ring buffer drops old ones
- **Tracer ID column keeps counting**: the frame number no longer restarts at the ring-buffer limit (20000), and the status bar counts every received frame instead of the visible rows
- Split-screen tables are configured by the same code as the main table (they could drift in columns, widths and painted columns)

### Fixed
- **Duplicate row numbers**: the main receive table showed Qt's vertical row numbers *and* the ID column with the same numbers; the vertical header is now hidden like in every other table
- **UI froze under high-rate traffic**: the sequential-ID column was rebuilt for every row on every frame (quadratic with unique IDs — what `cangen` with random IDs produces), plus two full-table scans per frame and an unbounded receive queue
- **Listen Only claimed a successful transmission**: `send()` returned success whenever the bus object existed, while the adapter silently dropped the frame. Transmission is now refused per bus, and the UI reports `Listen Only on CANx: not transmitted` once per bus (other interfaces keep transmitting normally; periodic/trigger/playback follow the same rule)
- CSV log export/import and trace export used python-can attribute names (`is_extended_id`) on `CANMessage` and always failed

---

## [1.2.4] - 2026-08-06

### Added
- **VAG UDS diagnostics** (`src/vag_uds.py`): ISO-TP on `0x700` + logical address; read/clear DTCs (UDS `0x19` / `0x14`); module presets (ABS, instrument cluster, airbag); ECU scan and ISO-TP reassembly shared by GUI and CLI
- **VAG event → SAE/ISO map** (`src/vag_dtc_sae_map.py`): lookup from 24-bit VAG DTC bytes to ODIS-style SAE codes
- **`tools/general/vw/read_dtc.py`**: CLI to read/clear DTCs and scan modules over CAN (slcan/USB auto-detect)

### Changed
- **OBD-II monitor** (`src/dialogs/obd2.py`): VAG UDS mode — per-module read/clear, module scan, multi-mask read aligned with ODIS order
- **i18n**: strings for VAG UDS protocol, module selection, and scan progress

### Fixed

---

## [1.2.3] - 2026-04-12

Cumulative release: includes everything shipped under **v1.2.1** and **v1.2.2** (intermediate tags) plus the items below.

### Added
- **FTCAN Devices tab**: aggregated device list in the FTCAN analyzer (product ID, type, example CAN ID, etc.)
- **FTCAN decoder**: `SPECIAL_MESSAGE_IDS` for WB-O2 scale config (`0x2F3` / `0x6F3`) and association traffic (`0x2EA` / `0x6EA`, `0x2F4` / `0x6F4`)
- **`tools/ftcan/wbo2_nano_config_tx.py`**: send WB-O2 Nano analog scale presets over CAN via ECU `0x2F3`; `--interactive`, `--analyze`, `--discover`, slcan/USB support
- **Documentation**: `docs/BUILD.md` — how to run `./extras/build.sh`, bump versions (`src/__init__.py`, `CHANGELOG.md`, README markers), use `extras/release.py`, push tags, and relation to GitHub Actions release builds
- **App identity** (`src/config/app_info.py`): centralized `APP_NAME` and GitHub URLs (`REPO_URL`, releases API) used by the entry point, i18n, and update checks
- **Default save locations** (`src/storage_paths.py`): configurable base directory (`saves_base_dir` in `config.json`); default layout `~/CAN Analyzer/saves/<component>/` for traces, monitor logs, TX lists, and tool exports (BAP, Bit Field, FTCAN, Gateway, OBD-II)
- **Settings — General tab**: language, theme, **Transmit panel on startup** (`show_tx_panel_on_startup`), **Save directory** (browse / use default), **Check for updates on startup** (`check_updates_on_startup`)
- **Settings — CAN Bus tab**: simulation mode and multi-CAN configuration (previous “general” CAN options moved here)
- **Update check**: optional background check against the latest GitHub release on startup (notification if a newer semver is published; no personal data sent)
- **About dialog** (`src/ui/about_menu.py`): repository/releases link; opened from the localized **About** menu

### Changed
- **FTCAN Diagnostics**: device summary moved to the Devices tab; broadcast streams use full width
- **Settings dialog**: reorganized into tabs (General / CAN Bus)
- **File menus and Tools menu**: several labels simplified (emoji prefixes removed on some entries); **Tools** order adjusted (Diff Mode before Triggers)
- **i18n**: window title and About strings derive from `APP_NAME` where applicable; new keys for settings tabs and update/TX startup options
- **README**: configuration, default save folders, update/TX startup, Diff/tracer behaviour, project layout

### Fixed
- **Code comments**: standardized developer comments to English across the codebase for consistency
- **Diff mode (Monitor)**: turning **Tracer** off no longer leaves Diff permanently disabled — if Diff was on before entering Tracer, it is restored when returning to **Monitor**

---

## [1.2.2] - 2026-04-11

Intermediate tag. **Full notes:** see **[1.2.3] - 2026-04-12** (documentation: `docs/BUILD.md` packaging and release workflow).

---

## [1.2.1] - 2026-04-11

Intermediate tag. **Full notes:** see **[1.2.3] - 2026-04-12** (FTCAN Devices tab, WB-O2 `SPECIAL_MESSAGE_IDS`, `wbo2_nano_config_tx.py`, FTCAN Diagnostics layout).

---

## [1.2.0] - 2026-02-19

### Added
- **VAG BAP Protocol Decoder**: Complete support for Volkswagen/Audi BAP (Bedien- und Anzeigeprotokoll)
  - Multi-frame reassembly with up to 4 parallel streams per CAN ID
  - BAP header parsing (opcode/lsg/fct) for both 11-bit and 29-bit CAN IDs
  - Conservative (multi-frame only) and Aggressive (includes single-frame) detection modes
  - Stream timeout management (2.0s configurable)
  - Support for messages up to 4095 bytes
  
- **VAG BAP Analyzer Dialog** (Ctrl+3): Dedicated UI for BAP traffic analysis
  - Reassembled Messages tab: Complete payloads with header fields
  - Raw Frames tab: Individual CAN frames with progress indicators
  - Visual grouping: Link raw frames to their reassembled packets
  - Details panel: Complete payload view with frame linkage explanation
  - Filters: CAN ID, LSG, Source
  - Export/Import: Save/load captures as JSON
  - Replay: Resend captured packets with optional timing preservation
  - Background decoding: Worker thread prevents UI freezes
  - Performance metrics: Lag, inflight, dropped messages
  
- **Global Close Shortcut**: Ctrl+W (Cmd+W on macOS) closes active dialogs/secondary windows
- **BAP Documentation**: Comprehensive protocol documentation in `docs/decoders/BAP.md`
  - Complete protocol structure with multi-frame examples
  - Implementation architecture diagrams
  - Usage guide and troubleshooting
  - References to open-source projects (norly/revag-bap, tmbinc/kisim, MIGINC/BAP_RE, e-golf-comfort-can)

---

## [1.1.2] - 2026-02-17

### Fixed
- Diff Mode: restore bold highlighting (no `[XX]` formatting in Data column)
- CI workflow: upload only the distributable `CAN-Analyzer-*.zip` (avoid artifact containing both `dist/**` and the zip)
- Logs/messages: remaining Portuguese strings standardized to English

---

## [1.1.1] - 2026-02-17

### Added
- **Diff Mode (Monitor)**: filter repeats and/or highlight deltas (cansniffer-like workflow)
- **OBD-II Monitor**: Detect VIN (Service 09 PID 02, ISO-TP) and show it prominently in the header
- **OBD-II Monitor**: Clear DTCs button (Service 04)
- **TX table**: Delete/Backspace key removes selected rows
- **Gateway docs**: bench test how-to using Arduino sketches (lab setup)
- **Release tooling**: `extras/release.py` + `extras/release.sh` (version bump + commit + tag)
- **CI/Release automation**: GitHub Actions workflows for macOS and Linux builds

### Changed
- Diff highlighting in the Data column uses bold rendering (no `[XX]` wrapping)
- Diff settings persist automatically in `config.json` (Diff always starts OFF on startup)
- Gateway notifications are consolidated in the bottom-right notification area
- Verbose RX/TX queue/send logs moved to DEBUG
- Arduino OBD-II ECU simulator:
  - Service 03 DTC replies now use ISO-TP FF/FC/CF (real-vehicle style)
  - Service 04 Clear DTC now replies with an ACK-like 0x44 response

### Fixed
- Multi-CAN partial connect: one failing bus no longer disconnects the working bus
- OBD-II:
  - Raw Messages now show ECU responses consistently (not only requests)
  - DTC parsing no longer mixes with live polling responses
  - VIN logging no longer duplicates "VIN detected" in statistics
  - ISO-TP Flow Control is sent to the correct physical ECU request ID (0x7E0..0x7E7)
- UI translations: missing OBD-II button keys added (VIN / Clear DTCs)
- Various logs standardized to English for terminal output

## [1.0.0] - 2026-02-06

### 🎉 First Stable Release

This is the first stable release of CAN Analyzer, marking a significant milestone with comprehensive protocol decoder support and professional documentation.

### Added

#### Protocol Decoders
- **FTCAN 2.0 Protocol Decoder**: Complete support for FuelTech's proprietary CAN protocol
  - Automatic decoding of 100+ measures (Lambda, RPM, TPS, MAP, temperatures, pressures, injection, ignition)
  - Support for WB-O2 Nano, FT500/FT600 ECUs, and other FuelTech devices
  - 29-bit Extended ID parsing (ProductID, DataFieldID, MessageID)
  - Big-endian signed 16-bit values with multipliers
  - Segmented packet support for large data streams
  - 1 Mbps fixed bitrate
  
- **OBD-II Protocol Decoder**: Universal automotive diagnostics support (ISO 15765-4)
  - 60+ Parameter IDs (PIDs) with automatic decoding
  - Support for all 10 OBD-II services (0x01-0x0A)
  - Diagnostic Trouble Code (DTC) reading and decoding
  - Multi-frame message support (ISO-TP)
  - Request/response polling model
  - 500 kbps / 250 kbps bitrate support
  - Compatible with all vehicles 1996+ (US/EU/Japan)

#### User Interfaces
- **FTCAN Analyzer** (Ctrl+Shift+F): Dedicated UI for FTCAN protocol
  - Decoded Messages tab: Full message decoding with device identification
  - Live Measures tab: Real-time sensor values grouped by device
  - Diagnostics tab: Network statistics, device detection, error tracking
  - Multi-device support with automatic ProductID recognition
  
- **OBD-II Monitor** (Ctrl+Shift+O): Interactive diagnostics interface
  - PID Selection: Choose from 60+ parameters with category filtering
  - Quick Presets: Basic, Extended, Lambda, Fuel system presets
  - Automatic Polling: Configurable interval (100ms-10s)
  - Live Values: Real-time data display with last update timestamps
  - DTC Reading: Read and decode diagnostic trouble codes
  - Raw Messages: Request/response logging with color coding
  - Statistics: Success rate, response time, error tracking
  - Check Available PIDs: Query ECU for supported parameters
  - Single Shot: One-time read without continuous polling
  - Save Results: Export data to CSV format

- **Protocol Decoder Manager** (Ctrl+Shift+D): Centralized decoder management
  - Enable/disable decoders independently
  - View decoding statistics (decoded/failed messages)
  - Configure decoder priority
  - Reset statistics

#### Documentation
- **Complete Technical Specifications**:
  - [FTCAN 2.0 Protocol](docs/ftcan/README.md): 30+ pages of technical documentation
  - [OBD-II Protocol](docs/decoders/OBD2.md): 40+ pages covering all aspects
  - [FTCAN Decoder](docs/decoders/FTCAN.md): Implementation details
  
- **Comprehensive Tool Documentation**:
  - [General Tools](tools/general/README.md): CAN utilities documentation
  - [Arduino Tools](tools/arduino/README.md): Hardware examples and simulators
  - [FTCAN Tools](tools/ftcan/README.md): FTCAN-specific utilities

#### Testing & Development Tools
- **Arduino OBD-II ECU Simulator** (`tools/arduino/arduino_obd2_ecu_simulator.ino`)
  - Simulates OBD-II ECU responses
  - Supports Service 0x01 (8 PIDs with animated data)
  - Supports Service 0x03 (4 DTCs: P0171, P0300, C0035, B1234)
  - Multi-frame DTC responses
  - Support PIDs (0x00, 0x20, 0x40, 0x60)
  
- **FTCAN Simulator** (`tools/ftcan/ftcan_simulator.py`)
  - Simulate WB-O2 Nano lambda readings
  - Simulate FT600 ECU with multiple measures
  - Standard CAN and segmented packet examples
  
- **OBD-II Poller** (`tools/general/obd2_poller.py`)
  - CLI tool for OBD-II polling
  - Interactive PID selection
  - Configurable polling interval
  - Automatic decoding and display
  
- **Baudrate Detector** (`tools/general/baudrate_detect.py`)
  - Auto-detect CAN baudrate via trial and error
  - Tests common rates (125k, 250k, 500k, 1M)
  - Validates message reception

#### Architecture Improvements
- **Modular Decoder System**:
  - Core decoder (`*_decoder.py`): Pure decoding logic
  - Protocol adapter (`*_protocol_decoder.py`): App integration
  - Base class (`protocol_decoder.py`): Abstract interface
  - Clean separation of concerns
  - Easy to extend with new protocols
  
- **Project Reorganization**:
  - Created `src/decoders/` directory for all protocol decoders
  - Organized tools into subdirectories: `general/`, `arduino/`, `ftcan/`
  - Renamed `dialogs_new.py` to `dialogs.py`
  - Created dedicated dialog files: `dialogs_ftcan.py`, `dialogs_obd2.py`
  - Improved import structure and package organization

#### File Management
- Renamed main entry point: `can_analyzer_qt.py` → `can_analyzer.py`
- Updated all references in `setup.py`, `can_analyzer.spec`, `run.sh`
- Created comprehensive `CHANGELOG.md`

### Changed
- **README.md**: Complete rewrite with 800+ lines
  - Added Protocol Decoders section
  - Expanded documentation links
  - Updated project structure
  - Added keyboard shortcuts for new features
  - Comprehensive troubleshooting for protocol decoders
  - Updated to version 1.0.0
  
- **Status**: Changed from "Active" to "Stable"
- **Build identifier**: Updated to 2026.02

### Fixed
- Thread safety issues in OBD-II Monitor using PyQt signals
- Multi-frame DTC processing (ISO-TP) now correctly handles all frames
- Connection status updates now work reliably
- Polling timer management improved
- Error handling for serial communication noise

### Technical Details

#### FTCAN 2.0 Implementation
- **Identification parsing**: 29-bit ID → ProductID (15 bits) + DataFieldID (3 bits) + MessageID (11 bits)
- **Measure decoding**: MeasureID (16 bits) → DataID (15 bits) + IsStatus (1 bit)
- **Value calculation**: Signed 16-bit big-endian × multiplier
- **Segmentation**: Support for payloads up to 1,783 bytes
- **Device database**: 20+ ProductTypeIDs with priority ranges

#### OBD-II Implementation
- **Request format**: [Length, Service, PID, Parameters...]
- **Response format**: [Length, Service+0x40, PID, Data...]
- **PID formulas**: 60+ formulas for data conversion
- **DTC encoding**: 2 bytes per code (Type + System + Code)
- **ISO-TP support**: First Frame, Consecutive Frame, Flow Control
- **Support PID parsing**: 32-bit bitmaps for PID availability

---

## [0.4.0] - 2026-02-05

### Added
- Initial protocol decoder implementation
- FTCAN 2.0 basic support
- OBD-II basic support
- Protocol documentation structure

---

## [0.3.0] - 2026-01-XX

### Added
- **CAN Gateway**: Bridge and filter messages between two CAN buses
  - Bidirectional transmission control
  - Static blocking by message ID
  - Dynamic blocking with automatic ID cycling
  - Message modification capabilities
  - Real-time statistics (forwarded, blocked, modified)
  
- **Split-Screen Monitor**: View messages from different channels side-by-side
  - Dual panel layout
  - Independent channel selection
  - Synchronized scrolling option
  - Per-panel filtering

- **Complete Internationalization**: Full i18n support
  - English (en)
  - Portuguese (pt)
  - Spanish (es)
  - German (de)
  - French (fr)

### Changed
- Improved multi-CAN terminology (Channel vs Device)
- Enhanced status bar with per-channel information
- Better error handling and logging

---

## [0.2.0] - 2025-XX-XX

### Added
- **Multi-CAN Support**: Multiple CAN buses simultaneously
  - Configure multiple CAN interfaces
  - Per-channel message filtering
  - Independent baudrate per bus
  - Channel column in message tables
  
- **USB Device Auto-detection**: Real-time device monitoring
  - Automatic device scanning
  - Hot-swap support
  - Device removal detection

### Changed
- Refactored CAN bus management
- Improved configuration system
- Enhanced device selection dialog

---

## [0.1.0] - 2025-XX-XX

### Added
- Initial release
- **Monitor Mode**: Group messages by ID with counters
- **Tracer Mode**: Chronological message list
- **Message Transmission**: Full CAN message configuration
- **Bit Field Viewer**: Byte-by-byte and bit-by-bit inspection
- **Software Filters**: ID and data-based filtering
- **Trigger-based TX**: Automatic transmission on received messages
- **Playback**: Reproduce recorded traces
- **File Operations**: Save/load logs and transmit lists (JSON, CSV, TRC)
- **Cross-platform**: macOS and Linux support
- **SLCAN Support**: USB-CAN adapters via python-can
- **SocketCAN Support**: Native Linux CAN interface
- **Simulation Mode**: Test without hardware

---

## Version History Summary

| Version | Date | Highlights |
|---------|------|------------|
| **1.0.0** | 2026-02-06 | 🎉 **First Stable Release** - Protocol Decoders (FTCAN, OBD-II) |
| 0.4.0 | 2026-02-05 | Protocol decoder foundation |
| 0.3.0 | 2026-01-XX | CAN Gateway & Split-Screen |
| 0.2.0 | 2025-XX-XX | Multi-CAN Support |
| 0.1.0 | 2025-XX-XX | Initial Release |

---

## Upgrade Notes

### From 0.3.0 to 1.0.0

**New Features:**
- Protocol decoders are disabled by default. Enable them in Tools → Protocol Decoders → Manage Decoders
- New keyboard shortcuts: Ctrl+Shift+F (FTCAN), Ctrl+Shift+O (OBD-II), Ctrl+Shift+D (Decoders)
- Main file renamed: `can_analyzer_qt.py` → `can_analyzer.py` (update your scripts if needed)

**Configuration:**
- No changes to `config.json` format
- Backward compatible with previous versions

**Dependencies:**
- No new runtime dependencies
- Same Python 3.9+ requirement

---

## Future Roadmap

### Planned for v1.1.0
- Hardware filters (28 configurable)
- Additional protocol decoders (J1939, CANopen)
- DBC file support
- Real-time plotting

### Planned for v1.2.0
- CAN Bomber (spoofing tool)
- Statistics & analytics dashboard
- Advanced signal processing

### Planned for v2.0.0
- Plugin system for custom decoders
- Cloud data logging
- Mobile companion app

---

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines on how to contribute to this project.

## License

This project is licensed under the GNU General Public License v3.0 (GPL-3.0).
See [LICENSE](LICENSE) for details.
