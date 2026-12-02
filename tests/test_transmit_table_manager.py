"""Transmit list load/round-trip: classical and CAN FD rows keep their DLC."""

import pytest
from PyQt6.QtWidgets import QTableWidget

from src.ui.transmit_table_manager import TransmitTableManager


BASE = {
    "rtr": False,
    "period": "off",
    "tx_mode": "off",
    "trigger_id": "",
    "trigger_data": "",
    "count": 0,
    "comment": "",
    "source": "CAN1",
}


@pytest.fixture
def table(qapp):
    widget = QTableWidget()
    widget.setColumnCount(21)
    return widget


@pytest.fixture
def manager(qapp):
    # load_from_data only touches the table it is given.
    return TransmitTableManager(parent_window=None)


def _row(table, row=0):
    return {
        "dlc": table.item(row, 1).text(),
        "d0": table.item(row, 7).text(),
        "fd": table.item(row, 18).text(),
        "brs": table.item(row, 19).text(),
        "data": table.item(row, 20).text(),
    }


def test_classical_only_list_loads(qapp, table, manager):
    """A legacy/classical-only list used to raise UnboundLocalError."""
    manager.load_from_data(
        table,
        [dict(BASE, id="123", dlc=4, data="11223344")],
    )

    row = _row(table)
    assert row["dlc"] == "4"
    assert row["fd"] == ""
    assert row["d0"] == "11"
    assert row["data"] == "11223344"


def test_fd_row_length_follows_the_payload(qapp, table, manager):
    manager.load_from_data(
        table,
        [dict(BASE, id="100", dlc=64, fd=True, brs=True, data="AA" * 64)],
    )

    row = _row(table)
    assert row["dlc"] == "64"
    assert row["fd"] == "✓"
    assert row["brs"] == "✓"
    assert row["data"] == "AA" * 64


def test_classical_row_after_fd_keeps_its_own_dlc(qapp, table, manager):
    """Mixed lists used to leak the previous FD row's DLC into classical rows."""
    manager.load_from_data(
        table,
        [
            dict(BASE, id="100", dlc=64, fd=True, brs=True, data="AA" * 64),
            dict(BASE, id="200", dlc=2, data="1122"),
        ],
    )

    fd_row = _row(table, 0)
    classical_row = _row(table, 1)
    assert fd_row["dlc"] == "64"
    assert classical_row["dlc"] == "2"
    assert classical_row["fd"] == ""
    assert classical_row["data"] == "1122"


def test_legacy_entry_without_fd_or_dlc_defaults_to_classical(qapp, table, manager):
    manager.load_from_data(table, [{"id": "300", "data": "AABB"}])

    row = _row(table)
    assert row["dlc"] == "8"
    assert row["fd"] == ""
