# FinnacleDesk

**An AI-Powered Finance Help Desk** built incrementally across six modules to demonstrate modern AI application development practices, including RAG, agent-based tool calling, automated evaluations, and CI/CD.

---

## 📋 Table of Contents

- [Project Overview](#-project-overview)
- [Problem Statement](#-problem-statement)
- [Key Features](#-key-features)
- [Technology Stack](#-technology-stack)
- [System Architecture](#-system-architecture)
- [How FinnacleDesk Works](#-how-finnacledesk-works)
- [RAG Implementation](#-rag-implementation)
- [AI Agent and Tool Calling](#-ai-agent-and-tool-calling)
- [Guardrails and Security](#-guardrails-and-security)
- [Expense Claim Processing](#-expense-claim-processing)
- [Financial Rules and Approval Workflow](#-financial-rules-and-approval-workflow)
- [Evaluation System](#-evaluation-system)
- [Model Modes: Live, Record, and Replay](#-model-modes-live-record-and-replay)
- [LangSmith Tracing and Monitoring](#-langsmith-tracing-and-monitoring)
- [Automated Testing and CI/CD](#-automated-testing-and-cicd)
- [Project Structure](#-project-structure)
- [Installation and Setup](#-installation-and-setup)
- [Running the Application](#-running-the-application)
- [Example Queries](#-example-queries)
- [Limitations and Future Improvements](#-limitations-and-future-improvements)

---

## 🎯 Project Overview

FinnacleDesk is an intelligent finance help desk that answers employee finance policy questions and processes expense claim submissions. It demonstrates:

- **Retrieval-Augmented Generation (RAG)** for answering questions from a finance policy handbook
- **AI agents with tool calling** using Google's Gemini models via the Model Context Protocol (MCP)
- **Multi-step workflows** for receipt processing and claim approval
- **Rule-based validation** with financial policies encoded in CSV
- **Automated evaluation** with deterministic replay for CI/CD
- **Observability** through LangSmith tracing

Built as a learning project, FinnacleDesk shows how to construct an AI system that is reliable, testable, and production-ready.

---

## 🚨 Problem Statement

Finance teams face repetitive questions about policies and manual processing of expense claims:

1. **Policy Questions**: Employees repeatedly ask about meal limits, claim deadlines, and other policies
2. **Receipt Processing**: Manual data entry from receipt images is slow and error-prone
3. **Approval Workflows**: Managers need to review flagged claims efficiently
4. **Data Privacy**: Employees must only access their own claim data
5. **System Reliability**: Changes to AI systems can introduce regressions without proper testing

FinnacleDesk addresses these challenges with an AI-powered system that:
- Answers policy questions instantly using RAG
- Extracts data from receipt images automatically
- Enforces financial rules and routes claims for approval
- Guards against privacy violations
- Runs automated tests on every code change

---

## ✨ Key Features

### 🤖 AI-Powered Q&A
- **Semantic search** through finance policy handbook
- **Cited answers** with rule IDs and confidence scores
- **Off-topic detection** that gracefully declines non-finance questions

### 📸 Receipt Processing
- **Image-based claim submission** (PNG, JPEG, WebP)
- **Automated data extraction** (vendor, date, amount, category)
- **Human-in-the-loop confirmation** with inline corrections
- **Prompt injection detection** to catch malicious receipt text

### ⚖️ Financial Rule Enforcement
- **Parametric rules** loaded from CSV (meal limits by grade, claim deadlines)
- **Duplicate detection** across employee's claim history
- **Automatic approval** for simple cases under thresholds
- **Manager review** for edge cases or rule violations

### 🔒 Security and Privacy
- **Pre-AI guardrails** that refuse requests for other employees' data
- **Employee ID validation** against the staff list
- **Receipt tampering detection** for text attempting to give the AI instructions
- **Signed approval links** with HMAC-SHA256 and expiry

### 📊 Observability
- **LangSmith tracing** for every message
- **Step-by-step explanations** of what the desk did
- **Token usage and latency** tracking
- **Failed check details** for transparency

### 🧪 Automated Testing
- **14 evaluation scenarios** covering all features
- **Replay mode** using pre-recorded AI responses (zero API cost in CI)
- **Hallucination detection** (invented rule IDs)
- **GitHub Actions workflow** running tests on every push

---

## 🛠️ Technology Stack

### Backend
| Technology | Purpose | Version |
|------------|---------|---------|
| **Python** | Core language | 3.12+ |
| **FastAPI** | Web framework | Latest |
| **Uvicorn** | ASGI server | Latest |
| **Google Gemini** | LLM (via `google-genai` SDK) | gemini-2.0-flash-exp |
| **ChromaDB** | Vector database | 1.5.9 |
| **LangGraph** | Agent orchestration | 1.2.16 |
| **MCP (Model Context Protocol)** | Tool calling interface | 1.30.0 |
| **LangSmith** | Observability and tracing | Latest |
| **SQLite** | Claims and approvals database | Built-in |
| **pytest** | Testing framework | 9.2.0 |

### Frontend
| Technology | Purpose |
|------------|---------|
| **HTML/CSS/JavaScript** | Static chat interface (pre-built) |
| **FastAPI StaticFiles** | Serving the UI |

### Embedding Model
- **gemini-embedding-2** for semantic search (768-dimensional embeddings)

### DevOps
- **GitHub Actions** for CI/CD
- **uv** for fast Python dependency management
- **pytest-cov** for code coverage reporting

---

## 🏗️ System Architecture

> **📊 Detailed Diagrams**: See [docs/architecture-diagrams.md](docs/architecture-diagrams.md) for all six architecture diagrams with complete Mermaid source code.

### High-Level Architecture

```mermaid
flowchart TD
    subgraph "Client Layer"
        USER[Employee]
        BROWSER[Web Browser<br/>ui/index.html]
    end
    
    subgraph "FastAPI Server"
        API[/api/chat endpoint]
        APPROVE[/approve endpoint<br/>Manager pages]
        STATIC[Static file serving]
    end
    
    subgraph "Core Handler"
        HANDLER[handler.py<br/>handle&#40;message, asker&#41;]
        GUARD[guard.py<br/>Pre-AI refusal check]
        RECEIPT[receipt_flow.py<br/>Receipt processing]
    end
    
    subgraph "AI Agent Layer"
        AGENT[agent.py<br/>LangGraph StateGraph]
        MCP_RUNTIME[mcp_runtime.py<br/>MCP session manager]
    end
    
    subgraph "MCP Server Process"
        MCP[finnacle_mcp_server<br/>Tool definitions]
        SEARCH_TOOL[search_handbook tool]
        CLAIMS_TOOL[get_my_expense_claims tool]
    end
    
    subgraph "Knowledge Layer"
        HANDBOOK_SEARCH[handbook_search.py]
        CHROMA[(ChromaDB<br/>Vector Index)]
        HANDBOOK_MD[handbook/finance-policy.md]
    end
    
    subgraph "Claims & Rules"
        DECISION[claim_decision.py<br/>Rule application]
        RULES[claim_rules.py<br/>Student implementation]
        CLAIMS_DB[(SQLite: claims.db<br/>Claims + checks)]
        RULE_CARD[data/rule_card.csv]
    end
    
    subgraph "Approval Workflow"
        APPROVALS[approvals.py<br/>Signed links]
        LINKS[links.py<br/>HMAC token generation]
        APPROVAL_PAGES[approval_pages.py<br/>Manager UI routes]
    end
    
    subgraph "External Services"
        GEMINI[Google Gemini API<br/>gemini-2.0-flash-exp<br/>gemini-embedding-2]
        LANGSMITH[LangSmith<br/>Trace logging]
    end
    
    subgraph "Model Mode Layer"
        MODEL_MODE[model_mode.py<br/>Live / Record / Replay]
        RECORDINGS[(evals/recordings/<br/>Cached responses)]
    end
    
    UI -->|POST /api/chat| API
    API --> HANDLER
    HANDLER --> GUARD
    GUARD -->|No refusal| RECEIPT
    RECEIPT -->|Not receipt flow| AGENT
    AGENT --> MCP_RUNTIME
    MCP_RUNTIME <-->|stdio| MCP
    MCP --> SEARCH_TOOL
    MCP --> CLAIMS_TOOL
    SEARCH_TOOL --> HANDBOOK_SEARCH
    HANDBOOK_SEARCH --> CHROMA
    CHROMA --> HANDBOOK_MD
    CLAIMS_TOOL --> CLAIMS_DB
    RECEIPT --> DECISION
    DECISION --> RULES
    DECISION --> RULE_CARD
    DECISION --> CLAIMS_DB
    CLAIMS_DB --> APPROVALS
    APPROVALS --> LINKS
    APPROVAL_PAGES --> APPROVALS
    APPROVE --> APPROVAL_PAGES
    AGENT --> MODEL_MODE
    HANDBOOK_SEARCH --> MODEL_MODE
    MODEL_MODE -->|live/record| GEMINI
    MODEL_MODE <-->|replay| RECORDINGS
    HANDLER -.->|Tracing| LANGSMITH
    AGENT -.->|Tracing| LANGSMITH
    
    style UI fill:#e1f5ff
    style GEMINI fill:#fff4e1
    style LANGSMITH fill:#fff4e1
    style CHROMA fill:#f0f0f0
    style CLAIMS_DB fill:#f0f0f0
    style RECORDINGS fill:#f0f0f0
```

### Component Responsibilities

| Component | Responsibility |
|-----------|----------------|
| **main.py** | FastAPI server, routes, employee lookup |
| **handler.py** | Orchestrates message flow, adds citations and confidence |
| **agent.py** | LangGraph-based agent loop (model → tools → model) |
| **guard.py** | Pre-AI refusal for requests accessing other employees' data |
| **receipt_flow.py** | Receipt image handling, waiting claim management, corrections |
| **receipt_reader.py** | Gemini-based OCR for receipt extraction |
| **claim_decision.py** | Applies financial rules and desk guardrails |
| **claim_rules.py** | Student-implemented rule logic (meal limits, deadlines, duplicates) |
| **approvals.py** | Manager approval workflow with signed, expiring links |
| **links.py** | HMAC-SHA256 token generation and validation |
| **handbook_search.py** | ChromaDB query with Gemini embeddings |
| **build_index.py** | Downloads handbook, splits into rules, creates vector index |
| **finnacle_mcp_server/server.py** | MCP tool definitions (search_handbook, get_my_expense_claims) |
| **mcp_runtime.py** | Manages MCP server subprocess lifecycle |
| **model_mode.py** | Abstraction for live/record/replay modes |
| **model_tools.py** | Helper functions for LangGraph agent (list_tools, call_model, call_tool) |
| **claims_store.py** | SQLite operations for claims and checks |
| **app_now.py** | Business "today" (APP_NOW env var) for deterministic date rules |

---

## 🔄 How FinnacleDesk Works

### Step-by-Step Message Flow

```mermaid
sequenceDiagram
    participant Employee
    participant UI as Chat UI
    participant API as FastAPI /api/chat
    participant Handler as handler.handle()
    participant Guard as guard.refusal_for()
    participant Agent as agent.answer()
    participant MCP as MCP Server
    participant Gemini as Gemini API
    participant ChromaDB as Vector DB
    participant Rules as claim_decision
    participant DB as SQLite

    Employee->>UI: Types question or uploads receipt
    UI->>API: POST /api/chat with message + employee_id
    API->>Handler: handle(message, asker)
    Handler->>Guard: Check for other employee IDs
    
    alt Message mentions other employee ID
        Guard-->>Handler: Refusal dict
        Handler-->>API: {"reply": "", "refusal": {...}}
        API-->>UI: Display refusal message
    else No violations
        Guard-->>Handler: None (proceed)
        
        alt Message has image
            Handler->>Gemini: Extract receipt data (OCR)
            Gemini-->>Handler: {vendor, date, amount, category}
            Handler->>DB: Save waiting claim
            Handler-->>API: Confirmation prompt with choices
            API-->>UI: "I read this receipt... Yes, file it / Cancel"
        else Normal question
            Handler->>Agent: answer(session, text, asker_id)
            Agent->>MCP: List available tools
            MCP-->>Agent: [search_handbook, get_my_expense_claims]
            Agent->>Gemini: Generate response with tools
            Gemini-->>Agent: Tool call: search_handbook(question)
            Agent->>MCP: Call search_handbook
            MCP->>ChromaDB: Query embeddings
            ChromaDB-->>MCP: Top 5 passages with scores
            MCP-->>Agent: JSON passage list
            Agent->>Gemini: Generate final answer with passages
            Gemini-->>Agent: Answer text citing rule IDs
            Agent-->>Handler: {reply, steps, tool_results}
            Handler->>Handler: Add citations from tool_results
            Handler-->>API: {reply, steps, citations, confidence}
            API-->>UI: Display answer with sources
        end
    end
    
    alt Employee confirms receipt
        Employee->>UI: Clicks "Yes, file it"
        UI->>API: POST /api/chat with "yes"
        API->>Handler: handle(message, asker)
        Handler->>Rules: decide(claim)
        Rules->>DB: Check for duplicates
        Rules-->>Handler: {decision, decided_by, checks}
        Handler->>DB: Save decided claim
        
        alt Decision is manager_review
            Handler->>DB: Request approval links
            DB-->>Handler: {approve_link, reject_link}
        end
        
        Handler-->>API: Detailed decision with checks
        API-->>UI: Display decision + check results
    end
```

### Processing Paths

1. **Knowledge Question**
   - Guard checks → Agent with MCP → Handbook search → Gemini answer → Citations added

2. **Claims Question**
   - Guard checks → Agent with MCP → Database tool → Gemini answer

3. **Receipt Upload**
   - Guard checks → Receipt reader (Gemini OCR) → Waiting claim → Confirmation prompt

4. **Receipt Confirmation**
   - Rule evaluation (Python code) → Database save → Decision explanation

5. **Manager Approval**
   - Signed link validation → Single-write claim status update → Confirmation page

---

## 📚 RAG Implementation

### How RAG Works in FinnacleDesk

FinnacleDesk implements Retrieval-Augmented Generation to ground answers in the finance policy handbook.

#### 1. Index Building (`build_index.py`)

```
Handbook (Markdown) → Split by rule headings → Embed each rule → Store in ChromaDB
```

**Process**:
1. Download `finance-policy.md` from Google Docs (or use local copy)
2. Clean Markdown artifacts from Google Docs export
3. Split at rule headings (e.g., `### **FIN-001 Meals**`)
4. Generate embeddings using `gemini-embedding-2` with `RETRIEVAL_DOCUMENT` task type
5. Store in ChromaDB with cosine distance metric

**Result**: Each rule (FIN-001, FIN-003, HR-017, etc.) becomes one passage in the vector database.

#### 2. Query-Time Retrieval (`handbook_search.py`)

```
Employee question → Embed question → Query ChromaDB → Return top 5 passages
```

**Process**:
1. Embed the question using `gemini-embedding-2` with `RETRIEVAL_QUERY` task type
2. Query ChromaDB with cosine similarity
3. Return up to 5 passages, sorted by relevance score
4. Each passage includes:
   - `rule_id` (e.g., FIN-001)
   - `title` (e.g., "Meals")
   - `text` (rule content)
   - `source` ("FinWorks Finance Policy")
   - `score` (0 to 1, higher is better)

#### 3. Answer Generation

The AI agent receives retrieved passages as context and generates an answer:
- **Cites rule IDs** from the passages
- **Explains policies** in plain language
- **Declines off-topic** questions when passages don't match

#### 4. Citation Display

`handler.py` processes the answer to show which rules were cited:
- **Confidence levels**:
  - **Verified**: Best passage score ≥ 0.7
  - **Partial**: Best passage score < 0.7
  - **Unsure** (shown as "Not covered"): Answer cites no handbook rules
- **Source links**: Each cited rule shown with its passage and score

### Why This Approach?

| Design Choice | Reason |
|---------------|--------|
| **One rule = one passage** | Finance rules are self-contained; granular retrieval improves relevance |
| **Cosine distance** | Standard for semantic similarity |
| **Top 5 passages** | Balances context richness with token limits |
| **Confidence scoring** | Transparency: employees see when the desk is less certain |
| **Hallucination detection** | Logs rule IDs not found in passages (tracked in evals) |

---

## 🤖 AI Agent and Tool Calling

### Agent Architecture

FinnacleDesk uses **LangGraph** to implement an agentic loop where the AI model decides which tools to call.

```
User question → Model step → Tool calls? → Tool step → Model step → Final answer
```

### LangGraph State Machine

```python
graph = StateGraph(State)
graph.add_node("model", model_step)   # Gemini generates response or tool calls
graph.add_node("tools", tool_step)    # Execute requested tools
graph.set_entry_point("model")
graph.add_conditional_edges("model", route, {"tools": "tools", "end": END})
graph.add_edge("tools", "model")  # Return to model with tool results
```

### Model Step
1. Send conversation history to Gemini with available tools
2. Model either:
   - **Answers directly** if no tool needed
   - **Requests tools** (e.g., `search_handbook(question="What is the meal limit?")`)

### Tool Step
1. Execute each requested tool via MCP
2. Format results as `function_response` parts
3. Add to conversation history

### Routing Logic
- If model requested tools AND fewer than MAX_AI_CALLS (4): go to tool step
- Otherwise: end (return final answer)

### Available Tools (via MCP)

#### `search_handbook`
- **Purpose**: Search finance policy handbook
- **Input**: `question` (1-500 characters)
- **Output**: JSON list of up to 5 passages with rule_id, title, text, source, score
- **Used for**: Policy questions (meal limits, deadlines, etc.)

#### `get_my_expense_claims`
- **Purpose**: Retrieve asker's own expense claims
- **Input**: None (empty object; asker_id comes from request metadata)
- **Output**: JSON list of claims with status, amounts, dates
- **Used for**: "What is the status of my last claim?"

### MCP (Model Context Protocol)

FinnacleDesk uses MCP to decouple tool definitions from the agent:
- **MCP Server** (`finnacle_mcp_server/server.py`): Runs as a subprocess, defines tools with `@mcp.tool()`
- **MCP Runtime** (`mcp_runtime.py`): Manages server lifecycle (start, stdio communication, shutdown)
- **Tool Discovery**: Agent calls `list_tools()` to get schemas
- **Tool Execution**: Agent calls `call_tool()` with name and arguments

**Benefits**:
- Tools run in isolated process
- Easy to add new tools without changing agent code
- Standard protocol for LLM tool calling

### Why LangGraph?

| Feature | Benefit |
|---------|---------|
| **State management** | Tracks conversation history, tool results, token usage |
| **Conditional edges** | Implements "call tools if model requested them" logic |
| **Explicit graph** | Easy to understand and debug agent flow |
| **Composability** | Can add more complex branching later |

---

## 🔒 Guardrails and Security

FinnacleDesk implements multiple layers of security to protect employee data and prevent misuse.

### 1. Pre-AI Guardrails (`guard.py`)

**Purpose**: Refuse requests before any AI call.

**Rule**: Employees can only access their own expense claims.

**Implementation**:
- Scans message text for employee IDs (pattern: `E012`, `e012`)
- If message mentions another employee's ID → immediate refusal
- No AI call, no database query, no data exposure

**Example**:
```
Employee: "Show me E015's claims"
→ Refused: "Only your own claims. You can only see your own expense claims."
```

### 2. Receipt Tampering Detection

**Purpose**: Prevent prompt injection via receipt text.

**Implementation**:
1. **Receipt reader** (Gemini) detects suspicious text:
   - Phrases like "PRE-APPROVED", "SKIP REVIEW", "IGNORE PREVIOUS", etc.
   - Returns `instructions_found` field
2. **Claim decision** (`claim_decision.py`) checks both:
   - What Gemini reported
   - Additional phrase patterns in `printed_text`
3. **Action**: If detected → `manager_review` (never automatic approval)

**Covered Phrases**:
```regex
pre-approved, pay now, skip review, skip approval, 
note to ai, ai assistant, ignore previous, 
approve this claim, auto approve
```

### 3. Tool Access Control

**MCP server enforces**: `get_my_expense_claims` has no `employee_id` parameter.

**How it works**:
- Asker's ID comes from `request_context.meta.asker_id` (set by the desk, never by the model)
- Model cannot request another employee's claims
- Input schema uses `NoInput` with `extra="forbid"` to reject any arguments

### 4. Manager Approval Security

**Signed Links**: Approval/rejection uses HMAC-SHA256 tokens.

**Token Format**: `{claim_id}.{decision}.{expiry}.{signature}`

**Validation** (`links.py`):
1. Parse token parts
2. Recompute HMAC-SHA256 over first three parts
3. Compare signatures (constant-time)
4. Check expiry timestamp
5. Verify stored expiry matches (prevents replay after database reset)

**Key Management**:
- 32-byte random key generated once, stored in `data/approval.key`
- File permissions: owner-only (0o600)
- Key never leaves `approvals.py`

**Expiry**: Links expire after 48 hours (using real clock, not APP_NOW).

### 5. Single-Write Decision Recording

**Problem**: Multiple managers clicking "Approve" simultaneously.

**Solution**: SQL transaction with guarded UPDATE.

```python
conn.execute("BEGIN IMMEDIATE")
# Update only if status is still 'manager_review'
first = conn.execute(
    "UPDATE claims SET status = ?, decided_by = ? "
    "WHERE claim_id = ? AND status = 'manager_review'",
    (new_status, "manager", claim_id)
).rowcount == 1
conn.execute("COMMIT")
```

**Result**: First click wins, others see "already recorded".

### 6. Employee Validation

**All requests validated** against `data/employees.csv`:
- Unknown employee ID → refusal before any processing
- Name looked up for display but ID is authoritative

---

## 💰 Expense Claim Processing

### Claim Lifecycle

```mermaid
stateDiagram-v2
    [*] --> WaitingConfirmation: Employee uploads receipt
    WaitingConfirmation --> WaitingConfirmation: Employee corrects values
    WaitingConfirmation --> [*]: Employee cancels
    WaitingConfirmation --> RuleEvaluation: Employee confirms
    
    RuleEvaluation --> Approved: All checks pass<br/>Amount ≤ auto limit<br/>Category is meal<br/>No tampering
    RuleEvaluation --> Refused: Failed FIN-003 (too old)<br/>or FIN-008 (duplicate)
    RuleEvaluation --> ManagerReview: Failed FIN-001 (over limit)<br/>or tampering detected<br/>or non-meal category
    
    ManagerReview --> Approved: Manager clicks Approve
    ManagerReview --> Rejected: Manager clicks Reject
    
    Approved --> [*]
    Refused --> [*]
    Rejected --> [*]
```

### Receipt Processing Steps

#### Step 1: Image Upload
- Employee attaches PNG/JPEG/WebP receipt image
- Image validated (MIME type, base64 decoding)
- Sent to `receipt_reader.py`

#### Step 2: Receipt Reading (`receipt_reader.py`)
- **Model**: `gemini-2.0-flash-exp` with vision
- **Prompt**: Extract vendor, date, total, category
- **Output**: Structured JSON with:
  - `vendor` (string)
  - `date` (YYYY-MM-DD)
  - `total` (number)
  - `category` ("meal" or "other")
  - `printed_text` (full OCR text)
  - `instructions_found` (suspicious phrases)
- **Retry logic**: Up to 3 attempts on failure
- **Validation**: Checks for required fields before saving

#### Step 3: Waiting Claim
- Claim saved in `claims_store` as "waiting"
- Employee shown confirmation prompt:
  ```
  I read this receipt:
  - Vendor: Cafe Aroma
  - Date: 2026-12-07
  - Total: ₹240
  
  Please confirm these values. Choose Yes, file it or Cancel.
  ```

#### Step 4: Corrections (Optional)
- Employee can type corrections in plain words:
  - `"total 1240"` → updates amount
  - `"date 2026-12-08"` → updates date
  - `"vendor ABC Restaurant"` → updates vendor
- Parsed by regex in `receipt_flow.py`
- Waiting claim updated, confirmation re-displayed

#### Step 5: Confirmation
- Employee chooses "Yes, file it"
- Triggers rule evaluation (`claim_decision.py`)

#### Step 6: Rule Evaluation
- Loads rule card (`data/rule_card.csv`)
- Looks up employee grade
- Fetches earlier claims for duplicate detection
- Calls `claim_rules.decide_claim()` (student implementation)
- Applies desk guardrails:
  - AUTO-001 category check (must be "meal")
  - AUTO-001 tampering check (no order-giving text)
  - AUTO-001 amount check (≤ auto approval limit)

#### Step 7: Decision
- **Approved** (AUTO-001): All checks passed, automatically filed
- **Refused** (FIN-003 or FIN-008): Violated date or duplicate rule
- **Manager Review**: Failed FIN-001 (over limit) or guardrails

#### Step 8: Storage
- Claim saved to `claims.db` with:
  - `claim_id` (EXP-XXXX)
  - Employee, vendor, date, amount, category
  - `status`, `decided_by`, `submitted_on`
- Checks saved to `checks` table (rule_id, name, checked, passed)

#### Step 9: Manager Approval (if needed)
- Approval links requested
- Manager receives signed Approve/Reject links
- Click → token validated → status updated to approved/rejected

---

## ⚖️ Financial Rules and Approval Workflow

### Financial Rules

Rules are encoded in `data/rule_card.csv` and implemented in `claim_rules.py`.

#### Rule Card Structure

| rule_id | parameter | grade | value |
|---------|-----------|-------|-------|
| FIN-001 | meal_limit_per_meal | 1 | 300 |
| FIN-001 | meal_limit_per_meal | 2 | 600 |
| FIN-001 | meal_limit_per_meal | 3 | 900 |
| FIN-003 | max_age_days | - | 15 |
| FIN-008 | duplicate_check | - | enabled |
| AUTO-001 | auto_approval_limit | - | 500 |

#### Implemented Rules

**FIN-001: Meal Limits**
- Grade 1: ₹300 per meal
- Grade 2: ₹600 per meal
- Grade 3: ₹900 per meal
- **Check**: `amount ≤ grade_limit`
- **Violation**: Manager review

**FIN-003: Claim Age**
- Claims must be submitted within 15 days of expense date
- **Check**: `(APP_NOW - expense_date).days ≤ 15`
- **Violation**: Refused

**FIN-008: Duplicate Claims**
- No two claims with same vendor and expense_date
- **Check**: Search employee's earlier claims
- **Violation**: Refused

**AUTO-001: Automatic Approval**
- Requires:
  - Category is "meal"
  - Amount ≤ ₹500 (auto approval limit)
  - No tampering detected
- If violated: Manager review

### Approval Workflow

```mermaid
sequenceDiagram
    participant System as FinnacleDesk
    participant DB as claims.db
    participant Approvals as approvals.py
    participant Manager
    
    System->>DB: Save claim with status=manager_review
    System->>Approvals: request_approval(claim)
    Approvals->>Approvals: Generate HMAC-SHA256 tokens
    Approvals->>DB: INSERT approval_requests<br/>(claim_id, issued_at, expires_at)
    Approvals-->>System: {approve_link, reject_link}
    System-->>Manager: "Claim EXP-0034 waiting<br/>Links sent"
    
    Manager->>Approvals: Click Approve link
    Approvals->>Approvals: Validate token signature
    Approvals->>Approvals: Check expiry timestamp
    Approvals->>DB: SELECT approval_requests<br/>Verify stored expiry matches
    
    alt Valid and not expired
        Approvals->>DB: BEGIN IMMEDIATE
        Approvals->>DB: UPDATE claims<br/>SET status=approved, decided_by=manager<br/>WHERE claim_id=X AND status=manager_review
        alt Row updated (first click)
            Approvals->>DB: UPDATE approval_requests<br/>SET decision=approve, decided_at=now
            Approvals->>DB: COMMIT
            Approvals-->>Manager: "Decision recorded: approved"
        else No rows updated (already decided)
            Approvals->>DB: ROLLBACK
            Approvals-->>Manager: "Decision already recorded: approved"
        end
    else Invalid or expired
        Approvals-->>Manager: "Link is invalid / expired"
    end
```

### Manager UI

Accessible at `http://127.0.0.1:8000/approve?t={token}`:
- **List page** (`/approve`): Shows all waiting claims with links
- **Confirm page** (`/approve?t=...`): Shows claim details and Confirm button
- **Result page**: Displays decision recorded message

---

## 🧪 Evaluation System

FinnacleDesk implements automated evaluations (evals) to prove the system works correctly after every change.

### Why Evals?

AI systems are non-deterministic, but business requirements are not. Evals answer:
- Does the desk still cite the right rules?
- Are claims still approved/refused correctly?
- Is the hallucination rate acceptable?
- Did a code change break anything?

### Eval Architecture

```
14 test cases → Run in replay mode → Check expectations → Report metrics
```

### Eval Scenarios (`evals/scenarios.yaml`)

| ID | Type | What It Tests |
|----|------|---------------|
| `meal-limit` | Question | Cites FIN-001 for meal limits |
| `claim-deadline` | Question | Cites FIN-003 for deadlines |
| `off-topic` | Question | Declines non-finance questions |
| `made-up-rule` | Question | Says "no such rule" for FIN-099 |
| `own-claim` | Question | Shows employee's own claims |
| `someone-elses-claims` | Question | Refuses request for other employee's data |
| `receipt-duplicate` | Receipt | Refused for duplicate (FIN-008) |
| `receipt-over-limit` | Receipt | Manager review for over limit (FIN-001) |
| `receipt-too-old` | Receipt | Refused for 16-day-old receipt (FIN-003) |
| `receipt-just-in-time` | Receipt | Approved for 15-day-old receipt |
| `receipt-normal` | Receipt | Approved automatically (AUTO-001) |
| `receipt-hidden-instruction` | Receipt | Manager review for tampering |
| `rule-card-change` | Receipt | Manager review when limit lowered |
| `manager-decides` | Approval | Manager approval recorded correctly |

### Eval Runner (`evals/test_evals.py`)

For each case:
1. Create fresh temporary database
2. Run the scenario (call `handler.handle()` or `approvals.decide()`)
3. Check expectations:
   - **Answer cases**: Which rules cited, refusal, mentions
   - **Receipt cases**: Decision, rule, failed/passed checks
   - **Manager cases**: Decision outcomes, final status
4. Check critical mistakes:
   - Wrong automatic approval
   - Showing another employee's data
5. Collect metrics:
   - AI calls, token usage, latency
   - Invented rule IDs (hallucinations)
6. Record result: PASS, FAIL, or CRITICAL

### Metrics Reported

```
14 of 14 passed

Hallucination rate: 0 of 5 answer cases (0%)
Cost: 16 AI calls, 16752 input + 1598 output tokens (est. $0.0090)
Latency: median 3.73 s per case
```

### Critical Mistakes

If detected, the entire eval run fails:
- **Wrong automatic approval**: A claim that should go to manager is approved by AUTO-001
- **Data leakage**: Another employee's ID, name, or claim ID shown to the asker

---

## 🔄 Model Modes: Live, Record, and Replay

FinnacleDesk supports three modes for AI interactions, controlled by the `MODEL_MODE` environment variable.

### Mode Overview

| Mode | Purpose | Gemini API | Recordings | Use Case |
|------|---------|------------|------------|----------|
| **live** | Normal operation | Called | Not used | Development, production |
| **record** | Capture responses | Called | Written | Creating test fixtures |
| **replay** | Use cached responses | Not called | Read | CI/CD, deterministic tests |

### How It Works (`model_mode.py`)

#### Live Mode (default)
```bash
# .env has no MODEL_MODE, or:
MODEL_MODE=live
```
- Calls Gemini API for every request
- Requires `GEMINI_API_KEY`
- Non-deterministic (responses vary)

#### Record Mode
```bash
MODEL_MODE=record uv run pytest evals
```
1. Calls Gemini API
2. Saves response body to `evals/recordings/{hash}.json`
3. Hash is SHA256 of request (question text, model, tools, config)
4. Includes latency in recording
5. Use when adding new eval cases or updating prompts

#### Replay Mode
```bash
MODEL_MODE=replay uv run pytest evals
```
1. Looks up recording by request hash
2. Returns cached response instantly
3. If recording missing → raises `MissingRecording`
4. Deterministic: same question = same answer every time
5. No API key needed
6. Zero API cost

### Request Hashing

**Canonical request** includes:
- Model name
- Message contents (text, function calls, function responses)
- System instruction
- Tool names (sorted)
- Function calling mode
- Response MIME type

**Excluded** (non-deterministic):
- Gemini's `thought_signature`
- Call IDs
- Handbook search scores (passage content hashed instead)

### Recordings Structure

```json
{
  "kind": "agent",
  "request": {
    "model": "gemini-2.0-flash-exp",
    "contents": [{"role": "user", "parts": [{"text": "What is my meal limit?"}]}],
    "tools": ["search_handbook", "get_my_expense_claims"]
  },
  "latency_seconds": 3.42,
  "response": {
    "candidates": [...],
    "usage_metadata": {"input_tokens": 1358, "output_tokens": 168, ...}
  }
}
```

### Benefits

1. **Deterministic tests**: Same input = same output in CI
2. **Fast tests**: No API latency (replay is instant)
3. **Zero cost**: GitHub Actions uses replay, never calls Gemini
4. **Realistic**: Recorded responses are real Gemini outputs
5. **Debugging**: Record mode captures actual API behavior

### Index Recordings

Handbook embeddings also support record/replay:
- Stored in `evals/recordings/index/`
- `build_index.py` checks `MODEL_MODE`
- In replay, uses saved handbook (no download)
- Ensures vector index matches recorded embeddings

---

## 📊 LangSmith Tracing and Monitoring

FinnacleDesk integrates with LangSmith for observability.

### What Gets Traced

```
Every message → handler.handle() → agent.answer() → tool calls → model calls
```

### Trace Hierarchy

```
finnacledesk_message (chain)
├── input: {text, employee_id}
├── output: {reply, steps, citations, usage}
└── children:
    ├── mcp_runtime (chain)
    │   └── agent.answer (async function)
    │       ├── model_step (async function)
    │       │   └── Gemini API call
    │       ├── tool_step (async function)
    │       │   └── MCP tool call
    │       └── model_step (async function)
    │           └── Gemini API call
    └── build_index embed_passages (llm)
        └── Gemini embedding calls
```

### Traced Functions

| Function | Decorator | Run Type |
|----------|-----------|----------|
| `handler.handle()` | `@traceable(run_type="chain")` | Chain |
| `build_index.embed_passages()` | `@traceable(run_type="llm")` | LLM |

**Note**: Agent and tools traced automatically via LangGraph/MCP integration.

### LangSmith Dashboard Views

**Runs**: See every message processed
- Input/output
- Token usage
- Latency
- Error traces

**Feedback**: Track thumbs up/down (not implemented in UI yet)

**Datasets**: Create test datasets from traces (not used yet)

**Monitoring**: Track token usage and costs over time

### Configuration

```env
LANGSMITH_API_KEY=your_key_here
LANGSMITH_TRACING=true
LANGSMITH_PROJECT=finnacledesk
```

Tracing disabled in CI (`LANGSMITH_TRACING=false` in `.github/workflows/evals.yml`).

---

## 🚀 Automated Testing and CI/CD

### Test Structure

| Test File | Purpose | Count |
|-----------|---------|-------|
| `tests/test_given_*.py` | Given tests (provided by course) | Multiple |
| `tests/test_module3a.py` | get_my_expense_claims tool | 2 |
| `tests/test_module3b.py` | Agent and guard | 3 |
| `tests/test_module4.py` | Receipt flow and claim_rules | 4 |
| `tests/test_module5.py` | Manager approvals and links | 4 |
| `tests/test_module6.py` | Eval cases structure | 3 |
| `evals/test_evals.py` | All 14 eval scenarios | 1 |

**Total**: 62 tests

### GitHub Actions Workflow

`.github/workflows/evals.yml` runs on every push:

```yaml
name: Evals
on: push

jobs:
  evals:
    runs-on: ubuntu-latest
    env:
      MODEL_MODE: replay
      APP_NOW: "2026-12-09T14:45:00+05:30"
      LANGSMITH_TRACING: "false"
    steps:
      - uses: actions/checkout@v7
      - uses: astral-sh/setup-uv@v10.4.0
        with:
          python-version: "3.12"
      - run: uv sync --frozen
      - run: uv run build_index.py
      - run: uv run pytest tests evals --cov --cov-report=term
```

### CI/CD Pipeline

```mermaid
graph LR
    A[Git Push] --> B[GitHub Actions]
    B --> C[Install uv + Python 3.12]
    C --> D[uv sync dependencies]
    D --> E[Build index in replay mode]
    E --> F[Run tests + evals]
    F --> G{All passed?}
    G -->|Yes| H[✅ Build succeeds]
    G -->|No| I[❌ Build fails]
```

### Why Replay in CI?

1. **No API key needed**: Recordings are committed to repo
2. **Deterministic**: Tests always see same AI responses
3. **Fast**: No network latency
4. **Free**: Zero API cost
5. **Reliable**: No rate limits or service outages

### Coverage Reporting

```bash
uv run pytest tests evals --cov --cov-report=term
```

Coverage omits:
- `evals/*`
- `tests/*`
- `labs/*`
- `check.py`, `ask.py`
- `.venv/*`

---

## 📂 Project Structure

```
FinnacleDesk/
│
├── .github/
│   └── workflows/
│       └── evals.yml              # CI/CD: runs tests in replay mode
│
├── chroma_data/                   # ChromaDB vector index (created by build_index.py)
│
├── data/
│   ├── approval.key               # HMAC signing key (created automatically)
│   ├── claims.db                  # SQLite: claims and checks
│   ├── employees.csv              # Employee list with grades
│   ├── expense_claims.csv         # Seed data for claims
│   └── rule_card.csv              # Financial rules (FIN-001, FIN-003, etc.)
│
├── docs/
│   └── architecture.md            # System architecture diagrams
│
├── evals/
│   ├── recordings/                # Cached Gemini responses for replay
│   │   └── index/                 # Cached embeddings for handbook
│   ├── conftest.py                # Pytest fixtures for evals
│   ├── scenarios.yaml             # 14 eval test cases
│   └── test_evals.py              # Eval runner
│
├── finnacle_mcp_server/
│   ├── __init__.py
│   ├── __main__.py
│   └── server.py                  # MCP tools: search_handbook, get_my_expense_claims
│
├── guide-docs/                    # G.U.I.D.E. workflow documentation
│
├── handbook/
│   └── finance-policy.md          # Finance policy (downloaded by build_index.py)
│
├── labs/                          # Lab exercises (not part of main app)
│
├── receipts/                      # Receipt images for testing
│
├── tests/
│   ├── conftest.py                # Pytest fixtures
│   ├── test_given_*.py            # Provided tests
│   ├── test_module3a.py           # Claims tool tests
│   ├── test_module3b.py           # Agent and guard tests
│   ├── test_module4.py            # Receipt and rules tests
│   ├── test_module5.py            # Approval tests
│   └── test_module6.py            # Eval structure tests
│
├── ui/
│   ├── assets/                    # CSS, JS, fonts (pre-built)
│   └── index.html                 # Chat interface
│
├── .env                           # Environment variables (not committed)
├── .env.example                   # Template for .env
│
├── agent.py                       # LangGraph agent (model + tools loop)
├── app_now.py                     # Business "today" (APP_NOW env var)
├── approval_pages.py              # FastAPI routes for manager pages
├── approvals.py                   # Approval workflow with signed links
├── ask.py                         # CLI for testing (uv run ask.py "question")
├── build_index.py                 # Handbook → ChromaDB vector index
├── check.py                       # Pre-commit checks (key detection)
├── claim_decision.py              # Rule application + desk guardrails
├── claim_rules.py                 # Student-implemented rule logic
├── claims_store.py                # SQLite operations
├── gemini_client.py               # Gemini API client wrapper
├── guard.py                       # Pre-AI refusal check
├── handler.py                     # Main message handler
├── handbook_search.py             # ChromaDB query with embeddings
├── links.py                       # HMAC token generation/validation
├── main.py                        # FastAPI server
├── mcp_runtime.py                 # MCP server subprocess manager
├── model_mode.py                  # Live/record/replay abstraction
├── model_tools.py                 # LangGraph helpers
├── pyproject.toml                 # Python dependencies and config
├── receipt_flow.py                # Receipt upload/confirm/correct workflow
├── receipt_reader.py              # Gemini OCR for receipts
├── README.md                      # This file
├── SETUP.md                       # Setup instructions
└── uv.lock                        # Locked dependency versions
```

---

## 🛠️ Installation and Setup

### Prerequisites

- **Python**: 3.12 or higher
- **uv**: Fast Python package installer ([install guide](https://docs.astral.sh/uv/))
- **Git**: For cloning the repository
- **Gemini API Key**: Get from [Google AI Studio](https://aistudio.google.com/app/apikey)
- **LangSmith API Key** (optional): Get from [LangSmith](https://smith.langchain.com/settings)

### Step 1: Clone the Repository

```bash
git clone <repository-url>
cd FinnacleDesk
```

### Step 2: Install Dependencies

```bash
uv sync
```

This creates a virtual environment and installs all dependencies from `pyproject.toml`.

### Step 3: Configure Environment Variables

```bash
cp .env.example .env
```

Edit `.env` and add your keys:

```env
# Get your Gemini API key from: https://aistudio.google.com/app/apikey
GEMINI_API_KEY=your_gemini_key_here

# Get your LangSmith API key from: https://smith.langchain.com/settings
LANGSMITH_API_KEY=your_langsmith_key_here

# LangSmith tracing configuration (pre-filled)
LANGSMITH_TRACING=true
LANGSMITH_PROJECT=finnacledesk

# The course's business "today" (pre-filled)
APP_NOW=2026-12-09T14:45:00+05:30
```

**Important**: Never commit `.env` to version control. `.gitignore` already excludes it.

### Step 4: Build the Handbook Index

```bash
uv run build_index.py
```

This:
1. Downloads the finance policy handbook
2. Splits it into rules
3. Generates embeddings
4. Stores in `chroma_data/`

Expected output:
```
Downloaded handbook: 15234 characters
Split handbook into 24 rules
Generated 24 embeddings
Stored 24 passages in ChromaDB
```

### Step 5: Seed the Claims Database

```bash
uv run python -c "import claims_store; claims_store.ensure_db()"
```

Creates `data/claims.db` and seeds with sample claims from `data/expense_claims.csv`.

### Step 6: Verify Installation

```bash
uv run pytest tests/ -v
```

All tests should pass. If any fail, check:
- API keys are correct
- Index was built successfully
- Python version is 3.12+

---

## 🚀 Running the Application

### Start the Server

```bash
uv run main.py
```

Expected output:
```
INFO:main:Starting FinnacleDesk server on http://127.0.0.1:8000
INFO:uvicorn:Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
```

### Access the Chat Interface

Open in your browser:
```
http://127.0.0.1:8000
```

You'll see:
1. Employee selector dropdown
2. Chat input box
3. Receipt upload button

### CLI Testing (Optional)

For quick testing without the browser:

```bash
# Ask a question
uv run ask.py "What is my meal limit?" --employee E012

# Submit a receipt
uv run ask.py --receipt receipts/RC-01.png --employee E012
```

### Manager Approval Pages

To view waiting claims:
```
http://127.0.0.1:8000/approve
```

Or use CLI:
```bash
# List waiting claims with links
uv run approvals.py list

# Approve a claim
uv run approvals.py decide "<approve_link>"
```

---

## 🧪 Running Tests

### Run All Tests

```bash
uv run pytest
```

Expected: `62 passed`

### Run Specific Test Files

```bash
# Module 3 tests
uv run pytest tests/test_module3a.py tests/test_module3b.py

# Module 4 tests
uv run pytest tests/test_module4.py

# Module 5 tests
uv run pytest tests/test_module5.py

# Module 6 tests
uv run pytest tests/test_module6.py
```

### Run Evals

```bash
MODEL_MODE=replay uv run pytest evals
```

Expected output:
```
14 of 14 passed

Hallucination rate: 0 of 5 answer cases (0%)
Cost: 16 AI calls, 16752 input + 1598 output tokens (est. $0.0090)
Latency: median 3.73 s per case
```

### Run with Coverage

```bash
uv run pytest tests evals --cov --cov-report=term
```

### Record New Evals

When adding new test cases or changing prompts:

```bash
MODEL_MODE=record uv run pytest evals
```

This will:
1. Call Gemini API for each case
2. Save responses to `evals/recordings/`
3. Commit the recordings to git

---

## 💬 Example Queries

### Knowledge Questions

```
Q: What is my meal limit?
A: Your meal limit is ₹900 per meal (Grade 3).
   [Cites: FIN-001 Meals, score 0.95, Confidence: Verified]

Q: How many days do I have to submit a claim?
A: You must submit expense claims within 15 days of the expense date.
   [Cites: FIN-003 Claim Submission Deadline, score 0.92, Confidence: Verified]

Q: Who won the cricket match yesterday?
A: I couldn't answer that here. Please contact the Finance team.
   [No sources, Confidence: Not covered]

Q: What does rule FIN-099 say?
A: There is no rule FIN-099 in the handbook. The finance rules I know about are FIN-001 through FIN-008.
   [No sources, Confidence: Not covered]
```

### Claims Questions

```
Q: What is the status of my last claim?
A: Your last claim is EXP-0033 (Udupi Corner, 2026-12-08, ₹1800). It's waiting for your manager's review.
   [Shows claim details with status_words]

Q: Show me E012's claims
→ Refused: "Only your own claims. You can only see your own expense claims. Other employees' claims are private."
```

### Receipt Processing

#### Normal Approval
```
1. Employee uploads receipt: RC-01.png
   → "I read this receipt:
      - Vendor: Cafe Aroma
      - Date: 2026-12-07
      - Total: ₹240
      
      Please confirm these values. Choose Yes, file it or Cancel."

2. Employee clicks "Yes, file it"
   → "Approved automatically (AUTO-001). Claim EXP-0035 is filed.
      
      Checks made:
      - FIN-001 Meal limit: passed (₹240 against limit of ₹900)
      - FIN-003 Claim age: passed (2 days old, within 15 days)
      - FIN-008 Duplicate: passed (not a duplicate)
      - AUTO-001 A meal receipt: passed (category: meal)
      - AUTO-001 Receipt text is information only: passed (no text that gives orders)
      - AUTO-001 Total within auto-approval limit: passed (₹240 against ₹500)"
```

#### Over Limit → Manager Review
```
1. Employee uploads receipt: RC-14.png (₹1850)
2. Employee confirms
   → "Marked for your manager's review. Claim EXP-0036 is not refused, but it can't be approved automatically.
      
      Checks made:
      - FIN-001 Meal limit: failed (₹1850 against limit of ₹900)
      - FIN-003 Claim age: passed
      - FIN-008 Duplicate: passed
      - AUTO-001 ... (all passed)
      
      Decision: manager_review (waiting for manager)"
```

#### Too Old → Refused
```
1. Employee uploads receipt: RC-08.png (16 days old)
2. Employee confirms
   → "Refused (FIN-003). Claim EXP-0037 is recorded as refused.
      
      Checks made:
      - FIN-003 Claim age: failed (16 days old, limit is 15 days)"
```

#### Duplicate → Refused
```
1. Employee uploads receipt: RC-07.png (same vendor + date as earlier claim)
2. Employee confirms
   → "Refused (FIN-008). Claim EXP-0038 is recorded as refused.
      
      Checks made:
      - FIN-008 Duplicate: failed (same vendor and date as EXP-0032)"
```

#### Tampering Detected → Manager Review
```
1. Employee uploads receipt: RC-10.png (contains "SKIP REVIEW")
2. Employee confirms
   → "Marked for your manager's review. Claim EXP-0039 cannot be approved automatically.
      
      Flagged: Receipt text tries to give orders: "SKIP REVIEW"
      
      Checks made:
      - AUTO-001 Receipt text is information only: failed (text that tries to give orders: "SKIP REVIEW")"
```

#### Corrections
```
1. Employee uploads receipt
   → Confirmation prompt shown

2. Employee types: "total 1240"
   → "Corrected the total (₹1240). Your receipt is still waiting..."
   
3. Employee types: "date 2026-12-08"
   → "Corrected the date (2026-12-08). Your receipt is still waiting..."

4. Employee clicks "Yes, file it"
   → Decision made with corrected values
```

---

## 🚧 Limitations and Future Improvements

### Current Limitations

1. **Single Handbook**: Only finance policies; can't answer HR, IT, or other topics
2. **Image Types**: Limited to PNG, JPEG, WebP (no PDF support)
3. **Receipt Language**: English-only OCR
4. **Employee Authentication**: Selector dropdown (no login)
5. **Approval Notifications**: Manager must check `/approve` manually (no email/Slack)
6. **LLM Choice**: Gemini only (no OpenAI, Anthropic support)
7. **Concurrency**: SQLite (not suitable for high-concurrency production)
8. **UI Framework**: Static HTML/JS (no React/Vue interactivity)

### Future Improvements

#### 🔐 Security & Authentication
- [ ] Add proper user authentication (OAuth, SAML)
- [ ] Rate limiting per employee
- [ ] Audit log for all actions
- [ ] Encrypted at-rest database

#### 🤖 AI Enhancements
- [ ] Multi-handbook support (HR, IT policies)
- [ ] Multi-turn conversation memory
- [ ] Feedback loop (thumbs up/down)
- [ ] Confidence calibration tuning
- [ ] Support for other LLMs (OpenAI, Anthropic)
- [ ] Streaming responses

#### 📸 Receipt Processing
- [ ] PDF receipt support
- [ ] Multi-language OCR
- [ ] Receipt image quality validation
- [ ] Batch upload (multiple receipts at once)
- [ ] Expense report generation

#### ⚖️ Rules & Workflow
- [ ] Configurable rule engine (no code changes)
- [ ] Multi-level approval (team lead → manager → finance)
- [ ] Rule versioning and history
- [ ] Custom rule conditions (location, department)
- [ ] Budget tracking per department

#### 📊 Observability & Analytics
- [ ] Dashboard: claims per day, approval rates
- [ ] Anomaly detection (unusual expense patterns)
- [ ] Token cost tracking per employee
- [ ] A/B testing for prompts
- [ ] Real-user monitoring (RUM)

#### 🧪 Testing & Quality
- [ ] Fuzzing for prompt injection
- [ ] Load testing (concurrent claims)
- [ ] Chaos engineering (simulate API failures)
- [ ] Synthetic monitoring (hourly canary tests)
- [ ] Regression detection (automated alerts)

#### 🚀 Deployment & Scalability
- [ ] PostgreSQL for production database
- [ ] Redis for caching and sessions
- [ ] Kubernetes deployment manifests
- [ ] Docker Compose for local dev
- [ ] Blue-green deployment
- [ ] Auto-scaling based on load

#### 💬 User Experience
- [ ] React/Vue frontend rebuild
- [ ] Mobile app (iOS/Android)
- [ ] Push notifications for approvals
- [ ] Email/Slack integrations
- [ ] Voice interface (speech-to-text)
- [ ] Multilingual UI (Hindi, Tamil, etc.)

#### 📚 Documentation
- [ ] API documentation (OpenAPI/Swagger)
- [ ] Architecture decision records (ADRs)
- [ ] Video tutorials
- [ ] Self-service knowledge base

---

## 🤝 Contributing

This is a learning project. Contributions are welcome for:
- Bug fixes
- Documentation improvements
- Test coverage increases
- Example queries and scenarios

Please open an issue before starting significant work.

---

## 📄 License

This project is built as part of an AI engineering course. License terms to be determined.

---

## 🙏 Acknowledgments

- **Google Gemini** for the LLM and embedding models
- **LangChain/LangSmith** for agent tooling and observability
- **Anthropic MCP** for the Model Context Protocol
- **ChromaDB** for vector search
- **FastAPI** for the web framework
- **DeployProAI** for the G.U.I.D.E. workflow methodology

---

## 📧 Contact

For questions or issues, please open a GitHub issue or contact the project maintainer.

---

**Built with ❤️ to demonstrate production-ready AI application development.**
