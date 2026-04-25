# Rock Paper Scissors — Multiplayer

A real-time multiplayer Rock Paper Scissors game. Create a room, invite a friend, and play best-of-3.

## Quick Start

```bash
docker-compose up --build
```

Open **http://localhost:8000** in two browser tabs (or share the URL with a friend on the same network).

## How to Play

1. Enter your name
2. Create a room or join an existing one
3. Wait for your opponent
4. Pick Rock, Paper, or Scissors each round
5. First to 2 wins takes the match

## Running Without Docker

Requires Python 3.12+.

```bash
pip install -r requirements.txt
uvicorn server.main:app --host 0.0.0.0 --port 8000
```

## Running Tests

```bash
pip install pytest
pytest tests/
```

## Architecture

- **Backend**: Python + FastAPI with WebSocket support
- **Frontend**: Single-page HTML/CSS/JS served as a static file
- **Communication**: WebSockets for real-time bidirectional messaging
- **State**: In-memory (no database)
