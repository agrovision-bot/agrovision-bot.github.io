# -*- coding: utf-8 -*-
"""
AgroVision Bot - Intel RealSense D455 kamera modulu
----------------------------------------------------
Raspberry Pi 5-də RealSense D455 dərinlik kamerasından
rəng (color) və dərinlik (depth) kadrlarının alınması.

Quraşdırma:
    pip install pyrealsense2 numpy opencv-python

İstifadə:
    from camera import RealSenseCamera
    cam = RealSenseCamera()
    color, depth = cam.get_frames()
    cam.stop()
"""

import numpy as np
import pyrealsense2 as rs


class RealSenseCamera:
    def __init__(self, width=640, height=480, fps=30):
        self.pipeline = rs.pipeline()
        config = rs.config()

        # Rəng və dərinlik axınlarını aktivləşdir
        config.enable_stream(rs.stream.color, width, height, rs.format.bgr8, fps)
        config.enable_stream(rs.stream.depth, width, height, rs.format.z16, fps)

        self.pipeline.start(config)

        # Dərinlik kadrlarını rəng kadrlarına uyğunlaşdır
        self.align = rs.align(rs.stream.color)

    def get_frames(self):
        """Bir kadr rəng və dərinlik matrisi qaytarır."""
        frames = self.pipeline.wait_for_frames()
        aligned = self.align.process(frames)

        color_frame = aligned.get_color_frame()
        depth_frame = aligned.get_depth_frame()

        if not color_frame or not depth_frame:
            return None, None

        color_image = np.asanyarray(color_frame.get_data())
        depth_image = np.asanyarray(depth_frame.get_data())
        return color_image, depth_image

    def get_depth_at(self, x, y, depth_frame):
        """Verilən (x, y) nöqtəsinin dərinliyini metrlə qaytarır."""
        return depth_frame.get_distance(x, y)

    def stop(self):
        self.pipeline.stop()


# --- Test ---
if __name__ == "__main__":
    import cv2

    print("RealSense D455 test...")
    cam = RealSenseCamera()

    try:
        for i in range(5):
            color, depth = cam.get_frames()
            if color is None:
                print("Kadr alına bilmədi")
                continue
            print(f"Kadr {i + 1}: {color.shape}")
            cv2.imwrite(f"test_frame_{i + 1}.jpg", color)
    finally:
        cam.stop()
        print("Test bitdi")
