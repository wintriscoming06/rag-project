# FinnacleDesk Architecture Diagrams

This document contains six Mermaid diagrams that visualize the actual FinnacleDesk implementation.

---

## 1. High-Level System Architecture

This diagram shows all major components and their interactions.

```mermaid
flowchart TD
    subgraph Client["Client Layer"]
        USER[Employee]
        BROWSER[Web Browser]
    end
    
    subgraph FastAPI["FastAPI Server"]
        CHAT_API[/api/chat]
        APPROVE_API[/approve]
    end
    
    subgraph Handler["Core Handler"]
        HANDLE[handler.py]
        GUARD[guard.py]
    end
    
    subgraph Receipt["Receipt Processing"]
        RECEIPT_IMG[receipt_flow.py]
        RECEIPT_READ[receipt_reader.py]
    end
    
    subgraph Agent["AI Agent"]
        AGENT[agent.py<br/>LangGraph]
        MODEL[Model Step]
        TOOLS[Tool Step]
    end
    
    subgraph MCP["MCP Server"]
        MCP_PROC[MCP Process]
        TOOL1[search_handbook]
        TOOL2[get_my_expense_claims]
    end
    
    subgraph Knowledge["Knowledge Base"]
        SEARCH[handbook_search.py]
        CHROMA[(ChromaDB)]
        HANDBOOK[finance-policy.md]
    end
    
    subgraph Claims["Claims & Rules"]
        STORE[claims_store.py]
        DECISION[claim_decision.py]
        RULES[claim_rules.py]
        DB[(claims.db)]
    end
    
    subgraph Approval["Approval System"]
        APPROVALS[approvals.py]
        LINKS[links.py]
    end
    
    subgraph External["External Services"]
        GEMINI[Gemini API]
        LANGSMITH[LangSmith]
    end
    
    subgraph Mode["Model Mode"]
        MODE[model_mode.py]
        REC[(recordings/)]
    end
    
    USER --> BROWSER
    BROWSER --> CHAT_API
    CHAT_API --> HANDLE
    HANDLE --> GUARD
    GUARD --> HANDLE
    HANDLE --> RECEIPT_IMG
    HANDLE --> AGENT
    RECEIPT_IMG --> RECEIPT_READ
    RECEIPT_READ --> MODE
    RECEIPT_IMG --> DECISION
    AGENT --> MODEL
    MODEL --> TOOLS
    TOOLS --> MODEL
    AGENT --> MCP_PROC
    MCP_PROC --> TOOL1
    MCP_PROC --> TOOL2
    TOOL1 --> SEARCH
    SEARCH --> CHROMA
    SEARCH --> MODE
    TOOL2 --> STORE
    DECISION --> RULES
    DECISION --> STORE
    STORE --> DB
    DECISION --> APPROVALS
    APPROVALS --> LINKS
    APPROVE_API --> APPROVALS
    MODE --> GEMINI
    MODE --> REC
    HANDLE -.-> LANGSMITH
    AGENT -.-> LANGSMITH
```

---

## 2. Complete Request Lifecycle

This flowchart shows what happens when an employee asks a finance question.

```mermaid
flowchart TD
    START([Employee Question])
    START --> BROWSER[POST /api/chat]
    BROWSER --> MAIN[main.py]
    MAIN --> HANDLER[handler.handle]
    
    HANDLER --> IMG{Has Image?}
    
    IMG -->|Yes| OCR[Gemini OCR]
    OCR --> WAIT[Save Waiting Claim]
    WAIT --> CONFIRM[Show Confirmation]
    CONFIRM --> END1([Wait for Reply])
    
    IMG -->|No| GUARD[guard.py Check]
    
    GUARD --> VIOLATE{Violation?}
    VIOLATE -->|Yes| REFUSE[Refuse]
    REFUSE --> END2([End])
    
    VIOLATE -->|No| WAITING{Waiting Claim?}
    
    WAITING -->|Yes| REPLY{Reply Type?}
    REPLY -->|Cancel| DELETE[Delete Claim]
    DELETE --> END3([Cancelled])
    REPLY -->|Correct| UPDATE[Update Claim]
    UPDATE --> CONFIRM
    REPLY -->|Confirm| DECIDE[Apply Rules]
    DECIDE --> CHECK[Check FIN-001/003/008]
    CHECK --> AUTO[Check AUTO-001]
    AUTO --> SAVE[Save to DB]
    SAVE --> RESULT{Result?}
    RESULT -->|Approved| END4([Auto Approved])
    RESULT -->|Refused| END5([Refused])
    RESULT -->|Review| LINKS[Generate Links]
    LINKS --> END6([Manager Review])
    
    WAITING -->|No| AGENT[agent.answer]
    AGENT --> LIST[List Tools]
    LIST --> CALL[Call Gemini]
    
    CALL --> RESP{Response?}
    RESP -->|Tools| EXEC[Execute Tools]
    EXEC --> WHICH{Which Tool?}
    WHICH -->|search| HANDBOOK[Query ChromaDB]
    HANDBOOK --> EMBED[Gemini Embed]
    EMBED --> TOP5[Top 5 Results]
    TOP5 --> BACK[Return to Agent]
    WHICH -->|claims| QUERY[Query DB]
    QUERY --> BACK
    BACK --> CALL
    
    RESP -->|Answer| CITE[Add Citations]
    CITE --> TRACE[Log to LangSmith]
    TRACE --> RETURN[Return Response]
    RETURN --> END7([Display Answer])
```

