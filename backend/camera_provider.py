"""
Camera Provider Module.
Handles camera frame capture and vehicle detection logic.
Prepares architecture for future YOLO integration.
"""

import os
from datetime import datetime
from PIL import Image, ImageDraw

from config import MODE, SNAPSHOT_DIR


def get_camera_frame(vehicles: dict) -> Image.Image:
    """
    Returns a camera frame image.
    In CAMERA mode, connects to 4 CCTV/YOLO cameras and stitches them.
    In SIMULATION mode, draws a mock 2x2 grid frame using Pillow.
    """
    if MODE == "CAMERA":
        # FUTURE IMPLEMENTATION (4 Cameras):
        # import cv2
        # import numpy as np
        # 
        # cap_A = cv2.VideoCapture("rtsp://ip-kamera-utara")
        # cap_B = cv2.VideoCapture("rtsp://ip-kamera-barat")
        # cap_C = cv2.VideoCapture("rtsp://ip-kamera-selatan")
        # cap_D = cv2.VideoCapture("rtsp://ip-kamera-timur")
        #
        # _, fr_A = cap_A.read()
        # _, fr_B = cap_B.read()
        # _, fr_C = cap_C.read()
        # _, fr_D = cap_D.read()
        # cap_A.release(); cap_B.release(); cap_C.release(); cap_D.release()
        #
        # top = np.hstack((fr_A, fr_C))
        # bot = np.hstack((fr_B, fr_D))
        # combined = np.vstack((top, bot))
        # combined_rgb = cv2.cvtColor(combined, cv2.COLOR_BGR2RGB)
        # return Image.fromarray(combined_rgb)
        pass

    # SIMULATION MODE fallback
    return _generate_simulated_frame(vehicles)


def detect_vehicles(frame) -> dict:
    """
    Detects vehicles from the given frame.
    In CAMERA mode, runs YOLO detection.
    In SIMULATION mode, relies on the mock simulator.
    """
    if MODE == "CAMERA":
        # FUTURE: Run YOLO inference
        # e.g., results = model(frame)
        pass

    # SIMULATION MODE (handled externally by simulator inputs)
    # returning empty because simulator already knows the count
    return {}


def save_snapshot(frame: Image.Image, timestamp: str) -> str:
    """Saves the camera frame to disk and returns the relative path."""
    filename = f"snap_{timestamp.replace(':', '').replace('-', '').replace('T', '_').split('.')[0]}.png"
    filepath = os.path.join(SNAPSHOT_DIR, filename)

    if MODE == "CAMERA":
        # FUTURE: cv2.imwrite(filepath, frame)
        pass
    else:
        frame.save(filepath)

    return f"/snapshots/{filename}"


def _generate_simulated_frame(vehicles: dict) -> Image.Image:
    """Draws a mock 2x2 grid simulating 4 independent cameras."""
    W, H = 800, 600
    image = Image.new("RGB", (W, H), (0, 0, 0))  # dark bg

    def draw_cam(label, count, orient, color):
        w_c, h_c = W // 2, H // 2
        cam = Image.new("RGB", (w_c, h_c), (26, 35, 50))
        d = ImageDraw.Draw(cam)
        
        # Draw road
        road_w = 60
        if orient == 'v':
            d.rectangle([w_c // 2 - road_w // 2, 0, w_c // 2 + road_w // 2, h_c], fill=(45, 55, 72))
            for i in range(min(count, 15)):
                y = 30 + i * 15
                d.rectangle([w_c // 2 - 6, y - 6, w_c // 2 + 6, y + 6], fill=color)
        else:
            d.rectangle([0, h_c // 2 - road_w // 2, w_c, h_c // 2 + road_w // 2], fill=(45, 55, 72))
            for i in range(min(count, 15)):
                x = 30 + i * 15
                d.rectangle([x - 6, h_c // 2 - 6, x + 6, h_c // 2 + 6], fill=color)
                
        # Camera Label Text
        d.rectangle([0, 0, 100, 25], fill=(0,0,0))
        d.text((10, 5), f"CAM {label}", fill=(255,255,255))
        return cam

    # Top row: A and C
    camA = draw_cam('North', vehicles.get("A", 0), 'v', (34, 211, 238))
    camC = draw_cam('South', vehicles.get("C", 0), 'v', (251, 191, 36))
    
    # Bottom row: B and D
    camB = draw_cam('West', vehicles.get("B", 0), 'h', (167, 139, 250))
    camD = draw_cam('East', vehicles.get("D", 0), 'h', (251, 113, 133))

    # Paste into 2x2 grid
    image.paste(camA, (0, 0))
    image.paste(camC, (W // 2, 0))
    image.paste(camB, (0, H // 2))
    image.paste(camD, (W // 2, H // 2))

    # Draw grid separator lines
    draw = ImageDraw.Draw(image)
    draw.line([(W // 2, 0), (W // 2, H)], fill=(255,255,255), width=2)
    draw.line([(0, H // 2), (W, H // 2)], fill=(255,255,255), width=2)
    
    return image
