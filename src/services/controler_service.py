import json

from fastapi import WebSocket
from sqlalchemy.orm import Session

from src.config.config import Action, Message, Status
from src.database import models, schema
from src.services.dicom_service import DicomService
from src.services.room_service import RoomService
from src.services.websocket_service import WebSocketManager


class ControllerService:
    """Main controller service that orchestrates all business logic."""

    def __init__(self, websocket_manager: WebSocketManager):
        self.dicom_service = DicomService()
        self.room_service = RoomService()
        self.websocket_manager = websocket_manager

    def get_object_variables(self, db: Session, obj_id: int):
        return (
            db.query(models.ObjectVariables)
            .filter(models.ObjectVariables.id == obj_id)
            .first()
        )

    def create_object_variables(self, db: Session, obj: schema.ObjectVariablesCreate):
        db_obj = models.ObjectVariables(**obj.model_dump())
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    def update_object_variables(
        self, db: Session, obj_id: int, obj: schema.ObjectVariablesUpdate
    ):
        db_obj = self.get_object_variables(db, obj_id)
        if db_obj:
            for key, value in obj.model_dump().items():
                setattr(db_obj, key, value)
            db.commit()
            db.refresh(db_obj)
        return db_obj

    async def handle_send_data(self, db: Session, websocket: WebSocket, message: dict):
        """Handle SEND_DATA action - save DICOM data."""
        try:
            print("Salvando dado recebido do Aplicativo")
            data = message.get(Message.DATA)
            if data:
                ct_scan = self.dicom_service.save_dicom_data(db, data)
                print(f"DICOM salvo para paciente: {ct_scan.patient_id}")
        except Exception as e:
            print(f"Erro ao salvar DICOM: {e}")
            await self.websocket_manager.send_personal_message(
                websocket, {"status": Status.ERROR, "message": str(e)}
            )

    async def handle_create_room(self, db: Session, websocket: WebSocket, room_id: str):
        """Handle CREATE action - create or join a room."""
        try:
            print("Criando Sala")
            print("Room recebida:", room_id)

            self.websocket_manager.add_to_room(websocket, room_id)

            print(f"Salas em andamento: {self.websocket_manager.get_all_rooms()}")
            await self.websocket_manager.send_personal_message(
                websocket, {"status": Status.CREATE_OK}
            )
        except Exception as e:
            print(f"Erro ao criar sala: {e}")
            await self.websocket_manager.send_personal_message(
                websocket, {"status": Status.ERROR, "message": str(e)}
            )

    async def handle_enter_room(self, db: Session, websocket: WebSocket, room_id: str):
        """Handle ENTER action - join an existing room."""
        try:
            print("Action:", Action.ENTER)
            print("Room ID:", room_id)
            print("Rooms:", self.websocket_manager.get_all_rooms())

            if self.websocket_manager.room_exists(room_id):
                print("Entrando na sala:", room_id)
                self.websocket_manager.add_to_room(websocket, room_id)
                await self.websocket_manager.send_personal_message(
                    websocket, {"status": Status.ENTER_OK}
                )
            else:
                print(f"Sala {room_id} não existe")
                await self.websocket_manager.send_personal_message(
                    websocket, {"status": Status.ENTER_ERROR}
                )
        except Exception as e:
            print(f"Erro ao entrar na sala: {e}")
            await self.websocket_manager.send_personal_message(
                websocket, {"status": Status.ERROR, "message": str(e)}
            )

    async def handle_message(
        self, websocket: WebSocket, message: dict, current_room: str
    ):
        """Handle MESSAGE action - broadcast message to room."""
        try:
            if current_room and self.websocket_manager.room_exists(current_room):
                await self.websocket_manager.send_to_room(
                    current_room,
                    {"status": Status.MESSAGE, "data": message.get(Message.DATA)},
                    exclude=websocket,
                )
        except Exception as e:
            print(f"Erro ao enviar mensagem: {e}")
            await self.websocket_manager.send_personal_message(
                websocket, {"status": Status.ERROR, "message": str(e)}
            )

    async def handle_get_dataset(
        self, db: Session, websocket: WebSocket, message: dict
    ):
        """Handle GET_DATASET action - send DICOM dataset to client."""
        try:
            print("🔍 Requisição para carregar dataset:", message)
            patient_id = message.get(Message.PATIENT_ID)
            if patient_id:
                await self.send_patient_dataset(db, websocket, patient_id)
        except Exception as e:
            print(f"Erro ao enviar dataset: {e}")
            await self.websocket_manager.send_personal_message(
                websocket, {"status": Status.ERROR, "message": str(e)}
            )

    async def send_patient_dataset(
        self, db: Session, websocket: WebSocket, patient_id: str
    ):
        """Send all DICOM files for a patient via WebSocket."""
        try:
            print(f"📂 Buscando arquivos DICOM para o paciente: {patient_id}")

            scans = self.dicom_service.get_patient_scans(db, patient_id)
            file_count = len(scans)

            await self.websocket_manager.send_personal_message(
                websocket, {"status": Status.FILE_COUNT, "count": file_count}
            )

            if file_count == 0:
                print("⚠️ Nenhum arquivo DICOM encontrado para o paciente.")
                await self.websocket_manager.send_personal_message(
                    websocket,
                    {"status": Status.NO_DATA, "message": "Nenhum DICOM encontrado."},
                )
                return

            print(f"📦 {file_count} arquivos encontrados. Enviando...")

            for idx, scan in enumerate(scans):
                try:
                    print(f"📤 Enviando arquivo {idx + 1} de {file_count}")
                    await self.websocket_manager.send_bytes_to_websocket(
                        websocket,
                        (
                            scan.dicom_blob
                            if isinstance(scan.dicom_blob, bytes)
                            else scan.dicom_blob.value
                        ),
                    )
                except Exception as e:
                    print(f"❌ Erro ao enviar o arquivo {idx + 1}: {e}")
                    await self.websocket_manager.send_personal_message(
                        websocket,
                        {
                            "status": Status.ERROR,
                            "file_index": idx + 1,
                            "message": str(e),
                        },
                    )

            await self.websocket_manager.send_personal_message(
                websocket,
                {
                    "status": Status.LOAD,
                    "message": "Mensagem para carregar o dataset na pasta ./temp",
                },
            )
            print(
                "Enviada a mensagem com comando para carregar o dataset enviado para a pasta ./temp"
            )
            print("✅ Todos os arquivos foram enviados com sucesso!")

        except Exception as e:
            print(f"Erro geral ao enviar dataset: {e}")
            await self.websocket_manager.send_personal_message(
                websocket, {"status": Status.ERROR, "message": str(e)}
            )
