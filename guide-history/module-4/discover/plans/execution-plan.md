# Execution Plan: Module 4

## Files to Change

### 1. `claim_rules.py`
**What:** Fill in the `decide_claim()` function body (currently raises `NotImplementedError`).

**Why:** This is the only deliverable for Module 4. The function signature and docstring are already given and correct.

**Changes:**
- Build a set of (normalized_vendor, date) pairs from `earlier_claims` for duplicate detection
- Check FIN-001: compare claim amount against the meal limit for the employee's grade
- Check FIN-003: calculate claim age in days and compare against `max_age_days`
- Check FIN-008: look up (normalized_vendor, expense_date) in the duplicate set
- Apply decision priority: duplicate → refuse FIN-008; late → refuse FIN-003; all pass → approve AUTO-001; otherwise → manager_review
- Build and return the result dict with decision, decided_by, and checks list

## Tests to Run

### Unit tests
`uv run pytest tests/test_module4.py` — 12 locked tests covering:
- All three rules individually
- Edge cases (exactly at limit, exactly 30 days, no grade)
- Decision priority (duplicate wins over deadline)
- Audit trail structure (checks list with rule_id, name, checked, passed)

### Integration test
1. `uv run ask.py --receipt receipts/RC-14.png --as E012` — read and show receipt
2. `uv run ask.py "Yes, file it" --as E012` — file the claim, expect "Approved automatically (AUTO-001)"

### Regression tests
`uv run pytest` — all tests from earlier modules still pass

### Code quality
`uv run check.py` — formatting, imports, type hints

## What We Will NOT Do

- Change any file other than `claim_rules.py`
- Modify the locked test file `tests/test_module4.py`
- Add new business rules or validation beyond the three specified rules
- Create extra test files (the given tests are comprehensive)
- Modify `claim_decision.py` or any other given files

## Unit of Work

This is one small unit: implement `decide_claim()` with the three rules, then verify with all four test commands.
