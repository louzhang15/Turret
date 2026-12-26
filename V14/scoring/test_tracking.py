import unittest
from test_score import scene
from pathlib import Path
import tempfile
import time
from person import HOLD_OFF,MAX_AGE,PersonGate
from score import analyze,command,draw,follow,Game,inside,load_trim,nudge,request
import cv2
import numpy as np

DROP=58  # Laser drop in pixels for the 120 px marker in scene().
def aimed(x=320,dy=0):
    return np.roll(scene(x),DROP+dy,axis=0)

class Tracking(unittest.TestCase):
    def test_ambiguous_frame_cannot_score(self):
        g = Game()
        v = analyze(np.minimum(scene(), scene(120)), 0)
        self.assertEqual(len(v.polygons), 2)
        g.receive(b"V10,0,READY,3", 0, v)
        g.receive(b"V10,20,SHOT,2", .02, v)
        self.assertEqual((g.ammo, g.attempts, g.score), (2, 0, 0))

    def test_stale_frame_cannot_score(self):
        g = Game()
        v = analyze(scene(), 0)
        g.receive(b"V10,0,READY,3", 0, v)
        g.receive(b"V10,200,SHOT,2", .2, v)
        self.assertEqual((g.ammo, g.attempts, g.score), (2, 0, 0))

    def test_recover_lost_reload_and_override(self):
        g = Game()
        v = analyze(scene(), .53)
        g.receive(b"V10,0,READY,0", 0, None)
        g.receive(b"V10,500,STATUS,3", .5, v)
        self.assertEqual(g.state, "READY")
        g.receive(b"V10,510,AUTO,3", .51, v)
        g.receive(b"V10,520,TRACKING,3", .52, v)
        self.assertTrue(g.auto)
        g.receive(b"V10,530,SHOT,2", .53, v)
        self.assertEqual(g.score, 1)
        g.receive(b"V10,1030,STATUS,2", 1.03, v)
        self.assertFalse(g.auto)
        g.receive(b"V10,1530,TRACKING,2", 1.53, v)
        self.assertFalse(g.auto)

    def test_motion(self):
        for x,code in [(140,"K"),(280,"L"),(320,"M"),(360,"N"),(500,"O"),(None,".")]:
            self.assertEqual(follow(analyze(aimed(x),1),1),code)
        for dy,code in [(-150,"W"),(60,"C")]:
            self.assertEqual(follow(analyze(aimed(dy=dy),1),1),code)
        self.assertEqual(command("M"),bytes([165,77,178]))

    def test_loss(self):
        self.assertEqual(follow(None,1),".")
        self.assertEqual(follow(analyze(scene(),0),.151),".")
        self.assertEqual(follow(analyze(np.minimum(scene(130),scene(500)),0),0),".")
        other=cv2.aruco.generateImageMarker(cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_4X4_50),8,120)
        self.assertEqual(follow(analyze(np.pad(other,50,constant_values=255),0),0),".")

    def test_display(self):
        g=Game()
        frame=scene()
        v=analyze(frame,0)
        g.receive(b"V10,0,READY,3",0,v)
        g.receive(b"V10,1,AUTO,3",.001,v)
        self.assertTrue(g.auto)
        image=draw(frame,v,g)
        self.assertGreater(int(image[400,318,2])-int(image[400,318,0]),50)
        self.assertEqual(g.attempts,0)
        g.receive(b"V10,2,MANUAL,3",.002,v)
        self.assertFalse(g.auto)

    def test_laser_permission(self):
        v=analyze(aimed(),1)
        self.assertEqual(request(v,1,True,True),"!")
        self.assertEqual(request(v,1,True,False),"M")
        self.assertEqual(request(v,1,False,True),"=")
        self.assertIsNone(request(v,1,False,False))
        for bad in (None,analyze(aimed(None),1),analyze(np.minimum(aimed(130),aimed(500)),1),analyze(aimed(),0)):
            self.assertEqual(request(bad,1,True,True),".")
            self.assertIsNone(request(bad,1,False,True))
        # Marker in view with the expected dot off the card.
        away=analyze(aimed(450),1)
        self.assertFalse(inside(away))
        self.assertNotIn(request(away,1,True,True),"!=")
        self.assertIsNone(request(away,1,False,True))

    def test_aim_point_scales_with_the_card(self):
        near=analyze(aimed(),0)
        far=analyze(cv2.copyMakeBorder(cv2.resize(aimed(),(320,240)),120,120,160,160,cv2.BORDER_CONSTANT,value=(255,)*3),0)
        self.assertAlmostEqual(near.aim()[1]-near.center[1],58,delta=1)
        self.assertAlmostEqual(far.aim()[1]-far.center[1],29,delta=1)

    def test_trim(self):
        moved=analyze(aimed(330),0,(10,0))
        self.assertEqual(follow(moved,0),"M")
        self.assertEqual(nudge((80,0),"l"),(80,0))
        self.assertEqual(nudge((0,0),"i"),(0,-1))
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/"aim.json"
            self.assertEqual(load_trim(p),(0,0))
            for text,value in (("[3, -4]",(3,-4)),("[900, 0]",(0,0)),("nonsense",(0,0)),("[1]",(0,0))):
                p.write_text(text,"utf8")
                self.assertEqual(load_trim(p),value)

class People(unittest.TestCase):
    def test_gate_timing(self):
        g=PersonGate(start=False)
        self.assertFalse(g.clear(0))
        g.record(1,0)
        self.assertTrue(g.clear(1.1))
        self.assertFalse(g.clear(1+MAX_AGE+.01))
        g.record(2,.9)
        self.assertFalse(g.clear(2.1))
        g.record(2+HOLD_OFF-.1,0)
        self.assertFalse(g.clear(2+HOLD_OFF-.05))
        g.record(2+HOLD_OFF+.1,0)
        self.assertTrue(g.clear(2+HOLD_OFF+.1))

    def test_failure_blocks(self):
        def broken(_):
            raise RuntimeError("no model")
        g=PersonGate(broken)
        g.submit(scene(),time.monotonic())
        for _ in range(100):
            if g.error: break
            time.sleep(.01)
        self.assertFalse(g.clear(time.monotonic()))
        self.assertIn("failed",g.status(time.monotonic()))

    def test_real_model(self):
        try:
            from person import load
            score=load()
        except (ImportError,OSError) as problem:
            raise unittest.SkipTest(f"MediaPipe unavailable: {problem}")
        self.addCleanup(score.close)
        self.assertLess(score(aimed()),.2)
        try:
            from skimage import data
        except ImportError:
            raise unittest.SkipTest("Person photo check needs scikit-image") from None
        self.assertGreater(score(cv2.cvtColor(data.astronaut(),cv2.COLOR_RGB2BGR)),.5)
