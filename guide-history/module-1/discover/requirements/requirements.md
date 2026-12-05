# Module 1 Requirements: The Gemini Call

## Goal
Implement `call_gemini(message_text, system_instruction)` to send questions to Google's Gemini API and return answers with accurate token counts and timing. The function must handle temporary API failures gracefully through automatic retries, ensuring FinnacleDesk remains reliable for employees.

## Functional Requirements

### FR1: Gemini API Integration
Call Gemini using `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))` and `client.models.generate_content()` with:
- `model=MODEL_NAME` ("gemini-3.5-flash-lite")
- `contents=message_text` (the employee's question)
- `config=types.GenerateContentConfig(system_instruction=system_instruction)` (FinnacleDesk instructions)

**Test:** `test_it_sends_the_question_and_the_instruction` verifies the model, contents, and system_instruction are passed correctly.

### FR2: Accurate Token Tracking
Return token counts read from Gemini's response `usage_metadata`:
- `input_tokens` ← `prompt_token_count`
- `output_tokens` ← `candidates_token_count`
- `total_tokens` ← `total_token_count`

Never estimate or calculate tokens manually. These numbers determine cost tracking in LangSmith.

**Test:** `test_it_returns_the_real_token_counts` verifies the function returns `{"input_tokens": 12, "output_tokens": 5, "total_tokens": 17}` from the fake Gemini's usage_metadata.

### FR3: Automatic Retry with Exponential Backoff
Retry failed calls automatically, up to 3 attempts total. Use tenacity with:
- `stop_after_attempt(3)` - maximum 3 attempts
- `wait_exponential(multiplier=1, min=1, max=4)` - wait 1 second, then 2 seconds

This gives Gemini time to recover from temporary overload (503 errors) while keeping employee wait time under 5 seconds.

**Test:** `test_a_failure_is_retried` verifies a failed first attempt is followed by a successful second attempt. `test_it_gives_up_after_three_attempts` verifies exactly 3 attempts are made before raising an error.

### FR4: Error Handling
After 3 failed attempts, raise `GeminiAPIError` with a short message like "Failed to reach Gemini after 3 attempts". The existing `handler.py` catches this and shows employees a friendly "having trouble connecting" message.

**Test:** `test_it_gives_up_after_three_attempts` verifies `GeminiAPIError` is raised after 3 failures.

### FR5: Response and Timing
Return a dictionary containing:
- `reply`: Gemini's text response (empty string "" if no text)
- `usage_metadata`: token counts as described in FR2
- `duration`: total seconds elapsed, including all retry attempts and waits

**Test:** `test_it_returns_the_answer` verifies the reply text. `test_it_reports_how_long_the_call_took` verifies duration is a number ≥ 0.

## Guardrails

### G1: API Key Security
The API key must:
- Be read from `.env` via `os.getenv("GEMINI_API_KEY")` only
- Never be printed to console, logs, or written to any file
- Never appear in error messages or stack traces

**Enforcement:** The given code loads `.env` at module level. The function accesses the key only through `os.getenv()`. No logging statements print the key.

**Test:** Manual review confirms no key is logged. The commit key-check command `git grep --cached -lE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` finds no keys in staged files.

### G2: Preserve Tracing
The `@traceable` decorator above `call_gemini()` must remain unchanged. It sends each call to LangSmith with model name, tokens, and cost calculated from the usage_metadata.

**Enforcement:** Only the function body is modified. The decorator line stays exactly as given.

**Test:** Manual review confirms the `@traceable` line is unchanged.

### G3: No Changes to Given Files
The given files (`handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`) and the locked test file (`tests/test_module1.py`) must not be modified.

**Enforcement:** Only `gemini_client.py` is edited.

**Test:** `git diff` shows changes only to `gemini_client.py` (and new files in `guide-docs/`).

## Success Criteria
Module 1 is complete when:
1. `uv run pytest tests/test_module1.py` shows "6 passed, 1 skipped"
2. `uv run ask.py "What is FinnacleDesk?" --as E012` prints a reply with real token counts > 0
3. `uv run check.py` passes every line
4. The chat page at http://127.0.0.1:8000 shows answers with token counts and timing
5. With Wi-Fi off, the desk shows a friendly error message after a few seconds (not a crash)
