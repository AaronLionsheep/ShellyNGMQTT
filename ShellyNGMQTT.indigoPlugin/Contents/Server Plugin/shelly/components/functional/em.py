from typing import ClassVar

import indigo  # pyright: ignore[reportMissingImports, reportMissingModuleSource]

from ..component import Component, ConfigField

PHASES = ("a", "b", "c")


class EM(Component):
    """
    The EM component handles a three-phase energy meter, as found on the
    Shelly Pro 3EM in its three-phase profile.

    Like PM1, it has no output to control. The device reports the instantaneous
    values in the EM status and the accumulated energy in the separate EMData
    status, so both are read here and shown on one Indigo device.
    """

    component_type = "em"
    device_type_id = "component-em"
    config_fields: ClassVar[dict[str, ConfigField]] = {
        "name": ConfigField(nullable=True),
    }

    @classmethod
    def plugin_props(cls) -> dict:
        props = super().plugin_props()
        props.update(
            SupportsOnState=False,
            SupportsSensorValue=False,
            SupportsPowerMeter=True,
            SupportsEnergyMeter=True,
            SupportsEnergyMeterCurPower=True,
        )
        return props

    @staticmethod
    def states_from_status(status) -> list[dict]:
        """
        Build the state updates for an EM status.

        A NotifyStatus only holds the fields that changed, so only the fields
        present in the status produce an update.

        :param status: The EM status.
        :return: The state updates, as for updateStatesOnServer.
        """
        updated_states = []

        # The total power drives the standard Indigo power meter state.
        power = status.get("total_act_power")
        if power is not None:
            updated_states.append(
                {"key": "curEnergyLevel", "value": power, "uiValue": f"{power} W"}
            )

        apparent_power = status.get("total_aprt_power")
        if apparent_power is not None:
            updated_states.append(
                {
                    "key": "apparent_power",
                    "value": apparent_power,
                    "uiValue": f"{apparent_power} VA",
                }
            )

        for phase in PHASES:
            for state, field, unit in (
                ("voltage", "voltage", "V"),
                ("current", "current", "A"),
                ("power", "act_power", "W"),
            ):
                value = status.get(f"{phase}_{field}")
                if value is not None:
                    updated_states.append(
                        {
                            "key": f"{state}_{phase}",
                            "value": value,
                            "uiValue": f"{value} {unit}",
                        }
                    )

        return updated_states

    @staticmethod
    def states_from_emdata(status) -> list[dict]:
        """
        Build the state updates for an EMData status.

        The device reports watt-hours, but Indigo's accumEnergyTotal is defined
        in kilowatt-hours.

        :param status: The EMData status.
        :return: The state updates, as for updateStatesOnServer.
        """
        updated_states = []

        energy_total = status.get("total_act")
        if energy_total is not None:
            energy_total_kwh = energy_total / 1000
            updated_states.append(
                {
                    "key": "accumEnergyTotal",
                    "value": energy_total_kwh,
                    "uiValue": f"{energy_total_kwh:.3f} kWh",
                }
            )

        returned_total = status.get("total_act_ret")
        if returned_total is not None:
            returned_total_kwh = returned_total / 1000
            updated_states.append(
                {
                    "key": "returned_energy",
                    "value": returned_total_kwh,
                    "uiValue": f"{returned_total_kwh:.3f} kWh",
                }
            )

        return updated_states

    def __init__(self, shelly, device_id, comp_id=0):
        """
        Create an EM component and assign it to a ShellyNG device.

        :param shelly: The main ShellyNG device object.
        :param comp_id: The integer identifier for the component
        """

        super().__init__(shelly, device_id, comp_id)

    def get_device_state_list(self):
        """
        Build the device state list for the device.

        :return: The device state list.
        """
        states = super().get_device_state_list()

        for phase in PHASES:
            label = phase.upper()
            states.extend(
                [
                    indigo.activePlugin.getDeviceStateDictForNumberType(
                        f"voltage_{phase}",
                        f"Voltage Phase {label} (volts)",
                        f"Voltage Phase {label} (volts)",
                    ),
                    indigo.activePlugin.getDeviceStateDictForNumberType(
                        f"current_{phase}",
                        f"Current Phase {label} (Amps)",
                        f"Current Phase {label} (Amps)",
                    ),
                    indigo.activePlugin.getDeviceStateDictForNumberType(
                        f"power_{phase}",
                        f"Power Phase {label} (Watts)",
                        f"Power Phase {label} (Watts)",
                    ),
                ]
            )

        states.extend(
            [
                indigo.activePlugin.getDeviceStateDictForNumberType(
                    "apparent_power",
                    "Apparent Power (VA)",
                    "Apparent Power (VA)",
                ),
                indigo.activePlugin.getDeviceStateDictForNumberType(
                    "returned_energy", "Returned Energy (kWh)", "Returned Energy (kWh)"
                ),
            ]
        )

        return states

    def get_device_display_state_id(self):
        """
        Show the current power draw in the device list.

        A meter has no output, so this component never writes onOffState.

        :return: The state name.
        """
        return "curEnergyLevel"

    def update_state_image(self):
        """
        Show the energy meter icon, using the off version when nothing is drawing power.

        The saved power state is used because a NotifyStatus may only include
        the fields that changed.

        :return: None
        """
        power = self.device.states.get("curEnergyLevel", 0) or 0
        image = (
            indigo.kStateImageSel.EnergyMeterOn
            if power > 0
            else indigo.kStateImageSel.EnergyMeterOff
        )
        self.device.updateStateImageOnServer(image)

    def get_config(self):
        """
        Get the configuration of the energy meter.

        :return: config
        """

        self.shelly.publish_rpc(
            "EM.GetConfig", {"id": self.comp_id}, callback=self.process_config
        )

    def set_config(self, config):
        """
        Set the configuration for the energy meter.

        :param config: A config object to upload to the device.
        :return: None
        """

        self.shelly.publish_rpc(
            "EM.SetConfig",
            {"id": self.comp_id, "config": config},
            callback=self.process_set_config,
        )

    def get_status(self):
        """
        The EM status holds the instantaneous values and the EMData status the
        accumulated energy, so both are requested.

        :return: None
        """

        self.shelly.publish_rpc(
            "EM.GetStatus", {"id": self.comp_id}, callback=self.process_status
        )
        self.shelly.publish_rpc(
            "EMData.GetStatus",
            {"id": self.comp_id},
            callback=self.process_emdata_status,
        )

    def process_status(self, status, error=None):
        """
        A method that processes the status of the energy meter.

        :param status: The status message
        :param error:
        :return:
        """

        if error:
            self.log_rpc_error("read status", error)
            return

        updated_states = [
            state
            for state in self.states_from_status(status)
            if state["key"] in self.device.states
        ]
        self.device.updateStatesOnServer(updated_states)
        self.update_state_image()

    def process_emdata_status(self, status, error=None):
        """
        A method that processes the accumulated energy of the energy meter.

        :param status: The EMData status
        :param error:
        :return:
        """

        if error:
            self.log_rpc_error("read energy", error)
            return

        updated_states = [
            state
            for state in self.states_from_emdata(status)
            if state["key"] in self.device.states
        ]
        self.device.updateStatesOnServer(updated_states)
