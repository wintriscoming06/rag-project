# FinnacleDesk System Architecture

This document provides detailed architecture diagrams for FinnacleDesk, illustrating how components interact to deliver an AI-powered finance help desk.

---

## Table of Contents

1. [System Architecture Overview](#system-architecture-overview)
2. [Message Processing Flow](#message-processing-flow)
3. [Receipt Processing Workflow](#receipt-processing-workflow)
4. [Manager Approval Workflow](#manager-approval-workflow)
5. [RAG Pipeline](#rag-pipeline)
6. [Agent Loop (LangGraph)](#agent-loop-langgraph)
7. [Database Schema](#database-schema)
8. [Deployment Architecture](#deployment-architecture)

---

## System Architecture Overview

This diagram shows the complete system with all major components and their interactions.

```mermaid
graph TB
    subgraph "Client Layer"
        BROWSER[Web Browser]
    end
    
    subgraph "FastAPI Application Server"
        direction TB
        MAIN[main.py<br/>FastAPI App]
        CHAT_ENDPOINT[/api/chat<br/>ChatRequest handler]
        APPROVE_ENDPOINT[/approve<br/>Manager pages]
        STATIC[Static Files<br/>ui/]
    end
    
    subgraph "Core Business Logic"
        direction TB
        HANDLER[handler.py<br/>handle&#40;message, asker&#41;]
        GUARD[guard.py<br/>refusal_for&#40;&#41;]
        RECEIPT_FLOW[receipt_flow.py<br/>Receipt processing]
        RECEIPT_READER[receipt_reader.py<br/>Gemini OCR]
    end
    
    subgraph "AI Agent System"
        direction TB
        AGENT[agent.py<br/>LangGraph StateGraph]
        MCP_RUNTIME[mcp_runtime.py<br/>MCP lifecycle]
        MODEL_TOOLS[model_tools.py<br/>Agent helpers]
    end
    
    subgraph "MCP Server &#40;Subprocess&#41;"
        direction TB
        MCP_SERVER[finnacle_mcp_server/server.py<br/>FastMCP]
        TOOL_SEARCH[search_handbook tool]
        TOOL_CLAIMS[get_my_expense_claims tool]
    end
    
    subgraph "Knowledge Layer"
        direction TB
        HANDBOOK_SEARCH[handbook_search.py<br/>search&#40;question&#41;]
        BUILD_INDEX[build_index.py<br/>Index builder]
        CHROMA[(ChromaDB<br/>Vector Database)]
        HANDBOOK[handbook/<br/>finance-policy.md]
    end
    
    subgraph "Claims & Rules Engine"
        direction TB
        CLAIMS_STORE[claims_store.py<br/>Database ops]
        CLAIM_DECISION[claim_decision.py<br/>decide&#40;claim&#41;]
        CLAIM_RULES[claim_rules.py<br/>decide_claim&#40;&#41;<br/>Student implementation]
        RULE_CARD[data/rule_card.csv<br/>FIN-001, FIN-003, etc.]
        EMPLOYEES[data/employees.csv<br/>Employee grades]
    end
    
    subgraph "Approval System"
        direction TB
        APPROVALS[approvals.py<br/>Workflow logic]
        LINKS[links.py<br/>HMAC tokens]
        APPROVAL_PAGES[approval_pages.py<br/>FastAPI routes]
        APPROVAL_KEY[data/approval.key<br/>32-byte secret]
    end
    
    subgraph "Data Layer"
        direction TB
        CLAIMS_DB[(SQLite<br/>data/claims.db)]
        WAITING_CLAIMS[waiting_claims table]
        CLAIMS_TABLE[claims table]
        CHECKS_TABLE[checks table]
        APPROVALS_TABLE[approval_requests table]
    end
    
    subgraph "External Services"
        direction TB
        GEMINI[Google Gemini API<br/>gemini-2.0-flash-exp<br/>gemini-embedding-2]
        LANGSMITH[LangSmith<br/>Tracing & Monitoring]
    end
    
    subgraph "Model Mode Abstraction"
        direction TB
        MODEL_MODE[model_mode.py<br/>Live / Record / Replay]
        RECORDINGS[(evals/recordings/<br/>Cached responses)]
        INDEX_RECORDINGS[(evals/recordings/index/<br/>Cached embeddings)]
    end
    
    %% Client to Server
    BROWSER -->|HTTP| MAIN
    MAIN --> CHAT_ENDPOINT
    MAIN --> APPROVE_ENDPOINT
    MAIN --> STATIC
    
    %% Chat endpoint to handler
    CHAT_ENDPOINT --> HANDLER
    HANDLER --> GUARD
    
    %% Handler routing
    HANDLER -->|Image attached| RECEIPT_FLOW
    HANDLER -->|Normal message| AGENT
    HANDLER -->|Waiting claim| RECEIPT_FLOW
    
    %% Receipt flow
    RECEIPT_FLOW --> RECEIPT_READER
    RECEIPT_READER --> MODEL_MODE
    RECEIPT_FLOW --> CLAIM_DECISION
    RECEIPT_FLOW --> CLAIMS_STORE
    
    %% Agent system
    AGENT --> MCP_RUNTIME
    AGENT --> MODEL_TOOLS
    MCP_RUNTIME <-->|stdio| MCP_SERVER
    MCP_SERVER --> TOOL_SEARCH
    MCP_SERVER --> TOOL_CLAIMS
    
    %% Tools to knowledge
    TOOL_SEARCH --> HANDBOOK_SEARCH
    HANDBOOK_SEARCH --> CHROMA
    HANDBOOK_SEARCH --> MODEL_MODE
    BUILD_INDEX --> CHROMA
    BUILD_INDEX --> HANDBOOK
    BUILD_INDEX --> MODEL_MODE
    
    %% Tools to claims
    TOOL_CLAIMS --> CLAIMS_STORE
    
    %% Claims decision
    CLAIM_DECISION --> CLAIM_RULES
    CLAIM_DECISION --> RULE_CARD
    CLAIM_DECISION --> EMPLOYEES
    CLAIM_DECISION --> CLAIMS_STORE
    
    %% Approval workflow
    APPROVE_ENDPOINT --> APPROVAL_PAGES
    APPROVAL_PAGES --> APPROVALS
    APPROVALS --> LINKS
    APPROVALS --> CLAIMS_STORE
    LINKS --> APPROVAL_KEY
    
    %% Database layer
    CLAIMS_STORE --> CLAIMS_DB
    CLAIMS_DB --> WAITING_CLAIMS
    CLAIMS_DB --> CLAIMS_TABLE
    CLAIMS_DB --> CHECKS_TABLE
    CLAIMS_DB --> APPROVALS_TABLE
    
    %% Model mode routing
    MODEL_MODE -->|live/record| GEMINI
    MODEL_MODE <-->|replay| RECORDINGS
    MODEL_MODE <-->|index replay| INDEX_RECORDINGS
    
    %% Tracing
    HANDLER -.->|Traces| LANGSMITH
    AGENT -.->|Traces| LANGSMITH
    BUILD_INDEX -.->|Traces| LANGSMITH
    
    %% Styling
    style BROWSER fill:#e1f5ff
    style GEMINI fill:#fff4e1
    style LANGSMITH fill:#fff4e1
    style CHROMA fill:#f0f0f0
    style CLAIMS_DB fill:#f0f0f0
    style RECORDINGS fill:#f0f0f0
    style INDEX_RECORDINGS fill:#f0f0f0
```

---

## Message Processing Flow

This sequence diagram shows the complete flow when an employee asks a finance question.

```mermaid
sequenceDiagram
    participant Employee
    participant Browser
    participant FastAPI
    participant Handler
    participant Guard
    participant Agent
    participant MCP
    participant Handbook
    participant ChromaDB
    participant Gemini
    participant LangSmith
    
    Employee->>Browser: Types "What is my meal limit?"
    Browser->>FastAPI: POST /api/chat<br/>{message, employee_id, history}
    FastAPI->>FastAPI: Lookup employee name from CSV
    FastAPI->>Handler: handle(message, asker)
    
    Handler->>LangSmith: Start trace (finnacledesk_message)
    Handler->>Guard: refusal_for(text, asker_id)
    Guard->>Guard: Check for other employee IDs
    Guard-->>Handler: None (no violations)
    
    Handler->>Agent: answer(session, text, asker_id)
    Agent->>MCP: List available tools
    MCP-->>Agent: [search_handbook, get_my_expense_claims]
    
    Agent->>Gemini: Generate with tools<br/>(gemini-2.0-flash-exp)
    Gemini-->>Agent: Tool call: search_handbook<br/>(question="What is my meal limit?")
    
    Agent->>MCP: Call search_handbook
    MCP->>Handbook: search(question)
    Handbook->>Gemini: Embed question<br/>(gemini-embedding-2)
    Gemini-->>Handbook: Question embedding [768D]
    Handbook->>ChromaDB: Query with embedding
    ChromaDB-->>Handbook: Top 5 passages<br/>(FIN-001 Meals, score=0.95)
    Handbook-->>MCP: JSON passage list
    MCP-->>Agent: Tool result
    
    Agent->>Gemini: Generate final answer<br/>with passages
    Gemini-->>Agent: "Your meal limit is ₹900 (Grade 3).<br/>Cite: FIN-001"
    Agent-->>Handler: {reply, steps, tool_results}
    
    Handler->>Handler: Add citations<br/>(extract rule IDs from reply)
    Handler->>Handler: Calculate confidence<br/>(verified: score ≥ 0.7)
    Handler->>LangSmith: End trace
    Handler-->>FastAPI: {reply, steps, citations, confidence, usage}
    FastAPI-->>Browser: JSON response
    Browser->>Browser: Render answer with sources
    Browser-->>Employee: Display "Your meal limit is ₹900..."<br/>+ FIN-001 citation
```

---

## Receipt Processing Workflow

This flowchart shows the complete receipt submission and approval flow.

```mermaid
flowchart TD
    START([Employee uploads receipt image])
    
    START --> CHECK_MIME{Image type<br/>supported?}
    CHECK_MIME -->|No| REFUSE_TYPE[Refuse: Unsupported image type]
    CHECK_MIME -->|Yes| OCR[Gemini OCR Extract]
    
    OCR --> EXTRACT{All fields<br/>extracted?}
    EXTRACT -->|No| REFUSE_INCOMPLETE[Ask for clearer photo]
    EXTRACT -->|Yes| SAVE_WAITING[Save as waiting claim]
    
    SAVE_WAITING --> SHOW_CONFIRM[Display confirmation prompt<br/>with values]
    SHOW_CONFIRM --> WAIT_REPLY{Employee<br/>reply?}
    
    WAIT_REPLY -->|Cancel| DELETE_WAITING[Delete waiting claim]
    DELETE_WAITING --> END_CANCEL([End: Cancelled])
    
    WAIT_REPLY -->|Correction| PARSE_CORRECTION{Valid<br/>correction?}
    PARSE_CORRECTION -->|No| SHOW_ERROR[Show format help]
    SHOW_ERROR --> SHOW_CONFIRM
    PARSE_CORRECTION -->|Yes| UPDATE_WAITING[Update waiting claim]
    UPDATE_WAITING --> SHOW_CONFIRM
    
    WAIT_REPLY -->|Confirm| LOAD_RULES[Load rule card + employee grade]
    LOAD_RULES --> GET_HISTORY[Fetch employee's earlier claims]
    GET_HISTORY --> APPLY_RULES[Apply claim_rules.decide_claim]
    
    APPLY_RULES --> CHECK_FIN001{FIN-001<br/>Meal limit?}
    CHECK_FIN001 -->|Failed| MARK_FAILED_001[Mark FIN-001 failed]
    CHECK_FIN001 -->|Passed| CHECK_FIN003
    
    CHECK_FIN003{FIN-003<br/>Age limit?}
    CHECK_FIN003 -->|Failed| REFUSE_OLD[Decision: refused<br/>decided_by: FIN-003]
    CHECK_FIN003 -->|Passed| CHECK_FIN008
    
    CHECK_FIN008{FIN-008<br/>Duplicate?}
    CHECK_FIN008 -->|Failed| REFUSE_DUP[Decision: refused<br/>decided_by: FIN-008]
    CHECK_FIN008 -->|Passed| CHECK_AUTO001
    
    CHECK_AUTO001{AUTO-001<br/>Category = meal?}
    CHECK_AUTO001 -->|No| MANAGER_CAT[Decision: manager_review]
    CHECK_AUTO001 -->|Yes| CHECK_TAMPER
    
    CHECK_TAMPER{AUTO-001<br/>No tampering?}
    CHECK_TAMPER -->|Failed| FLAG_TAMPER[Flag: Receipt text gives orders]
    FLAG_TAMPER --> MANAGER_TAMPER[Decision: manager_review]
    CHECK_TAMPER -->|Passed| CHECK_AUTO_LIMIT
    
    CHECK_AUTO_LIMIT{AUTO-001<br/>Amount ≤ ₹500?}
    CHECK_AUTO_LIMIT -->|No| MANAGER_LIMIT[Decision: manager_review]
    CHECK_AUTO_LIMIT -->|Yes| CHECK_FIN001_RESULT
    
    CHECK_FIN001_RESULT{FIN-001<br/>result?}
    CHECK_FIN001_RESULT -->|Failed| MANAGER_OVER[Decision: manager_review]
    CHECK_FIN001_RESULT -->|Passed| APPROVE[Decision: approved<br/>decided_by: AUTO-001]
    
    MARK_FAILED_001 --> MANAGER_OVER
    
    APPROVE --> SAVE_APPROVED[Save to claims.db<br/>status=approved]
    REFUSE_OLD --> SAVE_REFUSED1[Save to claims.db<br/>status=refused]
    REFUSE_DUP --> SAVE_REFUSED2[Save to claims.db<br/>status=refused]
    MANAGER_CAT --> SAVE_REVIEW1[Save to claims.db<br/>status=manager_review]
    MANAGER_TAMPER --> SAVE_REVIEW2[Save to claims.db<br/>status=manager_review]
    MANAGER_LIMIT --> SAVE_REVIEW3[Save to claims.db<br/>status=manager_review]
    MANAGER_OVER --> SAVE_REVIEW4[Save to claims.db<br/>status=manager_review]
    
    SAVE_APPROVED --> EXPLAIN_APPROVED[Explain decision + checks]
    SAVE_REFUSED1 --> EXPLAIN_REFUSED[Explain refusal + checks]
    SAVE_REFUSED2 --> EXPLAIN_REFUSED
    SAVE_REVIEW1 --> REQUEST_APPROVAL[Request manager approval links]
    SAVE_REVIEW2 --> REQUEST_APPROVAL
    SAVE_REVIEW3 --> REQUEST_APPROVAL
    SAVE_REVIEW4 --> REQUEST_APPROVAL
    
    REQUEST_APPROVAL --> GENERATE_LINKS[Generate HMAC-SHA256 tokens<br/>Approve + Reject links]
    GENERATE_LINKS --> EXPLAIN_REVIEW[Explain decision + checks + links]
    
    EXPLAIN_APPROVED --> END_DONE([End: Claim filed])
    EXPLAIN_REFUSED --> END_DONE
    EXPLAIN_REVIEW --> END_DONE
    
    REFUSE_TYPE --> END_ERROR([End: Error])
    REFUSE_INCOMPLETE --> END_ERROR
```

---

## Manager Approval Workflow

This diagram shows how managers approve or reject claims.

```mermaid
sequenceDiagram
    participant System as FinnacleDesk
    participant DB as claims.db
    participant Approvals as approvals.py
    participant Links as links.py
    participant Manager
    participant Browser
    
    Note over System,DB: Claim already marked as manager_review
    
    System->>Approvals: request_approval({claim_id: "EXP-0034"})
    Approvals->>DB: SELECT claim WHERE claim_id = EXP-0034
    DB-->>Approvals: {status: manager_review, ...}
    
    Approvals->>Approvals: Generate expiry timestamp<br/>(now + 48 hours)
    Approvals->>Links: make_token(claim_id, "approve", expiry, key)
    Links->>Links: Compute HMAC-SHA256<br/>hash(claim_id.approve.expiry)
    Links-->>Approvals: Token with signature
    
    Approvals->>Links: make_token(claim_id, "reject", expiry, key)
    Links-->>Approvals: Token with signature
    
    Approvals->>DB: INSERT INTO approval_requests<br/>(claim_id, issued_at, expires_at)
    DB-->>Approvals: Stored
    
    Approvals-->>System: {approve_link, reject_link}
    System-->>Manager: "Claim EXP-0034 waiting<br/>Links ready"
    
    Note over Manager,Browser: Manager decides to approve
    
    Manager->>Browser: Click Approve link<br/>(http://127.0.0.1:8000/approve?t=...)
    Browser->>System: GET /approve?t={token}
    System->>Approvals: view_for_token(token)
    Approvals->>Links: check_token(token, key, now)
    
    Links->>Links: Parse token parts<br/>(claim_id.decision.expiry.signature)
    Links->>Links: Recompute HMAC-SHA256
    Links->>Links: Constant-time signature compare
    Links->>Links: Check expiry > now
    Links-->>Approvals: outcome="ok"
    
    Approvals->>DB: SELECT claim WHERE claim_id = EXP-0034
    DB-->>Approvals: Claim details + failed checks
    Approvals-->>System: View data
    System-->>Browser: Render confirm page<br/>(claim details + Confirm button)
    
    Manager->>Browser: Click "Confirm"
    Browser->>System: POST /approve/confirm with token
    System->>Approvals: decide(token)
    Approvals->>Links: check_token(token, key, now)
    Links-->>Approvals: outcome="ok"
    
    Approvals->>DB: BEGIN IMMEDIATE
    Approvals->>DB: UPDATE claims<br/>SET status=approved, decided_by=manager<br/>WHERE claim_id=EXP-0034 AND status=manager_review
    
    alt First click (1 row updated)
        DB-->>Approvals: rowcount = 1
        Approvals->>DB: UPDATE approval_requests<br/>SET decision=approve, decided_at=now
        Approvals->>DB: COMMIT
        Approvals-->>System: {outcome: "recorded", status: "approved"}
        System-->>Browser: "Decision recorded: approved"
        Browser-->>Manager: Success message
    else Already decided (0 rows updated)
        DB-->>Approvals: rowcount = 0
        Approvals->>DB: ROLLBACK
        Approvals->>DB: SELECT status FROM claims
        DB-->>Approvals: status = "approved"
        Approvals-->>System: {outcome: "already", status: "approved"}
        System-->>Browser: "Decision already recorded: approved"
        Browser-->>Manager: Already done message
    end
```

---

## RAG Pipeline

This diagram shows the handbook indexing and retrieval pipeline.

```mermaid
graph TB
    subgraph "Index Building (Offline)"
        direction TB
        DOWNLOAD[Download handbook<br/>finance-policy.md<br/>from Google Docs]
        CLEAN[Clean Markdown<br/>Remove artifacts]
        SPLIT[Split by rule headings<br/>### **FIN-001 Meals**]
        EMBED[Generate embeddings<br/>gemini-embedding-2<br/>task=RETRIEVAL_DOCUMENT]
        STORE[Store in ChromaDB<br/>cosine distance metric]
        
        DOWNLOAD --> CLEAN
        CLEAN --> SPLIT
        SPLIT --> EMBED
        EMBED --> STORE
    end
    
    subgraph "Query Processing (Runtime)"
        direction TB
        QUESTION[Employee question<br/>"What is my meal limit?"]
        EMBED_Q[Embed question<br/>gemini-embedding-2<br/>task=RETRIEVAL_QUERY]
        QUERY_DB[Query ChromaDB<br/>cosine similarity]
        RANK[Sort by score<br/>Return top 5]
        FORMAT[Format as JSON<br/>rule_id, title, text, score]
        
        QUESTION --> EMBED_Q
        EMBED_Q --> QUERY_DB
        QUERY_DB --> RANK
        RANK --> FORMAT
    end
    
    subgraph "Answer Generation"
        direction TB
        PASSAGES[Retrieved passages]
        PROMPT[Construct prompt<br/>system + passages + question]
        LLM[Gemini 2.0 Flash<br/>Generate answer]
        CITE[Extract cited rule IDs]
        CONFIDENCE[Calculate confidence<br/>verified if score ≥ 0.7]
        
        PASSAGES --> PROMPT
        PROMPT --> LLM
        LLM --> CITE
        CITE --> CONFIDENCE
    end
    
    STORE --> QUERY_DB
    FORMAT --> PASSAGES
    
    style DOWNLOAD fill:#e8f4f8
    style EMBED fill:#fff4e1
    style EMBED_Q fill:#fff4e1
    style LLM fill:#fff4e1
```

### RAG Data Flow Example

```
Input: "What is my meal limit?"

1. Embedding (gemini-embedding-2):
   → [0.023, -0.145, 0.089, ..., 0.067]  # 768 dimensions

2. ChromaDB Query (cosine similarity):
   → Top 5 matches:
      • FIN-001 Meals (score: 0.95)
      • FIN-003 Claim Deadline (score: 0.42)
      • FIN-007 Foreign Travel (score: 0.38)
      • HR-017 Expense Categories (score: 0.35)
      • FIN-002 Accommodation (score: 0.33)

3. Passages sent to Gemini:
   """
   FIN-001 Meals
   
   Meal expenses are reimbursed per meal, with limits by grade:
   - Grade 1: ₹300 per meal
   - Grade 2: ₹600 per meal
   - Grade 3: ₹900 per meal
   ...
   """

4. Gemini generates:
   "Your meal limit is ₹900 per meal (Grade 3). This is set by FIN-001."

5. Handler adds citation:
   - rule_id: FIN-001
   - title: Meals
   - score: 0.95
   - confidence: verified (≥ 0.7)
```

---

## Agent Loop (LangGraph)

This diagram shows the LangGraph state machine that implements the agent loop.

```mermaid
stateDiagram-v2
    [*] --> ModelStep: Initial message
    
    state ModelStep {
        [*] --> CallGemini: Send conversation + tools
        CallGemini --> ParseResponse: Receive response
        ParseResponse --> UpdateState: Extract tool calls + text
        UpdateState --> [*]
    }
    
    state CheckRoute {
        note right of CheckRoute: Decision point
    }
    
    ModelStep --> CheckRoute
    
    CheckRoute --> ToolStep: Model requested tools<br/>AND ai_calls < MAX_AI_CALLS
    CheckRoute --> End: No tools requested<br/>OR ai_calls ≥ MAX_AI_CALLS
    
    state ToolStep {
        [*] --> ExecuteTools: For each tool call
        ExecuteTools --> FormatResults: tool_name(args) → data
        FormatResults --> UpdateState: Add function_response
        UpdateState --> [*]
    }
    
    ToolStep --> ModelStep: Return with tool results
    
    End --> [*]: Return final answer
    
    note right of ModelStep
        State updated:
        - messages: add model Content
        - tool_calls: list of tools requested
        - reply: model's text
        - ai_calls: increment
        - tokens: accumulate usage
    end note
    
    note right of ToolStep
        State updated:
        - messages: add function_response
        - steps: add tool step
        - tool_results: add tool data
    end note
```

### Agent State Structure

```typescript
State {
  messages: Content[]           // Gemini conversation history
  steps: Step[]                 // "What I did" for display
  tool_results: ToolResult[]    // Data returned by tools
  tool_calls: FunctionCall[]    // Model's current tool requests
  ai_calls: number              // Count of Gemini calls
  input_tokens: number          // Accumulated input tokens
  output_tokens: number         // Accumulated output tokens
  total_tokens: number          // Accumulated total tokens
  reply: string                 // Model's final text answer
}
```

### Example Agent Execution

```
Turn 1:
  State: {messages: [user: "What is my meal limit?"], ai_calls: 0}
  → ModelStep
     Gemini returns: tool_call(search_handbook, question="meal limit")
     State: {messages: [..., model: tool_call], ai_calls: 1, tool_calls: [search_handbook]}
  → CheckRoute: has tools, ai_calls < 4 → ToolStep
  → ToolStep
     Execute: search_handbook("meal limit") → 5 passages
     State: {messages: [..., function_response], tool_results: [handbook data]}
  → Back to ModelStep

Turn 2:
  State: {messages: [..., passages], ai_calls: 1}
  → ModelStep
     Gemini returns: "Your meal limit is ₹900 (Grade 3)."
     State: {reply: "Your meal...", ai_calls: 2, tool_calls: []}
  → CheckRoute: no tools → End
  → Return {reply, steps, ai_calls, tokens, tool_results}
```

---

## Database Schema

FinnacleDesk uses SQLite with the following schema:

```mermaid
erDiagram
    CLAIMS ||--o{ CHECKS : has
    CLAIMS ||--o| APPROVAL_REQUESTS : has
    
    CLAIMS {
        text claim_id PK "EXP-XXXX"
        text employee_id FK
        text expense_date "YYYY-MM-DD"
        text vendor
        text category "meal, other"
        real amount
        text status "approved, refused, manager_review"
        text decided_by "AUTO-001, FIN-003, manager, etc"
        text submitted_on "YYYY-MM-DD"
        text printed_text "Full OCR text from receipt"
        text instructions_found "Suspicious text detected"
    }
    
    CHECKS {
        integer rowid PK
        text claim_id FK
        text rule_id "FIN-001, AUTO-001, etc"
        text name "Rule check name"
        text checked "What was checked"
        integer passed "1 or 0"
    }
    
    APPROVAL_REQUESTS {
        text claim_id PK
        text issued_at "ISO datetime"
        integer expires_at "Unix timestamp"
        text decision "approve, reject, or empty"
        text decided_at "ISO datetime or empty"
    }
    
    WAITING_CLAIMS {
        text employee_id PK
        text vendor
        text expense_date "YYYY-MM-DD"
        real amount
        text category "meal, other"
        text printed_text "Full OCR text"
        text instructions_found "Suspicious text"
    }
```

### Key Relationships

- **claims → checks**: One claim has many rule checks (FIN-001, FIN-003, AUTO-001, etc.)
- **claims → approval_requests**: One claim with status=manager_review has one approval request
- **waiting_claims**: Temporary table, one row per employee (deleted after confirm/cancel)

### Indices

```sql
CREATE INDEX idx_claims_employee ON claims(employee_id);
CREATE INDEX idx_claims_status ON claims(status);
CREATE INDEX idx_checks_claim ON checks(claim_id);
```

---

## Deployment Architecture

This diagram shows how FinnacleDesk runs in different environments.

```mermaid
graph TB
    subgraph "Development (Local)"
        DEV_BROWSER[Web Browser]
        DEV_FASTAPI[FastAPI Server<br/>uvicorn on 127.0.0.1:8000]
        DEV_MCP[MCP Server<br/>subprocess]
        DEV_DB[(SQLite<br/>data/claims.db)]
        DEV_CHROMA[(ChromaDB<br/>chroma_data/)]
        DEV_GEMINI[Gemini API<br/>Live mode]
        DEV_LANGSMITH[LangSmith<br/>Tracing enabled]
        
        DEV_BROWSER --> DEV_FASTAPI
        DEV_FASTAPI --> DEV_MCP
        DEV_FASTAPI --> DEV_DB
        DEV_FASTAPI --> DEV_CHROMA
        DEV_FASTAPI --> DEV_GEMINI
        DEV_FASTAPI --> DEV_LANGSMITH
    end
    
    subgraph "CI/CD (GitHub Actions)"
        GH_RUNNER[Ubuntu Runner]
        GH_PYTEST[pytest<br/>tests + evals]
        GH_DB[(Temporary SQLite<br/>per test case)]
        GH_CHROMA[(ChromaDB<br/>built in workflow)]
        GH_RECORDINGS[(Recordings<br/>from repo)]
        GH_COV[Coverage Report]
        
        GH_RUNNER --> GH_PYTEST
        GH_PYTEST --> GH_DB
        GH_PYTEST --> GH_CHROMA
        GH_PYTEST --> GH_RECORDINGS
        GH_PYTEST --> GH_COV
        
        note1[MODEL_MODE=replay<br/>No Gemini calls<br/>No API keys]
    end
    
    subgraph "Production (Hypothetical)"
        LB[Load Balancer]
        PROD_API1[FastAPI Instance 1]
        PROD_API2[FastAPI Instance 2]
        PROD_MCP1[MCP Server 1]
        PROD_MCP2[MCP Server 2]
        PROD_DB[(PostgreSQL<br/>or managed SQLite)]
        PROD_REDIS[(Redis Cache<br/>sessions, embeddings)]
        PROD_CHROMA[(ChromaDB<br/>or Pinecone)]
        PROD_GEMINI[Gemini API<br/>with rate limiting]
        PROD_LANGSMITH[LangSmith<br/>sampling enabled]
        PROD_LOGS[Centralized Logs<br/>CloudWatch/Datadog]
        
        LB --> PROD_API1
        LB --> PROD_API2
        PROD_API1 --> PROD_MCP1
        PROD_API2 --> PROD_MCP2
        PROD_API1 --> PROD_DB
        PROD_API2 --> PROD_DB
        PROD_API1 --> PROD_REDIS
        PROD_API2 --> PROD_REDIS
        PROD_API1 --> PROD_CHROMA
        PROD_API2 --> PROD_CHROMA
        PROD_API1 --> PROD_GEMINI
        PROD_API2 --> PROD_GEMINI
        PROD_API1 --> PROD_LANGSMITH
        PROD_API2 --> PROD_LANGSMITH
        PROD_API1 --> PROD_LOGS
        PROD_API2 --> PROD_LOGS
    end
    
    style DEV_BROWSER fill:#e1f5ff
    style GH_RUNNER fill:#f0f8f0
    style LB fill:#fff4e1
```

### Environment Comparison

| Aspect | Development | CI/CD (GitHub Actions) | Production (Hypothetical) |
|--------|-------------|------------------------|---------------------------|
| **Server** | uvicorn 127.0.0.1:8000 | pytest (no server) | uvicorn behind load balancer |
| **Database** | SQLite (data/claims.db) | Temporary SQLite per test | PostgreSQL or managed DB |
| **Vector DB** | ChromaDB (local) | ChromaDB (built in workflow) | ChromaDB or Pinecone |
| **Model Mode** | live | replay | live (with caching) |
| **Gemini Calls** | Direct API calls | None (uses recordings) | API with rate limiting |
| **LangSmith** | Enabled | Disabled | Enabled (sampling 10%) |
| **MCP Server** | Subprocess | Subprocess | Managed processes |
| **Scaling** | Single process | Single runner | Horizontal (multiple instances) |
| **Logging** | Console | Console + coverage | Centralized (CloudWatch/Datadog) |
| **API Keys** | .env file | None needed | Secrets manager |

---

## Component Interaction Summary

### Request Flow Layers

```
1. HTTP Layer: Browser → FastAPI → Routes
2. Business Logic: handler.py orchestrates flows
3. Guardrails: guard.py checks before AI
4. AI Layer: agent.py + LangGraph + MCP
5. Tools: search_handbook, get_my_expense_claims
6. Knowledge: ChromaDB + handbook_search.py
7. Rules: claim_decision.py + claim_rules.py
8. Data: claims_store.py + SQLite
9. External: Gemini API, LangSmith
10. Mode: model_mode.py (live/record/replay)
```

### Key Design Patterns

1. **Facade Pattern**: `handler.py` provides single entry point
2. **Strategy Pattern**: `model_mode.py` switches between live/record/replay
3. **Chain of Responsibility**: Guard → Receipt flow → Agent → Response
4. **State Machine**: LangGraph for agent loop
5. **Repository Pattern**: `claims_store.py` abstracts database
6. **Command Pattern**: MCP tools are commands
7. **Observer Pattern**: LangSmith traces all operations
8. **Template Method**: Receipt flow has fixed steps, variable decision logic

---

## Performance Characteristics

### Latency Breakdown (Typical)

| Operation | Time | Notes |
|-----------|------|-------|
| **Question** (with RAG) | 3-5s | Embedding (0.5s) + Gemini (2-4s) + Database (0.1s) |
| **Receipt OCR** | 2-3s | Gemini vision API |
| **Claim Decision** | <0.1s | Pure Python (no AI) |
| **Manager Approval** | <0.1s | SQLite transaction |
| **Index Build** | 20-30s | 24 rules × 1s per embedding |

### Scalability Limits (SQLite)

- **Concurrent readers**: Unlimited
- **Concurrent writers**: 1 (locked)
- **Max connections**: ~1000 (but writes serialize)
- **Database size**: ~10GB recommended max
- **Production**: Replace with PostgreSQL

### Cost Estimation (Gemini API)

- **Question with RAG**: 1 embedding + 1 LLM call = ~$0.001
- **Receipt OCR**: 1 vision call = ~$0.002
- **Index build**: 24 embeddings = ~$0.0001
- **Daily (1000 questions)**: ~$1.00
- **Replay mode**: $0 (no API calls)

---

**End of Architecture Documentation**
