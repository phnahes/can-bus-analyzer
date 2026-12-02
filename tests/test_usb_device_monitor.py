"""USB device monitor: gs_usb channels are only offered where libusb can open them."""

from src import usb_device_monitor as udm
from src.candle_backend import CandleChannel


def _channel():
    return CandleChannel(
        channel="ABC123:0",
        serial="ABC123",
        index=0,
        product="CANable 2.5",
        manufacturer="ElmueSoft",
        channel_count=2,
    )


def test_candle_channels_are_hidden_on_linux(monkeypatch):
    """The gs_usb kernel driver owns the device; libusb cannot open it."""
    monkeypatch.setattr(udm.sys, "platform", "linux")
    monkeypatch.setattr(udm, "list_candle_channels", lambda: [_channel()])

    assert udm.USBDeviceMonitor().get_candle_devices() == []


def test_candle_channels_are_listed_off_linux(monkeypatch):
    monkeypatch.setattr(udm.sys, "platform", "darwin")
    monkeypatch.setattr(udm, "list_candle_channels", lambda: [_channel()])

    devices = udm.USBDeviceMonitor().get_candle_devices()

    assert [d.path for d in devices] == ["ABC123:0"]
    assert devices[0].name == "CANable 2.5 ch0"
    assert "gs_usb" in devices[0].description
