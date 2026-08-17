bl_info = {
    "name": "Substance ID Export",
    "author": "ColorID",
    "version": (2, 0, 0),
    "blender": (4, 2, 0),
    "location": "Object > Generate Substance Export",
    "description": (
        "Duplicate selected meshes into an export collection with ColorID "
        "from material slots for Substance Painter"
    ),
    "category": "Import-Export",
}

from . import operators
from . import properties


def register():
    properties.register()
    operators.register()


def unregister():
    operators.unregister()
    properties.unregister()


if __name__ == "__main__":
    register()
