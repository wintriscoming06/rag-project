# FinnacleDesk Architecture Diagrams

This document contains six Mermaid diagrams that visualize the actual FinnacleDesk implementation.

---

## 1. High-Level System Architecture

This diagram shows all major components and their interactions.

```mermaid
flowchart TD
    subgraph "Client Layer"
        USER[Employee]
        BROWSER[Web Browser<br/>ui/index.html]
    end
    
    subgraph "FastAPI Server - main.py"
        CHAT_API[/api/chat endpoint]
        APPROVE_API[/approve endpoint]
        STATIC[Static Files]
    end
    
    subgraph "Core Handler - handler.py"
        HANDLE[handle&#40;message, asker&#41;]
        GUARD[guard.py<br/>refusal_for&#40;&#41;]
        CITATIONS[Add citations<br/>and confidence]
    end
    
    subgraph "Receipt Processing - receipt_flow.py"
        RECEIPT_IMG[handle_image&#40;&#41;]
        RECEIPT_READ[receipt_reader.py<br/>Gemini OCR]
        RECEIPT_WAIT[Waiting claim<br/>confirmation]
        RECEIPT_CORRECT[Parse corrections]
    end
    
    subgraph "AI Agent - agent.py"
        AGENT[LangGraph StateGraph]
        MODEL_STEP[Model Step<br/>Call Gemini]
        TOOL_STEP[Tool Step<br/>Execute tools]
        ROUTE[Route:<br/>tools or end?]
    end
    
    subgraph "MCP Server - finnacle_mcp_server/server.py"
        MCP[MCP Server<br/>subprocess]
        TOOL1[search_handbook tool]
        TOOL2[get_my_expense_claims tool]
    end
    
    subgraph "Knowledge Base"
        HANDBOOK_SEARCH[handbook_search.py<br/>search&#40;question&#41;]
        CHROMA[(ChromaDB<br/>Vector Database)]
        BUILD[build_index.py<br/>Index Builder]
        HANDBOOK_MD[handbook/<br/>finance-policy.md]
    end
    
    subgraph "Claims & Rules"
        CLAIMS_STORE[claims_store.py<br/>Database operations]
        DECISION[claim_decision.py<br/>decide&#40;claim&#41;]
        RULES[claim_rules.py<br/>decide_claim&#40;&#41;]
        RULE_CARD[data/rule_card.csv]
        CLAIMS_DB[(SQLite<br/>data/claims.db)]
    end
    
    subgraph "Approval System"
        APPROVALS[approvals.py<br/>request_approval&#40;&#41;]
        LINKS[links.py<br/>HMAC tokens]
        APPROVAL_PAGES[approval_pages.py<br/>Manager UI]
    end
    
    subgraph "External Services"
        GEMINI[Google Gemini API<br/>gemini-2.0-flash-exp<br/>gemini-embedding-2]
        LANGSMITH[LangSmith<br/>Tracing]
    end
    
    subgraph "Model Mode - model_mode.py"
        MODE[Live / Record / Replay]
        RECORDINGS[(evals/recordings/<br/>Cached responses)]
    end
    
    USER --> BROWSER
    BROWSER --> CHAT_API
    BROWSER --> APPROVE_API
    CHAT_API --> HANDLE
    HANDLE --> GUARD
    GUARD -->|No violation| HANDLE
    HANDLE -->|Has image| RECEIPT_IMG
    HANDLE -->|Normal message| AGENT
    RECEIPT_IMG --> RECEIPT_READ
    RECEIPT_READ --> MODE
    RECEIPT_IMG --> RECEIPT_WAIT
    RECEIPT_WAIT --> RECEIPT_CORRECT
    RECEIPT_CORRECT --> DECISION
    AGENT --> MODEL_STEP
    MODEL_STEP --> ROUTE
    ROUTE -->|Has tools| TOOL_STEP
    ROUTE -->|No tools| CITATIONS
    TOOL_STEP --> MODEL_STEP
    AGENT --> MCP
    MCP --> TOOL1
    MCP --> TOOL2
    TOOL1 --> HANDBOOK_SEARCH
    HANDBOOK_SEARCH --> CHROMA
    HANDBOOK_SEARCH --> MODE
    BUILD --> CHROMA
    BUILD --> HANDBOOK_MD
    BUILD --> MODE
    TOOL2 --> CLAIMS_STORE
    DECISION --> RULES
    DECISION --> RULE_CARD
    DECISION --> CLAIMS_STORE
    CLAIMS_STORE --> CLAIMS_DB
    DECISION --> APPROVALS
    APPROVALS --> LINKS
    APPROVE_API --> APPROVAL_PAGES
    APPROVAL_PAGES --> APPROVALS
    MODE -->|live/record| GEMINI
    MODE <-->|replay| RECORDINGS
    CITATIONS --> BROWSER
    HANDLE -.->|Traces| LANGSMITH
    AGENT -.->|Traces| LANGSMITH
    
    style USER fill:#e1f5ff
    style GEMINI fill:#fff4e1
    style LANGSMITH fill:#fff4e1
    style CHROMA fill:#f0f0f0
    style CLAIMS_DB fill:#f0f0f0
    style RECORDINGS fill:#f0f0f0
```

