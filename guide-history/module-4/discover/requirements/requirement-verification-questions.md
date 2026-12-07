# Requirement Verification Questions — Module 4

## Question 1: Check order when multiple rules fail
If a claim is both a duplicate AND past the deadline, which decided_by should win?

A. FIN-008 (duplicate check comes last in the docstring order) 
B. FIN-003 (deadline check)  
C. Either one is acceptable  
D. Other (please describe)

**Recommended:** A — The test `test_a_duplicate_wins_over_the_deadline` confirms FIN-008 should take precedence. The docstring says "refused if a duplicate, else ... if past the deadline", which means we check duplicates first in the decision logic, even though the checks list records all three rules in order.

[Answer]: A

---

## Question 2: Vendor normalization details
When comparing vendors for duplicates, should "Cafe  Aroma" match "CAFÉ AROMA" (with an accented É)?

A. Yes, treat accented letters as matching their unaccented versions  
B. No, only normalize case and whitespace, preserve accents  
C. Use Python's default string comparison (accents preserved)  
D. Other (please describe)

**Recommended:** C — The docstring says "ignoring capitals and extra spaces" with no mention of Unicode normalization. Keep it simple: `.lower()` and whitespace cleanup only.

[Answer]: C

---

## Question 3: Date comparison for the deadline
A claim with expense_date "2026-11-09" filed on today "2026-12-09" is exactly 30 days old. The rule says "at most max_age_days old passes". Does 30 days pass or fail?

A. Pass (30 days is at most 30)  
B. Fail (must be under 30, not equal)  
C. Other (please describe)

**Recommended:** A — The test `test_thirty_days_old_passes` and `test_thirty_one_days_old_is_refused_by_fin_003` confirm that exactly 30 days passes, 31 fails. The docstring says "at most" which includes equality.

[Answer]: A

---

## Question 4: Empty or unknown grade
If the grade is an empty string or a grade not in the meal_limit dict (e.g., "4"), what should happen?

A. Refuse the claim  
B. Send to manager_review with decided_by ""  
C. Assume a default limit  
D. Other (please describe)

**Recommended:** B — The docstring says "anything not clearly fine goes to manager_review, never to approval" and the test `test_no_known_limit_for_the_grade_goes_to_the_manager` confirms this. No limit known means we can't approve it, but it's not refused—a person needs to decide.

[Answer]: B

---

## Question 5: What goes in check "checked" field?
Each check needs to record what was compared. How detailed should this be?

A. Just the values: "2600 against 2500"  
B. A complete sentence: "Amount ₹2,600.00 is compared against the meal limit ₹2,500.00 for grade 3"  
C. Enough to understand what was checked: "₹2600 against limit ₹2500 for grade 3"  
D. Other (please describe)

**Recommended:** C — The test `test_each_check_says_what_was_compared` only requires that `check["checked"]` is truthy (non-empty) and that `passed` is a boolean. The existing code in `claim_decision.py` shows a similar style: short, clear statements of what was compared.

[Answer]: C

---

## Assumptions

1. The `expense_date` field in the claim is always a valid YYYY-MM-DD string (the receipt reader and correction flow ensure this).

2. The `amount` field is always a valid number (float or int).

3. The `earlier_claims` list may be empty (new employee, or first claim).

4. The `rules` dict always contains both "meal_limit" (a dict of grade -> amount) and "max_age_days" (an integer).

5. The function should check all three rules and record all three in the checks list, even if an earlier rule fails—this gives a complete audit trail.

6. Vendor comparison is case-insensitive and whitespace-normalized, but no other Unicode normalization (no accent removal, no transliteration).
