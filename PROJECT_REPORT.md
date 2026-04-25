# Project Report: Distributed Multiplayer Rock Paper Scissors

---

## Table of Contents

1. [Abstract](#1-abstract)
2. [Introduction](#2-introduction)
3. [Importance of Project Topic](#3-importance-of-project-topic)
4. [Methodology / Flow of the System](#4-methodology--flow-of-the-system)
5. [List of Tables, Entities, and Attributes](#5-list-of-tables-entities-and-attributes)
6. [ER Diagram of Project](#6-er-diagram-of-project)
7. [All Tables with Inserted Values](#7-all-tables-with-inserted-values)
8. [Software and Hardware Requirements](#8-software-and-hardware-requirements)
9. [Conclusion](#9-conclusion)

---

## 1. Abstract

This project implements a **Distributed Multiplayer Rock Paper Scissors (RPS)** game using a client-server architecture. A central game server built with Python and the FastAPI framework manages all game logic, matchmaking, and state, while multiple players connect simultaneously through browser-based clients using WebSocket connections. The system supports named game lobbies, best-of-3 match format, real-time score tracking, a global leaderboard, and rematch functionality. The entire application is containerized using Docker, enabling single-command deployment via `docker compose up`. The project demonstrates core distributed systems principles including real-time bidirectional communication, centralized state management, concurrent client handling, and fault-tolerant disconnection recovery — all within the accessible context of a classic game.

---

## 2. Introduction

### 2.1 Background

Rock Paper Scissors is one of the simplest and most universally understood games, making it an ideal candidate for demonstrating distributed computing concepts. While the game logic itself is trivial, building a real-time multiplayer version that handles concurrent connections, synchronized state, and network failures introduces meaningful distributed systems challenges.

### 2.2 Problem Statement

Traditional implementations of multiplayer games often require complex infrastructure, dedicated game engines, or third-party services. There is a need for a lightweight, self-contained, easily deployable multiplayer game system that can be shared among friends with minimal setup while still demonstrating sound distributed systems design.

### 2.3 Objective

The objectives of this project are:

- Build a real-time multiplayer RPS game where multiple independent clients connect to a central authoritative server.
- Use WebSockets for low-latency, bidirectional communication between clients and server.
- Implement lobby-based matchmaking with named game rooms.
- Support best-of-3 match format with live score tracking.
- Provide a global scoreboard across all matches.
- Package the entire system for single-command deployment using Docker.
- Handle edge cases such as player disconnection, invalid inputs, and concurrent move submissions.

### 2.4 Scope

The project encompasses:

- A Python/FastAPI backend server with WebSocket support.
- A browser-based single-page frontend (HTML, CSS, JavaScript).
- In-memory data management (no external database required).
- Docker containerization for portable deployment.
- Unit tests for game logic and protocol validation.

---

## 3. Importance of Project Topic

### 3.1 Distributed Systems Relevance

This project directly addresses several foundational concepts in distributed computing:

| Concept | How It Is Demonstrated |
|---|---|
| **Client-Server Architecture** | Multiple browser clients connect to a single authoritative game server. The server and clients run as separate processes, potentially on separate machines. |
| **Real-Time Communication** | WebSockets provide persistent, full-duplex connections. The server pushes state updates (round results, opponent moves) to clients without polling. |
| **Concurrency** | The server handles multiple simultaneous WebSocket connections using Python's `asyncio` event loop. Two players in the same room submit moves concurrently. |
| **State Synchronization** | The server maintains a single source of truth for all game state. Both clients see consistent scores, round results, and room status. |
| **Fault Tolerance** | The system gracefully handles player disconnections mid-game, cleaning up room state and notifying remaining players. |
| **Scalability Pattern** | The architecture (central server, stateless clients) follows the same pattern used by production multiplayer systems, chat applications, and collaborative tools. |

### 3.2 Practical Applications

The techniques used in this project apply directly to:

- **Online gaming platforms** — lobby systems, matchmaking, real-time game state.
- **Collaborative applications** — shared documents, whiteboards, project management tools.
- **Chat and messaging systems** — WebSocket-based real-time messaging.
- **Financial trading platforms** — low-latency real-time data feeds.
- **IoT dashboards** — live sensor data streaming to multiple browser clients.

### 3.3 Educational Value

The project serves as a practical, hands-on exercise in:

- Network programming with WebSockets.
- Asynchronous programming with Python's `asyncio`.
- State machine design for game logic.
- Message protocol design (JSON over WebSocket).
- Containerized application deployment with Docker.
- Frontend-backend integration in a distributed system.

---

## 4. Methodology / Flow of the System

### 4.1 System Architecture

```
┌──────────────────┐         WebSocket          ┌─────────────────────────┐
│  Player 1        │◄──────────────────────────► │                         │
│  (Browser Client) │         /ws                │    Game Server          │
└──────────────────┘                             │    (FastAPI + Uvicorn)  │
                                                 │                         │
┌──────────────────┐         WebSocket          │  ┌───────────────────┐  │
│  Player 2        │◄──────────────────────────► │  │  GameManager      │  │
│  (Browser Client) │         /ws                │  │  - rooms          │  │
└──────────────────┘                             │  │  - player_room_map│  │
                                                 │  │  - player_stats   │  │
┌──────────────────┐         WebSocket          │  └───────────────────┘  │
│  Player N        │◄──────────────────────────► │                         │
│  (Browser Client) │         /ws                │  Static Files (HTML/    │
└──────────────────┘                             │  CSS/JS) served at /    │
                                                 └─────────────────────────┘
                                                          │
                                                    Docker Container
                                                    (Port 8000)
```

### 4.2 Technology Stack

| Layer | Technology | Purpose |
|---|---|---|
| Backend Framework | FastAPI 0.115.0 | HTTP server, WebSocket endpoint, static file serving |
| ASGI Server | Uvicorn 0.30.6 | Runs the FastAPI application with async support |
| Communication | WebSockets | Real-time bidirectional messaging between clients and server |
| Frontend | HTML5, CSS3, JavaScript (ES6) | Single-page browser UI |
| Containerization | Docker, Docker Compose | Portable, single-command deployment |
| Language | Python 3.12 | Server-side logic |
| Testing | pytest | Unit tests for game logic and protocol |

### 4.3 Game State Machine

The server manages each room through a well-defined state machine:

```
                         ┌──────────────────────────────────────────────┐
                         │                                              │
                         ▼                                              │
                    ┌──────────┐    2nd player     ┌──────────┐         │
   create_room     │          │    joins           │          │         │
   ──────────────► │ WAITING  │───────────────────►│ PLAYING  │         │
   join_room       │ (1 player)│                    │ (round in│         │
   (1st player)    └──────────┘◄───────────────────│ progress) │        │
                        │       opponent disconnects└────┬─────┘         │
                        │                                │               │
                   sole player                     both moves            │
                   disconnects                     submitted             │
                        │                                │               │
                        ▼                                ▼               │
                   ┌──────────┐                  ┌──────────────┐        │
                   │   ROOM   │                  │ ROUND_RESULT │        │
                   │ DELETED  │                  │ (2s pause)   │        │
                   └──────────┘                  └──────┬───────┘        │
                                                        │                │
                                            ┌───────────┴──────────┐     │
                                            │                      │     │
                                     no winner yet          someone has  │
                                     (< 2 wins)            2 wins       │
                                            │                      │     │
                                            │                      ▼     │
                                            │              ┌───────────┐ │
                                            │              │ GAME_OVER │ │
                                            │              └─────┬─────┘ │
                                            │                    │       │
                                            │            both request    │
                                            │              rematch       │
                                            │                    │       │
                                            └──────┐     ┌──────┘       │
                                                   ▼     ▼              │
                                             back to PLAYING ───────────┘
```

**State Transitions:**

| From | To | Trigger |
|---|---|---|
| (new) | WAITING | Player creates a room |
| WAITING | PLAYING | Second player joins the room |
| PLAYING | ROUND_RESULT | Both players submit their moves |
| ROUND_RESULT | PLAYING | No player has 2 wins yet (next round after 2-second delay) |
| ROUND_RESULT | GAME_OVER | A player reaches 2 wins |
| GAME_OVER | PLAYING | Both players request a rematch |
| PLAYING / ROUND_RESULT / GAME_OVER | WAITING | One player disconnects |
| WAITING | (deleted) | The sole remaining player disconnects |

### 4.4 WebSocket Message Protocol

All communication uses JSON messages over WebSocket with a `"type"` field for routing.

**Client to Server Messages:**

| Message Type | Fields | Description |
|---|---|---|
| `create_room` | `name`, `room_id` | Create a new named lobby and join it |
| `join_room` | `name`, `room_id` | Join an existing lobby by name |
| `submit_move` | `move` ("rock" / "paper" / "scissors") | Submit move for the current round |
| `play_again` | (none) | Request a rematch after game over |
| `leave_room` | (none) | Voluntarily leave the current room |
| `list_rooms` | (none) | Request list of available rooms |
| `get_scoreboard` | (none) | Request the global scoreboard |

**Server to Client Messages:**

| Message Type | Fields | Description |
|---|---|---|
| `room_created` | `room_id`, `player_id` | Confirms room creation, assigns player ID |
| `room_joined` | `room_id`, `player_id`, `opponent_name` | Confirms join; includes opponent if present |
| `opponent_joined` | `opponent_name` | Sent to waiting player when opponent arrives |
| `round_start` | `round_number`, `scores` | New round begins |
| `move_received` | `message` | Acknowledges move was recorded |
| `opponent_moved` | (none) | Opponent has locked in a move (not revealed) |
| `round_result` | `round_number`, `your_move`, `opponent_move`, `result`, `scores` | Round outcome (personalized per player) |
| `game_result` | `result`, `final_scores`, `rounds` | Best-of-3 concluded |
| `room_list` | `rooms` | List of available rooms |
| `scoreboard` | `entries` | Global scoreboard |
| `opponent_disconnected` | `message` | Opponent left mid-game |
| `error` | `message` | Validation or state error |

### 4.5 Game Flow (Complete Match)

```
 Player A (Browser)                Server                  Player B (Browser)
       │                              │                              │
       │──create_room(Alice,room1)───►│                              │
       │◄──room_created(room1,id_A)───│                              │
       │                              │                              │
       │   [Waiting Screen]           │                              │
       │                              │◄──join_room(Bob,room1)───────│
       │                              │──room_joined(room1,id_B)────►│
       │◄──opponent_joined(Bob)───────│                              │
       │                              │                              │
       │◄──round_start(1, scores)─────│──round_start(1, scores)─────►│
       │                              │                              │
       │──submit_move(rock)──────────►│                              │
       │◄──move_received──────────────│                              │
       │                              │──opponent_moved──────────────►│
       │                              │                              │
       │                              │◄──submit_move(scissors)──────│
       │                              │──move_received──────────────►│
       │◄──opponent_moved─────────────│                              │
       │                              │                              │
       │◄──round_result(win)──────────│──round_result(lose)─────────►│
       │                              │                              │
       │        [2-second delay]      │        [2-second delay]      │
       │                              │                              │
       │◄──round_start(2, scores)─────│──round_start(2, scores)─────►│
       │                              │                              │
       │      [...round 2 plays out similarly...]                    │
       │                              │                              │
       │◄──game_result(win)───────────│──game_result(lose)──────────►│
       │                              │                              │
       │   [Game Over Screen]         │         [Game Over Screen]   │
```

### 4.6 Win Resolution Logic

The server uses a pure function to resolve each round:

```
Rock     beats Scissors
Scissors beats Paper
Paper    beats Rock
Same     vs   Same     = Draw
```

Draws do not count toward the best-of-3 win tally. The round counter still increments. First player to accumulate **2 wins** takes the match.

### 4.7 Module Structure

```
Idea1/
├── docker-compose.yml           # Container orchestration
├── Dockerfile                   # Container build instructions
├── requirements.txt             # Python dependencies
├── README.md                    # Setup and usage guide
├── PROJECT_REPORT.md            # This report
├── server/
│   ├── __init__.py              # Package marker
│   ├── main.py                  # FastAPI app entry point, routes, static file mount
│   ├── models.py                # Data models: Move, RoomPhase, Player, Room, RoundState, PlayerStats
│   ├── protocol.py              # Message type constants and JSON builder functions
│   ├── game_manager.py          # Core game logic: room management, move resolution, scoring
│   └── websocket_handler.py     # WebSocket connection handler, message routing
├── static/
│   └── index.html               # Complete frontend: HTML structure, CSS styling, JavaScript logic
└── tests/
    ├── __init__.py              # Package marker
    ├── test_game_logic.py       # Unit tests for round resolution (all 9 move combinations)
    └── test_protocol.py         # Unit tests for message format validation
```

---

## 5. List of Tables, Entities, and Attributes

This system uses **in-memory data structures** rather than a traditional relational database. The following tables describe the logical entities, their attributes, data types, and constraints as they exist within the server's memory at runtime.

### 5.1 Entity: Player

| Attribute | Data Type | Constraints | Description |
|---|---|---|---|
| `player_id` | `str` (12-char hex) | Primary Key, Server-generated (UUID4) | Unique identifier assigned by server |
| `name` | `str` | Not empty, Max 20 characters | Display name chosen by the player |
| `websocket` | `WebSocket` | Not null (active connection) | Live WebSocket connection reference |
| `current_move` | `Move` (enum) or `None` | One of: rock, paper, scissors, None | Player's move for the current round |
| `wants_rematch` | `bool` | Default: False | Whether player has requested a rematch |

### 5.2 Entity: Room

| Attribute | Data Type | Constraints | Description |
|---|---|---|---|
| `room_id` | `str` | Primary Key, Max 32 characters, Unique | Named lobby identifier chosen by creator |
| `phase` | `RoomPhase` (enum) | One of: waiting, playing, round_result, game_over | Current state of the room |
| `players` | `dict[str, Player]` | Max 2 entries | Players currently in the room (keyed by player_id) |
| `scores` | `dict[str, int]` | Non-negative integers | Win count per player in current match |
| `rounds` | `list[RoundState]` | Ordered list | History of completed rounds |
| `current_round` | `RoundState` or `None` | Null when not in PLAYING phase | The active round being played |
| `created_at` | `float` | Auto-generated (Unix timestamp) | When the room was created |
| `winner_id` | `str` or `None` | Must reference a valid player_id | Player who won the match (set at GAME_OVER) |

### 5.3 Entity: RoundState

| Attribute | Data Type | Constraints | Description |
|---|---|---|---|
| `round_number` | `int` | Positive integer, starts at 1 | Sequential round number within the match |
| `moves` | `dict[str, Move]` | Max 2 entries (one per player) | Moves submitted by each player (keyed by player_id) |
| `result` | `RoundResult` (enum) or `None` | One of: win, lose, draw, None | Result from the perspective of player 1 |
| `winner_id` | `str` or `None` | Must reference a valid player_id | Player who won this round (None if draw) |

### 5.4 Entity: PlayerStats

| Attribute | Data Type | Constraints | Description |
|---|---|---|---|
| `name` | `str` | Primary Key (unique display name) | Player display name |
| `wins` | `int` | Non-negative, Default: 0 | Total matches won across all games |
| `losses` | `int` | Non-negative, Default: 0 | Total matches lost across all games |

### 5.5 Enumeration Types

**Move:**

| Value | Description |
|---|---|
| `rock` | Rock — beats scissors, loses to paper |
| `paper` | Paper — beats rock, loses to scissors |
| `scissors` | Scissors — beats paper, loses to rock |

**RoomPhase:**

| Value | Description |
|---|---|
| `waiting` | Room has 0 or 1 player; waiting for opponent |
| `playing` | Both players present; round in progress, accepting moves |
| `round_result` | Round just resolved; showing results before next round |
| `game_over` | Match concluded; one player reached 2 wins |

**RoundResult:**

| Value | Description |
|---|---|
| `win` | The first player (from perspective of) wins the round |
| `lose` | The first player loses the round |
| `draw` | Both players chose the same move |

### 5.6 Global State Collections (Server Memory)

| Collection | Key | Value | Description |
|---|---|---|---|
| `rooms` | `room_id` (str) | `Room` object | All active game rooms |
| `player_room_map` | `player_id` (str) | `room_id` (str) | Maps each connected player to their room for O(1) disconnect lookup |
| `player_stats` | `name` (str) | `PlayerStats` object | Cumulative win/loss statistics per player name |

---

## 6. ER Diagram of Project

### 6.1 Entity-Relationship Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                                                                 │
│   ┌─────────────────┐         contains          ┌───────────┐  │
│   │                 │        (1 to 0..2)         │           │  │
│   │      ROOM       │◄─────────────────────────► │  PLAYER   │  │
│   │                 │                            │           │  │
│   │  PK: room_id    │                            │ PK: player│  │
│   │  phase          │                            │     _id   │  │
│   │  created_at     │                            │ name      │  │
│   │  winner_id (FK) │                            │ websocket │  │
│   │                 │                            │ current_  │  │
│   └────────┬────────┘                            │   move    │  │
│            │                                     │ wants_    │  │
│            │ has                                  │   rematch │  │
│            │ (1 to 0..N)                         └─────┬─────┘  │
│            │                                           │        │
│            ▼                                           │        │
│   ┌─────────────────┐                                  │        │
│   │                 │         submits_move              │        │
│   │  ROUND_STATE    │◄─────────────────────────────────┘        │
│   │                 │         (0..2 per round)                  │
│   │  round_number   │                                           │
│   │  moves          │                                           │
│   │  result         │                                           │
│   │  winner_id (FK) │                                           │
│   │                 │                                           │
│   └─────────────────┘                                           │
│                                                                 │
│                                                                 │
│   ┌─────────────────┐                                           │
│   │                 │         aggregated from match results      │
│   │  PLAYER_STATS   │◄─────────────────────────────────────     │
│   │                 │                                           │
│   │  PK: name       │                                           │
│   │  wins           │                                           │
│   │  losses         │                                           │
│   │                 │                                           │
│   └─────────────────┘                                           │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

### 6.2 Relationship Descriptions

| Relationship | Entities | Cardinality | Description |
|---|---|---|---|
| **contains** | Room ↔ Player | 1 : 0..2 | A room contains zero, one, or two players. A player belongs to at most one room. |
| **has** | Room → RoundState | 1 : 0..N | A room has zero or more completed rounds. Each round belongs to exactly one room. |
| **submits_move** | Player → RoundState | 0..2 : 1 | Each round has up to two moves, one per player. A player submits one move per round. |
| **tracks** | PlayerStats ← Player | 1 : 1 | PlayerStats aggregates historical results for a player name across all matches. |
| **winner** | Room → Player | 0..1 : 1 | At GAME_OVER, the room references the winning player via `winner_id`. |

### 6.3 Mapping to Server Data Structures

```
GameManager (Singleton)
│
├── rooms: dict[room_id → Room]
│   │
│   └── Room
│       ├── room_id (PK)
│       ├── phase: RoomPhase
│       ├── players: dict[player_id → Player]
│       │   └── Player
│       │       ├── player_id (PK)
│       │       ├── name
│       │       ├── websocket
│       │       ├── current_move
│       │       └── wants_rematch
│       ├── scores: dict[player_id → int]
│       ├── rounds: list[RoundState]
│       │   └── RoundState
│       │       ├── round_number
│       │       ├── moves: dict[player_id → Move]
│       │       ├── result
│       │       └── winner_id
│       ├── current_round: RoundState | None
│       ├── created_at
│       └── winner_id
│
├── player_room_map: dict[player_id → room_id]
│
└── player_stats: dict[name → PlayerStats]
    └── PlayerStats
        ├── name (PK)
        ├── wins
        └── losses
```

---

## 7. All Tables with Inserted Values

The following tables show example data as it would exist in server memory during and after a sample game session where Alice and Bob play a best-of-3 match in a room called "arena-1".

### 7.1 Rooms Table

| room_id | phase | player_count | created_at | winner_id |
|---|---|---|---|---|
| `arena-1` | `game_over` | 2 | 1745600000.0 | `a1b2c3d4e5f6` |
| `casual-room` | `waiting` | 1 | 1745600120.0 | `None` |

### 7.2 Players Table (within room "arena-1")

| player_id | name | current_move | wants_rematch | room_id |
|---|---|---|---|---|
| `a1b2c3d4e5f6` | Alice | `None` | `False` | `arena-1` |
| `f6e5d4c3b2a1` | Bob | `None` | `False` | `arena-1` |

### 7.3 Players Table (within room "casual-room")

| player_id | name | current_move | wants_rematch | room_id |
|---|---|---|---|---|
| `1a2b3c4d5e6f` | Charlie | `None` | `False` | `casual-room` |

### 7.4 Scores Table (within room "arena-1")

| player_id | player_name | score |
|---|---|---|
| `a1b2c3d4e5f6` | Alice | 2 |
| `f6e5d4c3b2a1` | Bob | 1 |

### 7.5 Round History (within room "arena-1")

| round_number | Player A (Alice) Move | Player B (Bob) Move | Result (A's perspective) |
|---|---|---|---|
| 1 | rock | scissors | **Win** (Alice) |
| 2 | paper | rock | **Win** (Alice) |

*Alice wins 2-0 in 2 rounds. Match concludes.*

### 7.6 Player-Room Map

| player_id | room_id |
|---|---|
| `a1b2c3d4e5f6` | `arena-1` |
| `f6e5d4c3b2a1` | `arena-1` |
| `1a2b3c4d5e6f` | `casual-room` |

### 7.7 Player Stats Table (Global Scoreboard)

| name | wins | losses |
|---|---|---|
| Alice | 3 | 1 |
| Bob | 2 | 2 |
| Charlie | 1 | 3 |
| Dana | 1 | 0 |

### 7.8 Sample Extended Match (with Draws)

This example shows a match where draws occur, demonstrating that draws do not count toward the best-of-3 tally:

| round_number | Alice Move | Bob Move | Result | Alice Score | Bob Score |
|---|---|---|---|---|---|
| 1 | rock | rock | **Draw** | 0 | 0 |
| 2 | scissors | rock | Bob wins | 0 | 1 |
| 3 | paper | paper | **Draw** | 0 | 1 |
| 4 | rock | scissors | Alice wins | 1 | 1 |
| 5 | paper | rock | Alice wins | 2 | 1 |

*Alice wins 2-1 after 5 rounds (2 draws did not affect the score).*

### 7.9 WebSocket Message Examples (as exchanged in JSON)

**Client sends — Create Room:**
```json
{"type": "create_room", "name": "Alice", "room_id": "arena-1"}
```

**Server responds — Room Created:**
```json
{"type": "room_created", "room_id": "arena-1", "player_id": "a1b2c3d4e5f6"}
```

**Client sends — Submit Move:**
```json
{"type": "submit_move", "move": "rock"}
```

**Server responds — Round Result (to Alice):**
```json
{
  "type": "round_result",
  "round_number": 1,
  "your_move": "rock",
  "opponent_move": "scissors",
  "result": "win",
  "scores": {"Alice": 1, "Bob": 0}
}
```

**Server responds — Game Result (to Alice):**
```json
{
  "type": "game_result",
  "result": "win",
  "final_scores": {"Alice": 2, "Bob": 0},
  "rounds": [
    {"round_number": 1, "moves": {"Alice": "rock", "Bob": "scissors"}},
    {"round_number": 2, "moves": {"Alice": "paper", "Bob": "rock"}}
  ]
}
```

---

## 8. Software and Hardware Requirements

### 8.1 Software Requirements

#### For Running the Application (Docker — Recommended)

| Software | Version | Purpose |
|---|---|---|
| Docker Engine | 20.10+ | Container runtime |
| Docker Compose | 2.0+ (v2 plugin) | Container orchestration |
| Web Browser | Chrome 90+, Firefox 88+, Safari 15+, Edge 90+ | Game client (WebSocket support required) |
| Operating System | Linux, macOS, or Windows 10/11 | Host OS (any OS with Docker support) |

#### For Running Without Docker (Bare Install)

| Software | Version | Purpose |
|---|---|---|
| Python | 3.12+ | Server runtime |
| pip | 21.0+ | Python package manager |
| FastAPI | 0.115.0 | Web framework with WebSocket support |
| Uvicorn | 0.30.6 (with `standard` extras) | ASGI server |
| Web Browser | Chrome 90+, Firefox 88+, Safari 15+, Edge 90+ | Game client |

#### For Development and Testing

| Software | Version | Purpose |
|---|---|---|
| pytest | 8.0+ | Unit test framework |
| Git | 2.30+ | Version control |
| Text Editor / IDE | Any (VS Code recommended) | Code editing |

### 8.2 Hardware Requirements

#### Minimum Requirements (Server)

| Component | Specification |
|---|---|
| Processor | 1 GHz single-core (x86_64 or ARM64) |
| RAM | 512 MB |
| Disk Space | 500 MB (Docker image ~150 MB + OS) |
| Network | Any network connection (localhost for local play, LAN/WAN for remote play) |

#### Recommended Requirements (Server)

| Component | Specification |
|---|---|
| Processor | 2 GHz dual-core |
| RAM | 1 GB |
| Disk Space | 1 GB |
| Network | Stable broadband connection (for remote multiplayer) |

#### Client Requirements

| Component | Specification |
|---|---|
| Processor | Any modern processor (2015+) |
| RAM | 512 MB available for browser |
| Display | 320px minimum width (responsive design) |
| Network | Same network as server (LAN) or internet access (WAN) |

### 8.3 Network Requirements

| Requirement | Details |
|---|---|
| Port | TCP 8000 (configurable) must be accessible |
| Protocol | HTTP (for static files) and WebSocket (ws://) on same port |
| Firewall | Port 8000 must be open for remote players |
| Latency | < 200ms recommended for responsive gameplay |

### 8.4 Deployment Command

```bash
# Clone the repository
git clone <repository-url>
cd Idea1

# Start the server (single command)
docker compose up --build

# Open in browser
# http://localhost:8000
```

---

## 9. Conclusion

### 9.1 Summary

This project successfully implements a fully functional distributed multiplayer Rock Paper Scissors game that demonstrates core distributed systems concepts within an accessible, engaging application. The system achieves all stated objectives:

- **Real-time multiplayer gameplay** — Two players interact simultaneously through a responsive browser interface with sub-second latency via WebSocket connections.
- **Lobby-based matchmaking** — Players create and join named game rooms, with a live room list showing available games.
- **Best-of-3 format** — Matches follow the best-of-3 format with proper draw handling, live score tracking, and round-by-round history.
- **Global scoreboard** — Cumulative player statistics persist across matches within a server session.
- **Graceful disconnection handling** — When a player disconnects mid-game, the opponent is notified and the room resets cleanly.
- **Single-command deployment** — The entire application runs with `docker compose up`, requiring no manual dependency installation.

### 9.2 Key Technical Achievements

- **Server-authoritative architecture** — All game logic runs on the server, preventing client-side cheating and ensuring consistent state across all connected clients.
- **Asynchronous concurrency** — The server handles multiple simultaneous WebSocket connections using Python's `asyncio` event loop, processing messages concurrently without threads or locks.
- **Robust state machine** — The game room lifecycle is governed by a well-defined state machine with explicit transitions, handling all edge cases including mid-game disconnections and simultaneous move submissions.
- **Protocol-driven communication** — A typed message protocol with builder functions ensures consistent message formatting between server and client, validated by unit tests.
- **Zero external dependencies** — The system requires no database, message queue, or external service — all state is managed in-memory for simplicity and portability.

### 9.3 Limitations and Future Scope

| Limitation | Potential Enhancement |
|---|---|
| In-memory state is lost on server restart | Add persistence with SQLite or Redis |
| Maximum 2 players per room | Support tournament brackets with N players |
| Single server instance | Horizontal scaling with Redis-backed state sharing |
| LAN/localhost only (without port forwarding) | Deploy to cloud (AWS, Railway, Fly.io) for public access |
| No player authentication | Add user accounts with login/registration |
| No spectator mode | Allow read-only observers in game rooms |
| No chat functionality | Add in-game text chat between players |
| Basic UI with no animations | Add move reveal animations, sound effects, particle effects |

### 9.4 Learning Outcomes

Through the development of this project, the following distributed systems and software engineering skills were exercised:

1. **WebSocket programming** — Implementing persistent, bidirectional communication channels for real-time data exchange.
2. **Asynchronous programming** — Using Python's `async/await` patterns for non-blocking I/O and concurrent connection handling.
3. **State machine design** — Modeling complex game lifecycle as explicit states and transitions with guard conditions.
4. **Protocol design** — Defining a structured message format for client-server communication.
5. **Containerization** — Packaging a multi-component application into a single Docker container for portable deployment.
6. **Fault tolerance** — Handling unexpected disconnections, invalid inputs, and race conditions gracefully.
7. **Full-stack development** — Building both server-side logic and client-side UI within a cohesive, integrated system.

---

*Report prepared for the Distributed Multiplayer Rock Paper Scissors project.*
*Technology Stack: Python 3.12, FastAPI, WebSockets, HTML/CSS/JavaScript, Docker.*
