# AI Customer Support Assistant

An AI-powered customer support application that combines Retrieval-Augmented Generation (RAG), Google Gemini, semantic search, REST APIs, and automated support ticket management.

Developed by Ankit Gupta.

## Project Overview

This project demonstrates how artificial intelligence can automate routine customer support queries while escalating unresolved complaints to human support.

The system retrieves relevant information from a company knowledge base, generates contextual responses, classifies complaints, detects priority levels, and creates support tickets when required.

## Key Features

- AI-powered customer support chatbot
- Retrieval-Augmented Generation (RAG)
- FAISS-based semantic search
- Google Gemini integration
- Automated complaint classification
- Complaint priority detection
- Automatic support ticket creation
- SQLite database management
- REST API using FastAPI
- Interactive Streamlit dashboard
- Human support fallback
- Backend API credential management
- Automated testing
- Docker configuration

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.12 | Core programming |
| FastAPI | REST API backend |
| Streamlit | User interface |
| Google Gemini | AI response generation |
| FAISS | Vector similarity search |
| Sentence Transformers | Text embeddings |
| SQLite | Ticket storage |
| NumPy | Vector operations |
| Pydantic | Request validation |
| Pytest | Automated testing |
| Docker | Containerization configuration |

## System Architecture

Customer Query → Streamlit Frontend → FastAPI Backend → Complaint Classification → RAG Retrieval → Gemini Response → AI Answer or Support Ticket → SQLite Database

## AI Models

- LLM: gemini-3.5-flash-lite
- Embedding Model: all-MiniLM-L6-v2
- Vector Index: FAISS IndexFlatIP
- Retrieval: Cosine similarity using normalized embeddings

## Project Structure

- app.py — Streamlit frontend
- main.py — FastAPI backend
- rag_engine.py — RAG and Gemini integration
- classifier.py — Complaint classification and priority detection
- database.py — SQLite database operations
- knowledge_base/ — Demo company knowledge base
- tests/ — Automated tests
- requirements.txt — Python dependencies
- Dockerfile — Container configuration
- docker-compose.yml — Multi-service configuration
- .env.example — Environment configuration template
- .gitignore — Git exclusions

## Local Installation

1. Clone the repository:

`git clone https://github.com/ankitgupta2026/ai-customer-support-assistant.git`

2. Open the project directory.

3. Create a Python 3.12 virtual environment.

4. Install dependencies using:

`pip install -r requirements.txt`

5. Configure backend Gemini credentials using the provided .env.example template.

Application users do not need to enter an API key through the chatbot interface. Independent developers running their own installation must configure backend credentials.

6. Start the FastAPI backend:

`python -m uvicorn main:app --reload`

7. Start the Streamlit frontend in another terminal:

`python -m streamlit run app.py`

## Application URLs

- Frontend: http://localhost:8501
- Backend: http://localhost:8000
- API Documentation: http://localhost:8000/docs

## Testing Results

All three automated tests passed:

- Complaint classification — PASSED
- Database CRUD operations — PASSED
- Chat API functionality — PASSED

Manual testing successfully demonstrated knowledge-based answers, payment complaint escalation, refund escalation, and out-of-scope fallback.

## Real-World Applications

- EdTech customer support
- E-commerce support automation
- Internal helpdesk systems
- SaaS customer assistance
- Knowledge base chatbots
- Complaint management systems

## Challenges and Solutions

- Resolved a Windows DLL import issue by installing a compatible scikit-learn version.
- Improved RAG answer generation through prompt engineering and one-shot prompting.
- Implemented fallback responses and automated ticket creation for unresolved queries.

## Current Limitations

- Designed for demonstration using fictional customer data.
- Authentication and role-based access control are not implemented.
- Account-access complaints require improved automatic escalation.
- Docker execution and public deployment are pending verification.
- Prompt-based safeguards do not guarantee complete protection against malicious inputs.

## Future Improvements

- User authentication
- Admin authorization
- Multilingual customer support
- PostgreSQL integration
- Advanced complaint classification
- Cloud deployment
- Customer support analytics

## Developer

**Ankit Gupta**

AI Engineering | Generative AI | Python | RAG | FastAPI

GitHub: https://github.com/ankitgupta2026

Portfolio: https://ankitgupta2026.github.io/ai-engineer-portfolio/