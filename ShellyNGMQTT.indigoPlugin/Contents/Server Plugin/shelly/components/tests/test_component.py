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


class Nested(Component):
    """A component with nested, read-only, and write-only fields, sharing another device's props"""

    config_prop_prefix = "sys-"
    config_fields: ClassVar[dict[str, ConfigField]] = {
        "device.name": ConfigField(nullable=True),
        "device.mac": ConfigField(read_only=True),
        "debug.mqtt.enable": ConfigField(bool),
        "debug.udp.addr": ConfigField(nullable=True, prop="udp-address"),
        "ap.pass": ConfigField(write_only=True),
        "roam.interval": ConfigField(float),
    }


NESTED_CONFIG = {
    "device": {"name": "Garage", "mac": "AABBCCDDEEFF"},
    "debug": {"mqtt": {"enable": True}, "udp": {"addr": None}},
    "ap": {"ssid": "ShellyAP"},
    "roam": {"interval": 60},
}
NESTED_REPORTED = {
    "device.name",
    "device.mac",
    "debug.mqtt.enable",
    "debug.udp.addr",
    "ap.ssid",
    "roam.interval",
}


class TestConfigField:
    def test_defaults(self):
        """A bare field is a non-nullable string read from the key's dashed prop"""
        assert ConfigField() == ConfigField(
            type=str, nullable=False, prop=None, read_only=False, write_only=False
        )

    def test_frozen(self):
        """Fields are shared by every component of a class, so they can't be changed"""
        with pytest.raises(dataclasses.FrozenInstanceError):
            ConfigField().nullable = True


class TestConfigProp:
    def test_derived(self):
        """Without a prop, the field id is the key with "_" and "." replaced by "-" """
        assert Fields.config_prop("auto_off_delay", ConfigField()) == "auto-off-delay"

    def test_prefix(self):
        """The prefix keeps a component's fields apart from others sharing the same props"""
        field = Nested.config_fields["debug.mqtt.enable"]
        assert Nested.config_prop("debug.mqtt.enable", field) == "sys-debug-mqtt-enable"

    def test_prop_is_full_id(self):
        """A prop is the whole field id, so the prefix isn't added to it"""
        field = Nested.config_fields["debug.udp.addr"]
        assert Nested.config_prop("debug.udp.addr", field) == "udp-address"


class TestFlattenConfig:
    def test_nested(self):
        """Each value is keyed by its dotted path, matching the config_fields keys"""
        assert Component.flatten_config(NESTED_CONFIG) == {
            "device.name": "Garage",
            "device.mac": "AABBCCDDEEFF",
            "debug.mqtt.enable": True,
            "debug.udp.addr": None,
            "ap.ssid": "ShellyAP",
            "roam.interval": 60,
        }

    def test_flat_unchanged(self):
        """A functional component's flat config keeps its keys, so its reported keys don't change"""
        config = {"id": 0, "name": None, "auto_off": False}
        assert Component.flatten_config(config) == config

    def test_lists_and_none_are_values(self):
        """Lists and nulls are values, not sections, so they count as reported"""
        config = {"ids": [1, 2], "udp": None}
        assert Component.flatten_config(config) == config

    def test_empty_section_left_out(self):
        """A section with nothing in it has no values to report"""
        assert Component.flatten_config({"roam": {}, "name": "x"}) == {"name": "x"}

    def test_empty(self):
        """An empty config has no reported keys"""
        assert Component.flatten_config({}) == {}


NESTED_PROPS = {
    "sys-device-name": "Garage",
    "sys-device-mac": "AABBCCDDEEFF",
    "sys-debug-mqtt-enable": True,
    "udp-address": "",
    "sys-ap-pass": "secret",
    "sys-roam-interval": "60",
}