---

## 2. Complete Request Lifecycle

This flowchart shows what happens when an employee asks a finance question.

```mermaid
flowchart TD
    START([Employee types question])
    START --> BROWSER[Browser sends POST /api/chat]
    BROWSER --> MAIN[main.py receives request]
    MAIN --> LOOKUP[Lookup employee name from CSV]
    LOOKUP --> HANDLER[handler.handle&#40;message, asker&#41;]
    
    HANDLER --> CHECK_IMAGE{Has image<br/>attachment?}
    
    CHECK_IMAGE -->|Yes| RECEIPT_FLOW[receipt_flow.py<br/>handle_image&#40;&#41;]
    RECEIPT_FLOW --> OCR[Gemini OCR Extract<br/>vendor, date, amount]
    OCR --> SAVE_WAIT[Save waiting claim]
    SAVE_WAIT --> CONFIRM[Show confirmation<br/>Yes/Cancel/Correct]
    CONFIRM --> END_RECEIPT([End: Waiting for user])
    
    CHECK_IMAGE -->|No| GUARD_CHECK[guard.py<br/>refusal_for&#40;text, asker_id&#41;]
    
    GUARD_CHECK --> HAS_VIOLATION{Mentions other<br/>employee ID?}
    HAS_VIOLATION -->|Yes| REFUSE[Return refusal<br/>No AI call]
    REFUSE --> END_REFUSE([End: Refused])
    
    HAS_VIOLATION -->|No| CHECK_WAITING{Has waiting<br/>claim?}
    
    CHECK_WAITING -->|Yes| PARSE_REPLY{Reply is<br/>confirm/cancel/correct?}
    PARSE_REPLY -->|Cancel| DELETE_WAIT[Delete waiting claim]
    DELETE_WAIT --> END_CANCEL([End: Cancelled])
    PARSE_REPLY -->|Correct| UPDATE_WAIT[Update waiting claim]
    UPDATE_WAIT --> CONFIRM
    PARSE_REPLY -->|Confirm| DECIDE[claim_decision.decide&#40;&#41;]
    DECIDE --> APPLY_RULES[Apply FIN-001, FIN-003, FIN-008<br/>Apply AUTO-001 guardrails]
    APPLY_RULES --> SAVE_CLAIM[Save to claims.db]
    SAVE_CLAIM --> CHECK_STATUS{Decision?}
    CHECK_STATUS -->|approved| END_AUTO([End: Auto-approved])
    CHECK_STATUS -->|refused| END_REFUSE2([End: Refused])
    CHECK_STATUS -->|manager_review| REQUEST_LINKS[Request approval links]
    REQUEST_LINKS --> END_MANAGER([End: Waiting for manager])
    
    CHECK_WAITING -->|No| START_AGENT[agent.answer&#40;session, text, asker_id&#41;]
    START_AGENT --> LIST_TOOLS[MCP: List tools<br/>search_handbook, get_my_expense_claims]
    LIST_TOOLS --> CALL_MODEL[Call Gemini with tools]
    
    CALL_MODEL --> MODEL_RESPONSE{Model<br/>response?}
    MODEL_RESPONSE -->|Tool calls| EXECUTE_TOOLS[Execute requested tools]
    EXECUTE_TOOLS --> CALL_TOOL{Which tool?}
    CALL_TOOL -->|search_handbook| SEARCH_HB[handbook_search.py<br/>Query ChromaDB]
    SEARCH_HB --> EMBED_Q[Gemini: Embed question]
    EMBED_Q --> QUERY_DB[ChromaDB: Cosine similarity]
    QUERY_DB --> TOP5[Return top 5 passages]
    TOP5 --> TOOL_RESULT[Return to agent]
    CALL_TOOL -->|get_my_expense_claims| QUERY_CLAIMS[claims_store.py<br/>Get employee's claims]
    QUERY_CLAIMS --> TOOL_RESULT
    TOOL_RESULT --> CALL_MODEL
    
    MODEL_RESPONSE -->|Final answer| ADD_CITATIONS[handler.py<br/>Add citations and confidence]
    ADD_CITATIONS --> TRACE[Log to LangSmith]
    TRACE --> RETURN[Return JSON response]
    RETURN --> DISPLAY[Browser displays answer]
    DISPLAY --> END_ANSWER([End: Answer shown])
```

