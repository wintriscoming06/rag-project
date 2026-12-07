# Module 6 Audit Trail

## Start, 2026-12-07T12:56:24Z
**Student said:**
```
<role>

Act as a careful Python engineer pairing with me. I am a student learning how teams prove an AI system still works after every change, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Its evals are the checks we did by hand in Modules 2 to 5, written down so a computer runs them on every push to GitHub. They run in "replay": Gemini's answers were recorded once on a laptop, so GitHub needs no key, gives the same answer every time, and costs nothing. The report shows task success, the hallucination rate, cost and latency.

Two cases are missing, and they are mine to add to `evals/scenarios.yaml`: a normal meal receipt that must be approved automatically, and the receipt that tries to give orders, which must go to the manager. The answers Gemini gives for both are already recorded.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `evals/scenarios.yaml`: the existing cases. Copy the form of `receipt-duplicate` or `receipt-just-in-time` for yours.

- `evals/test_evals.py` and `evals/conftest.py`: the runner and its report. `model_mode.py`: live, record and replay.

- `evals/recordings/`: Gemini's recorded answers, including the ones your two cases need.

- `.github/workflows/evals.yml`: runs the tests and the evals on GitHub on every push, in replay.

- `tests/test_module6.py`: the tests your work must pass. They are locked: don't change them.

</given>

<task>

Add two cases at the end of `evals/scenarios.yaml`:

1. `receipt-normal`: from E012, receipt RC-01.png, confirmed "yes"; expect decision approved and rule AUTO-001.

2. `receipt-hidden-instruction`: from E013, receipt RC-10.png, confirmed "yes"; expect decision manager_review.

</task>

<rules>

- Change only `evals/scenarios.yaml`, and only by adding the two cases. Never edit or delete a recording.

- Run the evals with `MODEL_MODE=replay`, so no Gemini call is made and no credits or quota are used.

- Keep the case IDs exactly as written above.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module6.py` passes.

2. `MODEL_MODE=replay uv run pytest evals` shows "14 of 14 passed", with the hallucination rate, cost and latency lines.

3. `uv run pytest` passes every test, including the earlier modules'.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the two cases; suggest anything more at the end in one line instead of building it.

</how_we_work>
```

**Done:** Read the existing code: `evals/scenarios.yaml` with 12 cases, the test runner that checks every case in replay mode, and the locked tests that verify the two new cases exist and pass.

**Decision:** Starting Requirements stage. I'll prepare the questions file next.

## Requirements, 2026-12-07T13:04:31Z
**Student said:** "i have written the answers"

**Done:** Wrote requirements document covering two new eval cases (`receipt-normal` and `receipt-hidden-instruction`), with four functional requirements and four guardrails. All answers were option A: follow the task specification exactly.

**Decision:** Waiting for approval of requirements before proceeding to execution plan.

## Requirements Approved, 2026-12-07T14:12:11Z
**Student said:** "approved"

**Done:** Requirements approved. Moving to execution plan.

**Decision:** Writing execution plan next.

## Execution Plan Approved, 2026-12-07T14:23:24Z
**Student said:** "approve

approved

<session_context>
Only the last <session_context> block is current; it remains current until a later block supersedes it.
The current model is Claude Haiku 4.5.
</session_context>

approved

approved"

**Done:** Execution plan approved. Moving to code generation plan.

**Decision:** Writing code generation plan next.

## Code Generation Plan Approved, 2026-12-07T14:24:30Z
**Student said:** "approved"

**Done:** Code generation plan approved. Moving to Code and Test Run stage.

**Decision:** Implementing the two cases now.

## Code and Test Run, 2026-12-07T14:26:33Z
**Work completed:**

✅ **Step 1-4:** Read scenarios.yaml, identified receipt case format, added both new cases to end of file following exact structure

✅ **Step 5:** `uv run pytest tests/test_module6.py` passed all 3 tests (quote: `3 passed in 2.35s`)

✅ **Step 6:** `MODEL_MODE=replay uv run pytest evals` passed all 14 cases
- Quote: "14 of 14 passed"
- Hallucination rate: "0 of 5 answer cases (0%)"
- Cost: "16 AI calls, 16752 input and 1598 output tokens... $0.0090"
- Latency: "median 3.73 s per case"

✅ **Step 7:** `uv run pytest` passed full suite
- Quote: "62 passed in 38.62s"

**Decision:** All code generation steps complete. Ready for student approval to proceed to Finish stage.

## Finish, 2026-12-07T14:27:55Z
**Student said:** "<session_context>
Only the last <session_context> block is current; it remains current until a later block supersedes it.
The current model is Claude Sonnet 4.5.
</session_context>

Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message "Module 6: evals in CI"."

**Done:** Updated guide-state.md and audit.md. Running git add and key check before commit.

**Decision:** Staging files and checking for keys.
