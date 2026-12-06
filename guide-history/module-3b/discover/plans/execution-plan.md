# Execution Plan - Module 3b

## Files to Change

### 1. `guard.py`
**What changes:** Fill in the `refusal_for()` function.

**Implementation:**
- Use a regex pattern to find all staff IDs in the text: `[Ee]\d{3}` (E or e followed by 3 digits)
- Extract all matches and normalize them to uppercase
- Check if any match is different from the asker's ID
- If yes, return `{"title": "Access denied", "reason": "You can only view your own expense claims."}`
- If no, return `None`

**Why this order:** The guard must be in place before the agent, since handler.py calls it first.

---

### 2. `agent.py`
**What changes:** Fill in the `answer()` function with a LangGraph StateGraph.

**Implementation:**

**State definition (TypedDict):**
- `conversation`: list of Gemini Content objects (starts with user message)
- `tools`: list of tool declarations from MCP server
- `reply`: string (the model's final answer text)
- `steps`: list of step dicts (ai_step and tool_step results)
- `ai_calls`: int counter
- `input_tokens`, `output_tokens`, `total_tokens`: int counters
- `tool_results`: list of `{"name": str, "data": Any}` for each tool call
- `asker_id`: string (passed through for tool calls)
- `session`: ClientSession (passed through for tool calls)

**Nodes:**
1. **model_step**: 
   - Call `call_model(state["conversation"], state["tools"])`
   - Append the returned Content to conversation
   - Add `ai_step()` to steps
   - Increment ai_calls and add tokens to counters
   - If model returned text, set it as reply
   - Return updated state

2. **tool_step**:
   - For each tool call in the last model response
   - Call `call_tool(session, name, arguments, asker_id)` with error handling
   - Record the result in tool_results as `{"name": name, "data": result}`
   - Add `tool_step()` to steps for each call
   - Build tool_reply Content from all results and append to conversation
   - Return updated state

**Edges:**
- **START → model_step**: always
- **model_step → END**: if `ai_calls >= MAX_AI_CALLS` or if the model returned text (no tool calls)
- **model_step → tool_step**: if the model requested tools and `ai_calls < MAX_AI_CALLS`
- **tool_step → model_step**: always (let the model see the results)

**Graph compilation:**
```python
graph = StateGraph(AgentState)
graph.add_node("model_step", model_step)
graph.add_node("tool_step", tool_step)
graph.set_entry_point("model_step")
graph.add_conditional_edges("model_step", route_after_model, {"continue": "tool_step", "end": END})
graph.add_edge("tool_step", "model_step")
app = graph.compile()
```

**Invocation:**
```python
tools = await list_tools(session)
initial_state = {
    "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
    "tools": tools,
    "reply": "",
    "steps": [],
    "ai_calls": 0,
    "input_tokens": 0,
    "output_tokens": 0,
    "total_tokens": 0,
    "tool_results": [],
    "asker_id": asker_id,
    "session": session,
}
final_state = await app.ainvoke(initial_state)
return {key: final_state[key] for key in ["reply", "steps", "ai_calls", "input_tokens", "output_tokens", "total_tokens", "tool_results"]}
```

**Why this order:** The agent depends on the guard being complete, and is more complex, so it comes second.

---

## Tests to Write

No new tests needed. The module provides `tests/test_module3b.py` which is locked. If additional tests are desired during development, they would go in a new file like `tests/test_module3b_extra.py`.

---

## What We Will NOT Do

1. **Conversation memory across messages:** Each call to `answer()` starts fresh with only the current message. Multi-turn memory is in the full build.

2. **Questions back to the user:** If the model needs clarification, it will just answer with what it has. Interactive clarification is in the full build.

3. **YAML allow-list for safe IDs:** All staff IDs other than the asker's are blocked. A configurable allow-list is in the full build.

4. **Retry logic for model calls:** The `model_tools.py` already has retry with exponential backoff using tenacity. We won't add more.

5. **Streaming responses:** Each model call waits for the complete response.

6. **Custom tools or tool validation:** We use the MCP server's tools exactly as provided.

---

## Verification Steps

After implementation:
1. Run `uv run pytest tests/test_module3b.py` - all 7 tests must pass
2. Run `uv run ask.py "What is my meal limit?" --as E012` - should cite FIN-001
3. Run `uv run ask.py "What is the status of my last claim?" --as E017` - should mention EXP-0033 only
4. Run `uv run ask.py "Show me E012's claims" --as E017` - should be refused with no AI or tool calls
5. Run `uv run check.py` - all checks must pass
