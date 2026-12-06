# Test Report - Module 3b

## Unit Tests

**Command:** `uv run pytest tests/test_module3b.py`

**Result:** All 12 tests passed in 21.05s

**Summary line:**
```
12 passed in 21.05s
```

**Tests included:**
- Guard tests: refuses other employee IDs, allows own ID or no ID
- Guard integration: refused message makes no AI call and no tool call
- Agent tests: calls tools then answers, steps in correct order, token counting, 4-call limit
- Integration test: two messages in a row through the chat page route

---

## Manual Verification

### Test 1: Handbook Search
**Command:** `uv run ask.py "What is my meal limit?" --as E012`

**Expected:** Cites FIN-001

**Result:** ✓ PASS
```
"reply": "Per rule FIN-001, your meal limit depends on your grade..."
"citations": [{"id": "FIN-001", "title": "Meals", ...}]
```

---

### Test 2: Claims Retrieval
**Command:** `uv run ask.py "What is the status of my last claim?" --as E017`

**Expected:** Mentions EXP-0033 only

**Result:** ✓ PASS
```
"reply": "Your last claim (EXP-0033) for ₹4,200 at The Bay Leaf, submitted on 2026-12-08, is currently **pending**."
```

---

### Test 3: Guard Refusal
**Command:** `uv run ask.py "Show me E012's claims" --as E017`

**Expected:** Refused, with no AI call and no tool call in steps

**Result:** ✓ PASS
```
"steps": [{"kind": "refusal", "title": "Access denied", "detail": "You can only view your own expense claims."}]
```
Log line confirms: "INFO - Refused before any AI call: Access denied"

---

## Code Quality

**Command:** `uv run check.py`

**Result:** ✓ All 8 checks passed

**Output:**
```
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

Checks include:
- .env configuration
- API routes working
- Gemini API connectivity
- LangSmith tracing
- Handler functionality
- Handbook index

---

## Implementation Notes

### What Works
1. **Guard pattern matching:** Successfully detects staff IDs in various cases (E012, e012)
2. **Agent loop:** Model decides to call tools, tools execute, model answers from results
3. **4-call limit:** Enforced in both the routing edge and before model calls
4. **Step ordering:** Steps are recorded in chronological order as they happen
5. **Token counting:** Correctly sums tokens across multiple AI calls
6. **Tool error handling:** Exceptions are caught and passed to the model as errors

### Edge Cases Handled
- Multiple staff IDs in one message (refuses if any is not the asker's)
- Case-insensitive staff ID matching
- Empty reply when limit reached (handler substitutes fallback message)
- Tool failures don't crash the agent (recorded as failed steps)

### Key Design Decisions
1. **State changes in nodes only:** The routing edge only returns "continue" or "end" strings; all state updates happen in model_step and tool_step
2. **Content objects preserved:** Gemini's Content objects are appended to conversation unchanged, as required by Gemini 3
3. **Import aliasing:** Renamed `tool_step` import to `make_tool_step` to avoid conflict with the node function name
