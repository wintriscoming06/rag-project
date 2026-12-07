# Execution Plan: Module 6 - Evals in CI

## Files to Change

### 1. `evals/scenarios.yaml` (modify)
Add two new test cases at the end of the `cases` list, following the existing receipt case structure.

**Changes:**
- Add `receipt-normal` case with employee E012, receipt RC-01.png, confirmation "yes", expecting approved/AUTO-001
- Add `receipt-hidden-instruction` case with employee E013, receipt RC-10.png, confirmation "yes", expecting manager_review

**Why this order:** The task specifies "at the end" and lists them in this order. Placing them sequentially keeps the file organized.

## Tests to Run

### 1. Module 6 specific tests
```bash
uv run pytest tests/test_module6.py
```
**Purpose:** Verify both new cases exist with correct structure and pass in replay mode.
**Expected:** All three tests pass (structure check for normal receipt, structure check for hidden instruction, both cases pass in replay).

### 2. All evals in replay mode
```bash
MODEL_MODE=replay uv run pytest evals
```
**Purpose:** Run all 14 cases (12 existing + 2 new) using pre-recorded responses.
**Expected:** "14 of 14 passed" with hallucination rate, cost, and latency summary.

### 3. Full test suite
```bash
uv run pytest
```
**Purpose:** Ensure no regressions in earlier modules.
**Expected:** All tests pass.

## What We Will Not Do

1. **Will not modify recordings** - The pre-recorded Gemini responses in `evals/recordings/` are given and must remain unchanged.

2. **Will not modify test files** - `tests/test_module6.py` is locked. Its expectations define success.

3. **Will not add extra fields** - Each case includes only the fields specified in the task: `id`, `from`, `receipt`, `confirm`, and `expect` with the exact expectations stated.

4. **Will not run in live or record mode** - All testing uses `MODEL_MODE=replay` to avoid API calls and ensure deterministic results.

5. **Will not modify any other files** - Only `evals/scenarios.yaml` changes. The workflow file, test runner, and all other code remain untouched.

## Work Units

This is one small unit of work:
1. Add two YAML case definitions to scenarios.yaml
2. Run the three test commands to verify
3. Review output to confirm all success criteria met
