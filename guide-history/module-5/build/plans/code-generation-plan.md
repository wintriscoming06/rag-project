# Module 5: Code Generation Plan

## Step 1: Import required modules
- [x] Add `import hmac` at the top of `links.py`
- [x] Add `import hashlib` at the top of `links.py`
- [x] Add `import re` at the top of `links.py` for claim ID pattern validation

**Why:** These are the standard library modules needed for HMAC signing and token validation.

## Step 2: Implement `sign()` function
- [x] Encode the payload string to UTF-8 bytes: `payload.encode('utf-8')`
- [x] Create HMAC using SHA256: `hmac.new(key, payload_bytes, hashlib.sha256)`
- [x] Get the hexdigest (lowercase hex): `.hexdigest()`
- [x] Return the 64-character hex string

**Why:** This is the cryptographic foundation. HMAC-SHA256 creates a signature that proves the token wasn't tampered with.

## Step 3: Implement `make_token()` function
- [x] Join the first three parts with dots: `f"{claim_id}.{decision}.{expires_at}"`
- [x] Call `sign()` with this payload and the key
- [x] Append the signature as the fourth part: `f"{payload}.{signature}"`
- [x] Return the complete token

**Why:** This assembles the token in the exact format the system expects: `claim_id.decision.expiry.signature`.

## Step 4: Implement `check_token()` function — Part A: Format validation
- [x] Split the token on dots: `token.split('.')`
- [x] Check if there are exactly 4 parts; if not, return `("invalid", "", "")`
- [x] Extract the four parts: `claim_id, decision, expiry_str, signature = parts`
- [x] Validate claim_id matches pattern `^EXP-\d+$` using regex; if not, return `("invalid", "", "")`
- [x] Validate decision is "approve" or "reject"; if not, return `("invalid", "", "")`
- [x] Validate expiry_str matches `^\d{1,12}$` using regex; if not, return `("invalid", "", "")`
- [x] Validate signature matches `^[0-9a-f]{64}$` using regex; if not, return `("invalid", "", "")`

**Why:** We check the format first because it fails fast on obviously malformed tokens. This happens before the timing-sensitive signature comparison.

## Step 5: Implement `check_token()` function — Part B: Signature verification
- [x] Reconstruct the payload from the first three parts: `f"{claim_id}.{decision}.{expiry_str}"`
- [x] Compute the expected signature: `expected = sign(payload, key)`
- [x] Compare using `hmac.compare_digest(signature, expected)`
- [x] If signatures don't match, return `("invalid", "", "")`

**Why:** Using `hmac.compare_digest()` instead of `==` prevents timing attacks. An attacker can't measure how long the comparison takes to guess the signature byte by byte.

## Step 6: Implement `check_token()` function — Part C: Expiry check
- [x] Convert expiry_str to int: `expires_at = int(expiry_str)`
- [x] Check if `now >= expires_at`; if so, return `("expired", claim_id, decision)`
- [x] Otherwise return `("ok", claim_id, decision)`

**Why:** A token is expired at the exact expiry timestamp (boundary condition from requirements).

## Step 7: Implement `record_decision()` function
- [x] Execute the guarded UPDATE: `cursor = conn.execute("UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'", (new_status, claim_id))`
- [x] Check the row count: `cursor.rowcount`
- [x] Return `True` if rowcount is 1 (first click), `False` otherwise

**Why:** The WHERE clause with `status = 'manager_review'` ensures only waiting claims are updated. The row count tells us if this click was first. SQLite's locking (via `BEGIN IMMEDIATE` in approvals.py) prevents race conditions.

## Step 8: Run tests and verify
- [x] Run `uv run pytest tests/test_module5.py` — all tests must pass
- [x] Run `uv run pytest` — all earlier module tests must still pass
- [x] Run `uv run check.py` — all checks must pass
