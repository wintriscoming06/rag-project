# Code Generation Plan: call_gemini() Implementation

## Implementation Steps

### Step 1: Create the retry-decorated inner function
- [x] Define an inner function `_make_call()` that performs the actual Gemini API call
- [x] Apply tenacity `@retry` decorator with `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`
- [x] Inside `_make_call()`: initialize client with `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Call `client.models.generate_content(model=MODEL_NAME, contents=message_text, config=types.GenerateContentConfig(system_instruction=system_instruction))`
- [x] Return the response object

**Why an inner function:** The retry decorator needs to wrap only the API call itself, not the timing logic. This keeps the duration measurement accurate across all retry attempts.

### Step 2: Add timing around the retryable call
- [x] Record start time with `time.time()` before calling `_make_call()`
- [x] Call `_make_call()` inside a try-except block
- [x] Calculate duration as `time.time() - start_time` after the call completes (success or final failure)

**Why time the whole block:** The duration must include all retry attempts and their waits, as specified in the requirements.

### Step 3: Handle retry exhaustion
- [x] Catch `tenacity.RetryError` (raised when all 3 attempts fail)
- [x] Extract the original exception from the RetryError
- [x] Raise `GeminiAPIError` with a short message like "Failed to reach Gemini after 3 attempts"

**Why convert the exception:** The handler expects `GeminiAPIError` specifically to show the friendly connection error message.

### Step 4: Extract token counts from response
- [x] Access `response.usage_metadata` 
- [x] Read `prompt_token_count`, `candidates_token_count`, `total_token_count`
- [x] Map to dict with keys `input_tokens`, `output_tokens`, `total_tokens`

**Why map the names:** The @traceable decorator and LangSmith expect standardized key names (input_tokens, output_tokens, total_tokens) not Gemini's specific names.

### Step 5: Extract reply text from response
- [x] Access `response.text` to get Gemini's answer
- [x] Handle case where text might be empty: return `""` (empty string), not None

**Why allow empty string:** Some responses may be empty. The handler can deal with that appropriately.

### Step 6: Build and return result dictionary
- [x] Create dict with three keys: `reply`, `usage_metadata`, `duration`
- [x] `reply`: the text from step 5
- [x] `usage_metadata`: the token dict from step 4
- [x] `duration`: the elapsed time from step 2
- [x] Return this dict

**Why this structure:** Tests expect exactly these keys. The handler uses them to build the UI response and LangSmith traces.

## Technical Details

### Tenacity Configuration
```python
@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=1, max=4)
)
```
- First retry: wait 1 second (2^0 × 1 = 1, within min=1, max=4)
- Second retry: wait 2 seconds (2^1 × 1 = 2, within min=1, max=4)
- After 3rd failure: raise RetryError containing the last exception

### Error Flow
1. Gemini call fails (network error, 503, etc.)
2. Tenacity catches exception, waits, retries
3. After 3 attempts, tenacity raises `RetryError`
4. We catch `RetryError` and raise `GeminiAPIError`
5. Handler catches `GeminiAPIError` and shows friendly message

### Response Structure
```python
{
    "reply": "text from Gemini or empty string",
    "usage_metadata": {
        "input_tokens": 12,
        "output_tokens": 5, 
        "total_tokens": 17
    },
    "duration": 1.23  # seconds as float
}
```

## What NOT to Change

- Keep all existing imports
- Keep `MODEL_NAME = "gemini-3.5-flash-lite"`
- Keep `GeminiAPIError` class as-is
- Keep `@traceable(run_type="llm", name="gemini_call", metadata={...})` line exactly as written
- Keep function signature: `def call_gemini(message_text: str, system_instruction: str) -> dict:`
- Keep docstring
- Do NOT add logging of the API key
- Do NOT modify `handler.py` or any other files

## Validation After Implementation

After writing the code, verify:
1. The `@traceable` decorator line is unchanged
2. No API key appears in the code (only `os.getenv("GEMINI_API_KEY")`)
3. The function signature matches the docstring
4. All 6 tests pass when run
5. The timer starts before the first attempt (outside the retry function)
6. RetryError is caught and converted to GeminiAPIError

## Expected Test Results
```
tests/test_module1.py::test_it_returns_the_answer PASSED
tests/test_module1.py::test_it_returns_the_real_token_counts PASSED
tests/test_module1.py::test_it_sends_the_question_and_the_instruction PASSED
tests/test_module1.py::test_it_reports_how_long_the_call_took PASSED
tests/test_module1.py::test_a_failure_is_retried PASSED
tests/test_module1.py::test_it_gives_up_after_three_attempts PASSED
tests/test_module1.py::test_live_gemini_answers SKIPPED (live test)
```
