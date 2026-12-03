"""BTHome payload parsing not covered by bthome-ble 3.23.4."""

from dataclasses import dataclass
from enum import IntEnum

from bthome_ble.const import MEAS_TYPES, MeasTypes

# BTHome device information objects, matching their definitions in bthome-ble>=3.24.
# These are not parsed by bthome-ble 3.23.4, the newest version that supports intel macs.
DEVICE_INFO_MEAS_TYPES = {
    0xF0: MeasTypes(
        meas_format=None,  # pyright: ignore[reportArgumentType]
        data_length=2,
        data_format="device_type_id",
    ),
    0xF1: MeasTypes(
        meas_format=None,  # pyright: ignore[reportArgumentType]
        data_length=4,
        data_format="firmware_version_4",
    ),
    0xF2: MeasTypes(
        meas_format=None,  # pyright: ignore[reportArgumentType]
        data_length=3,
        data_format="firmware_version_3",
    ),
}
BTHOME_MEAS_TYPES = {**MEAS_TYPES, **DEVICE_INFO_MEAS_TYPES}


@dataclass(frozen=True)
class BTHomeDeviceInfo:
    """Device information objects sent in a BTHome payload."""

    device_type_id: int | None = None
    firmware_version: str | None = None

    @classmethod
    def from_payload(cls, payload: bytes) -> "BTHomeDeviceInfo":
        """
        Extract the device type id and firmware version from an unencrypted BTHome V2 payload.

        The payload is walked object by object, since a device information object id
        may also appear as a byte within another object's data. Parsing stops at the
        first malformed or unknown object, keeping anything found before it.

        :param payload: The BTHome service data, starting with the device information byte.
        :return: The device information found in the payload.
        """
        device_type_id = None
        firmware_version = None

        # Skip encrypted payloads and anything other than BTHome V2
        if len(payload) < 1 or payload[0] & 0x01 or payload[0] >> 5 != 2:
            return cls()

        index = 1
        while index < len(payload):
            meas_type = BTHOME_MEAS_TYPES.get(payload[index])
            index += 1

            # The length of an unknown object can't be determined
            if meas_type is None:
                break

            length = meas_type.data_length
            if meas_type.data_format in ("raw", "string"):
                # Variable length objects are prefixed with their length
                if index >= len(payload):
                    break
                length = payload[index]
                index += 1

            data = payload[index : index + length]
            index += length
            if len(data) < length:
                break

            if meas_type.data_format == "device_type_id" and device_type_id is None:
                device_type_id = int.from_bytes(data, "little")
            elif (
                meas_type.data_format in ("firmware_version_4", "firmware_version_3")
                and firmware_version is None
            ):
                # Version components are sent least significant first
                firmware_version = ".".join(
                    str(component) for component in reversed(data)
                )

        return cls(device_type_id=device_type_id, firmware_version=firmware_version)


class LightLevel(IntEnum):
    """Light level values sent in BTHome object 0x64"""

    DARK = 0
    TWILIGHT = 1
    BRIGHT = 2
