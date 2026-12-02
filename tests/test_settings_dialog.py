"""Settings dialog: new performance/interface options round-trip to config."""

from src.dialogs.settings_dialog import SettingsDialog

CONFIG = {
    "language": "en",
    "theme": "dark",
    "saves_base_dir": "",
    "simulation_mode": False,
    "max_tracer_rows": 15000,
    "rx_queue_size": 40000,
    "can_buses": [
        {
            "name": "CAN1",
            "channel": "can0",
            "baudrate": 500000,
            "listen_only": True,
            "interface": "socketcan",
            "bring_up": True,
            "com_baudrate": "115200 bit/s",
        }
    ],
}


def test_performance_limits_are_preserved(qapp):
    dialog = SettingsDialog(parent=None, config=CONFIG, usb_monitor=None)
    config = dialog.get_config()

    assert config["max_tracer_rows"] == 15000
    assert config["rx_queue_size"] == 40000


def test_bring_up_flag_round_trips(qapp):
    dialog = SettingsDialog(parent=None, config=CONFIG, usb_monitor=None)
    config = dialog.get_config()

    assert config["can_buses"][0]["bring_up"] is True
    assert config["can_buses"][0]["interface"] == "socketcan"


def test_serial_baudrate_is_parsed_to_int(qapp):
    dialog = SettingsDialog(parent=None, config=CONFIG, usb_monitor=None)
    config = dialog.get_config()

    assert config["can_buses"][0]["tty_baudrate"] == 115200


def test_defaults_when_keys_absent(qapp):
    dialog = SettingsDialog(parent=None, config={"language": "en"}, usb_monitor=None)
    config = dialog.get_config()

    assert config["max_tracer_rows"] == 20000
    assert config["rx_queue_size"] == 50000
    assert config["can_buses"][0]["bring_up"] is False


def test_candle_channel_is_detected_and_fd_round_trips(qapp):
    config = {
        "language": "en",
        "can_buses": [
            {
                "name": "CAN1",
                "channel": "2088339B413250013:1",
                "baudrate": 500000,
                "interface": "socketcan",  # stale value, channel wins
                "listen_only": False,
                "fd": True,
                "dbitrate": 5_000_000,
            }
        ],
    }
    dialog = SettingsDialog(parent=None, config=config, usb_monitor=None)
    bus = dialog.get_config()["can_buses"][0]

    assert bus["interface"] == "candle"
    assert bus["fd"] is True
    assert bus["dbitrate"] == 5_000_000


def _dialog_with_channel(qapp, channel):
    config = {
        "language": "en",
        "can_buses": [
            {
                "name": "CAN1",
                "channel": channel,
                "baudrate": 500000,
                "listen_only": True,
                "com_baudrate": "115200 bit/s",
            }
        ],
    }
    return SettingsDialog(parent=None, config=config, usb_monitor=None)


def test_socketcan_disables_serial_fields(qapp):
    dialog = _dialog_with_channel(qapp, "can0")
    widget = dialog.can_bus_widgets[0]

    assert "SocketCAN" in widget.driver_info.text()
    assert widget.com_baudrate_combo.isEnabled() is False
    assert widget.rts_hs_check.isEnabled() is False
    assert widget.bring_up_check.isEnabled() is True
    assert widget.serial_info.isHidden() is True
    assert widget.socketcan_info.isHidden() is False


def test_gs_usb_disables_serial_and_link_setup_fields(qapp):
    dialog = _dialog_with_channel(qapp, "2088339B413250013:0")
    widget = dialog.can_bus_widgets[0]

    assert "gs_usb" in widget.driver_info.text()
    assert widget.com_baudrate_combo.isEnabled() is False
    assert widget.rts_hs_check.isEnabled() is False
    assert widget.bring_up_check.isEnabled() is False
    assert widget.fd_check.isEnabled() is True
    assert widget.serial_info.isHidden() is True
    assert widget.socketcan_info.isHidden() is True


