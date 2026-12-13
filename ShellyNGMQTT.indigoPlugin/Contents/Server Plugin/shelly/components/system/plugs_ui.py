import copy
import re
from typing import ClassVar

from ..component import Component, ConfigField
from ..computed.status_led import StatusLED


class PlugsUI(Component):
    """
    The PLUGS_UI component handles the LED and button settings of a plug.

    The LED colors are keyed by the component they follow and the button settings
    by switch, so a model with a different layout subclasses this and sets
    color_ids, color_states and control_ids (the Plug PM Gen3's PLUGPM_UI uses
    ("pm1:0",), ("on",) and ()). A model with another name for the same component
    only changes component_type, which also sets the RPC method names.

    The device doesn't report a status for this component.
    """

    component_type = "plugs_ui"
    device_type_id = ""
    config_prop_prefix = "plugs-ui-"
    config_section_name = "LEDs and Button"
    color_ids: ClassVar[tuple[str, ...]] = ("switch:0",)
    """The keys of leds.colors that hold the LED colors for each of color_states"""
    color_states: ClassVar[tuple[str, ...]] = ("on", "off")
    control_ids: ClassVar[tuple[int, ...]] = (0,)
    """The switch IDs with a button mode in controls, or empty for no controls"""
    supports_led_device: ClassVar[bool] = True
    """Whether the LED can be a color device (needs a color for each switch state)"""
    led_prop: ClassVar[str] = "led-color-control"
    """The dialog checkbox that gives the plug an LED color device"""
    config_fields: ClassVar[dict[str, ConfigField]] = {}

    def __init_subclass__(cls, **kwargs):
        """Build each subclass's config_fields from its color_ids and control_ids."""
        super().__init_subclass__(**kwargs)
        cls.config_fields = cls.build_config_fields()

    @classmethod
    def build_config_fields(cls) -> dict[str, ConfigField]:
        """
        Build the SetConfig keys for the component's colors and controls.

        The rgb colors and the night mode period are lists. The dialog shows a color
        as the hex text of an Indigo color picker, such as "00 FF 00", and the period
        as comma separated text, such as "22:00, 06:00".

        :return: The config_fields for color_ids, color_states and control_ids.
        """
        fields = {
            "leds.mode": ConfigField(),
            "leds.colors.power.brightness": ConfigField(float),
            "leds.night_mode.enable": ConfigField(bool),
            "leds.night_mode.brightness": ConfigField(float),
            "leds.night_mode.active_between": ConfigField(),
        }
        for color_id in cls.color_ids:
            for state in cls.color_states:
                fields[f"leds.colors.{color_id}.{state}.rgb"] = ConfigField(
                    nullable=True
                )
                fields[f"leds.colors.{color_id}.{state}.brightness"] = ConfigField(
                    float
                )
        for switch_id in cls.control_ids:
            fields[f"controls.switch:{switch_id}.in_mode"] = ConfigField()
        return fields

    @staticmethod
    def dependency_names(dependencies, group_ids=()) -> list[str]:
        """
        List what depends on a device, from indigo.device.getDependencies(), with the
        kind and ID of each so the user can find them.

        Indigo lists the other devices in the device's group as dependencies, so
        they're left out: deleting the Status LED device doesn't affect them.

        :param dependencies: getDependencies() as a plain dict, such as
            {"triggers": [{"ID": 1, "Name": "Evening lights"}], "devices": [], ...}.
        :param group_ids: IDs of the devices in the device's group, to leave out.
        :return: One line per dependency, such as ['Trigger "Evening lights" (ID 1)'].
        """
        kinds = {
            "actionGroups": "Action group",
            "controlPages": "Control page",
            "devices": "Device",
            "schedules": "Schedule",
            "triggers": "Trigger",
            "variables": "Variable",
        }
        return [
            f'{kinds.get(kind, kind)} "{element["Name"]}" (ID {element["ID"]})'
            for kind, elements in dependencies.items()
            for element in elements
            if element["ID"] not in group_ids
        ]

    @staticmethod
    def led_save_check(wanted, has_device, dependencies, confirming):
        """
        Decide whether a Save of the settings dialog can go ahead, for the LED color
        device. Only removing the device needs care: it's refused while something
        depends on it, and otherwise the first Save asks the user to Save again.

        :param wanted: Whether LED Color Control is checked.
        :param has_device: Whether the Status LED device exists.
        :param dependencies: What depends on the Status LED device. The plugin logs
            them, so the alert only says there are some.
        :param confirming: Whether the user was already asked to Save again.
        :return: A tuple of whether to save, the alert to show (or None), and whether
            the user has now been asked to Save again.
        """
        if wanted or not has_device:
            return True, None, False
        if dependencies:
            return (
                False,
                (
                    "The Status LED device can't be deleted because other Indigo items "
                    "depend on it. They're listed in the Event Log.\n\n"
                    "Remove them first, or keep LED Color Control checked."
                ),
                False,
            )
        if not confirming:
            return (
                False,
                (
                    "Unchecking LED Color Control deletes the Status LED device. "
                    "Press Save again to confirm, or change the checkbox to keep it."
                ),
                True,
            )
        return True, None, False

    @classmethod
    def config_prop(cls, key, field) -> str:
        """
        Find the dialog field id for a config field, without the ":" of a component
        like "switch:0", such as "plugs-ui-leds-colors-switch-0-on-rgb".
        """
        return super().config_prop(key, field).replace(":", "-")

    @staticmethod
    def rgb_to_hex(rgb) -> str:
        """
        Convert a Shelly color to the hex text of an Indigo color picker.

        :param rgb: Red, green, and blue from 0 to 100, or None.
        :return: The channels from 0 to 255, such as "00 FF 80" for [0, 100, 50], or
            "" for None or anything that isn't three numbers from 0 to 100.
        """
        if not (
            isinstance(rgb, (list, tuple))
            and len(rgb) == 3
            and all(
                isinstance(value, (int, float))
                and not isinstance(value, bool)
                and 0 <= value <= 100
                for value in rgb
            )
        ):
            return ""
        return " ".join(f"{round(value * 255 / 100):02X}" for value in rgb)

    @staticmethod
    def hex_to_rgb(text):
        """
        Convert the hex text of an Indigo color picker to a Shelly color.

        :param text: Three hex channels from 00 to FF separated by spaces, in either
            case, such as "00 ff 80".
        :return: Red, green, and blue from 0 to 100 as whole numbers, such as
            [0, 100, 50], or None when the text isn't in that form.
        """
        parts = str(text).split()
        if len(parts) != 3 or not all(
            re.fullmatch(r"[0-9A-Fa-f]{2}", p) for p in parts
        ):
            return None
        return [round(int(part, 16) * 100 / 255) for part in parts]

    @staticmethod
    def list_settings(config):
        """
        Find the settings that are lists in a config.

        :param config: A config in the shape of GetConfig and SetConfig.
        :return: A (section, key, is_numbers) for each rgb color and the night mode
            period in the config.
        """
        leds = config.get("leds", {})
        if "active_between" in leds.get("night_mode", {}):
            yield leds["night_mode"], "active_between", False
        for colors in leds.get("colors", {}).values():
            for color in colors.values():
                if isinstance(color, dict) and "rgb" in color:
                    yield color, "rgb", True

    @classmethod
    def props_from_config(cls, config) -> dict:
        """
        Build the device's props from a GetConfig response, showing colors as hex
        text for the color picker (a null color is blank) and the period as comma
        separated text.

        :param config: The config the device returned from GetConfig.
        :return: The props to save on the device.
        """
        config = copy.deepcopy(config)
        for section, key, is_numbers in cls.list_settings(config):
            if is_numbers:
                section[key] = cls.rgb_to_hex(section[key])
            elif isinstance(section[key], list):
                section[key] = ", ".join(section[key])
        return super().props_from_config(config)

    @classmethod
    def config_from_props(cls, props, reported_config_keys) -> dict:
        """
        Build the config to send with SetConfig, turning the text back into lists.
        A blank rgb is sent as None and a blank period is left out. A color that
        isn't valid hex is kept as typed, for config_errors to refuse.

        :param props: The settings dialog values (or pluginProps).
        :param reported_config_keys: The dotted paths of the config values the device
            returned from GetConfig.
        :return: The config for the component's SetConfig RPC.
        """
        config = super().config_from_props(props, reported_config_keys)
        for section, key, is_numbers in list(cls.list_settings(config)):
            if section[key] is None:
                continue
            text = str(section[key]).strip()
            if is_numbers:
                section[key] = cls.hex_to_rgb(text) or text or None
            elif text:
                section[key] = [item.strip() for item in text.split(",")]
            else:
                del section[key]
        return config

    @classmethod
    def config_errors(cls, props, reported_config_keys) -> dict[str, str]:
        """
        Find the settings that can't be written: numbers that aren't numbers, a color
        that isn't hex text from the color picker, or a period that isn't two times.

        :param props: The settings dialog values.
        :param reported_config_keys: The dotted paths of the config values the device
            returned from GetConfig.
        :return: A message for each invalid setting, keyed by config key.
        """
        errors = super().config_errors(props, reported_config_keys)
        for key, field in cls.config_fields.items():
            text = str(props.get(cls.config_prop(key, field), "")).strip()
            if key not in reported_config_keys or not text:
                continue
            items = [item.strip() for item in text.split(",")]
            if key.endswith(".rgb"):
                if cls.hex_to_rgb(text) is None:
                    errors[key] = "must be a color picked with the color picker"
            elif key.endswith(".active_between") and not (
                len(items) == 2
                and all(
                    re.fullmatch(r"([01]\d|2[0-3]):[0-5]\d", item) for item in items
                )
            ):
                errors[key] = "must be a start and end time, like 22:00, 06:00"
        return errors

    def get_config(self):
        """
        Get the configuration of the component.

        :return: None
        """

        self.shelly.publish_rpc(
            f"{self.component_type.upper()}.GetConfig", {}, callback=self.process_config
        )

    def set_config(self, config):
        """
        Set the configuration for the component.

        :param config: A config to upload to the device.
        :return: None
        """

        self.shelly.publish_rpc(
            f"{self.component_type.upper()}.SetConfig",
            {"config": config},
            callback=self.process_set_config,
        )

    def process_config(self, config, error=None):
        """Save the config as props, and update the LED color device from it."""
        super().process_config(config, error)
        if not error:
            led = self.shelly.get_component(component_class=StatusLED)
            if led:
                led.process_config(config)

    def get_status(self):
        """The component does not own any status properties."""

    def process_status(self, status, error=None):
        """The component does not own any status properties."""


PlugsUI.config_fields = PlugsUI.build_config_fields()


class PlugUKUI(PlugsUI):
    """
    The Plus Plug UK's PLUGUK_UI component, which is PLUGS_UI under another name.
    """

    component_type = "pluguk_ui"


class PlugPMUI(PlugsUI):
    """
    The Plug PM Gen3's PLUGPM_UI component, which is PLUGS_UI under another name
    with one LED color for the power meter and no button controls.
    """

    component_type = "plugpm_ui"
    config_section_name = "LEDs"
    supports_led_device = False
    color_ids = ("pm1:0",)
    color_states = ("on",)
    control_ids = ()