---

## 3. RAG Pipeline Architecture

This diagram shows handbook indexing and query-time retrieval.

```mermaid
flowchart LR
    subgraph Build["Index Building"]
        B1[Download Handbook]
        B2[Clean Markdown]
        B3[Split by Rules]
        B4[Gemini Embed]
        B5[Store ChromaDB]
        
        B1 --> B2
        B2 --> B3
        B3 --> B4
        B4 --> B5
    end
    
    subgraph Query["Query Processing"]
        Q1[Employee Question]
        Q2[Gemini Embed]
        Q3[ChromaDB Query]
        Q4[Rank by Score]
        Q5[Format JSON]
        
        Q1 --> Q2
        Q2 --> Q3
        Q3 --> Q4
        Q4 --> Q5
    end
    
    subgraph Answer["Answer Generation"]
        A1[Retrieved Passages]
        A2[Build Prompt]
        A3[Gemini Generate]
        A4[Extract Rules]
        A5[Calculate Confidence]
        
        A1 --> A2
        A2 --> A3
        A3 --> A4
        A4 --> A5
    end
    
    B5 -.-> Q3
    Q5 --> A1
```

---

## 4. AI Agent and Tool Workflow

This diagram shows the LangGraph agent loop with tool calling.

```mermaid
flowchart TD
    START([Question])
    START --> INIT[Initialize State]
    
    INIT --> MODEL[Model Step]
    
    MODEL --> CALL[Call Gemini]
    CALL --> PARSE[Parse Response]
    PARSE --> TYPE{Type?}
    
    TYPE -->|Tool Calls| TOOLS[Tool Step]
    TYPE -->|Answer| ROUTE
    
    TOOLS --> EXEC[Execute Tools]
    EXEC --> SEARCH{Which?}
    SEARCH -->|handbook| H[Search Handbook]
    SEARCH -->|claims| C[Get Claims]
    H --> FORMAT[Format Response]
    C --> FORMAT
    FORMAT --> MODEL
    
    TYPE --> ROUTE{Route?}
    ROUTE -->|Has Tools<br/>AND<br/>calls < 4| TOOLS
    ROUTE -->|No Tools<br/>OR<br/>calls >= 4| CHECK{Has Answer?}
    
    CHECK -->|Yes| FINAL[Return Answer]
    CHECK -->|No| EMPTY[Return Empty]
    
    FINAL --> END1([Success])
    EMPTY --> END2([Stopped])
```

---

## 5. Expense Claim Approval Workflow

This diagram shows receipt processing, rule evaluation, and manager approval.

