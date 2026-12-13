import pytest
from shelly.components.component import Component
from shelly.components.system.plugs_ui import PlugPMUI, PlugsUI, PlugUKUI
from shelly.devices.mqtt.shelly_plug import (
    ShellyPlusPlug,
    ShellyPlusPlugS,
    ShellyPlusPlugUK,
)

# A GetConfig response shaped like the Plug S Gen3 documentation example
CONFIG = {
    "leds": {
        "mode": "power",
        "colors": {
            "switch:0": {
                "on": {"rgb": [0.0, 100.0, 0.0], "brightness": 100.0},
                "off": {"rgb": [100.0, 0.0, 0.0], "brightness": 50.0},
            },
            "power": {"brightness": 100.0},
        },
        "night_mode": {
            "enable": False,
            "brightness": 10.0,
            "active_between": ["22:00", "06:00"],
        },
    },
    "controls": {"switch:0": {"in_mode": "momentary"}},
}
REPORTED = frozenset(Component.flatten_config(CONFIG))


class PowerStripUI(PlugsUI):
    """The shape the Power Strip's POWERSTRIP_UI would take"""

    control_ids = (0, 1, 2, 3)


class TestProps:
    def test_props(self):
        """Colors are shown as color picker hex and the period as comma separated text"""
        props = PlugsUI.props_from_config(CONFIG)

        assert props["plugs-ui-leds-mode"] == "power"
        assert props["plugs-ui-leds-colors-switch-0-on-rgb"] == "00 FF 00"
        assert props["plugs-ui-leds-colors-switch-0-off-brightness"] == "50.0"
        assert props["plugs-ui-leds-colors-power-brightness"] == "100.0"
        assert props["plugs-ui-leds-night-mode-enable"] is False
        assert props["plugs-ui-leds-night-mode-active-between"] == "22:00, 06:00"
        assert props["plugs-ui-controls-switch-0-in-mode"] == "momentary"

    def test_null_rgb(self):
        """A null rgb is shown as a blank field"""
        config = {"leds": {"colors": {"switch:0": {"on": {"rgb": None}}}}}

        props = PlugsUI.props_from_config(config)

        assert props["plugs-ui-leds-colors-switch-0-on-rgb"] == ""

    def test_missing_fields(self):
        """Settings the device doesn't report are blank"""
        props = PlugsUI.props_from_config({"leds": {"mode": "off"}})

        assert props["plugs-ui-leds-mode"] == "off"
        assert props["plugs-ui-leds-colors-switch-0-on-rgb"] == ""
        assert props["plugs-ui-leds-night-mode-enable"] is False

    def test_does_not_change_config(self):
        """Converting lists to text never edits the response the device sent"""
        PlugsUI.props_from_config(CONFIG)

        assert CONFIG["leds"]["colors"]["switch:0"]["on"]["rgb"] == [0.0, 100.0, 0.0]


class TestColors:
    @pytest.mark.parametrize(
        ("rgb", "text"),
        [
            ([0, 0, 0], "00 00 00"),
            ([100, 100, 100], "FF FF FF"),
            ([0, 100, 50], "00 FF 80"),
            ([0.0, 100.0, 0.0], "00 FF 00"),
        ],
    )
    def test_rgb_to_hex(self, rgb, text):
        """Shelly's 0-100 channels scale to the picker's 00-FF, rounded, in upper case"""
        assert PlugsUI.rgb_to_hex(rgb) == text

    @pytest.mark.parametrize(
        "rgb",
        [None, [], [1, 2], [1, 2, 3, 4], [101, 0, 0], [-1, 0, 0], ["a", 0, 0], "x"],
    )
    def test_rgb_to_hex_invalid(self, rgb):
        """A null or malformed color shows as an empty picker instead of raising"""
        assert PlugsUI.rgb_to_hex(rgb) == ""

    @pytest.mark.parametrize(
        ("text", "rgb"),
        [
            ("00 00 00", [0, 0, 0]),
            ("FF FF FF", [100, 100, 100]),
            ("ff ff ff", [100, 100, 100]),
            ("80 00 Ff", [50, 0, 100]),
            ("  80  00  FF ", [50, 0, 100]),
        ],
    )
    def test_hex_to_rgb(self, text, rgb):
        """The picker's hex scales to 0-100 whole numbers, in either case"""
        assert PlugsUI.hex_to_rgb(text) == rgb

    @pytest.mark.parametrize(
        "text",
        ["", "80 00", "80 00 FF 00", "8 0 F", "GG 00 00", "#8000FF", "800 0 FF", None],
    )
    def test_hex_to_rgb_invalid(self, text):
        """Text that isn't three two-digit hex channels gives None"""
        assert PlugsUI.hex_to_rgb(text) is None

    def test_round_trip_every_channel_value(self):
        """Every whole 0-100 channel survives a trip through the picker's hex"""
        for value in range(101):
            text = PlugsUI.rgb_to_hex([value, value, value])
            assert PlugsUI.hex_to_rgb(text) == [value] * 3

    def test_invalid_color_kept_for_errors(self):
        """A malformed color is kept as typed instead of becoming null, so it can't be written silently"""
        props = props_with(**{"leds-colors-switch-0-on-rgb": "zz"})

        config = PlugsUI.config_from_props(props, REPORTED)

        assert config["leds"]["colors"]["switch:0"]["on"]["rgb"] == "zz"


