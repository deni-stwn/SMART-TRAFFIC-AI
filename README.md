# 🚦 Smart Traffic AI Simulator

**Intelligent Traffic Light Control System powered by AI Decision Logic**

A smart city traffic control simulation system built for academic demonstration (UAS). The system uses AI-based decision making to optimize traffic light timing based on vehicle density at each intersection direction.

---

## 🏗 Architecture

```
┌──────────────────┐     ┌──────────────────┐     ┌──────────────┐     ┌───────────────┐
│  Traffic          │     │  Traffic AI       │     │  FastAPI      │     │  Dashboard     │
│  Simulator        │────▸│  Engine           │────▸│  Server       │────▸│  (WebSocket)   │
│  (Data Provider)  │     │  (Decision Logic) │     │  + WebSocket  │     │  + Canvas      │
└──────────────────┘     └──────────────────┘     └──────────────┘     └───────────────┘
```

**Future-ready:** The `SimulatorProvider` can be replaced with `YoloProvider` for real YOLO camera vehicle detection without changing the rest of the system.

---

## 📁 Project Structure

```
smart-traffic-ai/
├── backend/
│   ├── database.py            # SQLite database operations
│   ├── traffic_engine.py      # AI decision engine (green time calculation)
│   ├── traffic_state.py       # Real-time traffic state management
│   ├── simulator_provider.py  # Simulated vehicle data provider
│   └── websocket_manager.py   # WebSocket connection manager
├── frontend/
│   ├── dashboard.html         # Control center dashboard
│   ├── simulator.html         # Vehicle count simulator (sliders)
│   ├── intersection.html      # Visual intersection animation
│   ├── app.js                 # Shared WebSocket & utility functions
│   └── traffic_canvas.js      # Canvas-based intersection renderer
├── database/
│   └── traffic.db             # SQLite database (auto-created)
├── main.py                    # FastAPI application entry point
├── requirements.txt           # Python dependencies
└── README.md
```

---

## 🚀 Getting Started

### Prerequisites
- Python 3.10+

### Installation

```bash
cd smart-traffic-ai
pip install -r requirements.txt
```

### Run

```bash
python main.py
```

Open in browser: **http://localhost:8000**

---

## 📄 Pages

| Route           | Description                                      |
|-----------------|--------------------------------------------------|
| `/dashboard`    | Real-time control center with charts & lights    |
| `/simulator`    | Manual vehicle count control with sliders        |
| `/intersection` | Visual intersection animation with Canvas API    |

---

## 🔌 API Endpoints

| Method | Endpoint           | Description                          |
|--------|--------------------|--------------------------------------|
| GET    | `/traffic-status`  | Current traffic state                |
| POST   | `/simulate`        | Update vehicle counts                |
| GET    | `/history`         | Traffic history records              |
| WS     | `/ws`              | Real-time WebSocket stream           |

### POST /simulate — Example

```json
{
  "A": 12,
  "B": 4,
  "C": 20,
  "D": 3
}
```

---

## 🧠 AI Traffic Decision Engine

**Formula:** `green_time = vehicle_count × 2 seconds`

**Constraints:**
- Minimum: 10 seconds
- Maximum: 120 seconds

**Example:**
- Vehicles A = 12, Vehicles C = 10 → Phase count = 22
- Green time = 22 × 2 = **44 seconds**

The phase with more total vehicles gets priority (goes first).

---

## 🔄 Traffic Phases

The intersection has 4 directions (A = North, B = West, C = South, D = East):

```
        A (North)
          |
B (West) —+— D (East)
          |
        C (South)
```

- **Phase 1:** A + C green (North-South)
- **Phase 2:** B + D green (East-West)
- Continuous loop with yellow transition between phases

---

## 🛠 Tech Stack

| Component | Technology                          |
|-----------|-------------------------------------|
| Backend   | Python, FastAPI, WebSocket, SQLite  |
| Frontend  | HTML, TailwindCSS, Vanilla JS       |
| Charts    | Chart.js                            |
| Animation | Canvas API                          |

---

## 🔮 Future: YOLO Integration

Replace `simulator_provider.py` with `yolo_provider.py`:

```python
class YoloProvider:
    def get_vehicle_counts(self) -> dict:
        # Detect vehicles from camera feeds using YOLO
        ...

    def update_vehicle_counts(self, vehicles: dict) -> None:
        pass  # Not applicable for camera detection
```

No changes needed in the rest of the system.

---

*Built as a Smart City academic project (UAS)*
