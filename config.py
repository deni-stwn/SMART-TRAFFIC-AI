"""
Global System Configuration.
"""

# System Modes: "SIMULATION" or "CAMERA"
MODE = "SIMULATION"

# Database Mode: "SQLITE" (Default) or "MYSQL"
DB_MODE = "SQLITE"

# MySQL Settings (Only used if DB_MODE == "MYSQL")
MYSQL_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "",
    "database": "smart_traffic_db",
    "port": 3306
}

# Snapshot Storage (absolute or relative to current dir)
import os
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SNAPSHOT_DIR = os.path.join(BASE_DIR, "snapshots")

# Ensure the snapshot directory exists
os.makedirs(SNAPSHOT_DIR, exist_ok=True)