class TestSettings:
    def test_round_trip(self):
        """Props read from a config build the same config, so an unedited dialog writes nothing"""
        props = PlugsUI.props_from_config(CONFIG)

        config = PlugsUI.config_from_props(props, REPORTED)

        assert PlugsUI.changed_config(config, config) == {}
        assert config["leds"]["colors"]["switch:0"]["on"]["rgb"] == [0, 100, 0]
        assert config["leds"]["night_mode"]["active_between"] == ["22:00", "06:00"]
        assert config["controls"] == {"switch:0": {"in_mode": "momentary"}}
        assert config["leds"]["colors"]["power"] == {"brightness": 100}

    def test_payload(self):
        """An edited dialog sends only its changed keys, with lists as arrays"""
        old = PlugsUI.props_from_config(CONFIG)
        new = {
            **old,
            "plugs-ui-leds-mode": "switch",
            "plugs-ui-leds-colors-switch-0-on-rgb": "FF FF 00",
            "plugs-ui-controls-switch-0-in-mode": "detached",
        }

        changed = PlugsUI.changed_config(
            PlugsUI.config_from_props(new, REPORTED),
            PlugsUI.config_from_props(old, REPORTED),
        )

        assert changed == {
            "leds": {
                "mode": "switch",
                "colors": {"switch:0": {"on": {"rgb": [100, 100, 0]}}},
            },
            "controls": {"switch:0": {"in_mode": "detached"}},
        }

    def test_blank_rgb_is_null(self):
        """A blank color is sent as null, which the device accepts for rgb"""
        props = PlugsUI.props_from_config(CONFIG)
        props["plugs-ui-leds-colors-switch-0-on-rgb"] = ""

        config = PlugsUI.config_from_props(props, REPORTED)

        assert config["leds"]["colors"]["switch:0"]["on"]["rgb"] is None

    def test_blank_period_left_out(self):
        """A blank night mode period is left out so the device keeps its value"""
        props = PlugsUI.props_from_config(CONFIG)
        props["plugs-ui-leds-night-mode-active-between"] = " "

        config = PlugsUI.config_from_props(props, REPORTED)

        assert "active_between" not in config["leds"]["night_mode"]

    def test_unreported_keys_not_sent(self):
        """Settings the device didn't report, like controls on a model without them, are never sent"""
        reported = frozenset(Component.flatten_config({"leds": {"mode": "power"}}))

        config = PlugsUI.config_from_props(PlugsUI.props_from_config(CONFIG), reported)

        assert config == {"leds": {"mode": "power"}}

    def test_blank_brightness_left_out(self):
        """A blank brightness isn't sent, so the device keeps its value"""
        props = PlugsUI.props_from_config(CONFIG)
        props["plugs-ui-leds-night-mode-brightness"] = ""

        config = PlugsUI.config_from_props(props, REPORTED)

        assert "brightness" not in config["leds"]["night_mode"]


def props_with(**changes):
    props = PlugsUI.props_from_config(CONFIG)
    props.update({f"plugs-ui-{key}": value for key, value in changes.items()})
    return props


class TestErrors:
    def test_valid(self):
        """The values read from a device are valid to write back"""
        assert PlugsUI.config_errors(props_with(), REPORTED) == {}

    @pytest.mark.parametrize(
        "rgb", ["FF FF", "FF FF FF FF", "GG 00 00", "100 00 00", "0 0 0", "1, 2, 3"]
    )
    def test_invalid_rgb(self, rgb):
        """A color that isn't three hex channels is refused before writing"""
        props = props_with(**{"leds-colors-switch-0-on-rgb": rgb})

        errors = PlugsUI.config_errors(props, REPORTED)

        assert list(errors) == ["leds.colors.switch:0.on.rgb"]

    @pytest.mark.parametrize("period", ["22:00", "25:00, 06:00", "22:00, 6:00", "x, y"])
    def test_invalid_period(self, period):
        """A night mode period that isn't two HH:MM times is refused before writing"""
        props = props_with(**{"leds-night-mode-active-between": period})

        errors = PlugsUI.config_errors(props, REPORTED)

        assert list(errors) == ["leds.night_mode.active_between"]

    def test_invalid_brightness(self):
        """Brightness text that isn't a number is refused, since the device ignores it silently"""
        props = props_with(**{"leds-night-mode-brightness": "dim"})

        assert list(PlugsUI.config_errors(props, REPORTED)) == [
            "leds.night_mode.brightness"
        ]

    def test_blank_allowed(self):
        """Blank colors and periods aren't errors, since they're sent as null or left out"""
        props = props_with(
            **{
                "leds-colors-switch-0-on-rgb": "",
                "leds-night-mode-active-between": "",
            }
        )

        assert PlugsUI.config_errors(props, REPORTED) == {}


