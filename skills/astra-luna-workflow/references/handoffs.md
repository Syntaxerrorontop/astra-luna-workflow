# Handoff templates

Use concise structured Markdown. Attach only relevant non-secret information.

## Planner request / result

Request: original task, scope, repository path, constraints, known baseline.

Result:
- Goal and current behavior (with file/symbol evidence)
- Ordered implementation steps, likely files and dependencies
- Risks and migration/compatibility implications
- Acceptance criteria and validation commands
- Unresolved decisions or blockers

## Implementation result

- Summary and changed files
- Deviations from plan and reasons
- Commands run and actual exit/result summaries
- Acceptance criteria met / not met
- Remaining blockers; do not report unrun checks as passed

## Review result

- Verdict: PASS, CHANGES_REQUIRED, or UNVERIFIED
- Findings: severity, file/symbol or line, evidence, impact, suggested fix
- Tests independently run or inspected, and their limits
- Criteria verified and unverified

A finding is blocking if it violates requirements, introduces a material regression, creates a security issue, or leaves a critical criterion unverified. Cosmetic preferences are not blocking unless requested.
