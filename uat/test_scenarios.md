# UAT execution plan

The README contains the complete scenario matrix (UAT-01 through UAT-14). This plan defines how to execute and document it.

| Group | Scenarios | Proposed acceptance |
|---|---|---|
| Offline collection | 01, 02, 05 | No missing pending events; stable identity and capture time |
| Sync/replay | 03, 04 | One trusted event for identical retries; no silent conflict overwrite |
| Validation | 06–12 | Invalid data blocked or quarantined; understandable feedback |
| Multi-tenant | 13 | Tenant-scoped keys and verified authorization at API |
| End-user workflow | 14 | Representative user can complete tasks; results reconciled |

## Evidence template

- Scenario ID / build / device:
- Synthetic fixture ID:
- Preconditions and actions:
- Expected result:
- Observed result:
- Sanitized evidence reference:
- Status: Not run / Pass / Fail / Blocked
- Defect reference / severity / retest:
- Reviewer and sign-off date:

Device and backend tests are **Not run** in this repository because no app/API is included. Automated Python unit tests are executable and their sample output is separate. Release acceptance requires closure of blocking defects, verified source-to-target reconciliation and authorized product/operations sign-off; never substitute synthetic tests for device UAT.
