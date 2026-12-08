import base64
import struct
from typing import Any


_FORMATS = {
    ">q": bytes.fromhex(
        "aced00057372000e6a6176612e6c616e672e4c6f6e673b8be490cc8f23df0200"
        "014a000576616c7565787200106a6176612e6c616e672e4e756d62657286ac95"
        "1d0b94e08b0200007870"
    ),
    ">d": bytes.fromhex(
        "aced0005737200106a6176612e6c616e672e446f75626c6580b3c24a296bfb04"
        "02000144000576616c7565787200106a6176612e6c616e672e4e756d62657286"
        "ac951d0b94e08b0200007870"
    ),
    ">i": bytes.fromhex(
        "aced0005737200116a6176612e6c616e672e496e746567657212e2a0a4f78187"
        "3802000149000576616c7565787200106a6176612e6c616e672e4e756d626572"
        "86ac951d0b94e08b0200007870"
    ),
    ">f": bytes.fromhex(
        "aced00057372000f6a6176612e6c616e672e466c6f6174daedc9a2db3cf0ec02"
        "000146000576616c7565787200106a6176612e6c616e672e4e756d62657286ac"
        "951d0b94e08b0200007870"
    ),
    ">?": bytes.fromhex(
        "aced0005737200116a6176612e6c616e672e426f6f6c65616ecd207280d59cfa"
        "ee0200015a000576616c75657870"
    ),
    ">h": bytes.fromhex(
        "aced00057372000f6a6176612e6c616e672e53686f7274684d37133460da5202"
        "000153000576616c7565787200106a6176612e6c616e672e4e756d62657286ac"
        "951d0b94e08b0200007870"
    ),
    ">b": bytes.fromhex(
        "aced00057372000e6a6176612e6c616e672e427974659c4e6084ee50f51c0200"
        "0142000576616c7565787200106a6176612e6c616e672e4e756d62657286ac95"
        "1d0b94e08b0200007870"
    ),
}


def encode_value(value: Any) -> str:
    if isinstance(value, bool):
        fmt = ">?"
    elif isinstance(value, int):
        fmt = ">q"
    elif isinstance(value, float):
        fmt = ">d"
    else:
        raise RuntimeError("Unsupported response body type")
    try:
        data = _FORMATS[fmt] + struct.pack(fmt, value)
    except (OverflowError, struct.error) as exc:
        raise RuntimeError("Cannot serialize response body") from exc
    return base64.b64encode(data).decode("ascii")


def decode_value(payload: str) -> bool | int | float:
    data = base64.b64decode(payload, validate=True)
    for fmt, prefix in _FORMATS.items():
        if data.startswith(prefix) and len(data) == len(prefix) + struct.calcsize(fmt):
            return struct.unpack_from(fmt, data, len(prefix))[0]
    raise ValueError("Unsupported Java serialized response")
