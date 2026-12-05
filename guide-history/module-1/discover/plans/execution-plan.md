# Execution Plan: Module 1

## Overview
Implement `call_gemini()` function in `gemini_client.py` to call Gemini API with retry logic and return accurate token counts.

## Files to Modify

### 1. `gemini_client.py`
**What changes:** Fill in the body of the `call_gemini()` function (currently raises `NotImplementedError`).

**What stays the same:**
- All imports at the top
- `MODEL_NAME` constant
- `GeminiAPIError` class definition
- `@traceable` decorator line above `call_gemini()`
- Function signature: `def call_gemini(message_text: str, system_instruction: str) -> dict:`
- Docstring

**What gets added:**
- Timer to track total duration (start before first attempt)
- Gemini client initialization with API key from environment
- API call with retry decorator
- Token count extraction from response `usage_metadata`
- Return dictionary with reply, usage_metadata, and duration
- Error handling to convert retry failures to `GeminiAPIError`

## Files That Will NOT Change

- `handler.py` - already handles `GeminiAPIError` and formats responses
- `main.py` - server entry point, already works
- `ask.py` - CLI tool, already works
- `check.py` - validation script, already works
- `ui/` - frontend files, already work
- `tests/test_module1.py` - locked test file
- `pyproject.toml` - dependencies already correct
- `.env` - contains keys, never touched by code
- `.gitignore` - already excludes `.env`

## Testing Approach

### Unit Tests
Run `uv run pytest tests/test_module1.py` to verify:
- `test_it_returns_the_answer` - reply text is returned
- `test_it_returns_the_real_token_counts` - token counts from usage_metadata
- `test_it_sends_the_question_and_the_instruction` - correct parameters sent
- `test_it_reports_how_long_the_call_took` - duration is tracked
- `test_a_failure_is_retried` - retries happen on failure
- `test_it_gives_up_after_three_attempts` - exactly 3 attempts, then raises error

### Integration Tests
1. `uv run ask.py "What is FinnacleDesk?" --as E012` - CLI should print reply with real tokens
2. `uv run check.py` - all validation checks should pass
3. Test through chat route with `POST /api/chat` - verify handler receives correct response format

### Manual Tests
1. Start desk with `uv run main.py`, visit http://127.0.0.1:8000, ask questions
2. Turn off Wi-Fi, ask a question, verify friendly error after ~3 seconds
3. Turn Wi-Fi back on, verify normal operation resumes

## What This Plan Does NOT Include

- Multi-turn conversation (Module 3)
- Image handling (future module)
- RAG/retrieval (future module)
- Additional logging beyond existing setup
- Changes to error messages in `handler.py`
- UI modifications
- LangSmith configuration changes (already set up by `@traceable`)

## Implementation Order

1. Add retry decorator to internal helper function
2. Implement timing wrapper around retryable function
3. Extract and map token counts from response
4. Build and return result dictionary
5. Handle retry exhaustion by converting to `GeminiAPIError`
6. Run tests and verify output

## Success Indicators

✅ All 6 tests in `test_module1.py` pass (1 skipped)  
✅ `ask.py` returns real answers with token counts  
✅ `check.py` passes all validations  
✅ Chat page shows answers with timing and tokens  
✅ No API keys in git-staged files
