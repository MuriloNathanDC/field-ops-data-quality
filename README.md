# Field Operations Data Quality

**Data Engineering · Data Contracts · Android UAT · Offline-first · B2B SaaS**

A reproducible, independent portfolio case study combining business requirements engineering, functional mobile screen design and data quality at the point of capture, before analytical ingestion.

> **Confidentiality notice:** This repository is an original conceptual demonstration inspired by my professional experience as a Data Analyst. All identifiers, events, business rules, coordinates, thresholds and architecture diagrams are illustrative. No proprietary application code, internal names, customer records, production API endpoints, logs, credentials or corporate diagrams are included. The reference implementation does not represent the actual employer's product.

[Portuguese portfolio case study](https://murilonathandc.github.io/MuriloNathanDC/projetos/field-ops-data-quality.html)

![Conceptual field operations cover](assets/field-operations-cover.png)

*AI-generated conceptual illustration, not an actual company product or field operation.*

## 1. Business problem

In field operations, teams record the outcome of assigned tasks using mobile devices. Connectivity is intermittent, devices may be shared or restarted, and events can remain offline for hours before reaching a backend. A B2B SaaS product must deliver reliable records across customers and devices, not merely successful API responses.

Invalid, missing or duplicated events can distort completion rates, service-level indicators, operational reports and downstream billing or resource allocation. Treating the warehouse as the first quality checkpoint is too late: missing information may be impossible to recover after a worker leaves the site.

**Objective:** define collection rules at the source, validate synchronization behavior and provide a quality gate that separates trusted events, recoverable retries and records requiring investigation.

## 2. My role as a Data Analyst

My professional focus includes working with operational stakeholders and technical teams to translate field processes into data requirements:

- Gather operational needs with field teams and translate them into actionable requirements for developers.
- Collaborate on the functional design of screens and workflows, specifying field behavior, required inputs, conditional rules and expected feedback as acceptance criteria.
- Communicate structured functional specifications to the developer; application implementation remains the responsibility of the development team.
- Define mandatory fields, valid statuses, formats, business rules and expected event semantics with product and development teams.
- Use Android Studio and Android Debug Bridge (ADB) to support technical homologation: inspect test-device behavior, reproduce collection/synchronization scenarios and compare expected versus observed results.
- Validate workflows with end users through User Acceptance Testing (UAT), considering usability, offline work and operational constraints.
- Investigate inconsistencies between the source application and downstream records, documenting reproducible evidence and expected corrections.
- Connect collection quality to analytics requirements, including completeness, uniqueness, consistency, timeliness and traceability.

This repository demonstrates the engineering approach with a standalone Python implementation, synthetic fixtures and a proposed UAT plan. It does not claim that the example rules, metrics or code were deployed in my employer's environment.

### Illustrative functional screens

![Original fictional mobile screens: conditional data capture, offline queue and synchronization result](assets/field-operations-screens.png)

*AI-generated original concept screens with synthetic identifiers. They illustrate requirements and are not screenshots of a working application or evidence of a completed device test.*

### Requirements-to-data traceability

This synthetic example illustrates how business needs become functional specifications, data contracts and tests. It is not a copy of the company's screen or workflow.

| Requirement | Proposed screen behavior | Contract / quality gate | Acceptance |
|---|---|---|---|
| R-01: Identify the task | Task context must be populated before submission | task_id, operator_id, tenant_id | Missing or null IDs rejected |
| R-02: Record an outcome | Choose completed or blocked; require reason only when blocked | status, blocked_reason | Both paths validated |
| R-03: Capture in the field | Preserve event time and collect valid location; show pending offline | captured_at, location, event_id | Delayed event passes; invalid coordinates quarantined |
| R-04: Avoid duplicated reporting | Keep the original event ID when retrying; show sync status | tenant_id + event_id, canonical content | Replay counted, conflict quarantined |

See [functional specification and traceability](docs/functional_specification.md).

## 3. Conceptual architecture

```mermaid
flowchart TD
    A[Android field app] --> B[Local durable event queue]
    B -->|Retry with stable event ID| C[API and authenticated ingestion]
    C --> D[Raw staging / receipt metadata]
    D --> E[Data quality gate]
    E -->|Valid unique event| F[Trusted staging]
    F --> G[Data warehouse and analytics]
    E -->|Identical retry| H[Replay audit]
    E -->|Invalid or conflicting| I[Quarantine and triage]
    I -. Controlled correction and reprocessing .-> D
```

**Implemented here:** JSON fixture, schema/type checks, cross-field rules, in-batch replay/conflict classification, local report and unit tests.

**Conceptual only:** Android application, durable device queue, network API, authentication, server receipt stamping, persistent idempotency, raw storage, quarantine recovery and warehouse loading. For the intended production design, authenticate tenant access server-side, preserve the original raw event with restricted access, enforce a persistent unique key on (tenant_id, event_id), commit atomically, and acknowledge a mobile retry only after durable acceptance. Avoid relying on delivery being exactly once.

More detail: [architecture](docs/architecture.md) and [business rules](docs/business_rules.md).

## 4. Data contract (v1.0)

The mobile client proposes the event fields shown below. The API must derive or validate tenant identity against authentication and add **received_at** from its trusted server clock, never trust a timestamp supplied by a client as the ingestion time. The example is the resulting ingestion envelope passed to the quality gate.

```json
{
  "schema_version": "1.0",
  "event_id": "00000000-0000-4000-8000-000000000001",
  "tenant_id": "demo-tenant",
  "task_id": "demo-task-001",
  "operator_id": "demo-operator",
  "status": "completed",
  "captured_at": "2026-01-01T09:30:00Z",
  "received_at": "2026-01-01T13:00:00Z",
  "location": {
    "latitude": 12.345,
    "longitude": -45.678,
    "accuracy_m": 15.0
  },
  "blocked_reason": null
}
```

| Field | Contract / intent |
|---|---|
| schema_version | Fixed supported version; unknown versions require review |
| event_id | UUID generated once per event; stable across retries |
| tenant_id | Non-empty identifier; production API binds it to authenticated tenant |
| task_id, operator_id | Non-empty identifiers; production verifies references and authorization |
| status | completed or blocked |
| captured_at | ISO 8601 timestamp with explicit timezone; source event time |
| received_at | ISO 8601 timestamp with explicit timezone; server receipt time |
| location | Required numeric latitude (-90 to 90), longitude (-180 to 180), positive accuracy in meters |
| blocked_reason | Required when blocked; null or omitted when completed |

The location range checks do not prove that a device was physically present. Real location accuracy, permissions, spoofing, privacy and access controls require separate assessment. Delayed offline events are valid; captures more than five minutes ahead of receipt are quarantined in this illustrative rule.

See [JSON Schema](contracts/event_schema.json), [example](contracts/example_payload.json) and [data dictionary](docs/data_dictionary.md). The schema defines structural rules; cross-field, replay and temporal checks are enforced in Python.

## 5. Data testing and UAT matrix

Expected outcomes are proposed acceptance criteria, not real device test results. Automated means a synthetic test covers the data rule; manual means a device/API exercise still needs execution.

| ID | Scenario | Expected outcome | Evidence type |
|---|---|---|---|
| UAT-01 | Connection lost before task submission | Event stays in durable local queue, with stable UUID and capture time | Manual Android UAT |
| UAT-02 | Reconnect after hours offline | Original capture time is preserved; delayed event passes gate | Automated data rule + manual sync |
| UAT-03 | API accepts but acknowledgement is lost | Retrying the same key/content creates no second analytical event | Automated batch replay + manual API |
| UAT-04 | Same key with different task/status | First valid event retained; conflict quarantined for investigation | Automated |
| UAT-05 | Device restarted while offline | Pending event survives and can synchronize | Manual Android UAT |
| UAT-06 | Missing or null mandatory identifier | Record quarantined | Automated |
| UAT-07 | Out-of-range GPS coordinates | Record quarantined; app prompts for valid location per design | Automated data rule + manual permission test |
| UAT-08 | Timestamp has no timezone | Record quarantined | Automated |
| UAT-09 | Capture exceeds five-minute future skew | Record quarantined; device clock investigated | Automated |
| UAT-10 | Numeric input sent as string | Record quarantined without silent coercion | Automated |
| UAT-11 | Blocked task with no reason | Record quarantined; app should require a reason | Automated data rule + manual UAT |
| UAT-12 | Unsupported schema version | Record quarantined; incompatible change investigated | Automated |
| UAT-13 | Same event ID in different tenants | Batch deduplication keys remain separate; unauthorized access denied by production API | Automated key isolation + manual API |
| UAT-14 | User completes task with realistic field constraints | Workflow accepted by representative user; no untracked loss of events | Manual user acceptance |

For reproducible device checks and traceability, see [Android testing guide](docs/android_testing.md) and [UAT execution plan](uat/test_scenarios.md).

## 6. Automated data quality gate

Python 3.11+ and Pydantic 2 provide strict input validation without silently converting numeric strings. The gate validates every record before classification:

1. Reject missing/null required fields, unknown attributes, invalid IDs and unsupported schema versions.
2. Check types, domains, location ranges, timezone and conditional status/reason rules.
3. Normalize timestamps to UTC and classify duplicates on (tenant_id, event_id).
4. Accept the first valid event, count identical retries separately (ignoring server receipt time), and quarantine later conflicting content.
5. Reconcile all received records into accepted, quarantined or replay counts.

The gate is a **batch simulation**. It intentionally does not include a database or persist keys between runs. A production solution needs transactional uniqueness and conflict detection across batches and concurrent requests, source-to-target reconciliation, persistent quarantine, alerting and replay controls.

### Run locally

```bash
python -m venv .venv
# Linux/macOS:
source .venv/bin/activate
# Windows PowerShell instead: .\.venv\Scripts\Activate.ps1

python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m src.validate_data data/synthetic_events.json --output reports/local/validation_report.json
```

Add `--strict` to the final command to return exit code 2 when records are quarantined (expected for the deliberately invalid fixture). Exit 0 means the batch was processed, not that every record was accepted.

### Reproducible synthetic result

| Classification | Count |
|---|---:|
| Received | 10 |
| Accepted unique events | 2 |
| Quarantined | 7 |
| Idempotent replays | 1 |

Reconciliation: 10 = 2 + 7 + 1. The fixture intentionally contains mostly invalid data to exercise rejection paths; these are **not real operational quality metrics**.

See the [generated sample report](reports/validation_report.json) and [automated tests](tests/test_data_quality.py). The GitHub Actions workflow runs the tests on pushes and pull requests.

## 7. Production quality indicators (proposed)

| Indicator | Definition / operational action |
|---|---|
| Schema rejection rate | Contract-violating records / received records; investigate contract changes |
| Conflict rate | Conflicting valid keys / received records; investigate reused IDs or mutable events |
| Replay rate | Identical retries / received records; monitor network or acknowledgement problems |
| Capture-to-receipt latency | received_at minus captured_at; track distribution and offline backlog |
| Reconciliation | received = accepted + quarantined + replays per batch; reconcile trusted records to warehouse loads |
| Completeness | Mandatory populated fields / mandatory field opportunities; report by dimension and failure reason |

Segment with authorized, privacy-safe tenant/device cohorts and distinguish event timestamps from processing timestamps. A retry is not automatically a defect. Thresholds should be agreed with stakeholders from measured baselines.

## 8. Repository layout

```text
.
├── README.md
├── requirements.txt
├── .gitignore
├── .github/workflows/data-quality.yml
├── contracts/
│   ├── event_schema.json
│   └── example_payload.json
├── data/synthetic_events.json
├── docs/
│   ├── architecture.md
│   ├── business_rules.md
│   ├── data_dictionary.md
│   ├── functional_specification.md
│   └── android_testing.md
├── src/
│   ├── __init__.py
│   └── validate_data.py
├── tests/test_data_quality.py
├── uat/test_scenarios.md
└── reports/validation_report.json
```

## 9. Engineering skills demonstrated

- Requirements engineering, functional interface specification and developer handoff
- Data contracts and source data quality
- Data ingestion, schema validation and business-rule enforcement
- Offline synchronization, event identity and idempotency
- Mobile UAT and operational stakeholder collaboration
- Python, Pydantic, automated tests and CI
- Trusted staging, quarantine and analytical reconciliation
- Privacy-conscious system design and technical documentation

**Resumo em português:** case conceitual de engenharia de dados que demonstra minha atuação na definição de regras de coleta, homologação Android e qualidade dos dados na origem, com uma simulação reproduzível em Python. O projeto não contém informações corporativas nem resultados operacionais reais.
