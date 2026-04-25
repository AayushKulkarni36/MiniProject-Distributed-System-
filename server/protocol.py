class MsgType:
    CREATE_ROOM = "create_room"
    JOIN_ROOM = "join_room"
    SUBMIT_MOVE = "submit_move"
    PLAY_AGAIN = "play_again"
    LEAVE_ROOM = "leave_room"
    LIST_ROOMS = "list_rooms"
    GET_SCOREBOARD = "get_scoreboard"

    ROOM_CREATED = "room_created"
    ROOM_JOINED = "room_joined"
    OPPONENT_JOINED = "opponent_joined"
    ROUND_START = "round_start"
    MOVE_RECEIVED = "move_received"
    OPPONENT_MOVED = "opponent_moved"
    ROUND_RESULT = "round_result"
    GAME_RESULT = "game_result"
    ROOM_LIST = "room_list"
    SCOREBOARD = "scoreboard"
    OPPONENT_DISCONNECTED = "opponent_disconnected"
    ERROR = "error"
    ROOM_CLOSED = "room_closed"


def error_msg(message: str) -> dict:
    return {"type": MsgType.ERROR, "message": message}


def room_created_msg(room_id: str, player_id: str) -> dict:
    return {"type": MsgType.ROOM_CREATED, "room_id": room_id, "player_id": player_id}


def room_joined_msg(room_id: str, player_id: str, opponent_name: str | None) -> dict:
    return {
        "type": MsgType.ROOM_JOINED,
        "room_id": room_id,
        "player_id": player_id,
        "opponent_name": opponent_name,
    }


def opponent_joined_msg(opponent_name: str) -> dict:
    return {"type": MsgType.OPPONENT_JOINED, "opponent_name": opponent_name}


def round_start_msg(round_number: int, scores: dict[str, int]) -> dict:
    return {"type": MsgType.ROUND_START, "round_number": round_number, "scores": scores}


def move_received_msg() -> dict:
    return {"type": MsgType.MOVE_RECEIVED, "message": "Move locked in. Waiting for opponent."}


def opponent_moved_msg() -> dict:
    return {"type": MsgType.OPPONENT_MOVED}


def round_result_msg(
    round_number: int,
    your_move: str,
    opponent_move: str,
    result: str,
    scores: dict[str, int],
) -> dict:
    return {
        "type": MsgType.ROUND_RESULT,
        "round_number": round_number,
        "your_move": your_move,
        "opponent_move": opponent_move,
        "result": result,
        "scores": scores,
    }


def game_result_msg(
    result: str,
    final_scores: dict[str, int],
    rounds_summary: list[dict],
) -> dict:
    return {
        "type": MsgType.GAME_RESULT,
        "result": result,
        "final_scores": final_scores,
        "rounds": rounds_summary,
    }


def room_list_msg(rooms: list[dict]) -> dict:
    return {"type": MsgType.ROOM_LIST, "rooms": rooms}


def scoreboard_msg(entries: list[dict]) -> dict:
    return {"type": MsgType.SCOREBOARD, "entries": entries}


def opponent_disconnected_msg() -> dict:
    return {
        "type": MsgType.OPPONENT_DISCONNECTED,
        "message": "Your opponent has disconnected.",
    }
