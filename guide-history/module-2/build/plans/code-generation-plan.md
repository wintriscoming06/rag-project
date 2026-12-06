# Code Generation Plan - Module 2

## Implementation Steps

### Step 1: Implement `split_into_rules()` in `build_index.py`
- [x] Find all rule headings using `RULE_ID_PATTERN.finditer(text)`
- [x] For each match, extract `rule_id` (group 1) and `title` (group 2)
- [x] Calculate text boundaries: from match.end() to start of next match (or end of text)
- [x] Extract and strip the text for each rule
- [x] Build full_content string: f"{rule_id} {title}\n\n{text}"
- [x] Return list of dicts with keys: rule_id, title, text, full_content

**Why this approach:** Using `finditer()` gives us match positions, so we can slice text between consecutive matches. The last rule extends to end of text.

**Edge cases handled:** 
- Last rule has no "next heading" - use len(text) as end boundary
- Empty text between headings - strip() handles extra whitespace

---

### Step 2: Implement `search()` in `handbook_search.py`
- [x] Call `embedding = embed_question(question)` to get question vector
- [x] Call `collection = open_collection()` to get Chroma collection
- [x] Query Chroma: `result = collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- [x] Extract parallel lists: ids, distances, metadatas from result (index [0] since single query)
- [x] Build passages list by zipping ids, distances, metadatas together
- [x] For each passage: calculate score = max(0.0, min(1.0, 1.0 - distance))
- [x] Build passage dict with: rule_id, title, text, source (from metadata), score
- [x] Return passages list (already sorted best-first by Chroma)

**Why this approach:** Chroma returns dict with parallel lists. We use zip() to iterate through corresponding elements. The score clamping ensures 0-1 range even if distances are unexpected.

**Edge cases handled:**
- Empty results - return empty list
- Distance out of range - clamped to [0, 1]

---

### Step 3: Implement `found_rule_ids()` in `handbook_search.py`
- [x] Extract all rule IDs from reply: `mentioned = RULE_ID.findall(reply)`
- [x] Build set of found IDs: `found_set = {p["rule_id"] for p in passages}`
- [x] Filter mentioned IDs: keep only those in found_set
- [x] Deduplicate while preserving order: use dict.fromkeys() trick or manual loop
- [x] Return filtered list

**Why this approach:** Set lookup is O(1) for checking if ID was found. dict.fromkeys() deduplicates while preserving insertion order (Python 3.7+).

**Edge cases handled:**
- No passages - found_set is empty, returns empty list
- Reply mentions no rule IDs - returns empty list
- Reply mentions same ID multiple times - deduplicated to single occurrence

---

### Step 4: Run unit tests
- [x] Execute: `uv run pytest tests/test_module2.py -v`
- [x] Verify all 6 non-live tests pass
- [x] Check test output for any warnings or failures

**Expected output:** "6 passed, 1 skipped" (live test skipped without RUN_LIVE=1)

---

### Step 5: Build the index with real handbook
- [x] Execute: `uv run build_index.py`
- [x] Verify it completes without errors
- [x] Check final output line: "Rules indexed: 12"

**What happens:** Downloads handbook (or uses saved copy), cleans it, calls split_into_rules(), embeds all rules with Gemini, stores in Chroma.

**Note:** This requires GEMINI_API_KEY in .env and takes ~30 seconds (12 embedding API calls).

---

### Step 6: Test end-to-end with ask.py
- [x] Test real rule: `uv run ask.py "What is my meal limit?" --as E012`
- [x] Verify reply mentions meal limits and cites FIN-001
- [x] Check citations list contains FIN-001
- [x] Test made-up rule: `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [x] Verify FIN-099 is NOT in citations (reply might say rule doesn't exist)

**What this tests:** Full integration: search → pass context to Gemini → filter citations using found_rule_ids()

---

### Step 7: Run code quality checks
- [x] Execute: `uv run check.py`
- [x] Verify all checks pass (no output lines with FAIL)

**What this checks:** Python syntax, imports, style, and any project-specific validations.

---

## Code Structure

### Function 1: `split_into_rules(text)` (~15 lines)
```python
def split_into_rules(text: str) -> list[dict]:
    rules = []
    matches = list(RULE_ID_PATTERN.finditer(text))
    
    for i, match in enumerate(matches):
        rule_id = match.group(1)      # e.g., "FIN-001"
        title = match.group(2)         # e.g., "Meals"
        
        # Text from end of this heading to start of next (or end of document)
        start = match.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        rule_text = text[start:end].strip()
        
        full_content = f"{rule_id} {title}\n\n{rule_text}"
        
        rules.append({
            "rule_id": rule_id,
            "title": title,
            "text": rule_text,
            "full_content": full_content
        })
    
    return rules
```

### Function 2: `search(question)` (~15 lines)
```python
def search(question: str) -> List[dict]:
    # Get question embedding
    embedding = embed_question(question)
    
    # Query Chroma collection
    collection = open_collection()
    result = collection.query(
        query_embeddings=[embedding],
        n_results=TOP_K
    )
    
    # Extract results (index [0] because single query)
    ids = result['ids'][0]
    distances = result['distances'][0]
    metadatas = result['metadatas'][0]
    
    # Build passages with scores
    passages = []
    for rule_id, distance, metadata in zip(ids, distances, metadatas):
        score = max(0.0, min(1.0, 1.0 - distance))
        passages.append({
            "rule_id": metadata["rule_id"],
            "title": metadata["title"],
            "text": metadata["text"],
            "source": metadata["source"],
            "score": score
        })
    
    return passages
```

### Function 3: `found_rule_ids(reply, passages)` (~8 lines)
```python
def found_rule_ids(reply: str, passages: List[dict]) -> List[str]:
    # Find all rule IDs mentioned in reply
    mentioned = RULE_ID.findall(reply)
    
    # Build set of IDs that were actually found
    found_set = {p["rule_id"] for p in passages}
    
    # Filter and deduplicate, preserving order
    seen = set()
    result = []
    for rule_id in mentioned:
        if rule_id in found_set and rule_id not in seen:
            result.append(rule_id)
            seen.add(rule_id)
    
    return result
```

---

## Validation Checklist

After all steps, verify these match the success criteria:

- [ ] `uv run pytest tests/test_module2.py` shows "6 passed, 1 skipped"
- [ ] `uv run build_index.py` ends with "Rules indexed: 12"
- [ ] `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001
- [ ] `uv run ask.py "What does rule FIN-099 say?" --as E012` has no citation for FIN-099
- [ ] `uv run check.py` all lines PASS

---

## Notes

**Why this order:** Implement bottom-up (split → search → filter) so each function can be tested immediately. Building the index comes after all functions work, since it needs split_into_rules() and takes API calls.

**Estimated time:** ~10 minutes for implementation, ~30 seconds for index building (API calls), ~2 minutes for end-to-end testing.

**What could go wrong:**
- GEMINI_API_KEY missing or invalid - build_index.py will error (but unit tests still work)
- Chroma data directory issues - open_collection() handles this with clear error
- Regex pattern mismatch - tests will catch immediately (should not happen, pattern is given)
