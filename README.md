# qa-schema-roundtrip

Verifies serialize/deserialize round-trip invariants across JSON, TOML, and dataclass models with type-stability reports. Written in Python for property testing, fuzzing, and load simulation, it runs locally and its test suite is fully testable offline.

## Problem

Serialization silently mutates types (int keys become strings, ints become floats). This checker proves values survive the trip — or names exactly what changed.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Check a JSON value file:

```bash
qa-schema-roundtrip value.json --json
```

3. Python API:

```bash
python3 -c "from qa_schema_roundtrip import roundtrip_json; print(roundtrip_json({'a': 1})['ok'])"
```

## Architecture

Round-trip checks compare restored values recursively, flagging type changes, lost keys, non-string key coercion, and length changes. TOML checking serializes flat dicts via a small TOML writer and re-reads with `tomllib`.

## Usage

```python
from qa_schema_roundtrip import check_roundtrip

result = check_roundtrip(value, json.dumps, json.loads)
print(result["ok"])
```

CLI flags: positional `value` (or `-` for stdin) and `--json`. Exit `1` when any format is unstable.

## License

Apache-2.0. See [LICENSE](LICENSE).
