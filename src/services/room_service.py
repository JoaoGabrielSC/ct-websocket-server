from typing import List, Optional

from sqlalchemy.orm import Session

from src.database import models, schema


class RoomService:
    """Service class for managing rooms."""

    def create_room(self, db: Session, room_data: schema.RoomCreate) -> models.Room:
        """Create a new room."""
        room = models.Room(**room_data.model_dump())
        db.add(room)
        db.commit()
        db.refresh(room)
        return room

    def get_room_by_id(self, db: Session, room_id: int) -> Optional[models.Room]:
        """Get room by ID."""
        return db.query(models.Room).filter(models.Room.room_id == room_id).first()

    def get_room_by_name(self, db: Session, room_name: str) -> Optional[models.Room]:
        """Get room by name."""
        return db.query(models.Room).filter(models.Room.room_name == room_name).first()

    def get_all_rooms(self, db: Session) -> List[models.Room]:
        """Get all rooms."""
        return db.query(models.Room).all()

    def delete_room(self, db: Session, room_id: int) -> bool:
        """Delete a room by ID."""
        room = self.get_room_by_id(db, room_id)
        if room:
            db.delete(room)
            db.commit()
            return True
        return False

    def room_exists(self, db: Session, room_id: int) -> bool:
        """Check if a room exists."""
        return self.get_room_by_id(db, room_id) is not None
