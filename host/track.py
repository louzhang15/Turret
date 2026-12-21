"""Laptop side: YOLO detection -> pan/tilt targets -> Arduino over USB serial.

pip install ultralytics opencv-python pyserial
python track.py --port COM5 --target "sports ball"         # mark mode, visible laser tip
python track.py --port COM5 --mode tag                      # laser-tag mode, IR tip + badges

Mark mode: the laser is requested only when the target is within --lock-deg of the
image centre AND no person is in the frame. The Arduino adds its own interlocks.
Tag mode: tracks people, aims at the chest where the badge is worn, beeps and shows
LOCKED for --warn-s seconds, then fires one IR shot if the player is still in the open.
Each mode refuses to run unless the matching tip is in the muzzle (the Arduino reports it).
"""
import argparse
import time

import cv2
import serial
from ultralytics import YOLO

ap = argparse.ArgumentParser()
ap.add_argument("--port", required=True)
ap.add_argument("--cam", type=int, default=0)
ap.add_argument("--mode", choices=("mark", "tag"), default="mark")
ap.add_argument("--target", default="sports ball", help="YOLO class name to track in mark mode")
ap.add_argument("--warn-s", type=float, default=1.0, help="tag mode: lock-on warning before a shot")
ap.add_argument("--reload-s", type=float, default=1.5, help="tag mode: time between shots")
ap.add_argument("--chest", type=float, default=0.35, help="tag mode: aim point, fraction down the person box")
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
if args.mode == "tag":
    target_id = person_id
if not target_id:
    raise SystemExit(f"unknown class {args.target!r}")

ser = serial.Serial(args.port, 115200, timeout=0.01)
time.sleep(2.0)                       # Nano resets on connect and homes


def read_tip(timeout=3.0):
    ser.reset_input_buffer()
    ser.write(b"T\n")
    end = time.time() + timeout
    while time.time() < end:
        line = ser.readline().decode(errors="ignore").strip()
        if line.startswith("TIP "):
            return line[4:]
    return "UNKNOWN"


tip = read_tip()
need = {"mark": "LASER", "tag": "IR"}[args.mode]
if tip != need:
    raise SystemExit(f"{args.mode} mode needs the {need} tip in the muzzle, the turret reports {tip}. "
                     "Power off, swap the tip, turn the arm switch on.")
lock_since, last_shot = None, 0.0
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
    person = any(int(c) in person_id for c in boxes.cls) and args.mode == "mark"
    best = None
    for b, c, conf in zip(boxes.xyxy, boxes.cls, boxes.conf):
        if int(c) in target_id and (best is None or conf > best[1]):
            best = (b.tolist(), float(conf))
    laser = 0
    if best:
        x0, y0, x1, y1 = best[0]
        ex = ((x0 + x1) / 2 - w / 2) * deg_per_px       # + = target right of centre
        aim_y = (y0 + y1) / 2 if args.mode == "mark" else y0 + args.chest * (y1 - y0)
        ey = (h / 2 - aim_y) * deg_per_px                 # + = target above centre
        pan -= args.gain * ex                             # +pan turns counter-clockwise seen from above
        tilt += args.gain * ey
        pan = max(-170.0, min(170.0, pan))
        tilt = max(-30.0, min(45.0, tilt))
        locked = abs(ex) < args.lock_deg and abs(ey) < args.lock_deg
        if args.mode == "mark":
            laser = int(locked and not person)
        else:
            now = time.time()
            if not locked:
                lock_since = None
            elif lock_since is None:
                lock_since = now
                print("\a", end="", flush=True)                      # lock-on beep: take cover!
            elif now - lock_since >= args.warn_s and now - last_shot >= args.reload_s:
                laser = 1                                           # one IR shot (firmware fires on the rising edge)
                last_shot, lock_since = now, None
            if lock_since is not None:
                cv2.putText(frame, "LOCKED", (w // 2 - 80, 80), cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 0, 255), 3)
        cv2.rectangle(frame, (int(x0), int(y0)), (int(x1), int(y1)), (0, 255, 0) if laser else (0, 200, 255), 2)
    else:
        lock_since = None
    ser.write(f"M {pan:.2f} {tilt + args.laser_offset_deg:.2f} {laser}\n".encode())
    cv2.drawMarker(frame, (w // 2, h // 2), (0, 0, 255), cv2.MARKER_CROSS, 30, 2)
    cv2.putText(frame, f"{args.mode} pan {pan:6.1f} tilt {tilt:5.1f} emit {laser} person {int(person)}",
                (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
    cv2.imshow("tracker", frame)
    if cv2.waitKey(1) & 0xFF == 27:      # Esc
        break

ser.write(b"M 0 0 0\n")
cap.release()
cv2.destroyAllWindows()
