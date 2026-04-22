import time
import ctypes

import glfw
from OpenGL.GL import *


# ------------------------------------------------------------
# CONFIG (editable before init)
# ------------------------------------------------------------

WINDOW_WIDTH = 800
WINDOW_HEIGHT = 600
WINDOW_TITLE = "lionsgl"

GL_VERSION_MAJOR = 3
GL_VERSION_MINOR = 3


# ------------------------------------------------------------
# DECLARED KEYS
# ------------------------------------------------------------

T = "time"
DT = "dt"


# ------------------------------------------------------------
# GLOBAL STATE
# ------------------------------------------------------------

window = None

raw = {T: 0.0}
raw_prev = {T: 0.0}
derived = {DT: 0.0}


# ------------------------------------------------------------
# PUBLIC API
# ------------------------------------------------------------

def init():
    global window, raw, raw_prev, derived

    if not glfw.init():
        raise RuntimeError("GLFW init failed")

    glfw.window_hint(glfw.CONTEXT_VERSION_MAJOR, GL_VERSION_MAJOR)
    glfw.window_hint(glfw.CONTEXT_VERSION_MINOR, GL_VERSION_MINOR)
    glfw.window_hint(glfw.OPENGL_PROFILE, glfw.OPENGL_CORE_PROFILE)

    window = glfw.create_window(WINDOW_WIDTH, WINDOW_HEIGHT, WINDOW_TITLE, None, None)
    if not window:
        glfw.terminate()
        raise RuntimeError("GLFW window failed")

    glfw.make_context_current(window)
    glfw.swap_interval(1)  # vsync: on

    now = time.time()
    raw[T] = now
    raw_prev[T] = now
    derived[DT] = 0.0


def should_close():
    return glfw.window_should_close(window)


def begin_frame():
    # --- RAW / RAW_PREV / DERIVED ---
    raw_prev[T] = raw[T]
    raw[T] = time.time()
    derived[DT] = raw[T] - raw_prev[T]

    # --- ESC to close ---
    if glfw.get_key(window, glfw.KEY_ESCAPE) == glfw.PRESS:
        glfw.set_window_should_close(window, True)

    # --- VIEWPORT ---
    w, h = glfw.get_framebuffer_size(window)
    glViewport(0, 0, w, h)

    # --- CLEAR ---
    glClearColor(0.0, 0.0, 0.0, 1.0)
    glClear(GL_COLOR_BUFFER_BIT)


def end_frame():
    glfw.swap_buffers(window)
    glfw.poll_events()


