"""Laptop side: YOLO detection -> pan/tilt targets -> Arduino over USB serial.

pip install ultralytics opencv-python pyserial
python track.py --port COM5 --target "sports ball"

The laser is requested only when the target is within --lock-deg of the image
centre AND no person is in the frame. The Arduino adds its own interlocks.
"""
import argparse
import time

import cv2
import serial
from ultralytics import YOLO

ap = argparse.ArgumentParser()
ap.add_argument("--port", required=True)
ap.add_argument("--cam", type=int, default=0)
ap.add_argument("--target", default="sports ball", help="YOLO class name to track")
ap.add_argument("--model", default="yolov8n.pt")
ap.add_argument("--hfov", type=float, default=70.0, help="webcam horizontal field of view, deg")
ap.add_argument("--gain", type=float, default=0.6, help="fraction of the angle error corrected per frame")
ap.add_argument("--lock-deg", type=float, default=1.0)
ap.add_argument("--laser-offset-deg", type=float, default=0.0,
                help="tilt bias so the dot (22 mm below the lens) lands on target at your usual range")
args = ap.parse_args()

model = YOLO(args.model)
names = model.names
target_id = [k for k, v in names.items() if v == args.target]
person_id = [k for k, v in names.items() if v == "person"]
if not target_id:
    raise SystemExit(f"unknown class {args.target!r}")

ser = serial.Serial(args.port, 115200, timeout=0.01)
time.sleep(2.0)                       # Nano resets on connect and homes
cap = cv2.VideoCapture(args.cam)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

pan, tilt = 0.0, 0.0
while True:
    ok, frame = cap.read()
    if not ok:
        break
    h, w = frame.shape[:2]
    deg_per_px = args.hfov / w
    res = model(frame, verbose=False)[0]
    boxes = res.boxes
    person = any(int(c) in person_id for c in boxes.cls)
    best = None
    for b, c, conf in zip(boxes.xyxy, boxes.cls, boxes.conf):
        if int(c) in target_id and (best is None or conf > best[1]):
            best = (b.tolist(), float(conf))
    laser = 0
    if best:
        x0, y0, x1, y1 = best[0]
        ex = ((x0 + x1) / 2 - w / 2) * deg_per_px       # + = target right of centre
        ey = (h / 2 - (y0 + y1) / 2) * deg_per_px        # + = target above centre
        pan -= args.gain * ex                             # +pan turns counter-clockwise seen from above
        tilt += args.gain * ey
        pan = max(-170.0, min(170.0, pan))
        tilt = max(-45.0, min(45.0, tilt))
        if abs(ex) < args.lock_deg and abs(ey) < args.lock_deg and not person:
            laser = 1
        cv2.rectangle(frame, (int(x0), int(y0)), (int(x1), int(y1)), (0, 255, 0) if laser else (0, 200, 255), 2)
    ser.write(f"M {pan:.2f} {tilt + args.laser_offset_deg:.2f} {laser}\n".encode())
    cv2.drawMarker(frame, (w // 2, h // 2), (0, 0, 255), cv2.MARKER_CROSS, 30, 2)
    cv2.putText(frame, f"pan {pan:6.1f} tilt {tilt:5.1f} laser {laser} person {int(person)}",
                (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
    cv2.imshow("tracker", frame)
    if cv2.waitKey(1) & 0xFF == 27:      # Esc
        break

ser.write(b"M 0 0 0\n")
cap.release()
cv2.destroyAllWindows()
