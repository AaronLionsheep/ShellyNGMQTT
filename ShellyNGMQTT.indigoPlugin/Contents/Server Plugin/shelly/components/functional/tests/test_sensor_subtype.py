import pytest
from shelly.components.component import Component
from shelly.components.functional.humidity import Humidity
from shelly.components.functional.temperature import Temperature


@pytest.mark.parametrize(
    ("component_class", "subtype"),
    [(Temperature, "Temperature"), (Humidity, "Humidity")],
)
def test_sensor_subtype(indigo, component_class, subtype):
    """Temperature and humidity devices get Indigo's matching sensor subtype, so Indigo shows them as those sensors"""
    assert component_class.sensor_subtype == getattr(
        indigo.kSensorDeviceSubType, subtype
    )


def test_no_subtype_by_default():
    """Components leave the subtype alone unless they name one"""
    assert Component.sensor_subtype is None
