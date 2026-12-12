import pytest
from shelly.components.component import ConfigField
from shelly.components.functional.cover import Cover
from shelly.components.functional.humidity import Humidity
from shelly.components.functional.illuminance import Illuminance
from shelly.components.functional.input import Input
from shelly.components.functional.light import Light
from shelly.components.functional.pm1 import PM1
from shelly.components.functional.switch import Switch
from shelly.components.functional.temperature import Temperature

LIGHT_REPORTED = {
    "name",
    "in_mode",
    "initial_state",
    "auto_on",
    "auto_on_delay",
    "auto_off",
    "auto_off_delay",
}
METERED_LIGHT_REPORTED = LIGHT_REPORTED | {
    "power_limit",
    "voltage_limit",
    "current_limit",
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
        """Text that isn't a number is kept unchanged, so invalid_numbers can stop the write"""
        props = {**LIGHT_PROPS, "power-limit": "abc", "auto-on-delay": " x "}
        config = Light.config_from_props(props, METERED_LIGHT_REPORTED)

        assert config["power_limit"] == "abc"
        assert config["auto_on_delay"] == "x"

    def test_no_input_id(self):
        """Lights have no input-id setting in their dialog, so none is sent even if reported"""
        config = Light.config_from_props(
            {**LIGHT_PROPS, "input-id": "0"}, LIGHT_REPORTED | {"input_id"}
        )
        assert "input_id" not in config

    def test_unreported_settings_omitted(self):
        """A setting the device didn't report is never sent, including the name"""
        config = Light.config_from_props(LIGHT_PROPS, {"in_mode"})
        assert config == {"in_mode": "dim"}

    def test_empty_name_becomes_null(self):
        """An empty name clears the name on the device"""
        config = Light.config_from_props({**LIGHT_PROPS, "name": ""}, LIGHT_REPORTED)
        assert config["name"] is None

    def test_nothing_reported_sends_nothing(self):
        """With no reported config (not yet read), no keys are sent"""
        assert Light.config_from_props({**LIGHT_PROPS, "power-limit": "5"}, set()) == {}


TEMPERATURE_REPORTED = {"id", "name", "report_thr_C"}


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
        """Text that isn't a number is kept unchanged, so invalid_numbers can stop the write"""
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
        assert Temperature.config_from_props(props, set()) == {}


HUMIDITY_REPORTED = {"id", "name", "report_thr", "offset"}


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
        reported = {"name", "report_thr"}
        config = Humidity.config_from_props({"offset": "1"}, reported)
        assert "offset" not in config

    def test_empty_name_becomes_null(self):
        """An empty name clears the name on the device"""
        config = Humidity.config_from_props({"name": ""}, HUMIDITY_REPORTED)
        assert config["name"] is None


ILLUMINANCE_REPORTED = {"id", "name", "dark_thr", "bright_thr"}


class TestIlluminance:
    def test_settings(self):
        """The name and both thresholds are sent, with numbers as numbers"""
        props = {"name": "Porch", "dark-threshold": "200", "bright-threshold": "300.5"}
        assert Illuminance.config_from_props(props, ILLUMINANCE_REPORTED) == {
            "name": "Porch",
            "dark_thr": 200,
            "bright_thr": 300.5,
        }

    def test_empty_thresholds_are_omitted(self):
        """The thresholds are not nullable, so empty fields leave the device values alone"""
        props = {"name": "Porch", "dark-threshold": "", "bright-threshold": " "}
        assert Illuminance.config_from_props(props, ILLUMINANCE_REPORTED) == {
            "name": "Porch"
        }

    def test_empty_name_becomes_null(self):
        """An empty name clears the name on the device"""
        config = Illuminance.config_from_props({"name": ""}, ILLUMINANCE_REPORTED)
        assert config["name"] is None


INPUT_REPORTED = {"id", "name", "type", "invert"}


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
        reported = {"name", "type"}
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
        assert Input.config_from_props({"name": "Doorbell"}, set()) == {}


SWITCH_FIELDS = {
    "name": ConfigField(nullable=True),
    "in_mode": ConfigField(),
    "initial_state": ConfigField(),
    "auto_on": ConfigField(bool),
    "auto_off": ConfigField(bool),
    "auto_on_delay": ConfigField(float),
    "auto_off_delay": ConfigField(float),
    "input_id": ConfigField(float),
    "power_limit": ConfigField(float, nullable=True),
    "voltage_limit": ConfigField(float, nullable=True),
    "current_limit": ConfigField(float, nullable=True),
}


class TestConfigFields:
    def test_switch(self):
        """Switch sends every Switch.SetConfig setting in its dialog, with nullable name and limits"""
        assert Switch.config_fields == SWITCH_FIELDS

    def test_light(self):
        """Light has the switch settings except input_id, which lights don't have"""
        expected = {k: v for k, v in SWITCH_FIELDS.items() if k != "input_id"}
        assert Light.config_fields == expected

    def test_cover(self):
        """Cover sends its name, input mode, and initial state"""
        assert Cover.config_fields == {
            "name": ConfigField(nullable=True),
            "in_mode": ConfigField(),
            "initial_state": ConfigField(),
        }

    def test_input(self):
        """Input sends its name, type, and invert checkbox"""
        assert Input.config_fields == {
            "name": ConfigField(nullable=True),
            "type": ConfigField(),
            "invert": ConfigField(bool),
        }

    def test_pm1(self):
        """PM1 only has a name, read and written as a nullable string"""
        assert PM1.config_fields == {"name": ConfigField(nullable=True)}

    def test_temperature(self):
        """Temperature's Celsius threshold is read from the report-threshold field"""
        assert Temperature.config_fields == {
            "name": ConfigField(nullable=True),
            "report_thr_C": ConfigField(float, prop="report-threshold"),
        }

    def test_humidity(self):
        """Humidity's threshold is read from the report-threshold field, and its offset from offset"""
        assert Humidity.config_fields == {
            "name": ConfigField(nullable=True),
            "report_thr": ConfigField(float, prop="report-threshold"),
            "offset": ConfigField(float),
        }

    def test_illuminance(self):
        """Illuminance's thresholds are read from the dark-threshold and bright-threshold fields"""
        assert Illuminance.config_fields == {
            "name": ConfigField(nullable=True),
            "dark_thr": ConfigField(float, prop="dark-threshold"),
            "bright_thr": ConfigField(float, prop="bright-threshold"),
        }


ROUND_TRIPS = {
    Switch: {
        "name": None,
        "in_mode": "follow",
        "initial_state": "restore_last",
        "auto_on": False,
        "auto_on_delay": 60,
        "auto_off": True,
        "auto_off_delay": 2.5,
        "input_id": 0,
        "power_limit": 4480,
        "voltage_limit": 280,
        "current_limit": 16,
    },
    Light: {
        "name": "Kitchen",
        "in_mode": "dim",
        "initial_state": "off",
        "auto_on": True,
        "auto_on_delay": 30,
        "auto_off": False,
        "auto_off_delay": 300,
        "power_limit": 200,
        "voltage_limit": 260,
        "current_limit": 1.5,
    },
    Cover: {"name": "Blind", "in_mode": "dual", "initial_state": "stopped"},
    Input: {"name": None, "type": "button", "invert": True},
    PM1: {"name": "Dryer"},
    Temperature: {"name": "Attic", "report_thr_C": 0.5},
    Humidity: {"name": "Basement", "report_thr": 5, "offset": -2.5},
    Illuminance: {"name": "Porch", "dark_thr": 200, "bright_thr": 300},
}


@pytest.mark.parametrize(
    ("component", "config"),
    ROUND_TRIPS.items(),
    ids=lambda v: getattr(v, "__name__", ""),
)
def test_round_trip(component, config):
    """Reading a config into props and writing it back gives the same config, so the table works both ways"""
    props = component.props_from_config(config)
    assert component.config_from_props(props, frozenset(config)) == config