def test_slcan_enables_serial_fields_and_disables_fd(qapp):
    dialog = _dialog_with_channel(qapp, "/dev/cu.usbmodem123")
    widget = dialog.can_bus_widgets[0]

    assert "SLCAN" in widget.driver_info.text()
    assert widget.com_baudrate_combo.isEnabled() is True
    assert widget.rts_hs_check.isEnabled() is True
    assert widget.bring_up_check.isEnabled() is False
    assert widget.fd_check.isEnabled() is False
    assert widget.serial_info.isHidden() is False


def test_driver_fields_follow_the_channel(qapp):
    dialog = _dialog_with_channel(qapp, "can0")
    widget = dialog.can_bus_widgets[0]
    assert widget.com_baudrate_combo.isEnabled() is False

    widget.channel_input.setCurrentText("/dev/cu.usbmodem123")
    assert widget.com_baudrate_combo.isEnabled() is True
    assert "SLCAN" in widget.driver_info.text()

    widget.channel_input.setCurrentText("2088339B413250013:1")
    assert widget.com_baudrate_combo.isEnabled() is False
    assert "gs_usb" in widget.driver_info.text()


def test_baudrate_label_becomes_nominal_bitrate_in_fd(qapp):
    config = {
        "language": "en",
        "can_buses": [
            {
                "name": "CAN1",
                "channel": "2088339B413250013:0",
                "baudrate": 500000,
                "listen_only": False,
                "fd": True,
                "dbitrate": 5_000_000,
            }
        ],
    }
    dialog = SettingsDialog(parent=None, config=config, usb_monitor=None)
    widget = dialog.can_bus_widgets[0]

    assert widget.baudrate_label.text() == "Nominal bitrate:"

    widget.fd_check.setChecked(False)
    assert widget.baudrate_label.text() == "Baudrate:"

    widget.fd_check.setChecked(True)
    assert widget.baudrate_label.text() == "Nominal bitrate:"


def _dbitrates(widget):
    combo = widget.dbitrate_combo
    return [combo.itemText(i) for i in range(combo.count())]


def test_socketcan_offers_two_mbit_data_bitrate(qapp):
    dialog = _dialog_with_channel(qapp, "can0")
    widget = dialog.can_bus_widgets[0]

    assert "2 Mbit/s" in _dbitrates(widget)
    assert "SocketCAN" in widget.dbitrate_combo.toolTip()


def test_candle_does_not_offer_two_mbit_data_bitrate(qapp):
    dialog = _dialog_with_channel(qapp, "2088339B413250013:0")
    widget = dialog.can_bus_widgets[0]

    assert "2 Mbit/s" not in _dbitrates(widget)
    assert "crashes" in widget.dbitrate_combo.toolTip()


def test_legacy_two_mbit_candle_config_is_preserved(qapp):
    config = {
        "language": "en",
        "can_buses": [
            {
                "name": "CAN1",
                "channel": "2088339B413250013:0",
                "baudrate": 500000,
                "listen_only": False,
                "fd": True,
                "dbitrate": 2_000_000,
            }
        ],
    }
    dialog = SettingsDialog(parent=None, config=config, usb_monitor=None)
    widget = dialog.can_bus_widgets[0]

    assert widget.dbitrate_combo.currentText() == "2 Mbit/s"
    assert dialog.get_config()["can_buses"][0]["dbitrate"] == 2_000_000


def test_switching_to_candle_drops_two_mbit_selection(qapp):
    dialog = _dialog_with_channel(qapp, "can0")
    widget = dialog.can_bus_widgets[0]

    widget.dbitrate_combo.setCurrentText("2 Mbit/s")
    widget.channel_input.setCurrentText("2088339B413250013:0")

    assert "2 Mbit/s" not in _dbitrates(widget)
    assert widget.dbitrate_combo.currentText() == "5 Mbit/s"

    widget.channel_input.setCurrentText("can0")
    assert "2 Mbit/s" in _dbitrates(widget)


def _scan_items(dialog):
    channel_input = dialog.can_bus_widgets[0].channel_input
    dialog._scan_device_for_bus(channel_input)
    return [channel_input.itemText(i) for i in range(channel_input.count())]


