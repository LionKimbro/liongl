import ctypes

import numpy as np
from OpenGL.GL import *


registry = {}
selected = None


# ------------------------------------------------------------
# TYPE TABLE
# ------------------------------------------------------------

TYPE_TABLE = {
    "2-D": {"size": 2, "type": GL_FLOAT},
    "3-D": {"size": 3, "type": GL_FLOAT},
}


# ------------------------------------------------------------
# CREATE
# ------------------------------------------------------------

def create_vao(spec):
    """Create a VAO bundle and make it current."""

    vao = glGenVertexArrays(1)
    glBindVertexArray(vao)

    vbos = []

    for attr in spec["attributes"]:
        data = np.array(attr["data"], dtype=np.float32)
        t = TYPE_TABLE[attr["kind"]]

        vbo = glGenBuffers(1)
        vbos.append(vbo)

        glBindBuffer(GL_ARRAY_BUFFER, vbo)
        glBufferData(GL_ARRAY_BUFFER, data.nbytes, data, GL_STATIC_DRAW)

        glVertexAttribPointer(
            attr["location"],
            t["size"],
            t["type"],
            GL_FALSE,
            t["size"] * 4,
            ctypes.c_void_p(0),
        )
        glEnableVertexAttribArray(attr["location"])

    glBindBuffer(GL_ARRAY_BUFFER, 0)
    glBindVertexArray(0)

    bundle = {
        "name": spec["name"],
        "spec": spec,
        "vao": vao,
        "vbos": vbos,
    }

    registry[bundle["name"]] = bundle
    use_vao(bundle["name"])

    return bundle


# ------------------------------------------------------------
# USE
# ------------------------------------------------------------

def use_vao(name):
    """Select a VAO by name."""

    global selected

    selected = registry[name]
    glBindVertexArray(selected["vao"])

    return selected


# ------------------------------------------------------------
# DELETE
# ------------------------------------------------------------

def delete_vao(name):
    """Delete a VAO by name."""

    global selected

    bundle = registry.pop(name)

    if selected is bundle:
        selected = None
        glBindVertexArray(0)

    glDeleteVertexArrays(1, [bundle["vao"]])

    if bundle["vbos"]:
        glDeleteBuffers(len(bundle["vbos"]), bundle["vbos"])

    return True
