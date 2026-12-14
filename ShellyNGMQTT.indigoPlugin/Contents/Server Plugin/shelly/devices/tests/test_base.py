import logging
from urllib.parse import parse_qs, urlsplit

import pytest
from shelly.components.computed.status_led import StatusLED
from shelly.components.functional.switch import Switch
from shelly.components.system.ble import BLE
from shelly.components.system.plugs_ui import PlugUKUI
from shelly.components.system.script import Script
from shelly.components.system.wifi import WiFi
from shelly.devices.base import Shelly
from shelly.devices.blu.shelly_blu_ht import ShellyBLUHT
from shelly.devices.catalog import DEVICE_CLASSES
from shelly.devices.mqtt.base import ShellyMQTT
from shelly.devices.mqtt.shelly_ht import ShellyHTGen3, ShellyPlusHT
from shelly.devices.mqtt.shelly_pro_2 import ShellyPro2


def query(url):
    """The query parameters of a URL, with single values unwrapped."""
    return {key: value[0] for key, value in parse_qs(urlsplit(url).query).items()}


class TestPluginProps:
    def test_wifi_default(self):
        """Wi-Fi main devices hide the on/off state and sensor value they don't have"""
        assert ShellyPro2.plugin_props() == {
            "SupportsStatusRequest": True,
            "SupportsOnState": False,
            "SupportsSensorValue": False,
        }

    def test_plus_ht(self):
        """The sleeping Plus H&T can't answer status requests and reports its battery"""
        assert ShellyPlusHT.plugin_props() == {
            "SupportsStatusRequest": False,
            "SupportsOnState": False,
            "SupportsSensorValue": False,
            "SupportsBatteryLevel": True,
        }

    def test_ht_gen3(self):
        """The sleeping H&T Gen3 shares the Plus H&T props: no status requests, battery level"""
        assert ShellyHTGen3.plugin_props() == ShellyPlusHT.plugin_props()

    def test_returns_new_dict(self):
        """Each call returns a separate dict so devices never share props"""
        assert Shelly.plugin_props() is not Shelly.plugin_props()

    @pytest.mark.parametrize("model_class", DEVICE_CLASSES)
    def test_every_model_sets_on_state_and_sensor_value(self, model_class):
        """Indigo falls back to showing an on/off state when these props are missing (#193)"""
        props = model_class.plugin_props()

        assert "SupportsOnState" in props
        assert "SupportsSensorValue" in props


class TestRestartProps:
    def test_default(self):
        """Saving a changed broker, address, message type or BLU relay restarts the device"""
        assert ShellyPro2.restart_props() == [
            "broker-id",
            "address",
            "message-type",
            "blu-relay",
        ]


class TestVerificationUrl:
    def test_issue_form(self):
        """The link opens the device verification form in the plugin's repository"""
        url = urlsplit(ShellyPro2.verification_url())

        assert url.netloc == "github.com"
        assert url.path == "/AaronLionsheep/ShellyNGMQTT/issues/new"
        assert query(ShellyPro2.verification_url())["template"] == (
            "device-verification.yml"
        )

    def test_model_details(self):
        """The title names the model, since GitHub can't fill in the model dropdown from a link"""
        fields = query(ShellyBLUHT.verification_url())

        assert fields["title"] == "Verify Shelly BLU H&T"
        assert "model" not in fields

    def test_versions(self):
        """Known versions are filled in so the reporter doesn't have to look them up"""
        fields = query(
            ShellyPro2.verification_url(firmware="1.4.4", plugin_version="1.5.0")
        )

        assert fields["firmware"] == "1.4.4"
        assert fields["plugin-version"] == "1.5.0"

    def test_unknown_versions_left_blank(self):
        """Empty versions are left out so the form shows its placeholders"""
        fields = query(ShellyPro2.verification_url())

        assert "firmware" not in fields
        assert "plugin-version" not in fields

    def test_special_characters_encoded(self):
        """Names with "&" and "/" can't break the query string"""
        url = ShellyBLUHT.verification_url(firmware="20241011/1.4.4&x=1")

        assert "&x=1" not in url
        assert query(url)["firmware"] == "20241011/1.4.4&x=1"


