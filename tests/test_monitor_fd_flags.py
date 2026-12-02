"""Monitor repopulation keeps CAN FD / BRS flags and trace loads fill it."""

import logging
from collections import defaultdict

import pytest

from src.handlers.load_log_handler import LoadLogHandler
from src.handlers.tracer_mode_manager import TracerModeManager


def test_populate_monitor_mode_keeps_fd_and_brs(make_table, make_msg):
    table, _, _, parent = make_table()
    parent.logger = logging.getLogger("test-monitor")
    parent.received_messages = [
        make_msg(can_id=0x200, data=bytes(range(16)), is_fd=True, bitrate_switch=True),
        make_msg(can_id=0x100, data=b"\x01"),
    ]

    TracerModeManager(parent)._populate_monitor_mode()

    rows = {table.item(r, 3).text(): r for r in range(table.rowCount())}
    assert table.item(rows["0x200"], 9).text() == "✓"
    assert table.item(rows["0x200"], 10).text() == "✓"
    assert table.item(rows["0x100"], 9).text() == ""
    assert table.item(rows["0x100"], 10).text() == ""


def test_populate_monitor_split_fills_both_tables(make_table, make_msg, colors):
    from PyQt6.QtWidgets import QTableWidget

    left, manager, _, parent = make_table()
    right = QTableWidget()
    manager.setup_table(right, tracer_mode=False)
    parent.logger = logging.getLogger("test-monitor")
    parent.split_screen_left_channel = "CAN1"
    parent.split_screen_right_channel = "CAN2"
    parent.receive_table_left = left
    parent.receive_table_right = right
    parent.received_messages = [
        make_msg(can_id=0x100, source="CAN1"),
        make_msg(can_id=0x200, source="CAN1", data=bytes(16), is_fd=True,
                 bitrate_switch=True),
        make_msg(can_id=0x100, source="CAN2"),
        make_msg(can_id=0x300, source="CAN3"),  # other bus: counted, not shown
    ]

    TracerModeManager(parent).populate_monitor_split()

    assert left.rowCount() == 2
    assert right.rowCount() == 1
    assert [left.item(r, 3).text() for r in range(2)] == ["0x100", "0x200"]
    assert left.item(1, 9).text() == "✓"
    assert left.item(1, 10).text() == "✓"
    assert sum(parent.message_counters.values()) == 4

    # The rebuilt index must let live frames update the existing pane rows.
    manager.add_message_monitor(left, make_msg(can_id=0x100, source="CAN1"), colors)
    assert left.rowCount() == 2
    assert left.item(0, 1).text() == "2"


def test_populate_monitor_mode_uses_frame_format_as_group(make_table, make_msg, colors):
    table, manager, _, parent = make_table()
    parent.logger = logging.getLogger("test-monitor")
    parent.received_messages = [
        make_msg(can_id=0x200, data=b"\x01"),
        make_msg(can_id=0x200, data=b"\x02", is_fd=True, bitrate_switch=False),
        make_msg(can_id=0x200, data=bytes(range(16)), is_fd=True, bitrate_switch=True),
        make_msg(can_id=0x200, data=bytes(range(16)), is_fd=True, bitrate_switch=True),
    ]

    TracerModeManager(parent)._populate_monitor_mode()

    assert table.rowCount() == 3
    # Same ID and interface, split as Classical -> FD -> FD+BRS.
    assert [table.item(r, 4).text() for r in range(3)] == ["1", "1", "16"]
    assert [table.item(r, 1).text() for r in range(3)] == ["1", "1", "2"]
    assert [table.item(r, 9).text() for r in range(3)] == ["", "✓", "✓"]
    assert [table.item(r, 10).text() for r in range(3)] == ["", "", "✓"]

    # A live frame must update its own format row, not create a duplicate.
    manager.add_message_monitor(table, make_msg(can_id=0x200, data=b"\x03"), colors)
    assert table.rowCount() == 3
    assert table.item(0, 1).text() == "2"
    assert table.item(0, 5).text() == "03"


class _RecordingStub:
    def __init__(self):
        self.messages = []

    def set_recorded_messages(self, messages):
        self.messages = list(messages)

    def get_message_count(self):
        return len(self.messages)


class _TableManagerStub:
    def begin_batch(self):
        pass

    def end_batch(self):
        pass


class _ButtonStub:
    def __init__(self):
        self.enabled = None

    def setEnabled(self, enabled):  # noqa: N802 (Qt API)
        self.enabled = enabled


class _StubWindow:
    def __init__(self):
        import logging

        from src.handlers.file_handler import FileHandler

        self.logger = logging.getLogger("test-load-log")
        self.tracer_mode = False
        self.file_handler = FileHandler(None)
        self.recording_mgr = _RecordingStub()
        self.receive_table_mgr = _TableManagerStub()
        self.received_messages = []
        self.message_counters = defaultdict(int)
        self.btn_play_all = _ButtonStub()
        self.btn_play_selected = _ButtonStub()
        self.displayed = []
        self.notifications = []

    def toggle_tracer_mode(self):
        self.tracer_mode = not self.tracer_mode

    def clear_receive(self):
        pass

    def add_message_tracer_mode(self, msg, highlight=True):
        self.displayed.append(msg)

    def update_message_count(self):
        pass

    def show_notification(self, message, duration=3000):
        self.notifications.append(message)


def test_load_tracer_log_fills_monitor_buffer(tmp_path, make_msg, monkeypatch):
    from src.handlers.file_handler import FileHandler

    messages = [
        make_msg(can_id=0x200, data=bytes(range(16)), dlc=16,
                 is_fd=True, bitrate_switch=True),
        make_msg(can_id=0x100, data=b"\x01\x02"),
    ]
    path = tmp_path / "trace.json"
    assert FileHandler(None).save_log_json(str(path), messages) is True

    window = _StubWindow()
    monkeypatch.setattr(
        "src.handlers.load_log_handler.QFileDialog.getOpenFileName",
        lambda *args, **kwargs: (str(path), ""),
    )

    LoadLogHandler(window).load_log()

    assert window.tracer_mode is True
    assert len(window.recording_mgr.messages) == len(messages)
    assert len(window.received_messages) == len(messages)
    assert window.received_messages[0].is_fd is True
    assert window.received_messages[0].bitrate_switch is True
