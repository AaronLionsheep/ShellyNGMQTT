from typing import ClassVar

import indigo  # pyright: ignore[reportMissingImports, reportMissingModuleSource]

from ..component import Component, ConfigField

ILLUMINATION_LEVELS = ("dark", "twilight", "bright")


class Illuminance(Component):
    """
    The Illuminance component handles the monitoring of device's illuminance (light) sensors.
    """

    component_type = "illuminance"
    device_type_id = "component-illuminance"
    config_fields: ClassVar[dict[str, ConfigField]] = {
        "name": ConfigField(nullable=True),
        "dark_thr": ConfigField(float, prop="dark-threshold"),
        "bright_thr": ConfigField(float, prop="bright-threshold"),
    }

    @classmethod
    def plugin_props(cls) -> dict:
        props = super().plugin_props()
        props.update(SupportsOnState=False, SupportsSensorValue=True)
        return props

    @staticmethod
    def shows_lux(props) -> bool:
        """
        Whether the device shows lux as its sensor value.

        :param props: The device's pluginProps.
        :return: True when Display State is Lux. Illumination is the default, since
            every sensor reports a level but some, like the Plug US Gen4, report no lux.
        """
        return props.get("display-state", "illumination") == "lux"

    def apply_settings(self):
        # Read the status again so the sensor value switches to the chosen reading now
        self.get_status()

    def __init__(self, shelly, device_id, comp_id=0):
        """
        Create an Illuminance component and assign it to a Shelly device.

        :param shelly: The Shelly device object.
        :param comp_id: The integer identifier for the component
        """
        super().__init__(shelly, device_id, comp_id)
        device = self.device
        if device.subType != indigo.kSensorDeviceSubType.Illuminance:
            device.subType = indigo.kSensorDeviceSubType.Illuminance
            device.replaceOnServer()

    def get_device_state_list(self):
        states = super().get_device_state_list()
        states.append(
            indigo.activePlugin.getDeviceStateDictForRealType(
                "lux", "Lux Changed", "Lux"
            )
        )
        states.append(
            indigo.activePlugin.getDeviceStateDictForEnumType(
                "illumination", "Illumination Changed", "Illumination"
            )
        )
        # Indigo sets one true/false state per level, for triggers and conditions
        states.extend(
            indigo.activePlugin.getDeviceStateDictForBoolTrueFalseType(
                f"illumination.{level}",
                f"Illumination Is {level.title()}",
                f"Illumination {level.title()}",
            )
            for level in ILLUMINATION_LEVELS
        )
        return states

    @staticmethod
    def states_from_status(status, shows_lux=True) -> list:
        """
        Build the state updates for an Illuminance status.

        Indigo's device list only shows a sensor device's sensor value, so the sensor
        value holds whichever reading the Display State setting picks.

        :param status: The status of the component. A status notification only has
            the values that changed, so a value that is missing is left alone.
        :param shows_lux: Whether the sensor value holds lux. Otherwise it holds the
            illumination level as 0, 1, or 2 (dark, twilight, bright), shown by name.
        :return: The states to update. The lux state always gets a lux reading. A
            null lux means the sensor couldn't be read: the sensor value shows no
            reading and the lux state keeps its last value. A null or unknown illumination is skipped, like
            the BLU light level, so the level keeps its last known value.
        """
        states = []
        if shows_lux and "lux" in status:
            lux = status["lux"]
            states.append(
                {
                    "key": "sensorValue",
                    "value": lux,
                    "uiValue": "" if lux is None else f"{lux} lux",
                    "decimalPlaces": 0,
                }
            )
        if (illumination := status.get("illumination")) in ILLUMINATION_LEVELS:
            states.append(
                {
                    "key": "illumination",
                    "value": illumination,
                    "uiValue": illumination.title(),
                }
            )
            if not shows_lux:
                states.append(
                    {
                        "key": "sensorValue",
                        "value": ILLUMINATION_LEVELS.index(illumination),
                        "uiValue": illumination.title(),
                        "decimalPlaces": 0,
                    }
                )
        if (lux := status.get("lux")) is not None:
            states.append({"key": "lux", "value": lux, "uiValue": f"{lux} lux"})
        return states

    @staticmethod
    def state_image(illumination):
        """
        Pick the state image for an illumination level.

        :param illumination: The current illumination level, which may be empty before the first reading.
        :return: The lit light sensor image for twilight or bright, otherwise the unlit one.
        """
        if illumination in ("twilight", "bright"):
            return indigo.kStateImageSel.LightSensorOn
        return indigo.kStateImageSel.LightSensor

    def update_state_image(self):
        """
        Update the state image for the device based on its illumination level.

        :return: None
        """
        device = self.device
        device.updateStateImageOnServer(
            self.state_image(device.states.get("illumination"))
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
        Handler for events coming from the device.

        :param event: The event from the device.
        :return: None
        """
        super().handle_notify_event(event)

    def handle_notify_status(self, status):
        """
        Handler for status notifications coming from the device.

        :param status: The status of the component.
        :return: None
        """
        self.process_status(status)

    def get_config(self):
        """
        Get the configuration of the illuminance sensor.

        :return: config
        """

        self.shelly.publish_rpc(
            "Illuminance.GetConfig", {"id": self.comp_id}, callback=self.process_config
        )

    def set_config(self, config):
        """
        Set the configuration for the illuminance sensor.

        :param config: The config to upload to the device.
        :return: None
        """

        self.shelly.publish_rpc(
            "Illuminance.SetConfig",
            {"id": self.comp_id, "config": config},
            callback=self.process_set_config,
        )

    def get_status(self):
        """
        The status of the Illuminance component contains the lux reading and the
        illumination level.

        :return: status (dict)
        """

        params = {"id": self.comp_id}

        self.shelly.publish_rpc(
            "Illuminance.GetStatus", params, callback=self.process_status
        )

    def process_status(self, status, error=None):
        """
        A method that processes the status of the illuminance sensor.

        :param error:
        :param status: The status message
        :return:
        """
        if error:
            self.log_rpc_error("read status", error)
            return

        updated_states = self.states_from_status(
            status, self.shows_lux(self.device.pluginProps)
        )

        self.device.updateStatesOnServer(updated_states)
        self.update_state_image()
