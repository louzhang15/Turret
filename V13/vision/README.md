# Bag detector

`bag.pt` finds a folded black plastic bag in a camera picture. It is a first test target for camera following, before smaller ones. It is not connected to the V13 game or the motors yet.

## Use it

    pip install "ultralytics>=8.4,<9"

```python
import cv2
from ultralytics import YOLO

model = YOLO("bag.pt")
frame = cv2.imread("photo.jpg")  # or a frame from cv2.VideoCapture
for box in model.predict(frame, imgsz=640, conf=0.65, verbose=False)[0].boxes:
    x0, y0, x1, y1 = box.xyxy[0].tolist()
    print(f"bag at {(x0 + x1) / 2:.0f}, {(y0 + y1) / 2:.0f}, {float(box.conf):.0%} sure")
```

It runs on the laptop, not the Arduino. On an Apple M3 it takes about 11 ms per frame.

## How well it works

Tested on 124 photos it was not trained on, at `conf=0.65`:

| | Result |
|---|---|
| Bags found | 58 of 73 |
| False alarms in photos with no bag | 1 of 51 |

- All the bag photos come from one kitchen and dining area, and the 0.65 setting was chosen on these same test photos. Expect worse results in other rooms.
- It is weaker in dim light, when a hand covers the bag, and when the bag is at the edge of the picture.
- It has mistaken a laptop keyboard and the top of a chair for the bag. Check for false alarms on people before letting it drive the motors.

## Details

YOLO11n, one class (`bag`), 640 px input, trained on 495 photos on 2026-12-26 with Ultralytics 8.4.262. The photos are not in this repo because they show people. Ultralytics releases its models under AGPL-3.0.
