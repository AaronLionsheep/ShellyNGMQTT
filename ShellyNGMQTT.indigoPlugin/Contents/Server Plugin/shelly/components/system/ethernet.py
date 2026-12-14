from ..component import Component


class Ethernet(Component):
    """
    The Ethernet component handles the ethernet interface of devices.
    """

    component_type = "ethernet"
    device_type_id = ""

    def get_config(self):
        """
        Get the configuration of the Ethernet.

        :return: config
        """

        # TODO: get the config
        return

    def set_config(self, config):
        """
        Set the configuration for the Ethernet.

        :param config: An InputConfig object to upload to the device.
        :return: None
        """

        # TODO: set the config
        return

    def get_status(self):
        """
        The status of the Ethernet component contains the IP address which can
        be used to access the device over ethernet.

        :return: status (dict)
        """

        params = {"id": self.comp_id}

        self.shelly.publish_rpc("Eth.GetStatus", params, callback=self.process_status)

    def process_status(self, status, error=None):
        """
        A method that processes the status of the Ethernet.

        :param error:
        :param status: The status message
        :return:
        """

        if error and error.get("code", 0) != 404:
            self.log_rpc_error("read status", error)
            return

        # The ip-address state is in WiFi's states, since every model with Ethernet has
        # WiFi (test_component_specs checks this)
        if status and status.get("ip", None):
            self.device.updateStatesOnServer(
                [{"key": "ip-address", "value": status.get("ip_address", None)}]
            )
