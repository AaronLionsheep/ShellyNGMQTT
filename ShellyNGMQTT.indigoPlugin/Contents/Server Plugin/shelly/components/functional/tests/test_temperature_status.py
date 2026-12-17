from shelly.components.functional.temperature import Temperature


class TestStatesFromStatus:
    def test_full_status_fahrenheit(self):
        """A full status updates both readings and shows Fahrenheit as the sensor value"""
        states = Temperature.states_from_status({"id": 0, "tC": 20.0, "tF": 68.0}, "F")
        assert [s["key"] for s in states] == [
            "temperature_f",
            "temperature_c",
            "sensorValue",
        ]
        assert states[-1]["value"] == 68.0
        assert states[-1]["uiValue"] == "68.0 °F"

    def test_full_status_celsius(self):
        """The Celsius unit shows the Celsius reading as the sensor value"""
        states = Temperature.states_from_status({"tC": 20.0, "tF": 68.0}, "C")
        assert {s["key"]: s for s in states}["sensorValue"] == {
            "key": "sensorValue",
            "value": 20.0,
            "uiValue": "20.0 °C",
            "decimalPlaces": 1,
        }

    def test_default_unit_is_fahrenheit(self):
        """A new device has no unit yet, so Fahrenheit is the default"""
        states = Temperature.states_from_status({"tC": 20.0, "tF": 68.0})
        assert {s["key"]: s for s in states}["sensorValue"]["value"] == 68.0

    def test_partial_status(self):
        """A status with only tC leaves the Fahrenheit states and a Fahrenheit sensor value alone"""
        states = Temperature.states_from_status({"id": 0, "tC": 20.0}, "F")
        assert [s["key"] for s in states] == ["temperature_c"]

    def test_partial_status_chosen_unit(self):
        """A status with only the chosen unit's reading updates the sensor value"""
        states = Temperature.states_from_status({"tC": 20.0}, "C")
        assert [s["key"] for s in states] == ["temperature_c", "sensorValue"]

    def test_null_readings(self):
        """Null readings, sent when out of range, leave every state alone"""
        assert Temperature.states_from_status({"tC": None, "tF": None}, "C") == []

    def test_empty_status(self):
        """A status with no readings updates nothing"""
        assert Temperature.states_from_status({"id": 0}) == []
