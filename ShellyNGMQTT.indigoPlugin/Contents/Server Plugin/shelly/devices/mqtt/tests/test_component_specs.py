from collections import Counter

import pytest
from shelly.components.computed.status_led import StatusLED
from shelly.components.functional.cover import Cover
from shelly.components.functional.humidity import Humidity
from shelly.components.functional.illuminance import Illuminance
from shelly.components.functional.input import Input
from shelly.components.functional.light import Light
from shelly.components.functional.pm1 import PM1
from shelly.components.functional.switch import Switch
from shelly.components.functional.temperature import Temperature
from shelly.components.spec import ComponentSpec
from shelly.components.system.ble import BLE
from shelly.components.system.device_power import DevicePower
from shelly.components.system.ethernet import Ethernet
from shelly.components.system.ht_ui import HT_UI
from shelly.components.system.mqtt import MQTT
from shelly.components.system.plugs_ui import PlugPMUI, PlugsUI, PlugUKUI
from shelly.components.system.script import Script
from shelly.components.system.system import System
from shelly.components.system.wifi import WiFi
from shelly.devices.catalog import DEVICE_CLASSES
from shelly.devices.mqtt.base import ShellyMQTT
from shelly.devices.mqtt.shelly_1 import _Shelly1Base
from shelly.devices.mqtt.shelly_1l import _Shelly1LBase
from shelly.devices.mqtt.shelly_2_pm import _Shelly2PMBase
from shelly.devices.mqtt.shelly_2l import _Shelly2LBase
from shelly.devices.mqtt.shelly_dimmer import _ShellyDimmerBase
from shelly.devices.mqtt.shelly_ht import _ShellyHTBase
from shelly.devices.mqtt.shelly_i4 import _ShellyI4Base
from shelly.devices.mqtt.shelly_plug import ShellyPlugUSGen4, _ShellyPlugBase
from shelly.devices.mqtt.shelly_pm_mini import _ShellyPMMiniBase
from shelly.devices.mqtt.shelly_pro_1 import _ShellyPro1Base
from shelly.devices.mqtt.shelly_pro_2 import ShellyPro2
from shelly.devices.mqtt.shelly_pro_2_pm import ShellyPro2PM
from shelly.devices.mqtt.shelly_pro_3 import ShellyPro3
from shelly.devices.mqtt.shelly_pro_4_pm import ShellyPro4PM
from shelly.devices.mqtt.shelly_pro_dimmer_0110v_pm import ShellyProDimmer0110VPM
from shelly.devices.mqtt.shelly_pro_dimmer_1_pm import ShellyProDimmer1PM
from shelly.devices.mqtt.shelly_pro_dimmer_2_pm import ShellyProDimmer2PM
from shelly.devices.mqtt.shelly_pro_dual_cover_pm import ShellyProDualCoverPM
from shelly.devices.mqtt.shelly_shutter import _ShellyShutterBase
from shelly.devices.mqtt.shelly_walldimmer import _ShellyWallDimmerBase

METERING = {
    "SupportsPowerMeter": "true",
    "SupportsEnergyMeter": "true",
    "SupportsEnergyMeterCurPower": "true",
}
SLEEPING = {"SupportsStatusRequest": False}


def main(component_class):
    """A component on the Shelly's own device, as (class, name, comp_id, props)."""
    return (component_class, None, 0, None)


def own(component_class, name, comp_id=0, props=None):
    """A component on its own child device, as (class, name, comp_id, props)."""
    return (component_class, name, comp_id, props)


def numbered(component_class, label, count, props=None):
    """Components numbered from 1 on their own devices, such as Input 1 and Input 2."""
    return [own(component_class, f"{label} {n + 1}", n, props) for n in range(count)]


SYSTEM = [main(System), main(WiFi), main(BLE), main(MQTT), main(Script)]
PRO_SYSTEM = [
    main(System),
    main(WiFi),
    main(Ethernet),
    main(BLE),
    main(MQTT),
    main(Script),
]


def family(base, **attributes):
    """Every model class in DEVICE_CLASSES on a family base whose attributes match."""
    classes = tuple(
        cls
        for cls in DEVICE_CLASSES
        if issubclass(cls, base)
        and all(getattr(cls, key) == value for key, value in attributes.items())
    )
    assert classes, f"no {base.__name__} models with {attributes}"
    return classes


