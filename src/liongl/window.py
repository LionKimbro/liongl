import glfw


registry = {}
selected = None


# ------------------------------------------------------------
# CONFIG
# ------------------------------------------------------------

DEFAULT_WIDTH = 800
DEFAULT_HEIGHT = 600
DEFAULT_TITLE = "liongl"

GL_VERSION_MAJOR = 3
GL_VERSION_MINOR = 3


# ------------------------------------------------------------
# CREATE
# ------------------------------------------------------------

def create_window(spec=None):
    """Create a GLFW window bundle and make it current."""

    if spec is None:
        spec = {}

    if not glfw.init():
        raise RuntimeError("GLFW init failed")

    glfw.window_hint(glfw.CONTEXT_VERSION_MAJOR, GL_VERSION_MAJOR)
    glfw.window_hint(glfw.CONTEXT_VERSION_MINOR, GL_VERSION_MINOR)
    glfw.window_hint(glfw.OPENGL_PROFILE, glfw.OPENGL_CORE_PROFILE)

    handle = glfw.create_window(
        spec.get("width", DEFAULT_WIDTH),
        spec.get("height", DEFAULT_HEIGHT),
        spec.get("title", DEFAULT_TITLE),
        None,
        None,
    )

    if not handle:
        glfw.terminate()
        raise RuntimeError("GLFW window failed")

    bundle = {
        "name": spec.get("name", "main"),
        "spec": spec,
        "window": handle,
    }

    registry[bundle["name"]] = bundle
    use_window(bundle["name"])

    return bundle


# ------------------------------------------------------------
# USE
# ------------------------------------------------------------

def use_window(name):
    """Select a window by name."""

    global selected

    selected = registry[name]
    glfw.make_context_current(selected["window"])
    glfw.swap_interval(1)

    return selected


# ------------------------------------------------------------
# OPERATIONS
# ------------------------------------------------------------

def should_close():
    return glfw.window_should_close(selected["window"])


def set_should_close(value=True):
    glfw.set_window_should_close(selected["window"], value)


def get_framebuffer_size():
    return glfw.get_framebuffer_size(selected["window"])


def swap_buffers():
    glfw.swap_buffers(selected["window"])


def poll_events():
    glfw.poll_events()


def key_pressed(key):
    return glfw.get_key(selected["window"], key) == glfw.PRESS


def key_down(key):
    return glfw.get_key(selected["window"], key) == glfw.PRESS


def mouse_button_down(button):
    return glfw.get_mouse_button(selected["window"], button) == glfw.PRESS


def get_cursor_pos():
    return glfw.get_cursor_pos(selected["window"])


# ------------------------------------------------------------
# DELETE
# ------------------------------------------------------------

def delete_window(name):
    """Destroy a window by name."""

    global selected

    bundle = registry.pop(name)

    if selected is bundle:
        selected = None

    glfw.destroy_window(bundle["window"])

    if not registry:
        glfw.terminate()

    return True
