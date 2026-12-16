"""Round-trip invariant verification."""

from .core import check_all_formats, check_roundtrip, dataclass_roundtrip, roundtrip_json

__version__ = "0.1.0"
__all__ = ["check_all_formats", "check_roundtrip", "dataclass_roundtrip", "roundtrip_json"]
