import pytest
from shelly.components.functional.illuminance import Illuminance


class TestStatesFromStatus:
    def test_full_status(self):
        """A full status updates the lux reading and the illumination level"""
        status = {"id": 0, "lux": 350, "illumination": "bright"}
        assert Illuminance.states_from_status(status) == [
            {
                "key": "sensorValue",
                "value": 350,
                "uiValue": "350 lux",
                "decimalPlaces": 0,
            },
            {"key": "illumination", "value": "bright", "uiValue": "Bright"},
        ]

    def test_fractional_lux(self):
        """A lux reading with decimals is passed through unchanged"""
        states = Illuminance.states_from_status({"lux": 12.5, "illumination": "dark"})
        assert states[0]["value"] == 12.5
        assert states[0]["uiValue"] == "12.5 lux"

    def test_zero_lux(self):
        """Zero lux is a real reading, not a missing one"""
        states = Illuminance.states_from_status({"lux": 0, "illumination": "dark"})
        assert states[0]["value"] == 0
        assert states[0]["uiValue"] == "0 lux"

    @pytest.mark.parametrize("level", ["dark", "twilight", "bright"])
    def test_each_level(self, level):
        """Each illumination level is passed through with a title-case UI value"""
        assert Illuminance.states_from_status({"illumination": level}) == [
            {"key": "illumination", "value": level, "uiValue": level.title()}
        ]

    @pytest.mark.parametrize("illumination", [None, "", "blinding", "BRIGHT", 1])
    def test_null_or_unknown_level_skipped(self, illumination):
        """A null or unexpected level is skipped so the level and its per-level states stay as they were"""
        states = Illuminance.states_from_status({"illumination": illumination})
        assert states == []

    def test_null_values(self):
        """A sensor that can't be read reports null, which clears the reading and keeps the level"""
        status = {"id": 0, "lux": None, "illumination": None}
        assert Illuminance.states_from_status(status) == [
            {"key": "sensorValue", "value": None, "uiValue": "", "decimalPlaces": 0},
        ]

    def test_partial_status(self):
        """A notification with only one changed value leaves the other state alone"""
        assert Illuminance.states_from_status({"lux": 10}) == [
            {"key": "sensorValue", "value": 10, "uiValue": "10 lux", "decimalPlaces": 0}
        ]
        assert Illuminance.states_from_status({"illumination": "dark"}) == [
            {"key": "illumination", "value": "dark", "uiValue": "Dark"}
        ]

    def test_errors_ignored(self):
        """Errors in the status don't change the states, the reading is still shown"""
        status = {"lux": 350, "illumination": "bright", "errors": ["out_of_range"]}
        assert len(Illuminance.states_from_status(status)) == 2

    def test_empty_status(self):
        """A status without readings updates nothing"""
        assert Illuminance.states_from_status({"id": 0}) == []


class TestStateImage:
    @pytest.mark.parametrize("level", ["twilight", "bright"])
    def test_light_shows_lit_icon(self, indigo, level):
        """Twilight and bright show the lit light sensor icon so a glance tells light from dark"""
        assert Illuminance.state_image(level) == indigo.kStateImageSel.LightSensorOn

    @pytest.mark.parametrize("level", ["dark", "", None])
    def test_dark_or_unknown_shows_unlit_icon(self, indigo, level):
        """Dark, or no level yet, shows the unlit icon rather than claiming there's light"""
        assert Illuminance.state_image(level) == indigo.kStateImageSel.LightSensor


class TestShowsLux:
    def test_default_is_illumination(self):
        """New devices show the level, since every sensor reports one but some never report lux"""
        assert not Illuminance.shows_lux({})

    def test_lux_selected(self):
        """Choosing Lux turns on the sensor value"""
        assert Illuminance.shows_lux({"display-state": "lux"})

    def test_illumination_selected(self):
        """Choosing Illumination leaves the sensor value off"""
        assert not Illuminance.shows_lux({"display-state": "illumination"})
