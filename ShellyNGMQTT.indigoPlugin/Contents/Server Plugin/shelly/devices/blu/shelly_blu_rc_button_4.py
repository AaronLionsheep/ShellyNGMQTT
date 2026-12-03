from typing import Any

from .shelly_blu import ShellyBLU


class ShellyBLURCButton4(ShellyBLU):
    """
    Creates a Shelly BLU RC Button 4 device class.
    """

    display_name = "Shelly BLU RC Button 4"
    indigo_type_id = "shelly-blu-rc-button-4"
    button_count = 4

    @classmethod
    def plugin_props(cls) -> dict[str, Any]:
        props = super().plugin_props()
        props.update(SupportsOnState=False, SupportsSensorValue=False)
        return props


class ShellyBLURCButton4ZB(ShellyBLURCButton4):
    """
    Creates a Shelly BLU RC Button 4 ZB device class.
    """

    display_name = "Shelly BLU RC Button 4 ZB"
    indigo_type_id = "shelly-blu-rc-button-4-zb"


class ShellyBLUWallSwitch4(ShellyBLURCButton4):
    """
    Creates a Shelly BLU Wall Switch 4 device class.

    It sends the same BTHome data as the RC Button 4: battery and four buttons.
    """

    display_name = "Shelly BLU Wall Switch 4"
    indigo_type_id = "shelly-blu-wall-switch-4"


class ShellyBLUWallSwitch4ZB(ShellyBLURCButton4):
    """
    Creates a Shelly BLU Wall Switch 4 ZB device class.

    It sends the same BTHome data as the RC Button 4: battery and four buttons.
    """

    display_name = "Shelly BLU Wall Switch 4 ZB"
    indigo_type_id = "shelly-blu-wall-switch-4-zb"
