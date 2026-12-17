import pytest
from shelly.devices.blu.base import BLEData, BLERelayPacket, ShellyBLU
from shelly.devices.blu.bthome import BTHomeDeviceInfo


class TestBLERelayPacket:
    @pytest.mark.parametrize("address", ["b0:c7:de:04:1c:ff", "B0:C7:DE:04:1C:FF"])
    def test_from_mqtt_event(self, address):
        """Relayed events are parsed with a lowercase address so devices match by address"""
        packet = BLERelayPacket.from_mqtt_event(
            relay_device_id=1,
            timestamp=0,
            event_data={
                "version": 1,
                "address": address,
                "rssi": -77,
                "service_data": {
                    "0000fcd2-0000-1000-8000-00805f9b34fb": "44005001642e3545ef00"
                },
            },
        )
        assert packet == BLERelayPacket(
            version=1,
            relay_device_id=1,
            address="b0:c7:de:04:1c:ff",
            rssi=-77,
            service_data={
                "0000fcd2-0000-1000-8000-00805f9b34fb": b"D\x00P\x01d.5E\xef\x00"
            },
            timestamp=0,
        )

    def test_from_mqtt_event_converts_bthome_uuid(self):
        """The short BTHome service id is expanded to the full UUID the parser looks up"""
        packet = BLERelayPacket.from_mqtt_event(
            relay_device_id=1,
            timestamp=0,
            event_data={
                "version": 1,
                "address": "b0:c7:de:04:1c:ff",
                "rssi": -77,
                "service_data": {"fcd2": "44005001642e3545ef00"},
            },
        )
        assert packet == BLERelayPacket(
            version=1,
            relay_device_id=1,
            address="b0:c7:de:04:1c:ff",
            rssi=-77,
            service_data={
                "0000fcd2-0000-1000-8000-00805f9b34fb": b"D\x00P\x01d.5E\xef\x00"
            },
            timestamp=0,
        )

    def test_from_mqtt_event_does_not_modify_event_data(self):
        """The caller's event data is left intact, since it is logged after parsing"""
        event_data = {
            "version": 1,
            "address": "b0:c7:de:04:1c:ff",
            "rssi": -77,
            "service_data": {"fcd2": "44005001642e3545ef00"},
        }
        BLERelayPacket.from_mqtt_event(
            relay_device_id=1, timestamp=0, event_data=event_data
        )
        assert event_data == {
            "version": 1,
            "address": "b0:c7:de:04:1c:ff",
            "rssi": -77,
            "service_data": {"fcd2": "44005001642e3545ef00"},
        }

    def test_str(self):
        """Service data is shown as hex so logged packets stay readable"""
        packet = BLERelayPacket.from_mqtt_event(
            relay_device_id=1,
            timestamp=0,
            event_data={
                "version": 1,
                "address": "b0:c7:de:04:1c:ff",
                "rssi": -77,
                "service_data": {
                    "0000fcd2-0000-1000-8000-00805f9b34fb": "44005001642e3545ef00"
                },
            },
        )
        assert (
            str(packet)
            == "BLERelayPacket(version=1, relay_device_id=1, address='b0:c7:de:04:1c:ff', rssi=-77, service_data={'0000fcd2-0000-1000-8000-00805f9b34fb': '44005001642e3545ef00'}, timestamp=0)"
        )


class TestBleData:
    @pytest.fixture()
    def packet(self) -> BLERelayPacket:
        return BLERelayPacket.from_mqtt_event(
            relay_device_id=1,
            timestamp=0,
            event_data={
                "version": 1,
                "address": "b0:c7:de:04:1c:ff",
                "rssi": -77,
                "service_data": {"fcd2": "44004b01642e3745f200"},
            },
        )

    @pytest.fixture()
    def data(self, packet) -> BLEData:
        return BLEData(
            packet=packet,
            sensors={
                "packet_id": 75,
                "battery": 100,
                "humidity": 55,
                "temperature": 24.2,
                "signal_strength": -77,
            },
            events={},
            device_info=BTHomeDeviceInfo(device_type_id=1, firmware_version="1.3.2.1"),
        )

    def test_address(self, data):
        """The address comes from the relayed packet, since the payload doesn't include it"""
        assert data.address == "b0:c7:de:04:1c:ff"

    def test_rssi(self, data):
        """The signal strength comes from the relayed packet, since the payload doesn't include it"""
        assert data.rssi == -77

    def test_device_info(self, data):
        """The parsed device information is kept for updating the device's props"""
        assert data.device_info == BTHomeDeviceInfo(
            device_type_id=1, firmware_version="1.3.2.1"
        )


