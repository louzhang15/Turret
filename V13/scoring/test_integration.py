"""Exercise the real controller sketch with mock Arduino IO and offline frames."""
import ctypes
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from score import analyze, Game, Lines, parse
from test_score import scene


def trace():
    root = Path(__file__).resolve().parent
    win = sys.platform == "win32"
    compiler = shutil.which("clang++") or shutil.which("g++")
    if not compiler:
        raise unittest.SkipTest("Requires clang++ or g++")
    with tempfile.TemporaryDirectory() as path:
        lib = Path(path) / ("trace.dll" if win else "trace.so")
        flags = ["-shared", "-O2", "-std=c++11"]
        if win and "clang" in compiler.lower():
            flags += ["-fuse-ld=lld", "-ffreestanding", "-nostdlib",
                      "-fno-stack-protector", "-Wl,/noentry,/nodefaultlib"]
        else:
            flags += ["-fPIC"]
        subprocess.run([compiler, *flags, "-I", str(root.parent / "controller/tests"),
                        str(root / "serial_fixture.cpp"), "-o", str(lib)], check=True)
        # Isolate the DLL in a short-lived process so Windows releases its handle.
        code = ("import ctypes,sys; d=ctypes.CDLL(sys.argv[1]); "
                "d.sample_trace.restype=ctypes.c_char_p; "
                "sys.stdout.buffer.write(d.sample_trace())")
        return subprocess.check_output([sys.executable, "-c", code, str(lib)])


class Integration(unittest.TestCase):
    def test_serial_pipeline(self):
        data = trace()
        lines = Lines()
        packets = [line for i in range(0, len(data), 7)
                   for line in lines.feed(data[i:i+7])]
        game = Game()
        events = []
        shots = 0
        for line in packets:
            tick, event, ammo = parse(line)
            if event != "STATUS":
                events.append((event, ammo))
            if event == "SHOT":
                shots += 1
            now = tick / 1000 + .04
            # Shot 2 is off-center. Shot 3 has an expired camera frame.
            view = analyze(scene(110 if shots == 2 else 320),
                           now - (.35 if shots == 3 else .04))
            game.receive(line, now, view)
            self.assertEqual(game.ammo, ammo)
            if event == "SHOT":
                snapshot = game.score, game.attempts
                game.receive(line, now + .003, view)
                self.assertEqual((game.score, game.attempts), snapshot)
        self.assertEqual(events, [("READY", 3), ("SHOT", 2), ("SHOT", 1),
                                  ("SHOT", 0), ("EMPTY", 0), ("REMOVED", 0),
                                  ("RELOAD", 3), ("SHOT", 2)])
        self.assertEqual((game.score, game.attempts, game.ammo), (2, 3, 2))


if __name__ == "__main__":
    unittest.main()
