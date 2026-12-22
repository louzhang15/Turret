import tempfile
from pathlib import Path
import unittest
import xml.etree.ElementTree as ET

import cv2
import numpy as np

from score import analyze, draw, Game, Lines, parse


def scene(x=320):
    image = np.full((480, 640, 3), 255, np.uint8)
    if x is not None:
        for elem in ET.parse(Path(__file__).with_name("marker-7.svg")).getroot():
            if elem.get("x") is not None:
                l = x - 80 + 20 * int(elem.get("x"))
                t = 160 + 20 * int(elem.get("y"))
                image[t:t+20, l:l+20] = 0
    return image


class Tests(unittest.TestCase):
    def setUp(self):
        self.g = Game()
        self.g.receive(b"V10,0,READY,3", 0, None)

    def send(self, tick, event, ammo, x=320, lag=0):
        now = tick / 1000 + lag
        self.g.receive(f"V10,{tick},{event},{ammo}".encode(), now, analyze(scene(x), now))

    def test_video(self):
        with tempfile.TemporaryDirectory() as temp:
            file = str(Path(temp) / "offline.avi")
            out = cv2.VideoWriter(file, cv2.VideoWriter_fourcc(*"MJPG"), 10, (640, 480))
            for x in (110, 320, None):
                out.write(scene(x))
            out.release()
            cap = cv2.VideoCapture(file)
            for i in (1, 2, 3):
                ok, frame = cap.read()
                self.assertTrue(ok)
                view = analyze(frame, i/10)
                self.g.receive(f"V10,{100*i},SHOT,{3-i}".encode(), i/10, view)
                self.assertEqual(draw(frame, view, self.g).shape, frame.shape)
            cap.release()
            self.assertEqual((self.g.score, self.g.attempts, self.g.ammo), (1, 3, 0))

    def test_duplicate_replay(self):
        for t in [100, 100, 90, 120]:
            self.send(t, "SHOT", 2)
        self.assertEqual((self.g.score, self.g.attempts), (1, 1))

    def test_stale(self):
        self.send(100, "SHOT", 2, lag=.6)
        self.g.receive(b"V10,900,SHOT,1", .9, analyze(scene(), .4))
        self.g.receive(b"V10,1000,SHOT,0", 1, None)
        self.assertEqual((self.g.score, self.g.attempts), (0, 0))

    def test_unplug(self):
        self.g.expire(4)
        self.assertEqual(self.g.state, "OFFLINE")
        self.send(4100, "SHOT", 2)
        self.assertEqual(self.g.score, 0)
        self.send(4500, "STATUS", 2)
        self.send(4600, "SHOT", 1)
        self.assertEqual(self.g.score, 1)

    def test_reload(self):
        for i, event in enumerate(("REMOVED", "FAULT", "EMPTY")):
            t = i*500
            self.send(t+100, event, 0)
            self.send(t+200, "SHOT", 2)
            self.send(t+300, "RELOAD", 3)
            self.send(t+400, "SHOT", 2)
        self.assertEqual((self.g.score, self.g.attempts), (3, 3))

    def test_wrap(self):
        self.g = Game()
        self.g.receive(b"V10,4294967295,READY,3", 0, None)
        self.send(100, "SHOT", 2)
        self.assertEqual(self.g.score, 1)

    def test_parser(self):
        for raw in (b"", b"V10,1,SHOT,4", b"V10,1,SHOT,1,2", b"\xff", b"V10,-1,SHOT,0"):
            self.assertIsNone(parse(raw))
        stream = Lines()
        self.assertEqual(list(stream.feed(b"V10,100,SH")), [])
        self.assertEqual(list(stream.feed(b"OT,2\r\n")), [b"V10,100,SHOT,2\r"])


if __name__ == "__main__":
    unittest.main()
