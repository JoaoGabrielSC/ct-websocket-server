from fastapi import FastAPI, WebSocket, Depends
from sqlalchemy.orm import Session

from src.database.database import get_db, init_db
from src.services.websocket_service import WebSocketManager
from src.services.controler_service import ControllerService
from src.handlers.websocket_handler import WebSocketHandler

# Initialize FastAPI app
app = FastAPI(title="DICOM WebSocket Server", version="1.0.0")

# Initialize services
websocket_manager = WebSocketManager()
controller_service = ControllerService(websocket_manager)
websocket_handler = WebSocketHandler(controller_service, websocket_manager)

@app.on_event("startup")
async def startup_event():
    """Initialize database on startup."""
    init_db()
    print("� Database initialized and server started!")

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket, db: Session = Depends(get_db)):
    """Main WebSocket endpoint."""
    await websocket_handler.handle_websocket(websocket, db)

@app.get("/")
async def root():
    """Health check endpoint."""
    return {"message": "DICOM WebSocket Server is running"}

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "rooms": websocket_manager.get_all_rooms()}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
