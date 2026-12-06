# Module 2 Requirements: RAG over the Finance Handbook

## Goal
Enable FinnacleDesk to answer Finance questions using the company handbook instead of Gemini's general knowledge. The desk must show only handbook rules that the search actually found as sources, never made-up rule IDs.

## Functional Requirements

### FR1: Parse handbook into rule passages
**What:** `split_into_rules(text)` parses the cleaned handbook text into 12 rule passages, each with:
- `rule_id`: The rule identifier (e.g., "FIN-001")
- `title`: The rule title (e.g., "Meals")
- `text`: The rule's content from the end of its heading to the start of the next ### heading
- `full_content`: Formatted as `"{rule_id} {title}\n\n{text}"` for embedding

**Why:** Each rule becomes a separate searchable passage. The full_content format puts the rule ID and title first so embeddings capture what the rule is about.

**Test:** Test checks 12 rules are extracted, FIN-001 has title "Meals", its text contains "2,500" but not "FIN-003", and full_content starts with "FIN-001 Meals".

---

### FR2: Search handbook by semantic similarity
**What:** `search(question)` returns the TOP_K (5) handbook passages closest to the question by meaning, ordered best-match first. Each passage includes:
- `rule_id`, `title`, `text`, `source` from metadata
- `score`: similarity from 0 to 1, calculated as `max(0.0, min(1.0, 1 - cosine_distance))`

**Why:** Embeddings capture meaning, so "meal limit" finds FIN-001 even without exact word matches. Cosine distance measures vector similarity; we convert it to a 0-1 score (1 = very similar) and clamp to handle any edge cases.

**Test:** Fake embedder points question at FIN-003. Test verifies FIN-003 comes first with score > 0.99, all scores are 0-1, results are best-first, and all required fields are present.

---

### FR3: Filter citations to actually-found rules
**What:** `found_rule_ids(reply, passages)` returns the rule IDs that appear in the reply AND were found by the search, in the order the reply first mentions them, deduplicated.

**Why:** Gemini sometimes invents plausible-sounding rule IDs like FIN-099. The finance team can only verify actual handbook rules, so we filter out anything the search didn't find.

**Test:** Reply mentions FIN-099 (made-up) and FIN-001 (found). Result contains only ["FIN-001"]. Handler integration test confirms citations list excludes FIN-099.

---

### FR4: Integration with existing handler
**What:** `handler.py` already searches the handbook, passes passages to Gemini, and uses `found_rule_ids()` to build the citations list. No changes needed to handler.

**Why:** The three functions slot into the existing flow: search → pass context to Gemini → filter sources.

**Test:** `ask.py "What is my meal limit?"` cites FIN-001. `ask.py` asking about FIN-099 shows no citation for it.

---

### FR5: Use Gemini embeddings with correct task types
**What:** Passages are embedded with task type RETRIEVAL_DOCUMENT (already in `build_index.py`). Questions are embedded with task type RETRIEVAL_QUERY (already in `embed_question()`).

**Why:** Gemini's embedding model optimizes differently for documents vs queries. This is already implemented; we're documenting it for completeness.

**Test:** `build_index.py` runs successfully and reports "Rules indexed: 12".

---

## Guardrails

### G1: Never show made-up rule IDs as sources
**How enforced:** `found_rule_ids()` uses a whitelist approach: only IDs from `passages` can be returned. The regex `RULE_ID` extracts candidates from the reply, then we filter against passage rule_ids.

**What must never happen:** A citation for FIN-099 or any other ID not in the handbook.

**Test:** Test explicitly checks that FIN-099 (mentioned in reply but not in passages) does not appear in citations.

---

### G2: Preserve rule text boundaries
**How enforced:** `split_into_rules()` uses regex to find rule headings, then slices text from the end of one heading to the start of the next ### heading. Text is stripped to remove extra whitespace.

**What must never happen:** One rule's text including the next rule's content, or text from other sections bleeding into rules.

**Test:** Test verifies FIN-001 text contains its own content but not "FIN-003" (the next rule).

---

### G3: Keep Chroma at version 1.5.9
**How enforced:** Version is pinned in pyproject.toml. We use the query API as documented for 1.5.9: `query()` returns dict with keys ids, distances, metadatas, documents (each a list of lists).

**What must never happen:** Upgrading Chroma without testing, which could break the query interface.

**Test:** Code uses `result['distances'][0]` indexing pattern. If version changes, this would error.

---

### G4: Never change given helpers or test file
**How enforced:** Only implement the three NotImplementedError functions. Don't modify: download, embedding, `open_collection()`, `embed_question()`, `handler.py`, `tests/test_module2.py`.

**What must never happen:** Breaking the given integration points or changing locked tests.

**Test:** Checklist confirms only build_index.py (split_into_rules) and handbook_search.py (search, found_rule_ids) change, plus optional new test files.

---

## How Requirements Will Be Tested

1. **Unit tests (pytest):** `tests/test_module2.py` with fake embedder and throwaway collection
   - 12 rules extracted correctly
   - Each rule has id, title, text, full_content in correct format
   - Search returns passages best-first with scores 0-1
   - found_rule_ids filters and deduplicates correctly

2. **Index building:** `uv run build_index.py` completes with "Rules indexed: 12"

3. **End-to-end (ask.py):**
   - Question about meal limit cites FIN-001
   - Question about FIN-099 shows no citation for it

4. **Code quality:** `uv run check.py` passes all checks

5. **Integration:** Handler correctly filters citations using found_rule_ids()
