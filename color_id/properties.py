"""Scene material→ColorID map and per-collection export material."""

from __future__ import annotations

import bpy
from bpy.props import (
    CollectionProperty,
    FloatVectorProperty,
    PointerProperty,
    StringProperty,
)
from bpy.types import Collection, PropertyGroup, Scene


class ColorIDMaterialMapItem(PropertyGroup):
    export_color: FloatVectorProperty(
        name="Export",
        subtype="COLOR",
        size=4,
        min=0.0,
        max=1.0,
        default=(1.0, 0.0, 0.0, 1.0),
    )


class ColorIDSettings(PropertyGroup):
    material_colors: CollectionProperty(type=ColorIDMaterialMapItem)


CLASSES = (
    ColorIDMaterialMapItem,
    ColorIDSettings,
)


def register():
    for cls in CLASSES:
        bpy.utils.register_class(cls)
    Scene.color_id = PointerProperty(type=ColorIDSettings)
    Collection.color_id_material = PointerProperty(
        name="ColorID Export Material",
        type=bpy.types.Material,
    )


def unregister():
    del Collection.color_id_material
    del Scene.color_id
    for cls in reversed(CLASSES):
        bpy.utils.unregister_class(cls)
