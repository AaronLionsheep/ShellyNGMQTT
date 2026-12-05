import pytest
from shelly.components.component import Component
from shelly.components.functional.humidity import Humidity
from shelly.components.functional.input import Input
from shelly.components.functional.light import Light
from shelly.components.functional.temperature import Temperature


def test_component_has_no_default():
    """A component that can't be written must say so instead of sending an empty config"""
    with pytest.raises(NotImplementedError):
        Component.config_from_props({}, {})


class TestNumberFromProp:
    @pytest.mark.parametrize(
        ("value", "number"),
        [("60", 60), ("2.5", 2.5), ("60.0", 60), (" 8 ", 8), ("-2", -2), (5, 5)],
    )
    def test_numbers(self, value, number):
        """Numbers are sent as numbers, and whole ones as ints, because the device rejects numeric strings"""
        result = Component.number_from_prop(value)
        assert result == number
        assert type(result) is type(number)

    @pytest.mark.parametrize("value", ["", "  "])
    def test_blank(self, value):
        """A blank field is None so each builder decides whether to reset or leave out the key"""
        assert Component.number_from_prop(value) is None

    def test_not_a_number(self):
        """Text that isn't a number is sent as typed so the device rejects it and the error is logged"""
        assert Component.number_from_prop(" abc ") == "abc"


LIGHT_REPORTED = {
    "name": "Kitchen",
    "in_mode": "dim",
    "initial_state": "off",
    "auto_on": False,
    "auto_on_delay": 60.0,
    "auto_off": True,
    "auto_off_delay": 300.0,
}
METERED_LIGHT_REPORTED = {
    **LIGHT_REPORTED,
    "power_limit": 200,
    "voltage_limit": 260,
    "current_limit": 1.5,
}
LIGHT_PROPS = {
    "name": "Kitchen",
    "in-mode": "dim",
    "initial-state": "off",
    "auto-on": False,
    "auto-on-delay": "60",
    "auto-off": True,
    "auto-off-delay": "300",
}


class TestLight:
    def test_unmetered_omits_limits(self):
        """Dimmers without power metering don't report limits, so none are written back"""
        props = {
            **LIGHT_PROPS,
            "power-limit": "",
            "voltage-limit": "",
            "current-limit": "",
        }
        assert Light.config_from_props(props, LIGHT_REPORTED) == {
            "name": "Kitchen",
            "in_mode": "dim",
            "initial_state": "off",
            "auto_on": False,
            "auto_on_delay": 60,
            "auto_off": True,
            "auto_off_delay": 300,
        }

    def test_metered_sends_numeric_limits(self):
        """Limits are sent as numbers when the device reports them"""
        props = {
            **LIGHT_PROPS,
            "power-limit": "150",
            "voltage-limit": "250.5",
            "current-limit": "1",
        }
        config = Light.config_from_props(props, METERED_LIGHT_REPORTED)

        assert config["power_limit"] == 150
        assert config["voltage_limit"] == 250.5
        assert config["current_limit"] == 1

    def test_empty_limit_resets_to_null(self):
        """Clearing a limit the device reported sends null to restore the default"""
        props = {
            **LIGHT_PROPS,
            "power-limit": "",
            "voltage-limit": " ",
            "current-limit": "",
        }
        config = Light.config_from_props(props, METERED_LIGHT_REPORTED)

        assert config["power_limit"] is None
        assert config["voltage_limit"] is None
        assert config["current_limit"] is None

    def test_empty_delay_is_omitted(self):
        """Delays are not nullable, so an empty field leaves the device value alone"""
        props = {**LIGHT_PROPS, "auto-on-delay": "", "auto-off-delay": "2.5"}
        config = Light.config_from_props(props, LIGHT_REPORTED)

        assert "auto_on_delay" not in config
        assert config["auto_off_delay"] == 2.5

    def test_invalid_number_is_sent_as_is(self):
        """Text that isn't a number is sent unchanged so the device rejects it and the error is logged"""
        props = {**LIGHT_PROPS, "power-limit": "abc", "auto-on-delay": " x "}
        config = Light.config_from_props(props, METERED_LIGHT_REPORTED)

        assert config["power_limit"] == "abc"
        assert config["auto_on_delay"] == "x"

    def test_no_input_id(self):
        """Lights have no input-id setting in their dialog, so none is sent even if reported"""
        config = Light.config_from_props(
            {**LIGHT_PROPS, "input-id": "0"}, {**LIGHT_REPORTED, "input_id": 0}
        )
        assert "input_id" not in config

    def test_unreported_settings_omitted(self):
        """A setting the device didn't report is never sent, including the name"""
        config = Light.config_from_props(LIGHT_PROPS, {"in_mode": "dim"})
        assert config == {"in_mode": "dim"}

    def test_empty_name_becomes_null(self):
        """An empty name clears the name on the device"""
        config = Light.config_from_props({**LIGHT_PROPS, "name": ""}, LIGHT_REPORTED)
        assert config["name"] is None

    def test_nothing_reported_sends_nothing(self):
        """With no reported config (not yet read), no keys are sent"""
        assert Light.config_from_props({**LIGHT_PROPS, "power-limit": "5"}, {}) == {}


