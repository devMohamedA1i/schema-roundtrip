"""Serialize/deserialize round-trip invariant verification (JSON/TOML/dataclass)."""

from __future__ import annotations

import dataclasses
import json

try:
    import tomllib
except ModuleNotFoundError:  # pragma: no cover
    tomllib = None


def _type_stability(original, restored, path="$"):
    issues = []
    if type(original) is not type(restored):
        # bool is subclass of int; treat distinctly
        if isinstance(original, bool) != isinstance(restored, bool):
            issues.append(
                {
                    "path": path,
                    "issue": "type-changed",
                    "expected": type(original).__name__,
                    "actual": type(restored).__name__,
                }
            )
            return issues
        if isinstance(original, int) and isinstance(restored, float):
            issues.append(
                {"path": path, "issue": "int-became-float", "expected": "int", "actual": "float"}
            )
            return issues
        if isinstance(original, dict) and isinstance(restored, dict):
            pass
        elif not (isinstance(original, (int, float)) and isinstance(restored, (int, float))):
            issues.append(
                {
                    "path": path,
                    "issue": "type-changed",
                    "expected": type(original).__name__,
                    "actual": type(restored).__name__,
                }
            )
            return issues
    if isinstance(original, dict) and isinstance(restored, dict):
        for key in original:
            if str(key) not in restored:
                issues.append({"path": f"{path}.{key}", "issue": "key-lost", "expected": key})
            elif not isinstance(key, str):
                issues.append(
                    {
                        "path": f"{path}.{key}",
                        "issue": "non-string-key",
                        "note": "JSON object keys become strings",
                    }
                )
        for key in original:
            if str(key) in restored:
                issues.extend(
                    _type_stability(original[key], restored[str(key)], path=f"{path}.{key}")
                )
    elif isinstance(original, list) and isinstance(restored, list):
        if len(original) != len(restored):
            issues.append(
                {
                    "path": path,
                    "issue": "length-changed",
                    "expected": len(original),
                    "actual": len(restored),
                }
            )
        for i, item in enumerate(original):
            if i < len(restored):
                issues.extend(_type_stability(item, restored[i], path=f"{path}[{i}]"))
    return issues


def check_roundtrip(value, dumps, loads):
    try:
        text = dumps(value)
        restored = loads(text)
    except Exception as exc:
        return {
            "ok": False,
            "issues": [{"path": "$", "issue": "roundtrip-error", "detail": str(exc)}],
            "restored": None,
        }
    issues = _type_stability(value, restored)
    if value != restored and not issues:
        issues.append({"path": "$", "issue": "value-changed"})
    return {"ok": not issues, "issues": issues, "restored": restored}


def check_all_formats(value):
    results = {}
    results["json"] = check_roundtrip(value, lambda v: json.dumps(v), json.loads)
    if tomllib is not None and isinstance(value, dict):

        def dumps_toml(v):
            lines = []
            for key, item in v.items():
                if isinstance(item, str):
                    rendered = json.dumps(item)
                elif isinstance(item, bool):
                    rendered = "true" if item else "false"
                elif isinstance(item, (int, float)):
                    rendered = repr(item)
                elif isinstance(item, list):
                    rendered = (
                        "["
                        + ", ".join(json.dumps(x) if isinstance(x, str) else repr(x) for x in item)
                        + "]"
                    )
                else:
                    raise ValueError(f"unsupported TOML value for {key}: {type(item)}")
                lines.append(f"{key} = {rendered}")
            return "\n".join(lines)

        results["toml"] = check_roundtrip(value, dumps_toml, tomllib.loads)
    return results


def dataclass_roundtrip(instance):
    data = dataclasses.asdict(instance)
    restored = type(instance)(**data)
    ok = restored == instance
    return {"ok": ok, "data": data, "restored": restored}


def roundtrip_json(value):
    return check_roundtrip(value, json.dumps, json.loads)
