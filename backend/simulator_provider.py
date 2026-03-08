"""
Simulator Data Provider.
Provides simulated vehicle data for the traffic system.

This module serves as the data abstraction layer (traffic_data_provider).
It can be replaced with yolo_provider.py for real-world YOLO camera detection.

Interface contract:
    - get_vehicle_counts() -> dict with keys A, B, C, D
    - update_vehicle_counts(vehicles: dict) -> None
"""

import random
from typing import Optional


class SimulatorProvider:
    """
    Simulated traffic data provider.
    Users control vehicle counts via the simulator UI.

    Future replacement: YoloProvider that reads from camera feeds.
    """

    def __init__(self):
        self._vehicles: dict = {"A": 5, "B": 3, "C": 7, "D": 2}

    def get_vehicle_counts(self) -> dict:
        """
        Get current vehicle counts for all directions.

        Returns:
            dict with keys A, B, C, D and integer counts.
        """
        return self._vehicles.copy()

    def update_vehicle_counts(self, vehicles: dict) -> None:
        """
        Update vehicle counts (called from simulator UI).

        Args:
            vehicles: dict with keys A, B, C, D.
        """
        for direction in ["A", "B", "C", "D"]:
            if direction in vehicles:
                self._vehicles[direction] = max(0, min(50, int(vehicles[direction])))

    def add_random_variation(self, magnitude: int = 2) -> dict:
        """
        Add small random variations to simulate real traffic fluctuations.

        Args:
            magnitude: Max random change per direction.

        Returns:
            Updated vehicle counts.
        """
        for direction in ["A", "B", "C", "D"]:
            change = random.randint(-magnitude, magnitude)
            self._vehicles[direction] = max(0, min(50, self._vehicles[direction] + change))
        return self._vehicles.copy()


# ============================================================
# Future: Replace this class with YoloProvider
# ============================================================
#
# class YoloProvider:
#     """
#     YOLO-based traffic data provider.
#     Detects vehicles from camera feeds using YOLO model.
#     """
#
#     def __init__(self, camera_sources: list):
#         self.cameras = camera_sources
#         self.model = load_yolo_model()
#
#     def get_vehicle_counts(self) -> dict:
#         counts = {}
#         for direction, camera in self.cameras.items():
#             frame = camera.read()
#             detections = self.model.detect(frame)
#             counts[direction] = len(detections)
#         return counts
#
#     def update_vehicle_counts(self, vehicles: dict) -> None:
#         pass  # Not applicable for camera-based detection
# ============================================================
