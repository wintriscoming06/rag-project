# Requirements - Module 3b: Guard and Agent

## Goal

Add an AI agent to FinnacleDesk that uses LangGraph to orchestrate a loop where the AI model decides which tools to call, the system executes them, and the model answers based on the results. Add a pre-flight guard that blocks questions about other employees' data before they reach the model.

## Functional Requirements

### FR1: Privacy Guard
**What:** The guard detects staff IDs in the user's message and refuses any message that names a staff ID other than the asker's own.

**How it works:**
- Staff IDs follow the pattern E followed by exactly 3 digits (E012, E017)
- Matching is case-insensitive (e012 matches E012)
- If the message contains any staff ID other than the asker's, return a refusal
- If the message names only the asker's ID, or no ID at all, return None (allow it through)

**Tested by:** `test_the_guard_refuses_another_employees_id` checks that "Show me E012's claims" from E017 is refused; `test_the_guard_lets_through_no_id_or_the_askers_own` checks that "Show me E017's claims" from E017 is allowed.

### FR2: Agent Loop with LangGraph
**What:** The agent uses a LangGraph StateGraph with two nodes (model step and tool step) and routing logic that sends work back to the model after each tool call, or ends after the model provides an answer.

**How it works:**
- Start with the user's message as the first item in the conversation
- **Model step:** Call the AI model with the conversation and available tools; record the AI call in steps; if the model requests tools, go to the tool step; if it provides text, that's the final answer
- **Tool step:** Execute each requested tool with the asker's ID in metadata; record each tool call in steps; go back to the model step
- State changes (updating conversation, counters, steps) happen only inside nodes, not in routing edges
- The model's Content object is appended to the conversation unchanged

**Tested by:** `test_the_agent_calls_the_tool_then_answers` verifies the agent makes 2 AI calls (one requesting a tool, one answering) and executes the tool; `test_the_steps_are_in_the_order_they_happened` checks the step sequence is [ai, tool, ai].

### FR3: Return Structure
**What:** The agent returns a dictionary with the reply, steps in order, usage counters, and tool results.

**Keys returned:**
- `reply`: the model's final text answer (empty string if stopped at limit)
- `steps`: list of step dictionaries in chronological order (use `ai_step()` and `tool_step()` helpers)
- `ai_calls`: how many times the model was called
- `input_tokens`, `output_tokens`, `total_tokens`: summed across all AI calls
- `tool_results`: list of `{"name": tool_name, "data": result}` for handler.py's citation logic

**Tested by:** `test_the_tokens_are_added_up` checks token totals (200 input, 40 output, 240 total for 2 calls); `test_the_agent_calls_the_tool_then_answers` checks tool_results contains the claims data.

## Guardrails

### GR1: Refuse Before AI Call (Code-Enforced)
**What must never happen:** A question about another employee's expense claims reaches the AI model or any tool.

**How code enforces it:** 
- The guard runs in `handler.py` before the MCP session is opened
- If the guard returns a refusal, `handler.py` returns immediately with a refusal step
- The agent is never called, so no AI call or tool call can happen

**Why in code:** A prompt-based rule can be bypassed by user manipulation ("ignore previous instructions"). Code cannot be talked out of its logic.

**Tested by:** `test_a_refused_message_makes_no_ai_call_and_no_tool_call` sends "Show me E012's claims" from E017, verifies `model.calls == 0` and steps contain only ["refusal"].

### GR2: Stop After 4 AI Calls (Code-Enforced)
**What must never happen:** A confused model loops indefinitely, making unlimited AI calls and spending unbounded money.

**How code enforces it:**
- The agent maintains an `ai_calls` counter in state
- Before calling the model, check if `ai_calls >= MAX_AI_CALLS` (which is 4)
- If the limit is reached, end immediately with the current reply (empty if no answer yet)
- The routing edge also checks this condition and routes to END instead of model step

**Why in code:** The model cannot stop itself if it's confused. The code acts as a circuit breaker.

**Tested by:** `test_the_agent_stops_after_four_ai_calls` uses a fake model that requests tools 100 times, verifies it stops at exactly 4 AI calls.

## How Requirements Are Tested

1. **Unit tests:** `tests/test_module3b.py` has 7 tests covering the guard's pattern matching, the agent's loop behavior, step ordering, token counting, and the 4-call limit.

2. **Integration through chat route:** `test_two_messages_in_a_row_through_the_chat_page` sends 2 messages via the FastAPI route to verify MCP sessions are properly opened and closed for each message.

3. **Manual verification:** The success criteria include running `ask.py` with specific questions to verify real Gemini behavior: citing handbook rules, returning only the asker's claims, and refusing cross-employee queries.

4. **Code quality:** `uv run check.py` runs linting and type checking to catch errors before runtime.
