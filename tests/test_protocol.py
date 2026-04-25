from server.protocol import (
    MsgType,
    error_msg,
    game_result_msg,
    move_received_msg,
    opponent_disconnected_msg,
    opponent_joined_msg,
    opponent_moved_msg,
    room_created_msg,
    room_joined_msg,
    room_list_msg,
    round_result_msg,
    round_start_msg,
    scoreboard_msg,
)


def test_error_msg():
    msg = error_msg("bad input")
    assert msg["type"] == MsgType.ERROR
    assert msg["message"] == "bad input"


def test_room_created_msg():
    msg = room_created_msg("arena-1", "abc123")
    assert msg["type"] == MsgType.ROOM_CREATED
    assert msg["room_id"] == "arena-1"
    assert msg["player_id"] == "abc123"


def test_room_joined_msg():
    msg = room_joined_msg("arena-1", "def456", "Alice")
    assert msg["type"] == MsgType.ROOM_JOINED
    assert msg["opponent_name"] == "Alice"


def test_room_joined_msg_no_opponent():
    msg = room_joined_msg("arena-1", "def456", None)
    assert msg["opponent_name"] is None


def test_opponent_joined_msg():
    msg = opponent_joined_msg("Bob")
    assert msg["type"] == MsgType.OPPONENT_JOINED
    assert msg["opponent_name"] == "Bob"


def test_round_start_msg():
    msg = round_start_msg(1, {"Alice": 0, "Bob": 0})
    assert msg["type"] == MsgType.ROUND_START
    assert msg["round_number"] == 1
    assert "Alice" in msg["scores"]


def test_move_received_msg():
    msg = move_received_msg()
    assert msg["type"] == MsgType.MOVE_RECEIVED


def test_opponent_moved_msg():
    msg = opponent_moved_msg()
    assert msg["type"] == MsgType.OPPONENT_MOVED


def test_round_result_msg():
    msg = round_result_msg(1, "rock", "scissors", "win", {"Alice": 1, "Bob": 0})
    assert msg["type"] == MsgType.ROUND_RESULT
    assert msg["your_move"] == "rock"
    assert msg["opponent_move"] == "scissors"
    assert msg["result"] == "win"


def test_game_result_msg():
    msg = game_result_msg("win", {"Alice": 2, "Bob": 1}, [])
    assert msg["type"] == MsgType.GAME_RESULT
    assert msg["result"] == "win"
    assert msg["final_scores"]["Alice"] == 2


def test_room_list_msg():
    msg = room_list_msg([{"room_id": "test", "player_count": 1, "phase": "waiting"}])
    assert msg["type"] == MsgType.ROOM_LIST
    assert len(msg["rooms"]) == 1


def test_scoreboard_msg():
    msg = scoreboard_msg([{"name": "Alice", "wins": 5, "losses": 2}])
    assert msg["type"] == MsgType.SCOREBOARD
    assert msg["entries"][0]["wins"] == 5


def test_opponent_disconnected_msg():
    msg = opponent_disconnected_msg()
    assert msg["type"] == MsgType.OPPONENT_DISCONNECTED
