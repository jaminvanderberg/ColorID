bl_info = {
    "name": "ColorID",
    "author": "ColorID",
    "version": (1, 0, 0),
    "blender": (4, 2, 0),
    "location": "View3D > Sidebar > ColorID",
    "description": "Paint face-corner Color ID attributes from a palette with separate display colors",
    "category": "Paint",
}

from . import operators
from . import panels
from . import properties


def register():
    properties.register()
    operators.register()
    panels.register()


def unregister():
    panels.unregister()
    operators.unregister()
    properties.unregister()


if __name__ == "__main__":
    register()