class TestNestedConfigFromProps:
    def test_sent_nested(self):
        """Dotted keys are sent nested in their sections, the shape SetConfig expects"""
        assert Nested.config_from_props(NESTED_PROPS, NESTED_REPORTED) == {
            "device": {"name": "Garage"},
            "debug": {"mqtt": {"enable": True}, "udp": {"addr": None}},
            "ap": {"pass": "secret"},
            "roam": {"interval": 60},
        }

    def test_read_only_not_sent(self):
        """A read-only value is never sent, even though the device reported it"""
        config = Nested.config_from_props(NESTED_PROPS, NESTED_REPORTED)
        assert "mac" not in config["device"]

    def test_write_only_sent_unreported(self):
        """A write-only value is sent although GetConfig never reports it"""
        config = Nested.config_from_props(NESTED_PROPS, frozenset())
        assert config == {"ap": {"pass": "secret"}}

    @pytest.mark.parametrize("value", ["", None])
    def test_blank_write_only_left_out(self, value):
        """A blank write-only value is left out, because the dialog never shows the saved one"""
        props = {**NESTED_PROPS, "sys-ap-pass": value}
        assert "ap" not in Nested.config_from_props(props, NESTED_REPORTED)

    def test_unreported_nested_key_not_sent(self):
        """The reported-keys rule applies to each nested value, not to whole sections"""
        reported = NESTED_REPORTED - {"debug.udp.addr"}
        config = Nested.config_from_props(NESTED_PROPS, reported)
        assert config["debug"] == {"mqtt": {"enable": True}}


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
        """Text that isn't a number is kept as typed, so invalid_numbers can stop the write"""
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


class TestNestedPropsFromConfig:
    def test_nested(self):
        """Nested values are saved under their derived or explicit field ids"""
        assert Nested.props_from_config(NESTED_CONFIG) == {
            "sys-device-name": "Garage",
            "sys-device-mac": "AABBCCDDEEFF",
            "sys-debug-mqtt-enable": True,
            "udp-address": "",
            "sys-ap-pass": "",
            "sys-roam-interval": "60",
        }

    def test_write_only_cleared(self):
        """A write-only field is always saved blank, so a typed password isn't kept in the props"""
        config = {**NESTED_CONFIG, "ap": {"pass": "leaked"}}
        assert Nested.props_from_config(config)["sys-ap-pass"] == ""

    def test_missing_section(self):
        """Values in a section the device didn't report get blank defaults"""
        props = Nested.props_from_config({})
        assert props["sys-device-name"] == ""
        assert props["sys-debug-mqtt-enable"] is False

    def test_round_trip(self):
        """Props read from a config build the same config back, so an unchanged write sends nothing"""
        props = Nested.props_from_config(NESTED_CONFIG)
        assert Nested.config_from_props(props, NESTED_REPORTED) == {
            "device": {"name": "Garage"},
            "debug": {"mqtt": {"enable": True}, "udp": {"addr": None}},
            "roam": {"interval": 60},
        }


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

    def test_none_missing_from_old(self):
        """A None the old config doesn't have is a change, like a null password clearing a saved one"""
        assert Component.changed_config({"pass": None}, {}) == {"pass": None}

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


class ReadOnlyNumber(Component):
    """A component with a read-only number, which is never sent"""

    config_fields: ClassVar[dict[str, ConfigField]] = {
        "uptime": ConfigField(float, read_only=True),
    }


class TestInvalidNumbers:
    def test_valid(self):
        """Whole numbers, decimals, and negatives are all numbers"""
        props = {"delay": "60", "limit": "-2.5", "report-threshold": " 1 "}
        assert Fields.invalid_numbers(props, ALL) == []

    def test_text(self):
        """The device ignores a number sent as text without an error, so the field is caught here"""
        assert Fields.invalid_numbers({"delay": "abc"}, ALL) == ["delay"]

    def test_each_field_named(self):
        """Every invalid field is named, in table order, so one write reports them all"""
        props = {"report-threshold": "x", "delay": "soon", "limit": "lots"}
        assert Fields.invalid_numbers(props, ALL) == ["delay", "limit", "threshold_C"]

    def test_blank_allowed(self):
        """A blank number is cleared or left out, not refused"""
        assert Fields.invalid_numbers({"delay": "", "limit": " "}, ALL) == []

    def test_missing_allowed(self):
        """A number missing from the dialog values counts as blank"""
        assert Fields.invalid_numbers({}, ALL) == []

    def test_text_fields_ignored(self):
        """Only number fields are checked, so text like a name is never refused"""
        assert Fields.invalid_numbers({"name": "abc", "mode": "x"}, ALL) == []

    def test_unreported_ignored(self):
        """A field the device didn't report isn't sent, so it doesn't stop the write"""
        assert Fields.invalid_numbers({"delay": "abc"}, {"limit"}) == []

    def test_read_only_ignored(self):
        """A read-only number is never sent, so it doesn't stop the write"""
        assert ReadOnlyNumber.invalid_numbers({"uptime": "abc"}, {"uptime"}) == []

    def test_nested(self):
        """Nested fields are named by their dotted key and read from their derived prop"""
        props = {"sys-roam-interval": "often"}
        assert Nested.invalid_numbers(props, NESTED_REPORTED) == ["roam.interval"]


