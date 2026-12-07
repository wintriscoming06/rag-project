# Module 5: Requirements Verification Questions

## Question 1: Token expiry boundary condition
When checking if a token is expired, should a token whose expiry timestamp equals `now` be considered expired or still valid?

**A.** Expired (the token becomes invalid at the exact expiry time)  
**B.** Still valid (the token becomes invalid only after the expiry time)  
**C.** Either is acceptable as long as it's consistent  
**D.** Other (please describe)

**Recommended:** A — The docstring says "now is at or after the expiry", and the test `test_an_expired_link_is_refused` confirms this by checking `check_token(make_token("EXP-0035", "reject", NOW, KEY), KEY, NOW)[0] == "expired"`. When `now` equals the expiry, the token should be expired.

[Answer]: A

## Question 2: Token validation order
In what order should `check_token()` validate the token? Should it check the signature first, or the form/format first?

**A.** Check format first (claim ID pattern, decision validity, expiry digits, signature length), then verify the signature  
**B.** Verify the signature first, then check the format  
**C.** Check both simultaneously  
**D.** Other (please describe)

**Recommended:** A — Checking the format first is more efficient (fails fast on obviously bad input) and doesn't reveal timing information about the signature comparison since we reject before comparing.

[Answer]: A

## Question 3: Claim ID pattern strictness
The docstring says claim IDs "look like EXP-0035". Should `check_token()` enforce this exact pattern (uppercase EXP, hyphen, digits)?

**A.** Yes, enforce the pattern strictly (EXP-DDDD where D is a digit)  
**B.** No, accept any claim_id as long as the token has the right structure  
**C.** Accept EXP- followed by one or more digits (flexible digit count)  
**D.** Other (please describe)

**Recommended:** C — The docstring says "look like EXP-0035" which suggests the pattern but doesn't specify exact digit count. The test uses "EXP-0035" and "EXP-0036", both with 4 digits, but accepts the pattern flexibly. The actual claim_id validation should be in approvals.py, not in the low-level token functions.

[Answer]: C

## Question 4: Signature case sensitivity
Should the signature comparison accept both uppercase and lowercase hexadecimal characters, or only lowercase?

**A.** Only lowercase (as specified in the docstring)  
**B.** Both lowercase and uppercase  
**C.** Only uppercase  
**D.** Other (please describe)

**Recommended:** A — The docstring for `sign()` explicitly says "64 lower-case hexadecimal characters", and the test checks that all characters are in "0123456789abcdef".

[Answer]: A

## Assumptions

1. **HMAC encoding**: The payload string will be encoded to UTF-8 bytes before computing the HMAC, as specified in the `sign()` docstring.

2. **Record decision atomicity**: The `record_decision()` function relies on SQLite's row-level locking when using `BEGIN IMMEDIATE` (which `approvals.py` uses) to ensure the WHERE clause check and UPDATE happen atomically.

3. **No validation of new_status**: The `record_decision()` function doesn't validate the `new_status` parameter (whether it's "approved" or "rejected") because `approvals.py` already maps "approve"/"reject" decisions to the correct status values.

4. **Empty string returns for invalid tokens**: When `check_token()` returns "invalid", it returns empty strings for both claim_id and decision, as confirmed by the test expectations.

5. **No connection management in record_decision**: The function doesn't create, close, or manage the database connection lifecycle — it only executes one UPDATE statement on the provided connection.
