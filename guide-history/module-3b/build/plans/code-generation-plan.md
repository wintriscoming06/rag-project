# Code Generation Plan - Module 3b

## Implementation Steps

### Part 1: The Guard (guard.py)

- [x] **Step 1.1:** Import `re` module for regex pattern matching
- [x] **Step 1.2:** Define regex pattern to match staff IDs: `[Ee]\d{3}`
- [x] **Step 1.3:** Implement `refusal_for()` function:
  - Find all staff ID matches in the text using `re.findall()`
  - Normalize matches to uppercase for comparison
  - Remove duplicates by converting to a set
  - Check if any normalized ID differs from the asker's ID
  - If yes, return `{"title": "Access denied", "reason": "You can only view your own expense claims."}`
  - If no other employee IDs found, return `None`

### Part 2: The Agent (agent.py)

- [x] **Step 2.1:** Import required modules:
  - `import time` for timing tool calls
  - `from typing import TypedDict` for state type
  - `from langgraph.graph import StateGraph, END` for the graph
  - `from google.genai import types` (already imported)
  - Import helpers from `model_tools`: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`

- [x] **Step 2.2:** Define `AgentState` TypedDict with all state fields:
  - `conversation`: list (Gemini Content objects)
  - `tools`: list (tool declarations)
  - `reply`: str (final answer)
  - `steps`: list (step records)
  - `ai_calls`: int
  - `input_tokens`, `output_tokens`, `total_tokens`: int
  - `tool_results`: list
  - `asker_id`: str
  - `session`: ClientSession

- [x] **Step 2.3:** Implement `model_step` function:
  - Extract conversation and tools from state
  - Call `await call_model(state["conversation"], state["tools"])`
  - Append result["content"] to conversation
  - Add `ai_step(state["ai_calls"] + 1, result)` to steps
  - Increment ai_calls by 1
  - Add tokens from result["usage_metadata"] to counters
  - If result["text"] is not empty, set it as reply
  - Return updated state dict

- [x] **Step 2.4:** Implement `tool_step` function:
  - Get the last item in conversation (the model's response with tool calls)
  - Extract tool_calls from that Content's parts
  - For each tool call:
    - Record start time
    - Try to call `await call_tool(session, call.name, call.args, asker_id)`
    - If exception, store the exception as the result
    - Calculate elapsed time
    - Append `{"name": call.name, "data": result}` to tool_results
    - Append `tool_step(call.name, result, elapsed)` to steps
  - Build the tool reply Content using `tool_reply(calls_and_results)`
  - Append tool reply Content to conversation
  - Return updated state dict

- [x] **Step 2.5:** Implement `route_after_model` conditional edge function:
  - Check if `state["ai_calls"] >= MAX_AI_CALLS`
  - Check if the last Content in conversation has any function_call parts
  - If limit reached or no tool calls requested, return "end"
  - Otherwise return "continue"

- [x] **Step 2.6:** Build the StateGraph:
  - Create `graph = StateGraph(AgentState)`
  - Add nodes: `graph.add_node("model_step", model_step)` and `graph.add_node("tool_step", tool_step)`
  - Set entry point: `graph.set_entry_point("model_step")`
  - Add conditional edge: `graph.add_conditional_edges("model_step", route_after_model, {"continue": "tool_step", "end": END})`
  - Add direct edge: `graph.add_edge("tool_step", "model_step")`
  - Compile: `app = graph.compile()`

- [x] **Step 2.7:** Implement the main `answer()` function:
  - Await `list_tools(session)` to get available tools
  - Build initial state dict with user message in conversation
  - Call `await app.ainvoke(initial_state)`
  - Extract and return only the needed keys: reply, steps, ai_calls, tokens, tool_results

- [x] **Step 2.8:** Verify the implementation compiles without syntax errors

### Part 3: Testing

- [x] **Step 3.1:** Run `uv run pytest tests/test_module3b.py` and check all tests pass
- [x] **Step 3.2:** Run the three manual ask.py commands from success criteria
- [x] **Step 3.3:** Run `uv run check.py` and verify all lines pass
- [x] **Step 3.4:** Test through the chat route with a sample message

## Notes

- **State updates in edges:** Remember that LangGraph ignores state changes made in edge functions. All state modifications must happen in node functions (model_step and tool_step).

- **Content objects:** The model's Content object must be appended to the conversation unchanged. Gemini 3 uses internal signatures in these objects.

- **Error handling:** Tool failures are recorded as exceptions in tool_results, and the model sees them as error responses. The agent continues rather than stopping.

- **Empty replies:** If the agent reaches MAX_AI_CALLS without a final answer, reply will be an empty string, and handler.py will substitute its fallback message.
