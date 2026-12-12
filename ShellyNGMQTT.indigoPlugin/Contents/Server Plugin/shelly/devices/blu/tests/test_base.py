import pytest
from bthome_ble.parser import BTHomeBluetoothDeviceData, UuidType
from habluetooth import BluetoothServiceInfoBleak
from shelly.devices.blu.base import BLEData, BLERelayPacket, ShellyBLU
from shelly.devices.blu.bthome import BTHomeDeviceInfo


class TestBLERelayPacket:
    @pytest.mark.parametrize("address", ["b0:c7:de:04:1c:ff", "B0:C7:DE:04:1C:FF"])
    def test_from_mqtt_event(self, address):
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
        assert data.address == "b0:c7:de:04:1c:ff"

    def test_rssi(self, data):
        assert data.rssi == -77

    def test_device_info(self, data):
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


# Encrypted BTHome example from https://bthome.io/encryption/ (25.06 C, 50.55 %)
BINDKEY = "231d39c1d7cc1ab1aee224cd096db932"
WRONG_BINDKEY = "231d39c1d7cc1ab1aee224cd096db933"
ENCRYPTED_PAYLOAD = bytes.fromhex("41a47266c95f730011223378237214")
UNENCRYPTED_PAYLOAD = bytes.fromhex("4002ca09")
ADDRESS = "54:48:e6:8f:80:a5"


def update_ble(ble: BTHomeBluetoothDeviceData, payload: bytes, timestamp: float = 0):
    """Feed one packet to bthome-ble like ShellyBLU.parse_packet does"""
    update = ble.update(
        BluetoothServiceInfoBleak(
            name="test",
            address=ADDRESS,
            rssi=-60,
            manufacturer_data={},
            service_data={UuidType.V2.value: payload},
            service_uuids=[UuidType.V2.value],
            source="",
            device=None,
            advertisement=None,
            connectable=False,
            time=timestamp,
            tx_power=None,
        )
    )
    return {
        sensor.device_key.key: sensor.native_value
        for sensor in update.entity_values.values()
    }


class TestValidateConfigUi:
    @pytest.mark.parametrize(
        "bindkey",
        [BINDKEY, BINDKEY.upper(), f"  {BINDKEY}  ", "", "   "],
    )
    def test_valid_bindkey(self, bindkey):
        """A 32 character hex key is accepted in any case, and empty means no encryption"""
        assert ShellyBLU.validate_config_ui({"bindkey": bindkey}) == {}

    def test_missing_bindkey(self):
        """Dialogs without the field (ex: older saved values) are valid"""
        assert ShellyBLU.validate_config_ui({}) == {}

    @pytest.mark.parametrize(
        "bindkey",
        [
            BINDKEY[:-1],
            BINDKEY + "0",
            "abc",
            "z" * 32,
            BINDKEY[:-1] + "g",
            "0x" + BINDKEY[2:],
        ],
    )
    def test_invalid_bindkey(self, bindkey):
        """Keys of the wrong length or with non-hex characters are refused with a message"""
        errors = ShellyBLU.validate_config_ui({"bindkey": bindkey})
        assert list(errors) == ["bindkey"]
        assert "32 hexadecimal characters" in errors["bindkey"]


class TestShouldIgnorePacket:
    def test_correct_key(self):
        """A packet decrypted with the right key is processed and its sensors are parsed"""
        ble = BTHomeBluetoothDeviceData(bindkey=bytes.fromhex(BINDKEY))
        sensors = update_ble(ble, ENCRYPTED_PAYLOAD)
        assert sensors["temperature"] == 25.06
        assert sensors["humidity"] == 50.55
        assert not ShellyBLU.should_ignore_packet(ble)

    def test_wrong_key(self):
        """An encrypted packet that fails to decrypt is ignored and has no sensors"""
        ble = BTHomeBluetoothDeviceData(bindkey=bytes.fromhex(WRONG_BINDKEY))
        sensors = update_ble(ble, ENCRYPTED_PAYLOAD)
        assert "temperature" not in sensors
        assert ShellyBLU.should_ignore_packet(ble)
        assert not ble.bindkey_verified

    def test_missing_key(self):
        """An encrypted packet for a device with no key is ignored and has no sensors"""
        ble = BTHomeBluetoothDeviceData()
        sensors = update_ble(ble, ENCRYPTED_PAYLOAD)
        assert "temperature" not in sensors
        assert ShellyBLU.should_ignore_packet(ble)
        assert not ble.bindkey_verified
        assert not ble.bindkey

    def test_unencrypted_without_key(self):
        """Unencrypted devices keep working when no key is set"""
        ble = BTHomeBluetoothDeviceData()
        assert update_ble(ble, UNENCRYPTED_PAYLOAD)["temperature"] == 25.06
        assert not ShellyBLU.should_ignore_packet(ble)

    def test_unencrypted_with_key(self):
        """A plaintext packet for a device with a key is ignored, so it can't be forged"""
        ble = BTHomeBluetoothDeviceData(bindkey=bytes.fromhex(BINDKEY))
        update_ble(ble, ENCRYPTED_PAYLOAD, timestamp=0)
        assert not ShellyBLU.should_ignore_packet(ble)
        update_ble(ble, UNENCRYPTED_PAYLOAD, timestamp=10)
        assert ShellyBLU.should_ignore_packet(ble)

    def test_unencrypted_with_key_before_any_encrypted_packet(self):
        """A plaintext packet is ignored even when it is the first packet seen"""
        ble = BTHomeBluetoothDeviceData(bindkey=bytes.fromhex(BINDKEY))
        update_ble(ble, UNENCRYPTED_PAYLOAD)
        assert ShellyBLU.should_ignore_packet(ble)

    def test_recovers_after_valid_packet(self):
        """Ignoring a bad packet doesn't stick, the next valid encrypted packet is processed"""
        ble = BTHomeBluetoothDeviceData(bindkey=bytes.fromhex(BINDKEY))
        update_ble(ble, UNENCRYPTED_PAYLOAD, timestamp=0)
        assert ShellyBLU.should_ignore_packet(ble)
        update_ble(ble, ENCRYPTED_PAYLOAD, timestamp=10)
        assert not ShellyBLU.should_ignore_packet(ble)

    def test_tampered_packet(self):
        """An encrypted packet with a changed payload fails authentication and is ignored"""
        ble = BTHomeBluetoothDeviceData(bindkey=bytes.fromhex(BINDKEY))
        tampered = (
            bytes([ENCRYPTED_PAYLOAD[0], ENCRYPTED_PAYLOAD[1] ^ 0xFF])
            + ENCRYPTED_PAYLOAD[2:]
        )
        update_ble(ble, tampered)
        assert ShellyBLU.should_ignore_packet(ble)
