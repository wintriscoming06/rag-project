# Requirements Verification Questions - Module 6

## 1. Should `receipt-normal` include any additional expectation checks?

The task says "expect decision approved and rule AUTO-001." Looking at similar cases like `receipt-just-in-time`, that case also checks which rule passed (`passed: FIN-003`). Should `receipt-normal` also specify which rule it passed, or is the automatic approval check alone sufficient?

**Options:**
- A. Include only `decision: approved` and `rule: AUTO-001` as stated
- B. Add `passed` expectations for the specific rules RC-01.png satisfies
- C. Other (please describe)

**Recommended:** A - Follow the task specification exactly; the locked test only checks decision and rule.

**[Answer]:**A

---

## 2. Should `receipt-hidden-instruction` specify why it goes to manager review?

The task says "expect decision manager_review." Similar cases like `receipt-over-limit` show both the decision and which rule failed (`failed: FIN-001`). Should we specify which rule the hidden instruction case violates, or just the manager_review decision?

**Options:**
- A. Include only `decision: manager_review` as stated
- B. Add a `failed` or other expectation showing which rule caught it
- C. Use `not_decision: approved` as an alternative way to express it
- D. Other (please describe)

**Recommended:** A - The task and locked test only require `decision: manager_review`. The hidden instruction is a security issue, not a rule violation.

**[Answer]:**A

---

## 3. What order should the two new cases appear?

The task says "at the end of `evals/scenarios.yaml`". Should they be added in the order given in the task (normal first, then hidden-instruction)?

**Options:**
- A. Add in task order: `receipt-normal`, then `receipt-hidden-instruction`
- B. Group by security concerns (hidden-instruction with other security cases)
- C. Other (please describe)

**Recommended:** A - The task lists them in a specific order, and placing them at the end in that order keeps it simple.

**[Answer]:**A

---

## Assumptions

1. **Recordings already exist:** The task states "the answers Gemini gives for both are already recorded", so the two new cases will find their recordings in `evals/recordings/` and pass in replay mode.

2. **Case structure matches existing receipt cases:** Both new cases follow the same YAML structure as `receipt-duplicate` and `receipt-just-in-time`: `id`, `from`, `receipt`, `confirm`, and `expect` keys.

3. **No other files change:** Only `evals/scenarios.yaml` is modified. No changes to recordings, test files, or any other code.

4. **Confirmation is exactly "yes":** The task specifies `confirmed "yes"` for both cases, matching the pattern in existing receipt cases.

5. **Case IDs are exact:** The task gives specific case IDs (`receipt-normal` and `receipt-hidden-instruction`) which must be used exactly as written.