# (model classes, main device props, expected components)
EXPECTED = [
    (
        family(_Shelly1Base, power_metering=False),
        {},
        [*SYSTEM, own(Switch, "Switch"), own(Input, "Input")],
    ),
    (
        family(_Shelly1Base, power_metering=True),
        {},
        [*SYSTEM, own(Switch, "Switch", props=METERING), own(Input, "Input")],
    ),
    (
        family(_Shelly1LBase),
        {},
        [*SYSTEM, own(Switch, "Switch"), *numbered(Input, "Input", 2)],
    ),
    (
        family(_Shelly2LBase),
        {},
        [*SYSTEM, *numbered(Switch, "Switch", 2), *numbered(Input, "Input", 2)],
    ),
    (
        family(_Shelly2PMBase),
        {"profile": "switch"},
        [
            *SYSTEM,
            *numbered(Switch, "Switch", 2, METERING),
            *numbered(Input, "Input", 2),
        ],
    ),
    (
        family(_Shelly2PMBase),
        {},
        [
            *SYSTEM,
            *numbered(Switch, "Switch", 2, METERING),
            *numbered(Input, "Input", 2),
        ],
    ),
    (
        family(_Shelly2PMBase),
        {"profile": "cover"},
        [*SYSTEM, own(Cover, "Cover", props=METERING), *numbered(Input, "Input", 2)],
    ),
    (
        family(_ShellyDimmerBase, power_metering=False),
        {},
        [*SYSTEM, own(Light, "Light"), *numbered(Input, "Input", 2)],
    ),
    (
        family(_ShellyDimmerBase, power_metering=True),
        {},
        [*SYSTEM, own(Light, "Light", props=METERING), *numbered(Input, "Input", 2)],
    ),
    (
        family(_ShellyHTBase),
        {},
        [
            main(System),
            main(WiFi),
            main(BLE),
            main(MQTT),
            main(DevicePower),
            main(HT_UI),
            own(Temperature, "Temperature", props=SLEEPING),
            own(Humidity, "Humidity", props=SLEEPING),
        ],
    ),
    (family(_ShellyI4Base), {}, [*SYSTEM, *numbered(Input, "Input", 4)]),
    (
        family(_ShellyPlugBase, ui_component=None),
        {},
        [*SYSTEM, own(Switch, "Switch", props=METERING)],
    ),
    (
        family(_ShellyPlugBase, ui_component=PlugUKUI),
        {},
        [*SYSTEM, main(PlugUKUI), own(Switch, "Switch", props=METERING)],
    ),
    (
        family(_ShellyPlugBase, ui_component=PlugUKUI),
        {PlugsUI.led_prop: True},
        [
            *SYSTEM,
            main(PlugUKUI),
            own(StatusLED, "Status LED"),
            own(Switch, "Switch", props=METERING),
        ],
    ),
    *(
        (
            tuple(
                cls
                for cls in family(_ShellyPlugBase, ui_component=PlugsUI)
                if cls is not ShellyPlugUSGen4
            ),
            props,
            [*SYSTEM, main(PlugsUI), *led, own(Switch, "Switch", props=METERING)],
        )
        for props, led in (
            ({}, []),
            ({PlugsUI.led_prop: False}, []),
            ({PlugsUI.led_prop: True}, [own(StatusLED, "Status LED")]),
        )
    ),
    *(
        (
            (ShellyPlugUSGen4,),
            props,
            [
                *SYSTEM,
                main(PlugsUI),
                *led,
                own(Switch, "Switch", props=METERING),
                own(Illuminance, "Illuminance"),
            ],
        )
        for props, led in (
            ({}, []),
            ({PlugsUI.led_prop: True}, [own(StatusLED, "Status LED")]),
        )
    ),
    (
        family(_ShellyPMMiniBase, ui_component=None),
        {},
        [*SYSTEM, own(PM1, "Power Meter")],
    ),
    # The PM's LED settings have no LED color device, even when the prop is set
    *(
        (
            family(_ShellyPMMiniBase, ui_component=PlugPMUI),
            props,
            [*SYSTEM, main(PlugPMUI), own(PM1, "Power Meter")],
        )
        for props in ({}, {PlugsUI.led_prop: True})
    ),
    (
        family(_ShellyPro1Base, power_metering=False),
        {},
        [*PRO_SYSTEM, own(Switch, "Switch"), *numbered(Input, "Input", 2)],
    ),
    (
        family(_ShellyPro1Base, power_metering=True),
        {},
        [
            *PRO_SYSTEM,
            own(Switch, "Switch", props=METERING),
            *numbered(Input, "Input", 2),
        ],
    ),
    (
        (ShellyPro2,),
        {},
        [*PRO_SYSTEM, *numbered(Switch, "Switch", 2), *numbered(Input, "Input", 2)],
    ),
    (
        (ShellyPro2PM,),
        {"profile": "switch"},
        [
            *PRO_SYSTEM,
            *numbered(Switch, "Switch", 2, METERING),
            *numbered(Input, "Input", 2),
        ],
    ),
    (
        (ShellyPro2PM,),
        {"profile": "cover"},
        [
            *PRO_SYSTEM,
            own(Cover, "Cover", props=METERING),
            *numbered(Input, "Input", 2),
        ],
    ),
    (
        (ShellyPro3,),
        {},
        [*PRO_SYSTEM, *numbered(Switch, "Switch", 3), *numbered(Input, "Input", 3)],
    ),
    (
        (ShellyPro4PM,),
        {},
        [
            *PRO_SYSTEM,
            *numbered(Switch, "Switch", 4, METERING),
            *numbered(Input, "Input", 4),
        ],
    ),
    *(
        (
            (cls,),
            {},
            [
                *PRO_SYSTEM,
                own(Light, "Light", props=METERING),
                *numbered(Input, "Input", 2),
            ],
        )
        for cls in (ShellyProDimmer1PM, ShellyProDimmer0110VPM)
    ),
    (
        (ShellyProDimmer2PM,),
        {},
        [
            *PRO_SYSTEM,
            *numbered(Light, "Light", 2, METERING),
            *numbered(Input, "Input", 4),
        ],
    ),
    (
        (ShellyProDualCoverPM,),
        {},
        [
            *PRO_SYSTEM,
            *numbered(Cover, "Cover", 2, METERING),
            *numbered(Input, "Input", 4),
        ],
    ),
    (
        family(_ShellyShutterBase),
        {},
        [*SYSTEM, own(Cover, "Cover", props=METERING), *numbered(Input, "Input", 2)],
    ),
    (
        family(_ShellyWallDimmerBase),
        {},
        [*SYSTEM, own(Light, "Light", props=METERING)],
    ),
]

