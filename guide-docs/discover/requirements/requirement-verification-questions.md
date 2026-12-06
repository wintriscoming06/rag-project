# Requirement Verification Questions - Module 3a

## Question 1: Empty input enforcement
How should the tool enforce that it has no inputs?
- **A. Use an empty Pydantic model with no fields** (Recommended)
- B. Accept any inputs but ignore them
- C. Check at runtime that the arguments dictionary is empty
- D. Other (please describe)

**Why A:** A Pydantic model with no fields makes the schema explicit to the MCP framework and the AI model. The model will see that this tool accepts no arguments at all.

[Answer]:A


---

## Question 2: Error handling when asker is missing
What should happen when `asker_id` is `None` in the request meta?
- **A. Raise ValueError with a clear message like "asker_id is required"** (Recommended)
- B. Return an empty list of claims
- C. Log a warning and continue with None
- D. Other (please describe)

**Why A:** Security-critical operations must fail loudly when authentication/authorization data is missing. This prevents accidental exposure if the desk forgets to set the asker.

[Answer]:A

---

## Question 3: Date format in the returned claims
The CSV has dates like "2026-12-07". Should the tool transform them?
- **A. Return them as-is from the CSV (YYYY-MM-DD strings)** (Recommended)
- B. Convert to ISO 8601 with time (2026-12-07T00:00:00Z)
- C. Return as Python date objects
- D. Other (please describe)

**Why A:** The CSV already has YYYY-MM-DD format, which the description promises to the model. No transformation needed.

[Answer]:A

---

## Question 4: Amount format in the returned claims
The CSV has amounts like "650" (rupees). Should we format them?
- **A. Return as integers from the CSV** (Recommended)
- B. Return as strings with currency symbol "₹650"
- C. Return as floats for consistency (650.0)
- D. Other (please describe)

**Why A:** The description will tell the model "amounts in rupees," so the model knows the unit. Keep the data type simple.

[Answer]:A

---

## Question 5: Handling unknown employees
What should the tool return for an employee_id that exists in employees.csv but has no claims?
- **A. Return an empty list []** (Recommended)
- B. Raise an error saying no claims found
- C. Return a message object explaining no claims exist
- D. Other (please describe)

**Why A:** No claims is a valid state, not an error. The test expects an empty list for E999.

[Answer]:A

---

## Question 6: CSV file location
Where should the tool read expense_claims.csv from?
- **A. Use Path(__file__).parent / "data" / "expense_claims.csv"** (Recommended)
- B. Read from an absolute path in the project root
- C. Use an environment variable for the path
- D. Other (please describe)

**Why A:** The MCP server runs with `cwd=PROJECT_FOLDER` (from mcp_runtime.py), so relative paths from the server file work reliably.

[Answer]:A

---

## Assumptions

1. **CSV structure is stable:** The columns in expense_claims.csv won't change during this module.

2. **No concurrent writes:** We'll read the CSV file directly without locking, assuming no other process is writing to it.

3. **All dates in CSV are valid:** We won't validate date formats; we trust the CSV data.

4. **All amounts are integers:** The CSV amounts are whole numbers (no decimal places).

5. **Employee IDs are case-sensitive:** "E017" and "e017" are different employees.

6. **UTF-8 encoding:** The CSV files use UTF-8 encoding.

