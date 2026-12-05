import dataclasses
from typing import ClassVar

import pytest
from shelly.components.component import Component, ConfigField


class Fields(Component):
    """A component with one field of each kind"""

    config_fields: ClassVar[dict[str, ConfigField]] = {
        "name": ConfigField(nullable=True),
        "mode": ConfigField(),
        "enable": ConfigField(bool),
        "delay": ConfigField(float),
        "limit": ConfigField(float, nullable=True),
        "threshold_C": ConfigField(float, prop="report-threshold"),
    }


ALL = set(Fields.config_fields)


class TestConfigField:
    def test_defaults(self):
        """A bare field is a non-nullable string read from the key's dashed prop"""
        assert ConfigField() == ConfigField(type=str, nullable=False, prop=None)

    def test_frozen(self):
        """Fields are shared by every component of a class, so they can't be changed"""
        with pytest.raises(dataclasses.FrozenInstanceError):
            ConfigField().nullable = True


class TestConfigFromProps:
    def test_all_types(self):
        """Strings and bools are sent as-is and numbers as numbers, each under its SetConfig key"""
        props = {
            "name": "Porch",
            "mode": "follow",
            "enable": True,
            "delay": "60",
            "limit": "2.5",
            "report-threshold": "1",
        }
        assert Fields.config_from_props(props, ALL) == {
            "name": "Porch",
            "mode": "follow",
            "enable": True,
            "delay": 60,
            "limit": 2.5,
            "threshold_C": 1,
        }

    def test_whole_number_is_int(self):
        """A whole number goes as an int, matching what the device reports"""
        config = Fields.config_from_props({"delay": "60.0"}, {"delay"})
        assert type(config["delay"]) is int

    def test_bool_false_is_sent(self):
        """False is a value, not a blank, so it's sent"""
        assert Fields.config_from_props({"enable": False}, {"enable"}) == {
            "enable": False
        }

    def test_missing_bool_is_false(self):
        """A checkbox missing from the dialog values is sent as False"""
        assert Fields.config_from_props({}, {"enable"}) == {"enable": False}

    def test_blank_nullable_string_is_none(self):
        """A blank nullable string is sent as None, which clears it on the device"""
        assert Fields.config_from_props({"name": ""}, {"name"}) == {"name": None}

    def test_missing_nullable_string_is_none(self):
        """A nullable string missing from the dialog values is sent as None"""
        assert Fields.config_from_props({}, {"name"}) == {"name": None}

    def test_blank_string_is_sent(self):
        """A blank non-nullable string is sent as typed so the device's error is logged"""
        assert Fields.config_from_props({"mode": ""}, {"mode"}) == {"mode": ""}

    def test_blank_nullable_number_is_none(self):
        """A blank nullable number is sent as None, which restores the device default"""
        assert Fields.config_from_props({"limit": " "}, {"limit"}) == {"limit": None}

    def test_blank_number_is_left_out(self):
        """A blank non-nullable number is left out so the device keeps its value"""
        assert Fields.config_from_props({"delay": ""}, {"delay"}) == {}

    def test_missing_number_is_left_out(self):
        """A non-nullable number missing from the dialog values is left out"""
        assert Fields.config_from_props({}, {"delay"}) == {}

    def test_invalid_number_is_sent_as_typed(self):
        """Text that isn't a number is sent as typed so the device rejects it and the error is logged"""
        props = {"delay": " soon ", "limit": "abc"}
        assert Fields.config_from_props(props, {"delay", "limit"}) == {
            "delay": "soon",
            "limit": "abc",
        }

    def test_prop_override(self):
        """A field with a prop reads that dialog field instead of the dashed key"""
        props = {"report-threshold": "0.5", "threshold-C": "9"}
        assert Fields.config_from_props(props, {"threshold_C"}) == {"threshold_C": 0.5}

    def test_unreported_keys_not_sent(self):
        """A key the device didn't report is never sent, whatever the dialog says"""
        props = {"name": "Porch", "delay": "60", "limit": ""}
        assert Fields.config_from_props(props, {"delay"}) == {"delay": 60}

    def test_nothing_reported_sends_nothing(self):
        """Before the config has been read, no keys are sent"""
        assert Fields.config_from_props({"name": "Porch"}, frozenset()) == {}

    def test_reported_keys_without_fields_ignored(self):
        """A reported key with no field (like id) is never sent"""
        assert Fields.config_from_props({"id": "0"}, {"id"}) == {}

    def test_no_fields_sends_nothing(self):
        """A component without a config_fields table sends an empty config"""
        assert Component.config_from_props({"name": "Porch"}, {"name"}) == {}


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
