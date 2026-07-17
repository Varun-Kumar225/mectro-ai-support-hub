# Mectro AI Customer Support Hub

A resilient, multi-agent AI customer support platform built using LangChain, FastAPI, MySQL, and Streamlit. The application implements an isolated separation of duties across localized agents, uses zero-hallucination database grounding, and features an automatic token-exhaustion/network fallback engine to maintain full uptime even if external LLM APIs fail.

---

## System Architecture & Workflow

The architecture operates as a strict linear agentic pipeline where each agent possesses a single, decoupled operational responsibility:

```text
[Customer Query] 
       │
       ▼
┌──────────────┐      Failed (Quota/Net Error)
│   Agent 1    ├─────────────────────────────────────────┐
│  (Intent)    │                                         │
└──────┬───────┘                                         ▼
       │ Success (Gemini)                     ┌──────────────────────┐
       ▼                                      │ Local Keyword Engine │
[Identified Intent]                           └──────────┬───────────┘
       │                                                 │
       ▼                                                 │
┌──────────────┐                                         │
│   Agent 2    │◄────────────────────────────────────────┘
│ (DB Fetcher) │
└──────┬───────┘
       │ Parameterized SQL Lookup against `faq` table
       ▼
[Database Info]
       │
       ▼
┌──────────────┐      Failed (Quota/Net Error)
│   Agent 3    ├─────────────────────────────────────────┐
│ (Response)   │                                         │
└──────┬───────┘                                         ▼
       │ Success (Gemini)                     ┌──────────────────────┐
       ▼                                      │ Local Template Engine│
[Polished Customer Resolution]                └──────────┬───────────┘
       │                                                 │
       ▼                                                 │
[Streamlit Frontend Render] ◄────────────────────────────┘
