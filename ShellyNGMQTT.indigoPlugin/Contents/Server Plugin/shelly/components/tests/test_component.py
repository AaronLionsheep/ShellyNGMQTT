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


class TestPropsFromConfig:
    def test_all_types(self):
        """Each reported value is saved under its dialog field, with numbers as text"""
        config = {
            "name": "Porch",
            "mode": "follow",
            "enable": True,
            "delay": 60.5,
            "limit": 200,
            "threshold_C": 1.0,
        }
        assert Fields.props_from_config(config) == {
            "name": "Porch",
            "mode": "follow",
            "enable": True,
            "delay": "60.5",
            "limit": "200",
            "report-threshold": "1.0",
        }

    def test_missing_keys_get_defaults(self):
        """Keys the device didn't report are blank, or False for a checkbox, so stale values are cleared"""
        assert Fields.props_from_config({}) == {
            "name": "",
            "mode": "",
            "enable": False,
            "delay": "",
            "limit": "",
            "report-threshold": "",
        }

    def test_float_stored_as_text(self):
        """A reported float is stored as text so Indigo's 32-bit number props don't change it"""
        assert Fields.props_from_config({"delay": 38.4732})["delay"] == "38.4732"

    def test_int_stored_as_text(self):
        """A reported int is stored as text like any other number"""
        assert Fields.props_from_config({"delay": 60})["delay"] == "60"

    def test_missing_number_is_blank(self):
        """A number the device didn't report stays blank instead of becoming text"""
        assert Fields.props_from_config({})["delay"] == ""

    def test_none_on_nullable_is_blank(self):
        """A null on a nullable field shows as a blank field, the reverse of blank-to-None on write"""
        props = Fields.props_from_config({"name": None, "limit": None})
        assert props["name"] == ""
        assert props["limit"] == ""

    def test_none_on_non_nullable_is_kept(self):
        """A null on a non-nullable field is saved as reported, since the device shouldn't send one"""
        assert Fields.props_from_config({"mode": None})["mode"] is None

    def test_prop_override(self):
        """A field with a prop is saved under that dialog field instead of the dashed key"""
        props = Fields.props_from_config({"threshold_C": 0.5})
        assert props["report-threshold"] == "0.5"
        assert "threshold-C" not in props

    def test_unknown_keys_ignored(self):
        """Reported keys with no field (like id) don't become props"""
        props = Fields.props_from_config({"id": 0, "extra": "x"})
        assert set(props) == {
            "name",
            "mode",
            "enable",
            "delay",
            "limit",
            "report-threshold",
        }

    def test_no_fields_saves_nothing(self):
        """A component without a config_fields table saves no props"""
        assert Component.props_from_config({"name": "Porch"}) == {}


class TestChangedConfig:
    def test_flat_change(self):
        """Only the settings that differ are kept, so unchanged ones aren't sent"""
        new = {"name": "Porch", "auto_off": True, "auto_off_delay": 60}
        old = {"name": "Porch", "auto_off": False, "auto_off_delay": 60}
        assert Component.changed_config(new, old) == {"auto_off": True}

    def test_nested_change(self):
        """Only the changed key of a nested section is kept, so the device sees one change"""
        new = {"device": {"name": "Garage", "eco_mode": False}}
        old = {"device": {"name": "Shed", "eco_mode": False}}
        assert Component.changed_config(new, old) == {"device": {"name": "Garage"}}

    def test_unchanged_section_dropped(self):
        """A section with no changes is left out, because sending it (like System debug) can require a restart"""
        new = {
            "device": {"name": "Garage"},
            "debug": {"mqtt": {"enable": False}, "udp": {"addr": None}},
        }
        old = {
            "device": {"name": "Shed"},
            "debug": {"mqtt": {"enable": False}, "udp": {"addr": None}},
        }
        assert Component.changed_config(new, old) == {"device": {"name": "Garage"}}

    def test_nothing_changed(self):
        """Identical configs give an empty result so nothing is sent"""
        config = {"name": "Porch", "location": {"lat": 38.4732, "lon": -77.9967}}
        assert Component.changed_config(config, config) == {}

    def test_key_missing_from_old(self):
        """A setting the old config doesn't have counts as changed"""
        assert Component.changed_config({"pass": "secret"}, {}) == {"pass": "secret"}

    def test_section_missing_from_old(self):
        """A whole section the old config doesn't have is kept as a whole"""
        new = {"roam": {"interval": 60}}
        assert Component.changed_config(new, {}) == new

    def test_none_versus_value(self):
        """Clearing a value to None, or setting one that was None, counts as a change"""
        assert Component.changed_config({"name": None}, {"name": "Porch"}) == {
            "name": None
        }
        assert Component.changed_config({"name": "Porch"}, {"name": None}) == {
            "name": "Porch"
        }

    def test_lists_compared_whole(self):
        """A list that differs in any item is sent whole"""
        new = {"ids": [1, 2, 3], "same": [1]}
        old = {"ids": [1, 2], "same": [1]}
        assert Component.changed_config(new, old) == {"ids": [1, 2, 3]}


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
