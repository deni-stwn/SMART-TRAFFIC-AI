"""
Smart Traffic AI Simulator - Main Application Server.
FastAPI application with WebSocket support for real-time traffic simulation.
"""

import asyncio
import os
import sys
from contextlib import asynccontextmanager

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Request
from fastapi.responses import HTMLResponse, FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import Dict

# Backend modules
from backend.database import init_db, save_traffic_record, get_history
from backend.traffic_engine import decide_phase, calculate_green_time
from backend.traffic_state import TrafficState
from backend.simulator_provider import SimulatorProvider
from backend.websocket_manager import WebSocketManager
from backend.camera_provider import get_camera_frame, detect_vehicles, save_snapshot
from config import SNAPSHOT_DIR

# ── Global Instances ───────────────────────────────────────────────────────
traffic_state = TrafficState()
data_provider = SimulatorProvider()
ws_manager = WebSocketManager()

# ── Lifespan ───────────────────────────────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize database and start the traffic loop on startup."""
    init_db()
    vehicles = data_provider.get_vehicle_counts()
    traffic_state.update_vehicles(vehicles)
    decision = decide_phase(vehicles)
    traffic_state.set_cycle(decision["phases"])
    task = asyncio.create_task(traffic_loop())
    yield
    task.cancel()

# ── App Setup ──────────────────────────────────────────────────────────────
app = FastAPI(title="Smart Traffic AI Simulator", version="1.0.0", lifespan=lifespan)

# Serve frontend static files
FRONTEND_DIR = os.path.join(os.path.dirname(__file__), "frontend")
app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")

# Serve snapshots statically
app.mount("/snapshots", StaticFiles(directory=SNAPSHOT_DIR), name="snapshots")

# ── Pydantic Models ───────────────────────────────────────────────────────
class VehicleInput(BaseModel):
    A: int = 0
    B: int = 0
    C: int = 0
    D: int = 0


async def traffic_loop():
    """Background loop that ticks the traffic state and broadcasts updates."""
    record_interval = 0
    while True:
        # Detect state change to capture snapshot (right when entering Yellow)
        was_yellow = traffic_state.is_yellow
        
        state = traffic_state.tick()
        
        # If we just switched to Yellow, take a snapshot
        if state["is_yellow"] and not was_yellow:
            vehicles = data_provider.get_vehicle_counts()
            
            # Simulated Camera capture
            frame = get_camera_frame(vehicles)
            detected = detect_vehicles(frame) # For future YOLO, right now relies on vehicles
            
            snapshot_path = save_snapshot(frame, state["timestamp"])
            
            # Save the record specifically for this snapshot capture
            save_traffic_record(
                phase=state["phase"],
                green_time=state["green_time"],
                vehicles=vehicles,
                snapshot_path=snapshot_path
            )

        await ws_manager.broadcast(state)

        # Standard periodic db saving (Optional: you might want to remove this if snapshot history is enough)
        record_interval += 1
        if record_interval >= 10 and not state["is_yellow"]: # don't double save on yellow
            save_traffic_record(
                phase=state["phase"],
                green_time=state["green_time"],
                vehicles=state["vehicles"],
            )
            record_interval = 0

        # Recalculate AI timings at the start of each new green phase,
        # but only UPDATE times — never reset the cycle index mid-run.
        # set_cycle() (which resets to index 0) is only called from /simulate
        # when the user explicitly changes vehicle counts.
        if traffic_state.green_time_remaining == traffic_state.green_time and not traffic_state.is_yellow and not traffic_state.is_all_red and not traffic_state.is_red_yellow:
            vehicles = data_provider.get_vehicle_counts()
            traffic_state.update_vehicles(vehicles)
            decision = decide_phase(vehicles)
            traffic_state.update_phase_times(decision["phases"])

        await asyncio.sleep(1)


# ── Page Routes ────────────────────────────────────────────────────────────
@app.get("/", response_class=HTMLResponse)
async def root():
    """Redirect to dashboard."""
    return """<html><head><meta http-equiv="refresh" content="0;url=/dashboard"></head></html>"""


@app.get("/dashboard", response_class=HTMLResponse)
async def dashboard_page():
    return FileResponse(os.path.join(FRONTEND_DIR, "dashboard.html"))


@app.get("/simulator", response_class=HTMLResponse)
async def simulator_page():
    return FileResponse(os.path.join(FRONTEND_DIR, "simulator.html"))


@app.get("/intersection", response_class=HTMLResponse)
async def intersection_page():
    return FileResponse(os.path.join(FRONTEND_DIR, "intersection.html"))


@app.get("/camera", response_class=HTMLResponse)
async def camera_page():
    """Returns the CCTV Camera Dashboard page."""
    return FileResponse(os.path.join(FRONTEND_DIR, "camera.html"))


# ── API Endpoints ──────────────────────────────────────────────────────────
@app.get("/traffic-status")
async def get_traffic_status():
    """Returns current traffic state."""
    return traffic_state.get_state()


@app.post("/simulate")
async def simulate(data: VehicleInput):
    """Update vehicle numbers from simulator."""
    vehicles = {"A": data.A, "B": data.B, "C": data.C, "D": data.D}
    data_provider.update_vehicle_counts(vehicles)
    traffic_state.update_vehicles(vehicles)

    # Recalculate AI decision
    decision = decide_phase(vehicles)
    traffic_state.set_cycle(decision["phases"])

    # Save record
    state = traffic_state.get_state()
    save_traffic_record(
        phase=state["phase"],
        green_time=state["green_time"],
        vehicles=state["vehicles"],
    )

    return {
        "status": "ok",
        "decision": decision,
        "state": state,
    }


@app.get("/history")
async def history(limit: int = 50):
    """Returns last N traffic data records."""
    records = get_history(limit)
    return {"history": records}


@app.get("/snapshot-history")
async def snapshot_history(limit: int = 20):
    """Returns the last N records that have a snapshot."""
    records = get_history(limit=100) # Fetch more, filter for snapshots
    snaps = [r for r in records if r.get("snapshot_path")]
    return {"history": snaps[:limit]}


from fastapi.responses import StreamingResponse
import io

@app.get("/camera-frame")
async def camera_frame():
    """Returns the latest generated live frame as a JPEG image."""
    vehicles = data_provider.get_vehicle_counts()
    frame = get_camera_frame(vehicles)
    
    # In memory byte stream
    img_byte_arr = io.BytesIO()
    frame.save(img_byte_arr, format='PNG')
    img_byte_arr.seek(0)
    
    return StreamingResponse(img_byte_arr, media_type="image/png")

# ── WebSocket ──────────────────────────────────────────────────────────────
@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for real-time traffic updates."""
    await ws_manager.connect(websocket)
    try:
        # Send initial state
        await ws_manager.send_personal(websocket, traffic_state.get_state())
        while True:
            # Keep connection alive, optionally receive messages
            data = await websocket.receive_text()
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket)
    except Exception:
        ws_manager.disconnect(websocket)


# ── Run Server ─────────────────────────────────────────────────────────────
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="localhost",
        port=8000,
        reload=False,
        log_level="info",
    )
