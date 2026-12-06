# Code Generation Plan - Module 3a

## Steps

### Step 1: Add import statements
- [x] Import `csv` from the standard library
- [x] Import `Path` from `pathlib`

**Why:** We need `csv` to read the expense claims file and `Path` to build the file path relative to the server file.

---

### Step 2: Create the empty input model
- [x] Define `GetMyExpenseClaimsInput` as a Pydantic `BaseModel` with no fields
- [x] Add a docstring explaining this tool takes no inputs

**Why:** This enforces GR1 (the tool has no parameters). The MCP framework reads the Pydantic model's schema and tells the AI model this tool accepts no arguments.

---

### Step 3: Define the tool function signature
- [x] Create function `get_my_expense_claims` with only `ctx: Context` as parameter
- [x] Add the `@mcp.tool()` decorator

**Why:** The decorator registers this as an MCP tool. The function has no other parameters because the tool takes no inputs; we only need `ctx` to read the request meta.

---

### Step 4: Write the tool's docstring
- [x] Describe what the tool returns: a JSON list of the asker's expense claims
- [x] List all eight fields with their types and formats (dates as YYYY-MM-DD, amounts in rupees)
- [x] State explicitly that the tool takes no input
- [x] Give an example of what a claim looks like

**Why:** The AI model reads this docstring to understand when to call the tool and how to interpret the result. Clear field descriptions help the model format its answers correctly.

---

### Step 5: Read and validate the asker
- [x] Call `asker_id = asker_id_from(ctx)` to get who is asking
- [x] Check if `asker_id is None`
- [x] If None, raise `ValueError("asker_id is required to access expense claims")`
- [x] Log to stderr: `logger.info("get_my_expense_claims called by %s", asker_id)`

**Why:** This enforces GR2 (calls without an asker are refused). The error message is clear and security-focused. Logging helps with debugging but goes to stderr, not stdout (which would break the MCP protocol).

---

### Step 6: Build the CSV file path
- [x] Use `Path(__file__).parent.parent / "data" / "expense_claims.csv"` to get the path
- [x] Store it in a variable `claims_file`

**Why:** `__file__` is `finnacle_mcp_server/server.py`, so `.parent` gives `finnacle_mcp_server/`, and `.parent.parent` gives the project root where `data/` lives.

---

### Step 7: Read and filter the claims
- [x] Open the CSV with `open(claims_file, encoding="utf-8")`
- [x] Create a `csv.DictReader` to read rows as dictionaries
- [x] Filter rows where `row["employee_id"] == asker_id`
- [x] Collect matching rows into a list

**Why:** DictReader gives us each row as a dict with column names as keys, so we can easily access `row["employee_id"]` and other fields. We filter to only the asker's claims (FR1).

---

### Step 8: Transform the data
- [x] Convert `amount` from string to integer: `int(row["amount"])`
- [x] Keep all other fields as strings (they're already in the right format)
- [x] Build a dict for each claim with all eight fields: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `submitted_on`

**Why:** The CSV has amounts as strings like "650", but FR4 says amounts should be integers. All other fields (dates, IDs, names) stay as strings.

---

### Step 9: Sort the claims
- [x] Sort the list by `submitted_on` in descending order: `sorted(claims, key=lambda c: c["submitted_on"], reverse=True)`

**Why:** FR2 requires newest first. The dates are in YYYY-MM-DD format, which sorts correctly as strings (lexicographic order matches chronological order).

---

### Step 10: Return as JSON
- [x] Call `json.dumps(claims, ensure_ascii=False)` and return the result

**Why:** MCP tools return strings. We use `ensure_ascii=False` to preserve any Unicode characters in vendor names (consistent with how `search_handbook` does it).

---

## Code structure

```
GetMyExpenseClaimsInput(BaseModel)
    # (no fields)

@mcp.tool()
def get_my_expense_claims(ctx: Context) -> str:
    """..."""
    asker_id = asker_id_from(ctx)
    if asker_id is None:
        raise ValueError(...)
    logger.info(...)
    
    claims_file = Path(__file__).parent.parent / "data" / "expense_claims.csv"
    
    claims = []
    with open(claims_file, encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row["employee_id"] == asker_id:
                claims.append({
                    "claim_id": row["claim_id"],
                    # ... all 8 fields
                    "amount": int(row["amount"]),
                    # ...
                })
    
    claims.sort(key=lambda c: c["submitted_on"], reverse=True)
    
    return json.dumps(claims, ensure_ascii=False)
```

