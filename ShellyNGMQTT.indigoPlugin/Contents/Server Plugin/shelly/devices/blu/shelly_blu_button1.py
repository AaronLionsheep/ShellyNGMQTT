from typing import Any

from .shelly_blu import ShellyBLU


class ShellyBLUButton1(ShellyBLU):
    """
    Creates a Shelly BLU Button1 device class.
    """

    display_name = "Shelly BLU Button1"
    indigo_type_id = "shelly-blu-button1"
    button_count = 1

    @classmethod
    def plugin_props(cls) -> dict[str, Any]:
        props = super().plugin_props()
        props.update(SupportsOnState=False, SupportsSensorValue=False)
        return props


class ShellyBLUButtonTough1ZB(ShellyBLUButton1):
    """
    Creates a Shelly BLU Button Tough 1 ZB device class.
    """

    display_name = "Shelly BLU Button Tough 1 ZB"
    indigo_type_id = "shelly-blu-button-tough-1-zb"
