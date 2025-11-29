# Parlant + LangGraph Orchestrator

A reference architecture for building deterministic, governable AI agents by combining **LangGraph** for orchestration and **Parlant** for policy, memory, and persona management.

## 🚀 Overview

This project demonstrates how to separate the "reasoning and execution" layer from the "governance and memory" layer. 

- **LangGraph** acts as the state machine, deciding which nodes to execute (RAG, Tools, Response Generation).
- **Parlant** acts as the control plane, enforcing guidelines, maintaining long-term memory, and validating every response before it reaches the user.

## ✨ Key Features

- **Deterministic Orchestration**: Explicit state transitions and conditional logic using LangGraph.
- **Policy Enforcement**: Parlant's Rule Projection Layer (RPL) ensures the agent never goes off-rails (e.g., blocking legal advice).
- **RAG Integration**: Built-in node for Retrieval Augmented Generation with source citation enforcement.
- **Tool Execution**: Specialized node for backend tasks like ETL processes or API calls.
- **Long-term Memory**: Parlant-managed session context and user preferences.
- **Premium UI**: A modern, glassmorphism-style chat interface with smooth animations and responsive design.
- **FastAPI Backend**: High-performance API layer serving both the agent and the static frontend.

## 🏗️ Architecture

### High-Level Flow
```mermaid
graph TD
    User[User Input] --> ParlantContext[Parlant: Fetch Persona & Memory]
    ParlantContext --> Intent[LangGraph: Classify Intent]
    Intent -->|RAG| RAGNode[RAG Node: Knowledge Retrieval]
    Intent -->|Tool| ToolNode[Tool Node: ETL/API Execution]
    Intent -->|General| GenNode[Response Generator]
    RAGNode --> GenNode
    ToolNode --> GenNode
    GenNode --> ParlantValidate[Parlant: Validate Response]
    ParlantValidate -->|Valid| UserResponse[User Response]
    ParlantValidate -->|Invalid| Correction[Orchestrator: Correct Response]
    Correction --> UserResponse
```

### Sequence Diagram
```mermaid
sequenceDiagram
    participant U as User
    participant F as FastAPI (app/main.py)
    participant O as Orchestrator (LangGraph)
    participant P as Parlant (Policy/Memory)
    participant T as Tools (RAG/ETL)

    U->>F: POST /chat
    F->>O: orchestrator.run(message)
    O->>P: get_context(session_id)
    P-->>O: Persona, Guidelines, Memory
    O->>O: Classify Intent
    alt RAG Intent
        O->>T: rag_search(query)
        T-->>O: Content + Source
    else Tool Intent
        O->>T: etl_process(data)
        T-->>O: Status + Records
    end
    O->>O: Generate Response
    O->>P: validate_response(response)
    P-->>O: Valid / Invalid (Reason)
    alt Invalid
        O->>O: Apply Correction Logic
    end
    O-->>F: Final Result
    F-->>U: JSON Response
```

### Component Diagram
```mermaid
graph LR
    subgraph "Frontend (app/static/)"
        UI[index.html / style.css]
        JS[script.js]
    end

    subgraph "API Layer (app/api/)"
        Routes[routes.py]
    end

    subgraph "Orchestration Layer (app/agents/)"
        Orch[orchestrator.py]
        Tools[tools.py]
    end

    subgraph "Governance Layer"
        Parlant[parlant_client.py]
    end

    JS --> Routes
    Routes --> Orch
    Orch --> Tools
    Orch --> Parlant
```

## 🛠️ Getting Started

### Prerequisites
- Python 3.11+

### Installation
1. Clone the repository.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

### Running the Application
1. Start the FastAPI server:
   ```bash
   python3.11 app/main.py
   ```
2. Open your browser and navigate to:
   `http://localhost:8000`

## 🧪 Verification
Run the end-to-end test suite to verify all flows (General, Legal, RAG, Tool):
```bash
export PYTHONPATH=$PYTHONPATH:.
python3.11 verify_orchestrator.py
```

## 📂 Project Structure
- `app/agents/`: LangGraph orchestrator, Parlant client, and tools.
- `app/api/`: FastAPI routes and logic.
- `app/static/`: Frontend assets (HTML, CSS, JS).
- `main.py`: Application entry point.
- `verify_orchestrator.py`: CLI verification script.
