"""
Every device class the plugin offers.

Only classes listed in DEVICE_CLASSES are available to the plugin, so family base classes
(ex: _Shelly1Base) and test fakes are simply left out.
"""

from .shelly_1 import ShellyPlus1, ShellyPlus1PM
from .shelly_2_pm import ShellyPlus2PM
from .shelly_blu_button1 import ShellyBLUButton1
from .shelly_blu_button_tough_1_zb import ShellyBLUButtonTough1ZB
from .shelly_blu_distance import ShellyBLUDistance
from .shelly_blu_door_window import ShellyBLUDoorWindow
from .shelly_blu_door_window_zb import ShellyBLUDoorWindowZB
from .shelly_blu_ht import ShellyBLUHT
from .shelly_blu_ht_display_zb import ShellyBLUHTDisplayZB
from .shelly_blu_ht_zb import ShellyBLUHTZB
from .shelly_blu_motion import ShellyBLUMotion
from .shelly_blu_motion_zb import ShellyBLUMotionZB
from .shelly_blu_rc_button_4 import ShellyBLURCButton4
from .shelly_blu_rc_button_4_zb import ShellyBLURCButton4ZB
from .shelly_blu_remote_control_zb import ShellyBLURemoteControlZB
from .shelly_blu_wall_switch_4 import ShellyBLUWallSwitch4
from .shelly_blu_wall_switch_4_zb import ShellyBLUWallSwitch4ZB
from .shelly_dimmer import ShellyPlus010VDimmer
from .shelly_ht import ShellyPlusHT
from .shelly_i4 import ShellyPlusI4
from .shelly_plug import ShellyPlusPlug, ShellyPlusPlugS, ShellyPlusPlugUK
from .shelly_pm_mini import ShellyPlusPMMini
from .shelly_pro_1 import ShellyPro1, ShellyPro1PM
from .shelly_pro_2 import ShellyPro2
from .shelly_pro_2_pm import ShellyPro2PM
from .shelly_pro_3 import ShellyPro3
from .shelly_pro_4_pm import ShellyPro4PM
from .shelly_pro_dimmer_0110v_pm import ShellyProDimmer0110VPM
from .shelly_pro_dimmer_1_pm import ShellyProDimmer1PM
from .shelly_pro_dimmer_2_pm import ShellyProDimmer2PM
from .shelly_pro_dual_cover_pm import ShellyProDualCoverPM
from .shelly_walldimmer import ShellyPlusWallDimmer

DEVICE_CLASSES = (
    ShellyBLUDoorWindow,
    ShellyBLUDoorWindowZB,
    ShellyBLUButton1,
    ShellyBLURCButton4,
    ShellyBLURCButton4ZB,
    ShellyBLUButtonTough1ZB,
    ShellyBLUDistance,
    ShellyBLUHT,
    ShellyBLUHTDisplayZB,
    ShellyBLUHTZB,
    ShellyBLUMotion,
    ShellyBLUMotionZB,
    ShellyBLUWallSwitch4,
    ShellyBLUWallSwitch4ZB,
    ShellyBLURemoteControlZB,
    ShellyPlus010VDimmer,
    ShellyPlus1,
    ShellyPlus1PM,
    ShellyPlus2PM,
    ShellyPlusWallDimmer,
    ShellyPlusI4,
    ShellyPlusHT,
    ShellyPlusPMMini,
    ShellyPlusPlug,
    ShellyPlusPlugS,
    ShellyPlusPlugUK,
    ShellyPro1,
    ShellyPro1PM,
    ShellyPro2,
    ShellyPro2PM,
    ShellyPro3,
    ShellyPro4PM,
    ShellyProDimmer1PM,
    ShellyProDimmer2PM,
    ShellyProDimmer0110VPM,
    ShellyProDualCoverPM,
)
