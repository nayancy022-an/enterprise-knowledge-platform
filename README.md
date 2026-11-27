# Enterprise Knowledge Intelligence Platform (EKIP)

An AI-powered enterprise knowledge assistant built using Retrieval-Augmented Generation (RAG).

## Overview

Enterprise Knowledge Intelligence Platform helps users extract, store, search, and retrieve information from documents using AI-powered semantic search.

## Tech Stack

- **Backend:** Python, FastAPI
- **Database:** PostgreSQL, pgvector
- **LLM:** Ollama
- **Embeddings:** Local embedding model
- **Document Processing:** PDF extraction and text chunking

## Current Features

- PDF document upload
- Text extraction from PDF files
- Document chunking
- Local embedding generation
- PostgreSQL storage
- Semantic similarity search
- Local LLM integration using Ollama

## Project Structure

```text
enterprise-knowledge-platform/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── db/
│   │   ├── models/
│   │   ├── repositories/
│   │   ├── schemas/
│   │   ├── services/
│   │   └── main.py
│   ├── .env.example
│   └── create_tables.py
├── README.md
└── .gitignore
```

## Setup

Backend setup instructions will be added as the project develops.

## Future Improvements

- Permission-aware document retrieval
- Multi-tenant architecture
- Conversational RAG
- Document citations
- Chat history
- User authentication and role-based access control

## Status

Under active development.
