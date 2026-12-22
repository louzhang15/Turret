"""V14 marker game. Press T to follow printed marker 7 and mark it with the laser dot.

I, J, K and L move the aim point until it sits on the real dot. The setting is saved.
"""
import argparse
from dataclasses import dataclass
import json
from pathlib import Path
import time

import cv2
import numpy as np

from person import PersonGate

FRAME_AGE = 0.15
WINDOW = "V14 / camera game"
LINK_AGE = 3.0
EVENT_LAG = 0.35
DROP = 29 / 60    # Laser sits 29 mm below the lens. The black marker square is 60 mm.
TRIM_FILE = Path(__file__).with_name("aim.json")
TRIM_LIMIT = 80   # Pixels. A larger error needs a mechanical fix.
EVENTS = {"TRACKING", "MANUAL", "AUTO", "READY", "SHOT", "EMPTY", "REMOVED", "RELOAD", "STATUS", "FAULT"}
DETECTOR = cv2.aruco.ArucoDetector(
    cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_4X4_50)
)


def parse(line):
    try:
        tag, tick, event, ammo = line.decode("ascii").rstrip("\r\n").split(",")
    except (UnicodeDecodeError, ValueError):
        return None
    if (tag != "V10" or not tick.isdecimal() or len(tick) > 10
            or int(tick) >= 2**32 or event not in EVENTS
            or ammo not in ("0", "1", "2", "3")):
        return None
    return int(tick), event, int(ammo)


@dataclass
class View:
    stamp: float
    polygons: list
    center: tuple
    trim: tuple = (0, 0)

    def aim(self):
        """Image point where the laser dot is expected to land on the card."""
        x, y = self.center[0] + self.trim[0], self.center[1] + self.trim[1]
        if len(self.polygons) == 1:
            p = self.polygons[0]
            # Mean of the left and right edges gives the vertical scale at the card.
            y += DROP * (np.linalg.norm(p[3]-p[0]) + np.linalg.norm(p[2]-p[1])) / 2
        return float(x), float(y)

    def hit(self):
        return (len(self.polygons) == 1 and
                cv2.pointPolygonTest(self.polygons[0], self.aim(), False) >= 0)