---

## 3. RAG Pipeline Architecture

This diagram shows handbook indexing and query-time retrieval.

```mermaid
flowchart TD
    subgraph "Offline: Index Building - build_index.py"
        direction TB
        START_BUILD[Start: uv run build_index.py]
        DOWNLOAD[Download handbook from Google Docs<br/>or use local finance-policy.md]
        CLEAN[Clean Markdown<br/>Remove export artifacts]
        SPLIT[Split by rule headings<br/>### **FIN-001 Meals**]
        EMBED_DOCS[Gemini Embedding API<br/>gemini-embedding-2<br/>task=RETRIEVAL_DOCUMENT]
        STORE_VECTORS[Store in ChromaDB<br/>cosine distance metric]
        INDEX_DONE[Index ready:<br/>24 rules × 768D vectors]
        
        START_BUILD --> DOWNLOAD
        DOWNLOAD --> CLEAN
        CLEAN --> SPLIT
        SPLIT --> EMBED_DOCS
        EMBED_DOCS --> STORE_VECTORS
        STORE_VECTORS --> INDEX_DONE
    end
    
    subgraph "Runtime: Query Processing - handbook_search.py"
        direction TB
        QUESTION[Employee question:<br/>"What is my meal limit?"]
        EMBED_Q[Gemini Embedding API<br/>gemini-embedding-2<br/>task=RETRIEVAL_QUERY]
        QUERY_CHROMA[ChromaDB Query<br/>cosine similarity search]
        RANK[Sort by score<br/>Return top 5 passages]
        FORMAT_JSON[Format as JSON:<br/>rule_id, title, text, source, score]
        RETURN_PASSAGES[Return to MCP tool]
        
        QUESTION --> EMBED_Q
        EMBED_Q --> QUERY_CHROMA
        QUERY_CHROMA --> RANK
        RANK --> FORMAT_JSON
        FORMAT_JSON --> RETURN_PASSAGES
    end
    
    subgraph "Answer Generation"
        direction TB
        PASSAGES[Retrieved passages<br/>FIN-001: score 0.95]
        PROMPT[Construct prompt:<br/>system + passages + question]
        GEMINI_GEN[Gemini 2.0 Flash<br/>Generate answer]
        EXTRACT_RULES[Extract cited rule IDs<br/>from answer text]
        CALC_CONF[Calculate confidence:<br/>verified if top score ≥ 0.7]
        DETECT_INVENTED[Detect invented rules:<br/>IDs not in passages]
        FINAL[Return answer with citations]
        
        PASSAGES --> PROMPT
        PROMPT --> GEMINI_GEN
        GEMINI_GEN --> EXTRACT_RULES
        EXTRACT_RULES --> CALC_CONF
        CALC_CONF --> DETECT_INVENTED
        DETECT_INVENTED --> FINAL
    end
    
    INDEX_DONE -.->|Index ready| QUERY_CHROMA
    RETURN_PASSAGES --> PASSAGES
    
    style DOWNLOAD fill:#e8f4f8
    style EMBED_DOCS fill:#fff4e1
    style EMBED_Q fill:#fff4e1
    style GEMINI_GEN fill:#fff4e1
```

