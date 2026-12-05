# Requirement Verification Questions

## Question 1: Token Count Source
How should the input, output, and total token counts be determined?

**A.** Count tokens by splitting the text on whitespace  
**B.** Estimate based on character count (1 token ≈ 4 characters)  
**C.** Read from Gemini's response `usage_metadata` (prompt_token_count, candidates_token_count, total_token_count)  
**D.** Use a tokenizer library to count before and after the call

**Recommended: C** - Gemini returns actual token counts in `usage_metadata`. These are the numbers Gemini charges for, so LangSmith must show them exactly, not estimates.

[Answer]:C

---

## Question 2: Retry Behavior
How many times should the function retry when Gemini returns an error, and how long should it wait between attempts?

**A.** Retry indefinitely until success, waiting 1 second each time  
**B.** No retries - fail immediately on first error  
**C.** At most 3 attempts total, with exponential backoff (wait 1 second, then 2 seconds)  
**D.** At most 5 attempts total, with fixed 2-second waits

**Recommended: C** - Three attempts gives Gemini time to recover from temporary overload while keeping employee wait time reasonable (under 5 seconds total). Exponential backoff is the standard pattern for API retries.

[Answer]:C

---

## Question 3: Error After All Retries Fail
What should happen after the third failed attempt?

**A.** Return an empty string as the reply  
**B.** Raise `GeminiAPIError` with a short message like "Failed to reach Gemini after 3 attempts"  
**C.** Log the error and return a hardcoded friendly message  
**D.** Raise the original exception from Gemini

**Recommended: B** - `GeminiAPIError` signals the handler that retries are exhausted. The given `handler.py` already catches this and returns the friendly "having trouble connecting" message to the employee.

[Answer]:B

---

## Question 4: Empty Response Handling
What should the function return if Gemini's response contains no text?

**A.** Return empty string "" as-is  
**B.** Raise an error  
**C.** Return a default message like "No response available"  
**D.** Retry the call

**Recommended: A** - An empty response is valid (though rare). Return it as-is and let the handler decide how to present it.

[Answer]:A

---

## Question 5: Duration Measurement
Should the `duration` field include retry waits, or only the successful call time?

**A.** Only the time of the final successful call  
**B.** Total time including all attempts and waits  
**C.** Only the Gemini API processing time (excluding network)  
**D.** Average time across all attempts

**Recommended: B** - The docstring says "the seconds the call took, including any retries." Employees and LangSmith should see the real end-to-end time.

[Answer]:B

---

## Question 6: API Key Security
How should the API key be accessed and logged?

**A.** Read from `.env` via `os.getenv()`, never printed or logged anywhere  
**B.** Read from `.env` and log it at startup for debugging  
**C.** Pass as a parameter to `call_gemini()`  
**D.** Read from `.env` and store in a module-level variable

**Recommended: A** - Keys must stay in `.env` and never appear in logs, terminal output, or code files. The given code already loads `.env` and uses `os.getenv("GEMINI_API_KEY")`.

[Answer]:A

---
