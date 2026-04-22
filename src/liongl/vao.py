import ctypes
import numpy as np
from OpenGL.GL import *


_registry = []

NAME = "NAME"
SPEC = "SPEC"
BUNDLE = "BUNDLE"

# ------------------------------------------------------------
# TYPE TABLE
# ------------------------------------------------------------
# Maps semantic "kind" → OpenGL attribute description

TYPE_TABLE = {
    "2-D": {"size": 2, "type": GL_FLOAT},
    "3-D": {"size": 3, "type": GL_FLOAT},
}


# ------------------------------------------------------------
# CREATE VAO FROM DECLARATIVE SPEC
# ------------------------------------------------------------

# vao.py

_registry = []

def create_vao(spec):
    """create a VAO according to the supplied spec

    spec = {
        "name": "triangle",
        "attributes": [
            {
                "kind": "2-D",
                "location": 0,
                "data": [-0.6, -0.4, 0.6, -0.4, 0.0, 0.6],
            }
        ]
    }

    Returns: bundle (dict)
    
    bundle = {
        "name": spec.get("name"),
        "spec": spec,
        "vao": vao,
        "vbos": vbos,
    }
    """

    # ------------------------------------------------------------
    # CREATE A VERTEX ARRAY OBJECT (VAO)
    # ------------------------------------------------------------
    # glGenVertexArrays(n):  -- "Generate Vertex Array Object"
    #   - Asks OpenGL to create 'n' VAO identifiers (names/handles).
    #   - Returns one ID if n == 1, or a list/array of IDs if n > 1.
    #   - The ID is an integer handle.
    #
    # What this does:
    #   - Reserves a VAO "slot" inside the GPU driver.
    #   - DOES NOT allocate vertex data.
    #   - DOES NOT configure anything yet.
    #   - Just gives you a handle you will configure later.
    #
    # Why you need it:
    #   - The VAO will later store how vertex data is interpreted
    #     (which buffers, attribute layout, etc.).
    #
    vao = glGenVertexArrays(1)
    glBindVertexArray(vao)

    vbos = []

    for attr in spec["attributes"]:
        data = np.array(attr["data"], dtype=np.float32)

        vbo = glGenBuffers(1)
        vbos.append(vbo)

        # ------------------------------------------------------------
        # BIND THE VBO AS THE CURRENT ARRAY BUFFER
        # ------------------------------------------------------------
        # glBindBuffer(target, buffer):
        #   target = GL_ARRAY_BUFFER → “this buffer will hold vertex attribute data”
        #   buffer = vbo            → the buffer ID you created earlier
        #
        # What this does:
        #   - Tells OpenGL: “from now on, operations on GL_ARRAY_BUFFER refer to this VBO”
        #   - Makes this VBO the active destination for data upload and attribute setup
        #
        # Q: Why do you have to target GL_ARRAY_BUFFER explicitly?
        # A: Because there are other slots that buffers can be bound
        #    to.  For example, GL_ELEMENT_ARRAY_BUFFER, for index
        #    data, for indexed drawing.  This is specifically for the
        #    array buffer.
        glBindBuffer(GL_ARRAY_BUFFER, vbo)
        
        # ------------------------------------------------------------
        # UPLOAD DATA INTO THE VBO (ALLOCATE + FILL)
        # ------------------------------------------------------------
        # glBufferData(target, size_in_bytes, data, usage):
        #
        #   target = GL_ARRAY_BUFFER → same binding point as above
        #   size   = vertices.nbytes → how many bytes to allocate
        #   data   = vertices        → the actual data to copy into GPU memory
        #   usage  = GL_STATIC_DRAW  → hint: data will not change often
        #
        # What this does:
        #   - Allocates GPU memory for this buffer
        #   - Copies your NumPy array into that memory
        #
        # Important:
        #   - This is the moment the VBO actually gets its contents
        #
        glBufferData(GL_ARRAY_BUFFER, data.nbytes, data, GL_STATIC_DRAW)

        t = TYPE_TABLE[attr["kind"]]

        # ------------------------------------------------------------
        # DESCRIBE HOW TO INTERPRET THE VERTEX DATA
        # ------------------------------------------------------------
        # glVertexAttribPointer(index, size, type, normalized, stride, offset):
        #
        #   index      = 0          → which attribute slot (matches shader: layout(location = 0))
        #   size       = 2          → number of components per vertex (vec2 → x, y)
        #   type       = GL_FLOAT   → each component is a float
        #   normalized = GL_FALSE   → do not normalize values
        #   stride     = 2 * 4      → byte distance between vertices (2 floats * 4 bytes each)
        #   offset     = 0          → where the first vertex starts in the buffer
        #
        # What this does:
        #   - Tells OpenGL how to read the VBO when feeding the vertex shader
        #   - This configuration is stored INSIDE the currently bound VAO
        #
        # Mental model:
        #   “When using attribute 0, read 2 floats at a time from this buffer”
        #
        glVertexAttribPointer(
            attr["location"],
            t["size"],
            t["type"],
            GL_FALSE,
            t["size"] * 4,
            ctypes.c_void_p(0)
        )
        
        # ------------------------------------------------------------
        # ENABLE THE ATTRIBUTE
        # ------------------------------------------------------------
        # glEnableVertexAttribArray(index):
        #
        #   index = 0 → enable the attribute we just described
        #
        # What this does:
        #   - Turns on this attribute so it will actually be used during drawing
        #   - Without this call, the attribute is ignored
        #
        # Stored in VAO:
        #   - The “enabled/disabled” state is also remembered by the VAO
        #
        glEnableVertexAttribArray(attr["location"])

    glBindBuffer(GL_ARRAY_BUFFER, 0)
    glBindVertexArray(0)

    bundle = {
        "name": spec.get("name"),
        "spec": spec,
        "vao": vao,
        "vbos": vbos,
    }

    _registry.append(bundle)
    return bundle


def delete_vao(obj, id_method=NAME):
    """
    Delete a VAO bundle from the registry.

    Parameters:
        obj:
            if id_method == NAME → a string (bundle["name"])
            if id_method == SPEC → a spec dict (bundle["spec"])
            if id_method == BUNDLE → a bundle dict (bundle)

        id_method:
            NAME → match bundle["name"]
            DICT → match bundle["spec"]
            BUNDLE → match: is bundle (same dictionary)
    """

    global _registry

    for i, bundle in enumerate(_registry):
        match = False

        if id_method == NAME:
            match = (bundle["name"] == obj)

        elif id_method == SPEC:
            match = (bundle["spec"] == obj)

        elif id_method == BUNDLE:
            match = (bundle is obj)

        else:
            raise ValueError(f"Unknown id_method: {id_method}")

        if match:
            # --- delete GPU resources ---
            glDeleteVertexArrays(1, [bundle["vao"]])
            if bundle["vbos"]:
                glDeleteBuffers(len(bundle["vbos"]), bundle["vbos"])

            # --- remove from registry ---
            _registry.pop(i)

            return True

    return False
