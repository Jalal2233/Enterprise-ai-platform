# Enterprise AI Document Intelligence & Agentic Analytics Platform

An enterprise-style AI platform for document intelligence, retrieval-augmented generation (RAG), agentic workflows, automation, and business data analytics.

## Project Status

Currently in development. The project is being built phase by phase, with each feature tested before it is marked complete.

## Planned Modules

- Secure document upload and processing for PDF, DOCX, TXT, CSV, and Excel files
- Document question answering with source citations
- Document summarization and comparison
- Advanced RAG with embeddings, hybrid search, and reranking
- LangGraph agents for multi-step document research and data analysis
- n8n automation for document, reporting, email, and scheduled workflows
- Data analytics with SQL, Pandas, Excel, Power Query, DAX, and Power BI
- Role-based access control and workspace data isolation
- Logging, monitoring, audit trails, and automated tests

## Planned Technology Stack

- **Frontend:** Next.js, React, TypeScript, Tailwind CSS
- **Backend:** Python, FastAPI, Pydantic, SQLAlchemy
- **AI:** Ollama, Llama 3.2, Sentence Transformers, ChromaDB, LangChain, LangGraph
- **Data:** SQLite initially, PostgreSQL later
- **Automation:** n8n
- **DevOps:** Docker, Docker Compose, GitHub Actions

## Architecture

The backend will use a modular monolith architecture. Authentication, documents, RAG, agents, analytics, and automation APIs will remain in one FastAPI application with clear internal module boundaries. This keeps local development lightweight while allowing a module to be separated later if it becomes necessary.

## Local Development Constraints

The project is designed for zero-budget local development on a Windows machine with 8 GB RAM and no dedicated GPU. It uses free and open-source tools and a lightweight local language model through Ollama.