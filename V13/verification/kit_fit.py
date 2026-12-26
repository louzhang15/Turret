"""V13 kit checks in mm. Optional caliper readings are never inferred from brand names."""
import argparse
from pathlib import Path

import numpy as np


def bearing(vertices, axis, center, expected):
    points = vertices.reshape(-1, 3).astype(float) - center
    radius = np.linalg.norm(np.delete(points, axis, axis=1), axis=1)
    measured = [2 * radius.min(), 2 * radius.max(), np.ptp(points[:, axis])]
    if not np.allclose(measured, expected, atol=0.01):
        raise ValueError(f"bearing mesh {measured} differs from {expected}")
    print("PASS nominal bearing ID, OD, width", *expected)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--button", nargs=3, type=float, metavar=("HEAD_OD", "HEIGHT", "LENGTH"))
    parser.add_argument("--shaft", nargs=4, type=float, metavar=("OD", "ACROSS_FLAT", "SHOULDER", "PROJECTION"))
    parser.add_argument("--bag", nargs=3, type=int, metavar=("M2X6", "M2X8", "NUTS_M3"))
    args = parser.parse_args()
    with np.load(Path(__file__).with_name("assembly.npz")) as mesh:
        bearing(mesh["hw_NSK_6810"], 2, [0, 0, 0], [50, 65, 7])
        bearing(mesh["hw_608"], 0, [0, 0, 108], [8, 22, 7])
        pinion = mesh["pinion"].reshape(-1, 3)
        start, end = pinion[:, 2].min() + 41, pinion[:, 2].max() + 41
        if not np.allclose([start, end], [6, 24]):
            raise ValueError("Pinion position changed. Review shaft limits.")
    checks = {}
    if args.button:
        od, height, length = args.button
        checks["M3 bracket button (confirm M3x0.5 and 2 mm drive)"] = (
            5.4 <= od <= 5.7 and 1.4 <= height <= 1.65 and length == 8)
    if args.shaft:
        od, flat, shoulder, length = args.shaft
        checks["nominal 5 mm D shaft (verify engaged length and retention by hand)"] = (
            4.98 <= od <= 5.02 and 4.45 <= flat <= 4.6
            and 0 <= shoulder <= 4.2 and 23.5 <= length <= end)
    if args.bag:
        checks["M2 self-tapper and M3 nut counts"] = all(
            have >= need for have, need in zip(args.bag, (6, 2, 5)))
    for name, ok in checks.items():
        print("WITHIN SCREEN" if ok else "HOLD", name)
    if not checks:
        print("No physical measurements supplied. Run --help for optional checks.")
    print("Manual checks remain required. See BUILD-REVIEW.md.")
    return int(not all(checks.values()))


if __name__ == "__main__":
    raise SystemExit(main())
