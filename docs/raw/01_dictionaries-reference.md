date: 2026-04-22


== liongl Dictionary Reference ==
date: 2026-04-22
tags: md

# liongl Dictionary Reference

This document outlines the dictionary forms currently used by `liongl`.

The package is still experimental. These structures describe the present
working shape, not a permanent public contract.


== Program Spec ==
date: 2026-04-22

A program spec declares shader source and the uniforms that should be looked
up after the program is linked.

Used by:

```python
liongl.program.create_program(spec)
```

Shape:

```python
{
    "name": "triangle",
    "attributes": {
        "vertex_shader": VERTEX_SHADER,
        "fragment_shader": FRAGMENT_SHADER,
    },
    "uniforms": ["offset"],
}
```

Fields:

- `name`: string key used to store and select the program.
- `attributes`: dictionary holding shader source strings.
- `attributes["vertex_shader"]`: GLSL vertex shader source.
- `attributes["fragment_shader"]`: GLSL fragment shader source.
- `uniforms`: optional list of uniform names to collect after linking.

Notes:

- `create_program()` always makes the created program current.
- Programs are selected later by name only.
- Uniform locations are collected once, during creation.


== Program Bundle ==
date: 2026-04-22

A program bundle is the runtime dictionary returned by `create_program()`.
It stores the OpenGL program handle beside its source spec and collected
uniform locations.

Shape:

```python
{
    "name": "triangle",
    "spec": program_spec,
    "program": 7,
    "uniforms": {
        "offset": 3,
    },
}
```

Fields:

- `name`: copied from the program spec.
- `spec`: original program spec dictionary.
- `program`: OpenGL program id returned by `glCreateProgram()`.
- `uniforms`: dictionary mapping uniform names to locations.

Notes:

- Uniform setter functions act on `program.selected`.
- For example, `set_2f("offset", (x, 0.0))` looks up
  `selected["uniforms"]["offset"]`.


== Program Registry ==
date: 2026-04-22

`liongl.program.registry` stores program bundles by name.

Shape:

```python
{
    "triangle": triangle_program_bundle,
}
```

Rules:

- Keys are program names.
- Values are program bundles.
- `use_program(name)` selects `registry[name]`.
- `delete_program(name)` removes `registry[name]` and deletes its OpenGL
  program.


== Selected Program ==
date: 2026-04-22

`liongl.program.selected` stores the current program bundle.

Shape:

```python
selected = triangle_program_bundle
```

Rules:

- `create_program(spec)` sets `selected` to the new bundle.
- `use_program(name)` sets `selected` to an existing bundle.
- `set_1f`, `set_2f`, `set_3f`, `set_4f`, and `set_1i` operate on
  `selected`.
- If the selected program is deleted, `selected` becomes `None` and OpenGL is
  told to use program `0`.


== VAO Spec ==
date: 2026-04-22

A VAO spec declares vertex attribute buffers.

Used by:

```python
liongl.vao.create_vao(spec)
```

Shape:

```python
{
    "name": "triangle",
    "attributes": [
        {
            "kind": "2-D",
            "location": 0,
            "data": [
                -0.6, -0.4,
                 0.6, -0.4,
                 0.0,  0.6,
            ],
        },
    ],
}
```

Fields:

- `name`: string key used to store and select the VAO.
- `attributes`: list of vertex attribute declarations.
- `attributes[].kind`: semantic attribute type. Current values are `"2-D"`
  and `"3-D"`.
- `attributes[].location`: shader attribute location.
- `attributes[].data`: flat list of numeric vertex data.

Notes:

- `create_vao()` always makes the created VAO current.
- VAOs are selected later by name only.
- Attribute `kind` is resolved through `TYPE_TABLE`.


== VAO Attribute Type Table ==
date: 2026-04-22

`liongl.vao.TYPE_TABLE` maps simple semantic kinds to OpenGL attribute
descriptions.

Shape:

```python
{
    "2-D": {"size": 2, "type": GL_FLOAT},
    "3-D": {"size": 3, "type": GL_FLOAT},
}
```

Fields:

- `size`: number of components per vertex.
- `type`: OpenGL scalar type for each component.