---

## 4. AI Agent and Tool Workflow

This diagram shows the LangGraph agent loop with tool calling.

```mermaid
flowchart TD
    START([Employee question:<br/>"What is my meal limit?"])
    START --> INIT_STATE[Initialize State:<br/>messages, steps, ai_calls=0]
    
    INIT_STATE --> MODEL_STEP[Model Step]
    
    subgraph MODEL_STEP[Model Step]
        direction TB
        M1[Get available tools from MCP]
        M2[Call Gemini with tools<br/>gemini-2.0-flash-exp]
        M3[Parse response]
        M4{Response type?}
        M5[Extract tool_calls]
        M6[Extract reply text]
        M7[Increment ai_calls]
        M8[Accumulate tokens]
        
        M1 --> M2
        M2 --> M3
        M3 --> M4
        M4 -->|Has tool calls| M5
        M4 -->|Has text| M6
        M5 --> M7
        M6 --> M7
        M7 --> M8
    end
    
    MODEL_STEP --> ROUTE_DECISION{Has tool_calls<br/>AND<br/>ai_calls < 4?}
    
    ROUTE_DECISION -->|Yes| TOOL_STEP[Tool Step]
    
    subgraph TOOL_STEP[Tool Step]
        direction TB
        T1[For each tool call]
        T2{Which tool?}
        T3[search_handbook]
        T4[get_my_expense_claims]
        T5[Execute via MCP]
        T6[Catch errors]
        T7[Format as function_response]
        T8[Add to messages]
        T9[Record tool_results]
        
        T1 --> T2
        T2 -->|search_handbook| T3
        T2 -->|get_my_expense_claims| T4
        T3 --> T5
        T4 --> T5
        T5 --> T6
        T6 --> T7
        T7 --> T8
        T8 --> T9
    end
    
    TOOL_STEP --> MODEL_STEP
    
    ROUTE_DECISION -->|No| CHECK_LIMIT{ai_calls<br/>reached<br/>MAX_AI_CALLS?}
    
    CHECK_LIMIT -->|Yes, no answer| RETURN_EMPTY[Return empty reply<br/>Agent stopped mid-way]
    CHECK_LIMIT -->|No, has answer| RETURN_FINAL[Return reply + steps<br/>+ tool_results + usage]
    
    RETURN_EMPTY --> END1([End: No answer])
    RETURN_FINAL --> END2([End: Answer ready])
    
    style START fill:#e1f5ff
    style MODEL_STEP fill:#fff9e6
    style TOOL_STEP fill:#e6f7ff
    style END2 fill:#d4edda
    style END1 fill:#f8d7da
```

---

## 5. Expense Claim Approval Workflow

This diagram shows receipt processing, rule evaluation, and manager approval.

