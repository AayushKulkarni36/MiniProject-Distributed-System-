from __future__ import annotations

import asyncio
import uuid

from fastapi import WebSocket

from server.models import (
    Move,
    Player,
    PlayerStats,
    Room,
    RoomPhase,
    RoundResult,
    RoundState,
)
from server.protocol import (
    error_msg,
    game_result_msg,
    move_received_msg,
    opponent_disconnected_msg,
    opponent_joined_msg,
    opponent_moved_msg,
    room_created_msg,
    room_joined_msg,
    round_result_msg,
    round_start_msg,
)


def resolve_round(move_a: Move, move_b: Move) -> RoundResult:
    if move_a == move_b:
        return RoundResult.DRAW
    wins = {
        (Move.ROCK, Move.SCISSORS),
        (Move.SCISSORS, Move.PAPER),
        (Move.PAPER, Move.ROCK),
    }
    return RoundResult.WIN if (move_a, move_b) in wins else RoundResult.LOSE


class GameManager:
    def __init__(self) -> None:
        self.rooms: dict[str, Room] = {}
        self.player_room_map: dict[str, str] = {}
        self.player_stats: dict[str, PlayerStats] = {}

    async def create_room(
        self, room_id: str, player_name: str, ws: WebSocket
    ) -> str | None:
        room_id = room_id.strip()
        player_name = player_name.strip()

        if not room_id:
            await ws.send_json(error_msg("Room name cannot be empty."))
            return None
        if not player_name:
            await ws.send_json(error_msg("Player name cannot be empty."))
            return None
        if len(room_id) > 32:
            await ws.send_json(error_msg("Room name too long (max 32 characters)."))
            return None
        if room_id in self.rooms:
            await ws.send_json(error_msg(f"Room '{room_id}' already exists."))
            return None

        player_id = uuid.uuid4().hex[:12]
        player = Player(player_id=player_id, name=player_name, websocket=ws)

        room = Room(room_id=room_id)
        room.players[player_id] = player
        room.scores[player_id] = 0
        self.rooms[room_id] = room
        self.player_room_map[player_id] = room_id

        await ws.send_json(room_created_msg(room_id, player_id))
        return player_id

    async def join_room(
        self, room_id: str, player_name: str, ws: WebSocket
    ) -> str | None:
        room_id = room_id.strip()
        player_name = player_name.strip()

        if not room_id:
            await ws.send_json(error_msg("Room name cannot be empty."))
            return None
        if not player_name:
            await ws.send_json(error_msg("Player name cannot be empty."))
            return None

        room = self.rooms.get(room_id)
        if not room:
            await ws.send_json(error_msg(f"Room '{room_id}' not found."))
            return None
        if len(room.players) >= 2:
            await ws.send_json(error_msg(f"Room '{room_id}' is full."))
            return None

        player_id = uuid.uuid4().hex[:12]
        player = Player(player_id=player_id, name=player_name, websocket=ws)

        room.players[player_id] = player
        room.scores[player_id] = 0
        self.player_room_map[player_id] = room_id

        existing = [p for p in room.players.values() if p.player_id != player_id]
        opponent_name = existing[0].name if existing else None

        await ws.send_json(room_joined_msg(room_id, player_id, opponent_name))

        if opponent_name:
            await existing[0].websocket.send_json(opponent_joined_msg(player_name))

        if len(room.players) == 2:
            await self._start_round(room, 1)

        return player_id

    async def submit_move(self, player_id: str, move_str: str) -> None:
        room = self._get_player_room(player_id)
        if not room:
            return

        try:
            move = Move(move_str)
        except ValueError:
            player = room.players[player_id]
            await player.websocket.send_json(
                error_msg("Invalid move. Choose rock, paper, or scissors.")
            )
            return

        if room.phase != RoomPhase.PLAYING:
            player = room.players[player_id]
            await player.websocket.send_json(error_msg("Not your turn to move."))
            return

        if not room.current_round:
            return

        if player_id in room.current_round.moves:
            player = room.players[player_id]
            await player.websocket.send_json(
                error_msg("You already submitted a move this round.")
            )
            return

        room.current_round.moves[player_id] = move
        player = room.players[player_id]
        await player.websocket.send_json(move_received_msg())

        opponent = self._get_opponent(room, player_id)
        if opponent:
            await opponent.websocket.send_json(opponent_moved_msg())

        if len(room.current_round.moves) == 2:
            await self._resolve_round(room)

    async def play_again(self, player_id: str) -> None:
        room = self._get_player_room(player_id)
        if not room:
            return

        if room.phase != RoomPhase.GAME_OVER:
            player = room.players[player_id]
            await player.websocket.send_json(error_msg("Game is not over yet."))
            return

        player = room.players[player_id]
        player.wants_rematch = True

        if all(p.wants_rematch for p in room.players.values()) and len(room.players) == 2:
            for p in room.players.values():
                p.wants_rematch = False
            room.scores = {pid: 0 for pid in room.players}
            room.rounds = []
            room.current_round = None
            room.winner_id = None
            await self._start_round(room, 1)

    async def handle_disconnect(self, player_id: str) -> None:
        room_id = self.player_room_map.pop(player_id, None)
        if not room_id:
            return
        room = self.rooms.get(room_id)
        if not room:
            return

        room.players.pop(player_id, None)
        room.scores.pop(player_id, None)

        if not room.players:
            del self.rooms[room_id]
            return

        remaining = list(room.players.values())[0]
        room.phase = RoomPhase.WAITING
        room.current_round = None
        room.rounds = []
        room.scores = {remaining.player_id: 0}
        room.winner_id = None
        remaining.wants_rematch = False

        try:
            await remaining.websocket.send_json(opponent_disconnected_msg())
        except Exception:
            del self.rooms[room_id]
            self.player_room_map.pop(remaining.player_id, None)

    def list_rooms(self) -> list[dict]:
        return [
            {
                "room_id": room.room_id,
                "player_count": len(room.players),
                "phase": room.phase.value,
            }
            for room in self.rooms.values()
        ]

    def get_scoreboard(self) -> list[dict]:
        entries = sorted(
            self.player_stats.values(),
            key=lambda s: s.wins,
            reverse=True,
        )
        return [
            {"name": s.name, "wins": s.wins, "losses": s.losses} for s in entries[:20]
        ]

    async def _start_round(self, room: Room, round_number: int) -> None:
        room.phase = RoomPhase.PLAYING
        room.current_round = RoundState(round_number=round_number)
        scores = self._format_scores(room)

        for player in room.players.values():
            player.current_move = None
            await player.websocket.send_json(round_start_msg(round_number, scores))

    async def _resolve_round(self, room: Room) -> None:
        players = list(room.players.values())
        if len(players) != 2 or not room.current_round:
            return

        p1, p2 = players
        move1 = room.current_round.moves[p1.player_id]
        move2 = room.current_round.moves[p2.player_id]

        result = resolve_round(move1, move2)

        if result == RoundResult.WIN:
            room.scores[p1.player_id] = room.scores.get(p1.player_id, 0) + 1
        elif result == RoundResult.LOSE:
            room.scores[p2.player_id] = room.scores.get(p2.player_id, 0) + 1

        scores = self._format_scores(room)
        rn = room.current_round.round_number

        await p1.websocket.send_json(
            round_result_msg(rn, move1.value, move2.value, result.value, scores)
        )

        p2_result = (
            RoundResult.WIN.value
            if result == RoundResult.LOSE
            else RoundResult.LOSE.value
            if result == RoundResult.WIN
            else RoundResult.DRAW.value
        )
        await p2.websocket.send_json(
            round_result_msg(rn, move2.value, move1.value, p2_result, scores)
        )

        room.rounds.append(room.current_round)

        for pid, score in room.scores.items():
            if score >= 2:
                room.phase = RoomPhase.GAME_OVER
                room.winner_id = pid
                await self._send_game_result(room)
                self._update_stats(room)
                return

        room.phase = RoomPhase.ROUND_RESULT
        await asyncio.sleep(2)

        if len(room.players) == 2 and room.phase == RoomPhase.ROUND_RESULT:
            await self._start_round(room, rn + 1)

    async def _send_game_result(self, room: Room) -> None:
        scores = self._format_scores(room)
        rounds_summary = []
        for r in room.rounds:
            round_data = {"round_number": r.round_number, "moves": {}}
            for pid, move in r.moves.items():
                player = room.players.get(pid)
                if player:
                    round_data["moves"][player.name] = move.value
            rounds_summary.append(round_data)

        players = list(room.players.values())
        for player in players:
            if player.player_id == room.winner_id:
                result = "win"
            else:
                result = "lose"
            await player.websocket.send_json(
                game_result_msg(result, scores, rounds_summary)
            )

    def _update_stats(self, room: Room) -> None:
        for player in room.players.values():
            if player.name not in self.player_stats:
                self.player_stats[player.name] = PlayerStats(name=player.name)
            stats = self.player_stats[player.name]
            if player.player_id == room.winner_id:
                stats.wins += 1
            else:
                stats.losses += 1

    def _format_scores(self, room: Room) -> dict[str, int]:
        return {
            room.players[pid].name: score
            for pid, score in room.scores.items()
            if pid in room.players
        }

    def _get_player_room(self, player_id: str) -> Room | None:
        room_id = self.player_room_map.get(player_id)
        if not room_id:
            return None
        return self.rooms.get(room_id)

    def _get_opponent(self, room: Room, player_id: str) -> Player | None:
        for pid, player in room.players.items():
            if pid != player_id:
                return player
        return None


game_manager = GameManager()