TEMPERATURE_REPORTED = {"id": 0, "name": "Attic", "report_thr_C": 1.0}


class TestTemperature:
    def test_settings(self):
        """The name and Celsius report threshold are sent, with the threshold as a number"""
        props = {"name": "Attic", "report-threshold": "0.5", "unit": "F"}
        assert Temperature.config_from_props(props, TEMPERATURE_REPORTED) == {
            "name": "Attic",
            "report_thr_C": 0.5,
        }

    def test_display_unit_not_sent(self):
        """The display unit is an Indigo setting that the device doesn't have"""
        config = Temperature.config_from_props({"unit": "C"}, TEMPERATURE_REPORTED)
        assert "unit" not in config

    def test_empty_threshold_is_omitted(self):
        """The threshold is not nullable, so an empty field leaves the device value alone"""
        config = Temperature.config_from_props(
            {"name": "Attic", "report-threshold": ""}, TEMPERATURE_REPORTED
        )
        assert "report_thr_C" not in config

    def test_invalid_threshold_is_sent_as_is(self):
        """Text that isn't a number is sent unchanged so the device rejects it and the error is logged"""
        config = Temperature.config_from_props(
            {"report-threshold": "warm"}, TEMPERATURE_REPORTED
        )
        assert config["report_thr_C"] == "warm"

    def test_empty_name_becomes_null(self):
        """An empty name clears the name on the device"""
        config = Temperature.config_from_props({"name": ""}, TEMPERATURE_REPORTED)
        assert config["name"] is None

    def test_nothing_reported_sends_nothing(self):
        """With no reported config (not yet read), no keys are sent"""
        props = {"name": "Attic", "report-threshold": "0.5"}
        assert Temperature.config_from_props(props, {}) == {}


HUMIDITY_REPORTED = {"id": 0, "name": "Basement", "report_thr": 5.0, "offset": 0.0}


class TestHumidity:
    def test_settings(self):
        """The name, report threshold, and offset are sent, with numbers as numbers"""
        props = {"name": "Basement", "report-threshold": "5", "offset": "-2.5"}
        assert Humidity.config_from_props(props, HUMIDITY_REPORTED) == {
            "name": "Basement",
            "report_thr": 5,
            "offset": -2.5,
        }

    def test_empty_numbers_are_omitted(self):
        """The threshold and offset are not nullable, so empty fields leave the device values alone"""
        props = {"name": "Basement", "report-threshold": "", "offset": " "}
        assert Humidity.config_from_props(props, HUMIDITY_REPORTED) == {
            "name": "Basement"
        }

    def test_unreported_offset_omitted(self):
        """A device that doesn't report an offset never gets one"""
        reported = {"name": "Basement", "report_thr": 5.0}
        config = Humidity.config_from_props({"offset": "1"}, reported)
        assert "offset" not in config

    def test_empty_name_becomes_null(self):
        """An empty name clears the name on the device"""
        config = Humidity.config_from_props({"name": ""}, HUMIDITY_REPORTED)
        assert config["name"] is None


INPUT_REPORTED = {"id": 0, "name": None, "type": "switch", "invert": False}


class TestInput:
    def test_settings(self):
        """The name, type, and invert setting are sent under their SetConfig keys"""
        props = {"name": "Doorbell", "type": "button", "invert": True}
        assert Input.config_from_props(props, INPUT_REPORTED) == {
            "name": "Doorbell",
            "type": "button",
            "invert": True,
        }

    def test_unreported_invert_omitted(self):
        """An input that doesn't report invert never gets it written back"""
        reported = {"name": None, "type": "analog"}
        props = {"name": "Level", "type": "analog", "invert": True}
        assert Input.config_from_props(props, reported) == {
            "name": "Level",
            "type": "analog",
        }

    def test_empty_name_becomes_null(self):
        """An empty name clears the name on the device"""
        assert Input.config_from_props({"name": ""}, INPUT_REPORTED)["name"] is None

    def test_nothing_reported_sends_nothing(self):
        """With no reported config (not yet read), no keys are sent"""
        assert Input.config_from_props({"name": "Doorbell"}, {}) == {}
