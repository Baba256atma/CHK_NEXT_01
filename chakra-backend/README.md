# Chakra Backend (FastAPI)

Backend service for the Chakra Visualization app.

## Endpoints
- `GET /api/chakras` — list initial chakras (`ChakraShapeConfig[]`).
- `POST /api/register` — register a user `{ email, nickname }`.
- `POST /api/chat` — send `{ message }`, returns `ChakraInstruction` with actions + reply.
- `GET /health` — health check.

## Development
```
pip install -r requirements.txt
uvicorn app.main:app --reload
```

The backend uses a simple in-memory field; extend services for persistence or AI-driven chat later.
