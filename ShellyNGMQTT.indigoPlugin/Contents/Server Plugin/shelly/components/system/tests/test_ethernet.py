from shelly.components.system.ethernet import Ethernet


class TestStatesFromStatus:
    def test_ip(self):
        """A status with an ip sets the IP address state, which Eth.GetStatus keys as ip"""
        assert Ethernet.states_from_status({"ip": "10.33.55.170"}) == [
            {"key": "ip-address", "value": "10.33.55.170"}
        ]

    def test_null_ip(self):
        """A null ip updates nothing so the Wi-Fi IP address isn't blanked"""
        assert Ethernet.states_from_status({"ip": None}) == []

    def test_no_ip(self):
        """A status without an ip updates nothing"""
        assert Ethernet.states_from_status({}) == []

    def test_empty_status(self):
        """A missing status updates nothing"""
        assert Ethernet.states_from_status(None) == []
