import sys
import time
import serial
import pygame

# --- Serial setup ---
ser = serial.Serial("COM3", 115200, timeout=1)  # adjust COM port

# --- Button → Color map ---
BUTTON_COLORS = {
    0: (0, 255, 0),      # Green
    1: (255, 0, 0),      # Red
    2: (0, 0, 255),      # Blue
    3: (255, 255, 0),    # Yellow
    4: (255, 165, 0),    # Orange
    5: (255, 128, 0),    # Extra fret (RB)
}

DEADZONE = 0.05
WHAMMY_AXIS = 2  # adjust after testing whammy/tilt axis
active_frets = set()
current_mode = 0
current_color = (0, 0, 0)

# --- Hat tracking ---
strum_active = None  # None, 'up', 'down'

# --- Helper functions ---
def blend_colors(colors):
    if not colors: return (0, 0, 0)
    r = sum(c[0] for c in colors) // len(colors)
    g = sum(c[1] for c in colors) // len(colors)
    b = sum(c[2] for c in colors) // len(colors)
    return (r,g,b)

def send_color(color):
    global current_color
    if color != current_color:
        ser.write(f"{color[0]} {color[1]} {color[2]}\n".encode())
        current_color = color

def send_mode(mode):
    global current_mode
    if mode != current_mode:
        ser.write(f"MODE {mode}\n".encode())
        current_mode = mode
        print(f"[MODE] {mode}")

def send_strum(strum):
    if strum:
        ser.write(f"STRUM {strum.upper()}\n".encode())

# --- Initialize pygame ---
pygame.init()
pygame.joystick.init()
if pygame.joystick.get_count() == 0:
    print("No joystick found!")
    sys.exit(1)

js = pygame.joystick.Joystick(0)
js.init()
print(f"Using joystick: {js.get_name()}")
print(f"Buttons: {js.get_numbuttons()}, Axes: {js.get_numaxes()}, Hats: {js.get_numhats()}")

# --- Main loop ---
try:
    clock = pygame.time.Clock()
    while True:
        pygame.event.pump()

        # --- Read hat / strum ---
        if js.get_numhats() > 0:
            hat = js.get_hat(0)

            # Strum detection
            if hat[1] != 0:
                strum_active = 'up' if hat[1] == 1 else 'down'
            else:
                strum_active = None

            # D-Pad left/right for modes 0/1
            if hat[0] == -1:
                send_mode(0)  # LEFT
            elif hat[0] == 1:
                send_mode(1)  # RIGHT

        # --- Back / Start buttons for modes 2/3 ---
        if js.get_numbuttons() > 6:
            if js.get_button(6):  # BACK button
                send_mode(2)
            elif js.get_button(7):  # START button
                send_mode(3)

        # --- Send strum to ESP32 ---
        send_strum(strum_active)

        # --- Read buttons for frets ---
        for i in range(js.get_numbuttons()):
            if js.get_button(i):
                active_frets.add(i)
            else:
                active_frets.discard(i)

        # --- Read whammy / analog axis ---
        whammy_value = 0
        if WHAMMY_AXIS < js.get_numaxes():
            val = js.get_axis(WHAMMY_AXIS)
            if abs(val) > DEADZONE:
                whammy_value = int((val + 1) / 2 * 255)  # scale -1..1 -> 0..255

        # --- Calculate color with frets + whammy (filter Back/Start) ---
        fret_colors = [BUTTON_COLORS[b] for b in active_frets if b in BUTTON_COLORS]
        color = blend_colors(fret_colors)
        color = tuple(int(c * (0.3 + 0.7 * whammy_value / 255)) for c in color)
        send_color(color)

        clock.tick(250)  # 250Hz loop

except KeyboardInterrupt:
    send_color((0, 0, 0))
finally:
    ser.close()
    pygame.quit()