class TestSubclasses:
    def test_component_types(self):
        """The UK plug changes only the component type, which names its RPC methods"""
        assert PlugsUI.component_type == "plugs_ui"
        assert PlugUKUI.component_type == "pluguk_ui"
        assert PlugUKUI.config_fields.keys() == PlugsUI.config_fields.keys()

    def test_default_fields(self):
        """The plugs' fields cover the leds and the button of switch:0 only"""
        assert set(PlugsUI.config_fields) == {
            "leds.mode",
            "leds.colors.power.brightness",
            "leds.night_mode.enable",
            "leds.night_mode.brightness",
            "leds.night_mode.active_between",
            "leds.colors.switch:0.on.rgb",
            "leds.colors.switch:0.on.brightness",
            "leds.colors.switch:0.off.rgb",
            "leds.colors.switch:0.off.brightness",
            "controls.switch:0.in_mode",
        }

    def test_pm_shape(self):
        """PLUGPM_UI keys colors by pm1:0, has only an on color, and no controls"""
        keys = set(PlugPMUI.config_fields)
        rgb = "leds.colors.pm1:0.on.rgb"

        assert rgb in keys
        assert "leds.colors.pm1:0.off.rgb" not in keys
        assert not any(key.startswith("controls") for key in keys)
        assert (
            PlugPMUI.config_prop(rgb, PlugPMUI.config_fields[rgb])
            == "plugs-ui-leds-colors-pm1-0-on-rgb"
        )

    def test_power_strip_shape(self):
        """A POWERSTRIP_UI style subclass gets a button mode for each switch it lists"""
        controls = [k for k in PowerStripUI.config_fields if k.startswith("controls")]

        assert controls == [f"controls.switch:{i}.in_mode" for i in range(4)]


class TestModels:
    def test_ui_components(self):
        """Only the plugs with LED settings get a UI component, under their own name"""
        assert ShellyPlusPlug.ui_component is None
        assert ShellyPlusPlugS.ui_component is PlugsUI
        assert ShellyPlusPlugUK.ui_component is PlugUKUI


# A GetConfig response shaped like the Plug PM Gen3 documentation example
PM_CONFIG = {
    "leds": {
        "mode": "power",
        "colors": {
            "pm1:0": {"on": {"rgb": [0.0, 100.0, 0.0], "brightness": 100.0}},
            "power": {"brightness": 100.0},
        },
        "night_mode": {
            "enable": False,
            "brightness": 10.0,
            "active_between": ["22:00", "06:00"],
        },
    }
}
PM_REPORTED = frozenset(Component.flatten_config(PM_CONFIG))


class TestPlugPMUI:
    def test_component_type(self):
        """The RPC method names come from the component type, so it must be PLUGPM_UI"""
        assert PlugPMUI.component_type == "plugpm_ui"

    def test_fields_match_documented_config(self):
        """Every documented PLUGPM_UI setting is a config field, and nothing else is"""
        assert set(PlugPMUI.config_fields) == set(PM_REPORTED)

    def test_round_trip(self):
        """Props read from a PLUGPM_UI config build the same config, so an unedited dialog writes nothing"""
        props = PlugPMUI.props_from_config(PM_CONFIG)

        config = PlugPMUI.config_from_props(props, PM_REPORTED)

        assert props["plugs-ui-leds-colors-pm1-0-on-rgb"] == "00 FF 00"
        assert PlugPMUI.changed_config(config, config) == {}
        assert config["leds"]["colors"]["pm1:0"]["on"]["rgb"] == [0, 100, 0]

    def test_payload(self):
        """An edited dialog sends only the changed PLUGPM_UI keys, keyed by pm1:0"""
        old = PlugPMUI.props_from_config(PM_CONFIG)
        new = {
            **old,
            "plugs-ui-leds-mode": "switch",
            "plugs-ui-leds-colors-pm1-0-on-rgb": "FF FF 00",
        }

        changed = PlugPMUI.changed_config(
            PlugPMUI.config_from_props(new, PM_REPORTED),
            PlugPMUI.config_from_props(old, PM_REPORTED),
        )

        assert changed == {
            "leds": {
                "mode": "switch",
                "colors": {"pm1:0": {"on": {"rgb": [100, 100, 0]}}},
            }
        }

    def test_invalid_rgb(self):
        """A PLUGPM_UI color that is not hex is reported against its config key"""
        props = PlugPMUI.props_from_config(PM_CONFIG)
        props["plugs-ui-leds-colors-pm1-0-on-rgb"] = "GG 00 00"

        errors = PlugPMUI.config_errors(props, PM_REPORTED)

        assert list(errors) == ["leds.colors.pm1:0.on.rgb"]


