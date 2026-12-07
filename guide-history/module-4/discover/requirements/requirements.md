# Requirements: Module 4 — Claim Decision in Code

## Goal

Implement `decide_claim()` in `claim_rules.py` to decide whether a confirmed expense claim is approved, refused, or sent for manager review, using three business rules applied in pure Python with no AI, files, database, or clock access.

## Functional Requirements

### FR1: Apply FIN-001 meal limit by grade
Check the claim amount against the meal limit for the employee's grade from the rules dict. If the grade has no limit in the rules, or the amount exceeds the limit, the claim cannot be auto-approved.

**Test:** `test_exactly_at_the_meal_limit_passes` (₹2500 for grade 3 passes), `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval` (₹2501 for grade 3 goes to manager review), `test_the_limit_depends_on_the_grade` (grade 1 and grade 2 have different limits), `test_no_known_limit_for_the_grade_goes_to_the_manager` (empty grade goes to manager review).

### FR2: Apply FIN-003 deadline check
Calculate the age of the claim in calendar days: `today - expense_date`. If the age exceeds `max_age_days` from the rules, refuse the claim with decided_by "FIN-003". Exactly `max_age_days` old passes.

**Test:** `test_thirty_days_old_passes` (30 days passes), `test_thirty_one_days_old_is_refused_by_fin_003` (31 days is refused).

### FR3: Apply FIN-008 duplicate check
Build a set of (normalized_vendor, expense_date) pairs from `earlier_claims` once at the start. Normalize vendors by converting to lowercase and collapsing whitespace. Compare the current claim's vendor and date against this set. If found, refuse the claim with decided_by "FIN-008".

**Test:** `test_a_duplicate_is_refused_by_fin_008` (same vendor and date is refused), `test_same_vendor_on_another_day_is_not_a_duplicate` (same vendor, different date is approved).

### FR4: Decision priority
- If the claim is a duplicate (FR3 fails), refuse with "FIN-008" regardless of other rules.
- Else if past the deadline (FR2 fails), refuse with "FIN-003".
- Else if all three rules pass, approve with "AUTO-001".
- Otherwise (over limit or unknown grade), send to "manager_review" with decided_by "".

**Test:** `test_a_duplicate_wins_over_the_deadline` (duplicate takes precedence over deadline), `test_a_claim_that_passes_all_three_rules_is_approved` (all pass = approved).

### FR5: Return structured result with audit trail
Return a dict with `decision` ("approved", "refused", or "manager_review"), `decided_by` (the rule ID or ""), and `checks` (a list of all three checks in order: FIN-001, FIN-003, FIN-008). Each check records `rule_id`, `name`, `checked` (what was compared, non-empty), and `passed` (boolean).

**Test:** `test_each_check_says_what_was_compared` (every check has a non-empty "checked" field and boolean "passed").

## Guardrails

### G1: Pure function—no side effects
`decide_claim()` must not call any AI, read or write files, access the database, or check the system clock. All inputs arrive as arguments. This makes the function deterministic, testable, and impossible to fool with external data.

**Enforcement:** The function signature accepts only `claim`, `rules`, `earlier_claims`, and `today`. Tests run without any database, API keys, or network access.

### G2: Fail-safe decision logic
Anything not clearly approvable goes to manager review, never to approval. This includes amounts over the limit, grades with no known limit, or any unexpected data. Only claims that pass all three rules can be approved.

**Enforcement:** FR4 specifies "otherwise manager_review". Tests verify that edge cases (no grade, over limit) go to manager review.

### G3: Efficient duplicate detection
Build the duplicate set once from `earlier_claims`, not inside a loop. Each duplicate check is then O(1) lookup, so performance scales with the number of earlier claims.

**Enforcement:** Code review (the code generation plan requires a set built once).

### G4: Date comparison as dates, not strings
Parse `expense_date` strings to `datetime.date` objects and compare those, so "2026-11-09" and "2026-12-09" correctly calculate as 30 days apart, not alphabetically.

**Enforcement:** Code uses `datetime.date` and subtraction to get a `timedelta`. Tests verify 30 vs 31 days.

## Testing

- **Unit tests:** `tests/test_module4.py` (12 tests, locked) covers all three rules, edge cases, decision priority, and the audit trail structure.
- **Integration test:** `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` files a claim and checks it is approved automatically.
- **Regression tests:** `uv run pytest` runs all earlier modules' tests to ensure nothing broke.
- **Code quality:** `uv run check.py` checks formatting, unused imports, and type hints.

## Out of Scope

- Changing any file other than `claim_rules.py`.
- Modifying the locked test file `tests/test_module4.py`.
- Adding extra business rules or guardrails (those belong in `claim_decision.py`, which is already given).
