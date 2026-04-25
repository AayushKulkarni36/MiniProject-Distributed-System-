from __future__ import annotations

import time
from dataclasses import dataclass, field
from enum import Enum
from typing import TYPE_CHECKING, Optional

if TYPE_CHECKING:
    from fastapi import WebSocket


class Move(str, Enum):
    ROCK = "rock"
    PAPER = "paper"
    SCISSORS = "scissors"


class RoundResult(str, Enum):
    WIN = "win"
    LOSE = "lose"
    DRAW = "draw"


class RoomPhase(str, Enum):
    WAITING = "waiting"
    PLAYING = "playing"
    ROUND_RESULT = "round_result"
    GAME_OVER = "game_over"


@dataclass
class Player:
    player_id: str
    name: str
    websocket: WebSocket
    current_move: Optional[Move] = None
    wants_rematch: bool = False


@dataclass
class RoundState:
    round_number: int
    moves: dict[str, Move] = field(default_factory=dict)
    result: Optional[RoundResult] = None
    winner_id: Optional[str] = None


@dataclass
class Room:
    room_id: str
    phase: RoomPhase = RoomPhase.WAITING
    players: dict[str, Player] = field(default_factory=dict)
    scores: dict[str, int] = field(default_factory=dict)
    rounds: list[RoundState] = field(default_factory=list)
    current_round: Optional[RoundState] = None
    created_at: float = field(default_factory=time.time)
    winner_id: Optional[str] = None


@dataclass
class PlayerStats:
    name: str
    wins: int = 0
    losses: int = 0
