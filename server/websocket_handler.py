from fastapi import WebSocket, WebSocketDisconnect

from server.game_manager import game_manager
from server.protocol import MsgType, error_msg, room_list_msg, scoreboard_msg


async def handle_websocket(websocket: WebSocket) -> None:
    await websocket.accept()
    player_id: str | None = None

    try:
        while True:
            data = await websocket.receive_json()
            msg_type = data.get("type")

            if msg_type == MsgType.CREATE_ROOM:
                player_id = await game_manager.create_room(
                    room_id=data.get("room_id", ""),
                    player_name=data.get("name", ""),
                    ws=websocket,
                )

            elif msg_type == MsgType.JOIN_ROOM:
                player_id = await game_manager.join_room(
                    room_id=data.get("room_id", ""),
                    player_name=data.get("name", ""),
                    ws=websocket,
                )

            elif msg_type == MsgType.SUBMIT_MOVE:
                if player_id:
                    await game_manager.submit_move(player_id, data.get("move", ""))
                else:
                    await websocket.send_json(
                        error_msg("You must join a room first.")
                    )

            elif msg_type == MsgType.PLAY_AGAIN:
                if player_id:
                    await game_manager.play_again(player_id)
                else:
                    await websocket.send_json(
                        error_msg("You must join a room first.")
                    )

            elif msg_type == MsgType.LEAVE_ROOM:
                if player_id:
                    await game_manager.handle_disconnect(player_id)
                    player_id = None

            elif msg_type == MsgType.LIST_ROOMS:
                rooms = game_manager.list_rooms()
                await websocket.send_json(room_list_msg(rooms))

            elif msg_type == MsgType.GET_SCOREBOARD:
                board = game_manager.get_scoreboard()
                await websocket.send_json(scoreboard_msg(board))

            else:
                await websocket.send_json(
                    error_msg(f"Unknown message type: {msg_type}")
                )

    except WebSocketDisconnect:
        if player_id:
            await game_manager.handle_disconnect(player_id)