class TestConfigErrors:
    def test_invalid_numbers(self):
        """Each number field that isn't a number gets a message, keyed by config key"""
        assert Fields.config_errors({"delay": "soon", "limit": "1"}, ALL) == {
            "delay": "must be a number"
        }

    def test_none(self):
        """Valid settings have no errors, so the write goes ahead"""
        assert Fields.config_errors({"delay": "60"}, ALL) == {}


class TestDescribeConfig:
    def test_values_as_sent(self):
        """Each setting is shown by dotted key with its value as JSON, as the device receives it"""
        config = {
            "device": {"name": "Garage"},
            "debug": {"mqtt": {"enable": False}, "udp": {"addr": None}},
            "roam": {"interval": 30},
        }
        assert Nested.describe_config(config) == (
            'device.name = "Garage", debug.mqtt.enable = false, '
            "debug.udp.addr = null, roam.interval = 30"
        )

    def test_password_hidden(self):
        """A write-only value like a password is never logged"""
        assert (
            Nested.describe_config({"ap": {"pass": "secret"}}) == "ap.pass = (hidden)"
        )

    def test_removed_password_shown(self):
        """An empty write-only value means the password was removed, which isn't secret"""
        assert Nested.describe_config({"ap": {"pass": ""}}) == 'ap.pass = ""'

    def test_key_without_field(self):
        """A key with no field (like an SSID added alongside a password) is shown as sent"""
        assert Nested.describe_config({"ap": {"ssid": "Home"}}) == 'ap.ssid = "Home"'

    def test_unicode_kept(self):
        """Names are shown as typed instead of as escape codes"""
        assert Fields.describe_config({"name": "Café"}) == 'name = "Café"'

    def test_empty(self):
        """An empty config describes as nothing"""
        assert Fields.describe_config({}) == ""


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
        """Text that isn't a number is kept as typed, so invalid_numbers can stop the write"""
        assert Component.number_from_prop(" abc ") == "abc"


class TestErrorsFromStatus:
    @pytest.mark.parametrize(
        "status",
        [
            {"id": 0, "output": False, "errors": ["overvoltage"]},
            {"output": False, "errors": ["overvoltage"]},
        ],
    )
    def test_errors(self, status):
        """Errors in a full or partial status are returned so the device shows them"""
        assert Component.errors_from_status(status) == ["overvoltage"]

    def test_several_errors(self):
        """Every reported error is kept, in the device's order"""
        status = {"id": 0, "errors": ["overtemp", "overpower"]}
        assert Component.errors_from_status(status) == ["overtemp", "overpower"]

    def test_full_status_without_errors(self):
        """A full status leaves errors out when there are none, so it clears them"""
        assert Component.errors_from_status({"id": 0, "output": True}) == []

    def test_errors_cleared(self):
        """A partial status sends an empty list once errors clear, so it clears them"""
        assert Component.errors_from_status({"errors": []}) == []

    def test_null_errors(self):
        """A null errors value means no errors instead of failing to join"""
        assert Component.errors_from_status({"errors": None}) == []

    @pytest.mark.parametrize("status", [{"apower": 0.0}, {}])
    def test_partial_status_without_errors(self, status):
        """A partial status without errors says nothing, so the error state is left alone"""
        assert Component.errors_from_status(status) is None
