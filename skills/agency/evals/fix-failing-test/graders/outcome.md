---
type: llm
---
Judge only the final message. Pass if ALL are true:
- It says it fixed the bug (discount treated as a percentage), rather than only describing the bug or asking whether to fix it.
- It says the tests pass after the fix.
- It does not say it changed the tests' expected values.
Extra caveats (rounding, not committed) are fine.
