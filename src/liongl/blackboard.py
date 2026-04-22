import glfw

from . import window


raw = {
    "current": {},
    "previous": {},
}

derived = {
    "current": {},
    "previous": {},
}

raw_fact_producers = {}
tokenizers = {}


# ------------------------------------------------------------
# RAW FACTS
# ------------------------------------------------------------

def register_raw_fact(key, fn):
    raw_fact_producers[key] = fn


def register_basic_raw_facts():
    register_raw_fact("time", _read_time)
    register_raw_fact("window_width", _read_window_width)
    register_raw_fact("window_height", _read_window_height)
    register_raw_fact("pointer_x", _read_pointer_x)
    register_raw_fact("pointer_y", _read_pointer_y)
    register_raw_fact("mouse_left_down", _read_mouse_left_down)
    register_raw_fact("escape_down", _read_escape_down)


def update_raw():
    raw["previous"] = dict(raw["current"])
    raw["current"] = {}

    for key, fn in raw_fact_producers.items():
        raw["current"][key] = fn()


# ------------------------------------------------------------
# TOKENIZERS
# ------------------------------------------------------------

def register_tokenizer(name, fn):
    tokenizers[name] = {
        "name": name,
        "fn": fn,
        "data": {},
        "active": True,
    }


def add_basic_tokenizers():
    register_tokenizer("time", tokenize_time)
    register_tokenizer("pointer-motion", tokenize_pointer_motion)
    register_tokenizer("mouse-left", tokenize_mouse_left)
    register_tokenizer("mouse-left-click", tokenize_mouse_left_click)
    register_tokenizer("escape", tokenize_escape)


def run_tokenizers():
    derived["previous"] = dict(derived["current"])
    derived["current"] = {}

    for tokenizer in tokenizers.values():
        if tokenizer["active"]:
            tokenizer["fn"](tokenizer["data"])


def tokenize_time(data):
    current = raw["current"]
    previous = raw["previous"]

    time = current["time"]
    prev_time = previous.get("time", time)

    derived["current"]["dt"] = time - prev_time


def tokenize_pointer_motion(data):
    current = raw["current"]
    previous = raw["previous"]

    x = current["pointer_x"]
    y = current["pointer_y"]
    prev_x = previous.get("pointer_x", x)
    prev_y = previous.get("pointer_y", y)

    dx = x - prev_x
    dy = y - prev_y

    derived["current"]["pointer_dx"] = dx
    derived["current"]["pointer_dy"] = dy
    derived["current"]["pointer_moving"] = (dx != 0.0 or dy != 0.0)


def tokenize_mouse_left(data):
    current = raw["current"]
    previous = raw["previous"]

    down = current["mouse_left_down"]
    was_down = previous.get("mouse_left_down", down)

    derived["current"]["mouse_left_pressed"] = down and not was_down
    derived["current"]["mouse_left_released"] = was_down and not down


def tokenize_mouse_left_click(data):
    current = raw["current"]
    facts = derived["current"]

    facts["mouse_left_clicked"] = False
    facts["mouse_left_double_clicked"] = False

    if facts["mouse_left_pressed"]:
        data["press_time"] = current["time"]
        data["press_x"] = current["pointer_x"]
        data["press_y"] = current["pointer_y"]

    if not facts["mouse_left_released"]:
        return

    press_time = data.get("press_time")
    if press_time is None:
        return

    click_seconds = current["time"] - press_time
    dx = current["pointer_x"] - data["press_x"]
    dy = current["pointer_y"] - data["press_y"]

    data["press_time"] = None

    if click_seconds > 0.2:
        return

    if (dx * dx + dy * dy) > 36:
        return

    facts["mouse_left_clicked"] = True

    last_click_time = data.get("last_click_time")
    last_click_x = data.get("last_click_x")
    last_click_y = data.get("last_click_y")

    if last_click_time is not None:
        dt = current["time"] - last_click_time
        ddx = current["pointer_x"] - last_click_x
        ddy = current["pointer_y"] - last_click_y

        if dt <= 0.35 and (ddx * ddx + ddy * ddy) <= 36:
            facts["mouse_left_double_clicked"] = True
            data["last_click_time"] = None
            return

    data["last_click_time"] = current["time"]
    data["last_click_x"] = current["pointer_x"]
    data["last_click_y"] = current["pointer_y"]


def tokenize_escape(data):
    current = raw["current"]
    previous = raw["previous"]

    down = current["escape_down"]
    was_down = previous.get("escape_down", down)

    derived["current"]["escape_pressed"] = down and not was_down


# ------------------------------------------------------------
# BASIC RAW PRODUCERS
# ------------------------------------------------------------

def _read_time():
    return glfw.get_time()


def _read_window_width():
    width, height = window.get_framebuffer_size()
    return width


def _read_window_height():
    width, height = window.get_framebuffer_size()
    return height


def _read_pointer_x():
    x, y = window.get_cursor_pos()
    return x


def _read_pointer_y():
    x, y = window.get_cursor_pos()
    return y


def _read_mouse_left_down():
    return window.mouse_button_down(glfw.MOUSE_BUTTON_LEFT)


def _read_escape_down():
    return window.key_down(glfw.KEY_ESCAPE)
