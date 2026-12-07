# Module 5: Requirements — Signed Links and First Click Wins

## Goal

Implement four functions in `links.py` that allow managers to approve or reject expense claims through secure, signed links. The links cannot be forged, and only the first decision is recorded even if two clicks arrive simultaneously.

## Functional Requirements

### FR1: HMAC-SHA256 Signature Generation
`sign(payload, key)` computes an HMAC-SHA256 signature and returns it as 64 lowercase hexadecimal characters.

- The payload string is encoded as UTF-8 bytes before signing
- The signature uses Python's `hmac` and `hashlib` modules
- Output is exactly 64 characters, all in the range 0-9 and a-f

**Test:** `test_the_signature_is_hmac_sha256_in_hex` verifies the exact signature for a known payload, confirms different inputs produce different signatures, and checks that all characters are valid lowercase hex.

### FR2: Token Creation
`make_token(claim_id, decision, expires_at, key)` assembles a signed token in the format: `claim_id.decision.expires_at.signature`

- The signature covers exactly the first three parts joined by dots: `claim_id.decision.expires_at`
- The token has exactly three dots (four parts total)
- Uses `sign()` to generate the signature

**Test:** `test_a_good_link_works` creates a token and verifies its structure and that it passes validation.

### FR3: Token Verification
`check_token(token, key, now)` validates a token and returns `(outcome, claim_id, decision)` where outcome is "ok", "invalid", or "expired".

Returns "invalid" and empty strings for claim_id and decision when:
- The token doesn't have exactly three dots (four parts)
- The claim_id doesn't match the pattern `EXP-` followed by one or more digits
- The decision is not "approve" or "reject"
- The expiry is not 1-12 digits
- The signature is not exactly 64 lowercase hexadecimal characters
- The signature doesn't match (compared using `hmac.compare_digest`, never `==`)

Returns "expired" (with the claim_id and decision) when:
- The token is well-formed and correctly signed, but `now >= expires_at`

Returns "ok" (with the claim_id and decision) when:
- The token is well-formed, correctly signed, and `now < expires_at`

**Test:** Multiple tests verify that changed characters are refused (`test_a_changed_letter_is_refused`), wrong keys are refused (`test_a_link_signed_with_another_key_is_refused`), malformed tokens are refused (`test_a_badly_formed_token_is_refused`), and expired tokens are detected (`test_an_expired_link_is_refused`).

### FR4: Atomic Decision Recording
`record_decision(conn, claim_id, new_status)` updates the claim's status only if it's still waiting, and returns `True` if this was the first click, `False` otherwise.

- Uses one SQL UPDATE statement with a WHERE clause: `WHERE claim_id = ? AND status = 'manager_review'`
- Sets `status` to `new_status` and `decided_by` to 'manager'
- Checks the row count: 1 means first click (return True), 0 means already decided (return False)
- Does not commit the transaction (the caller in `approvals.py` manages the transaction)

**Test:** `test_the_first_click_records_the_decision` verifies the first click updates the database, `test_a_second_click_changes_nothing` confirms a second click returns False and doesn't change the status, and `test_a_claim_that_is_not_waiting_is_never_changed` ensures claims in other states are never modified.

## Guardrails

### G1: Timing-Safe Signature Comparison
Signatures must be compared using `hmac.compare_digest()`, never with `==`. This prevents timing attacks where an attacker measures how long the comparison takes to guess the signature byte by byte.

**Enforcement:** Code review of `check_token()` implementation. The checklist requires this explicitly.

### G2: Race-Free Decision Recording
Two simultaneous clicks must not both record a decision. The first click wins, the second changes nothing.

**Enforcement:** A single guarded UPDATE statement with `status = 'manager_review'` in the WHERE clause. The database's row-level locking (with `BEGIN IMMEDIATE` in `approvals.py`) ensures only one UPDATE can match the condition. No separate read-then-write logic.

**Test:** While `test_a_second_click_changes_nothing` runs sequentially, it verifies the logic that prevents double-recording.

### G3: Secret Key Protection
The secret key in `data/approval.key` must never be printed, logged, or committed to version control.

**Enforcement:** 
- Code review: none of the four functions print or log the key
- `data/approval.key` is already in `.gitignore`
- Pre-commit check at Finish stage: `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` must find nothing, and `git check-ignore data/approval.key` must print the filename

### G4: Scope Limitation
Only `links.py` changes. The given files (`approvals.py`, `approval_pages.py`, `tests/test_module5.py`) remain unchanged.

**Enforcement:** Code review and execution plan review. The checklist confirms only `links.py` is modified.

## Success Criteria

The module is complete when:
1. `uv run pytest tests/test_module5.py` passes all tests
2. `uv run pytest` passes all tests from earlier modules
3. `uv run approvals.py list` shows a waiting claim with Approve and Reject links
4. `uv run approvals.py decide "<approve link>"` prints "Decision recorded: approved", and repeating it prints "Decision already recorded"
5. `uv run check.py` passes every line