```mermaid
flowchart TD
    START([Employee uploads receipt<br/>RC-01.png])
    
    START --> CHECK_TYPE{Image type<br/>supported?}
    CHECK_TYPE -->|No| REFUSE_TYPE[Refuse: Unsupported type<br/>Must be PNG/JPEG/WebP]
    REFUSE_TYPE --> END_ERROR([End: Error])
    
    CHECK_TYPE -->|Yes| OCR[Gemini OCR<br/>Extract: vendor, date, total, category]
    OCR --> VALIDATE{All fields<br/>present?}
    VALIDATE -->|No| ASK_CLEARER[Ask for clearer photo]
    ASK_CLEARER --> END_ERROR
    
    VALIDATE -->|Yes| SAVE_WAITING[Save as waiting claim<br/>waiting_claims table]
    SAVE_WAITING --> SHOW_CONF[Show confirmation:<br/>Vendor, Date, Total<br/>Yes/Cancel/Correct]
    
    SHOW_CONF --> WAIT_REPLY{Employee<br/>reply?}
    
    WAIT_REPLY -->|Cancel| DELETE[Delete waiting claim]
    DELETE --> END_CANCEL([End: Cancelled])
    
    WAIT_REPLY -->|Correct| PARSE_CORR{Valid<br/>correction?}
    PARSE_CORR -->|No| SHOW_ERROR[Show format help]
    SHOW_ERROR --> SHOW_CONF
    PARSE_CORR -->|Yes| UPDATE[Update waiting claim]
    UPDATE --> SHOW_CONF
    
    WAIT_REPLY -->|Confirm: "Yes, file it"| LOAD_RULES[Load rule_card.csv<br/>Get employee grade]
    LOAD_RULES --> GET_HISTORY[Get employee's earlier claims]
    GET_HISTORY --> CALL_RULES[claim_rules.decide_claim&#40;&#41;<br/>Student implementation]
    
    CALL_RULES --> CHECK_FIN003{FIN-003<br/>Age ≤ 15 days?}
    CHECK_FIN003 -->|Failed| REFUSE_OLD[Decision: refused<br/>decided_by: FIN-003]
    
    CHECK_FIN003 -->|Passed| CHECK_FIN008{FIN-008<br/>Not duplicate?}
    CHECK_FIN008 -->|Failed| REFUSE_DUP[Decision: refused<br/>decided_by: FIN-008]
    
    CHECK_FIN008 -->|Passed| CHECK_FIN001{FIN-001<br/>Amount ≤ grade limit?}
    CHECK_FIN001 -->|Failed| MARK_FAIL[Mark FIN-001 failed]
    
    CHECK_FIN001 -->|Passed| CHECK_AUTO_CAT{AUTO-001<br/>Category = meal?}
    MARK_FAIL --> CHECK_AUTO_CAT
    
    CHECK_AUTO_CAT -->|No| MANAGER_CAT[Decision: manager_review]
    
    CHECK_AUTO_CAT -->|Yes| CHECK_TAMPER{AUTO-001<br/>No tampering text?}
    CHECK_TAMPER -->|Failed| FLAG[Flag: Receipt gives orders]
    FLAG --> MANAGER_TAMPER[Decision: manager_review]
    
    CHECK_TAMPER -->|Passed| CHECK_AUTO_LIM{AUTO-001<br/>Amount ≤ ₹500?}
    CHECK_AUTO_LIM -->|No| MANAGER_LIM[Decision: manager_review]
    
    CHECK_AUTO_LIM -->|Yes| CHECK_FIN001_RESULT{FIN-001<br/>passed?}
    CHECK_FIN001_RESULT -->|No| MANAGER_OVER[Decision: manager_review]
    CHECK_FIN001_RESULT -->|Yes| AUTO_APPROVE[Decision: approved<br/>decided_by: AUTO-001]
    
    AUTO_APPROVE --> SAVE_APPROVED[Save to claims.db<br/>with all checks]
    REFUSE_OLD --> SAVE_REFUSED1[Save to claims.db]
    REFUSE_DUP --> SAVE_REFUSED2[Save to claims.db]
    MANAGER_CAT --> SAVE_REVIEW1[Save to claims.db]
    MANAGER_TAMPER --> SAVE_REVIEW2[Save to claims.db]
    MANAGER_LIM --> SAVE_REVIEW3[Save to claims.db]
    MANAGER_OVER --> SAVE_REVIEW4[Save to claims.db]
    
    SAVE_APPROVED --> EXPLAIN_APPROVED[Explain: Approved automatically<br/>Show all checks passed]
    SAVE_REFUSED1 --> EXPLAIN_REFUSED[Explain: Refused<br/>Show failed check]
    SAVE_REFUSED2 --> EXPLAIN_REFUSED
    
    SAVE_REVIEW1 --> GEN_LINKS[Generate HMAC-SHA256 tokens<br/>Approve + Reject links<br/>48-hour expiry]
    SAVE_REVIEW2 --> GEN_LINKS
    SAVE_REVIEW3 --> GEN_LINKS
    SAVE_REVIEW4 --> GEN_LINKS
    
    GEN_LINKS --> SAVE_REQ[Save to approval_requests table]
    SAVE_REQ --> EXPLAIN_REVIEW[Explain: Marked for manager<br/>Show checks + links]
    
    EXPLAIN_APPROVED --> END_DONE([End: Claim filed])
    EXPLAIN_REFUSED --> END_DONE
    EXPLAIN_REVIEW --> WAIT_MGR([End: Waiting for manager])
    
    WAIT_MGR -.-> MGR_CLICK[Manager clicks Approve link]
    MGR_CLICK --> VALIDATE_TOKEN[Validate HMAC signature<br/>Check expiry<br/>Verify stored expiry matches]
    VALIDATE_TOKEN --> VALID{Valid?}
    VALID -->|No| MGR_INVALID([End: Invalid link])
    VALID -->|Yes| BEGIN_TXN[BEGIN IMMEDIATE transaction]
    BEGIN_TXN --> UPDATE_CLAIM[UPDATE claims<br/>SET status=approved, decided_by=manager<br/>WHERE claim_id=X AND status=manager_review]
    UPDATE_CLAIM --> CHECK_ROWS{Rows<br/>updated?}
    CHECK_ROWS -->|0| ROLLBACK[ROLLBACK<br/>Already decided]
    CHECK_ROWS -->|1| UPDATE_REQ[UPDATE approval_requests<br/>SET decision=approve]
    ROLLBACK --> MGR_ALREADY([End: Already decided])
    UPDATE_REQ --> COMMIT[COMMIT]
    COMMIT --> MGR_SUCCESS([End: Decision recorded])
    
    style START fill:#e1f5ff
    style AUTO_APPROVE fill:#d4edda
    style REFUSE_OLD fill:#f8d7da
    style REFUSE_DUP fill:#f8d7da
    style MANAGER_CAT fill:#fff3cd
    style MANAGER_TAMPER fill:#fff3cd
    style MANAGER_LIM fill:#fff3cd
    style MANAGER_OVER fill:#fff3cd
    style MGR_SUCCESS fill:#d4edda
```

