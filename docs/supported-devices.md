# :electric_plug: Supported Devices

ShellyNGMQTT supports Shelly Gen2+ Wi-Fi devices over MQTT, and Shelly BLU Bluetooth devices relayed through them. Gen1 devices are supported by the [ShellyMQTT](https://www.indigodomo.com/pluginstore/236/) plugin instead.

Don't see your device? Open a [new device request](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/new?template=new-device.yml). To see which models people have confirmed work on real devices, see [Community Verifications](#community-verifications).

In the tables on this page, :white_check_mark: means the device has the feature and the plugin supports it, and :heavy_minus_sign: means the device itself doesn't have it. **Added in** is the first plugin version that supports the model.

## How Devices Appear in Indigo

When you create a Wi-Fi Shelly device, the plugin creates one Indigo device for each part of it, called a component. For example, a Shelly Plus 1 becomes two Indigo devices: a **Switch** for the relay and an **Input** for the switch terminal. The devices are grouped together in Indigo, and editing any one of them opens the settings for the whole Shelly.

Each BLU device is a single Indigo device.

## MQTT Devices

In the tables below:

- **Power metering:** the device reports power, energy, voltage, and current to Indigo.
- **BLU gateway:** the device can relay Shelly BLU devices to Indigo. See [BLU Gateways](#blu-gateways).
- **Plug LEDs and button:** the Plus Plug S, Plus Plug UK, Plug S Gen3, Plug M Gen3, Outdoor Plug S Gen3, Plug US Gen4, and other plugs with LED settings have a **LEDs and Button** section in their device settings (**LEDs** on the Plug PM Gen3, which has no button settings). It sets the LED mode (power consumption, switch state, or off), the LED colors and brightness, night mode, and whether the button switches the relay or is detached from it.

- **Plug LED color control:** on every plug above except the Plug PM Gen3, check **LED Color Control** in the **LEDs and Button** section to add a grouped **Status LED** device. It's a dimmer with color, so Indigo's Set Color Levels, brightness, and on and off actions and control page color controls work on it.
  - Setting a color or brightness puts the LED in switch mode and uses that color and brightness for both the relay on and off colors (the plug has one color for each, and this sets both). Turning it off sets the LED mode to off, and turning it on sets switch mode with the last colors. A brightness of 0 counts as off. Setting a color while the LED is off uses full brightness.
  - The Status LED device always shows the plug's current settings: it reads them when the plug starts, after every action on it, and when the plug reports a configuration change. Changes made in the Shelly web UI or app show up in Indigo, though a change the plug doesn't report appears after the next action or a status request. The Status LED device is on only in switch mode, and is off in power consumption mode and when the LEDs are off. Its **LED Mode** state shows the actual mode (`switch`, `power`, or `off`) for use in triggers. The color shown is the relay on color.
  - Unchecking the box deletes the Status LED device, but only if nothing depends on it. If triggers, schedules, action groups, control pages, or other devices use it, Save is refused with an alert listing them, and the box stays checked. The same list, with the kind and ID of each, is written to the Event Log so you can find them after closing the alert. Otherwise the first Save shows an alert that the Status LED device will be deleted and asks you to Save again; the second Save deletes it. Changing the checkbox in between starts the confirmation over.

### Gen2

| Model | Added in | Indigo devices created | Power metering | BLU gateway |
| --- | :---: | --- | :---: | :---: |
| [Shelly Plus 0-10V Dimmer](https://kb.shelly.cloud/knowledge-base/shelly-plus-0-10v-dimmer) | 1.5.0 | 1 Light, 2 Inputs | :heavy_minus_sign: | :white_check_mark: |
| [Shelly Plus 1](https://kb.shelly.cloud/knowledge-base/shelly-plus-1) ([Mini](https://kb.shelly.cloud/knowledge-base/shelly-plus-1-mini)) | 0.1.0 | 1 Switch, 1 Input | :heavy_minus_sign: | :white_check_mark: |
| [Shelly Plus 1 PM](https://kb.shelly.cloud/knowledge-base/shelly-plus-1pm) ([Mini](https://kb.shelly.cloud/knowledge-base/shelly-plus-1pm-mini)) | 0.3.0 | 1 Switch, 1 Input | :white_check_mark: | :white_check_mark: |
| [Shelly Plus 2 PM](https://kb.shelly.cloud/knowledge-base/shelly-plus-2pm) | 0.1.0 | 2 Switches and 2 Inputs, or 1 Cover and 2 Inputs | :white_check_mark: | :white_check_mark: |
| [Shelly Plus WallDimmer](https://kb.shelly.cloud/knowledge-base/shelly-plus-wall-dimmer) | 1.2.0 | 1 Light | :white_check_mark: | :white_check_mark: |
| [Shelly Plus I4](https://kb.shelly.cloud/knowledge-base/shelly-plus-i4) ([I4DC](https://kb.shelly.cloud/knowledge-base/shelly-plus-i4dc)) | 0.1.0 | 4 Inputs | :heavy_minus_sign: | :white_check_mark: |
| [Shelly Plus PM Mini](https://kb.shelly.cloud/knowledge-base/shelly-plus-pm-mini) | 1.5.0 | 1 Power Meter | :white_check_mark: | :white_check_mark: |
| [Shelly Plus H&T](https://kb.shelly.cloud/knowledge-base/shelly-plus-h-t) | 0.4.0 | 1 Temperature, 1 Humidity | :heavy_minus_sign: | :heavy_minus_sign: |
| Shelly Plus Plug ([US](https://kb.shelly.cloud/knowledge-base/shelly-plus-plug-us)/[IT](https://kb.shelly.cloud/knowledge-base/shelly-plus-plug-it)) | 0.4.0 | 1 Switch | :white_check_mark: | :white_check_mark: |
| [Shelly Plus Plug S](https://kb.shelly.cloud/knowledge-base/shelly-plus-plug-s) | 1.1.0 | 1 Switch | :white_check_mark: | :white_check_mark: |
| [Shelly Plus Plug UK](https://kb.shelly.cloud/knowledge-base/shelly-plus-plug-uk) | 1.1.0 | 1 Switch | :white_check_mark: | :white_check_mark: |
| [Shelly Pro 1](https://kb.shelly.cloud/knowledge-base/shelly-pro-1) | 0.3.0 | 1 Switch, 2 Inputs | :heavy_minus_sign: | :white_check_mark: |
| [Shelly Pro 1 PM](https://kb.shelly.cloud/knowledge-base/shelly-pro-1pm) | 0.3.0 | 1 Switch, 2 Inputs | :white_check_mark: | :white_check_mark: |
| [Shelly Pro 2](https://kb.shelly.cloud/knowledge-base/shelly-pro-2) | 0.3.0 | 2 Switches, 2 Inputs | :heavy_minus_sign: | :white_check_mark: |
| [Shelly Pro 2 PM](https://kb.shelly.cloud/knowledge-base/shelly-pro-2pm) | 0.3.0 | 2 Switches and 2 Inputs, or 1 Cover and 2 Inputs | :white_check_mark: | :white_check_mark: |
| [Shelly Pro 3](https://kb.shelly.cloud/knowledge-base/shelly-pro-3-v1) | 1.5.0 | 3 Switches, 3 Inputs | :heavy_minus_sign: | :white_check_mark: |
| [Shelly Pro 4 PM](https://kb.shelly.cloud/knowledge-base/shelly-pro-4pm) | 1.1.0 | 4 Switches, 4 Inputs | :white_check_mark: | :white_check_mark: |
| [Shelly Pro Dimmer 1 PM](https://kb.shelly.cloud/knowledge-base/shelly-pro-dimmer-1pm) | 1.5.0 | 1 Light, 2 Inputs | :white_check_mark: | :white_check_mark: |
| [Shelly Pro Dimmer 2 PM](https://kb.shelly.cloud/knowledge-base/shelly-pro-dimmer-2pm) | 1.5.0 | 2 Lights, 4 Inputs | :white_check_mark: | :white_check_mark: |
| [Shelly Pro Dimmer 0/1-10V PM](https://kb.shelly.cloud/knowledge-base/shelly-pro-dimmer-0-1-10v-pm) | 1.5.0 | 1 Light, 2 Inputs | :white_check_mark: | :white_check_mark: |
| [Shelly Pro Dual Cover PM](https://kb.shelly.cloud/knowledge-base/shelly-pro-dual-cover-pm) | 1.5.0 | 2 Covers, 4 Inputs | :white_check_mark: | :white_check_mark: |

- **Shelly Plus 2 PM / Shelly Pro 2 PM:** choose the **Switch** or **Cover (Roller/Shutter)** profile in the device settings, matching the profile set on the Shelly. Use Cover for roller shutters, blinds, and garage doors. The Cover profile requires plugin version 1.4.0 or later.
- **Shelly Plus H&T:** battery powered. It sleeps between readings, so it only reports when it wakes up, and it can't act as a BLU gateway.

### Gen3

| Model | Added in | Indigo devices created | Power metering | BLU gateway |
| --- | :---: | --- | :---: | :---: |
| [Shelly 1 Gen3](https://kb.shelly.cloud/knowledge-base/shelly-1-gen3) | 1.6.0 | 1 Switch, 1 Input | :heavy_minus_sign: | :white_check_mark: |
| [Shelly 1 Mini Gen3](https://kb.shelly.cloud/knowledge-base/shelly-1-mini-gen3) | 1.6.0 | 1 Switch, 1 Input | :heavy_minus_sign: | :white_check_mark: |
| [Shelly 1PM Gen3](https://kb.shelly.cloud/knowledge-base/shelly-1pm-gen3) | 1.6.0 | 1 Switch, 1 Input | :white_check_mark: | :white_check_mark: |
| [Shelly 1PM Mini Gen3](https://kb.shelly.cloud/knowledge-base/shelly-1pm-mini-gen3) | 1.6.0 | 1 Switch, 1 Input | :white_check_mark: | :white_check_mark: |
| [Shelly 2PM Gen3](https://kb.shelly.cloud/knowledge-base/shelly-2pm-gen3) | 1.6.0 | 2 Switches and 2 Inputs, or 1 Cover and 2 Inputs | :white_check_mark: | :white_check_mark: |
| [Shelly Dimmer Gen3](https://kb.shelly.cloud/knowledge-base/shelly-dimmer-gen3) | 1.6.0 | 1 Light, 2 Inputs | :white_check_mark: | :white_check_mark: |
| [Shelly Dimmer 0/1-10V PM Gen3](https://kb.shelly.cloud/knowledge-base/shelly-dimmer-0-1-10v-pm-gen3) | 1.6.0 | 1 Light, 2 Inputs | :white_check_mark: | :white_check_mark: |
| [Shelly I4 Gen3](https://kb.shelly.cloud/knowledge-base/shelly-i4-gen3) | 1.6.0 | 4 Inputs | :heavy_minus_sign: | :white_check_mark: |
| [Shelly H&T Gen3](https://kb.shelly.cloud/knowledge-base/shelly-h-t-gen3) | 1.6.0 | 1 Temperature, 1 Humidity | :heavy_minus_sign: | :heavy_minus_sign: |
| [Shelly PM Mini Gen3](https://kb.shelly.cloud/knowledge-base/shelly-pm-mini-gen3) | 1.6.0 | 1 Power Meter | :white_check_mark: | :white_check_mark: |
| [Shelly 1L Gen3](https://kb.shelly.cloud/knowledge-base/shelly-1l-gen3) | 1.6.0 | 1 Switch, 2 Inputs | :heavy_minus_sign: | :white_check_mark: |
| [Shelly 2L Gen3](https://kb.shelly.cloud/knowledge-base/shelly-2l-gen3) | 1.6.0 | 2 Switches, 2 Inputs | :heavy_minus_sign: | :white_check_mark: |
| [Shelly Plug PM Gen3](https://kb.shelly.cloud/knowledge-base/shelly-plug-pm-gen3) | 1.7.0 | 1 Power Meter | :white_check_mark: | :white_check_mark: |
| [Shelly Shutter Gen3](https://kb.shelly.cloud/knowledge-base/shelly-shutter) | 1.6.0 | 1 Cover, 2 Inputs | :white_check_mark: | :white_check_mark: |
| [Shelly Plug S Gen3](https://kb.shelly.cloud/knowledge-base/shelly-plug-s-mtr-gen3) | 1.7.0 | 1 Switch | :white_check_mark: | :white_check_mark: |
| [Shelly Plug M Gen3](https://kb.shelly.cloud/knowledge-base/shelly-plug-m-gen3) | 1.7.0 | 1 Switch | :white_check_mark: | :white_check_mark: |
| [Shelly Outdoor Plug S Gen3](https://kb.shelly.cloud/knowledge-base/outdoor-plug-s-gen3) | 1.7.0 | 1 Switch | :white_check_mark: | :white_check_mark: |
| [Shelly Plug CN Gen3](https://kb.shelly.cloud/knowledge-base/shelly-plug-cn-gen3) | 1.7.0 | 1 Switch | :white_check_mark: | :white_check_mark: |

- **Shelly 2PM Gen3:** choose the **Switch** or **Cover (Roller/Shutter)** profile in the device settings, matching the profile set on the Shelly.
- **Shelly Dimmer Gen3 / Gen4 / Gen4 US:** these only measure power when wired with a neutral.
- **Shelly H&T Gen3:** battery powered. It sleeps between readings, so it only reports when it wakes up, and it can't act as a BLU gateway.

### Gen4

| Model | Added in | Indigo devices created | Power metering | BLU gateway |
| --- | :---: | --- | :---: | :---: |
| [Shelly 1 Gen4](https://kb.shelly.cloud/knowledge-base/shelly-1-gen4) | 1.6.0 | 1 Switch, 1 Input | :heavy_minus_sign: | :white_check_mark: |
| [Shelly 1 Mini Gen4](https://kb.shelly.cloud/knowledge-base/shelly-1-mini-gen4) | 1.6.0 | 1 Switch, 1 Input | :heavy_minus_sign: | :white_check_mark: |
| [Shelly 1PM Gen4](https://kb.shelly.cloud/knowledge-base/shelly-1pm-gen4) | 1.6.0 | 1 Switch, 1 Input | :white_check_mark: | :white_check_mark: |
| [Shelly 1PM Mini Gen4](https://kb.shelly.cloud/knowledge-base/shelly-1pm-mini-gen4) | 1.6.0 | 1 Switch, 1 Input | :white_check_mark: | :white_check_mark: |
| [Shelly 2PM Gen4](https://kb.shelly.cloud/knowledge-base/shelly-2pm-gen4) | 1.6.0 | 2 Switches and 2 Inputs, or 1 Cover and 2 Inputs | :white_check_mark: | :white_check_mark: |
| [Shelly Dimmer Gen4](https://kb.shelly.cloud/knowledge-base/shelly-dimmer-gen4) | 1.6.0 | 1 Light, 2 Inputs | :white_check_mark: | :white_check_mark: |
| [Shelly Dimmer Gen4 US](https://kb.shelly.cloud/knowledge-base/shelly-dimmer-gen4-us) | 1.6.0 | 1 Light, 2 Inputs | :white_check_mark: | :white_check_mark: |
| [Shelly Dimmer 0/1-10V PM Gen4](https://kb.shelly.cloud/knowledge-base/shelly-dimmer-0-1-10v-pm-gen4) | 1.6.0 | 1 Light, 2 Inputs | :white_check_mark: | :white_check_mark: |
| [Shelly I4 Gen4](https://kb.shelly.cloud/knowledge-base/shelly-i4-gen4) | 1.6.0 | 4 Inputs | :heavy_minus_sign: | :white_check_mark: |
| [Shelly 1L Gen4](https://kb.shelly.cloud/knowledge-base/shelly-1l-gen4) | 1.6.0 | 1 Switch, 2 Inputs | :heavy_minus_sign: | :white_check_mark: |
| [Shelly 2L Gen4](https://kb.shelly.cloud/knowledge-base/shelly-2l-gen4) | 1.6.0 | 2 Switches, 2 Inputs | :heavy_minus_sign: | :white_check_mark: |
| [Shelly Plug US Gen4](https://kb.shelly.cloud/knowledge-base/shelly-plug-us-gen4) | 1.7.0 | 1 Switch, 1 Illuminance | :white_check_mark: | :white_check_mark: |

- **Shelly 2PM Gen4:** choose the **Switch** or **Cover (Roller/Shutter)** profile in the device settings, matching the profile set on the Shelly.
- **Shelly Dimmer Gen3 / Gen4 / Gen4 US:** these only measure power when wired with a neutral.

### Components

Each component type is a standard Indigo device type, so it works with Indigo's built-in actions, control pages, and triggers.

| Component | Indigo device type | Main state | Other states |
| --- | --- | --- | --- |
| Switch | Relay | On/off | Device temperature (°C and °F); with power metering: power, energy, voltage, current, power factor |
| Light | Dimmer | On/off and brightness | Device temperature (°C and °F); with power metering: power, energy, voltage, current, power factor |
| Cover | Dimmer | Position (0-100%, 0 is closed) | Cover state (opening, closing, stopped, ...), device temperature (°C and °F); with power metering: power, energy, voltage |
| Power Meter | Sensor | Power (W) | Energy (kWh), returned energy (kWh), voltage, current, frequency |
| Input | Sensor | On/off (pressed or switch closed) | :heavy_minus_sign: |
| Temperature | Sensor | Temperature | Temperature in °C and °F |
| Humidity | Sensor | Humidity (%) | :heavy_minus_sign: |

Inputs set up as buttons on the Shelly can also fire [button events](events.md#button-events) for button down/up and single, double, triple, and long presses.

## BLU Gateways

Shelly BLU devices broadcast over Bluetooth, so they reach Indigo through a nearby MQTT device acting as a gateway: any device marked :white_check_mark: in the BLU gateway column above. When you turn on the BLU relay for a gateway in Indigo, the plugin installs and manages a small script on it that relays BLU broadcasts over MQTT, so no scripting is needed on your part.

- **Multiple gateways:** turn on the relay on several devices around your home to reach BLU devices out of range of a single gateway. A broadcast heard by more than one gateway is only processed once.
- **Signal strength:** each BLU device's RSSI state shows how well the gateway that relayed its latest broadcast heard it, which helps with placing gateways.

See [BLU Relay](blu-relay.md) for how the relay works, setup, and security considerations.

## BLU Devices

Encrypted BLU devices aren't supported yet, so leave encryption turned off on BLU devices you add to Indigo. Support for encrypted devices is planned. See [Security Considerations](blu-relay.md#security-considerations).

### BLU

| Model | Added in | Main state | Sensor value | Other states | Buttons | Settings |
| --- | :---: | --- | --- | --- | :---: | --- |
| [Shelly BLU Button1](https://kb.shelly.cloud/knowledge-base/shellyblu-button1) | 1.2.0 | :heavy_minus_sign: | :heavy_minus_sign: | :heavy_minus_sign: | 1 | :heavy_minus_sign: |
| [Shelly BLU RC Button 4](https://kb.shelly.cloud/knowledge-base/shelly-blu-rc-button-4-us) | 1.4.0 | :heavy_minus_sign: | :heavy_minus_sign: | :heavy_minus_sign: | 4 | :heavy_minus_sign: |
| [Shelly BLU Wall Switch 4](https://kb.shelly.cloud/knowledge-base/shelly-blu-wall-switch-4) | 1.5.0 | :heavy_minus_sign: | :heavy_minus_sign: | :heavy_minus_sign: | 4 | :heavy_minus_sign: |
| [Shelly BLU Door/Window](https://kb.shelly.cloud/knowledge-base/shellyblu-door-window) | 1.2.0 | Open/closed | :heavy_minus_sign: | Illuminance, rotation (tilt angle) | 1 | :heavy_minus_sign: |
| [Shelly BLU Motion](https://kb.shelly.cloud/knowledge-base/shellyblu-motion) | 1.4.0 | Motion detected | :heavy_minus_sign: | Illuminance | 1 | :heavy_minus_sign: |
| [Shelly BLU H&T](https://kb.shelly.cloud/knowledge-base/shelly-blu-h-t) | 1.4.0 | :heavy_minus_sign: | Temperature | Temperature, humidity | 1 | Temperature unit (°F/°C), temperature offset |

- **Shelly BLU H&T:** the temperature offset is applied in the selected temperature unit.

### BLU+ZB

BLU+ZB devices support both Bluetooth and Zigbee. The plugin uses their Bluetooth broadcasts, relayed through a gateway like any other BLU device.

| Model | Added in | Main state | Sensor value | Other states | Buttons | Settings |
| --- | :---: | --- | --- | --- | :---: | --- |
| [Shelly BLU Distance](https://kb.shelly.cloud/knowledge-base/shelly-blu-distance) | 1.3.0 | :heavy_minus_sign: | Distance (mm), or how full a container is (%) | Distance, vibration | 1 | Distance offset, container level measurement |
| [Shelly BLU Button Tough 1 ZB](https://kb.shelly.cloud/knowledge-base/shelly-blu-button-tough-1-zb) | 1.5.0 | :heavy_minus_sign: | :heavy_minus_sign: | :heavy_minus_sign: | 1 | :heavy_minus_sign: |
| [Shelly BLU Door/Window ZB](https://kb.shelly.cloud/knowledge-base/shelly-blu-door-window-zb) | 1.5.0 | Open/closed | :heavy_minus_sign: | Light level (dark, twilight, bright), rotation (tilt angle) | 1 | :heavy_minus_sign: |
| [Shelly BLU H&T Display ZB](https://kb.shelly.cloud/knowledge-base/shelly-blu-h-t-display-zb) | 1.5.0 | :heavy_minus_sign: | Temperature | Temperature, humidity, light detected, light level (dark/twilight/bright) | 1 | Temperature unit (°F/°C), temperature offset |
| [Shelly BLU H&T ZB](https://kb.shelly.cloud/knowledge-base/shelly-blu-h-t-zb) | 1.5.0 | :heavy_minus_sign: | Temperature | Temperature, humidity | 1 | Temperature unit (°F/°C), temperature offset |
| [Shelly BLU Motion ZB](https://kb.shelly.cloud/knowledge-base/shelly-blu-motion-zb) | 1.5.0 | Motion detected | :heavy_minus_sign: | Light level (dark, twilight, bright) | 1 | :heavy_minus_sign: |
| [Shelly BLU RC Button 4 ZB](https://kb.shelly.cloud/knowledge-base/shelly-blu-rc-button-4-zb) | 1.5.0 | :heavy_minus_sign: | :heavy_minus_sign: | :heavy_minus_sign: | 4 | :heavy_minus_sign: |
| [Shelly BLU Remote Control ZB](https://kb.shelly.cloud/knowledge-base/shelly-blu-remote-control-zb) | 1.5.0 | :heavy_minus_sign: | :heavy_minus_sign: | Channel, wheel steps, magic wand rotation | 2 | :heavy_minus_sign: |
| [Shelly BLU Wall Switch 4 ZB](https://kb.shelly.cloud/knowledge-base/shelly-blu-wall-switch-4-zb) | 1.5.0 | :heavy_minus_sign: | :heavy_minus_sign: | :heavy_minus_sign: | 4 | :heavy_minus_sign: |

- **Shelly BLU Distance:** turn on **Measure Level** and enter the container height and the sensor's height above the bottom of the container. The sensor value then shows how full the container is as a percentage, instead of the distance to the contents.
- **Shelly BLU Door/Window ZB:** the light level is dark, twilight, or bright, using the dark and bright thresholds set on the device. It needs firmware 1.2.19 or newer.
- **Shelly BLU H&T Display ZB:** the temperature offset is applied in the selected temperature unit. The light level is dark, twilight, or bright, using the dark and bright thresholds set on the device. Light detected and light level need firmware 1.2.20 or newer.
- **Shelly BLU H&T ZB:** the temperature offset is applied in the selected temperature unit.
- **Shelly BLU Remote Control ZB:** the left ring button is button 1 and the right ring button is button 2. They only fire Single Push events, since the remote doesn't send holds. The **Channel** state (0-3) shows the channel selected with the arrow buttons. The arrow buttons don't send anything on their own, so the channel updates with the next button press, wheel scroll, or magic wand movement. Scrolling the wheel updates **Wheel Steps** (positive when scrolled up, negative when scrolled down) instead of firing a button event.

  To dim a light with the wheel, create a trigger for when **Wheel Steps** becomes not equal to 0. The remote sends 0 before each scroll, so the trigger fires on every scroll, even when two scrolls have the same number of steps. Have the trigger run this script, replacing the IDs with your remote's and light's device IDs:

  ```python
  remote = indigo.devices[123456789]  # Shelly BLU Remote Control ZB
  light = indigo.devices[987654321]  # Dimmer to control
  steps = remote.states["wheel"]
  indigo.dimmer.setBrightness(light, value=max(0, min(100, light.brightness + steps)))
  ```

  To control a different light on each channel, create a trigger for each channel and add a condition that the remote's **Channel** state equals that channel (0-3). Button triggers can use the same condition.

### Common BLU States

All BLU devices also report:

- **Battery level**
- **Signal strength** (RSSI) as received by the gateway
- **MAC address**
- **Packet ID,** a counter the device increases with each broadcast

Every BLU device has at least one button, which can fire [button events](events.md#button-events).

## Community Verifications

Some models are added from Shelly's API documentation before anyone has tried them on a real device. This table shows which models people in the community have confirmed work with the plugin. It includes verifications made since the last release, so it may be ahead of the plugin version you have installed. A verification is a community note of support, not a warranty.

If a model works for you, report it with **Plugins → ShellyNGMQTT → Report Device Verification...** in Indigo, or with the [device verification](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/new?template=device-verification.yml) form. See [Creating Devices](user-guide.md#creating-devices) for details.

<!-- Generated from verified_devices.json by scripts/device_verification.py --docs. Don't edit by hand. -->

| Model | Status | Verified by |
| --- | --- | --- |
| Shelly 1 Gen3 | :warning: Not yet verified | [Report it](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/new?template=device-verification.yml&title=Verify+Shelly+1+Gen3) |
| Shelly 1 Gen4 | :warning: Not yet verified | [Report it](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/new?template=device-verification.yml&title=Verify+Shelly+1+Gen4) |
| Shelly 1 Mini Gen3 | :warning: Not yet verified | [Report it](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/new?template=device-verification.yml&title=Verify+Shelly+1+Mini+Gen3) |
| Shelly 1 Mini Gen4 | :warning: Not yet verified | [Report it](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/new?template=device-verification.yml&title=Verify+Shelly+1+Mini+Gen4) |
| Shelly 1L Gen3 | :warning: Not yet verified | [Report it](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/new?template=device-verification.yml&title=Verify+Shelly+1L+Gen3) |
| Shelly 1L Gen4 | :warning: Not yet verified | [Report it](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/new?template=device-verification.yml&title=Verify+Shelly+1L+Gen4) |
| Shelly 1PM Gen3 | :warning: Not yet verified | [Report it](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/new?template=device-verification.yml&title=Verify+Shelly+1PM+Gen3) |
| Shelly 1PM Gen4 | :warning: Not yet verified | [Report it](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/new?template=device-verification.yml&title=Verify+Shelly+1PM+Gen4) |
| Shelly 1PM Mini Gen3 | :warning: Not yet verified | [Report it](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/new?template=device-verification.yml&title=Verify+Shelly+1PM+Mini+Gen3) |
| Shelly 1PM Mini Gen4 | :warning: Not yet verified | [Report it](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/new?template=device-verification.yml&title=Verify+Shelly+1PM+Mini+Gen4) |
| Shelly 2L Gen3 | :warning: Not yet verified | [Report it](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/new?template=device-verification.yml&title=Verify+Shelly+2L+Gen3) |
| Shelly 2L Gen4 | :warning: Not yet verified | [Report it](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/new?template=device-verification.yml&title=Verify+Shelly+2L+Gen4) |
| Shelly 2PM Gen3 | :warning: Not yet verified | [Report it](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/new?template=device-verification.yml&title=Verify+Shelly+2PM+Gen3) |
| Shelly 2PM Gen4 | :warning: Not yet verified | [Report it](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/new?template=device-verification.yml&title=Verify+Shelly+2PM+Gen4) |
| Shelly BLU Button Tough 1 ZB | :warning: Not yet verified | [Report it](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/new?template=device-verification.yml&title=Verify+Shelly+BLU+Button+Tough+1+ZB) |
| Shelly BLU Button1 | :white_check_mark: Verified | [cuhouse](https://github.com/cuhouse) |
| Shelly BLU Distance | :white_check_mark: Verified | [cuhouse](https://github.com/cuhouse) |
| Shelly BLU Door/Window | :white_check_mark: Verified | [cuhouse](https://github.com/cuhouse) |
| Shelly BLU Door/Window ZB | :white_check_mark: Verified | [cuhouse](https://github.com/cuhouse) ([CUHouse](https://forums.indigodomo.com/memberlist.php?mode=viewprofile&un=CUHouse)) |
| Shelly BLU H&T | :white_check_mark: Verified | [AaronLionsheep](https://github.com/AaronLionsheep) ([aaronlionsheep](https://forums.indigodomo.com/memberlist.php?mode=viewprofile&un=aaronlionsheep)) |
| Shelly BLU H&T Display ZB | :warning: Not yet verified | [Report it](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/new?template=device-verification.yml&title=Verify+Shelly+BLU+H%26T+Display+ZB) |
| Shelly BLU H&T ZB | :warning: Not yet verified | [Report it](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/new?template=device-verification.yml&title=Verify+Shelly+BLU+H%26T+ZB) |
| Shelly BLU Motion | :white_check_mark: Verified | [cuhouse](https://github.com/cuhouse) ([CUHouse](https://forums.indigodomo.com/memberlist.php?mode=viewprofile&un=CUHouse)) |
| Shelly BLU Motion ZB | :white_check_mark: Verified | [cuhouse](https://github.com/cuhouse) ([CUHouse](https://forums.indigodomo.com/memberlist.php?mode=viewprofile&un=CUHouse)) |
| Shelly BLU RC Button 4 | :white_check_mark: Verified | [AaronLionsheep](https://github.com/AaronLionsheep) ([aaronlionsheep](https://forums.indigodomo.com/memberlist.php?mode=viewprofile&un=aaronlionsheep)) |
| Shelly BLU RC Button 4 ZB | :warning: Not yet verified | [Report it](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/new?template=device-verification.yml&title=Verify+Shelly+BLU+RC+Button+4+ZB) |
| Shelly BLU Remote Control ZB | :white_check_mark: Verified | [AaronLionsheep](https://github.com/AaronLionsheep) ([aaronlionsheep](https://forums.indigodomo.com/memberlist.php?mode=viewprofile&un=aaronlionsheep)) |
| Shelly BLU Wall Switch 4 | :warning: Not yet verified | [Report it](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/new?template=device-verification.yml&title=Verify+Shelly+BLU+Wall+Switch+4) |
| Shelly BLU Wall Switch 4 ZB | :warning: Not yet verified | [Report it](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/new?template=device-verification.yml&title=Verify+Shelly+BLU+Wall+Switch+4+ZB) |
| Shelly Dimmer 0/1-10V PM Gen3 | :warning: Not yet verified | [Report it](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/new?template=device-verification.yml&title=Verify+Shelly+Dimmer+0%2F1-10V+PM+Gen3) |
| Shelly Dimmer 0/1-10V PM Gen4 | :warning: Not yet verified | [Report it](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/new?template=device-verification.yml&title=Verify+Shelly+Dimmer+0%2F1-10V+PM+Gen4) |
| Shelly Dimmer Gen3 | :warning: Not yet verified | [Report it](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/new?template=device-verification.yml&title=Verify+Shelly+Dimmer+Gen3) |
| Shelly Dimmer Gen4 | :warning: Not yet verified | [Report it](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/new?template=device-verification.yml&title=Verify+Shelly+Dimmer+Gen4) |
| Shelly Dimmer Gen4 US | :warning: Not yet verified | [Report it](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/new?template=device-verification.yml&title=Verify+Shelly+Dimmer+Gen4+US) |
| Shelly H&T Gen3 | :warning: Not yet verified | [Report it](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/new?template=device-verification.yml&title=Verify+Shelly+H%26T+Gen3) |
| Shelly I4 Gen3 | :warning: Not yet verified | [Report it](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/new?template=device-verification.yml&title=Verify+Shelly+I4+Gen3) |
| Shelly I4 Gen4 | :warning: Not yet verified | [Report it](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/new?template=device-verification.yml&title=Verify+Shelly+I4+Gen4) |
| Shelly Outdoor Plug S Gen3 | :warning: Not yet verified | [Report it](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/new?template=device-verification.yml&title=Verify+Shelly+Outdoor+Plug+S+Gen3) |
| Shelly PM Mini Gen3 | :warning: Not yet verified | [Report it](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/new?template=device-verification.yml&title=Verify+Shelly+PM+Mini+Gen3) |
| Shelly Plug CN Gen3 | :warning: Not yet verified | [Report it](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/new?template=device-verification.yml&title=Verify+Shelly+Plug+CN+Gen3) |
| Shelly Plug M Gen3 | :warning: Not yet verified | [Report it](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/new?template=device-verification.yml&title=Verify+Shelly+Plug+M+Gen3) |
| Shelly Plug PM Gen3 | :warning: Not yet verified | [Report it](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/new?template=device-verification.yml&title=Verify+Shelly+Plug+PM+Gen3) |
| Shelly Plug S Gen3 | :warning: Not yet verified | [Report it](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/new?template=device-verification.yml&title=Verify+Shelly+Plug+S+Gen3) |
| Shelly Plug US Gen4 | :warning: Not yet verified | [Report it](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/new?template=device-verification.yml&title=Verify+Shelly+Plug+US+Gen4) |
| Shelly Plus 0-10V Dimmer | :warning: Not yet verified | [Report it](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/new?template=device-verification.yml&title=Verify+Shelly+Plus+0-10V+Dimmer) |
| Shelly Plus 1 | :white_check_mark: Verified | [AaronLionsheep](https://github.com/AaronLionsheep) ([aaronlionsheep](https://forums.indigodomo.com/memberlist.php?mode=viewprofile&un=aaronlionsheep)) |
| Shelly Plus 1 PM | :white_check_mark: Verified | [AaronLionsheep](https://github.com/AaronLionsheep) ([aaronlionsheep](https://forums.indigodomo.com/memberlist.php?mode=viewprofile&un=aaronlionsheep)) |
| Shelly Plus 2 PM | :white_check_mark: Verified | [AaronLionsheep](https://github.com/AaronLionsheep) ([aaronlionsheep](https://forums.indigodomo.com/memberlist.php?mode=viewprofile&un=aaronlionsheep)) |
| Shelly Plus H&T | :white_check_mark: Verified | [AaronLionsheep](https://github.com/AaronLionsheep) ([aaronlionsheep](https://forums.indigodomo.com/memberlist.php?mode=viewprofile&un=aaronlionsheep)) |
| Shelly Plus I4 | :warning: Not yet verified | [Report it](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/new?template=device-verification.yml&title=Verify+Shelly+Plus+I4) |
| Shelly Plus PM Mini | :warning: Not yet verified | [Report it](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/new?template=device-verification.yml&title=Verify+Shelly+Plus+PM+Mini) |
| Shelly Plus Plug | :white_check_mark: Verified | [AaronLionsheep](https://github.com/AaronLionsheep) ([aaronlionsheep](https://forums.indigodomo.com/memberlist.php?mode=viewprofile&un=aaronlionsheep)) |
| Shelly Plus Plug S | :warning: Not yet verified | [Report it](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/new?template=device-verification.yml&title=Verify+Shelly+Plus+Plug+S) |
| Shelly Plus Plug UK | :warning: Not yet verified | [Report it](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/new?template=device-verification.yml&title=Verify+Shelly+Plus+Plug+UK) |
| Shelly Plus WallDimmer | :white_check_mark: Verified | [cuhouse](https://github.com/cuhouse) |
| Shelly Pro 1 | :white_check_mark: Verified | [AaronLionsheep](https://github.com/AaronLionsheep) ([aaronlionsheep](https://forums.indigodomo.com/memberlist.php?mode=viewprofile&un=aaronlionsheep)) |
| Shelly Pro 1 PM | :warning: Not yet verified | [Report it](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/new?template=device-verification.yml&title=Verify+Shelly+Pro+1+PM) |
| Shelly Pro 2 | :white_check_mark: Verified | [AaronLionsheep](https://github.com/AaronLionsheep) ([aaronlionsheep](https://forums.indigodomo.com/memberlist.php?mode=viewprofile&un=aaronlionsheep)) |
| Shelly Pro 2 PM | :warning: Not yet verified | [Report it](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/new?template=device-verification.yml&title=Verify+Shelly+Pro+2+PM) |
| Shelly Pro 3 | :warning: Not yet verified | [Report it](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/new?template=device-verification.yml&title=Verify+Shelly+Pro+3) |
| Shelly Pro 4 PM | :warning: Not yet verified | [Report it](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/new?template=device-verification.yml&title=Verify+Shelly+Pro+4+PM) |
| Shelly Pro Dimmer 0/1-10V PM | :warning: Not yet verified | [Report it](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/new?template=device-verification.yml&title=Verify+Shelly+Pro+Dimmer+0%2F1-10V+PM) |
| Shelly Pro Dimmer 1 PM | :warning: Not yet verified | [Report it](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/new?template=device-verification.yml&title=Verify+Shelly+Pro+Dimmer+1+PM) |
| Shelly Pro Dimmer 2 PM | :warning: Not yet verified | [Report it](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/new?template=device-verification.yml&title=Verify+Shelly+Pro+Dimmer+2+PM) |
| Shelly Pro Dual Cover PM | :warning: Not yet verified | [Report it](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/new?template=device-verification.yml&title=Verify+Shelly+Pro+Dual+Cover+PM) |
| Shelly Shutter Gen3 | :warning: Not yet verified | [Report it](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/new?template=device-verification.yml&title=Verify+Shelly+Shutter+Gen3) |

<!-- End of generated table -->
