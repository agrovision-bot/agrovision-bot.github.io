# -*- coding: utf-8 -*-
"""
AgroVision Bot - YOLOv8 obyekt aşkarlama modulu
------------------------------------------------
RealSense kamerasından alınan kadrlarda bitki xəstəlik və
zərərverici əlamətlərinin müəyyənləşdirilməsi.

3 sinif:
    0 -> saglam_yarpaq       (sağlam yarpaq)
    1 -> xestelik_alameti    (xəstəlik əlaməti)
    2 -> unlu_bit            (Planococcus citri / mealybug)

Quraşdırma:
    pip install ultralytics opencv-python

İstifadə:
    from detect import PlantDetector
    det = PlantDetector("best.pt")
    detections = det.detect(frame)
"""

import cv2
from ultralytics import YOLO


# Sinif adları (dataset-inizdəki etiketlərə uyğunlaşdırın)
CLASS_NAMES = {
    0: "saglam_yarpaq",
    1: "xestelik_alameti",
    2: "unlu_bit",
}

# Hər sinif üçün rəng (BGR)
CLASS_COLORS = {
    0: (0, 200, 0),      # yaşıl - sağlam
    1: (0, 165, 255),    # narıncı - xəstəlik
    2: (0, 0, 255),      # qırmızı - zərərverici
}


class PlantDetector:
    def __init__(self, model_path="best.pt", conf=0.5):
        """
        model_path: öyrədilmiş YOLOv8 model faylı (best.pt)
        conf: güvən həddi (confidence threshold)
        """
        self.model = YOLO(model_path)
        self.conf = conf

    def detect(self, frame):
        """Kadrda obyektləri aşkarlayır. Nəticə listi qaytarır."""
        results = self.model(frame, conf=self.conf, verbose=False)
        detections = []

        for r in results:
            for box in r.boxes:
                x1, y1, x2, y2 = box.xyxy[0].tolist()
                confidence = float(box.conf[0])
                cls = int(box.cls[0])

                detections.append({
                    "class_id": cls,
                    "class": CLASS_NAMES.get(cls, "namelum"),
                    "confidence": round(confidence, 2),
                    "bbox": [int(x1), int(y1), int(x2), int(y2)],
                })

        return detections

    def draw(self, frame, detections):
        """Aşkarlanmış obyektləri kadr üzərinə çəkir."""
        for d in detections:
            x1, y1, x2, y2 = d["bbox"]
            color = CLASS_COLORS.get(d["class_id"], (255, 255, 255))
            label = f'{d["class"]} {d["confidence"]}'

            cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
            cv2.putText(
                frame, label, (x1, y1 - 10),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2,
            )
        return frame

    def summary(self, detections):
        """Nəticələrin qısa xülasəsini qaytarır."""
        if not detections:
            return {"status": "saglam", "total": 0, "classes": []}

        classes = list({d["class"] for d in detections})
        status = "terevverici_var" if "unlu_bit" in classes else "xestelik_var"
        return {
            "status": status,
            "total": len(detections),
            "classes": classes,
        }


# --- Test ---
if __name__ == "__main__":
    from camera import RealSenseCamera

    print("YOLOv8 detekt test...")
    cam = RealSenseCamera()
    det = PlantDetector("best.pt")

    try:
        color, _ = cam.get_frames()
        if color is None:
            print("Kadr alına bilmədi")
        else:
            results = det.detect(color)
            print(f"Aşkarlanan obyekt sayı: {len(results)}")
            for r in results:
                print(r)
            annotated = det.draw(color, results)
            cv2.imwrite("detection_test.jpg", annotated)
            print("detection_test.jpg saxlandı")
    finally:
        cam.stop()
