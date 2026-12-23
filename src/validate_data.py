"""Reference quality gate for synthetic mobile events; not production code."""
import argparse
import json
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Annotated, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator, model_validator

TIMESTAMP = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d{1,6})?(?:Z|[+-]\d{2}:\d{2})$")
Identifier = Annotated[str, Field(pattern=r"^[A-Za-z0-9_-]{1,64}$")]


class StrictModel(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", allow_inf_nan=False)


class Location(StrictModel):
    latitude: Annotated[float, Field(ge=-90, le=90)]
    longitude: Annotated[float, Field(ge=-180, le=180)]
    accuracy_m: Annotated[float, Field(gt=0)]


class FieldEvent(StrictModel):
    schema_version: Literal["1.0"]
    event_id: UUID
    tenant_id: Identifier
    task_id: Identifier
    operator_id: Identifier
    status: Literal["completed", "blocked"]
    captured_at: datetime
    received_at: datetime
    location: Location
    blocked_reason: Literal["access_unavailable", "unsafe_access", "other"] | None = None

    @field_validator("captured_at", "received_at", mode="before")
    @classmethod
    def check_timestamp_format(cls, value):
        if not isinstance(value, str) or not TIMESTAMP.fullmatch(value):
            raise ValueError("expected ISO 8601 timestamp with explicit timezone")
        return datetime.fromisoformat(value.replace("Z", "+00:00"))

    @field_validator("captured_at", "received_at")
    @classmethod
    def normalize_timezone(cls, value):
        return value.astimezone(timezone.utc)

    @model_validator(mode="after")
    def business_rules(self):
        if (self.status == "blocked") != (self.blocked_reason is not None):
            raise ValueError("blocked events require a reason; completed events forbid it")
        if self.captured_at > self.received_at + timedelta(minutes=5):
            raise ValueError("capture exceeds the illustrative 5-minute clock-skew tolerance")
        return self


def validate_batch(records: list) -> dict:
    """First valid event wins within this batch; do not use as persistent deduplication."""
    if not isinstance(records, list):
        raise ValueError("input must be a JSON array of events")
    seen = {}
    accepted = []
    quarantined = []
    replays = []
    for index, raw in enumerate(records):
        try:
            event = FieldEvent.model_validate_json(json.dumps(raw, allow_nan=False))
        except ValidationError as exc:
            quarantined.append({
                "index": index, "code": "CONTRACT_VIOLATION",
                "errors": [{"field": ".".join(map(str, e["loc"])) or "$",
                            "type": e["type"], "message": e["msg"]}
                           for e in exc.errors(include_input=False, include_url=False)]
            })
            continue
        except (ValueError, TypeError):
            quarantined.append({"index": index, "code": "INVALID_JSON_VALUE"})
            continue

        key = (event.tenant_id, event.event_id)
        # Server receipt time may change on a retry; it is not event content.
        content = event.model_dump(mode="json", exclude={"received_at"})
        if key in seen:
            if content == seen[key]:
                replays.append({"index": index, "code": "IDEMPOTENT_REPLAY"})
            else:
                quarantined.append({"index": index, "code": "EVENT_ID_CONFLICT"})
            continue

        seen[key] = content
        accepted.append(event.model_dump(mode="json"))

    return {
        "metrics": {"received": len(records), "accepted": len(accepted),
                    "quarantined": len(quarantined), "replays": len(replays)},
        "accepted": accepted, "quarantined": quarantined, "replays": replays,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--strict", action="store_true",
                        help="exit with code 2 if any records are quarantined")
    args = parser.parse_args()
    try:
        report = validate_batch(json.loads(args.input.read_text(encoding="utf-8")))
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    output = json.dumps(report, indent=2, ensure_ascii=False) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(output, encoding="utf-8")
    print(json.dumps(report["metrics"]))
    if not args.output:
        print(output, end="")
    return 2 if args.strict and report["quarantined"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
