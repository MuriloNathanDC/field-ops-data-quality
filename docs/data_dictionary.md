# Data dictionary (synthetic v1.0)

| Field | Type | Nullable | Origin | Meaning |
|---|---|---|---|---|
| schema_version | string | No | Client | Contract version |
| event_id | UUID string | No | Client | Immutable event key |
| tenant_id | string | No | Authenticated API context | Customer scope |
| task_id | string | No | Client | Synthetic task reference |
| operator_id | string | No | Client/API | Synthetic operator reference |
| status | string enum | No | Client | completed or blocked |
| blocked_reason | string enum | Yes* | Client | access_unavailable, unsafe_access or other |
| captured_at | ISO 8601 string | No | Client | Business event time |
| received_at | ISO 8601 string | No | Server | Ingestion receipt time |
| location.latitude | number | No | Device | Decimal degrees |
| location.longitude | number | No | Device | Decimal degrees |
| location.accuracy_m | number | No | Device | Positive estimated accuracy in meters |

*Required for blocked events only. Identifiers are 1 to 64 ASCII alphanumeric, underscore or hyphen characters. All timestamps use an explicit timezone and normalize to UTC. No actual device or individual is represented.
