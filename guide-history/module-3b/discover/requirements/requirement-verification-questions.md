# Requirement Verification Questions - Module 3b

## Questions

### 1. Staff ID format and matching
The guard needs to detect staff IDs like E012 or e012. Should it:
- **A. Match exactly E followed by 3 digits (case-insensitive)** ✓ Recommended
- B. Also catch variations like "employee 012" or "staff 012"
- C. Only match uppercase format E012
- D. Other (please describe)

**Reason:** The test cases show E012 and e012 specifically. Option A is simplest and covers what the tests require.

[Answer]:A

---

### 2. When multiple staff IDs appear
If a message says "Compare E012 and E013" where E013 is the asker:
- **A. Refuse because it names E012 (another employee)** ✓ Recommended
- B. Allow because it also names the asker's own ID
- C. Allow if the asker's ID is mentioned anywhere
- D. Other (please describe)

**Reason:** The security rule is about preventing access to others' data. Even mentioning another ID should trigger the guard.

[Answer]:A

---

### 3. Refusal message tone
The refusal message should be:
- **A. Brief and professional: "You can only view your own expense claims."** ✓ Recommended
- B. Detailed with security explanation
- C. Apologetic with alternatives offered
- D. Other (please describe)

**Reason:** A help desk should be clear but not explain the security model in detail to users.

[Answer]:A

---

### 4. Agent loop termination
When the agent reaches 4 AI calls without a final answer:
- **A. Return empty reply (""), let handler.py substitute the Finance team message** ✓ Recommended
- B. Return a custom "too complex" message
- C. Return the last partial answer the model gave
- D. Other (please describe)

**Reason:** The handler already has fallback logic for empty replies. The agent should just stop cleanly.

[Answer]:A

---

### 5. Tool call failures
If a tool call fails (throws an exception):
- **A. Record it as a failed tool step, let the model see the error and continue** ✓ Recommended
- B. Stop the agent immediately with an error
- C. Skip recording the failure and try the next step
- D. Other (please describe)

**Reason:** The model might be able to work around a tool failure or explain it. The model_tools.py helpers already handle errors gracefully.

[Answer]:A

---

### 6. Edge routing logic
After a tool call completes:
- **A. Always route back to the model step (the model decides when it's done)** ✓ Recommended
- B. Check if we have enough information to answer, then decide
- C. Route to a separate "should_continue" node
- D. Other (please describe)

**Reason:** The model is in control of the conversation flow. It will return text instead of tool calls when it has an answer.

[Answer]:A

---

## Assumptions

1. **Staff ID format:** The pattern E followed by exactly 3 digits (like E012, E017) is the only format we need to detect, case-insensitive.

2. **Refusal happens first:** The guard runs before any MCP session is opened, so we don't need to worry about cleaning up resources on refusal.

3. **State structure:** The LangGraph state will be a TypedDict with keys for the conversation (list of Content), tools, reply text, steps list, counters, and tool results.

4. **Tool results format:** Each tool result needs to store {"name": str, "data": Any} to support the citations logic in handler.py.

5. **Model behavior:** The fake model in tests behaves like the real Gemini - it returns Content objects that must be appended to the conversation unchanged.

6. **No streaming:** The model calls are not streaming; each call waits for a complete response.
