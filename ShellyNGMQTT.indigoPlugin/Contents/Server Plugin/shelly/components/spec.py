from collections.abc import Sequence
from dataclasses import KW_ONLY, dataclass

from .component import Component


@dataclass(frozen=True)
class ComponentSpec:
    """
    One component a model has, as its component_specs() declares it.

    A component with a device_type_id gets its own grouped Indigo device, found by
    name. Any other component lives on the Shelly's own device, and a companion lives
    on the device of the component it's nested in.
    """

    component_class: type[Component]
    _: KW_ONLY
    name: str | None = None
    """The child device's model name; required when the component gets its own device"""
    comp_id: int = 0
    props: dict | None = None
    """Props for the child device, on top of the component's plugin_props()"""
    companions: Sequence["ComponentSpec"] = ()
    """Components that live on this component's device"""
