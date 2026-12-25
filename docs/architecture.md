# System Architecture

## Status

This document describes the planned architecture. Features are implemented and tested phase by phase; planned modules must not be treated as completed functionality.

## Architecture Style

The platform uses a modular monolith:

- One Next.js frontend application
- One FastAPI backend application
- Clear internal backend modules for authentication, documents, RAG, agents, analytics, and automation APIs
- Separate storage for relational data, original documents, and vector embeddings

A modular monolith keeps local development lightweight on an 8 GB RAM machine. A module can be extracted into a separate service later only if real load or team requirements justify it.

## Main Components

### Frontend

- Next.js, React, TypeScript, and Tailwind CSS
- Authentication screens
- Document upload and management
- AI chat with source citations
- Analytics dashboards and charts
- Agent task and automation views

### Backend

- Python and FastAPI
- Pydantic request and response validation
- SQLAlchemy database access
- Authentication and role-based access control
- Document processing and background tasks
- RAG, agent, analytics, and automation APIs
- Central error handling, structured logging, and audit logs

### AI Layer

- Ollama with Llama 3.2 for local language-model inference
- Sentence Transformers for text embeddings
- ChromaDB for vector storage and semantic search
- LangChain where it simplifies document and retrieval workflows
- LangGraph for stateful, multi-step agents with tool calling and human approval

### Automation Layer

- n8n workflows connected through secure APIs and webhooks
- Document-processing, reporting, email, and scheduled workflows
- Human approval before sensitive actions

### Analytics Layer

- SQL, Pandas, and NumPy for data cleaning and analysis
- Excel, Power Query, DAX, data modeling, and Power BI dashboards
- AI-generated explanations based on calculated results, not invented numbers

## Data Storage

- SQLite during early local development
- PostgreSQL for the production-oriented structure
- Private file storage for original uploaded documents
- ChromaDB for embeddings and retrieval metadata

Relational data includes users, refresh tokens, workspaces, workspace members, documents, processing status, conversations, messages, answer sources, analytics reports, and audit logs.

## Document Processing Flow

1. An authenticated user uploads a supported document.
2. The backend checks permission, file type, and file size.
3. The original file is saved in private storage.
4. Text or tabular data is extracted.
5. Extracted text is cleaned and divided into chunks.
6. Each chunk is converted into an embedding.
7. Embeddings are stored with user, workspace, document, and page metadata.
8. The document status becomes ready or failed with a recorded reason.

## RAG Question Flow

1. The user asks a question.
2. The backend verifies authentication and workspace permission.
3. The question is embedded with the same model used for document chunks.
4. ChromaDB retrieves only chunks belonging to the authorized workspace.
5. Hybrid search and reranking select the strongest context.
6. Llama 3.2 generates an answer from the retrieved context.
7. The response includes document and page citations.

## Agent Flow

LangGraph agents plan and execute multi-step tasks using approved tools. Document agents search and compare sources. Analytics agents request calculations from backend tools instead of inventing results. Sensitive actions require human approval, and every important step is logged.

## Security Rules

- Passwords are hashed and never stored as plain text.
- Short-lived access tokens and revocable refresh tokens are used.
- Backend permission checks protect every request.
- User and workspace data remain isolated.
- Uploaded files are validated and stored privately.
- Secrets remain in environment variables and are never committed.
- Document content is treated as untrusted data to reduce prompt-injection risk.
- Agent tools are limited, audited, and approval-gated where necessary.

## Local Constraints

Development targets Windows, 8 GB RAM, no dedicated GPU, and zero budget. The project uses free and open-source tools, lightweight local models, and avoids running unnecessary heavy services at the same time.