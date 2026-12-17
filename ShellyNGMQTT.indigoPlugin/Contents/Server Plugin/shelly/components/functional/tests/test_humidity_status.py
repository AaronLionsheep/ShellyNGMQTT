from shelly.components.functional.humidity import Humidity


class TestStatesFromStatus:
    def test_full_status(self):
        """A full status updates the sensor value"""
        assert Humidity.states_from_status({"id": 0, "rh": 45.5}) == [
            {
                "key": "sensorValue",
                "value": 45.5,
                "uiValue": "45.5%",
                "decimalPlaces": 1,
            }
        ]

    def test_zero_humidity(self):
        """Zero is a real reading, not a missing one"""
        assert Humidity.states_from_status({"rh": 0}) == [
            {
                "key": "sensorValue",
                "value": 0,
                "uiValue": "0%",
                "decimalPlaces": 1,
            }
        ]

    def test_partial_status(self):
        """A status without rh leaves the sensor value alone"""
        assert Humidity.states_from_status({"id": 0}) == []

    def test_null_reading(self):
        """A null reading leaves the sensor value alone"""
        assert Humidity.states_from_status({"id": 0, "rh": None}) == []