class TestShellyBLU:
    @pytest.mark.parametrize(
        "address",
        [
            "B0:C7:DE:04:1C:FF",
            "b0:C7:dE:04:1c:fF",
            "b0:c7:de:04:1c:ff",
            " b0:c7:de:04:1c:ff",
            "  b0:c7:de:04:1c:ff",
            "b0:c7:de:04:1c:ff ",
            "b0:c7:de:04:1c:ff  ",
        ],
    )
    def test_normalize_address(self, address):
        """Case and surrounding whitespace are ignored so a typed address matches relayed packets"""
        assert ShellyBLU.normalize_address(address) == "b0:c7:de:04:1c:ff"


def make_data(sensors: dict, device_info: BTHomeDeviceInfo | None = None) -> BLEData:
    """Build BLE data with the given sensor values and device info, and no events."""
    return BLEData(
        packet=BLERelayPacket(
            version=1,
            relay_device_id=1,
            address="b0:c7:de:04:1c:ff",
            rssi=-77,
            service_data={},  # pyright: ignore[reportArgumentType]
            timestamp=0,
        ),
        sensors=sensors,
        events={},
        device_info=device_info or BTHomeDeviceInfo(),
    )


class TestGetStateUpdates:
    @staticmethod
    def get_state_updates(sensors: dict) -> list[dict]:
        # Skip __init__, which looks up the Indigo device
        return ShellyBLU.get_state_updates(
            object.__new__(ShellyBLU), make_data(sensors)
        )

    def test_base_states(self):
        """Packet id, signal strength and address are written from every packet"""
        assert self.get_state_updates({"packet_id": 75}) == [
            {"key": "pid", "value": 75},
            {"key": "rssi", "value": -77},
            {"key": "address", "value": "b0:c7:de:04:1c:ff"},
        ]

    def test_battery(self):
        """The battery level is written when the packet includes it"""
        state_updates = self.get_state_updates({"packet_id": 75, "battery": 100})
        assert state_updates[-1] == {"key": "batteryLevel", "value": 100}

    def test_zero_battery(self):
        """A battery level of 0 is still written, not treated as missing"""
        state_updates = self.get_state_updates({"packet_id": 75, "battery": 0})
        assert {"key": "batteryLevel", "value": 0} in state_updates

    def test_missing_packet_id(self):
        """A packet without a packet id reports -1, so the state is never stale"""
        assert self.get_state_updates({})[0] == {"key": "pid", "value": -1}

    def test_returns_new_list(self):
        """Subclasses extend the returned list, so each call must build a new one"""
        assert self.get_state_updates({}) is not self.get_state_updates({})


class TestGetPropUpdates:
    @staticmethod
    def get_prop_updates(props: dict, **device_info) -> dict:
        data = make_data({}, BTHomeDeviceInfo(**device_info))
        return ShellyBLU.get_prop_updates(data, props)

    def test_new_firmware_version(self):
        """The version is saved the first time a device reports its firmware"""
        assert self.get_prop_updates({}, firmware_version="1.0.3") == {
            "version": "1.0.3"
        }

    def test_changed_firmware_version(self):
        """A firmware update replaces the saved version"""
        assert self.get_prop_updates(
            {"version": "1.0.3"}, firmware_version="1.0.4"
        ) == {"version": "1.0.4"}

    def test_unchanged_firmware_version(self):
        """An unchanged version isn't rewritten, since every relayed packet carries it"""
        assert (
            self.get_prop_updates({"version": "1.0.3"}, firmware_version="1.0.3") == {}
        )

    @pytest.mark.parametrize(
        "props",
        [
            pytest.param({}, id="no-saved-version"),
            pytest.param({"version": "1.0.3"}, id="saved-version"),
        ],
    )
    def test_missing_firmware_version(self, props):
        """Packets without device information never change or clear the saved version"""
        assert self.get_prop_updates(props) == {}

    def test_device_type_id_only(self):
        """The device type id isn't saved as a prop yet"""
        assert self.get_prop_updates({}, device_type_id=3) == {}

    def test_other_props_ignored(self):
        """Only changed props are returned, so the caller merges them into the full props"""
        props = {"version": "1.0.3", "temp-unit": "F"}
        assert self.get_prop_updates(props, firmware_version="1.0.4") == {
            "version": "1.0.4"
        }
