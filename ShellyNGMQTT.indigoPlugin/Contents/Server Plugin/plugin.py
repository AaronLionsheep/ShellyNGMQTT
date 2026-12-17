import logging
import re
import sys
from collections import defaultdict
from functools import partialmethod
from queue import Queue

import indigo  # pyright: ignore[reportMissingImports, reportMissingModuleSource]
from shelly.components.computed.status_led import StatusLED
from shelly.components.system.plugs_ui import PlugsUI
from shelly.devices.base import Shelly, verified_devices
from shelly.devices.blu.base import MAX_BLE_EVENT_AGE, ShellyBLU
from shelly.devices.catalog import DEVICE_CLASSES
from shelly.devices.mqtt.base import ShellyMQTT
from shelly.devices.registry import DeviceRegistry
from shelly.scripts.blu_relay import MAX_BLE_PACKET_AGE


def message_type_options(trigger_props, broker_id, saved=""):
    """
    Builds the Message Type menu from MQTT Connector triggers that queue messages.

    :param trigger_props: props of each MQTT Connector topic match trigger
    :param broker_id: the selected broker device ID (triggers for all brokers always apply)
    :param saved: the currently saved message type, kept in the list even when no trigger uses it
    :return: a list of (value, label) tuples
    """
    types = {
        props["message_type"]
        for props in trigger_props
        if props.get("queueMessage")
        and props.get("message_type")
        and props.get("brokerID") in ("-1", str(broker_id))
    }
    if saved:
        types.add(saved)
    if not types:
        return [
            (
                "none",
                (
                    "%%disabled:No message types: add an MQTT Connector Topic Match "
                    "trigger with Queue Message checked for this broker%%"
                ),
            )
        ]
    return [(message_type, message_type) for message_type in sorted(types)]


def missing_message_type_error(options):
    """
    Explains why the Message Type can't be empty.

    :param options: the broker's menu options, from message_type_options without a saved value
    :return: how to create a trigger when the broker has no message types, otherwise a request to choose one
    """
    if options[0][0] == "none":
        return (
            "No MQTT Connector trigger queues messages for this broker. "
            "Create a Topic Match trigger with Queue Message checked, "
            "then select the broker again."
        )
    return "You must specify the message type for the device!"


def message_type_after_broker_change(options, current):
    """
    Picks the Message Type to select after the broker changes.

    :param options: the new broker's menu options, from message_type_options without a saved value
    :param current: the message type selected before the change
    :return: the only type when there's one, the current type if the new broker has it, otherwise ""
    """
    types = [value for value, _ in options if value != "none"]
    if len(types) == 1:
        return types[0]
    return current if current in types else ""


