from ..component import Component


class ComputedComponent(Component):
    """
    A component with an Indigo device that the plugin computes from other components.

    It has no component of its own on the Shelly, so it has no component_type that a
    message could be routed to, and it can never be mistaken for a Shelly component
    that is added in the future. Whatever it needs from the device comes from the
    component it computes from, which hands it the data.
    """

    component_type = None

    def handle_notify_event(self, event):
        """The device never sends events for a computed component."""

    def handle_notify_status(self, status):
        """The device never sends a status for a computed component."""

    def process_status(self, status, error=None):
        """The device never sends a status for a computed component."""
