import json
from typing import Dict, List, Optional

from fastapi import WebSocket


class WebSocketManager:
    """Manages WebSocket connections and room-based messaging."""

    def __init__(self):
        self.rooms: Dict[str, List[WebSocket]] = {}

    async def connect(self, websocket: WebSocket):
        """Accept a WebSocket connection."""
        await websocket.accept()

    def disconnect(self, websocket: WebSocket, room_id: Optional[str] = None):
        """Remove a WebSocket connection from a room or all rooms."""
        if room_id and room_id in self.rooms:
            if websocket in self.rooms[room_id]:
                self.rooms[room_id].remove(websocket)
                if not self.rooms[room_id]:
                    del self.rooms[room_id]
        else:
            # Remove from all rooms
            for room_list in self.rooms.values():
                if websocket in room_list:
                    room_list.remove(websocket)
            # Clean up empty rooms
            self.rooms = {k: v for k, v in self.rooms.items() if v}

    def add_to_room(self, websocket: WebSocket, room_id: str):
        """Add a WebSocket connection to a room."""
        if room_id not in self.rooms:
            self.rooms[room_id] = []
        if websocket not in self.rooms[room_id]:
            self.rooms[room_id].append(websocket)

    def room_exists(self, room_id: str) -> bool:
        """Check if a room exists and has active connections."""
        return room_id in self.rooms and len(self.rooms[room_id]) > 0

    async def send_to_room(
        self, room_id: str, message: dict, exclude: Optional[WebSocket] = None
    ):
        """Send a message to all connections in a room, optionally excluding one."""
        if room_id in self.rooms:
            for connection in self.rooms[room_id]:
                if connection != exclude:
                    try:
                        await connection.send_text(json.dumps(message))
                    except Exception as e:
                        print(f"Error sending message to connection: {e}")
                        # Remove broken connection
                        self.rooms[room_id].remove(connection)

    async def send_personal_message(self, websocket: WebSocket, message: dict):
        """Send a message to a specific WebSocket connection."""
        try:
            await websocket.send_text(json.dumps(message))
        except Exception as e:
            print(f"Error sending personal message: {e}")

    async def send_bytes_to_websocket(self, websocket: WebSocket, data: bytes):
        """Send binary data to a specific WebSocket connection."""
        try:
            await websocket.send_bytes(data)
        except Exception as e:
            print(f"Error sending bytes: {e}")

    def get_room_count(self, room_id: str) -> int:
        """Get the number of connections in a room."""
        return len(self.rooms.get(room_id, []))

    def get_all_rooms(self) -> Dict[str, int]:
        """Get all rooms with their connection counts."""
        return {
            room_id: len(connections) for room_id, connections in self.rooms.items()
        }
