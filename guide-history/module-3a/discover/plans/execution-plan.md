# Execution Plan - Module 3a

## Files to change

### 1. `finnacle_mcp_server/server.py`
**What:** Add the `get_my_expense_claims` tool after the existing `search_handbook` tool.

**Why:** This is the MCP server file where all tools are defined. The module prompt says to add the tool here.

**What goes in:**
- An empty Pydantic input model `GetMyExpenseClaimsInput` with no fields
- A function `get_my_expense_claims` decorated with `@mcp.tool()`
- Logic to read the asker from `ctx.request_context.meta`
- Logic to read and filter `data/expense_claims.csv`
- Logic to sort claims by `submitted_on` descending
- Return the claims as a JSON string

## Tests to run

### 1. `uv run pytest tests/test_module3a.py`
Seven tests covering all functional requirements and guardrails. All must pass.

### 2. `uv run tools_check.py --as E017`
Manual check that the tool returns EXP-0033 and nothing else.

### 3. `uv run tools_check.py --as E012`
Manual check that the tool returns E012's two claims in the correct order.

### 4. `uv run check.py`
Linting and type checks. All lines must pass.

## What we will NOT do

- **No changes to the locked test file** `tests/test_module3a.py`
- **No changes to** `mcp_runtime.py`, `handler.py`, or the data files
- **No new dependencies:** We'll use only the standard library's `csv` module and `pathlib.Path`
- **No integration with the chat page yet:** That happens in module 3b when the agent learns to call this tool
- **No authentication logic:** We trust the desk to set `asker_id` correctly; that's outside this module's scope
- **No caching or optimization:** Read the CSV on every call; performance is not a concern for six rows

## Work estimate

**One unit of work:** Add one function and one input model to one file. About 40 lines of code.

