# Execution Plan - Module 2

## Files to Change

### 1. `build_index.py` - Add rule splitting logic
**Function:** `split_into_rules(text)`  
**Current state:** Raises NotImplementedError  
**Change:** Implement the function to parse handbook text into rule passages

**What it does:**
- Use the given `RULE_ID_PATTERN` regex to find all rule headings (e.g., "### **FIN-001 Meals**")
- Extract rule_id (group 1) and title (group 2) from each match
- For each rule, capture text from end of heading to start of next ### heading
- Return list of dicts with keys: `rule_id`, `title`, `text`, `full_content`
- Format full_content as: `"{rule_id} {title}\n\n{text}"`

**Why only this function:** The rest of build_index.py (download, clean, embed, store) is given and working.

---

### 2. `handbook_search.py` - Add search function
**Function:** `search(question)`  
**Current state:** Raises NotImplementedError  
**Change:** Implement semantic search over the handbook

**What it does:**
- Call `embed_question(question)` to get the question's embedding vector
- Call `open_collection()` to get the Chroma collection
- Query the collection: `collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- Extract results from the dict structure: `result['ids'][0]`, `result['distances'][0]`, `result['metadatas'][0]`
- For each result, build a passage dict with: `rule_id`, `title`, `text`, `source` (from metadata), and `score` (from distance)
- Calculate score as: `max(0.0, min(1.0, 1.0 - distance))`
- Return the list of passages (already best-first from Chroma)

**Why only this function:** The helpers `open_collection()` and `embed_question()` are given and working.

---

### 3. `handbook_search.py` - Add citation filtering function
**Function:** `found_rule_ids(reply, passages)`  
**Current state:** Raises NotImplementedError  
**Change:** Implement filtering to keep only found rule IDs

**What it does:**
- Use the given `RULE_ID` regex to find all rule IDs in the reply: `RULE_ID.findall(reply)`
- Build a set of rule IDs from passages for fast lookup: `{p["rule_id"] for p in passages}`
- Filter the reply's IDs to keep only those in the found set
- Deduplicate while preserving first-mention order
- Return the filtered list

**Why only this function:** This is pure Python logic, no AI or database calls needed.

---

## Files NOT Changed

These files are given and must remain unchanged:

- `build_index.py` - Everything except `split_into_rules()` body
- `handbook_search.py` - Everything except `search()` and `found_rule_ids()` bodies  
- `handler.py` - Already integrates the three functions
- `gemini_client.py` - Module 1's work
- `main.py` - Server entry point
- `ui/` - Web interface
- `tests/test_module2.py` - Locked test file
- `handbook/finance-policy.md` - The saved handbook
- `pyproject.toml` - Dependencies (Chroma 1.5.9 is pinned)

---

## Test Strategy

### Unit Tests (Automated)
**Command:** `uv run pytest tests/test_module2.py`

Tests run without API key using saved handbook, fake embedder, and throwaway Chroma collection:

1. **test_the_handbook_splits_into_its_12_rules** - Verifies 12 rules extracted, all have valid IDs
2. **test_each_rule_has_its_id_title_and_text** - Checks FIN-001 structure, text boundaries, full_content format
3. **test_the_closest_rule_comes_first** - Fake embedder points at FIN-003, verifies it's first with score > 0.99
4. **test_passages_are_best_first_with_all_their_fields** - Checks sorting, score range 0-1, all fields present
5. **test_only_rule_ids_the_search_found_are_kept** - Reply mentions FIN-099 (made-up) and FIN-001 (found), result has only FIN-001
6. **test_a_made_up_rule_is_never_shown_as_a_source** - Integration test with handler, verifies FIN-099 not in citations
7. **test_live_the_meal_question_finds_fin_001** - Skipped unless RUN_LIVE=1 (uses real index and key)

### Integration Tests (Manual)
**After building the index:**

1. **Build index:** `uv run build_index.py`
   - Expected: Ends with "Rules indexed: 12"

2. **Real question:** `uv run ask.py "What is my meal limit?" --as E012`
   - Expected: Reply cites FIN-001, citations list shows FIN-001

3. **Made-up rule question:** `uv run ask.py "What does rule FIN-099 say?" --as E012`
   - Expected: No citation for FIN-099 (reply might say it doesn't exist, or answer from other rules)

4. **Code quality:** `uv run check.py`
   - Expected: All lines PASS

---

## What We Will NOT Do

1. **No changes to embedding or storage** - The given code already embeds with RETRIEVAL_DOCUMENT and stores in Chroma with cosine distance
2. **No changes to handler integration** - handler.py already calls search() and found_rule_ids() correctly
3. **No UI changes** - The web interface already displays citations from handler's response
4. **No new dependencies** - All needed libraries (chromadb 1.5.9, google-genai, etc.) are already installed
5. **No configuration files** - Chroma data directory, collection name, TOP_K are already set
6. **No test file changes** - tests/test_module2.py is locked; we can add our own test file if needed but the locked tests are sufficient
7. **No optimization or caching** - The straightforward implementation is sufficient for 12 rules

---

## Work Order

The three functions are independent and can be implemented in any order, but this sequence makes testing easier:

1. **First: `split_into_rules()`** - Test immediately with pytest
2. **Second: `search()`** - Test with pytest (uses fake collection) 
3. **Third: `found_rule_ids()`** - Test with pytest, then run full integration
4. **Finally: Build real index and test end-to-end** - Verify all success criteria

Total estimated implementation: 3 small functions, ~40 lines of code.
