# :handshake: Contributing

Thanks for your interest in improving ShellyNGMQTT! Bug reports, new device support, fixes, tests, and documentation are all welcome.

## Ways to Contribute

- **Report a bug:** follow [Reporting Bugs](reporting-bugs.md) so the issue has everything needed to reproduce it.
- **Request or add a device:** open an issue with the device details listed in [Requesting a New Device](reporting-bugs.md#requesting-a-new-device), or follow [Adding a New Device](#adding-a-new-device) below.
- **Fix something:** issues are a good starting point. Comment on the issue before starting larger changes so work isn't duplicated.
- **Improve the docs:** corrections and clarifications to the README and `docs/` are always appreciated.

## Development Environment

The project uses a conda environment defined in [environment.yml](../environment.yml). It installs Python 3.13, ruff, pytest, the plugin's runtime dependencies from `requirements.txt`, and [pytest-indigo](https://github.com/AaronLionsheep/pytest-indigo), which provides the Indigo test fixtures.

```sh
git clone https://github.com/AaronLionsheep/ShellyNGMQTT.git
cd ShellyNGMQTT
conda env create -f environment.yml
```

Run tools inside the environment with `conda run`:

```sh
conda run -n shellyngmqtt-dev pytest
conda run -n shellyngmqtt-dev ruff check
conda run -n shellyngmqtt-dev ruff format
```

The two dependency files have separate jobs:

- `ShellyNGMQTT.indigoPlugin/Contents/Server Plugin/requirements.in` lists the runtime packages the plugin imports directly, with only the version limits it needs (such as the Intel Mac limits). Indigo installs these on users' machines, so only add packages the plugin needs when it runs.
- [environment.yml](../environment.yml) defines the development environment. Dev-only tools like ruff, pytest, pytest-indigo, and uv go here, never in `requirements.in`.

`requirements.txt` next to it is a lockfile generated from `requirements.in`, pinning every package (including indirect ones) for both Apple Silicon and Intel Macs. Indigo installs from it. Don't edit it by hand; after changing `requirements.in`, regenerate it from the repo root with [scripts/compile-requirements.sh](../scripts/compile-requirements.sh). Extra arguments are passed to `uv pip compile`, for example `--upgrade-package habluetooth`:

```sh
conda run -n shellyngmqtt-dev scripts/compile-requirements.sh
```

Keep the generated header: Renovate reads the `uv pip compile` command from it to regenerate the lockfile, so the script must keep calling uv directly. Renovate opens a PR for each new release of a package in `requirements.in` that only updates the lockfile, and a regular lockfile maintenance PR that updates the indirect packages.

If `requirements.txt` or `environment.yml` changes, update the environment with `conda env update -f environment.yml --prune`.

### Testing in Indigo

Unit tests can't cover everything, so changes that touch device behavior should also be tried against real hardware in Indigo:

1. Copy `ShellyNGMQTT.indigoPlugin` into Indigo's plugin folder (`/Library/Application Support/Perceptive Automation/Indigo <version>/Plugins`), or double-click the bundle to install it.
2. Reload the plugin from the Indigo Plugins menu after each change.
3. Turn on debug logging in the plugin preferences to see MQTT traffic and state updates.

Indigo installs the packages from `requirements.txt` into `Contents/Packages` on first launch. That folder is git-ignored and should never be committed.

## Project Layout

All plugin code lives in `ShellyNGMQTT.indigoPlugin/Contents/Server Plugin/`:

| Path | Purpose |
| --- | --- |
| `plugin.py` | Plugin entry point: MQTT Connector integration, message routing, device lifecycle, and UI callbacks. Looks up model classes through a `DeviceRegistry` built from `DEVICE_CLASSES` |
| `shelly/devices/base.py` | `Shelly` base class with logic shared by all models |
| `shelly/devices/mqtt/base.py` | `ShellyMQTT` base class for Wi-Fi/Ethernet devices that talk to the broker directly |
| `shelly/devices/blu/base.py` | `ShellyBLU` base class for BLU devices, plus the relayed BLE packet and parsed BLE data classes |
| `shelly/devices/blu/bthome.py` | BTHome payload parsing and definitions backported from newer `bthome-ble` versions. It imports nothing from the devices package, so `blu/base.py` can import it without a cycle |
| `shelly/devices/{mqtt,blu}/shelly_*.py` | Model classes. Wi-Fi/Ethernet models whose components match share a file (for example `shelly_1.py`): a `_<Family>Base` class registers the components, and each model's class (for example `ShellyPlus1` or `ShellyPlus1PM`) only sets its metadata. A PM variant that only adds power metering sets `power_metering = True` rather than getting its own base. BLU models are grouped the same way, but a variant subclasses the BLU class it builds on instead of a `_<Family>Base` (for example `shelly_blu_motion.py` holds `ShellyBLUMotion` and `ShellyBLUMotionZB`, which subclasses it). Models with no matching sibling have one class per file. |
| `shelly/devices/catalog.py` | `DEVICE_CLASSES`, the explicit list of every model class the plugin offers |
| `shelly/devices/registry.py` | `DeviceRegistry`, which looks up a model class by Indigo device type ID or Shelly model ID and rejects duplicates |
| `shelly/components/functional/` | Components that become Indigo devices: switch, input, light, cover, temperature, humidity, illuminance |
| `shelly/components/computed/` | Components with an Indigo device that have no Shelly component of their own, computed from other components (the plug status LED) |
| `shelly/components/system/` | Device-level components: system, Wi-Fi, Ethernet, BLE, MQTT, script, device power, H&T UI, plug UI |
| `shelly/scripts/` | Scripts the plugin installs and manages on the Shelly device (the BLU relay) |
| `Devices.xml`, `Actions.xml`, `Events.xml`, `MenuItems.xml`, `PluginConfig.xml` | Indigo UI definitions |
| `ConfigTemplates/` | Shared config UI fragments included by the XML files |
| `tests/`, `shelly/**/tests/` | Unit tests, next to the code they cover |

`Contents/Resources/` holds the plugin icon, `indigo-blu-relay.js` (the JavaScript that runs on the Shelly device to relay BLU advertisements over MQTT), and `verified_devices.json` (see [Device Verification](#device-verification)).

## Coding Guidelines

- **Formatting and linting:** code must pass `ruff format --check` and `ruff check`. CI runs both on every pull request.
- **Put model-specific logic on the model class.** Per-model behavior belongs in classmethods on that model's class, not in `if model == ...` branches in `plugin.py`. Logic shared by many models goes on the `Shelly` base class in `shelly/devices/base.py`.
- **Keep it minimal.** Write simple checks and preference reads inline. Don't add helper functions, dataclasses, or abstractions for simple logic. The exception is parsing code, which should get a dedicated dataclass (see [Testing](#testing)).
- **Dependencies:** every new dependency must work on both Apple Silicon and Intel Macs, preferably from pre-built wheels. CI fails if a package unexpectedly builds from source.
- **`bthome-ble` stays on 3.23.4.** Version 3.23.5 and newer require `cryptography>=49`, which has no Intel Mac wheels. If you need a feature from a newer release, backport it into `shelly/devices/blu/bthome.py` instead of upgrading.

## Testing

Run the full suite with coverage:

```sh
conda run -n shellyngmqtt-dev pytest
```

Pass a path or `-k` to run part of the suite, for example `conda run -n shellyngmqtt-dev pytest -k blu_motion`.

- **Test pure logic.** Unit tests cover parsing, state calculation, validation, and similar logic that doesn't need a live Indigo server. Use the `plugin` and `indigo` fixtures from pytest-indigo where a test needs them, and never use `MagicMock` or monkeypatching on the `indigo` module or Indigo devices. If logic is hard to test without a mock, move it into a classmethod or function that takes plain data.
- **Parsing code needs thorough tests.** New parsing logic (BTHome data, RPC payloads, and so on) should come with a dedicated dataclass and tests that cover normal values, edge cases, and malformed input.
- **Every test has a docstring** saying what it checks and why, for example `"""Each call returns a separate dict so devices never share props"""`.
- **Coverage:** pytest prints a coverage report with missing lines. New code should be covered. On pull requests, CI combines coverage from every Python version, adds the total to the run summary, and comments on the pull request with the coverage of the changed lines. No minimum is enforced yet.

CI runs the suite on Linux with Python 3.11 and 3.13, so keep tests platform-independent and avoid syntax or library features newer than Python 3.11.

## Adding a New Device

1. **Collect the device's data.** Save the output of `Shelly.GetDeviceInfo`, `Shelly.GetConfig`, and `Shelly.GetStatus` (or sample BTHome advertisements for BLU devices). You'll need them to choose components and write tests.
2. **Create the model class.** For a new generation of an existing family (for example a Shelly 1 Gen4), add a class to the family's file that subclasses its `_<Family>Base`, and override only what differs. For a variant of an existing BLU model (for example a ZB version), add a class to that model's file that subclasses it. Otherwise create a file starting from the closest existing model: `shelly/devices/mqtt/shelly_<model>.py` with a `ShellyMQTT` subclass for Wi-Fi/Ethernet devices, or `shelly/devices/blu/shelly_blu_<model>.py` with a `ShellyBLU` subclass for BLU devices. Every class sets `display_name` and `indigo_type_id`. Wi-Fi/Ethernet classes also set `generation` and `models`, the `model` values from `Shelly.GetDeviceInfo` for every hardware revision of the product (see [Model Variants](#model-variants)). List every component the device has in a `component_specs(cls, props)` classmethod (see [Declaring Components](#declaring-components)), and add any model-specific classmethods.
3. **Add the device to `Devices.xml`.** The `id` is the Indigo device type ID (for example `shelly-plus-1`), and its `<Name>` must match `display_name`. Also add an `<Option>` for it to the **Shelly Model** menu at the top of the file, under its generation's heading. The menu is grouped by generation, so leave the generation out of the option's label (`Shelly 1`, not `Shelly 1 Gen3`); the label is only shown in the menu. Don't add hidden `Supports*` fields: Indigo only applies their defaults when the settings dialog is saved, so set them in the model's `plugin_props()` (or a component's, or the `props` of its `ComponentSpec`) instead.
4. **Register the class** by adding it to `DEVICE_CLASSES` in `shelly/devices/catalog.py`. Tests check that `DEVICE_CLASSES` and the device types in `Devices.xml` match.
5. **Add the model to the verification registry.** Add an entry to `Contents/Resources/verified_devices.json` with the model's `display_name` as `name`, and add the name to the model menu in [.github/ISSUE_TEMPLATE/device-verification.yml](../.github/ISSUE_TEMPLATE/device-verification.yml). Leave `verified_by` empty unless you've tested the model on a real device (see [Device Verification](#device-verification)). Then run `python3 scripts/device_verification.py --docs` to add the model to the Community Verifications table in [Supported Devices](supported-devices.md#community-verifications).
6. **Add tests** in the matching `tests/` folder. At minimum, cover `display_name`, the plugin props, and any parsing or state logic. See `shelly/devices/blu/tests/test_shelly_blu_motion.py` for an example.
7. **Update the docs.** Add the device to the list in the [README](../README.md) and to the right table in [Supported Devices](supported-devices.md), linking the model name to its [Shelly Knowledge Base](https://kb.shelly.cloud) page.
8. **Test on real hardware** if you can, and say in the pull request which models and firmware versions you tested.

Close the device's issue from the pull request (`Closes #123`) so the [Device Roadmap](#device-roadmap) lists it as supported. If the device has no issue, add the pull request number to its line in the roadmap instead.

### Device Roadmap

The Device Roadmap is a pinned issue, labeled `device roadmap`, that lists every device page in [Shelly's API docs](https://shelly-api-docs.shelly.cloud/) (Gen2, Gen3, Gen4, BLU, and BLU ZB) and what's being done about each one. The issue body holds all of its state, so it's maintained by editing the issue, not with pull requests. Keep it open: the workflow fails if there isn't exactly one open issue with the label.

Each device is a line with a link to its docs page and the numbers of the issues or pull requests for it. One issue can go on several lines when it covers several devices, like a family issue for the Gen3 and Gen4 versions of a model. The [Device roadmap](../.github/workflows/device-roadmap.yml) workflow sorts the lines into sections:

| Section | When |
| --- | --- |
| Supported | An issue on the line was closed as completed, or a pull request on it was merged |
| Ignored | The box is checked, or every issue on the line was closed as not planned |
| In progress | An issue on the line is open |
| Untracked | Nothing is on the line yet |

The workflow, using [scripts/device_roadmap.py](../scripts/device_roadmap.py), runs weekly, after the roadmap is edited, and after any issue is closed or reopened. Each run:

1. Adds a line for each device page new to Shelly's docs, named from the page's heading. Pages that leave the docs keep their line, marked as no longer in the docs.
2. For each untracked device, links any `new device` issue whose body links the device's docs page. If there's none, it opens a `new device` issue for the device, at most five per run.
3. Rewrites the roadmap with each device in its section. If the roadmap was edited while it ran, it doesn't save, and the run that edit started updates it instead.

To decide the plugin won't support a device, check its box and add a note after ` — ` saying why, or close its issue as not planned. Either way, no new issue is opened for it again. To track it again, uncheck the box or reopen the issue. When closing an issue as a duplicate, put the issue it duplicates on the device's line.

Run the workflow manually with **Dry run** checked to see what it would change without opening issues or editing the roadmap.

### Model Variants

Each Shelly product gets its own Indigo device type, named the way Shelly names it on the packaging and in its store. Users look for that name in Indigo's device type menu, and a type that covers exactly one product never needs renaming or detecting which variant is installed.

- **`display_name`** is Shelly's product name, including any region or form factor it contains (for example `Shelly Plug US Gen4`, `Shelly 1 Mini Gen3`, `Shelly Outdoor Plug S Gen3`).
- **Always include the generation** for Gen3 and newer products. When Shelly's product name leaves it out (the Gen3 `Shelly Shutter`), add it to the `display_name` and `indigo_type_id` (`Shelly Shutter Gen3`, `shelly-shutter-gen3`), so a later generation of the same product gets its own unambiguous type.
- **`indigo_type_id`** is the display name as a lowercase, hyphenated slug (for example `shelly-plug-us-gen4`). It can't change once released, because existing Indigo devices are stored under it.
- **`models`** lists the model IDs of that one product: its hardware revisions (for example the Plus Plug S's `SNPL-00112EU` and `SNPL-10112EU`) and its certification or market versions (see below), not other products.
- **Different physical products are separate,** even when their components match: a Plug US Gen4 and a Plug IT Gen4 (different sockets) are two classes, as are a Shelly 1 Gen3 and a Shelly 1 Mini Gen3, and a Plug S Gen3 and an Outdoor Plug S Gen3. Each is a short class on the shared `_<Family>Base` that only sets its metadata.
- **Certification or market suffixes are the same product.** A UL or ANZ version is the same hardware certified for another market, named with a suffix (for example `Shelly Plus 1 UL`, `Shelly 1 Gen4 ANZ`). Add its model ID to the base product's `models` and keep the base display name, which still matches what users search for. In [Supported Devices](supported-devices.md), link the version's KB page next to the base model.

A few Gen2 types already cover more than one product: the Plus Plug (US and IT), the Plus 1 and Plus 1 PM (with their Minis), and the Plus I4 (with the I4DC). Splitting them would mean migrating existing Indigo devices, so they stay as they are. Don't add new products to them.

### Declaring Components

A Wi-Fi/Ethernet model lists every component it has, in one list of `ComponentSpec`s returned by its `component_specs(cls, props)` classmethod. `props` are the main device's pluginProps, so a model can choose its components from its profile or settings (see `shelly_2_pm.py`). The plugin decides which Indigo device each component lives on:

- **Own device:** a component class with a `device_type_id` (switch, input, light, cover, and so on) gets a grouped child device, found by the spec's `name` or created with it. `name` becomes the device's model, so it can't change once released. `props` are added to the child device's props, on top of the component's `plugin_props()`, and numbered components set `comp_id`.
- **Main device:** any other component (System, WiFi, BLE, and so on) lives on the Shelly's own device.
- **Companion:** a spec in another spec's `companions` lives on that component's device, and its `plugin_props()` are added to that device's props. Its states and settings are on that device too: Request Status and the device's Write Configuration button cover every component on it. Other actions go only to the component the device was created for, which passes on any its companions handle.

Each device's state list is built from the components on it: every component's `get_device_state_list()` returns only the states it adds, so a component's states follow it to whichever device it lives on. The Shelly's own device also gets the model's `get_device_state_list()` (the online state).

```python
ComponentSpec(Switch, name=f"Switch {n + 1}", comp_id=n, props=POWER_METERING_PROPS)
```

A component that measures power and energy uses `POWER_METERING_PROPS` from `shelly/devices/mqtt/base.py` as its `props`.

Each family lists its system components (System, WiFi, BLE, and so on) itself, even though most families share them. That way a model's whole component list can be read in its own file and checked against the components on the device's page in Shelly's API docs. Use a class attribute like `power_metering` only to vary components between the models in one family file.

Tests in `shelly/devices/mqtt/tests/test_component_specs.py` check every model's components, so add the new model's expected list there.

### Components Only Some Models Have

When a new model adds a system component that the rest of its family doesn't have (for example, a Gen5 model with a new component), the registry and catalog don't change. Choose where to add the component based on which models have it:

- **One model:** override `component_specs` in that model's class and add the component's spec to `super().component_specs(props)` (see `ShellyPlugUSGen4`). The plugin calls `get_config()` and `get_status()` on every component at startup.
- **A whole generation, across families:** add a mixin, such as `_Gen5`, whose `component_specs` adds the component's spec to `super().component_specs(props)`. List it before the family base (`class Shelly1Gen5(_Gen5, _Shelly1Base)`) so the family's components are registered first. Add a catalog test that every class of that generation subclasses the mixin.
- **Some models in several families:** add a class attribute on the family base, like `power_metering`, that defaults to `None` or `False` and adds the component when a model class sets it.
- **Depends on the device's mode, firmware, or settings:** the class can't decide this, so the component must handle being absent. Treat the device's "method not found" error as "not present" instead of logging an RPC error, or check which components the device reports before adding it.

In every case, put the component's settings in a `ConfigTemplates/` file, include it only in the `Devices.xml` device types that have the component, and write it with a single handler in `plugin.py`. If the component adds Indigo states, return them from the component's `get_device_state_list()`; they appear on the device it lives on.

### Device Verification

`Contents/Resources/verified_devices.json` lists every model with the people who confirmed it works on a real device. Models with an empty `verified_by` list show a warning in the device creation dialog and log a warning when the device starts. Tests check that the registry and the issue form's model menu match `DEVICE_CLASSES`.

The [Community Verifications](supported-devices.md#community-verifications) table in Supported Devices is generated from the registry. Each model links its verifiers' GitHub profiles, with their Indigo forum profile in parentheses, and anonymous verifications are only counted. Don't edit the table by hand: after changing `verified_devices.json`, run `python3 scripts/device_verification.py --docs`. A test fails if the table is out of date.

A verification is a community note of support that a model worked for someone, not a warranty. Verifiers aren't responsible or liable for how the device or the plugin works for anyone else.

Each `verified_by` entry has these fields:

| Field | Value |
| --- | --- |
| `github_username` | GitHub username of the issue author, or `null` when the issue was filed for a forum user |
| `indigo_username` | Indigo forum username, or `null` |
| `anonymous` | `true` if the verifier asked not to be credited by name |
| `firmware` | Shelly firmware version tested |
| `plugin_version` | Plugin version tested |
| `issue` | The device verification issue number |

Users report verifications with the [device verification](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/new?template=device-verification.yml) issue form. In Indigo, **Plugins → ShellyNGMQTT → Report Device Verification...** logs a link to the form with the firmware and plugin version filled in and the model in the title (GitHub can't fill in dropdowns from a link, so the reporter picks the model). The firmware version is optional. The [Device verification](../.github/workflows/device-verification.yml) workflow handles the rest, using [scripts/device_verification.py](../scripts/device_verification.py):

1. When an issue with the `device verification` label is opened or edited, the workflow checks the report and comments on the issue with what will be added, or the problems to fix first.
2. For a valid report, it opens (or updates) a `chore(device): verify <model>` pull request that adds the entry, regenerates the Community Verifications table, and closes the issue. If an edit makes the report invalid, the pull request is closed until it's fixed.
3. The pull request requests a review from the repository owner and is assigned to them. Checks on pull requests opened by GitHub Actions wait for approval, so approve the workflows on the pull request to run them, then merge it to approve the verification. To reject a report, close the issue, which also closes the pull request.

Leaving the **Credit** box unchecked sets `anonymous` to `true`. The usernames are still recorded, so a later verification by the same person replaces it, but anything that credits verifiers by name should leave anonymous entries out. It still counts toward the model being verified.

To credit an Indigo forum user who doesn't have a GitHub account, open the issue yourself with their forum username and check **Submitting for someone else**.

## Pull Requests

1. Branch from `master`. Name the branch after the issue it addresses, for example `issue-77`.
2. Keep each pull request focused on one change. Unrelated fixes should go in their own pull requests.
3. Write commit messages as one short line in the imperative mood. [Conventional Commits](https://www.conventionalcommits.org) style is encouraged but not required, for example `feat: add Shelly Pro 3EM support` or `Add Shelly Pro 3EM support`.
4. Before pushing, run `ruff format`, `ruff check`, and `pytest`.
5. Open the pull request against `master` and link the issue (`Closes #77`). Describe what changed and how you tested it, including hardware and firmware versions where relevant.
6. **Give the pull request a [Conventional Commits](https://www.conventionalcommits.org) title**, for example `feat: add Shelly Pro 3EM support` or `fix: handle missing BLU battery level`. This is required: the title becomes the commit message on `master`, and release-please uses it to write the changelog and choose the next version (see [Releasing](#releasing)).

Common title types:

| Type | Use for | Version bump |
| --- | --- | --- |
| `feat` | New features and device support | Minor |
| `fix` | Bug fixes | Patch |
| `docs` | Documentation only | None |
| `build` | Dependencies and packaging | None |
| `chore` | Maintenance that doesn't fit elsewhere | None |
| `ci` | GitHub workflows | None |
| `test` | Tests only | None |
| `refactor` | Code changes that don't change behavior | None |

An optional scope in parentheses after the type narrows down what changed, for example `feat(device): add Shelly 1 PM Gen 3` when adding a new device.

Add `!` after the type (for example `feat!: drop support for Indigo 2023.1`) for a breaking change, which bumps the major version.

Pull requests are squash merged, so each one becomes a single changelog entry from its title. When a pull request makes several changes that should each get their own entry, such as adding several device models from one issue, add a commit override to the end of the pull request description. Wrap it in an HTML comment so it doesn't show on the rendered page:

```markdown
<!--
BEGIN_COMMIT_OVERRIDE
feat(device): add Shelly 1 Mini Gen3
feat(device): add Shelly 1 PM Gen3
END_COMMIT_OVERRIDE
-->
```

Release-please reads the override from the merged pull request's description and uses each line as a changelog entry instead of the title. The title still has to follow Conventional Commits for the Lint PR check. The override can be edited after merging, until the release pull request is merged.

Every pull request runs:

- **Lint PR:** checks that the title follows Conventional Commits
- **Code Quality:** `ruff check` and `ruff format --check`
- **Test:** unit tests on Linux with Python 3.11 and 3.13
- **Lockfile Up to Date:** regenerates `requirements.txt` and fails if it doesn't match `requirements.in`

Pull requests that change `requirements.in` or `requirements.txt` also run **Install Dependencies**, which installs `requirements.txt` on Apple Silicon and Intel macOS with Python 3.11 and 3.13, fails if a package unexpectedly builds from source, and checks that the plugin's dependencies import. It also runs weekly to catch breakage that doesn't come from a lockfile change.

Dependency updates are opened automatically by Renovate (see [renovate.json](../renovate.json)).

## Releasing

Releases are automated with [release-please](https://github.com/googleapis/release-please). Don't bump versions or edit the changelog by hand.

1. Every merge to `master` updates an open release pull request. It collects the Conventional Commits titles merged since the last release, writes the changelog, and bumps the version in [.release-please-manifest.json](../.release-please-manifest.json) and `PluginVersion` in `ShellyNGMQTT.indigoPlugin/Contents/Info.plist`.
2. When it's time to release, a maintainer merges the release pull request. Release-please then tags the release and creates the GitHub release, and the workflow zips `ShellyNGMQTT.indigoPlugin` and attaches it.
3. <!-- TODO: Indigo Plugin Store / forum announcement steps -->

If a release needs features from a newer Indigo, update `ServerApiVersion` in `Info.plist` in a regular pull request before merging the release pull request.

Configuration lives in [release-please-config.json](../release-please-config.json) and [.github/workflows/release-please.yml](../.github/workflows/release-please.yml).
