import sys
import time
import pygame

# ---- Adjust this if your mapping differs after you test ----
# Typical Xbox 360 button indices in pygame (may vary by driver):
# A=0, B=1, X=2, Y=3, LB=4, RB=5, Back=6, Start=7, Guide=8
BUTTON_MAP = {
    0: "FRET_GREEN (A)",
    1: "FRET_RED (B)",
    2: "FRET_BLUE (X)",
    3: "FRET_YELLOW (Y)",
    4: "LB (often unused on GH guitars)",
    5: "FRET_ORANGE (RB)",
    6: "BACK",
    7: "START",
    8: "GUIDE",
    9: "L_STICK",
    10: "R_STICK",
}

# Many GH guitars report the STRUM BAR as the D-pad ("hat"):
# (0, +1) = UP (strum up), (0, -1) = DOWN (strum down)
HAT_MAP = {
    (0, 1): "STRUM_UP",
    (0, -1): "STRUM_DOWN",
    (1, 0): "DPAD_RIGHT",
    (-1, 0): "DPAD_LEFT",
    (0, 0): "DPAD_CENTER",
}

# Axes: whammy/tilt usually show up on one of the analog axes.
# We'll just print axis id + value and you can identify which one moves.
AXIS_NAMES = {
    0: "LX",
    1: "LY",
    2: "LT/RSX (varies)",
    3: "RX/RT/RSY (varies)",
    4: "RY (varies)",
    5: "MISC (varies)",
}

DEADZONE = 0.05  # ignore tiny jitter

def pick_joystick():
    """Pick the first joystick whose name suggests Xbox/Guitar, else index 0."""
    count = pygame.joystick.get_count()
    if count == 0:
        print("No joystick/gamepad found. Make sure the guitar is plugged in.")
        sys.exit(1)

    preferred_idx = 0
    preferred_score = -1
    keywords = ("xbox", "360", "guitar", "rock", "hero")

    for i in range(count):
        name = pygame.joystick.Joystick(i).get_name()
        score = sum(k in name.lower() for k in keywords)
        if score > preferred_score:
            preferred_idx = i
            preferred_score = score

    js = pygame.joystick.Joystick(preferred_idx)
    js.init()
    print(f"Using joystick #{preferred_idx}: {js.get_name()}")
    print(f"  Buttons: {js.get_numbuttons()}, Axes: {js.get_numaxes()}, Hats: {js.get_numhats()}")
    return js

def main():
    pygame.init()
    pygame.joystick.init()

    js = pick_joystick()
    print("Press frets, strum, move whammy/tilt. Ctrl+C to quit.")
    print("-" * 60)

    clock = pygame.time.Clock()

    try:
        while True:
            # Pump events so SDL updates state
            for event in pygame.event.get():
                if event.type == pygame.JOYBUTTONDOWN:
                    name = BUTTON_MAP.get(event.button, f"BUTTON_{event.button}")
                    print(f"[DOWN] {name}")
                elif event.type == pygame.JOYBUTTONUP:
                    name = BUTTON_MAP.get(event.button, f"BUTTON_{event.button}")
                    print(f"[UP]   {name}")
                elif event.type == pygame.JOYHATMOTION:
                    # Most GH guitars use hat 0 for D-pad/strum
                    hat = event.hat
                    value = event.value  # tuple (x, y)
                    label = HAT_MAP.get(value, f"HAT_{hat}{value}")
                    print(f"[HAT]  {label}")
                elif event.type == pygame.JOYAXISMOTION:
                    axis = event.axis
                    val = event.value
                    if abs(val) < DEADZONE:
                        continue
                    axis_name = AXIS_NAMES.get(axis, f"AXIS_{axis}")
                    #print(f"[AXIS] {axis_name}: {val:.3f}")
            # Limit loop; 250 Hz is responsive but not spammy
            clock.tick(250)
    except KeyboardInterrupt:
        pass
    finally:
        pygame.joystick.quit()
        pygame.quit()

if __name__ == "__main__":
    main()
