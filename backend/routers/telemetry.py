# backend/routers/telemetry.py
import asyncio
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from backend.services.bitnet_iot import bitnet_service

router = APIRouter(prefix="/api/v1/telemetry", tags=["Telemetry"])

@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    last_idx = len(bitnet_service.get_recent_events())
    for event in bitnet_service.get_recent_events():
        await websocket.send_json(event)
    try:
        while True:
            current_log = bitnet_service.get_recent_events()
            if len(current_log) > last_idx:
                for event in current_log[last_idx:]:
                    await websocket.send_json(event)
                last_idx = len(current_log)
            elif len(current_log) < last_idx:
                last_idx = len(current_log)
            await asyncio.sleep(0.5)
    except WebSocketDisconnect:
        pass