import time

import glfw
from OpenGL.GL import *

from . import window


# ------------------------------------------------------------
# DECLARED KEYS
# ------------------------------------------------------------

T = "time"
DT = "dt"


# ------------------------------------------------------------
# GLOBAL STATE
# ------------------------------------------------------------

raw = {T: 0.0}
raw_prev = {T: 0.0}
derived = {DT: 0.0}


# ------------------------------------------------------------
# PUBLIC API
# ------------------------------------------------------------

def init():
    now = time.time()
    raw[T] = now
    raw_prev[T] = now
    derived[DT] = 0.0


def should_close():
    return window.should_close()


def begin_frame():
    # --- RAW / RAW_PREV / DERIVED ---
    raw_prev[T] = raw[T]
    raw[T] = time.time()
    derived[DT] = raw[T] - raw_prev[T]

    # --- ESC to close ---
    if window.key_pressed(glfw.KEY_ESCAPE):
        window.set_should_close(True)

    # --- VIEWPORT ---
    w, h = window.get_framebuffer_size()
    glViewport(0, 0, w, h)

    # --- CLEAR ---
    glClearColor(0.0, 0.0, 0.0, 1.0)
    glClear(GL_COLOR_BUFFER_BIT)


def end_frame():
    window.swap_buffers()
    window.poll_events()

