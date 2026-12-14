import json
import uuid

import indigo  # pyright: ignore[reportMissingImports, reportMissingModuleSource]

from ...components.system.system import System
from ..base import Shelly


class ShellyMQTT(Shelly):
    """
    Base class used by all Shelly MQTT model classes.
    """

    display_name = "ShellyMQTTBase"

    def __init__(self, device_id):
        """Create a new Shelly device.

        :param device_id: The indigo device id.
        """
        super().__init__(device_id)

        self.functional_components = []
        self.system_components = {}
        self.rpc_callbacks = {}
        self._detected_profile = None  # the profile the Shelly last announced

    @property
    def components(self):
        """
        Getter for all functional and system components.

        :return: A list of all functional and system components.
        """
        return self.functional_components + list(self.system_components.values())

    def remove_component_device(self, device_id):
        """
        Forget the components of a deleted component device, so messages for them
        are ignored like those for components the model doesn't declare.

        :param device_id: The Indigo device id of the deleted component device.
        :return: None
        """
        self.functional_components = [
            component
            for component in self.functional_components
            if component.device_id != device_id
        ]
        self.component_devices = {
            model: device
            for model, device in self.component_devices.items()
            if device.id != device_id
        }

    #
    # Property getters
    #

    def get_broker_id(self):
        """
        Gets the Indigo deviceId of the broker that this device connects to.

        :return: The Indigo deviceId of the broker for this device.
        """

        broker_id = self.device.pluginProps.get("broker-id", None)
        if broker_id is None or broker_id == "":
            return None
        else:
            return int(broker_id)

    def get_message_type(self):
        """
        Helper method to get the message type that this device will process.

        :return: The message type for this device.
        """

        return self.device.pluginProps.get("message-type", "")

    def get_topics(self):
        """
        A list of topics that the device subscribes to.

        :return: A list.
        """

        address = self.get_address()
        if address is None:
            return []
        else:
            return [
                f"{address}/online",
                f"{address}/rpc",
                f"{address}/events/rpc",
            ]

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
        states = super().get_device_state_list()
        states.extend(
            [
                indigo.activePlugin.getDeviceStateDictForBoolYesNoType(
                    "online", "Online", "Online"
                ),
                indigo.activePlugin.getDeviceStateDictForStringType(
                    "ip-address", "IP Address", "IP Address"
                ),
                indigo.activePlugin.getDeviceStateDictForStringType(
                    "ssid", "Connected SSID", "Connected SSID"
                ),
                indigo.activePlugin.getDeviceStateDictForNumberType(
                    "rssi", "WiFi Signal Strength (dBms)", "WiFi Signal Strength (dBms)"
                ),
                indigo.activePlugin.getDeviceStateDictForStringType(
                    "mac-address", "Mac Address", "Mac Address"
                ),
                indigo.activePlugin.getDeviceStateDictForNumberType(
                    "uptime", "Uptime (seconds)", "Uptime (seconds)"
                ),
                indigo.activePlugin.getDeviceStateDictForStringType(
                    "available-firmware",
                    "Available Firmware Version",
                    "Available Firmware Version",
                ),
                indigo.activePlugin.getDeviceStateDictForStringType(
                    "available-beta-firmware",
                    "Available Beta Firmware Version",
                    "Available Beta Firmware Version",
                ),
                indigo.activePlugin.getDeviceStateDictForStringType(
                    "current-firmware",
                    "Current Firmware Version",
                    "Current Firmware Version",
                ),
            ]
        )
        return states

    #
    # MQTT Utilities
    #

    def get_mqtt(self):
        """
        Helper function to get the MQTT plugin instance.

        :return: The MQTT Connector plugin if it is running, otherwise None.
        """

        mqtt = indigo.server.getPlugin("com.flyingdiver.indigoplugin.mqtt")
        if not mqtt.isEnabled():
            self.logger.error("MQTT plugin must be enabled!")
            return None
        else:
            return mqtt

    def subscribe(self):
        """
        Subscribes the device to all required topics on the specified broker.

        :return: None
        """

        mqtt = self.get_mqtt()
        if mqtt is not None:
            for topic in self.get_topics():
                props = {"topic": topic, "qos": 0}
                mqtt.executeAction(
                    "add_subscription", deviceId=self.get_broker_id(), props=props
                )

    def publish(self, topic, payload):
        """
        Publishes a message on a given topic to the device's broker.

        :param topic: The topic to send data to.
        :param payload: The data to send over the topic.
        :return: None
        """

        mqtt = self.get_mqtt()
        if mqtt is not None:
            props = {
                "topic": topic,
                "payload": payload,
                "qos": 0,
                "retain": 0,
            }
            mqtt.executeAction(
                "publish",
                deviceId=self.get_broker_id(),
                props=props,
                waitUntilDone=False,
            )
            self.logger.debug(
                '"%s" published "%s" to "%s"', self.device.name, payload, topic
            )

    def publish_rpc(
        self, method: str, params: dict | None = None, callback=None
    ) -> None:
        """

        :return:
        """

        rpc_id = uuid.uuid4().hex
        if not params:
            params = {}
        if not callback:
            # Commands like Switch.Set have no callback, so log their errors here
            def callback(result, error=None):
                if error:
                    self.log_rpc_error(self.device.name, f"run {method}", error)

        self.rpc_callbacks[rpc_id] = callback
        rpc = {
            "id": rpc_id,
            "src": self.get_address(),
            "method": method,
            "params": params,
        }
        self.publish(f"{self.get_address()}/rpc", json.dumps(rpc))

    #
    # Handlers
    #

    def handle_message(self, topic, payload):
        """
        The default handler for incoming messages.
        These are messages that are handled by ANY Shelly device.

        :param topic: The topic of the incoming message.
        :param payload: The content of the massage.
        :return:  None
        """

        if topic == f"{self.get_address()}/online":
            is_online = payload == "true"
            was_online = self.device.states.get("online", False)
            self.device.updateStateOnServer(key="online", value=is_online)

            # Script RPCs are lost while the device is offline, so re-sync on reconnect
            script = self.system_components.get("script")
            if script and is_online and not was_online:
                for managed_script in script.managed_scripts:
                    managed_script.sync()
        elif topic == f"{self.get_address()}/rpc":
            rpc = json.loads(payload)
            # Only process a response, which does not have a method
            if "method" not in rpc:
                rpc_id = rpc.get("id", None)
                result = rpc.get("result", None)
                error = rpc.get("error", None)
                callback = self.rpc_callbacks.get(rpc_id, None)
                if callback:
                    callback(result, error)
                    del self.rpc_callbacks[rpc_id]
        elif topic == f"{self.get_address()}/events/rpc":
            rpc = json.loads(payload)
            method = rpc.get("method", None)
            params = rpc.get("params", {})

            if method in ("NotifyStatus", "NotifyFullStatus"):
                for component in params:
                    # Ignore the timestamp since it is not a component
                    if component == "ts":
                        continue

                    # Parse the component type and instance ID
                    component_type = None
                    instance_id = None
                    if ":" in component:
                        component_parts = component.split(":")
                        if len(component_parts) == 2:
                            component_type = component_parts[0]
                            instance_id = int(component_parts[1])
                        else:
                            component_type = component
                    else:
                        component_type = component

                    status = params[component]
                    self.handle_notify_status(component_type, instance_id, status)
            elif method == "NotifyEvent":
                for e in params.get("events", []):
                    component = e.get("component", "")
                    component_type = None
                    instance_id = 0
                    if ":" in component:
                        component_parts = component.split(":")
                        if len(component_parts) == 2:
                            component_type = component_parts[0]
                            instance_id = int(component_parts[1])
                        else:
                            component_type = component
                    else:
                        component_type = component

                    e["name"] = e["event"]
                    del e["event"]
                    self.handle_notify_event(component_type, instance_id, e)

    def handle_notify_status(self, component_type, instance_id, status):
        """
        Default handler for NotifyStatus RPC messages.

        :param component_type: The component type.
        :param instance_id: The identifier of the component.
        :param status: Data for the notification.
        :return: None
        """

        component = self.get_component(
            component_type=component_type, comp_id=instance_id
        )
        if component:
            component.process_status(status)

    def handle_notify_event(self, component_type, instance_id, event):
        """
        Default handler for NotifyEvent RPC messages.

        :param component_type: The component type.
        :param instance_id: The identifier of the component.
        :param event: The event to handle.
        :return: None
        """

        component = self.get_component(
            component_type=component_type, comp_id=instance_id
        )
        if component:
            component.handle_notify_event(event)
        else:
            self.logger.debug(
                f"'{self.device.name}': Unable to find component "
                f"(component_type={component_type}, comp_id={instance_id}) "
                f"to pass event '{event['name']}' to!"
            )

    def handle_action(self, action):
        """
        The default handler for an action.

        :param action: The Indigo action to handle.
        :return: None
        """

        if action.deviceAction == indigo.kDeviceAction.RequestStatus:
            self.get_config()
            for component in self.system_components.values():
                component.get_status()

    def check_for_update(self):
        """
        Execute the Shelly.CheckForUpdate RPC command.

        :return:
        """

        def _response(response, error=None):
            if error:
                self.log_rpc_error(self.device.name, "check for updates", error)
                return

            if "stable" in response:
                stable_version = response["stable"].get("version", "Unknown")
                self.logger.info(
                    f"Newer stable version ({stable_version}) found for {self.device.name}"
                )

            if "beta" in response:
                beta_version = response["beta"].get("version", "Unknown")
                self.logger.info(
                    f"Newer beta version ({beta_version}) found for {self.device.name}"
                )

            if "stable" not in response and "beta" not in response:
                self.logger.info(f"{self.device.name} is on the latest firmware")

        self.publish_rpc("Shelly.CheckForUpdate", callback=_response)

    def update(self, stage="stable"):
        """

        :return:
        """

        def _response(response, error=None):
            if error:
                self.log_rpc_error(self.device.name, "update", error)
                return

        self.publish_rpc("Shelly.Update", {"stage": stage}, callback=_response)
        self.logger.info(f"Updating {self.device.name}...")

    def clock_trusted(self) -> bool:
        """
        Determine if the system clock has been synchronized recently.
        """
        system = self.system_components.get("system")
        if system is None:
            return False

        if not isinstance(system, System):
            return False

        return system.clock_trusted()
