# Monitor, Tracer, split-screen and playback

Usage and behaviour reference for the receive views and playback, focused on
CAN FD, Monitor grouping, split-screen and replaying large logs.

---

## 1. FD and BRS columns

Both Monitor and Tracer show two separate columns:

| View | Columns |
|---|---|
| Tracer | `ID, Time, Channel, PID, DLC, Data, ASCII, Comment, FD, BRS` |
| Monitor | `ID, Count, Channel, PID, DLC, Data, Period, ASCII, Comment, FD, BRS` |

- **FD** marks CAN FD frames (`is_fd`).
- **BRS** marks the data-phase bitrate switch (`bitrate_switch`).
- DLC alone does not identify FD: an 8-byte FD frame is different from an
  8-byte classical one.
- **BRS only exists in FD.** An old log with `bitrate_switch=true` and
  `is_fd=false` is treated as classical and does not show the tick.

The flags are written to JSON/CSV and restored when loading. Old logs without
those fields load as Classical CAN.

---

## 2. Monitor grouping

The Monitor groups by **ID + interface + frame format**:

```text
(can_id, source, is_fd, bitrate_switch)
```

The ordering is:

```text
ID  →  interface (CAN1, CAN2, ...)  →  Classical  →  FD without BRS  →  FD with BRS
```

Example with the same `0x400` on CAN1 in three formats and a classical one on
CAN2:

| # | Count | Channel | PID | DLC | FD | BRS |
|--:|------:|---------|-----|----:|---|---|
| 1 | 30 | CAN1 | 0x400 | 8 | — | — |
| 2 | 20 | CAN1 | 0x400 | 12 | ✓ | — |
| 3 | 1,470 | CAN1 | 0x400 | 64 | ✓ | ✓ |
| 4 | 40 | CAN2 | 0x400 | 8 | — | — |

- **Count** and **Period** are per row (per format); formats are not summed.
- The same ID on different interfaces produces different rows (Source changes).
- A row's tick **does not change**: the flags are part of the key.
- The row index is rebuilt from the FD/BRS columns after repopulations (mode
  switch, filters, split-screen), so live frames update the correct row without
  duplicating it.

### Speed/bitrate

There is no grouping by speed because the bitrate **does not vary per frame**:

- nominal (arbitration) and data (fast phase) are fixed per bus while the link
  is up;
- what varies per frame is **BRS** (whether the fast phase is used);
- there is no bitrate auto-negotiation in CAN FD;
- changing the speed requires reconfiguring the interface and every node.

The current log also does not store the bitrate, so a speed column would show
the buses' current configuration, not the one used when recording.

---

## 3. Split-screen

- Available **only in Monitor mode**.
- Creates two panes, one per channel (e.g. CAN1 on the left, CAN2 on the right).
- When enabled, the panes are filled with the messages **already received** on
  that channel, preserving Count, Period, FD and BRS.
- Live frames keep arriving only in the pane of their source channel.
- Switching to Tracer disables split-screen; switching back to Monitor restores
  it on the same channels.
- The mode switch populates only the visible tables, without repopulating the
  hidden main table.

---

## 4. Playback

### Play All

- Sends every frame in the playback buffer (loaded log or recording).
- Respects the original timestamps (delays between frames).
- Loading a log with **File → Load Tracer Log...** already enables Play All,
  even without a previous recording session.
- If the log contains FD frames, the interfaces must have **FD enabled** and the
  **same data bitrate**; otherwise playback fails on the first FD frames and
  aborts after 5 consecutive failures.
- Sending uses a 0.2 s timeout per frame.

### Play Selected

- Sends only the selected rows.
- Does **not** respect timestamps; it uses a fixed 10 ms pacing per frame
  (~100 frames/s).

### UI updates

Playback runs on a separate thread. UI updates are sent through queued signals
to the GUI thread and throttled to **20 Hz**:

- the progress label (`Playing X/N`) and the row highlight are not updated on
  every frame;
- in split-screen the row highlight is omitted (the tables are grouped by ID,
  not chronological);
- this avoids `QBasicTimer` warnings and freezes on large logs.

---

## 5. 20,000-frame test data set

Files generated under:

```text
~/CAN Analyzer/saves/traces/
├── two_bus_20k_fd.json      # 20,000 frames (recommended)
├── two_bus_20k_fd.csv       # same data set as CSV
├── two_bus_15s_fd.json      # 7,695 frames, 15 s
├── two_bus_15s_fd.csv
├── gerar_massa_two_bus.py   # generator for the 15 s version
└── LEIA-ME_two_bus.txt
```

Distribution of the 20,000-frame set:

| Item | Value |
|---|---:|
| Frames | 20,000 |
| Duration | ~15 s |
| CAN1 | 9,978 |
| CAN2 | 10,022 |
| Classical | 12,380 |
| FD with BRS | 7,350 |
| FD without BRS | 255 |
| Extended IDs (29-bit) | 60 |
| RTR | 15 |
| Unique IDs (ID + bus) | 21 |
| FD payloads | 8, 12, 16, 24, 32, 48 and 64 bytes |

It covers periods of 5, 10, 20, 50, 100, 200, 500 and 1000 ms, extended IDs,
one RTR (`0x7DF`) and short FD (8 bytes) with and without BRS.

### How to load

1. **File → Load Tracer Log...**
2. Select `two_bus_20k_fd.json`.
3. The app switches to Tracer mode and shows the 20,000 rows.
4. Click **Tracer/Monitor** to see the grouping (27 rows, because each ID
   appears in a single format).
5. Enable split-screen to separate CAN1/CAN2.

### How to actually transmit

1. Connect both interfaces.
2. Leave both in **Normal mode** (Listen Only off) and with ACK.
3. Enable **FD** on both and use the **same data bitrate** (e.g. 2 Mbit/s on
   SocketCAN).
4. Keep the bus names as `CAN1` and `CAN2` (that is the file's `source`).
5. With the log loaded, click **▶ Play All**.

The Tracer limit is 20,000 rows (Settings → Performance). Frames received live
during playback push the oldest rows out. Increase the limit to keep everything.

### Measured timings (headless)

| Step | Time |
|---|---:|
| Load JSON (20,000) | ~123 ms |
| Insert 20,000 rows into Tracer | ~946 ms |
| Populate Monitor (27 groups) | ~200 ms |
| Populate split-screen (27 + 27) | ~70 ms |

---

## 6. Validation

- Automated suite: **209 tests** passing (`pytest`).
- Validated with real hardware (CANable 2.5 / gs_usb): Play All of 20,000
  frames, split-screen open, Tracer ↔ Monitor switch during playback.
- Largest event-loop block during the mode switch: **~0.93 s** (inserting the
  20,000 Tracer rows). That is not a freeze; it is the table being built.
- No `QBasicTimer` warnings after the fix.

---

## 7. Known limitations

- **Bitrate is not recorded in the log.** The Monitor does not show speed; if
  added in the future, it will use the bus's current configuration.
- **Same ID on both interfaces:** with both channels on the same physical bus,
  a played-back frame can be received by the other channel. The Monitor shows
  one row per interface (different Source), which is expected.
- **Split-screen is Monitor-only.** Tracer is always chronological and
  full-screen.
- **FD playback** requires FD enabled and the same data bitrate on the
  interfaces.
