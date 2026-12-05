from shelly.devices.mqtt.shelly_pm_mini import ShellyPlusPMMini, ShellyPMMiniGen3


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
