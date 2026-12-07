# -*- coding: utf-8 -*-
"""
AgroVision Bot - Əsas robot idarəetmə dövrəsi
-----------------------------------------------
Bütün komponentləri birləşdirir:
    RealSense kamera -> YOLOv8 təhlili -> Django backend -> Arduino hərəkət

İş prinsipi:
    1. Veb interfeysdən istifadəçi "Detect" düyməsini basır.
    2. Robot kamera ilə kadr alır.
    3. YOLOv8 modeli təhlil edir.
    4. Nəticələr Django backend-ə göndərilir.
    5. İstifadəçi nəticələri veb səhifədə görür.

Qoşulma:
    - Arduino Uno: USB -> Raspberry Pi (port: /dev/ttyUSB0 və ya /dev/ttyACM0)
    - RealSense D455: USB -> Raspberry Pi

Çalıştırma:
    python robot.py
"""

import json
import time
import threading

import cv2
import numpy as np
import requests
import serial

from camera import RealSenseCamera
from detect import PlantDetector

# --- Konfiqurasiya ---
ARDUINO_PORT = "/dev/ttyUSB0"   # Arduino USB portu (ttyACM0 ola bilər)
ARDUINO_BAUD = 9600

DJANGO_URL = "http://127.0.0.1:8000"   # Django backend ünvanı
MODEL_PATH = "best.pt"                  # YOLOv8 model faylı

SCAN_INTERVAL = 2       # saniyə - skan aralığı
DETECTION_CONF = 0.5    # güvən həddi


class AgroVisionRobot:
    def __init__(self):
        print("AgroVision Bot işə salınır...")

        self.camera = RealSenseCamera()
        self.detector = PlantDetector(MODEL_PATH, conf=DETECTION_CONF)

        try:
            self.arduino = serial.Serial(ARDUINO_PORT, ARDUINO_BAUD, timeout=1)
            time.sleep(2)  # Arduino reset gözləyir
            print(f"Arduino qoşuldu: {ARDUINO_PORT}")
        except serial.SerialException:
            self.arduino = None
            print("Arduino qoşula bilmədi - yalnız detekt rejimi")

        self.last_result = None
        self.running = True

    # --- Arduino əmrləri ---
    def send_command(self, cmd):
        if self.arduino is None:
            return
        try:
            self.arduino.write(f"{cmd}\n".encode())
            print(f"Arduino əmri: {cmd}")
        except Exception as e:
            print(f"Arduino xətası: {e}")

    # --- Detekt ---
    def run_detection(self):
        """Bir kadr alır, təhlil edir və nəticəni qaytarır."""
        color, depth = self.camera.get_frames()
        if color is None:
            print("Kadr alına bilmədi")
            return None

        detections = self.detector.detect(color)
        summary = self.detector.summary(detections)
        annotated = self.detector.draw(color.copy(), detections)

        # Təsviri saxla
        cv2.imwrite("last_detection.jpg", annotated)

        result = {
            "status": summary["status"],
            "total": summary["total"],
            "classes": summary["classes"],
            "detections": detections,
            "image": "last_detection.jpg",
        }
        self.last_result = result

        print(f"Detekt: {summary['total']} obyekt, status={summary['status']}")
        return result

    # --- Nəticəni backend-ə göndər ---
    def send_to_backend(self, result):
        try:
            payload = {
                "status": result["status"],
                "total": result["total"],
                "classes": json.dumps(result["classes"]),
                "detections": json.dumps(result["detections"]),
            }
            r = requests.post(f"{DJANGO_URL}/api/results/add/", data=payload, timeout=5)
            print(f"Backend cavabı: {r.status_code}")
            return r.status_code == 200
        except Exception as e:
            print(f"Backend xətası: {e}")
            return False

    # --- Veb interfeysdən əmr oxu ---
    def poll_commands(self):
        """Django-dən gözləyən əmri oxuyur (Detect / hərəkət)."""
        try:
            r = requests.get(f"{DJANGO_URL}/api/command/", timeout=3)
            data = r.json()
            cmd = data.get("command", "")
            if cmd:
                self.handle_web_command(cmd)
        except Exception:
            pass

    def handle_web_command(self, cmd):
        if cmd == "detect":
            result = self.run_detection()
            if result:
                self.send_to_backend(result)
        elif cmd in ("F", "B", "L", "R", "S"):
            self.send_command(cmd)
        elif cmd.startswith("C"):
            self.send_command(cmd)

    # --- Əsas dövrə ---
    def run(self):
        print("AgroVision Bot işləyir... (dayandırmaq üçün Ctrl+C)")
        try:
            while self.running:
                self.poll_commands()
                time.sleep(1)
        except KeyboardInterrupt:
            print("\nDayandırılır...")
        finally:
            self.cleanup()

    def cleanup(self):
        self.camera.stop()
        if self.arduino:
            self.arduino.close()
        print("AgroVision Bot dayandırıldı")


if __name__ == "__main__":
    robot = AgroVisionRobot()
    robot.run()
