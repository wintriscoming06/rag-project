"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

import re
from datetime import date


def _normalize_vendor(vendor: str) -> str:
    """Normalize vendor name: lowercase, whitespace collapsed."""
    return re.sub(r"\s+", " ", vendor.strip()).lower()


def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict:
    """Decide one confirmed claim with three rules.

    claim: employee_id, grade (a text such as "3", or "" if unknown), vendor,
           expense_date (YYYY-MM-DD), amount (rupees, a number).
    rules: {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
    earlier_claims: this employee's claims already on file, each with vendor and expense_date.
    today: the course's business date.

    The three rules, in this order:
    - FIN-001 meal limit: amount at or under the limit for the employee's grade passes.
    - FIN-003 deadline: an expense at most max_age_days old passes (30 days passes, 31 fails).
    - FIN-008 duplicate: refused if an earlier claim has the same vendor and date. Vendors match
      ignoring capitals and extra spaces ("Cafe  Aroma" is "CAFE AROMA"). Build a set of
      (vendor, date) pairs from earlier_claims, so each check is one lookup.

    Return {"decision": ..., "decided_by": ..., "checks": [...]}:
    - "refused" with decided_by "FIN-008" if a duplicate, else "FIN-003" if past the deadline;
    - "approved" with decided_by "AUTO-001" only if all three rules pass;
    - otherwise "manager_review" with decided_by "" (for example over the meal limit, or no
      limit known for the grade): anything not clearly fine goes to a person, never to approval.
    Each check is {"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}.
    """
    # Step 2: Build duplicate set once
    duplicate_set = {
        (_normalize_vendor(earlier["vendor"]), earlier["expense_date"])
        for earlier in earlier_claims
    }
    
    # Step 3: Parse expense date and calculate age
    expense_date = date.fromisoformat(claim["expense_date"])
    age_days = (today - expense_date).days
    
    # Step 4: FIN-001 meal limit check
    grade = claim["grade"]
    amount = claim["amount"]
    meal_limits = rules["meal_limit"]
    
    if grade and grade in meal_limits:
        limit = meal_limits[grade]
        fin001_passed = amount <= limit
        fin001_checked = f"₹{amount} against limit ₹{limit} for grade {grade}"
    else:
        fin001_passed = False
        fin001_checked = f"grade '{grade}' has no known meal limit"
    
    fin001_check = {
        "rule_id": "FIN-001",
        "name": "Meal limit for grade",
        "checked": fin001_checked,
        "passed": fin001_passed
    }
    
    # Step 5: FIN-003 deadline check
    max_age_days = rules["max_age_days"]
    fin003_passed = age_days <= max_age_days
    fin003_check = {
        "rule_id": "FIN-003",
        "name": "Expense date within deadline",
        "checked": f"{age_days} days old (expense date {claim['expense_date']}, max {max_age_days} days)",
        "passed": fin003_passed
    }
    
    # Step 6: FIN-008 duplicate check
    claim_key = (_normalize_vendor(claim["vendor"]), claim["expense_date"])
    fin008_passed = claim_key not in duplicate_set
    fin008_check = {
        "rule_id": "FIN-008",
        "name": "No duplicate claim",
        "checked": f"vendor '{claim['vendor']}' on {claim['expense_date']}",
        "passed": fin008_passed
    }
    
    # Step 8: Checks list in order
    checks = [fin001_check, fin003_check, fin008_check]
    
    # Step 7: Decision priority logic
    if not fin008_passed:
        # Duplicate - refuse with FIN-008
        return {"decision": "refused", "decided_by": "FIN-008", "checks": checks}
    elif not fin003_passed:
        # Past deadline - refuse with FIN-003
        return {"decision": "refused", "decided_by": "FIN-003", "checks": checks}
    elif fin001_passed and fin003_passed and fin008_passed:
        # All three pass - approve
        return {"decision": "approved", "decided_by": "AUTO-001", "checks": checks}
    else:
        # Over limit or no grade - manager review
        return {"decision": "manager_review", "decided_by": "", "checks": checks}
