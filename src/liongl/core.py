import glfw
from OpenGL.GL import *

from . import blackboard
from . import window


# ------------------------------------------------------------
# PUBLIC API
# ------------------------------------------------------------

def init():
    blackboard.raw["current"] = {}
    blackboard.raw["previous"] = {}
    blackboard.derived["current"] = {}
    blackboard.derived["previous"] = {}


def should_close():
    return window.should_close()


def begin_frame():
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
