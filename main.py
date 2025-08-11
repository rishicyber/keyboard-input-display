import tkinter as tk
from pynput import keyboard
import time
import threading

# ===== SETTINGS =====
FADE_DELAY = 2
MAX_KEYS = 5
BOX_COLOR = "#333333"
TEXT_COLOR = "white"
BOX_PADDING_X = 15
BOX_PADDING_Y = 8
ROUND_RADIUS = 12
FONT = ("Consolas", 18, "bold")
WINDOW_X = 100
WINDOW_Y = 100
# ====================

keys_pressed = []
lock = threading.Lock()

# Create transparent overlay
root = tk.Tk()
root.attributes('-topmost', True)
root.overrideredirect(True)  # No border
root.geometry(f"+{WINDOW_X}+{WINDOW_Y}")
root.configure(bg='magenta')  # Transparent background key color
root.wm_attributes('-transparentcolor', 'magenta')  # Make magenta fully transparent

canvas = tk.Canvas(root, bg='magenta', highlightthickness=0)
canvas.pack()

def draw_rounded_rectangle(x1, y1, x2, y2, radius, **kwargs):
    points = [
        x1+radius, y1,
        x2-radius, y1,
        x2, y1,
        x2, y1+radius,
        x2, y2-radius,
        x2, y2,
        x2-radius, y2,
        x1+radius, y2,
        x1, y2,
        x1, y2-radius,
        x1, y1+radius,
        x1, y1
    ]
    return canvas.create_polygon(points, smooth=True, **kwargs)

def update_display():
    canvas.delete("all")
    now = time.time()
    with lock:
        # Remove old keys
        active_keys = [(k, t) for k, t in keys_pressed if now - t < FADE_DELAY]
        keys_pressed[:] = active_keys

        x_offset = 0
        for key, t in active_keys:
            # Measure text size
            text_id = canvas.create_text(0, 0, text=key, font=FONT, fill=TEXT_COLOR, anchor="nw")
            bbox = canvas.bbox(text_id)
            width = bbox[2] - bbox[0] + BOX_PADDING_X*2
            height = bbox[3] - bbox[1] + BOX_PADDING_Y*2
            canvas.delete(text_id)

            # Draw rounded box
            draw_rounded_rectangle(x_offset, 0, x_offset + width, height, ROUND_RADIUS, fill=BOX_COLOR, outline="")
            # Draw text
            canvas.create_text(x_offset + BOX_PADDING_X, BOX_PADDING_Y, text=key, font=FONT, fill=TEXT_COLOR, anchor="nw")

            x_offset += width + 10

    root.after(50, update_display)

def normalize_key(key):
    try:
        return key.char.upper()
    except AttributeError:
        return str(key).replace("Key.", "").upper()

def on_press(key):
    k = normalize_key(key)
    with lock:
        keys_pressed.append((k, time.time()))
        if len(keys_pressed) > MAX_KEYS:
            keys_pressed.pop(0)

listener = keyboard.Listener(on_press=on_press)
listener.start()

update_display()
root.mainloop()
