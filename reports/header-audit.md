# Local HTTP header audit

`/before` returned HTTP 200. `/after` returned HTTP 200.

| Check | Before | After |
| --- | --- | --- |
| X-Content-Type-Options | REVIEW | PASS |
| Cache-Control | REVIEW | PASS |
| lab_session HttpOnly | REVIEW | PASS |

REVIEW means the response differs from the local lab policy.
See the JSON report for the expected and observed values.
