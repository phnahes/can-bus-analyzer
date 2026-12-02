"""Context menu: RX -> TX keeps the FD/BRS flags and pads FD payloads."""

import pytest
from PyQt6.QtWidgets import QTableWidget, QTableWidgetItem


class _Parent:
    def __init__(self, tracer_mode):
        self.tracer_mode = tracer_mode
        self.transmit_table = QTableWidget(0, 21)
        self.notifications = []
        self.logger = None

    def show_notification(self, *args, **kwargs):
        self.notifications.append((args, kwargs))


@pytest.fixture
def ctx(qapp):
    from src.ui.context_menu_manager import ContextMenuManager

    def _make(tracer_mode):
        parent = _Parent(tracer_mode)
        return ContextMenuManager(parent), parent

    return _make


def _add_received(make_table, colors, tracer_mode, **msg_kwargs):
    from src.models import CANMessage

    table, manager, _, _ = make_table(tracer=tracer_mode)
    msg = CANMessage(
        timestamp=1_700_000_000.0,
        can_id=msg_kwargs.pop("can_id", 0x321),
        dlc=msg_kwargs.pop("dlc", 8),
        data=msg_kwargs.pop("data", b"\x01" * 8),
        **msg_kwargs,
    )
    if tracer_mode:
        manager.add_message_tracer(table, msg)
    else:
        manager.add_message_monitor(table, msg, colors)
    table.selectRow(0)
    return table


@pytest.mark.parametrize("tracer_mode", [False, True])
def test_fd_with_short_payload_keeps_fd_flag(ctx, make_table, colors, tracer_mode):
    table = _add_received(
        make_table, colors, tracer_mode,
        can_id=0x180, dlc=8, data=b"\x10" * 8,
        is_fd=True, bitrate_switch=False,
    )

    manager, parent = ctx(tracer_mode)
    manager.add_selected_to_transmit(table)

    assert parent.transmit_table.rowCount() == 1
    assert parent.transmit_table.item(0, 18).text() == "✓"   # FD
    assert parent.transmit_table.item(0, 19).text() == ""    # BRS off


@pytest.mark.parametrize("tracer_mode", [False, True])
def test_brs_and_long_payload_are_copied(ctx, make_table, colors, tracer_mode):
    payload = bytes(range(12))
    table = _add_received(
        make_table, colors, tracer_mode,
        can_id=0x2A0, dlc=12, data=payload,
        is_fd=True, bitrate_switch=True,
    )

    manager, parent = ctx(tracer_mode)
    manager.add_selected_to_transmit(table)

    assert parent.transmit_table.item(0, 18).text() == "✓"
    assert parent.transmit_table.item(0, 19).text() == "✓"
    assert parent.transmit_table.item(0, 20).text() == payload.hex().upper()


@pytest.mark.parametrize("tracer_mode", [False, True])
def test_classic_frame_has_no_fd_flags(ctx, make_table, colors, tracer_mode):
    table = _add_received(
        make_table, colors, tracer_mode,
        can_id=0x123, dlc=8, data=b"\xaa" * 8,
    )

    manager, parent = ctx(tracer_mode)
    manager.add_selected_to_transmit(table)

    assert parent.transmit_table.item(0, 18).text() == ""
    assert parent.transmit_table.item(0, 19).text() == ""
    assert parent.transmit_table.item(0, 20).text() == ("AA" * 8)
