# Reference architecture

This is a proposal, not a company architecture.

| Layer | Responsibility | In scope |
|---|---|---|
| Android | Validate form; generate immutable event UUID; persist queue before confirming locally | Concept |
| Sync | Retry with backoff; preserve original payload and capture time; durable acknowledgement | Concept |
| API | Authenticate; derive tenant; stamp received_at; store raw envelope | Concept |
| Data Quality | Validate contract; classify unique events, conflicts and retries | Python code |
| Quarantine | Store error reason and restricted raw reference; controlled reprocessing | Local report only |
| Trusted staging and DW | Persist authorized valid events, reconcile loads, use event time for analytics | Concept |

Production considerations: enforce a unique constraint on tenant_id + event_id in a durable database and compare canonical content in a transaction; do not overwrite conflicting content. Distinct event IDs do not automatically mean distinct business outcomes: use a domain-specific versioning or task-event rule where needed. Partition or authorize all data by tenant; retain sensitive coordinates only for justified periods. Monitor sync latency, errors and queue backlog. Do not conflate API acknowledgement with analytical loading.
