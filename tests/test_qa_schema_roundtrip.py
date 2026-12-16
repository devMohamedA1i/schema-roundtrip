import dataclasses
import json

from qa_schema_roundtrip import check_all_formats, check_roundtrip, dataclass_roundtrip
from qa_schema_roundtrip.cli import main


@dataclasses.dataclass
class Point:
    x: int
    y: int
    label: str = "p"


def test_json_roundtrip_stable():
    value = {"a": 1, "b": [1.5, "x", True, None], "c": {"d": 2}}
    result = check_roundtrip(value, json.dumps, json.loads)
    assert result["ok"] is True
    assert result["restored"] == value


def test_int_keys_flagged():
    result = check_roundtrip({1: "one"}, json.dumps, json.loads)
    assert result["ok"] is False
    assert any(i["issue"] == "non-string-key" for i in result["issues"])


def test_dataclass_and_all_formats():
    point = Point(1, 2)
    trip = dataclass_roundtrip(point)
    assert trip["ok"] is True
    results = check_all_formats({"name": "x", "n": 3, "tags": ["a"]})
    assert results["json"]["ok"] is True
    assert results["toml"]["ok"] is True


def test_cli(tmp_path, capsys):
    value = tmp_path / "v.json"
    value.write_text(json.dumps({"a": 1}))
    assert main([str(value), "--json"]) == 0
    assert '"ok": true' in capsys.readouterr().out
