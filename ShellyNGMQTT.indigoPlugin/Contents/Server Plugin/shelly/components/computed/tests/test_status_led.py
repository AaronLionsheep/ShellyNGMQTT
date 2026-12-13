import pytest
from shelly.components.computed.status_led import StatusLED

COLOR = {"rgb": [10, 20, 30], "brightness": 40}
CONFIG = {
    "leds": {
        "mode": "switch",
        "colors": {"switch:0": {"on": COLOR, "off": {"rgb": [1, 2, 3]}}},
    }
}


def states(config):
    return {s["key"]: s["value"] for s in StatusLED.states_from_config(config)}


class TestConfigForAction:
    def test_off(self):
        """Turning off only sets the mode, so the colors are kept for the next time it's on"""
        assert StatusLED.config_for_action(on=False) == {"leds": {"mode": "off"}}

    def test_on_keeps_colors(self):
        """Turning on sets switch mode without touching the last colors"""
        assert StatusLED.config_for_action(on=True) == {"leds": {"mode": "switch"}}

    def test_color_and_brightness_set_on_and_off(self):
        """A color sets switch mode and both the on and off colors, so the LED matches the relay"""
        config = StatusLED.config_for_action(rgb=[100, 50, 0], brightness=70)
        color = {"rgb": [100, 50, 0], "brightness": 70}
        assert config == {
            "leds": {
                "mode": "switch",
                "colors": {"switch:0": {"on": color, "off": color}},
            }
        }

    def test_on_and_off_colors_are_separate_dicts(self):
        """The on and off colors aren't the same object, so changing one can't change the other"""
        colors = StatusLED.config_for_action(rgb=[1, 2, 3])["leds"]["colors"][
            "switch:0"
        ]
        assert colors["on"] is not colors["off"]

    def test_brightness_only(self):
        """A brightness alone is sent without a color, so the color is kept"""
        config = StatusLED.config_for_action(brightness=25)
        assert config["leds"]["colors"]["switch:0"]["on"] == {"brightness": 25}

    def test_rgb_only(self):
        """A color alone is sent without a brightness, so the brightness is kept"""
        config = StatusLED.config_for_action(rgb=[1, 2, 3])
        assert config["leds"]["colors"]["switch:0"]["off"] == {"rgb": [1, 2, 3]}

    def test_brightness_zero_is_off(self):
        """A brightness of 0 turns the LED off instead of writing a black color"""
        config = StatusLED.config_for_action(rgb=[1, 2, 3], brightness=0)
        assert config == {"leds": {"mode": "off"}}

    def test_off_wins_over_color(self):
        """Off ignores a color, since the LED is being turned off"""
        assert StatusLED.config_for_action(on=False, rgb=[1, 2, 3]) == {
            "leds": {"mode": "off"}
        }

    def test_levels_are_rounded(self):
        """Fractional Indigo levels are sent as whole numbers"""
        config = StatusLED.config_for_action(rgb=[33.3, 66.6, 99.9], brightness=49.5)
        color = config["leds"]["colors"]["switch:0"]["on"]
        assert color == {"rgb": [33, 67, 100], "brightness": 50}

    def test_string_levels(self):
        """Levels Indigo sends as strings, such as from an action's fields, are converted"""
        config = StatusLED.config_for_action(rgb=["100", "50.4", "0"], brightness="70")
        color = config["leds"]["colors"]["switch:0"]["on"]
        assert color == {"rgb": [100, 50, 0], "brightness": 70}

    def test_string_zero_brightness_is_off(self):
        """A brightness of "0" turns the LED off, the same as 0"""
        assert StatusLED.config_for_action(rgb=[1, 2, 3], brightness="0") == {
            "leds": {"mode": "off"}
        }

    def test_levels_clamped(self):
        """Levels outside 0-100 are clamped, so the Shelly doesn't reject the change"""
        config = StatusLED.config_for_action(rgb=[150, -5, 50], brightness=120)
        color = config["leds"]["colors"]["switch:0"]["on"]
        assert color == {"rgb": [100, 0, 50], "brightness": 100}

    @pytest.mark.parametrize(
        "rgb, brightness", [(["red", 0, 0], None), (None, "bright"), ([None, 0, 0], 50)]
    )
    def test_malformed_levels_raise(self, rgb, brightness):
        """A level that isn't a number raises ValueError or TypeError instead of sending a bad config"""
        with pytest.raises((ValueError, TypeError)):
            StatusLED.config_for_action(rgb=rgb, brightness=brightness)


class TestStatesFromConfig:
    def test_switch_mode(self):
        """Switch mode is on, and shows the on color and brightness"""
        assert states(CONFIG) == {
            "ledMode": "switch",
            "onOffState": True,
            "redLevel": 10,
            "greenLevel": 20,
            "blueLevel": 30,
            "brightnessLevel": 40,
        }

    @pytest.mark.parametrize("mode", ["power", "off"])
    def test_other_modes_are_off(self, mode):
        """The LED shows off unless it's in switch mode, and the mode is still reported"""
        result = states({**CONFIG, "leds": {**CONFIG["leds"], "mode": mode}})
        assert result["onOffState"] is False
        assert result["ledMode"] == mode
        assert result["brightnessLevel"] == 0

    def test_color_kept_when_off(self):
        """The color levels still show the last color when the LED is off"""
        result = states({"leds": {**CONFIG["leds"], "mode": "off"}})
        assert result["redLevel"] == 10

    def test_null_rgb(self):
        """A null color leaves the color levels alone"""
        config = {
            "leds": {"mode": "switch", "colors": {"switch:0": {"on": {"rgb": None}}}}
        }
        assert states(config) == {"ledMode": "switch", "onOffState": True}

    def test_short_rgb(self):
        """A color that isn't red, green and blue is skipped"""
        config = {
            "leds": {"mode": "switch", "colors": {"switch:0": {"on": {"rgb": [1, 2]}}}}
        }
        assert "redLevel" not in states(config)

    def test_missing_brightness(self):
        """A missing brightness leaves the brightness alone while on"""
        config = {
            "leds": {
                "mode": "switch",
                "colors": {"switch:0": {"on": {"rgb": [1, 2, 3]}}},
            }
        }
        assert "brightnessLevel" not in states(config)

    def test_missing_colors(self):
        """A config without colors only updates the mode"""
        assert states({"leds": {"mode": "power"}}) == {
            "ledMode": "power",
            "onOffState": False,
            "brightnessLevel": 0,
        }

    @pytest.mark.parametrize("config", [{}, {"leds": {}}, {"controls": {}}])
    def test_no_leds(self, config):
        """A config without LED settings changes nothing"""
        assert states(config) == {}


def test_plugin_props_enable_color():
    """The device always has the color props Indigo needs for its color controls"""
    props = StatusLED.plugin_props()
    assert props["SupportsColor"] is True
    assert props["SupportsRGB"] is True
    assert props["SupportsWhite"] is False
    assert props["SupportsStatusRequest"] is True


def test_has_no_component_type():
    """No Shelly message can be routed to the computed LED by component type"""
    assert StatusLED.component_type is None
    assert StatusLED.device_type_id == "computed-status-led"
