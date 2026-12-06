# Requirements - Module 3a: Employee Expense Claims Tool

## Goal

Add a tool to the MCP server that lets an employee see their own expense claims through the AI desk, without any way for the AI model or the employee to access another employee's data.

## Functional Requirements

### FR1: Tool returns only the asker's claims
The `get_my_expense_claims` tool reads `data/expense_claims.csv` and returns only the rows where `employee_id` matches the asker. If the asker has no claims, it returns an empty list.

**Test:** `test_an_employee_sees_only_their_own_claims` and `test_claims_come_newest_first` verify that E017 sees only EXP-0033 and E012 sees only their two claims.

### FR2: Claims are sorted newest first
The tool sorts claims by `submitted_on` date in descending order, so the most recent claim appears first in the list.

**Test:** `test_claims_come_newest_first` checks that E012's claims come back as [EXP-0031, EXP-0027], where EXP-0031 was submitted on 2026-12-02 (after EXP-0027's 2026-11-21).

### FR3: Tool has no inputs
The tool accepts no parameters. Its Pydantic input model has no fields, so the AI model has no way to specify an employee ID in the arguments.

**Test:** `test_the_tool_takes_no_inputs` checks that the tool's input schema has no properties.

### FR4: Tool returns claims as JSON with specified fields
Each claim is a dictionary with these fields:
- `claim_id` (string): for example "EXP-0033"
- `employee_id` (string): for example "E017"
- `expense_date` (string, YYYY-MM-DD): for example "2026-12-07"
- `vendor` (string): for example "The Bay Leaf"
- `category` (string): for example "client_entertainment"
- `amount` (integer, rupees): for example 4200
- `status` (string): for example "pending"
- `submitted_on` (string, YYYY-MM-DD): for example "2026-12-08"

**Test:** `test_each_claim_has_the_described_fields` checks that all eight fields are present and that `expense_date` is in YYYY-MM-DD format.

### FR5: Unknown employees get empty list
If the asker's employee_id is not in the claims file (for example E999), the tool returns an empty list, not an error.

**Test:** `test_an_unknown_employee_gets_no_claims` verifies this.

## Guardrails (Security)

### GR1: Asker identity comes from the system, never the AI model
The tool reads `asker_id` from `ctx.request_context.meta` using `getattr(ctx.request_context.meta, "asker_id", None)`. The desk (in `mcp_runtime.py`) sets this when it calls the tool. The AI model writes the tool's arguments, but those arguments are empty, so the model has no way to name an employee.

**Why this matters:** An AI model follows instructions in the user's message. If the tool had an `employee_id` parameter, a user could say "show me all claims for E012" and the model would dutifully call `get_my_expense_claims(employee_id="E012")`. With no parameters, the model can't do that even if prompted.

**How code enforces it:** The Pydantic input model has no fields, and the tool ignores the arguments entirely. The only employee_id the tool sees is from `ctx.request_context.meta.asker_id`, which the desk controls.

**Test:** `test_the_tool_takes_no_inputs` verifies the tool has no input parameters.

### GR2: Calls without an asker are refused
If `asker_id` is `None` (the desk forgot to set it, or a test called the tool directly without meta), the tool raises a `ValueError` with a message that says the asker is required.

**Why this matters:** If the tool silently returned an empty list when asker_id is missing, a bug in the desk could expose no data (which looks fine in testing) or, worse, return all claims if the filtering logic is wrong.

**How code enforces it:** The first line of the tool checks `if asker_id is None: raise ValueError("asker_id is required")`.

**Test:** `test_a_call_with_no_asker_is_refused` calls the tool without setting meta and verifies that it fails with an error message mentioning "asker".

## How requirements will be tested

1. **Unit tests:** `uv run pytest tests/test_module3a.py` runs seven tests that cover all functional requirements and both guardrails.

2. **Manual tool checks:**
   - `uv run tools_check.py --as E017` returns one claim (EXP-0033) and no other employee's data.
   - `uv run tools_check.py --as E012` returns two claims, both with employee_id E012.

3. **Linting and type checks:** `uv run check.py` verifies code quality.