class TestLedSaveCheck:
    def test_checked_saves(self):
        """Keeping the box checked (or checking it) never blocks the Save"""
        assert PlugsUI.led_save_check(True, True, ["Trigger"], False) == (
            True,
            None,
            False,
        )

    def test_unchecked_without_device_saves(self):
        """With no LED device there is nothing to delete, so the Save goes ahead"""
        assert PlugsUI.led_save_check(False, False, [], False) == (True, None, False)

    def test_dependencies_refuse(self):
        """Something depending on the LED refuses the Save and points to the Event Log, with no confirmation pending"""
        allow, alert, confirming = PlugsUI.led_save_check(
            False, True, ["Evening", "Panel"], True
        )
        assert not allow
        assert "Event Log" in alert and "Evening" not in alert
        assert not confirming

    def test_first_save_asks_to_confirm(self):
        """The first Save with nothing depending asks to Save again and starts the confirmation"""
        allow, alert, confirming = PlugsUI.led_save_check(False, True, [], False)
        assert not allow
        assert "Save again" in alert
        assert confirming

    def test_second_save_deletes(self):
        """The Save after the confirmation goes ahead"""
        assert PlugsUI.led_save_check(False, True, [], True) == (True, None, False)

    def test_checked_resets_confirmation(self):
        """Checking the box again ends the confirmation, so unchecking asks again"""
        assert PlugsUI.led_save_check(True, True, [], True)[2] is False


def _no_dependencies(**kinds):
    """getDependencies() as Indigo returns it, with every kind present"""
    deps = {
        "actionGroups": [],
        "controlPages": [],
        "devices": [],
        "schedules": [],
        "triggers": [],
        "variables": [],
    }
    deps.update(kinds)
    return deps


class TestDependencyNames:
    def test_group_only_is_no_dependency(self):
        """The plug's own grouped devices, which Indigo lists, don't block deleting the LED"""
        deps = _no_dependencies(
            devices=[
                {"ID": 78760472, "Name": "Test"},
                {"ID": 1759760201, "Name": "Test Switch"},
                {"ID": 503535996, "Name": "Test Illuminance"},
            ]
        )
        group = [78760472, 1759760201, 503535996, 111]
        assert PlugsUI.dependency_names(deps, group) == []

    def test_real_dependencies_listed(self):
        """Triggers, control pages and devices outside the group are listed by name"""
        deps = _no_dependencies(
            triggers=[{"ID": 1, "Name": "Evening lights"}],
            controlPages=[{"ID": 2, "Name": "Kitchen"}],
            devices=[{"ID": 3, "Name": "Other"}, {"ID": 78760472, "Name": "Test"}],
        )
        assert PlugsUI.dependency_names(deps, [78760472]) == [
            'Control page "Kitchen" (ID 2)',
            'Device "Other" (ID 3)',
            'Trigger "Evening lights" (ID 1)',
        ]

    def test_every_kind_labeled(self):
        """Each kind Indigo reports gets a readable label, so the user knows where to look"""
        deps = {
            kind: [{"ID": n, "Name": "X"}]
            for n, kind in enumerate(
                [
                    "actionGroups",
                    "controlPages",
                    "devices",
                    "schedules",
                    "triggers",
                    "variables",
                ]
            )
        }
        assert [line.split(' "')[0] for line in PlugsUI.dependency_names(deps)] == [
            "Action group",
            "Control page",
            "Device",
            "Schedule",
            "Trigger",
            "Variable",
        ]

    def test_unknown_kind_kept(self):
        """A kind Indigo adds later is still listed, under its own key"""
        deps = {"webhooks": [{"ID": 9, "Name": "Hook"}]}
        assert PlugsUI.dependency_names(deps) == ['webhooks "Hook" (ID 9)']

    def test_empty(self):
        """No dependencies gives an empty list"""
        assert PlugsUI.dependency_names(_no_dependencies()) == []


def test_plug_pm_has_no_led_device():
    """The Plug PM Gen3 only has an on color, so it doesn't offer the LED color device"""
    assert PlugsUI.supports_led_device is True
    assert PlugPMUI.supports_led_device is False
