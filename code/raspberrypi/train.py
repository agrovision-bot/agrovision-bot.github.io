# -*- coding: utf-8 -*-
"""
AgroVision Bot - YOLOv8 Transfer Learning təlim skripti
--------------------------------------------------------
Xrizantema bitkisi və Planococcus citri (unlu bit) üzrə
ixtisaslaşdırılmış modelin öyrədilməsi.

Dataset strukturunun hazırlanması (YOLO formatı):
    dataset/
    ├── images/
    │   ├── train/      (train təsvirləri)
    │   └── val/        (validasiya təsvirləri)
    └── labels/
        ├── train/      (hər təsvir üçün .txt annotasiya)
        └── val/

    Hər .txt faylı (YOLO formatı):
        <class_id> <x_center> <y_center> <width> <height>
    (bütün dəyişənlər 0-1 diapazonunda, normallaşdırılmış)

Quraşdırma:
    pip install ultralytics

Çalıştırma:
    python train.py --data dataset/data.yaml --epochs 50
"""

import argparse
from ultralytics import YOLO


def train(data_yaml, epochs=50, imgsz=640, batch=16, model="yolov8n.pt"):
    """
    Transfer Learning: əvvəlcədən öyrədilmiş YOLOv8 modelin
    xrizantema dataset-i üzərində əlavə təlimi.
    """
    # Əvvəlcədən öyrədilmiş modeli yüklə (COCO)
    model = YOLO(model)

    # Təlim
    results = model.train(
        data=data_yaml,
        epochs=epochs,
        imgsz=imgsz,
        batch=batch,
        name="agrovision_model",
        patience=10,
        save=True,
    )

    # Validasiya
    metrics = model.val()
    print(f"mAP50: {metrics.box.map50:.3f}")
    print(f"mAP50-95: {metrics.box.map:.3f}")

    # Modeli saxla (ONNX / Torch)
    model.export(format="onnx")
    print("Model saxlandı: agrovision_model.pt və .onnx")

    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="AgroVision Bot təlim skripti")
    parser.add_argument("--data", default="dataset/data.yaml", help="data.yaml yolu")
    parser.add_argument("--epochs", type=int, default=50, help="Epoch sayı")
    parser.add_argument("--imgsz", type=int, default=640, help="Şəkil ölçüsü")
    parser.add_argument("--batch", type=int, default=16, help="Batch ölçüsü")
    parser.add_argument("--model", default="yolov8n.pt", help="Başlanğıc model")
    args = parser.parse_args()

    print("Təlim başladılır...")
    train(args.data, args.epochs, args.imgsz, args.batch, args.model)
    print("Təlim bitdi!")
