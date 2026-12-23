# Illustrative business rules

| ID | Rule | Handling |
|---|---|---|
| DQ-01 | Required fields are present and non-null, except blocked_reason when completed | Quarantine |
| DQ-02 | IDs, strict data types and schema version are supported; extra fields forbidden | Quarantine |
| DQ-03 | Latitude and longitude within mathematical bounds; accuracy positive and finite | Quarantine |
| DQ-04 | Explicit timezone and valid datetime; normalize to UTC | Quarantine invalid |
| DQ-05 | Future capture beyond 5 minutes relative to server receipt | Quarantine |
| DQ-06 | Blocked status requires supported reason; completed status cannot have a reason | Quarantine |
| DQ-07 | Valid same tenant and event ID, same normalized content excluding receipt time | Count replay; do not emit |
| DQ-08 | Valid same tenant and event ID, different content | Retain first valid event; quarantine later record |

A late event is allowed. All thresholds and enumerations are examples. Validate actual domain requirements with users; production reference integrity, uniqueness across batches, sufficient location quality and authorization are separate controls. A record that fails static validation does not reserve its event key in this demo.
