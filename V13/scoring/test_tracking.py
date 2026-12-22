import unittest
from test_score import scene
from score import analyze,command,draw,follow,Game
import cv2
import numpy as np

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
            self.assertEqual(follow(analyze(scene(x),1),1),code)
        for dy,code in [(-130,"W"),(130,"C")]:
            self.assertEqual(follow(analyze(np.roll(scene(),dy,axis=0),1),1),code)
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
