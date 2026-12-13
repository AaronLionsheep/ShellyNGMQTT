from shelly.components.system.plugs_ui import PlugPMUI
from shelly.devices.mqtt.shelly_pm_mini import (
    ShellyPlugPMGen3,
    ShellyPlusPMMini,
    ShellyPMMiniGen3,
)


class TestShellyPMMiniGen3:
    def test_display_name(self):
        """The display name must match the Devices.xml name so the model is found"""
        assert ShellyPMMiniGen3.display_name == "Shelly PM Mini Gen3"

    def test_models(self):
        """The Gen3 model ID from the Shelly KB must be claimed so devices are matched to this class"""
        assert ShellyPMMiniGen3.models == ("S3PM-001PCEU16",)
        assert ShellyPMMiniGen3.generation == 3

    def test_plugin_props_match_plus(self):
        """The Gen3 shares the metering-only base, so its props match the Plus PM Mini"""
        assert ShellyPMMiniGen3.plugin_props() == ShellyPlusPMMini.plugin_props()


class TestShellyPlugPMGen3:
    def test_metadata(self):
        """The names and model ID from the Shelly KB must match Devices.xml so the model is found"""
        assert ShellyPlugPMGen3.display_name == "Shelly Plug PM Gen3"
        assert ShellyPlugPMGen3.indigo_type_id == "shelly-plug-pm-gen3"
        assert ShellyPlugPMGen3.models == ("S3PL-30116EU",)
        assert ShellyPlugPMGen3.generation == 3

    def test_ui_component(self):
        """Only the Plug PM gets the LED settings component, not the PM Mini models"""
        assert ShellyPlugPMGen3.ui_component is PlugPMUI
        assert ShellyPlusPMMini.ui_component is None
        assert ShellyPMMiniGen3.ui_component is None
