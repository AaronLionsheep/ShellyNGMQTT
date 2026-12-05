from shelly.components.functional.switch import Switch

UNMETERED = {
    "name": "Lamp",
    "in_mode": "follow",
    "initial_state": "off",
    "auto_on": False,
    "auto_on_delay": 60.0,
    "auto_off": False,
    "auto_off_delay": 60.0,
}
METERED = {**UNMETERED, "power_limit": 2800, "voltage_limit": 280, "current_limit": 10}


def build(values, reported):
    """Build a config from dialog values layered over the default dialog fields"""
    base = {
        "name": "Lamp",
        "in-mode": "follow",
        "initial-state": "off",
        "auto-on": False,
        "auto-on-delay": "60",
        "auto-off": False,
        "auto-off-delay": "60",
    }
    return Switch.config_from_props({**base, **values}, reported)


def test_unmetered_omits_limits_and_input_id():
    """Switches that don't report limits or input_id never get them written back"""
    config = build(
        {"input-id": "", "power-limit": "", "voltage-limit": "", "current-limit": ""},
        UNMETERED,
    )
    assert config == {
        "name": "Lamp",
        "in_mode": "follow",
        "initial_state": "off",
        "auto_on": False,
        "auto_on_delay": 60,
        "auto_off": False,
        "auto_off_delay": 60,
    }


def test_metered_sends_numeric_limits():
    """Limits are sent as numbers, not strings, when the device reports them"""
    config = build(
        {"power-limit": "2000", "voltage-limit": "250.5", "current-limit": "8"},
        METERED,
    )
    assert config["power_limit"] == 2000
    assert config["voltage_limit"] == 250.5
    assert config["current_limit"] == 8
    assert "input_id" not in config


def test_empty_limit_resets_to_null():
    """Clearing a limit the device reported sends null to restore the default"""
    config = build(
        {"power-limit": "", "voltage-limit": " ", "current-limit": ""}, METERED
    )
    assert config["power_limit"] is None
    assert config["voltage_limit"] is None
    assert config["current_limit"] is None


def test_input_id_sent_as_number_when_reported():
    """input_id is sent as an integer when the device reports it"""
    config = build({"input-id": "1"}, {**UNMETERED, "input_id": 0})
    assert config["input_id"] == 1


def test_empty_input_id_is_omitted():
    """input_id is not nullable, so clearing it leaves the device value alone"""
    config = build({"input-id": ""}, {**UNMETERED, "input_id": 0})
    assert "input_id" not in config


def test_empty_delay_is_omitted():
    """Delays are not nullable, so an empty field leaves the device value alone"""
    config = build({"auto-on-delay": "", "auto-off-delay": "2.5"}, UNMETERED)
    assert "auto_on_delay" not in config
    assert config["auto_off_delay"] == 2.5


def test_invalid_number_is_sent_as_is():
    """Text that isn't a number is sent unchanged so the device rejects it and the error is logged"""
    config = build(
        {"power-limit": "abc", "auto-on-delay": " x ", "input-id": "y"},
        {**METERED, "input_id": 0},
    )
    assert config["power_limit"] == "abc"
    assert config["auto_on_delay"] == "x"
    assert config["input_id"] == "y"


def test_empty_name_becomes_null():
    """An empty name clears the name on the device"""
    assert build({"name": ""}, UNMETERED)["name"] is None


def test_name_kept():
    """A non-empty name is sent unchanged"""
    assert build({"name": "Porch"}, UNMETERED)["name"] == "Porch"


def test_unreported_name_is_omitted():
    """name follows the same rule as every other key and is only sent when reported"""
    assert "name" not in build({"name": "Porch"}, {"in_mode": "follow"})


def test_nothing_reported_sends_nothing():
    """With no reported config (not yet read), no keys are sent"""
    assert build({"power-limit": "5"}, {}) == {}