```mermaid
flowchart TD
    START([Upload Receipt])
    
    START --> TYPE{Valid Type?}
    TYPE -->|No| ERR1([Error])
    TYPE -->|Yes| OCR[Gemini OCR]
    
    OCR --> VALID{All Fields?}
    VALID -->|No| ERR2([Need Clearer Photo])
    VALID -->|Yes| WAIT[Save Waiting]
    
    WAIT --> SHOW[Show Confirmation]
    SHOW --> REPLY{Reply?}
    
    REPLY -->|Cancel| DEL[Delete]
    DEL --> END1([Cancelled])
    
    REPLY -->|Correct| CORR{Valid?}
    CORR -->|No| HELP[Show Help]
    HELP --> SHOW
    CORR -->|Yes| UPD[Update]
    UPD --> SHOW
    
    REPLY -->|Confirm| LOAD[Load Rules]
    LOAD --> HIST[Get History]
    HIST --> R1{FIN-003<br/>Age Check}
    
    R1 -->|Fail| REF1[Refused]
    REF1 --> SAVE1[Save]
    SAVE1 --> END2([Refused])
    
    R1 -->|Pass| R2{FIN-008<br/>Duplicate}
    R2 -->|Fail| REF2[Refused]
    REF2 --> SAVE1
    
    R2 -->|Pass| R3{FIN-001<br/>Limit}
    R3 -->|Fail| FLAG[Mark Failed]
    
    R3 -->|Pass| A1{AUTO-001<br/>Category}
    FLAG --> A1
    A1 -->|No| MGR1[Manager Review]
    
    A1 -->|Yes| A2{AUTO-001<br/>Tampering}
    A2 -->|Fail| MGR2[Manager Review]
    
    A2 -->|Pass| A3{AUTO-001<br/>Amount}
    A3 -->|No| MGR3[Manager Review]
    
    A3 -->|Yes| CHK{FIN-001<br/>Result}
    CHK -->|Fail| MGR4[Manager Review]
    CHK -->|Pass| APP[Approved]
    
    APP --> SAVE2[Save]
    MGR1 --> SAVE3[Save]
    MGR2 --> SAVE3
    MGR3 --> SAVE3
    MGR4 --> SAVE3
    
    SAVE2 --> END3([Auto Approved])
    SAVE3 --> GEN[Generate HMAC Links]
    GEN --> END4([Manager Review])
    
    END4 -.-> CLICK[Manager Clicks]
    CLICK --> VAL[Validate Token]
    VAL --> VCHK{Valid?}
    VCHK -->|No| END5([Invalid])
    VCHK -->|Yes| TXN[Begin Transaction]
    TXN --> UPD2[Update Claim]
    UPD2 --> ROWS{Rows?}
    ROWS -->|0| ROLL[Rollback]
    ROWS -->|1| COMM[Commit]
    ROLL --> END6([Already Decided])
    COMM --> END7([Decision Recorded])
```

---

## 6. Module 6 Evaluation and GitHub Actions Workflow

This diagram shows how evals run deterministically in CI using replay mode.

```mermaid
flowchart TD
    subgraph Dev["Development"]
        D1[Add Eval Case]
        D2[MODEL_MODE=record]
        D3[Call Gemini]
        D4[Save Recording]
        D5[Commit]
        
        D1 --> D2
        D2 --> D3
        D3 --> D4
        D4 --> D5
    end
    
    subgraph GH["GitHub Actions"]
        G1[Push Event]
        G2[Checkout]
        G3[Install uv]
        G4[Build Index]
        G5[Set MODEL_MODE=replay]
        G6[Run pytest]
        
        G1 --> G2
        G2 --> G3
        G3 --> G4
        G4 --> G5
        G5 --> G6
    end
    
    subgraph Eval["Eval Runner"]
        E1[Load 14 Cases]
        E2[For Each Case]
        E3[Create Temp DB]
        E4{Case Type?}
        E5[Question]
        E6[Receipt]
        E7[Manager]
        E8[Check Expectations]
        E9{Correct?}
        E10[PASS]
        E11[FAIL]
        E12[Collect Metrics]
        E13{More?}
        E14[Generate Report]
        
        E1 --> E2
        E2 --> E3
        E3 --> E4
        E4 --> E5
        E4 --> E6
        E4 --> E7
        E5 --> E8
        E6 --> E8
        E7 --> E8
        E8 --> E9
        E9 -->|Yes| E10
        E9 -->|No| E11
        E10 --> E12
        E11 --> E12
        E12 --> E13
        E13 -->|Yes| E2
        E13 -->|No| E14
    end
    
    subgraph Replay["Replay Mode"]
        R1[Intercept Call]
        R2[Hash Request]
        R3[Lookup Recording]
        R4{Exists?}
        R5[Load Response]
        R6[Error]
        R7[Return Cached]
        
        R1 --> R2
        R2 --> R3
        R3 --> R4
        R4 -->|Yes| R5
        R4 -->|No| R6
        R5 --> R7
    end
    
    subgraph Report["Report"]
        P1[Print Lines]
        P2[Count Pass]
        P3[Calculate Hallucination]
        P4[Sum Tokens]
        P5[Median Latency]
        P6{All Pass?}
        P7[Exit 0]
        P8[Exit 1]
        
        P1 --> P2
        P2 --> P3
        P3 --> P4
        P4 --> P5
        P5 --> P6
        P6 -->|Yes| P7
        P6 -->|No| P8
    end
    
    G6 --> E1
    E5 -.-> R1
    E6 -.-> R1
    R7 -.-> E5
    R7 -.-> E6
    E14 --> P1
    P7 --> SUCC([Build Success])
    P8 --> FAIL([Build Fail])
```

---

## Validation

All six diagrams:
- ✅ Use actual Mermaid syntax in code blocks
- ✅ Use simplified labels (no HTML entities)
- ✅ Reflect the actual FinnacleDesk implementation
- ✅ Show real component names and file names
- ✅ Use meaningful labels and directional arrows
- ✅ Include decision nodes and subgraphs
- ✅ Are GitHub-compatible and will render correctly

These diagrams should now render properly on GitHub as visual flowcharts.
