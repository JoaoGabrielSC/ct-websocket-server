import json

from fastapi import WebSocket, WebSocketDisconnect
from sqlalchemy.orm import Session

from src.config.config import Action, Message
from src.services.controler_service import ControllerService
from src.services.websocket_service import WebSocketManager


class WebSocketHandler:
    """Handles WebSocket connections and message routing."""

    def __init__(
        self, controller_service: ControllerService, websocket_manager: WebSocketManager
    ):
        self.controller_service = controller_service
        self.websocket_manager = websocket_manager

    async def handle_websocket(self, websocket: WebSocket, db: Session):
        """Main WebSocket handler that processes all incoming messages."""
        await self.websocket_manager.connect(websocket)
        current_room = None

        try:
            while True:
                data = await websocket.receive_text()
                print("Dado recebido:", data)

                try:
                    message = json.loads(data)
                    action = message.get(Message.ACTION)
                    room_id = message.get(Message.ROOM)

                    # Route message based on action
                    if action == Action.SEND_DATA:
                        await self.controller_service.handle_send_data(
                            db, websocket, message
                        )

                    elif action == Action.CREATE:
                        await self.controller_service.handle_create_room(
                            db, websocket, room_id
                        )
                        current_room = room_id

                    elif action == Action.ENTER:
                        await self.controller_service.handle_enter_room(
                            db, websocket, room_id
                        )
                        if self.websocket_manager.room_exists(room_id):
                            current_room = room_id

                    elif action == Action.MESSAGE:
                        await self.controller_service.handle_message(
                            websocket, message, current_room
                        )

                    elif action == Action.GET_DATASET:
                        await self.controller_service.handle_get_dataset(
                            db, websocket, message
                        )

                    else:
                        print(f"Ação desconhecida: {action}")
                        await self.websocket_manager.send_personal_message(
                            websocket,
                            {
                                "status": "ERROR",
                                "message": f"Ação desconhecida: {action}",
                            },
                        )

                except json.JSONDecodeError as e:
                    print(f"Erro ao decodificar JSON: {e}")
                    await self.websocket_manager.send_personal_message(
                        websocket,
                        {"status": "ERROR", "message": "Formato JSON inválido"},
                    )

        except WebSocketDisconnect:
            print("Cliente desconectado")
            self.websocket_manager.disconnect(websocket, current_room)
        except Exception as e:
            print(f"Erro inesperado na conexão WebSocket: {e}")
            self.websocket_manager.disconnect(websocket, current_room)
