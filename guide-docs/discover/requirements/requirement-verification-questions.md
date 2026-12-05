# Requirement Verification Questions - Module 2

## Question 1: Rule text boundaries
When parsing a rule like "### **FIN-001 Meals**", where does its text end?

A. At the next rule heading (e.g., "### **FIN-003 Submission deadline**")  
B. At the next section heading (e.g., "## **Who approves a claim**")  
C. At any heading that starts with ###  
**D. At the next line that starts with ### (any heading at that level)** ← Recommended

**Why:** The task says "A rule's text runs from the end of its heading to the start of the next heading", and all rules use ### headings. Option D correctly captures both rule headings and section breaks like "## **Expense rules**" won't interfere since we're looking for the next ### heading specifically.

[Answer]:D

---

## Question 2: What goes in full_content?
Each rule dict has `full_content` that gets embedded. What format should it be?

A. Just the text field  
B. `{rule_id}\n{title}\n\n{text}`  
**C. `{rule_id} {title}\n\n{text}` (as shown in the test)** ← Recommended  
D. The raw markdown including the heading

**Why:** The test checks `assert meals["full_content"].startswith("FIN-001 Meals")`, so the format is "rule_id title" on first line, blank line, then text.

[Answer]:C

---

## Question 3: Chroma's query() return format
When we call `collection.query(query_embeddings=[...], n_results=5)`, what does Chroma return?

A. A list of dicts with id, distance, metadata  
**B. A dict with keys: ids, distances, metadatas, documents (each is a list of lists)** ← Recommended  
C. A list of tuples: (id, distance, metadata, document)  
D. A QueryResult object with methods to access results

**Why:** ChromaDB 1.5.9 returns a dict where each key holds a list of lists (one inner list per query). Since we're querying once, we need result['distances'][0], result['metadatas'][0], etc.

[Answer]:B

---

## Question 4: Score calculation from cosine distance
Chroma returns cosine distance. How do we convert it to a score between 0 and 1?

**A. score = max(0.0, min(1.0, 1 - distance))** ← Recommended  
B. score = 1 - distance (no clamping needed)  
C. score = distance (cosine distance is already 0-1)  
D. score = max(0.0, 1 - distance) (only clamp bottom)

**Why:** The task says "score is 1 minus the cosine distance that Chroma returns, kept between 0 and 1". Cosine distance is typically 0-2, so we need to clamp to [0, 1] range. max(0, min(1, ...)) ensures the score stays in bounds.

[Answer]:A

---

## Question 5: Extracting rule IDs from reply
To find rule IDs in a reply like "Per FIN-099 and FIN-001, meals are covered (FIN-001)", what should we do?

A. Use RULE_ID.findall(reply) and return all matches  
**B. Use RULE_ID.findall(reply) to get all matches, then keep only those in passages, preserving first-mention order** ← Recommended  
C. Split reply into words and check each against passage rule_ids  
D. Use RULE_ID.finditer(reply) to preserve positions, then filter by passages

**Why:** The task says "in the order the reply first names them" and "An ID the search didn't find is never in the list". Option B uses the given RULE_ID pattern, finds all matches, filters against passages, and maintains order. We need to deduplicate while preserving first occurrence.

[Answer]:B

---

## Question 6: When a rule ID appears multiple times
If the reply mentions "FIN-001" three times, how many times does it appear in the found_rule_ids result?

**A. Once (deduplicated, keeping first occurrence)** ← Recommended  
B. Three times (all occurrences)  
C. Once at the first position only  
D. It depends on the passages

**Why:** The function returns "rule IDs" (plural, but each ID once) "in the order the reply first names them". The test shows "FIN-001" appears twice in the reply but should appear once in the result. This is standard citation behavior: each source is listed once.

[Answer]:A

---

## Assumptions

1. **The handbook format is stable**: All rules use the pattern `### **[A-Z]+-\d{3} Title**` and rules appear in sequence without nested content.

2. **Chroma collection is already configured**: The `open_collection()` function returns a collection with cosine distance metric (metadata: `{"hnsw:space": "cosine"}`).

3. **TOP_K is sufficient**: The constant `TOP_K = 5` is already set in handbook_search.py and we return at most that many passages.

4. **Passage metadata has all required fields**: Each passage in Chroma has metadata with rule_id, title, text, and source keys.

5. **Case sensitivity**: Rule IDs are uppercase (FIN-001, AUTO-001, etc.) and the regex pattern `\b[A-Z]+-\d{3}\b` matches them exactly.

6. **Empty results handling**: If the handbook has no rules or search finds nothing, we return empty lists (no special error handling needed beyond what's given).