class Plugin(indigo.PluginBase):
    def __init__(self, pluginId, pluginDisplayName, pluginVersion, pluginPrefs):
        super().__init__(pluginId, pluginDisplayName, pluginVersion, pluginPrefs)
        self.setLogLevel(pluginPrefs.get("log-level", "info"))

        self.device_registry = DeviceRegistry(DEVICE_CLASSES)
        self.shellies: dict[int, Shelly] = {}
        self.triggers = {}
        self.message_types = []
        self.message_queue = Queue()
        self.mqtt_plugin = indigo.server.getPlugin("com.flyingdiver.indigoplugin.mqtt")
        self.mqtt_plugin_enabled = True
        """Whether MQTT Connector was enabled the last time it was checked"""

        # {
        #   <brokerId>: {
        #       'some/topic': [dev1, dev2, dev3],
        #       'another/topic': [dev1, dev4, dev5]
        #   }
        #   <anotherBroker>: {
        #       'some/topic': [dev6, dev7],
        #       'another/unique/topic': [dev7, dev8, dev9]
        #   }
        # }
        self.broker_device_topics: dict[int, dict[str, list[int]]] = {}

        self.blu_address_devices: defaultdict[str, set[int]] = defaultdict(set)
        """A mapping of MAC address to associated device IDs"""

        self.unwritten_warnings: dict[int, dict] = {}
        self.led_delete_confirmations: set[int] = set()
        """The unwritten settings and values each open dialog was last warned about
        on Save"""

    def startup(self):
        """

        :return:
        """

        if not self.mqtt_plugin:
            self.logger.error("MQTT Connector plugin is required!!")
            sys.exit(-1)
        indigo.server.subscribeToBroadcast(
            "com.flyingdiver.indigoplugin.mqtt",
            "com.flyingdiver.indigoplugin.mqtt-message_queued",
            "message_handler",
        )

    def shutdown(self):
        pass

    def runConcurrentThread(self):
        """
        Main work thread where messages are continually dequeued and processed.

        :return: None
        """

        try:
            while True:
                enabled = self.mqtt_plugin.isEnabled()
                if enabled != self.mqtt_plugin_enabled:
                    self.mqtt_plugin_enabled = enabled
                    if enabled:
                        self.logger.info(
                            "MQTT Connector plugin is enabled, resuming message processing."
                        )
                    else:
                        self.logger.error(
                            "MQTT Connector plugin is not installed or not enabled, "
                            "so messages from Shelly devices aren't being processed. "
                            "Install or enable it to continue."
                        )
                if not enabled:
                    self.sleep(60)
                else:
                    self.process_messages()
                    self.sleep(0.1)

        except self.StopThread:
            pass

    #
    # Message processing
    #

    def message_handler(self, notification):
        """
        Handler to receive and queue messages coming from the mqtt plugin.

        :param notification: The message object.
        :return: None
        """

        if notification["message_type"] in self.message_types:
            self.message_queue.put(notification)

    def process_messages(self):
        """
        Processes messages in the queue until the queue is empty. This is used to pass
        messages that have come from MQTT into the appropriate devices.

        :return: None
        """

        while not self.message_queue.empty():
            # At least 1 of the devices care about this message
            notification = self.message_queue.get()
            if not notification:
                return

            # We have a valid message
            # Find the devices that need to get this message and give it to them
            broker_id = int(notification["brokerID"])
            props = {"message_type": notification["message_type"]}
            while True:
                data = self.mqtt_plugin.executeAction(
                    "fetchQueuedMessage",
                    deviceId=broker_id,
                    props=props,
                    waitUntilDone=True,
                )
                if data is None:  # Ensure we got data back
                    break

                topic = "/".join(
                    data["topic_parts"]
                )  # transform the topic into a single string
                payload = data["payload"]
                message_type = data["message_type"]
                self.logger.debug('    Processing: "%s" on topic "%s"', payload, topic)

                # get device topics for the broker
                device_topics = self.broker_device_topics.get(broker_id, {})

                # get devices listening on this broker for this topic
                dev_ids = device_topics.get(topic, [])

                for dev_id in dev_ids:
                    shelly = self.shellies.get(dev_id, None)
                    if shelly is not None and message_type == shelly.get_message_type():
                        # Send this message data to the shelly object
                        try:
                            shelly.handle_message(topic, payload)
                        except Exception:
                            self.logger.exception(
                                f"{shelly.device.name} unable to handle message {topic}: {payload}"
                            )

    #
    # Device management
    #

    def deviceStartComm(self, device):
        """

        :param device:
        :return:
        """
        # Catch main devices that have already been started by a component
        if device.id in self.shellies:
            self.logger.debug(f"{device.name} not starting again...")
            return

        model_class = self.device_registry.for_type_id(device.deviceTypeId)
        if model_class is not None:
            shelly = model_class(device.id)
            self.shellies[device.id] = shelly

            # getDeviceStateList finds a component device's states through self.shellies,
            # so they can only be built now. Component devices aren't restarted with the
            # main device, so nothing else rebuilds them after a restart.
            for component_device in shelly.component_devices.values():
                component_device.stateListOrDisplayStateIdChanged()

            if not verified_devices[device.deviceTypeId]["verified_by"]:
                self.logger.warning(
                    f"'{device.name}' ({model_class.display_name}) wasn't tested against a real device when this plugin version was released and may not work as expected. "
                    "If it works, report it with Plugins → ShellyNGMQTT → Report Device Verification..."
                )

            # Update any plugin props on the device
            props = device.pluginProps
            props.update(model_class.plugin_props())
            device.replacePluginPropsOnServer(props)

            if issubclass(model_class, ShellyBLU):
                # Ensure the BLU device has a MAC address defined
                address = shelly.get_address()
                if address is None:
                    self.logger.error(
                        f"'{device.name}' is not properly setup! Address is unknown."
                    )
                    return

                # Track the device associated with the BLU address
                self.blu_address_devices[address].add(device.id)
            else:
                # Check that the device has a broker and an address
                if shelly.get_broker_id() is None or shelly.get_address() is None:
                    # Ensure the device has a broker and address
                    self.logger.error(
                        f'broker-id: "{shelly.get_broker_id()}" address: "{shelly.get_address()}"'
                    )
                    self.logger.error(
                        f'"{device.name}" is not properly setup! Check the broker and topic root.'
                    )
                    return False

                # ensure that deviceSubscriptions has a dictionary of subscriptions for the broker
                if shelly.get_broker_id() not in self.broker_device_topics:
                    self.broker_device_topics[shelly.get_broker_id()] = {}

                # Add the device id to each topic list
                broker_topics = self.broker_device_topics[shelly.get_broker_id()]
                for topic in shelly.get_topics():
                    # See if there is a list of devices already listening to this subscription
                    if topic not in broker_topics:
                        # initialize a new list of devices for this subscription
                        broker_topics[topic] = []
                    broker_topics[topic].append(shelly.device.id)

                # Store the message type
                self.message_types.append(shelly.get_message_type())
        else:
            # This is a component device starting
            # if none of the devices in the device group are in self.shellies yet,
            # then the main device has not tarted
            grouped_with = indigo.device.getGroupList(device)
            main_device_has_started = False
            for grouped_with_device_id in grouped_with:
                if grouped_with_device_id in self.shellies:
                    main_device_has_started = True
                    break

            # go through all the grouped devices and see if any are main devices
            # and start any that are before starting the component
            if not main_device_has_started:
                for grouped_with_device_id in grouped_with:
                    grouped_with_device = indigo.devices[grouped_with_device_id]
                    if self.device_registry.for_type_id(
                        grouped_with_device.deviceTypeId
                    ):
                        self.logger.debug(
                            f"{device.name} needs it's main device started, starting '{grouped_with_device.name}' manually..."
                        )
                        self.deviceStartComm(grouped_with_device)

        # Refresh the device's state list and properties that may have changed between plugin versions
        device = indigo.device.changeDeviceTypeId(device, device.deviceTypeId)
        device.replaceOnServer()
        props = device.pluginProps
        device.replacePluginPropsOnServer(props)
        device.stateListOrDisplayStateIdChanged()

        # Update the config at the end if it is the main device
        if device.id in self.shellies:
            shelly = self.shellies[device.id]
            if isinstance(shelly, ShellyBLU):
                return
            shelly.get_config()

            # Get the status of all components across sub-devices
            for component in shelly.components:
                component.get_status()

    def deviceStopComm(self, device):
        """

        :param device:
        :return:
        """
        if device.id not in self.shellies:
            return

        shelly = self.shellies[device.id]

        if isinstance(shelly, ShellyMQTT):
            # make sure that the device's broker has subscriptions
            if shelly.get_broker_id() in self.broker_device_topics:
                broker_topics = self.broker_device_topics[shelly.get_broker_id()]
                for topic in shelly.get_topics():
                    if (
                        topic in broker_topics
                        and shelly.device.id in broker_topics[topic]
                    ):
                        broker_topics[topic].remove(shelly.device.id)

                # remove the broker key if there are no more devices using it
                if len(broker_topics) == 0:
                    del self.broker_device_topics[shelly.get_broker_id()]

            self.message_types.remove(shelly.get_message_type())
        elif isinstance(shelly, ShellyBLU):
            for device_ids in list(self.blu_address_devices.values()):
                device_ids.discard(device.id)

        try:
            del self.shellies[device.id]
        except KeyError:
            self.logger.warning(
                "Something went wrong! "
                f"'{device.name}' could not be removed from internal shellies dictionary"
            )

    def didDeviceCommPropertyChange(self, orig_dev, new_dev):
        """
        This method gets called by the default implementation of deviceUpdated() to determine if
        any of the properties needed for device communication (or any other change requires a
        device to be stopped and restarted). The default implementation checks for any changes to
        properties. You can implement your own to provide more granular results. For instance, if
        your device requires 4 parameters, but only 2 of those parameters requires that you restart
        the device, then you can check to see if either of those changed. If they didn't then you
        can just return False and your device won't be restarted (via deviceStopComm()/deviceStartComm() calls).

        :param orig_dev: The device before updates.
        :param new_dev: The device after updates.
        :return: True or false whether the device had the communication properties changed.
        """
        # Only primary device models will have communication properties
        model_class = self.device_registry.for_type_id(new_dev.deviceTypeId)
        if model_class is None:
            return False

        # Detect if any of the communication fields changed
        for field in model_class.restart_props():
            orig_value = orig_dev.pluginProps.get(field)
            new_value = new_dev.pluginProps.get(field)
            if new_value != orig_value:
                return True

        return False

    def triggerStartProcessing(self, trigger):
        """
        Called when a new trigger should be processed by the plugin.
        :param trigger: The trigger reference
        :return:
        """

        self.triggers[trigger.id] = trigger

    def triggerStopProcessing(self, trigger):
        """
        Called when a new trigger should stop being processed by the plugin.
        :param trigger: The trigger reference
        :return:
        """

        del self.triggers[trigger.id]

    def getDeviceFactoryUiValues(self, dev_id_list):
        """
        Get the values and errors that should be displayed in the Device
        Factory UI for a given device group.

        If a main device can be found in the group, then the Shelly device
        model, broker-id, address, message-type, and profile fields are
        populated from the main device. The model and profile can't change
        after setup, so they're shown but disabled.

        :param dev_id_list: The list of device id's in the device group.
        :return: Tuple of a dict of values to set in the UI and a dict of
        errors for each field to display.
        """

        values_dict = indigo.Dict()
        errors_dict = indigo.Dict()

        main_device = None
        # Find the main device in the group
        for dev_id in dev_id_list:
            device = indigo.devices[dev_id]
            if self.device_registry.for_type_id(device.deviceTypeId):
                main_device = device
                break

        if main_device is None:
            return values_dict, errors_dict

        values_dict["shelly-model"] = main_device.deviceTypeId
        # Show the same model-dependent fields as when the model was picked
        values_dict = self.deviceFactoryModelChanged(
            values_dict, main_device.deviceTypeId, main_device.id
        )
        values_dict["is-initial-setup"] = main_device.pluginProps.get(
            "is-initial-setup", False
        )

        if values_dict["is-blu-model"]:
            values_dict["mac-address"] = main_device.pluginProps.get("address")
        else:
            values_dict["broker-id"] = main_device.pluginProps.get("broker-id")
            values_dict["address"] = main_device.pluginProps.get("address")
            values_dict["message-type"] = main_device.pluginProps.get("message-type")
            # Without the saved profile the menu shows its default and saving reverts a cover to switch (#363)
            values_dict["profile"] = main_device.pluginProps.get("profile", "switch")

        return values_dict, errors_dict

    def validateDeviceFactoryUi(self, values_dict, dev_id_list):
        """

        :param values_dict: The data the user is attempting to submit from the
        device factory UI.
        :param dev_id_list: The list of device id's in the device group.
        :return: Tuple of validity status, data to load into the form, and any
        error messages.
        """

        errors_dict = indigo.Dict()
        valid = True
        group_device_types = [
            indigo.devices[dev_id].deviceTypeId for dev_id in dev_id_list
        ]

        # Ensure a model is selected
        if values_dict["shelly-model"] == "":
            valid = False
            errors_dict["shelly-model"] = "You must select the device model!"
        else:
            # Ensure the main model is not changing
            main_models = set(group_device_types).intersection(
                self.device_registry.type_ids()
            )
            if len(main_models) == 1:
                # The selected model must be the same
                main_model = main_models.pop()
                if values_dict["shelly-model"] != main_model:
                    valid = False
                    errors_dict["shelly-model"] = "You can not change the main model!"

        if values_dict.get("is-mqtt-model", True):
            # Ensure a broker is selected
            if values_dict["broker-id"] == "":
                valid = False
                errors_dict["broker-id"] = (
                    "You must select the broker the device will connect to!"
                )

            # Ensure the device address is supplied
            if values_dict["address"] == "":
                valid = False
                errors_dict["address"] = "You must specify the base device address!"

            # Ensure the message type is supplied
            if values_dict["message-type"] in ("", "none"):
                valid = False
                errors_dict["message-type"] = missing_message_type_error(
                    message_type_options(
                        self._connector_trigger_props(), values_dict["broker-id"]
                    )
                )
        elif values_dict.get("is-blu-model", False):
            address = values_dict.get("mac-address", None)
            if not address:
                errors_dict["mac-address"] = "You must specify a MAC address!"
                valid = False
            elif not re.match(
                r"^[0-9a-f]{2}:[0-9a-f]{2}:[0-9a-f]{2}:[0-9a-f]{2}:[0-9a-f]{2}:[0-9a-f]{2}$",
                ShellyBLU.normalize_address(address),
            ):
                errors_dict["mac-address"] = (
                    "MAC address does not match format! ex: 38:39:8f:a0:1d:a6"
                )
                valid = False

        return valid, values_dict, errors_dict

    def closedDeviceFactoryUi(self, values_dict, user_cancelled, dev_id_list):
        """Handler to process data when the Device Factory UI is closed.

        If the user cancelled the UI (not saving) then no processing is done on
        the data.

        A list of device models (components) is extracted from each device in
        the device group. This helps determine if the device group has all
        required sub-devices in the group.The shelly model is pulled from the
        fields and the corresponding device class is loaded.

        If the main device is not found in the group then it will be created.
        Upon creation, the required sub-devices will also be created and
        automatically assigned to the same device group (because the Device
        Factory UI is opened).

        If the main device model is already in the device group then it will be
        found and stored for reference later.

        The main device is either created or found, so the properties entered
        into the UI are applied to this device. The main device stores any MQTT
        information and acts as a hub for any component in a sub-device to
        communicate through.

        :param values_dict: A dictionary of values for each field in the UI.
        :param user_cancelled: A boolean to indicate if the user saved the UI
        or closed it without saving.
        :param dev_id_list: A list of device id's in the device group.
        :return:
        """

        if user_cancelled:
            return

        shelly_model = values_dict["shelly-model"]
        model_class = self.device_registry.for_type_id(shelly_model)
        if model_class is None:
            self.logger.error(
                f"Unable to find class for device with type: '{shelly_model}'"
            )
            return

        # Match the main device by type, not by its model name, so display names can change
        main_device = None
        for dev_id in dev_id_list:
            if indigo.devices[dev_id].deviceTypeId == shelly_model:
                main_device = indigo.devices[dev_id]
                break

        if issubclass(model_class, ShellyBLU):
            device_props = {
                "address": ShellyBLU.normalize_address(
                    values_dict.get("mac-address") or ""
                ),
                "is-initial-setup": False,
            }
        else:
            device_props = {
                "broker-id": values_dict["broker-id"],
                "address": values_dict["address"],
                "message-type": values_dict["message-type"],
                "is-initial-setup": False,
                "profile": values_dict.get("profile"),
            }

        if main_device is None:
            # The main device is not in the group, so create one
            main_device = indigo.device.create(
                indigo.kProtocol.Plugin,
                name=values_dict["initial-name"] or None,
                deviceTypeId=shelly_model,
                props=device_props,
            )
            main_device.model = model_class.display_name
            main_device.replaceOnServer()

        # Update the device properties from the factory UI
        props = main_device.pluginProps
        props.update(device_props)
        main_device.replacePluginPropsOnServer(props)

        # Initialize the device and its components to populate the already opened UI
        model_class(main_device.id)

    def deviceFactoryModelChanged(self, valuesDict, typeId, devId):
        model: str = valuesDict.get("shelly-model", "")
        model_class = self.device_registry.for_type_id(model)
        if model_class is None:
            self.logger.error(f"Unable to find class for device with type: '{model}'")
            return valuesDict

        valuesDict["is-mqtt-model"] = issubclass(model_class, ShellyMQTT)
        valuesDict["is-blu-model"] = issubclass(model_class, ShellyBLU)
        valuesDict["is-verified-model"] = bool(verified_devices[model]["verified_by"])
        # Indigo matches visibleBindingValue lists by substring, so "shelly-pro-2" would match "shelly-pro-2-pm"
        valuesDict["supports-cover-profile"] = model_class.supports_cover_profile

        return valuesDict

    def validateDeviceConfigUi(self, values_dict, type_id, dev_id):
        """
        Validate the device settings with the model class so invalid values aren't
        saved, and warn once about device settings that weren't written.

        Saving doesn't send device settings, and closedDeviceConfigUi replaces
        unwritten ones with the device's values, so the first Save with unwritten
        settings is refused with an alert listing them. Saving again with the same
        unwritten settings and values discards them; a changed value warns again.

        :param values_dict: The settings dialog values.
        :param type_id: The device type.
        :param dev_id: The device the dialog is for.
        :return: Whether to save, the values, and the errors to show.
        """
        # Component devices don't have a model class and are saved as entered
        model_class = self.device_registry.for_type_id(type_id)
        errors = model_class.validate_config_ui(values_dict) if model_class else {}
        if errors:
            return False, values_dict, indigo.Dict(errors)

        led_ui = self.led_ui(dev_id)
        if led_ui:
            led = led_ui.shelly.component_devices.get(StatusLED.model_name)
            dependencies = (
                led_ui.dependency_names(
                    indigo.device.getDependencies(led.id).to_dict(),
                    indigo.device.getGroupList(led.id),
                )
                if led
                else []
            )
            allow, alert, confirming = led_ui.led_save_check(
                str(values_dict.get(led_ui.led_prop, False)).lower() == "true",
                led is not None,
                dependencies,
                dev_id in self.led_delete_confirmations,
            )
            self.led_delete_confirmations.discard(dev_id)
            if confirming:
                self.led_delete_confirmations.add(dev_id)
            if not allow and dependencies:
                # The alert is gone once dismissed, so keep the list in the log
                self.logger.warning(
                    f'"{led.name}" wasn\'t deleted because these depend on it:\n  '
                    + "\n  ".join(dependencies)
                )
            if not allow:
                return False, values_dict, indigo.Dict({"showAlertText": alert})

        unwritten = self.unwritten_settings(values_dict, dev_id)
        if unwritten and self.unwritten_warnings.get(dev_id) != unwritten:
            self.unwritten_warnings[dev_id] = unwritten
            alert = (
                "These settings haven't been written to the device, and will be "
                "replaced with its values when this dialog closes:\n\n"
                + "\n".join(unwritten)
                + "\n\nPress Write Configuration to send them, or Save again to "
                "discard them."
            )
            return False, values_dict, indigo.Dict({"showAlertText": alert})

        return True, values_dict, indigo.Dict()

    def led_ui(self, dev_id):
        """
        Find the PLUGS_UI component of a plug that can have an LED color device.

        :param dev_id: The Indigo device.
        :return: The component, or None for any other device.
        """
        return next(
            (
                component
                for component in self.device_components(dev_id)
                if isinstance(component, PlugsUI) and component.supports_led_device
            ),
            None,
        )

    def led_color_control_changed(self, values_dict, type_id, dev_id):
        """
        Callback for the LED Color Control checkbox. Changing it starts over the
        confirmation to delete the Status LED device.
        """
        self.led_delete_confirmations.discard(dev_id)
        return values_dict

    def unwritten_settings(self, values_dict, dev_id):
        """
        Find the settings in a device's dialog that haven't been written.

        :param values_dict: The settings dialog values.
        :param dev_id: The device the dialog is for.
        :return: The value of each unwritten setting, keyed by config key with the
            dialog section on a Shelly's own device, such as
            {"WiFi: roam.interval": 45}.
        """
        unwritten = {}
        for component in self.device_components(dev_id):
            section = component.config_section_name
            for key, value in component.unwritten_changes(values_dict).items():
                unwritten[f"{section}: {key}" if section else key] = value
        return unwritten

    def closedDeviceConfigUi(self, values_dict, user_cancelled, type_id, dev_id):
        """
        Read the device's config again when its settings dialog closes.

        Only the Write Configuration buttons send settings to the device. A config read
        that arrives while the dialog is open is lost when Indigo puts back the dialog's
        copy of the props, so every component on this device (the system components
        for a Shelly's own device) reads its config again, whether the dialog was saved
        or cancelled, to replace unwritten settings with the device's values.

        :param values_dict: The settings dialog values.
        :param user_cancelled: Whether the dialog was cancelled.
        :param type_id: The device type.
        :param dev_id: The device the dialog was for.
        :return: None
        """

        self.unwritten_warnings.pop(dev_id, None)
        self.led_delete_confirmations.discard(dev_id)
        led_ui = self.led_ui(dev_id)
        if (
            led_ui
            and not user_cancelled
            and str(values_dict.get(led_ui.led_prop, False)).lower() != "true"
            and StatusLED.model_name in led_ui.shelly.component_devices
        ):
            # validateDeviceConfigUi only lets this through once it's confirmed.
            # Deleting a grouped device deletes its whole group, so ungroup it first.
            led = led_ui.shelly.component_devices.pop(StatusLED.model_name)
            indigo.device.ungroupDevice(led)
            indigo.device.delete(led)
        for component in self.device_components(dev_id):
            if not user_cancelled:
                component.apply_settings()
            component.get_config()

    def device_components(self, dev_id):
        """
        Find the components whose settings are in a device's dialog.

        :param dev_id: The Indigo device.
        :return: The components on that device: the component a component device was
            created for, or the system components for a Shelly's own device.
        """
        return [
            component
            for shelly in self.shellies.values()
            if isinstance(shelly, Shelly)
            for component in shelly.components
            if component.device_id == dev_id
        ]

    def validate_event_config_ui(self, values_dict: dict, type_id: str, event_id: int):
        """
        Validate the event UI values.

        Parameters
        ----------
        values_dict: indigo.Dict
            The current event values.

        type_id: str
            The event type.

        event_id: int
            The event identifier, or 0 if this is a new event.
        """
        errors = indigo.Dict()

        match type_id:
            case (
                "btn-down"
                | "btn-up"
                | "ota-begin"
                | "ota-success"
                | "ota-error"
                | "sta-connect-fail"
                | "sta-disconnected"
                | "sleep"
                | "scheduled-restart"
            ):
                if not values_dict.get("device-id"):
                    errors["device-id"] = "You must select a device."
            case (
                "single-push"
                | "double-push"
                | "triple-push"
                | "long-push"
                | "hold-push"
            ):
                if not values_dict.get("device-id"):
                    errors["device-id"] = "You must select a device."

                if not values_dict.get("button-id"):
                    errors["button-id"] = "You must select a button."

        return len(errors) == 0, values_dict, errors

    def actionControlDevice(self, action, device):
        """
        Handles an action being performed on the device.

        :param action: The action that occurred.
        :param device: The device that was acted on.
        :return: None
        """
        shelly = self.shellies.get(device.id, None)
        if shelly is not None:
            shelly.handle_action(action)
        else:
            component = self.get_component(device.id)
            if component is not None:
                component.handle_action(action)

    def actionControlUniversal(self, action, device):
        """Handles an action being performed on the device.

        The main Shelly device or component is identified based on the device
        and passed the action to handle at the component-level.

        :param action: The action that occurred.
        :param device: The device that was acted on.
        :return: None
        """
        shelly = self.shellies.get(device.id, None)
        if shelly is not None:
            shelly.handle_action(action)
        else:
            component = self.get_component(device.id)
            if component is not None:
                component.handle_action(action)

    def getDeviceStateList(self, device):
        """
        Generate a list of states for the Indigo device.

        The method ``get_device_state_list()`` is called on the Shelly or
        Component associated with the device. If the device was not found to be
        associated with an object, then a default state list is returned.

        :param device: The Indigo device.
        :return: A list of states for the device.
        """
        shelly = self.shellies.get(device.id, None)
        if shelly:
            return shelly.get_device_state_list()
        else:
            component = self.get_component(device.id)
            if component:
                return component.get_device_state_list()
            else:
                return indigo.PluginBase.getDeviceStateList(self, device)

    def getDeviceDisplayStateId(self, device):
        """
        Generate the state to show for the Indigo device in the devices list.

        The method ``get_device_display_state_id()`` is called on the Shelly or
        Component associated with the device. If the device was not found to be
        associated with an object, then a default state list is returned.

        The default state will be used if the device does not implement the method.

        :param device: The Indigo device.
        :return: A list of states for the device.
        """
        shelly = self.shellies.get(device.id, None)
        if shelly:
            return shelly.get_device_display_state_id()
        else:
            component = self.get_component(device.id)
            if component:
                return component.get_device_display_state_id()
            else:
                return indigo.PluginBase.getDeviceDisplayStateId(self, device)

    #
    # Plugin utilities
    #
    def get_prefs_config_ui_values(self):
        values_dict, errors = super().get_prefs_config_ui_values()

        # Show the defaults for unset BLE age preferences (ex: after an upgrade)
        if not values_dict.get("ble-max-packet-age", "").strip():
            values_dict["ble-max-packet-age"] = f"{MAX_BLE_PACKET_AGE:g}"
        if not values_dict.get("ble-max-event-age", "").strip():
            values_dict["ble-max-event-age"] = f"{MAX_BLE_EVENT_AGE:g}"

        return values_dict, errors

    def validate_prefs_config_ui(self, values_dict: dict):
        errors = indigo.Dict()

        # Save the defaults when no value was entered
        if not values_dict.get("ble-max-packet-age", "").strip():
            values_dict["ble-max-packet-age"] = f"{MAX_BLE_PACKET_AGE:g}"
        if not values_dict.get("ble-max-event-age", "").strip():
            values_dict["ble-max-event-age"] = f"{MAX_BLE_EVENT_AGE:g}"

        try:
            valid = float(values_dict["ble-max-packet-age"]) > 0
        except ValueError:
            valid = False
        if not valid:
            errors["ble-max-packet-age"] = "Must be a positive number of seconds."

        try:
            valid = float(values_dict["ble-max-event-age"]) > 0
        except ValueError:
            valid = False
        if not valid:
            errors["ble-max-event-age"] = "Must be a positive number of seconds."

        return len(errors) == 0, values_dict, errors

    def closedPrefsConfigUi(self, valuesDict, userCancelled):
        """
        Handler for the closing of a configuration UI.

        :param valuesDict: The values in the config.
        :param userCancelled: True or false to indicate if the config was cancelled.
        :return:
        """

        if userCancelled is False:
            self.setLogLevel(valuesDict.get("log-level", "info"))

    def get_shelly_devices(self, filter="", valuesDict=None, typeId="", targetId=0):
        """

        :return:
        """
        _shellies = []
        if filter:
            types = [cat.strip() for cat in filter.split(",")]
            for dev_type in types:
                for dev in indigo.devices.iter(dev_type):
                    _shellies.append((dev.id, dev.name))
        else:
            for dev in indigo.devices.iter("self"):
                device = self.shellies.get(dev.id, None)
                if device and isinstance(device, Shelly):
                    _shellies.append((dev.id, dev.name))

        _shellies.sort(key=lambda d: d[1])
        return _shellies

    def get_shelly_mqtt_devices(
        self, filter="", valuesDict=None, typeId="", targetId=0
    ):
        """
        List the Wi-Fi/Ethernet Shelly devices, which excludes BLU devices
        because they have no firmware to update and never report device events.

        :return: The menu items.
        """
        return [
            (dev_id, name)
            for dev_id, name in self.get_shelly_devices(filter=filter)
            if isinstance(self.shellies.get(dev_id), ShellyMQTT)
        ]

    def get_shelly_devices_for_verification(
        self, filter="", valuesDict=None, typeId="", targetId=0
    ):
        """
        List the started Shelly devices for the verification menu item, with
        unverified models first so they're quick to find.

        Each device shows its model, since one report covers every device of
        that model. An em dash separates them because device names often
        contain parentheses.

        :return: The menu items.
        """
        unverified = []
        verified = []
        for shelly in sorted(
            self.shellies.values(), key=lambda s: s.device.name.lower()
        ):
            item = (
                str(shelly.device.id),
                f"{shelly.device.name} — {shelly.display_name}",
            )
            if verified_devices[shelly.device.deviceTypeId]["verified_by"]:
                verified.append(item)
            else:
                unverified.append(item)

        return [
            ("none", "%%disabled:Unverified Models%%"),
            ("none", "%%separator%%"),
            *(unverified or [("none", "%%disabled:None%%")]),
            ("none", "%%disabled: %%"),
            ("none", "%%disabled:Community Verified Models%%"),
            ("none", "%%separator%%"),
            *(verified or [("none", "%%disabled:None%%")]),
        ]

    def report_device_verification(self, values_dict, menu_item_id):
        """
        Log a link to a device verification issue for the selected device, and
        optionally open it in a browser on the Indigo server.

        :param values_dict: The values from the menu item dialog.
        :param menu_item_id: The menu item id.
        :return: True to close the dialog, or a tuple with errors to keep it open.
        """
        device_id = values_dict.get("device-id", "")
        shelly = self.shellies.get(int(device_id)) if device_id.isdigit() else None
        if shelly is None:
            errors = indigo.Dict({"device-id": "You must select a device."})
            return False, values_dict, errors

        url = shelly.verification_url(
            firmware=shelly.device.pluginProps.get("version", ""),
            plugin_version=self.pluginVersion,
        )
        self.logger.info(
            f"Device verification report for '{shelly.device.name}': {url}"
        )
        if values_dict.get("open-browser", False):
            self.browserOpen(url)
        return True

    def get_broker_devices(self, filter="", valuesDict=None, typeId="", targetId=0):
        """
        Gets a list of available broker devices.

        :return: A list of brokers.
        """

        brokers = []
        for dev in indigo.devices.iter():
            if (
                dev.protocol == indigo.kProtocol.Plugin
                and dev.pluginId == "com.flyingdiver.indigoplugin.mqtt"
                and dev.deviceTypeId != "aggregator"
            ):
                brokers.append((dev.id, dev.name))

        brokers.sort(key=lambda tup: tup[1])
        return brokers

    def get_message_types(self, filter="", valuesDict=None, typeId="", targetId=0):
        """
        Gets the message types MQTT Connector triggers queue for the selected broker.

        :return: A list of message types.
        """
        values = valuesDict or {}
        return message_type_options(
            self._connector_trigger_props(),
            values.get("broker-id", ""),
            values.get("message-type", ""),
        )

    def _connector_trigger_props(self):
        # pluginProps only holds this plugin's own props, so read the Connector's from globalProps
        connector_id = "com.flyingdiver.indigoplugin.mqtt"
        return [
            trigger.globalProps[connector_id]
            for trigger in indigo.triggers.iter(connector_id)
            if trigger.pluginTypeId == "topicMatch"
        ]

    def broker_changed(self, valuesDict, typeId, devId):
        """Selects the broker's only message type, and clears one the new broker doesn't have."""
        options = message_type_options(
            self._connector_trigger_props(), valuesDict.get("broker-id", "")
        )
        valuesDict["message-type"] = message_type_after_broker_change(
            options, valuesDict.get("message-type", "")
        )
        return valuesDict

    def get_discovered_blu_addresses(
        self, filter="", valuesDict=None, typeId="", targetId=0
    ):
        if len(self.blu_address_devices) == 0:
            return [("none", "%%disabled:No discovered BLU devices%%")]

        identified_addresses = []
        unidentified_addresses = []

        for address, device_ids in self.blu_address_devices.copy().items():
            # Mark the address as unidentified if it isn't associated with a device
            if len(device_ids) == 0:
                unidentified_addresses.append((address, address))
            # Mark the address as identified since it is associated with one or more devices
            elif len(device_ids) == 1:
                shelly = self.shellies.get(next(iter(device_ids)))
                name = "<unknown>"
                if shelly:
                    name = shelly.device.name
                identified_addresses.append((address, f"{address} - {name}"))
            else:
                identified_addresses.append((address, f"{address} - <multiple>"))

        if len(identified_addresses) == 0:
            identified_addresses = [("none", "%%disabled:None%%")]
        if len(unidentified_addresses) == 0:
            unidentified_addresses = [("none", "%%disabled:None%%")]

        return [
            ("none", "%%disabled:Unidentified BLE Addresses%%"),
            ("none", "%%separator%%"),
            *unidentified_addresses,
            ("none", "%%disabled: %%"),
            ("none", "%%disabled:Identified BLE Addresses%%"),
            ("none", "%%separator%%"),
            *identified_addresses,
        ]

    def get_device_buttons(self, filter="", valuesDict=None, typeId="", targetId=0):
        """
        Returns the list of buttons available for a device.
        """
        button_count = 1

        if device_id := valuesDict.get("device-id"):
            shelly = self.shellies.get(int(device_id))
            if isinstance(shelly, ShellyBLU):
                button_count = shelly.button_count

        return [
            (str(button), f"Button {button}") for button in range(1, button_count + 1)
        ]

    def refresh(self, valuesDict, typeId, devId):
        return valuesDict

    def select_discovered_blu_address(self, valuesDict, typeId, devId):
        valuesDict["mac-address"] = valuesDict.get("discovered-mac-address", "")
        return valuesDict

    def get_component(self, device_id, component_type=None):
        """
        Gets the component tied to a device.

        :param device_id: The indigo device id.
        :param component_type: The type of the component on the device to find (ex:
            wifi). Leave out for the component the device was created for.
        :return: Component object for the device.
        """

        for shelly in self.shellies.values():
            if not isinstance(shelly, Shelly):
                continue
            component = shelly.get_component_for_device(device_id, component_type)
            if component is not None:
                return component
        return None

    def setLogLevel(self, level):
        """
        Helper method to set the logging level.

        :param level: Expected to be a string with a valid log level.
        :return: None
        """

        valid_log_levels = ["debug", "info", "warning"]
        if level not in valid_log_levels:
            self.logger.error(
                f"Attempted to set the log level to an unhandled value: {level}"
            )

        if level == "debug":
            self.indigo_log_handler.setLevel(logging.DEBUG)
            self.logger.debug("Log level set to debug")
        elif level == "info":
            self.indigo_log_handler.setLevel(logging.INFO)
            self.logger.info("Log level set to info")
        elif level == "warning":
            self.indigo_log_handler.setLevel(logging.WARNING)
            self.logger.warning("Log level set to warning")

    #
    # Device Configuration Callbacks
    #

    def write_component_configuration(
        self, values_dict, type_id, dev_id, *, component_type=None
    ):
        """
        Handler for the Write Configuration buttons.

        A functional component's device calls this directly, and the button writes
        the component the device was created for. The Shelly device's dialog has a
        button for each system component, and Indigo doesn't say which button was
        pressed, so each one calls an alias below that sets the component_type.

        :param values_dict: The settings dialog values.
        :param type_id: The device type.
        :param dev_id: The device the dialog is for.
        :param component_type: The type of the component on the device to write.
        :return: The dialog values and errors, so settings that can't be written are
            highlighted in the dialog, or None when there are none.
        """

        component = self.get_component(dev_id, component_type)
        if component is None:
            return None

        errors = component.write_config(values_dict)
        if errors:
            return values_dict, indigo.Dict(errors)
        return None

    write_system_configuration = partialmethod(
        write_component_configuration, component_type="sys"
    )
    write_wifi_configuration = partialmethod(
        write_component_configuration, component_type="wifi"
    )
    write_ble_configuration = partialmethod(
        write_component_configuration, component_type="ble"
    )
    write_htui_configuration = partialmethod(
        write_component_configuration, component_type="ht_ui"
    )

    def plugs_ui_color_changed(self, values_dict, type_id, dev_id):
        """
        Callback Indigo requires for the plugs' LED color pickers. The picked color is
        already in the dialog values, so there is nothing to do.
        """
        return values_dict

    def write_plugs_ui_configuration(self, values_dict, type_id, dev_id):
        """
        Handler for the plugs' LEDs and Button Write Configuration button, whose
        component is PLUGS_UI, PLUGUK_UI or PLUGPM_UI depending on the model.
        """
        for component_type in ("plugs_ui", "pluguk_ui", "plugpm_ui"):
            if self.get_component(dev_id, component_type):
                return self.write_component_configuration(
                    values_dict, type_id, dev_id, component_type=component_type
                )
        return None

    def action_handler(
        self, pluginAction=None, device=None, callerWaitingForResult=False
    ):
        """

        :param pluginAction:
        :param device:
        :param callerWaitingForResult:
        :return:
        """
        action = pluginAction.pluginTypeId

        # Helper code to extract a shelly device from a menu
        device_id = pluginAction.props.get("device-id", None)
        if device_id:
            try:
                device_id = int(device_id)
            except TypeError:
                device_id = None
        shelly = self.shellies.get(device_id, None)
        if not shelly:
            raise ValueError(f"No shelly object found for device id {device_id}")

        # Handle individual actions
        if action == "Shelly.CheckForUpdate":
            shelly.check_for_update()
        elif action == "Shelly.Update":
            stage = pluginAction.props.get("stage")
            shelly.update(stage)
