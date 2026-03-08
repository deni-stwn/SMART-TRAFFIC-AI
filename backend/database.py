"""
Database module for Smart Traffic AI Simulator.
Handles SQLite database operations for traffic history.
"""

import sqlite3
import os
import json
from datetime import datetime
from config import DB_MODE, MYSQL_CONFIG, BASE_DIR

DB_PATH = os.path.join(BASE_DIR, "database", "traffic.db")


def get_connection():
    """Get a database connection depending on DB_MODE."""
    if DB_MODE == "MYSQL":
        import mysql.connector
        conn = mysql.connector.connect(
            host=MYSQL_CONFIG["host"],
            user=MYSQL_CONFIG["user"],
            password=MYSQL_CONFIG["password"],
            database=MYSQL_CONFIG["database"],
            port=MYSQL_CONFIG["port"]
        )
        # We need dictionary cursor for mysql to keep row compatibility
        return conn, conn.cursor(dictionary=True)
    else:
        # Defaults to SQLite
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        return conn, conn.cursor()


def init_db():
    """Initialize the database schema."""
    conn, cursor = get_connection()
    
    # SQLite requires nested directory
    if DB_MODE == "SQLITE":
        os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
        
    query = """
        CREATE TABLE IF NOT EXISTS traffic_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            phase TEXT NOT NULL,
            green_time INTEGER NOT NULL,
            vehicles_a INTEGER NOT NULL,
            vehicles_b INTEGER NOT NULL,
            vehicles_c INTEGER NOT NULL,
            vehicles_d INTEGER NOT NULL,
            timestamp TEXT NOT NULL,
            snapshot_path TEXT
        )
    """
    
    # MySQL uses AUTO_INCREMENT not AUTOINCREMENT
    if DB_MODE == "MYSQL":
        query = query.replace("AUTOINCREMENT", "AUTO_INCREMENT")
        # Ensure we have a string representation for TEXT fields if needed, 
        # though TEXT works fine in MySQL as well.
        
    cursor.execute(query)
    conn.commit()
    conn.close()


def save_traffic_record(phase: str, green_time: int, vehicles: dict, snapshot_path: str = None):
    """Save a traffic state record to the database."""
    conn, cursor = get_connection()
    
    param_placeholder = "%s, %s, %s, %s, %s, %s, %s, %s" if DB_MODE == "MYSQL" else "?, ?, ?, ?, ?, ?, ?, ?"
    
    cursor.execute(f"""
        INSERT INTO traffic_history (phase, green_time, vehicles_a, vehicles_b, vehicles_c, vehicles_d, timestamp, snapshot_path)
        VALUES ({param_placeholder})
    """, (
        phase,
        green_time,
        vehicles.get("A", 0),
        vehicles.get("B", 0),
        vehicles.get("C", 0),
        vehicles.get("D", 0),
        datetime.now().isoformat(),
        snapshot_path
    ))
    conn.commit()
    conn.close()


def get_history(limit: int = 50):
    """Retrieve the last N traffic records."""
    conn, cursor = get_connection()
    
    if DB_MODE == "MYSQL":
        # In MySQL Dictionary Cursor we don't need to manually dict(row) from sqlite3.Row
        cursor.execute("SELECT * FROM traffic_history ORDER BY id DESC LIMIT %s", (limit,))
        rows = cursor.fetchall()
        conn.close()
        return rows
    else:
        cursor.execute("SELECT * FROM traffic_history ORDER BY id DESC LIMIT ?", (limit,))
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]
