from shelly.components.functional.em import EM


def keyed(states):
    """Index state updates by key so assertions don't depend on their order"""
    return {state["key"]: state for state in states}


def test_plugin_props_meter_without_on_state():
    """A three-phase meter has no output to switch, but always reports power and energy"""
    assert EM.plugin_props() == {
        "SupportsStatusRequest": True,
        "SupportsOnState": False,
        "SupportsSensorValue": False,
        "SupportsPowerMeter": True,
        "SupportsEnergyMeter": True,
        "SupportsEnergyMeterCurPower": True,
    }


def test_status_maps_total_and_phase_values():
    """The total power feeds curEnergyLevel and each phase gets its own voltage, current and power"""
    states = keyed(
        EM.states_from_status(
            {
                "total_act_power": 1200.5,
                "total_aprt_power": 1300.0,
                "a_voltage": 231.2,
                "b_voltage": 230.8,
                "c_voltage": 232.0,
                "a_current": 1.5,
                "b_current": 1.4,
                "c_current": 1.6,
                "a_act_power": 400.0,
                "b_act_power": 390.5,
                "c_act_power": 410.0,
            }
        )
    )

    assert states["curEnergyLevel"]["value"] == 1200.5
    assert states["curEnergyLevel"]["uiValue"] == "1200.5 W"
    assert states["apparent_power"]["value"] == 1300.0
    assert states["voltage_b"]["value"] == 230.8
    assert states["current_c"]["uiValue"] == "1.6 A"
    assert states["power_a"]["value"] == 400.0
    assert len(states) == 11


def test_status_only_updates_reported_fields():
    """A NotifyStatus only holds the fields that changed, so the others are left untouched"""
    states = keyed(EM.states_from_status({"c_voltage": 232.5}))

    assert set(states) == {"voltage_c"}


def test_status_keeps_zero_values():
    """A phase reading 0 W or 0 V is a real measurement and must not be skipped"""
    states = keyed(EM.states_from_status({"total_act_power": 0.0, "a_voltage": 0.0}))

    assert states["curEnergyLevel"]["value"] == 0.0
    assert states["voltage_a"]["value"] == 0.0


def test_status_ignores_unknown_and_null_fields():
    """Fields the component doesn't show, or that the device reports as null, produce no update"""
    assert EM.states_from_status({"n_current": None, "user_calibrated_phase": []}) == []


def test_emdata_converts_watt_hours_to_kwh():
    """Indigo's accumEnergyTotal is in kWh while the device reports Wh"""
    states = keyed(
        EM.states_from_emdata({"total_act": 123456.7, "total_act_ret": 2500.0})
    )

    assert states["accumEnergyTotal"]["value"] == 123.4567
    assert states["accumEnergyTotal"]["uiValue"] == "123.457 kWh"
    assert states["returned_energy"]["value"] == 2.5


def test_emdata_without_energy_has_no_updates():
    """An EMData status without the totals leaves the energy states as they are"""
    assert EM.states_from_emdata({"id": 0, "a_total_act_energy": 1.0}) == []
