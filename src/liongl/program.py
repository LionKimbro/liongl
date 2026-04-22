from OpenGL.GL import *


registry = {}
selected = None


# ------------------------------------------------------------
# SHADER HELPERS
# ------------------------------------------------------------

def _compile_shader(source, shader_type):
    shader = glCreateShader(shader_type)
    glShaderSource(shader, source)
    glCompileShader(shader)

    if not glGetShaderiv(shader, GL_COMPILE_STATUS):
        err = glGetShaderInfoLog(shader).decode("utf-8")
        raise RuntimeError(err)

    return shader


def _collect_uniforms(program, spec):
    uniforms = {}

    for key in spec.get("uniforms", []):
        uniforms[key] = glGetUniformLocation(program, key)

    return uniforms


# ------------------------------------------------------------
# CREATE
# ------------------------------------------------------------

def create_program(spec):
    """Create a shader program bundle and make it current."""

    vs_src = spec["attributes"]["vertex_shader"]
    fs_src = spec["attributes"]["fragment_shader"]

    vs = _compile_shader(vs_src, GL_VERTEX_SHADER)
    fs = _compile_shader(fs_src, GL_FRAGMENT_SHADER)

    program = glCreateProgram()
    glAttachShader(program, vs)
    glAttachShader(program, fs)
    glLinkProgram(program)

    if not glGetProgramiv(program, GL_LINK_STATUS):
        err = glGetProgramInfoLog(program).decode("utf-8")
        raise RuntimeError(err)

    glDeleteShader(vs)
    glDeleteShader(fs)

    bundle = {
        "name": spec["name"],
        "spec": spec,
        "program": program,
        "uniforms": _collect_uniforms(program, spec),
    }

    registry[bundle["name"]] = bundle
    use_program(bundle["name"])

    return bundle


# ------------------------------------------------------------
# USE
# ------------------------------------------------------------

def use_program(name):
    """Select a program by name."""

    global selected

    selected = registry[name]
    glUseProgram(selected["program"])

    return selected


# ------------------------------------------------------------
# SET UNIFORMS
# ------------------------------------------------------------

def set_1f(key, value):
    glUniform1f(selected["uniforms"][key], value)


def set_2f(key, value):
    glUniform2f(selected["uniforms"][key], value[0], value[1])


def set_3f(key, value):
    glUniform3f(selected["uniforms"][key], value[0], value[1], value[2])


def set_4f(key, value):
    glUniform4f(
        selected["uniforms"][key],
        value[0],
        value[1],
        value[2],
        value[3],
    )


def set_1i(key, value):
    glUniform1i(selected["uniforms"][key], value)


# ------------------------------------------------------------
# DELETE
# ------------------------------------------------------------

def delete_program(name):
    """Delete a program by name."""

    global selected

    bundle = registry.pop(name)

    if selected is bundle:
        selected = None
        glUseProgram(0)

    glDeleteProgram(bundle["program"])

    return True
