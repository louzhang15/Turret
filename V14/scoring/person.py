"""Person check that must pass before the laptop allows the laser.

Runs MediaPipe EfficientDet-Lite0 in its own thread so tracking stays responsive.
Every failure, missing package or late result counts as "a person may be there".
"""
from pathlib import Path
import threading
import time

MODEL = Path(__file__).with_name("efficientdet_lite0.tflite")
THRESHOLD = 0.2   # Low on purpose. A false alarm only holds the laser off.
MAX_AGE = 0.4     # Seconds from camera frame to laser permission.
HOLD_OFF = 2.0    # Stay off this long after the last detection.


def load():
    """Return a function that maps a BGR frame to the best person score."""
    import cv2
    import mediapipe as mp
    from mediapipe.tasks.python import BaseOptions, vision
    # Read the bytes here. The native loader can fail on some Windows paths.
    detector = vision.ObjectDetector.create_from_options(vision.ObjectDetectorOptions(
        base_options=BaseOptions(model_asset_buffer=MODEL.read_bytes()),
        score_threshold=THRESHOLD, category_allowlist=["person"]))

    def score(frame):
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        found = detector.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb))
        return max((d.categories[0].score for d in found.detections), default=0.0)
    score.close = detector.close
    return score


class PersonGate:
    def __init__(self, scorer=None, start=True):
        self.lock = threading.Condition()
        self.scorer = scorer
        self.job = None
        self.checked = self.person = None
        self.error = None
        self.running = True
        if start:
            threading.Thread(target=self.work, daemon=True).start()

    def submit(self, frame, stamp):
        with self.lock:
            self.job = frame.copy(), stamp   # Only the newest frame matters.
            self.lock.notify()

    def record(self, stamp, score):
        with self.lock:
            self.checked = stamp
            if score >= THRESHOLD:
                self.person = stamp

    def work(self):
        try:
            scorer = self.scorer or load()
            while True:
                with self.lock:
                    self.lock.wait_for(lambda: self.job or not self.running)
                    if not self.running:
                        getattr(scorer, "close", lambda: None)()
                        return
                    (frame, stamp), self.job = self.job, None
                self.record(stamp, scorer(frame))
        except Exception as problem:  # Any fault keeps the laser off.
            with self.lock:
                self.error = str(problem) or type(problem).__name__

    def clear(self, now):
        with self.lock:
            return (self.error is None and self.checked is not None
                    and 0 <= now - self.checked <= MAX_AGE
                    and (self.person is None or now - self.person >= HOLD_OFF))

    def status(self, now):
        if self.error:
            return "LASER OFF / person check failed"
        if self.clear(now):
            return "LASER READY / fires level or downward only"
        with self.lock:
            recent = self.person is not None and now - self.person < HOLD_OFF
        return "LASER OFF / person in view" if recent else "LASER OFF / waiting for person check"

    def close(self):
        with self.lock:
            self.running = False
            self.lock.notify()
