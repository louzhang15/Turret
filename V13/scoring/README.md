# V13 camera game

The camera shows marker 7 in green. Each valid controller SHOT earns one point when the center of the fixed yellow cross is inside or on the only visible copy of marker 7. HITS shows points over evaluated attempts. A visible marker by itself never scores. The red beam is a screen overlay ending at the detected marker. It does not indicate that the crosshair has reached it. The game can send motion commands over USB and does not save frames or use a network.

## Windows setup

Use a desktop Python installation with a graphical display. From this directory in PowerShell, run

    py -3.10 -m venv .venv
    .\.venv\Scripts\python.exe -m pip install -r requirements.txt
    .\.venv\Scripts\python.exe -m unittest discover -v
    .\.venv\Scripts\python.exe score.py --port COM4 --camera 0

Replace COM4 with the controller port from Device Manager. Close other serial monitors first. Print marker-7.svg at 100 percent, 80 mm square including its white border. Mount the camera securely in the moving head. Keep its optical center aligned with the on-screen cross. Press Q or Escape to exit. To reset the score, restart the program. Reopening the port can reset an Arduino.

## Following a target

Use a printed game card on a stand, never a person. Power up according to the [controller instructions](../controller/README.md). Opening the port can initiate homing. Keep moving parts clear. Start with a stationary card, key inserted, three rounds, and the centered joystick. Check the unmirrored image and confirm positive stick X turns right and positive Y points up. Correct physical direction and calibration before using tracking.

1. After READY, focus the video window and tap T once. Verify the change from MANUAL. The camera must see exactly one marker 7. No other marker ID drives the camera.
2. Slide the card slightly off center. The target should move toward the crosshair. If it moves away, move the stick to take over and check axis directions before retrying. Near center, CENTER LOCK indicates the host requests the real red LED. The game does not measure the physical spot.
3. Press the physical trigger to score. The final round ends tracking. In manual mode a valid shot flashes the red LED for 120 ms. Pull the game key fully clear, then reinsert it to restore three rounds.
4. Tap T to stop or deflect the joystick for manual control. Tracking stays disabled until reselected. Missing or duplicate markers immediately request a hold. A single target can be reacquired while the camera remains live. A failed camera read or frame older than 150 ms disarms tracking. Press T to resume with a single marker in view. After 200 ms without commands the Nano independently disarms. Q or Esc exits. Disarm before moving a card by hand near the mechanism.

## Behavior

The controller sends ASCII CSV at 115200 baud with one line per event, e.g. V10,1150,SHOT,2. The controller owns the count, including the first READY, the 500 ms STATUS heartbeat and full RELOAD to three. REMOVED, EMPTY or FAULT prevents further scores until rearmed. After losing updates for three seconds the display switches to OFFLINE. Reconnect the controller and restart after an unplug or board reset.

A shot needs a one-step decrease and a fresh frame. Duplicate shot timestamps, backwards timestamps, missing frames, frame acquisition plus processing over 150 ms, and events lagging the estimated device timeline by over 350 ms do not score. Stale images are never reused. Valid shots with a blank frame count as misses. Duplicate marker 7 cards suppress scoring and consume the physical attempt. The 500 ms heartbeat reports TRACKING when active and STATUS in manual mode. It can recover from a lost reload or manual override message but never starts tracking by itself. Serial loss can discard legitimate scores. Timing uses local read time and the controller clock and cannot measure hidden camera buffering. The display is for a game, not a calibrated referee.

The offline tests include generated MJPEG video from the supplied SVG, replay, malformed and partial messages, blocked states, timeouts, clock rollover and stale frames. They do not exercise a webcam, physical controller, USB driver or window display. This is conventional ArUco marker detection with OpenCV DICT_4X4_50.

