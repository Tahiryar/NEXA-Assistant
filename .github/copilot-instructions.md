# AI Coding Agent Instructions for NEXA Assistant

## Architecture Overview
This is a voice-enabled AI personal assistant with modular backend (FastAPI) and React frontend. Core flow: Voice input → Intent detection → Tool routing/Brain processing → Response generation → Voice output.

**Key Components:**
- `backend/app/core/router.py`: Routes requests based on Groq-detected intents (chat/reminder/email/lms/task)
- `backend/app/core/brain.py`: Main decision engine using memory search and task management
- `backend/app/memory/memory_store.py`: SQLite-based conversation history + Chroma vector store (currently keyword search)
- `backend/app/tools/`: Specialized handlers (e.g., `reminder_tool.py` returns "⏰ Reminder saved: {text}")
- `backend/app/voice/`: STT (Google Speech) and TTS (pyttsx3) integration

## Development Workflows
- **Backend API**: `uvicorn app.main:app --reload` (serves /chat endpoint)
- **Voice Mode**: `python app/run_voice.py` (continuous listen-respond loop)
- **Frontend UI**: `cd frontend/my-brain-agent && npm run dev` (Vite React app)
- **Gmail Auth**: `python auth.py` (OAuth flow, generates token.json)
- **Testing**: Run scripts in `tests/` directory (currently empty)

## Code Patterns & Conventions
- **Intent Detection**: Use Groq API with structured JSON prompts (see `ai_router.py`)
- **Memory Integration**: Always call `search_similar_memories()` and `get_pending_tasks()` before responding (see `brain.py` process flow)
- **Tool Responses**: Keep simple, emoji-prefixed (e.g., `return f"📧 Email sent: {text}"`)
- **Configuration**: API keys in `config.py` (currently hardcoded - move to env vars)
- **Dependencies**: Install from `requirements.txt` (includes groq, langchain, google-api-python-client)

## Integration Points
- **Groq API**: Primary AI provider (llama-3.1-8b-instant model)
- **Google Services**: Gmail readonly scope, Speech Recognition
- **Vector Search**: ChromaDB setup in `memory_store.py` (embeddings commented out)
- **Task Management**: Stored in memory table with status/deadline fields

## Common Pitfalls
- Router vs Brain: `router.py` uses simple intent detection; `brain.py` has full context-aware processing
- Memory Search: Currently basic LIKE queries - replace with embeddings for production
- Voice Loop: Handles "stop" command to exit (see `run_voice.py`)
- API Limits: Groq has token limits (512 max in config)

Reference: `README.md` (minimal), `config.py` for settings, `main.py` for API structure.