def log_rpc_error(device_name, action, error):
    """Log an RPC error through a bare Shelly, skipping __init__ which looks up the Indigo device."""
    shelly = object.__new__(Shelly)
    shelly.logger = logging.getLogger("Plugin.ShellyNGMQTT")
    shelly.log_rpc_error(device_name, action, error)


class TestLogRpcError:
    def test_readable_message(self, caplog):
        """The log names the device, what failed, and Shelly's message and code instead of a raw dict"""
        log_rpc_error(
            "Kitchen Light",
            "read status",
            {"code": -105, "message": "Argument 'id', value 3 not found!"},
        )

        assert caplog.record_tuples == [
            (
                "Plugin.ShellyNGMQTT",
                logging.ERROR,
                "\"Kitchen Light\" failed to read status: Argument 'id', value 3 not found! (code -105)",
            )
        ]

    def test_missing_message(self, caplog):
        """An error without a message still logs a readable line instead of raising"""
        log_rpc_error("Kitchen Shelly", "read configuration", {"code": 404})

        assert caplog.messages == [
            '"Kitchen Shelly" failed to read configuration: Unknown error (code 404)'
        ]


SHELLY_DEVICE_ID = 100
SWITCH_DEVICE_ID = 101


def bare_shelly():
    """A Shelly with a switch on its own device and Wi-Fi and BLE on the Shelly's, skipping __init__ which looks up the Indigo device."""
    shelly = object.__new__(ShellyMQTT)
    shelly.device_id = SHELLY_DEVICE_ID
    shelly.logger = logging.getLogger("Plugin.ShellyNGMQTT")
    shelly.components = [Switch(shelly, SWITCH_DEVICE_ID), WiFi(shelly), BLE(shelly)]
    return shelly


class TestGetComponentForDevice:
    def test_system_components_share_shelly_device(self):
        """System components have no device of their own, so they belong to the Shelly's"""
        shelly = bare_shelly()
        assert shelly.get_component(component_type="wifi").device_id == SHELLY_DEVICE_ID

    def test_functional_component(self):
        """A component device finds the component it was created for without a type"""
        shelly = bare_shelly()
        assert shelly.get_component_for_device(SWITCH_DEVICE_ID) is (
            shelly.get_component(component_type="switch")
        )

    def test_shelly_device_has_no_main_component(self):
        """Without a type, the Shelly's device doesn't pick one of its system components"""
        assert bare_shelly().get_component_for_device(SHELLY_DEVICE_ID) is None

    @pytest.mark.parametrize("component_type", ["wifi", "ble"])
    def test_system_component_by_type(self, component_type):
        """A type picks the matching system component on the Shelly's device"""
        shelly = bare_shelly()
        component = shelly.get_component_for_device(SHELLY_DEVICE_ID, component_type)
        assert component is shelly.get_component(component_type=component_type)

    def test_functional_component_by_type(self):
        """A type also finds the component a device was created for"""
        shelly = bare_shelly()
        assert shelly.get_component_for_device(SWITCH_DEVICE_ID, "switch") is (
            shelly.get_component(component_type="switch")
        )

    @pytest.mark.parametrize(
        ("device_id", "component_type"),
        [(SHELLY_DEVICE_ID, "switch"), (SWITCH_DEVICE_ID, "wifi"), (999, None)],
    )
    def test_not_on_device(self, device_id, component_type):
        """A component on another device, or an unknown device, isn't returned"""
        assert bare_shelly().get_component_for_device(device_id, component_type) is None


class TestComponentLookups:
    def test_clock_untrusted_without_system(self):
        """A Shelly without a System component can't vouch for its clock"""
        assert bare_shelly().clock_trusted() is False

    def test_script_handles_any_id(self):
        """The Script component is found for every script id, since it manages them all"""
        shelly = bare_shelly()
        script = Script(shelly, SHELLY_DEVICE_ID, comp_id=0)
        shelly.components.append(script)
        assert shelly.get_component(component_type="script", comp_id=3) is script

    def test_status_led_finds_plug_ui(self):
        """The Status LED reads and writes the config of its plug's own UI component"""
        shelly = bare_shelly()
        shelly.ui_component = PlugUKUI
        ui = PlugUKUI(shelly)
        led = StatusLED(shelly, 102)
        shelly.components += [ui, led]
        assert led.ui is ui
