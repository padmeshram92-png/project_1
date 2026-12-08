# IntraSocial - LAN-Based Internal Social Media Platform

IntraSocial is a self-hosted, LAN-based internal social platform featuring end-to-end encrypted direct messaging, an async FastAPI REST API, and a responsive, emoji-free Streamlit web application.

## Key Engineering Concepts
- **OOP (`app/models.py`)**: `BaseEntity`, `User`, `Post`, `Comment`, and `Message` domain classes with validation and serialization.
- **Decorators (`app/decorators.py`)**: `@require_auth`, `@require_roles(...)`, and `@audit_action(...)` for authentication, RBAC, and security logging.
- **Generators (`app/generators.py`)**: `iter_feed_batches`, `iter_chunked_posts`, and `stream_decrypted_messages` for lazy paginated feed loading and on-demand message decryption.
- **Async I/O (`app/database.py`, `app/api.py`, `app/client.py`, `app/integrations.py`)**: `aiosqlite` (WAL mode) and concurrent `asyncio.gather` / `httpx.AsyncClient` requests.
- **End-to-End Encryption (`app/security.py`)**: `X25519` ECDH + `HKDF-SHA256` + `AES-256-GCM` for direct messages, with `PBKDF2-HMAC-SHA256` password-wrapped private keys.
- **REST API & Web UI**: FastAPI OpenAPI backend paired with a mobile-friendly Streamlit interface.

## Run Command

Start both the FastAPI REST API and the Streamlit Web UI on `0.0.0.0` (accessible across your LAN):

```powershell
python run.py
```

Or start each service individually in separate terminals:

```powershell
python -m uvicorn app.api:app --host 0.0.0.0 --port 8000
python -m streamlit run ui/streamlit_app.py --server.address 0.0.0.0 --server.port 8501
```

## Run Tests

```powershell
python -m pytest -v
```