def analyze(frame, stamp, trim=(0, 0)):
    if frame is None or frame.size == 0:
        return None
    corners, ids, _ = DETECTOR.detectMarkers(frame)
    polygons = [] if ids is None else [
        p.reshape(4, 2) for p, marker in zip(corners, ids.ravel()) if marker == 7
    ]
    h, w = frame.shape[:2]
    return View(stamp, polygons, (w // 2, h // 2), trim)


class Game:
    def __init__(self):
        self.score = self.attempts = 0
        self.result = "Waiting for controller"
        self.offline()

    def offline(self):
        self.auto = False
        self.ammo = self.tick = self.seen = self.last_shot = None
        self.elapsed = 0.0
        self.blocked = True
        self.state = "OFFLINE"

    def expire(self, now):
        if self.seen is not None and now - self.seen > LINK_AGE:
            self.offline()
            self.result = "Signal lost"

    def receive(self, line, now, view):
        self.expire(now)
        packet = parse(line)
        if packet is None:
            return
        tick, event, ammo = packet
        if self.tick is None:
            if event not in ("READY", "STATUS", "RELOAD", "FAULT", "REMOVED"):
                return
            self.origin = now
        else:
            delta = (tick - self.tick) % 2**32
            if delta >= 2**31:
                return
            self.elapsed += delta / 1000
            self.origin = min(self.origin, now - self.elapsed)
        lag = now - (self.origin + self.elapsed)
        if event == "SHOT" and tick == self.last_shot:
            return
        previous = self.ammo
        self.tick, self.seen, self.ammo = tick, now, ammo
        if event == "AUTO" and ammo and not self.blocked and lag <= FRAME_AGE:
            self.auto=True
            self.result="Tracking marker 7"
        if event in ("MANUAL","READY","FAULT","REMOVED","EMPTY") or not ammo:
            self.auto=False
            if event!="SHOT":
                self.result=event.title()
        if event in ("FAULT", "REMOVED", "EMPTY"):
            self.blocked = True
            self.state = event
        elif event in ("RELOAD", "READY"):
            self.blocked = ammo == 0
            self.state = "READY" if ammo else "EMPTY"
        elif event in ("STATUS", "TRACKING"):
            # Only an explicit AUTO acknowledgement may start following.
            if self.state == "FAULT" or lag > EVENT_LAG:
                return
            if event == "STATUS" and self.auto:
                self.auto = False
                self.result = "Manual override"
            recovered = ammo and self.blocked
            self.blocked = ammo == 0
            self.state = "READY" if ammo else "EMPTY"
            if recovered:
                self.result = "Ready"
        elif event == "SHOT":
            self.last_shot = tick
            valid = not self.blocked and previous == ammo + 1
            if not ammo:
                self.state = "EMPTY"
                self.blocked = True
            if not valid:
                self.result = "Ignored / sequence"
                return
            if lag > EVENT_LAG or view is None or not 0 <= now - view.stamp <= FRAME_AGE:
                self.result = "No score / stale or missing image or event"
                return
            if len(view.polygons) > 1:
                self.result = "No score / duplicate marker 7"
                return
            self.attempts += 1
            hit = view.hit()
            self.score += int(hit)
            self.result = "HIT  +1" if hit else "MISS"


class Lines:
    def __init__(self):
        self.pending = b""

    def feed(self, data):
        parts = (self.pending + data).split(b"\n")
        self.pending = parts.pop()[:80]
        for part in parts:
            if len(part) < 80:
                yield part


def command(code):
    return bytes((165, ord(code), 255-ord(code)))


def follow(view, now):
    if view is None or len(view.polygons)!=1 or not 0 <= now-view.stamp <= FRAME_AGE:
        return "."
    mx,my=view.polygons[0].mean(axis=0)
    cx,cy=view.center
    ax,ay=view.aim()
    def rate(delta, half):
        level = 0 if abs(delta)<=max(3,half*.035) else 1 if abs(delta)<half*.22 else 2
        return level if delta>=0 else -level
    return chr(ord("M")+rate(mx-ax,cx)+5*rate(ay-my,cy))


def inside(view):
    """The expected dot is well inside the card, at least a fifth of its width from the edge."""
    if view is None or len(view.polygons) != 1:
        return False
    p = view.polygons[0]
    size = min(np.linalg.norm(p[i]-p[i-1]) for i in range(4))
    return cv2.pointPolygonTest(p, view.aim(), True) >= size / 5


def request(view, now, auto, person_clear):
    """Code for the controller. Only '!' and '=' let it switch the laser on."""
    code = follow(view, now)
    allowed = person_clear and code != "." and inside(view)
    if auto:
        return "!" if allowed and code == "M" else code
    return "=" if allowed else None


def load_trim(path=TRIM_FILE):
    try:
        x, y = json.loads(path.read_text("utf8"))
        x, y = int(x), int(y)
    except (OSError, ValueError, TypeError):
        return 0, 0
    return (x, y) if max(abs(x), abs(y)) <= TRIM_LIMIT else (0, 0)


def nudge(trim, key):
    dx, dy = {"j": (-1, 0), "l": (1, 0), "i": (0, -1), "k": (0, 1)}[key]
    return tuple(max(-TRIM_LIMIT, min(TRIM_LIMIT, v)) for v in (trim[0]+dx, trim[1]+dy))


def draw(frame, view, game, laser=""):
    image = frame.copy()
    if view is not None:
        for p in view.polygons:
            cv2.polylines(image, [p.astype(np.int32)], True, (130, 236, 44), 2)
        if len(view.polygons)==1:
            end=tuple(view.polygons[0].mean(axis=0).astype(int))
            start=(view.center[0], image.shape[0]-1)
            halo=image.copy()
            cv2.line(halo,start,end,(0,0,255),14,cv2.LINE_AA)
            cv2.circle(halo,end,17,(0,0,255),-1,cv2.LINE_AA)
            cv2.addWeighted(halo,.32,image,.68,0,image)
            cv2.line(image,start,end,(15,15,250),5,cv2.LINE_AA)
            cv2.line(image,start,end,(175,200,255),1,cv2.LINE_AA)
            cv2.circle(image,end,9,(0,0,255),2,cv2.LINE_AA)
        cv2.drawMarker(image, tuple(round(v) for v in view.aim()), (50, 197, 255), cv2.MARKER_CROSS, 26, 2)
    ammo = "-" if game.ammo is None else str(game.ammo)
    mode="MANUAL  [T] follow"
    if game.auto:
        mode={"M":"CENTER LOCK", ".":"WAIT FOR ONE MARKER 7"}.get(follow(view,view.stamp if view else 0),"FOLLOWING")+"  [T] stop"
    labels = [f"V14   {game.state}    AMMO {ammo}/3    HITS {game.score}/{game.attempts}",
              game.result if view is not None else "CAMERA LOST / scoring suspended", mode, laser]
    scale = max(.34, min(.75, image.shape[1] / 960))
    for i, label in enumerate(labels):
        y = 29 + i * 28
        for color, width in [((10, 10, 10), 4), ((250, 250, 250), 1)]:
            cv2.putText(image, label, (12, y), cv2.FONT_HERSHEY_SIMPLEX,
                        scale, color, width, cv2.LINE_AA)
    return image


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", required=True)
    parser.add_argument("--camera", default=0, type=int)
    args = parser.parse_args()
    import serial
    game, lines = Game(), Lines()
    trim, gate = load_trim(), PersonGate()
    with serial.Serial(args.port, 115200, timeout=0, write_timeout=.1) as link:
        link.reset_input_buffer()
        camera = cv2.VideoCapture(args.camera)
        try:
            if not camera.isOpened():
                raise SystemExit("Camera unavailable. Check --camera and access permissions.")
            camera.set(cv2.CAP_PROP_BUFFERSIZE, 1)
            last_send = 0.
            last_code = None
            while True:
                stamp = time.monotonic()
                ok, frame = camera.read()
                if not ok or frame is None:
                    frame = np.zeros((480, 800, 3), np.uint8)
                    view = None
                else:
                    view = analyze(frame, stamp, trim)
                    gate.submit(frame, stamp)
                try:
                    data = link.read(min(4096, link.in_waiting))
                except (serial.SerialException, OSError):
                    game.offline()
                    raise SystemExit("Controller disconnected. Reconnect and restart.") from None
                now = time.monotonic()
                game.expire(now)
                for line in lines.feed(data):
                    game.receive(line, now, view)
                if view and now-view.stamp > FRAME_AGE:
                    view=None
                if game.auto:
                    code = request(view, now, True, gate.clear(now))
                    if view is None:
                        link.write(command("-"))
                        game.auto = False
                        game.result = "Camera interrupted / press T to resume"
                    elif now-last_send >= .04 or (code != "!" and last_code == "!") or (code == "." and last_code != "."):
                        link.write(command(code))
                        last_code, last_send = code, now
                elif view is not None:
                    code = request(view, now, False, gate.clear(now))
                    if code and now-last_send >= .04:
                        link.write(command(code))
                        last_code, last_send = code, now
                cv2.imshow(WINDOW, draw(frame, view, game, gate.status(now)))
                key=cv2.waitKey(10) & 255
                try:
                    if cv2.getWindowProperty(WINDOW, cv2.WND_PROP_VISIBLE) < 1:
                        break
                except cv2.error:
                    # Some backends immediately destroy the window on close.
                    break
                if key in (ord("t"),ord("T")):
                    if game.auto:
                        link.write(command("-"))
                        game.auto=False
                    elif (game.state == "READY" and game.ammo and not game.blocked
                          and follow(view, time.monotonic()) != "."):
                        link.write(command("+"))
                if key < 128 and chr(key).lower() in "ijkl":
                    trim = nudge(trim, chr(key).lower())
                    TRIM_FILE.write_text(json.dumps(trim), "utf8")
                if key in (27, ord("q")):
                    break
        finally:
            try:
                link.write(command("-"))
            except (serial.SerialException,OSError):
                pass  # Nano watchdog also stops after 200 ms without updates.
            gate.close()
            camera.release()
            cv2.destroyAllWindows()


if __name__ == "__main__":
    main()

