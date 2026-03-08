"""
Traffic State Management.
Stores and manages the current traffic intersection state.
"""

import time
from datetime import datetime
from typing import Optional


class TrafficState:
    """Manages the real-time state of the traffic intersection."""

    def __init__(self):
        self.current_phase: str = "A_C"  # "A_C" or "B_D"
        self.green_time: int = 10  # total green time for current phase
        self.green_time_remaining: int = 10
        self.vehicles: dict = {"A": 0, "B": 0, "C": 0, "D": 0}
        self.timestamp: str = datetime.now().isoformat()
        self.phase_start_time: float = time.time()
        
        self.yellow_duration: int = 3  # yellow light duration (before red)
        self.is_yellow: bool = False
        
        self.all_red_duration: int = 2  # all red duration
        self.is_all_red: bool = False
        
        self.red_yellow_duration: int = 2 # yellow light duration (before green)
        self.is_red_yellow: bool = False
        
        self.cycle_phases: list = []  # planned phase sequence
        self.current_phase_index: int = 0

    def update_vehicles(self, vehicles: dict):
        """Update vehicle counts from simulator or detector."""
        self.vehicles = {
            "A": vehicles.get("A", 0),
            "B": vehicles.get("B", 0),
            "C": vehicles.get("C", 0),
            "D": vehicles.get("D", 0),
        }
        self.timestamp = datetime.now().isoformat()

    def set_phase(self, phase: str, green_time: int):
        """Set the current active phase."""
        self.current_phase = phase
        self.green_time = green_time
        self.green_time_remaining = green_time
        self.phase_start_time = time.time()
        self.is_yellow = False
        self.is_all_red = False
        # Every new phase starts with Red-Yellow first:
        self.is_red_yellow = True
        self.timestamp = datetime.now().isoformat()

    def set_cycle(self, phases: list):
        """Set the full cycle of phases from the AI engine (resets to phase 0)."""
        self.cycle_phases = phases
        self.current_phase_index = 0
        self.is_yellow = False
        self.is_all_red = False
        self.is_red_yellow = False
        if phases:
            first = phases[0]
            self.set_phase(first["phase"], first["green_time"])

    def update_phase_times(self, phases: list):
        """
        Update green times in the current cycle WITHOUT resetting the phase order
        or current index. Safe to call mid-cycle.
        """
        for new_p in phases:
            for existing_p in self.cycle_phases:
                if existing_p["phase"] == new_p["phase"]:
                    existing_p["green_time"] = new_p["green_time"]
                    existing_p["vehicle_count"] = new_p["vehicle_count"]

    def advance_phase(self) -> Optional[dict]:
        """Move to the next phase in the cycle. Returns the new phase or None."""
        if not self.cycle_phases:
            return None
        self.current_phase_index = (self.current_phase_index + 1) % len(self.cycle_phases)
        next_phase = self.cycle_phases[self.current_phase_index]
        self.set_phase(next_phase["phase"], next_phase["green_time"])
        return next_phase

    def tick(self) -> dict:
        """
        Update the state based on elapsed time. 
        Returns current state dict with light colors.
        """
        elapsed = time.time() - self.phase_start_time

        if self.is_red_yellow:
            ry_elapsed = time.time() - self.phase_start_time
            if ry_elapsed >= self.red_yellow_duration:
                # Transition to Green
                self.is_red_yellow = False
                self.phase_start_time = time.time()
                
        elif not self.is_yellow and not self.is_all_red:
            remaining = max(0, self.green_time - int(elapsed))
            self.green_time_remaining = remaining

            if remaining <= 0:
                # Switch to yellow (before red)
                self.is_yellow = True
                self.phase_start_time = time.time()
                self.green_time_remaining = 0
                
        elif self.is_yellow and not self.is_all_red:
            yellow_elapsed = time.time() - self.phase_start_time
            if yellow_elapsed >= self.yellow_duration:
                # Yellow phase done, switch to All Red
                self.is_yellow = False
                self.is_all_red = True
                self.phase_start_time = time.time()
                
        elif self.is_all_red:
            red_elapsed = time.time() - self.phase_start_time
            if red_elapsed >= self.all_red_duration:
                # All Red phase done, advance to next phase (starts Red-Yellow automatically)
                self.advance_phase()

        return self.get_state()

    def get_light_colors(self) -> dict:
        """Get the current light color for each direction."""
        if self.is_all_red:
            return {"A": "red", "B": "red", "C": "red", "D": "red"}

        if self.current_phase == "A_C":
            if self.is_red_yellow:
                return {"A": "yellow", "B": "red", "C": "yellow", "D": "red"}
            elif self.is_yellow:  # Yellow going to red
                return {"A": "yellow", "B": "red", "C": "yellow", "D": "red"}
            else:
                return {"A": "green", "B": "red", "C": "green", "D": "red"}
        else:  # B_D
            if self.is_red_yellow:
                return {"A": "red", "B": "yellow", "C": "red", "D": "yellow"}
            elif self.is_yellow: # Yellow going to red
                return {"A": "red", "B": "yellow", "C": "red", "D": "yellow"}
            else:
                return {"A": "red", "B": "green", "C": "red", "D": "green"}

    def get_state(self) -> dict:
        """Get the full current state as a dictionary."""
        return {
            "phase": self.current_phase,
            "green_time": self.green_time,
            "green_time_remaining": self.green_time_remaining,
            "vehicles": self.vehicles.copy(),
            "lights": self.get_light_colors(),
            "is_yellow": self.is_yellow,
            "is_red_yellow": self.is_red_yellow,
            "is_all_red": self.is_all_red,
            "timestamp": self.timestamp,
        }
