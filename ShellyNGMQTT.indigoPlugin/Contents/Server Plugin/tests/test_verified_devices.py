import re
from pathlib import Path

import pytest
from shelly.devices.base import verified_devices
from shelly.devices.catalog import DEVICE_CLASSES

ISSUE_FORM = (
    Path(__file__).resolve().parents[4]
    / ".github"
    / "ISSUE_TEMPLATE"
    / "device-verification.yml"
)


def test_every_model_in_registry():
    """New models must be added to verified_devices.json, even if nobody has verified them yet"""
    assert set(verified_devices) == {cls.indigo_type_id for cls in DEVICE_CLASSES}


@pytest.mark.parametrize("cls", DEVICE_CLASSES, ids=lambda cls: cls.__name__)
def test_registry_names_match_display_names(cls):
    """The verification workflow finds models by display name, so the names must match"""
    assert verified_devices[cls.indigo_type_id]["name"] == cls.display_name


@pytest.mark.parametrize("type_id", verified_devices)
def test_registry_entries_have_all_fields(type_id):
    """Every verification records the same fields, so the registry stays consistent"""
    model = verified_devices[type_id]
    assert set(model) == {"name", "verified_by"}
    for entry in model["verified_by"]:
        assert set(entry) == {
            "github_username",
            "indigo_username",
            "anonymous",
            "firmware",
            "plugin_version",
            "issue",
        }


def test_issue_form_lists_every_model():
    """The device verification form's model menu offers exactly the plugin's models"""
    form = ISSUE_FORM.read_text()
    # The options of the "model" dropdown, up to its validations
    block = re.search(
        r"id: model\n.*?options:\n(.*?)\n\s+validations:", form, re.DOTALL
    )
    options = re.findall(r"^\s+- (.+)$", block.group(1), re.MULTILINE)

    assert len(options) == len(set(options))
    assert set(options) == {model["name"] for model in verified_devices.values()}