def test_scan_lists_can_interfaces_and_hides_candle_on_linux(qapp, monkeypatch):
    from PyQt6.QtWidgets import QDialog

    from src import can_interface_setup as cis
    from src.candle_backend import CandleChannel
    from src.dialogs import settings_dialog

    monkeypatch.setattr(cis, "sys_is_linux", lambda: True)
    monkeypatch.setattr(
        cis, "list_can_interfaces",
        lambda: [cis.CanLink(name="can0", up=True, bitrate=500000)],
    )
    monkeypatch.setattr(
        "src.dialogs.settings_dialog.list_candle_channels",
        lambda: [CandleChannel(channel="ABC:0", serial="ABC", index=0)],
    )

    class _Dialog:
        def __init__(self, parent=None, usb_monitor=None, devices=None):
            self.selected_device = None

        def exec(self):
            return QDialog.DialogCode.Rejected

    monkeypatch.setattr(settings_dialog, "USBDeviceSelectionDialog", _Dialog)

    items = _scan_items(SettingsDialog(parent=None, config=CONFIG, usb_monitor=None))

    assert "can0" in items
    # libusb cannot open an adapter the gs_usb driver already claimed.
    assert "ABC:0" not in items


def test_scan_offers_candle_channels_off_linux(qapp, monkeypatch):
    from src import can_interface_setup as cis
    from src.candle_backend import CandleChannel

    monkeypatch.setattr(cis, "sys_is_linux", lambda: False)
    monkeypatch.setattr(
        "src.dialogs.settings_dialog.list_candle_channels",
        lambda: [CandleChannel(channel="ABC:0", serial="ABC", index=0)],
    )

    items = _scan_items(SettingsDialog(parent=None, config=CONFIG, usb_monitor=None))

    assert "ABC:0" in items


def test_scan_on_linux_shows_can_links_and_hides_ttyS(qapp, monkeypatch):
    from PyQt6.QtWidgets import QDialog

    from src import can_interface_setup as cis
    from src.dialogs import settings_dialog
    from src.usb_device_monitor import USBDeviceInfo

    monkeypatch.setattr(cis, "sys_is_linux", lambda: True)
    monkeypatch.setattr(
        cis, "list_can_interfaces",
        lambda: [
            cis.CanLink(name="can0", up=True, bitrate=1_000_000),
            cis.CanLink(name="can1", up=True, bitrate=1_000_000),
        ],
    )

    class _Monitor:
        def get_serial_devices(self):
            return [USBDeviceInfo("/dev/ttyS0"), USBDeviceInfo("/dev/ttyUSB0")]

    captured = {}

    class _Dialog:
        def __init__(self, parent=None, usb_monitor=None, devices=None):
            captured["devices"] = devices

        def exec(self):
            return QDialog.DialogCode.Rejected

    monkeypatch.setattr(settings_dialog, "USBDeviceSelectionDialog", _Dialog)
    monkeypatch.setattr(
        settings_dialog, "socketcan_usb_description",
        lambda name: "CANable 2.5 Candlelight · ABC123",
    )

    dialog = SettingsDialog(parent=None, config=CONFIG, usb_monitor=_Monitor())
    channel_input = dialog.can_bus_widgets[0].channel_input
    dialog._scan_device_for_bus(channel_input)

    paths = [device.path for device in captured["devices"]]
    assert paths == ["can0", "can1", "/dev/ttyUSB0"]
    assert "/dev/ttyS0" not in paths
    assert "CANable 2.5 Candlelight · ABC123" in captured["devices"][0].description
    assert channel_input.currentText() == "can0"


def test_usb_dialog_can_use_a_provided_device_list(qapp):
    from src.dialogs.usb_device_dialog import USBDeviceSelectionDialog
    from src.usb_device_monitor import USBDeviceInfo

    dialog = USBDeviceSelectionDialog(
        devices=[
            USBDeviceInfo(
                "can0", name="can0", description="SocketCAN — 1000k, UP"
            )
        ]
    )

    assert dialog.devices_table.rowCount() == 1
    assert dialog.devices_table.item(0, 1).text() == "can0"
