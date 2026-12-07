# Code Generation Plan: Module 4

## Steps

- [x] **Step 1:** Write helper function `_normalize_vendor(vendor: str) -> str` that converts to lowercase and collapses whitespace using `re.sub(r"\s+", " ", vendor.strip()).lower()`

- [x] **Step 2:** Build the duplicate set at the start of `decide_claim()` by iterating `earlier_claims` once and creating a set of `(_normalize_vendor(claim["vendor"]), claim["expense_date"])` tuples

- [x] **Step 3:** Parse `claim["expense_date"]` to `datetime.date` using `datetime.date.fromisoformat()` and calculate age as `(today - expense_date).days`

- [x] **Step 4:** Implement FIN-001 meal limit check:
  - Get `claim["grade"]` and look it up in `rules["meal_limit"]`
  - Compare `claim["amount"]` against the limit if grade exists
  - Build check dict with rule_id="FIN-001", name describing the check, checked showing what was compared, and passed boolean
  - Track whether the check passed

- [x] **Step 5:** Implement FIN-003 deadline check:
  - Compare age in days against `rules["max_age_days"]`
  - Build check dict with rule_id="FIN-003", name, checked showing the dates and age, and passed boolean (passed if age <= max_age_days)
  - Track whether the check passed

- [x] **Step 6:** Implement FIN-008 duplicate check:
  - Normalize the claim's vendor and create tuple `(_normalize_vendor(claim["vendor"]), claim["expense_date"])`
  - Look up in the duplicate set
  - Build check dict with rule_id="FIN-008", name, checked showing vendor and date, and passed boolean (passed if NOT in set)
  - Track whether the check passed

- [x] **Step 7:** Implement decision priority logic:
  - If FIN-008 failed (duplicate): return `{"decision": "refused", "decided_by": "FIN-008", "checks": [...]}`
  - Else if FIN-003 failed (deadline): return `{"decision": "refused", "decided_by": "FIN-003", "checks": [...]}`
  - Else if all three passed: return `{"decision": "approved", "decided_by": "AUTO-001", "checks": [...]}`
  - Otherwise (over limit or no grade): return `{"decision": "manager_review", "decided_by": "", "checks": [...]}`

- [x] **Step 8:** Ensure checks list is always ordered [FIN-001, FIN-003, FIN-008] in the returned dict

- [x] **Step 9:** Remove the `raise NotImplementedError` line

- [x] **Step 10:** Run `uv run pytest tests/test_module4.py` and verify all 12 tests pass

- [x] **Step 11:** Run `uv run pytest` and verify all earlier module tests still pass

- [x] **Step 12:** Run `uv run check.py` and verify no issues

- [x] **Step 13:** Run the integration test: `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` and verify approval

## Implementation Notes

**Why a helper function:** `_normalize_vendor()` is used twice (building the set and checking the claim), so extract it to avoid duplication.

**Why build the set once:** This makes duplicate checking O(1) per claim instead of O(n) where n is the number of earlier claims. Even with 100 earlier claims, each check is instant.

**Why parse dates:** Comparing dates as `datetime.date` objects ensures correct arithmetic (30 days is 30 days, not alphabetical comparison of strings).

**Why check all three rules:** Even if we know the decision after checking duplicates, we still record all three checks in the audit trail so anyone reviewing the claim can see the complete picture.

**Why the priority order:** The docstring and tests specify that duplicates take precedence ("refused if a duplicate, else ... if past the deadline"), so we check the duplicate result first in the decision logic, even though we evaluate all three checks.
