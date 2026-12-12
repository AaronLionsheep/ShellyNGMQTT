"""
Every device class the plugin offers.

Only classes listed in DEVICE_CLASSES are available to the plugin, so family base classes
(ex: _Shelly1Base) and test fakes are simply left out.
"""

from .blu.shelly_blu_button1 import ShellyBLUButton1, ShellyBLUButtonTough1ZB
from .blu.shelly_blu_distance import ShellyBLUDistance
from .blu.shelly_blu_door_window import ShellyBLUDoorWindow, ShellyBLUDoorWindowZB
from .blu.shelly_blu_ht import ShellyBLUHT, ShellyBLUHTDisplayZB, ShellyBLUHTZB
from .blu.shelly_blu_motion import ShellyBLUMotion, ShellyBLUMotionZB
from .blu.shelly_blu_rc_button_4 import (
    ShellyBLURCButton4,
    ShellyBLURCButton4ZB,
    ShellyBLUWallSwitch4,
    ShellyBLUWallSwitch4ZB,
)
from .blu.shelly_blu_remote_control_zb import ShellyBLURemoteControlZB
from .mqtt.shelly_1 import (
    Shelly1Gen3,
    Shelly1Gen4,
    Shelly1MiniGen3,
    Shelly1MiniGen4,
    Shelly1PMGen3,
    Shelly1PMGen4,
    Shelly1PMMiniGen3,
    Shelly1PMMiniGen4,
    ShellyPlus1,
    ShellyPlus1PM,
)
from .mqtt.shelly_1l import Shelly1LGen3, Shelly1LGen4
from .mqtt.shelly_2_pm import Shelly2PMGen3, Shelly2PMGen4, ShellyPlus2PM
from .mqtt.shelly_2l import Shelly2LGen3, Shelly2LGen4
from .mqtt.shelly_dimmer import (
    ShellyDimmer0110VPMGen3,
    ShellyDimmer0110VPMGen4,
    ShellyDimmerGen3,
    ShellyDimmerGen4,
    ShellyDimmerGen4US,
    ShellyPlus010VDimmer,
)
from .mqtt.shelly_ht import ShellyHTGen3, ShellyPlusHT
from .mqtt.shelly_i4 import ShellyI4Gen3, ShellyI4Gen4, ShellyPlusI4
from .mqtt.shelly_plug import (
    ShellyOutdoorPlugSGen3,
    ShellyPlugCNGen3,
    ShellyPlugMGen3,
    ShellyPlugSGen3,
    ShellyPlugUSGen4,
    ShellyPlusPlug,
    ShellyPlusPlugS,
    ShellyPlusPlugUK,
)
from .mqtt.shelly_pm_mini import (
    ShellyPlugPMGen3,
    ShellyPlusPMMini,
    ShellyPMMiniGen3,
)
from .mqtt.shelly_pro_1 import ShellyPro1, ShellyPro1PM
from .mqtt.shelly_pro_2 import ShellyPro2
from .mqtt.shelly_pro_2_pm import ShellyPro2PM
from .mqtt.shelly_pro_3 import ShellyPro3
from .mqtt.shelly_pro_4_pm import ShellyPro4PM
from .mqtt.shelly_pro_dimmer_0110v_pm import ShellyProDimmer0110VPM
from .mqtt.shelly_pro_dimmer_1_pm import ShellyProDimmer1PM
from .mqtt.shelly_pro_dimmer_2_pm import ShellyProDimmer2PM
from .mqtt.shelly_pro_dual_cover_pm import ShellyProDualCoverPM
from .mqtt.shelly_shutter import ShellyShutterGen3
from .mqtt.shelly_walldimmer import ShellyPlusWallDimmer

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
    Shelly1MiniGen3,
    Shelly1PMGen3,
    Shelly1PMMiniGen3,
    Shelly1MiniGen4,
    Shelly1PMGen4,
    Shelly1PMMiniGen4,
    ShellyPlus2PM,
    Shelly2PMGen3,
    Shelly2PMGen4,
    ShellyPlusWallDimmer,
    ShellyPlusI4,
    ShellyI4Gen3,
    ShellyI4Gen4,
    ShellyPlusHT,
    ShellyHTGen3,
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
    Shelly1Gen3,
    Shelly1Gen4,
    ShellyDimmerGen3,
    ShellyDimmer0110VPMGen3,
    ShellyDimmerGen4,
    ShellyDimmerGen4US,
    ShellyDimmer0110VPMGen4,
    ShellyPMMiniGen3,
    Shelly1LGen3,
    Shelly1LGen4,
    Shelly2LGen3,
    Shelly2LGen4,
    ShellyShutterGen3,
    ShellyPlugSGen3,
    ShellyPlugMGen3,
    ShellyOutdoorPlugSGen3,
    ShellyPlugCNGen3,
    ShellyPlugUSGen4,
    ShellyPlugPMGen3,
)
