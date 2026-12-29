import csv, json
from pathlib import Path
from unittest.mock import Mock, patch
import pytest
from client import BackendError, ask

def test_datasets():
    for p in Path("data").glob("*.csv"):
        rows = list(csv.DictReader(p.open(encoding="utf-8")))
        assert rows and all("DEMONSTRATION" in r["verification_status"] for r in rows)

def test_workflow_links():
    for p in Path("n8n").glob("*.json"):
        w = json.loads(p.read_text())
        names = {n["name"] for n in w["nodes"]}
        for src, c in w["connections"].items():
            assert src in names and all(l["node"] in names for out in c["main"] for l in out)

def test_missing_config():
    with pytest.raises(BackendError):
        ask("", "", "s", "hi", [])

@pytest.mark.parametrize("body", [[], {}, {"success": False, "error": "x"}])
def test_bad_response(body):
    with patch("client.requests.post", return_value=Mock(ok=True, json=Mock(return_value=body))):
        with pytest.raises(BackendError):
            ask("u", "s", "id", "hi", [])
