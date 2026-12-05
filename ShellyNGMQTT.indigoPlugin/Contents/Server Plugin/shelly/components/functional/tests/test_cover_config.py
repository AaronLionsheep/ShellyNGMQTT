from shelly.components.functional.cover import Cover

VALUES = {"name": "Blind", "in-mode": "dual", "initial-state": "stopped"}
REPORTED = {"name": None, "in_mode": "single", "initial_state": "open"}


def test_config_from_props_with_in_mode():
    """in_mode is written back when the device reported it"""
    assert Cover.config_from_props(VALUES, REPORTED) == {
        "name": "Blind",
        "in_mode": "dual",
        "initial_state": "stopped",
    }


def test_config_from_props_without_in_mode():
    """in_mode is left out when no input is linked, so the device never gets an empty value"""
    reported = {"name": None, "initial_state": "open"}
    assert Cover.config_from_props(VALUES, reported) == {
        "name": "Blind",
        "initial_state": "stopped",
    }


def test_config_from_props_nothing_reported():
    """Before the device has reported its config, no keys are sent"""
    assert Cover.config_from_props(VALUES, {}) == {}


def test_config_from_props_empty_name_becomes_null():
    """An empty name clears the name on the device, matching the switch"""
    assert Cover.config_from_props({**VALUES, "name": ""}, REPORTED)["name"] is None
