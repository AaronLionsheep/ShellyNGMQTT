from dataclasses import dataclass
from typing import ClassVar

import indigo  # pyright: ignore[reportMissingImports, reportMissingModuleSource]


@dataclass(frozen=True)
class ConfigField:
    """How config_from_props sends one SetConfig key."""

    type: type = str
    """str or bool to send the value as-is, or float for a number (whole numbers go as int)"""
    nullable: bool = False
    """Send a blank value as None instead of leaving the key out"""
    prop: str | None = None
    """The dialog field id, when it isn't the key with "_" replaced by "-" """


class Component:
    """
    A base class used for all components.
    """

    component_type = None
    device_type_id = None
    config_fields: ClassVar[dict[str, ConfigField]] = {}
    """The SetConfig keys that config_from_props can send, and how to send them"""

    @classmethod
    def plugin_props(cls) -> dict:
        """
        Default pluginProps that every device of this component will have.

        Models can override these with the props they pass to register_component.
        Indigo only fills in the hidden Supports* fields from Devices.xml when the
        settings dialog is saved, so props the component always needs belong here.
        """
        return {"SupportsStatusRequest": True}

    @classmethod
    def config_from_props(cls, props, reported_config_keys) -> dict:
        """
        Build the config to send with SetConfig from the device's settings.

        This is the reverse of process_config, which saves a read config as props.
        Only keys in config_fields that the device reported are sent, so a setting the
        device doesn't have is never sent. Numbers go through number_from_prop, so text
        that isn't a number is sent as typed and the device's error is logged. A blank
        value is sent as None when the field is nullable, and otherwise a blank number
        is left out so the device keeps its value.

        :param props: The settings dialog values (or pluginProps).
        :param reported_config_keys: The config keys the device returned from GetConfig.
        :return: The config for the component's SetConfig RPC.
        """
        config = {}
        for key, field in cls.config_fields.items():
            if key not in reported_config_keys:
                continue
            default = False if field.type is bool else ""
            value = props.get(field.prop or key.replace("_", "-"), default)
            if field.type is float:
                value = cls.number_from_prop(value)
                if value is None and not field.nullable:
                    continue
            elif field.nullable and value in ("", None):
                value = None
            config[key] = value
        return config

    @classmethod
    def props_from_config(cls, config) -> dict:
        """
        Build the device's props from a GetConfig response.

        This is the reverse of config_from_props. Only keys in config_fields are saved.
        Numbers are saved as text, because Indigo stores number props at 32-bit
        precision and a value like 38.4732 would come back as 38.47320175170898 and
        reach the device changed. A key the device didn't report gets a blank value
        (False for a bool), and a null on a nullable field is saved as "" so the
        dialog shows a blank field.

        :param config: The config the device returned from GetConfig.
        :return: The props to save on the device.
        """
        props = {}
        for key, field in cls.config_fields.items():
            default = False if field.type is bool else ""
            value = config.get(key, default)
            if value is None and field.nullable:
                value = ""
            elif field.type is float and isinstance(value, (int, float)):
                value = str(value)
            props[field.prop or key.replace("_", "-")] = value
        return props

    @classmethod
    def changed_config(cls, new, old) -> dict:
        """
        Find the settings in a config that differ from another config.

        Nested sections are compared key by key and kept only when something in them
        changed. Lists and other values are compared as a whole.

        :param new: The config built from the settings dialog.
        :param old: The config built from the settings last read from the device.
        :return: The parts of new that differ from old.
        """
        changed = {}
        for key, value in new.items():
            old_value = old.get(key)
            if isinstance(value, dict) and isinstance(old_value, dict):
                nested = cls.changed_config(value, old_value)
                if nested:
                    changed[key] = nested
            elif value != old_value:
                changed[key] = value
        return changed

    def write_config(self, values_dict):
        """
        Send the settings the user changed in the settings dialog to the device.

        While the dialog is open, the device's props still hold the settings last read
        from the device, so only settings that differ from those are sent. The device
        treats every section it's sent as a change, and some (like System debug) need
        a restart even when the values are the same.

        Settings can't be sent until the device has reported which keys it has, so
        a write before the first read asks for the config and sends nothing.

        :param values_dict: The settings dialog values.
        :return: None
        """
        if self.config_fields and not self.reported_config_keys:
            self.logger.warning(
                f'"{self.device.name}" can\'t write settings until its configuration has been read; try again shortly'
            )
            self.get_config()
            return

        changed = self.changed_config(
            self.config_from_props(values_dict, self.reported_config_keys),
            self.config_from_props(self.device.pluginProps, self.reported_config_keys),
        )
        if not changed:
            self.logger.info(f'"{self.device.name}" has no changes to write')
            return
        self.set_config(changed)

    @staticmethod
    def number_from_prop(value):
        """
        Convert a numeric setting from the dialog to the number the device expects.

        :param value: The setting as typed.
        :return: None when blank, an int when whole, a float otherwise, or the text as
            typed when it isn't a number, so the device rejects it and the error is
            logged.
        """
        text = str(value).strip()
        if text == "":
            return None
        try:
            number = float(text)
        except ValueError:
            return text
        return int(number) if number.is_integer() else number

    def __init__(self, shelly, device_id=None, comp_id=0):
        """

        :param shelly:
        :param device_id: The component's own Indigo device, or None for a system
            component, which belongs to the Shelly's device.
        """

        if isinstance(comp_id, int):
            self.comp_id = comp_id
        else:
            # Let the except be raised if it can't be cast as an int
            self.comp_id = int(comp_id)

        self.shelly = shelly
        self.device_id = device_id if device_id is not None else shelly.device_id
        self.logger = shelly.logger
        # The keys of the GetConfig response, which config_from_props uses to only
        # send keys the device has
        self.reported_config_keys = frozenset()

    @property
    def device(self):
        """
        Getter for the indigo device object.

        :return: Indigo device
        """
        return indigo.devices[self.device_id]

    def log_command_sent(self, message):
        """
        Helper method that logs when a device command is sent.

        :param message: The message describing the command.
        :return: None
        """

        if indigo.activePlugin.pluginPrefs.get("log-device-activity", True):
            self.logger.info(f'sent "{self.device.name}" {message}')

    def log_command_received(self, message):
        """
        Helper method that logs when a command is received.

        :param message: The message describing the command.
        :return: None
        """

        if indigo.activePlugin.pluginPrefs.get("log-device-activity", True):
            self.logger.info(f'received "{self.device.name}" {message}')

    def log_rpc_error(self, action, error):
        """
        Log an RPC error response with the name of the device that produced it.

        :param action: What the failed RPC was doing, such as "read configuration".
        :param error: The error from the RPC response, with "code" and "message" keys.
        :return: None
        """

        self.shelly.log_rpc_error(self.device.name, action, error)

    def command_callback(self, action):
        """
        Build an RPC callback that logs a failed command with this component's device name.

        :param action: What the command does, such as "turn on".
        :return: A callback for publish_rpc.
        """

        def callback(result, error=None):
            if error:
                self.log_rpc_error(action, error)

        return callback

    def get_device_state_list(self):
        """
        Build the device state list for the device.

        Possible state helpers are:
        - getDeviceStateDictForNumberType
        - getDeviceStateDictForRealType
        - getDeviceStateDictForStringType
        - getDeviceStateDictForBoolOnOffType
        - getDeviceStateDictForBoolYesNoType
        - getDeviceStateDictForBoolOneZeroType
        - getDeviceStateDictForBoolTrueFalseType

        :return: The device state list.
        """
        return indigo.PluginBase.getDeviceStateList(indigo.activePlugin, self.device)

    def get_device_display_state_id(self):
        """
        Determine which device state should be shown in the device list.

        :return: The state name.
        """
        return indigo.PluginBase.getDeviceDisplayStateId(
            indigo.activePlugin, self.device
        )

    def handle_action(self, action):
        """
        The default handler for an action.

        :param action: The Indigo action to handle.
        :return: None
        """

        if action.deviceAction == indigo.kDeviceAction.RequestStatus:
            self.get_status()

    def handle_notify_event(self, event):
        """
        Default handler for events coming from a device.

        This default handler catches the common events for all components such
        as configuration changes.

        :param event: The event from the device.
        :return: None
        """
        # Fire any triggers matching this event for the device associated with the component
        for trigger in indigo.activePlugin.triggers.values():
            if (
                trigger.pluginTypeId == event["name"].replace("_", "-")
                and int(trigger.pluginProps.get("device-id", -1)) == self.device.id
            ):
                indigo.trigger.execute(trigger)

        # Handle base events
        if event["name"] == "config_changed":
            self.get_config()

    def handle_notify_status(self, status):
        """

        :param status:
        :return:
        """

        raise NotImplementedError("No default implementation for handle_notify_status")

    def get_status(self):
        """

        :return:
        """

        raise NotImplementedError("No default implementation for get_status")

    def process_status(self, status):
        """
        A method that processes a status message.

        :param status: The status message
        :return:
        """

        raise NotImplementedError("No default implementation for process_status")

    def get_config(self):
        """

        :return:
        """

        raise NotImplementedError("No default implementation for get_config")

    def process_config(self, config, error=None):
        """
        Save a GetConfig response as the device's props.

        :param config: The config the device returned from GetConfig.
        :param error: The RPC error, if the read failed.
        :return: None
        """

        if error:
            self.log_rpc_error("read configuration", error)
            return

        self.reported_config_keys = frozenset(config)
        props = self.device.pluginProps
        props.update(self.props_from_config(config))
        self.device.replacePluginPropsOnServer(props)

    def set_config(self, config):
        """

        :param config:
        :return:
        """

        raise NotImplementedError("No default implementation for set_config")

    def process_set_config(self, status, error=None):
        """

        :param status:
        :param error:
        :return:
        """

        raise NotImplementedError("No default implementation for process_set_config")
