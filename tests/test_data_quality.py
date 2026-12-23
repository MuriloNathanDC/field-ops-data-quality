import copy
import json
import unittest
from pathlib import Path
from src.validate_data import validate_batch

ROOT = Path(__file__).resolve().parents[1]
SAMPLE = json.loads((ROOT / "contracts/example_payload.json").read_text())


class DataQualityTests(unittest.TestCase):
    def record(self, **changes):
        row = copy.deepcopy(SAMPLE)
        row.update(changes)
        return row

    def assert_quarantined(self, row, code="CONTRACT_VIOLATION"):
        report = validate_batch([row])
        self.assertEqual(report["metrics"]["accepted"], 0)
        self.assertEqual(report["quarantined"][0]["code"], code)

    def test_offline_delay_allowed(self):
        self.assertEqual(validate_batch([SAMPLE])["metrics"]["accepted"], 1)

    def test_replay_with_new_receipt(self):
        report = validate_batch([SAMPLE, self.record(received_at="2026-01-02T09:00:00Z")])
        self.assertEqual(report["metrics"], {"received":2, "accepted":1, "quarantined":0, "replays":1})

    def test_equivalent_timezone_replay(self):
        report = validate_batch([SAMPLE, self.record(captured_at="2026-01-01T06:30:00-03:00")])
        self.assertEqual(report["metrics"]["replays"], 1)

    def test_event_id_conflict(self):
        report = validate_batch([SAMPLE, self.record(task_id="different-task")])
        self.assertEqual(report["quarantined"][0]["code"], "EVENT_ID_CONFLICT")
        self.assertEqual(report["metrics"]["accepted"], 1)

    def test_tenant_isolation(self):
        self.assertEqual(validate_batch([SAMPLE,self.record(tenant_id="tenant-B")])["metrics"]["accepted"],2)

    def test_null_required_field(self):
        self.assert_quarantined(self.record(operator_id=None))

    def test_missing_required_field(self):
        row = self.record()
        del row["task_id"]
        self.assert_quarantined(row)

    def test_invalid_uuid(self):
        self.assert_quarantined(self.record(event_id="invalid"))

    def test_out_of_range_geo(self):
        self.assert_quarantined(self.record(location={"latitude":91,"longitude":0,"accuracy_m":5}))

    def test_numeric_string(self):
        self.assert_quarantined(self.record(location={"latitude":"12.3","longitude":0,"accuracy_m":5}))

    def test_missing_timezone(self):
        self.assert_quarantined(self.record(captured_at="2026-01-01T09:30:00"))

    def test_future_capture(self):
        self.assert_quarantined(self.record(captured_at="2026-01-01T13:06:00Z"))

    def test_blocked_requires_reason(self):
        self.assert_quarantined(self.record(status="blocked"))

    def test_completed_forbids_reason(self):
        self.assert_quarantined(self.record(blocked_reason="other"))

    def test_schema_drift(self):
        self.assert_quarantined(self.record(schema_version="2.0"))
        self.assert_quarantined(self.record(unexpected="field"))

    def test_invalid_does_not_reserve_key(self):
        report = validate_batch([self.record(operator_id=None), SAMPLE])
        self.assertEqual(report["metrics"]["accepted"],1)

    def test_non_object(self):
        self.assert_quarantined(None)

    def test_fixture_reconciliation(self):
        records = json.loads((ROOT / "data/synthetic_events.json").read_text())
        m = validate_batch(records)["metrics"]
        self.assertEqual(m, {"received":10, "accepted":2, "quarantined":7, "replays":1})
        self.assertEqual(m["received"], m["accepted"]+m["quarantined"]+m["replays"])


if __name__ == "__main__":
    unittest.main()