CASES = [
    pytest.param(cls, props, expected, id=f"{cls.__name__}-{props}")
    for classes, props, expected in EXPECTED
    for cls in classes
]
MQTT_CLASSES = [cls for cls in DEVICE_CLASSES if issubclass(cls, ShellyMQTT)]


def describe(specs):
    """The specs as (class, name, comp_id, props), to compare with EXPECTED."""
    return [(s.component_class, s.name, s.comp_id, s.props) for s in specs]


def device_groups(specs):
    """The specs of the components that share each Indigo device: the main device's, then each child's."""
    main_device = []
    children = []
    for spec in specs:
        if spec.component_class.device_type_id:
            children.append([spec, *spec.companions])
        else:
            main_device += [spec, *spec.companions]
    return [main_device, *children]


@pytest.mark.parametrize("cls, props, expected", CASES)
class TestComponentSpecs:
    def test_expected_components(self, cls, props, expected):
        """Each model (and profile) declares the components and child device names it always had, so existing devices are still found"""
        assert describe(cls.component_specs(props)) == expected

    def test_child_devices_named(self, cls, props, expected):
        """A component with its own device has a name to find it by, and a component on the main device has none"""
        for spec in cls.component_specs(props):
            assert (spec.name is not None) == bool(spec.component_class.device_type_id)

    def test_ethernet_has_wifi(self, cls, props, expected):
        """Ethernet writes the ip-address state that WiFi declares, so a device with Ethernet must have WiFi too"""
        for group in device_groups(cls.component_specs(props)):
            classes = {spec.component_class for spec in group}
            assert Ethernet not in classes or WiFi in classes

    def test_unique_child_device_names(self, cls, props, expected):
        """Child devices are found by name, so two components never share one by accident"""
        names = [spec.name for spec in cls.component_specs(props) if spec.name]
        assert len(names) == len(set(names))

    def test_unique_component_ids(self, cls, props, expected):
        """Messages are routed by type and id, so no two components can claim the same one"""
        ids = Counter(
            (spec.component_class.component_type, spec.comp_id)
            for spec in cls.component_specs(props)
            if spec.component_class.component_type
        )
        assert [key for key, count in ids.items() if count > 1] == []

    def test_dialog_fields_dont_clash(self, cls, props, expected):
        """Components on one device share its settings dialog, so their field ids must differ"""
        for group in device_groups(cls.component_specs(props)):
            fields = Counter(
                component_class.config_prop(key, field)
                for component_class in {spec.component_class for spec in group}
                for key, field in component_class.config_fields.items()
            )
            assert [prop for prop, count in fields.items() if count > 1] == []


@pytest.mark.parametrize("cls", MQTT_CLASSES)
def test_every_model_covered(cls):
    """A new Wi-Fi/Ethernet model needs its expected components added to EXPECTED"""
    assert any(cls is case.values[0] for case in CASES)


@pytest.mark.parametrize(
    "cls", [cls for cls in MQTT_CLASSES if cls.supports_cover_profile]
)
def test_every_profile_covered(cls):
    """Models with a cover profile are checked with both profiles"""
    profiles = {
        case.values[1].get("profile") for case in CASES if case.values[0] is cls
    }
    assert {"switch", "cover"} <= profiles


@pytest.mark.parametrize("cls", [_Shelly2PMBase, ShellyPro2PM])
def test_unknown_profile(cls):
    """An unknown profile is refused instead of creating the wrong devices"""
    with pytest.raises(ValueError, match="Unknown profile: dimmer"):
        cls.component_specs({"profile": "dimmer"})


class TestComponentSpec:
    def test_only_class_is_positional(self):
        """Everything but the class is keyword-only, so declarations say what each value is"""
        with pytest.raises(TypeError):
            ComponentSpec(Switch, "Switch")

    def test_defaults(self):
        """A bare spec is a component on the main device with id 0 and no companions"""
        spec = ComponentSpec(WiFi)
        assert (spec.name, spec.comp_id, spec.props, spec.companions) == (
            None,
            0,
            None,
            (),
        )

    def test_frozen(self):
        """Specs can't be changed after a model declares them"""
        spec = ComponentSpec(Switch, name="Switch")
        with pytest.raises(AttributeError):
            spec.name = "Relay"  # type: ignore[misc]
