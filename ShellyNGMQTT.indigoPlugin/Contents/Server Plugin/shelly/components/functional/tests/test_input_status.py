from shelly.components.functional.input import Input


class TestStatesFromStatus:
    def test_full_status(self):
        """A full status updates the on/off state"""
        assert Input.states_from_status({"id": 0, "state": True}) == [
            {"key": "onOffState", "value": True}
        ]

    def test_false_state(self):
        """An off input is a real state, not a missing one"""
        assert Input.states_from_status({"state": False}) == [
            {"key": "onOffState", "value": False}
        ]

    def test_partial_status(self):
        """A status without a state, like an analog or count input, leaves the input alone"""
        assert Input.states_from_status({"id": 0, "percent": 40}) == []

    def test_null_state(self):
        """A null state, which button mode reports, leaves the input alone"""
        assert Input.states_from_status({"id": 0, "state": None}) == []
