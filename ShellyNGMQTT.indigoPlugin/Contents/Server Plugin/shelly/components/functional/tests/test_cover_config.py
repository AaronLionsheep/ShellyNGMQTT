from shelly.components.functional.cover import Cover

VALUES = {"name": "Blind", "in-mode": "dual", "initial-state": "stopped"}
REPORTED = {"name", "in_mode", "initial_state"}


def test_config_from_props_with_in_mode():
    """in_mode is written back when the device reported it"""
    assert Cover.config_from_props(VALUES, REPORTED) == {
        "name": "Blind",
        "in_mode": "dual",
        "initial_state": "stopped",
    }


def test_config_from_props_without_in_mode():
    """in_mode is left out when no input is linked, so the device never gets an empty value"""
    reported = {"name", "initial_state"}
    assert Cover.config_from_props(VALUES, reported) == {
        "name": "Blind",
        "initial_state": "stopped",
    }


def test_config_from_props_nothing_reported():
    """Before the device has reported its config, no keys are sent"""
    assert Cover.config_from_props(VALUES, set()) == {}


def test_config_from_props_empty_name_becomes_null():
    """An empty name clears the name on the device, matching the switch"""
    assert Cover.config_from_props({**VALUES, "name": ""}, REPORTED)["name"] is None


def test_error_state_full_status_with_errors():
    """A full status with errors sets them, joined for the Indigo error state"""
    status = {"errors": ["overtemp", "overpower"]}
    assert Cover.error_state_to_set(status, True, "") == "overtemp, overpower"


def test_error_state_full_status_without_errors_clears():
    """A full status without errors means none are present, so a set error is cleared"""
    assert Cover.error_state_to_set({"current_pos": 50}, True, "overtemp") == ""


def test_error_state_partial_status_with_errors():
    """A partial status that reports errors sets them"""
    assert Cover.error_state_to_set({"errors": ["overtemp"]}, False, "") == "overtemp"


def test_error_state_partial_status_without_errors_leaves_alone():
    """A position update carries no errors key, so a persisting error is kept"""
    assert Cover.error_state_to_set({"current_pos": 50}, False, "overtemp") is None


def test_error_state_cleared_errors():
    """An empty or null errors list in a partial status clears the error state"""
    assert Cover.error_state_to_set({"errors": []}, False, "overtemp") == ""
    assert Cover.error_state_to_set({"errors": None}, False, "overtemp") == ""


def test_error_state_unchanged_makes_no_call():
    """Reporting the state the device already has returns None so no server call is made"""
    assert Cover.error_state_to_set({"errors": ["overtemp"]}, True, "overtemp") is None
    assert Cover.error_state_to_set({"current_pos": 1}, True, "") is None
    assert Cover.error_state_to_set({"errors": []}, False, "") is None
