import json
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
    """The full dialog field id, when it isn't the one config_prop derives from the key"""
    read_only: bool = False
    """Shown in the dialog but never sent"""
    write_only: bool = False
    """Never returned by GetConfig, so the dialog field is always left blank, and the
    value is sent only when it isn't blank"""


class Component:
    """
    A base class used for all components.
    """

    component_type = None
    """Shelly's component type, such as "switch" or "eth": the part before the colon in a component key like "switch:0". Status notifications and events are routed by it."""
    reset_counters_namespace = None
    """The RPC namespace with a ResetCounters method, such as "Switch", for components with an energy counter."""
    device_type_id = None
    config_fields: ClassVar[dict[str, ConfigField]] = {}
    """The SetConfig keys that config_from_props can send, and how to send them. A
    dotted key like "device.name" is a key nested in a section of the config."""
    config_prop_prefix: ClassVar[str] = ""
    """Put before every derived dialog field id, for components that share the props
    of another device"""
    config_section_name: ClassVar[str | None] = None
    """The settings dialog section holding the component's fields, to name them in
    messages, or None for a component with its own dialog"""

    @classmethod
    def plugin_props(cls) -> dict:
        """
        Default pluginProps that every device of this component will have.

        Models can override these with the props they pass to register_component.
        Indigo only fills in the hidden Supports* fields from Devices.xml when the
        settings dialog is saved, so props the component always needs belong here.
        """
        return {"SupportsStatusRequest": True}

    def apply_settings(self):
        """
        Apply Indigo settings saved in this component's dialog that change its Indigo
        device, such as its state list. Most components have none.

        :return: None
        """

    @classmethod
    def config_prop(cls, key, field) -> str:
        """
        Find the dialog field id for a config field.

        :param key: The field's key in config_fields, such as "device.eco_mode".
        :param field: The field's ConfigField.
        :return: The field's prop, or else the prefix and the key with "_" and "."
            replaced by "-", such as "system-device-eco-mode".
        """
        if field.prop:
            return field.prop
        return cls.config_prop_prefix + key.replace("_", "-").replace(".", "-")

    @staticmethod
    def flatten_config(config, prefix="") -> dict:
        """
        Flatten a nested config into the dotted path of each value.

        :param config: A config as GetConfig returns it.
        :param prefix: The path of the section being flattened, ending in ".".
        :return: The values keyed by dotted path, such as {"debug.mqtt.enable": True}.
            Lists and None are values, and empty sections are left out.
        """
        flat = {}
        for key, value in config.items():
            if isinstance(value, dict):
                flat.update(Component.flatten_config(value, f"{prefix}{key}."))
            else:
                flat[f"{prefix}{key}"] = value
        return flat

    @classmethod
    def config_from_props(cls, props, reported_config_keys) -> dict:
        """
        Build the config to send with SetConfig from the device's settings.

        This is the reverse of process_config, which saves a read config as props.
        Only keys in config_fields that the device reported are sent, so a setting the
        device doesn't have is never sent. Numbers go through number_from_prop, so text
        that isn't a number is kept as typed, for invalid_numbers to catch. A blank
        value is sent as None when the field is nullable, and otherwise a blank number
        is left out so the device keeps its value. Read-only fields are never sent, and
        write-only fields are sent only when they aren't blank, because the device
        never reports them. Dotted keys are sent nested in their sections.

        :param props: The settings dialog values (or pluginProps).
        :param reported_config_keys: The dotted paths of the config values the device
            returned from GetConfig.
        :return: The config for the component's SetConfig RPC.
        """
        config = {}
        for key, field in cls.config_fields.items():
            if field.read_only:
                continue
            default = False if field.type is bool else ""
            value = props.get(cls.config_prop(key, field), default)
            if field.write_only:
                if value in ("", None):
                    continue
            elif key not in reported_config_keys:
                continue
            if field.type is float:
                value = cls.number_from_prop(value)
                if value is None and not field.nullable:
                    continue
            elif field.nullable and value in ("", None):
                value = None
            *sections, name = key.split(".")
            section = config
            for section_key in sections:
                section = section.setdefault(section_key, {})
            section[name] = value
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
        dialog shows a blank field. Write-only fields are always saved blank, so a
        typed password isn't kept. Dotted keys are read from their sections.

        :param config: The config the device returned from GetConfig.
        :return: The props to save on the device.
        """
        flat = cls.flatten_config(config)
        props = {}
        for key, field in cls.config_fields.items():
            if field.write_only:
                props[cls.config_prop(key, field)] = ""
                continue
            default = False if field.type is bool else ""
            value = flat.get(key, default)
            if value is None and field.nullable:
                value = ""
            elif field.type is float and isinstance(value, (int, float)):
                value = str(value)
            props[cls.config_prop(key, field)] = value
        return props

    @classmethod
    def changed_config(cls, new, old) -> dict:
        """
        Find the settings in a config that differ from another config.

        Nested sections are compared key by key and kept only when something in them
        changed. Lists and other values are compared as a whole. A key old doesn't
        have counts as changed, even when its new value is None.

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
            elif key not in old or value != old_value:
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
        a write before the first read asks for the config and sends nothing. A number
        field holding text that isn't a number stops the write, because the device
        accepts it without an error and ignores it.

        :param values_dict: The settings dialog values.
        :return: Errors for the dialog, keyed by field id so the fields are highlighted,
            or showAlertText when the config hasn't been read and there's no field to
            highlight. Empty when the write was sent or had nothing to send.
        """
        if not self.reported_config_keys:
            message = f'"{self.device.name}" can\'t write settings until its configuration has been read; try again shortly'
            self.logger.warning(message)
            self.get_config()
            return {"showAlertText": message}

        errors = self.config_errors(values_dict, self.reported_config_keys)
        if errors:
            details = "; ".join(f"{key} {message}" for key, message in errors.items())
            self.logger.error(f'"{self.device.name}" {details}; nothing was written')
            return {
                self.config_prop(key, self.config_fields[key]): f"{key} {message}"
                for key, message in errors.items()
            }

        changed = self.changed_config(
            self.config_from_props(values_dict, self.reported_config_keys),
            self.config_from_props(self.device.pluginProps, self.reported_config_keys),
        )
        if not changed:
            self.logger.info(f'"{self.device.name}" has no changes to write')
            return {}
        # The reply doesn't say what was written, so process_set_config logs this
        self.written_config = changed
        self.set_config(changed)
        return {}

    @classmethod
    def config_errors(cls, props, reported_config_keys) -> dict[str, str]:
        """
        Find the settings that can't be written, so the write can be stopped and the
        fields highlighted in the dialog.

        :param props: The settings dialog values.
        :param reported_config_keys: The dotted paths of the config values the device
            returned from GetConfig.
        :return: A message for each invalid setting, keyed by config key, such as
            {"roam.interval": "must be a number"}.
        """
        return {
            key: "must be a number"
            for key in cls.invalid_numbers(props, reported_config_keys)
        }

    @classmethod
    def invalid_numbers(cls, props, reported_config_keys) -> list[str]:
        """
        Find the number fields whose text isn't a number.

        The device answers SetConfig with success for a number sent as text, then
        ignores it, so these are caught before writing. Blank fields are fine, and
        fields that wouldn't be sent (read-only or not reported) aren't checked.

        :param props: The settings dialog values.
        :param reported_config_keys: The dotted paths of the config values the device
            returned from GetConfig.
        :return: The config keys of the invalid fields, such as ["roam.interval"].
        """
        return [
            key
            for key, field in cls.config_fields.items()
            if field.type is float
            and not field.read_only
            and key in reported_config_keys
            and isinstance(
                cls.number_from_prop(props.get(cls.config_prop(key, field), "")), str
            )
        ]

    @classmethod
    def describe_config(cls, config) -> str:
        """
        Describe a config for the log, with each value as the device receives it.

        Write-only values (passwords) are hidden, unless empty, since an empty one
        means the password was removed.

        :param config: A config sent with SetConfig.
        :return: The settings as "key = value" pairs, such as
            'roam.interval = 30, device.name = "Garage"'.
        """
        parts = []
        for key, value in cls.flatten_config(config).items():
            field = cls.config_fields.get(key)
            if field and field.write_only and value:
                text = "(hidden)"
            else:
                text = json.dumps(value, ensure_ascii=False)
            parts.append(f"{key} = {text}")
        return ", ".join(parts)

    def unwritten_changes(self, values_dict) -> dict:
        """
        Find the settings in the dialog that differ from the device's and haven't been
        written, using the same comparison as write_config.

        :param values_dict: The settings dialog values.
        :return: The value of each unwritten setting as it would be written, keyed by
            config key, such as {"roam.interval": 45}, or empty when the config hasn't
            been read yet and can't be compared.
        """
        if not self.reported_config_keys:
            return {}
        changed = Component.changed_config(
            self.config_from_props(values_dict, self.reported_config_keys),
            self.config_from_props(self.device.pluginProps, self.reported_config_keys),
        )
        return self.flatten_config(changed)

    @staticmethod
    def number_from_prop(value):
        """
        Convert a numeric setting from the dialog to the number the device expects.

        :param value: The setting as typed.
        :return: None when blank, an int when whole, a float otherwise, or the text as
            typed when it isn't a number, so invalid_numbers can refuse it.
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
        # The dotted paths of the GetConfig response's values, which config_from_props
        # uses to only send keys the device has
        self.reported_config_keys = frozenset()
        # The settings last sent by write_config, for process_set_config to log
        self.written_config = {}
        # The errors from the last status that reported them, for update_error_state
        self.reported_errors = []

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
        elif action.deviceAction == indigo.kUniversalAction.EnergyReset:
            self.reset_energy()

    @classmethod
    def reset_counters_rpc(cls, comp_id):
        """
        Build the RPC that resets this component's energy counter.

        Only the active energy counter behind accumEnergyTotal is reset. The
        returned energy counter and the other counters are left alone.

        :param comp_id: The integer identifier for the component.
        :return: A (method, params) tuple, or None if the component has no energy counter.
        """
        if cls.reset_counters_namespace is None:
            return None
        return (
            f"{cls.reset_counters_namespace}.ResetCounters",
            {"id": comp_id, "type": ["aenergy"]},
        )

    def reset_energy(self):
        """
        Reset the energy counter on the Shelly, then refresh the status so
        the new total shows up right away.

        :return: None
        """
        rpc = self.reset_counters_rpc(self.comp_id)
        if rpc is None or "accumEnergyTotal" not in self.device.states:
            self.logger.warning(
                f'"{self.device.name}" does not measure energy, so it cannot be reset'
            )
            return

        method, params = rpc
        log_error = self.command_callback("reset energy")

        def callback(result, error=None):
            log_error(result, error)
            if not error:
                self.get_status()

        self.shelly.publish_rpc(method, params, callback=callback)
        self.log_command_sent("reset energy")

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

    @staticmethod
    def errors_from_status(status):
        """
        Read the errors in a component's status.

        A partial status only has errors when they change ([] once cleared). A full
        status (it has an id) leaves them out when there are none.

        :param status: A full or partial status.
        :return: The errors, or None when the status doesn't say.
        """
        if "errors" in status or "id" in status:
            return status.get("errors") or []
        return None

    def update_error_state(self, status):
        """
        Show the errors in a status as the Indigo device's error state.

        Call it after the status's states are saved, because Indigo clears the error
        state when states are updated. Known errors are set again after a status that
        doesn't mention them for the same reason.

        :param status: A full or partial status.
        :return: None
        """
        errors = self.errors_from_status(status)
        if errors is not None:
            self.reported_errors = errors
        elif not self.reported_errors:
            return
        self.device.setErrorStateOnServer(", ".join(self.reported_errors) or None)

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

        self.reported_config_keys = frozenset(self.flatten_config(config))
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
        Log the result of a SetConfig write, so a Write button always gives feedback.

        The plugin never restarts the device, so a write that needs a restart says so.

        :param status: The SetConfig result, which may hold restart_required.
        :param error: The RPC error, if the write failed.
        :return: None
        """

        if error:
            self.log_rpc_error("write configuration", error)
            return

        written = self.describe_config(self.written_config)
        if status.get("restart_required", False):
            self.logger.warning(
                f'"{self.device.name}" configuration written: {written}; restart the device from its web UI to apply it'
            )
        else:
            self.logger.info(f'"{self.device.name}" configuration written: {written}')
