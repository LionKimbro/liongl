from . import core
from . import program
from . import vao
from . import window

from .core import (
    DT,
    T,
    begin_frame,
    derived,
    end_frame,
    init,
    raw,
    raw_prev,
    should_close,
)

from .program import (
    create_program,
    delete_program,
    set_1f,
    set_1i,
    set_2f,
    set_3f,
    set_4f,
    use_program,
)

from .vao import (
    create_vao,
    delete_vao,
    use_vao,
)

from .window import (
    create_window,
    delete_window,
    get_framebuffer_size,
    key_pressed,
    poll_events,
    set_should_close,
    swap_buffers,
    use_window,
)
