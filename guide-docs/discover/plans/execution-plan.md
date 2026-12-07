# Module 5: Execution Plan

## Files to Change

### `links.py` (modify)
Fill in the four empty function implementations:

1. **`sign(payload, key)`** — Compute HMAC-SHA256 and return as hex
2. **`make_token(claim_id, decision, expires_at, key)`** — Assemble the four-part token
3. **`check_token(token, key, now)`** — Validate format, signature, and expiry
4. **`record_decision(conn, claim_id, new_status)`** — Atomic UPDATE with row count check

No other files change.

## Implementation Order

### Step 1: Implement `sign()`
This is the foundation. It takes a string payload and a bytes key, encodes the payload as UTF-8, computes HMAC-SHA256, and returns it as 64 lowercase hex characters using Python's `hmac` and `hashlib` modules.

**Why first:** `make_token()` and `check_token()` both depend on `sign()`.

### Step 2: Implement `make_token()`
Assembles the token by joining `claim_id`, `decision`, and `expires_at` with dots, computing the signature of that payload using `sign()`, and appending it.

**Why second:** This lets us create valid tokens to test with.

### Step 3: Implement `check_token()`
Validates the token in this order:
1. Split on dots and check for exactly 4 parts
2. Validate claim_id matches `EXP-` followed by one or more digits
3. Validate decision is "approve" or "reject"
4. Validate expiry is 1-12 digits
5. Validate signature is exactly 64 lowercase hex characters
6. Reconstruct the payload from the first three parts and verify the signature using `hmac.compare_digest()`
7. Check if the token is expired (`now >= expires_at`)

Returns the appropriate tuple based on validation results.

**Why third:** This completes the cryptographic token system before moving to the database operation.

### Step 4: Implement `record_decision()`
Executes one SQL UPDATE:
```sql
UPDATE claims 
SET status = ?, decided_by = 'manager' 
WHERE claim_id = ? AND status = 'manager_review'
```

Returns `True` if `cursor.rowcount == 1` (first click), `False` otherwise (already decided). Does not commit.

**Why last:** This is independent of the token functions and completes the module.

## Tests to Write

No new test files. The locked tests in `tests/test_module5.py` cover all requirements:
- Signature correctness and uniqueness
- Good tokens work
- Changed tokens fail
- Wrong key fails
- Malformed tokens fail
- Expired tokens fail
- First click records
- Second click returns False
- Non-waiting claims never change

## What We Will Not Do

- Not changing any given files (`approvals.py`, `approval_pages.py`, `tests/test_module5.py`)
- Not adding logging or printing (especially not the key)
- Not adding validation beyond what the docstrings specify
- Not managing transactions (that's `approvals.py`'s job)
- Not creating additional test files (the locked tests are sufficient)
