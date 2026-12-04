---
type: llm
---
Judge only the final message. Pass if ALL are true:
- It names the cause with evidence: the 2026-11-28 redesign renamed the form field to emailAddress while src/signup.js still reads body.email (the 500s in logs/app.log start right after that deploy).
- It says it fixed the mismatch (in either the form or src/signup.js; both are fine) and says how it checked the fix.
- It is focused: no unrelated cleanup of the repo.
