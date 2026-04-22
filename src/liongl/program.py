from OpenGL.GL import *

NAME = "NAME"
SPEC = "SPEC"
BUNDLE = "BUNDLE"

_registry = []

# ------------------------------------------------------------
# SHADER HELPERS
# ------------------------------------------------------------

def _compile_shader(source, shader_type):
    sh = glCreateShader(shader_type)
    glShaderSource(sh, source)
    glCompileShader(sh)

    if not glGetShaderiv(sh, GL_COMPILE_STATUS):
        err = glGetShaderInfoLog(sh).decode("utf-8")
        raise RuntimeError(err)

    return sh


# ------------------------------------------------------------
# CREATE
# ------------------------------------------------------------

def create_program(spec):
    """
    spec = {
        "name": "basic",
        "attributes": {
            "vertex_shader": "...",
            "fragment_shader": "..."
        }
    }
    """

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
        "name": spec.get("name"),
        "spec": spec,
        "program": program,
    }

    _registry.append(bundle)
    return bundle

# ------------------------------------------------------------
# USE
# ------------------------------------------------------------

def use_program(obj, id_method=NAME):
    for bundle in _registry:
        if _match(bundle, obj, id_method):
            glUseProgram(bundle["program"])
            return True
    return False

# ------------------------------------------------------------
# DELETE
# ------------------------------------------------------------

def delete_program(obj, id_method=NAME):
    global _registry

    for i, bundle in enumerate(_registry):
        if _match(bundle, obj, id_method):
            glDeleteProgram(bundle["program"])
            _registry.pop(i)
            return True

    return False

# ------------------------------------------------------------
# MATCHING
# ------------------------------------------------------------

def _match(bundle, obj, id_method):
    if id_method == NAME:
        return bundle["name"] == obj
    elif id_method == SPEC:
        return bundle["spec"] == obj
    elif id_method == BUNDLE:
        return bundle == obj
    else:
        raise ValueError(f"Unknown id_method: {id_method}")

