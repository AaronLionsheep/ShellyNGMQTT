from shelly.components.system.device_power import DevicePower


class TestStatesFromStatus:
    def test_full_status(self):
        """A full status updates the battery voltage, level and external power"""
        status = {
            "id": 0,
            "battery": {"V": 5.99, "percent": 80},
            "external": {"present": True},
        }
        assert DevicePower.states_from_status(status) == [
            {"key": "battery-voltage", "value": 5.99, "uiValue": "5.99 V"},
            {"key": "batteryLevel", "value": 80, "uiValue": "80%"},
            {"key": "external-power", "value": True},
        ]

    def test_battery_only(self):
        """A status without external leaves external power alone"""
        keys = [
            s["key"]
            for s in DevicePower.states_from_status(
                {"battery": {"V": 5.9, "percent": 70}}
            )
        ]
        assert keys == ["battery-voltage", "batteryLevel"]

    def test_external_only(self):
        """A status without battery leaves the battery states alone"""
        assert DevicePower.states_from_status({"external": {"present": False}}) == [
            {"key": "external-power", "value": False}
        ]

    def test_partial_battery(self):
        """A battery with only a percent leaves the voltage alone"""
        states = DevicePower.states_from_status({"battery": {"percent": 50}})
        assert states == [{"key": "batteryLevel", "value": 50, "uiValue": "50%"}]

    def test_null_values(self):
        """Null battery and external objects, or null fields, update nothing"""
        assert DevicePower.states_from_status({"battery": None, "external": None}) == []
        assert (
            DevicePower.states_from_status(
                {"battery": {"V": None, "percent": None}, "external": {"present": None}}
            )
            == []
        )

    def test_empty_status(self):
        """A status with none of the fields updates nothing"""
        assert DevicePower.states_from_status({"id": 0}) == []
