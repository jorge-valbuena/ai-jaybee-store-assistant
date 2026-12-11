# RAG System Architecture

```mermaid
flowchart LR
    subgraph ING["Ingestion (offline)"]
        DATA["data folder<br/>(source documents)"]
        META["metadata<br/>(role & status tags)"]
        INGEST["ingest.py"]
        EMB["Azure OpenAI<br/>embedding model"]
        VDB["ChromaDB<br/>vector_db"]
    end

    subgraph QRY["Query (online)"]
        USER["user and role"]
        APP["app.py"]
        RAG["rag_answer.py"]
        SEARCH["search_test.py"]
        CVDB["ChromaDB<br/>(role & status filter)"]
        CHAT["Azure OpenAI<br/>chat model"]
    end

    AUTH[("API key from .env")]

    DATA -->|"raw documents"| INGEST
    META -->|"role & status metadata"| INGEST
    INGEST -->|"text chunks"| EMB
    EMB -->|"embeddings"| VDB
    VDB -->|"persisted vectors"| CVDB

    USER -->|"query + role"| APP
    APP -->|"routed request"| RAG
    APP -->|"test search request"| SEARCH
    RAG -->|"filtered similarity search"| CVDB
    SEARCH -->|"filtered similarity search"| CVDB
    CVDB -->|"retrieved documents"| RAG
    RAG -->|"prompt + context"| CHAT
    CHAT -->|"generated answer"| RAG
    RAG -->|"response"| APP
    APP -->|"response"| USER

    AUTH -.->|"authenticates API calls"| EMB
    AUTH -.->|"authenticates API calls"| CHAT
```