== VAO Bundle ==
date: 2026-04-22

A VAO bundle is the runtime dictionary returned by `create_vao()`.

Shape:

```python
{
    "name": "triangle",
    "spec": vao_spec,
    "vao": 4,
    "vbos": [5],
}
```

Fields:

- `name`: copied from the VAO spec.
- `spec`: original VAO spec dictionary.
- `vao`: OpenGL vertex array object id.
- `vbos`: list of OpenGL vertex buffer object ids owned by this VAO.


== VAO Registry ==
date: 2026-04-22

`liongl.vao.registry` stores VAO bundles by name.

Shape:

```python
{
    "triangle": triangle_vao_bundle,
}
```

Rules:

- Keys are VAO names.
- Values are VAO bundles.
- `use_vao(name)` selects `registry[name]`.
- `delete_vao(name)` removes `registry[name]` and deletes its OpenGL VAO and
  VBOs.


== Selected VAO ==
date: 2026-04-22

`liongl.vao.selected` stores the current VAO bundle.

Shape:

```python
selected = triangle_vao_bundle
```

Rules:

- `create_vao(spec)` sets `selected` to the new bundle.
- `use_vao(name)` sets `selected` to an existing bundle.
- If the selected VAO is deleted, `selected` becomes `None` and OpenGL is told
  to bind VAO `0`.


== Window Spec ==
date: 2026-04-22

A window spec declares the GLFW window that should be created.

Used by:

```python
liongl.window.create_window(spec)
```

Shape:

```python
{
    "name": "main",
    "width": 800,
    "height": 600,
    "title": "lionsgl",
}
```

Fields:

- `name`: string key used to store and select the window.
- `width`: window width in screen coordinates.
- `height`: window height in screen coordinates.
- `title`: window title string.

Notes:

- `create_window()` accepts `None` or a partial spec.
- Missing values are filled from `window.DEFAULT_WIDTH`,
  `window.DEFAULT_HEIGHT`, and `window.DEFAULT_TITLE`.
- `create_window()` always makes the created window current.
- Windows are selected later by name only.


== Window Bundle ==
date: 2026-04-22

A window bundle is the runtime dictionary returned by `create_window()`.
It stores the GLFW window handle beside its source spec.

Shape:

```python
{
    "name": "main",
    "spec": window_spec,
    "window": glfw_window_handle,
}
```

Fields:

- `name`: copied from the window spec, or `"main"` when omitted.
- `spec`: original window spec dictionary.
- `window`: GLFW window handle returned by `glfw.create_window()`.

Notes:

- `use_window(name)` makes the GLFW context current for that window.
- `use_window(name)` also enables vsync with `glfw.swap_interval(1)`.


== Window Registry ==
date: 2026-04-22

`liongl.window.registry` stores window bundles by name.

Shape:

```python
{
    "main": main_window_bundle,
}
```

Rules:

- Keys are window names.
- Values are window bundles.
- `use_window(name)` selects `registry[name]`.
- `delete_window(name)` removes `registry[name]` and destroys its GLFW window.
- When the last window is deleted, GLFW is terminated.


== Selected Window ==
date: 2026-04-22

`liongl.window.selected` stores the current window bundle.

Shape:

```python
selected = main_window_bundle
```

Rules:

- `create_window(spec)` sets `selected` to the new bundle.
- `use_window(name)` sets `selected` to an existing bundle.
- `window.should_close()`, `window.set_should_close()`,
  `window.get_framebuffer_size()`, `window.swap_buffers()`,
  `window.poll_events()`, and `window.key_pressed()` operate on `selected`.
- If the selected window is deleted, `selected` becomes `None`.


== Current Pattern ==
date: 2026-04-22

The current dictionary pattern is:

```text
spec -> create_* -> bundle -> registry[name] -> selected
```

In words:

- A spec declares what should exist.
- `create_*` creates or uploads resources.
- A bundle stores runtime handles with the original spec.
- The registry stores bundles by name.
- The selected global points at the current bundle.
- Later operations act on selected state unless they are explicitly selecting
  or deleting by name.
