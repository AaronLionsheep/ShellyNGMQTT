from typing import ClassVar

import indigo  # pyright: ignore[reportMissingImports, reportMissingModuleSource]

from ..component import Component, ConfigField


class Humidity(Component):
    """
    The Humidity component handles the monitoring of device's humidity sensors.
    """

    component_type = "humidity"
    device_type_id = "component-humidity"
    config_fields: ClassVar[dict[str, ConfigField]] = {
        "name": ConfigField(nullable=True),
        "report_thr": ConfigField(float, prop="report-threshold"),
        "offset": ConfigField(float),
    }

    @classmethod
    def plugin_props(cls) -> dict:
        props = super().plugin_props()
        props.update(SupportsOnState=False, SupportsSensorValue=True)
        return props

    def __init__(self, shelly, device_id, comp_id=0):
        """
        Create a Humidity component and assign it to a Shelly device.

        :param shelly: The Shelly device object.
        :param comp_id: The integer identifier for the component
        """
        super().__init__(shelly, device_id, comp_id)

    def update_state_image(self):
        """
        Update the state image for the device based on current properties.

        The main Indigo device will display battery information, so battery icon
        enumerations should be chosen.

        :return: None
        """
        self.device.updateStateImageOnServer(indigo.kStateImageSel.HumiditySensorOn)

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
        Get the configuration of the switch.

        :return: config
        """

        self.shelly.publish_rpc(
            "Humidity.GetConfig", {"id": self.comp_id}, callback=self.process_config
        )

    def set_config(self, config):
        """
        Set the configuration for the input.

        :param config: An InputConfig object to upload to the device.
        :return: None
        """

        self.shelly.publish_rpc(
            "Humidity.SetConfig",
            {"id": self.comp_id, "config": config},
            callback=self.process_set_config,
        )

    def get_status(self):
        """
        The status of the Input component contains information about the state
        of the chosen input instance.

        :return: status (dict)
        """

        params = {"id": self.comp_id}

        self.shelly.publish_rpc(
            "Humidity.GetStatus", params, callback=self.process_status
        )

    @staticmethod
    def states_from_status(status) -> list:
        """
        Build the state updates for a Humidity status.

        :param status: The status of the component. A status notification only has
            the values that changed, so a reading that is missing or null is left alone.
        :return: The states to update.
        """
        states = []
        if (humidity := status.get("rh")) is not None:
            states.append(
                {
                    "key": "sensorValue",
                    "value": humidity,
                    "uiValue": f"{humidity}%",
                    "decimalPlaces": 1,
                }
            )

        return states

    def process_status(self, status, error=None):
        """
        A method that processes the status of the input.

        :param error:
        :param status: The status message
        :return:
        """
        if error:
            self.log_rpc_error("read status", error)
            return

        updated_states = self.states_from_status(status)

        self.device.updateStatesOnServer(updated_states)
        self.update_state_image()
        self.update_error_state(status)