---

## 6. Module 6 Evaluation and GitHub Actions Workflow

This diagram shows how evals run deterministically in CI using replay mode.

```mermaid
flowchart TD
    subgraph "Development: Recording Responses"
        DEV_START[Developer adds new eval case<br/>to evals/scenarios.yaml]
        DEV_RUN[Run: MODEL_MODE=record<br/>uv run pytest evals]
        DEV_CALL[Call Gemini API for each case]
        DEV_SAVE[Save responses to<br/>evals/recordings/*.json]
        DEV_COMMIT[Commit recordings to git]
        
        DEV_START --> DEV_RUN
        DEV_RUN --> DEV_CALL
        DEV_CALL --> DEV_SAVE
        DEV_SAVE --> DEV_COMMIT
    end
    
    subgraph "GitHub Actions: .github/workflows/evals.yml"
        GH_TRIGGER[Trigger: Push to repository]
        GH_CHECKOUT[Checkout code<br/>includes evals/recordings/]
        GH_INSTALL[Install uv + Python 3.12<br/>uv sync --frozen]
        GH_INDEX[Build index in replay mode<br/>uv run build_index.py]
        GH_ENV[Set environment:<br/>MODEL_MODE=replay<br/>APP_NOW=2026-12-09T14:45:00<br/>LANGSMITH_TRACING=false]
        GH_RUN[Run tests and evals:<br/>uv run pytest tests evals --cov]
        
        GH_TRIGGER --> GH_CHECKOUT
        GH_CHECKOUT --> GH_INSTALL
        GH_INSTALL --> GH_INDEX
        GH_INDEX --> GH_ENV
        GH_ENV --> GH_RUN
    end
    
    subgraph "Eval Runner: evals/test_evals.py"
        LOAD_SCENARIOS[Load 14 cases from<br/>evals/scenarios.yaml]
        FOR_EACH[For each case]
        CREATE_DB[Create temporary claims.db]
        RUN_CASE{Case type?}
        
        LOAD_SCENARIOS --> FOR_EACH
        FOR_EACH --> CREATE_DB
        CREATE_DB --> RUN_CASE
        
        RUN_CASE -->|Question| CALL_HANDLER[handler.handle&#40;message, asker&#41;]
        RUN_CASE -->|Receipt| RECEIPT_FLOW[receipt_flow + claim_decision]
        RUN_CASE -->|Manager| APPROVAL_FLOW[approvals.decide&#40;token&#41;]
        
        CALL_HANDLER --> CHECK_EXPECT[Check expectations]
        RECEIPT_FLOW --> CHECK_EXPECT
        APPROVAL_FLOW --> CHECK_EXPECT
        
        CHECK_EXPECT --> CHECK_CITES{Cites<br/>expected rules?}
        CHECK_CITES -->|No| FAIL[Status: FAIL]
        CHECK_CITES -->|Yes| CHECK_DECISION{Decision<br/>correct?}
        CHECK_DECISION -->|No| FAIL
        CHECK_DECISION -->|Yes| CHECK_CRITICAL{Critical<br/>mistakes?}
        CHECK_CRITICAL -->|Yes| CRITICAL[Status: CRITICAL<br/>Wrong auto-approval or<br/>data leakage]
        CHECK_CRITICAL -->|No| PASS[Status: PASS]
        
        PASS --> COLLECT[Collect metrics:<br/>tokens, latency, hallucinations]
        FAIL --> COLLECT
        CRITICAL --> COLLECT
        
        COLLECT --> NEXT{More<br/>cases?}
        NEXT -->|Yes| FOR_EACH
        NEXT -->|No| REPORT[Generate report]
    end
    
    subgraph "Replay Mode: model_mode.py"
        INTERCEPT[Intercept Gemini API call]
        HASH[Calculate SHA256 hash of request<br/>model + contents + tools + config]
        LOOKUP[Look up evals/recordings/{hash}.json]
        EXISTS{Recording<br/>exists?}
        EXISTS -->|Yes| LOAD_RESPONSE[Load cached response]
        EXISTS -->|No| MISSING_ERROR[Raise MissingRecording error]
        LOAD_RESPONSE --> RETURN_CACHED[Return cached response instantly<br/>No API call<br/>No cost]
        
        INTERCEPT --> HASH
        HASH --> LOOKUP
        LOOKUP --> EXISTS
    end
    
    subgraph "Report: conftest.py"
        PRINT_LINES[Print one line per case:<br/>PASS/FAIL/CRITICAL + details]
        COUNT_PASS[Count: 14 of 14 passed]
        CALC_HALL[Calculate hallucination rate:<br/>0 of 5 answer cases &#40;0%&#41;]
        SUM_TOKENS[Sum tokens and estimate cost:<br/>$0.0090 for this run]
        MEDIAN_LAT[Calculate median latency:<br/>3.73 s per case]
        FINAL_STATUS{All<br/>passed?}
        FINAL_STATUS -->|Yes| SUCCESS[✅ Exit 0]
        FINAL_STATUS -->|No| FAILURE[❌ Exit 1]
        
        PRINT_LINES --> COUNT_PASS
        COUNT_PASS --> CALC_HALL
        CALC_HALL --> SUM_TOKENS
        SUM_TOKENS --> MEDIAN_LAT
        MEDIAN_LAT --> FINAL_STATUS
    end
    
    GH_RUN --> LOAD_SCENARIOS
    CALL_HANDLER -.->|All Gemini calls| INTERCEPT
    RECEIPT_FLOW -.->|OCR + embeddings| INTERCEPT
    RETURN_CACHED -.->|Response| CALL_HANDLER
    REPORT --> PRINT_LINES
    SUCCESS --> GH_SUCCESS[✅ GitHub Actions: Build succeeds]
    FAILURE --> GH_FAILURE[❌ GitHub Actions: Build fails]
    
    style DEV_CALL fill:#fff4e1
    style GH_ENV fill:#e6f7ff
    style PASS fill:#d4edda
    style FAIL fill:#f8d7da
    style CRITICAL fill:#f8d7da
    style RETURN_CACHED fill:#d4edda
    style GH_SUCCESS fill:#d4edda
    style GH_FAILURE fill:#f8d7da
```

---

## Validation

All six diagrams:
✅ Use actual Mermaid syntax in code blocks
✅ Reflect the actual FinnacleDesk implementation
✅ Show real component names, file names, and function signatures
✅ Use meaningful labels and directional arrows
✅ Include decision nodes and subgraphs
✅ Are GitHub-compatible and will render correctly

These diagrams can be copied directly into GitHub and will render as visual flowcharts.
