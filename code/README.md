# AgroVision Bot — Layihə kodu

AI-asaslı avtonom bitki monitorinqi robotu. Raspberry Pi 5, Intel RealSense D455,
Arduino Uno və YOLOv8 texnologiyaları ilə.

## Layihə strukturu

```
code/
├── arduino/
│   └── robot_control.ino      # Arduino Uno motor/servo idarəetməsi
├── raspberrypi/
│   ├── camera.py              # RealSense D455 kamera modulu
│   ├── detect.py              # YOLOv8 aşkarlama modulu
│   ├── train.py               # Transfer Learning təlim skripti
│   └── robot.py               # Əsas robot dövrəsi
├── backend/
│   ├── manage.py              # Django idarəetmə
│   ├── requirements.txt       # Asılılıqlar
│   ├── agrovision/            # Django layihəsi
│   │   ├── settings.py
│   │   ├── urls.py
│   │   ├── views.py
│   │   ├── models.py
│   │   └── wsgi.py
│   └── templates/
│       └── index.html         # Veb interfeys
└── README.md
```

## 1. Arduino quraşdırması

1. `arduino/robot_control.ino` faylını Arduino IDE-də açın.
2. Arduino Uno-nu Raspberry Pi-ə USB kabel ilə qoşun.
3. Kodu Arduino-ya yükləyin (Upload).
4. Portu yazın: `/dev/ttyUSB0` və ya `/dev/ttyACM0`
   (portu tapmaq üçün: `ls /dev/tty*`)

## 2. Raspberry Pi quraşdırması

```bash
# Asılılıqları yükləyin
pip install -r requirements.txt

# RealSense kameranı yoxlayın
python -c "import pyrealsense2 as rs; print('OK')"
```

## 3. Dataset hazırlanması və modelin təlimi

Dataset-i YOLO formatında hazırlayın:

```
dataset/
├── images/
│   ├── train/
│   └── val/
├── labels/
│   ├── train/
│   └── val/
└── data.yaml
```

`data.yaml` nümunəsi:

```yaml
path: /home/pi/agrovision/dataset
train: images/train
val: images/val

names:
  0: saglam_yarpaq
  1: xestelik_alameti
  2: unlu_bit
```

Təlim:

```bash
cd raspberrypi
python train.py --data dataset/data.yaml --epochs 50
```

Təlim bitdikdən sonra `agrovision_model.pt` faylı `best.pt` kimi
`robot.py`-də istifadə olunur.

## 4. Backend-in işə salınması

```bash
cd backend
pip install django
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser   # (istəyə bağlı)
python manage.py runserver 0.0.0.0:8000
```

Veb interfeys: `http://<raspberry-pi-ip>:8000`

## 5. Robotun işə salınması

```bash
cd raspberrypi
python robot.py
```

Əlilliyə görə (Arduino olmadan) yalnız detekt rejimi işləyəcək.

## İş axını

1. İstifadəçi veb paneldə **Detect** düyməsini basır.
2. Robot kamera ilə kadr alır.
3. YOLOv8 modeli təhlil edir.
4. Nəticələr Django backend-ə göndərilir.
5. İstifadəçi nəticələri veb paneldə görür.

## Əmrlər

| Əmr | Mənası |
|-----|--------|
| `detect` | Detekt başlat |
| `F` | İrəli |
| `B` | Geri |
| `L` | Sol |
| `R` | Sağ |
| `S` | Dayan |
