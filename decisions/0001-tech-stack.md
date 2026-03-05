# ADR-0001: Job Hunter Bot Tech Stack
Date: 2026-03-04
Status: PROPOSED

## Context
The user wants a job hunter bot that discovers, researches, and applies for jobs automatically with a human-in-the-loop review gate. The system needs to handle different job sources, perform RAG for tailoring, and automate browser interactions.

## Decision
We will use the following core technologies:
- **Language**: Python 3.10+ (Required for `browser-use` and PRAW).
- **Orchestration**: **LangGraph**. Provides better control over the "Review Gate" state machine compared to CrewAI.
- **Agent Framework**: **browser-use**. Specifically built for LLM-driven browser automation.
- **Vector Database**: **Qdrant (Local/Cloud)**. Excellent performance for RAG and easy to set up.
- **LLM Provider**: **OpenRouter**. Provides access to Claude 3.5 Sonnet, GPT-4o, and cheaper models like Haiku or Llama 3 for classification.
- **LLM Models**: **Claude 3.5 Sonnet** (Complex Reasoning/Generation) and **Claude 3 Haiku** or **GPT-4o-mini** (Classification/Extraction).
- **Review Gate**: **Telegram Bot API**. Fast, mobile-friendly interface for manual overrides.
- **Job Sources**: Yutori Scouts, PhantomBuster (Webhooks), Reddit (PRAW).
- **Storage**: **SQLite**. Simple, serverless, and perfect for local job tracking and logs.

## Consequences
### Makes easier:
- Explicit state management for the "pending review" status.
- Seamless integration with `browser-use` in a Python environment.
- Low-latency human-in-the-loop via Telegram.

### Makes harder:
- Managing long-running browser sessions.
- Authentication persistence (LinkedIn `li_at` cookie management).

### Trade-offs accepted:
- Using Python instead of Node.js to leverage the superior `browser-use` and `langchain` ecosystem for this specific use case.
