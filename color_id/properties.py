"""Scene-level ColorID palette properties."""

from __future__ import annotations

import bpy
from bpy.props import (
    CollectionProperty,
    FloatVectorProperty,
    IntProperty,
    StringProperty,
)
from bpy.types import PropertyGroup, Scene


class ColorIDPaletteItem(PropertyGroup):
    name: StringProperty(
        name="Name",
        default="Color",
    )
    display_color: FloatVectorProperty(
        name="Display",
        subtype="COLOR",
        size=4,
        min=0.0,
        max=1.0,
        default=(0.8, 0.8, 0.8, 1.0),
    )
    export_color: FloatVectorProperty(
        name="Export",
        subtype="COLOR",
        size=4,
        min=0.0,
        max=1.0,
        default=(1.0, 0.0, 0.0, 1.0),
    )


class ColorIDSettings(PropertyGroup):
    palette: CollectionProperty(type=ColorIDPaletteItem)
    active_index: IntProperty(
        name="Active Color",
        default=0,
        min=0,
    )


CLASSES = (
    ColorIDPaletteItem,
    ColorIDSettings,
)


def register():
    for cls in CLASSES:
        bpy.utils.register_class(cls)
    Scene.color_id = bpy.props.PointerProperty(type=ColorIDSettings)


def unregister():
    del Scene.color_id
    for cls in reversed(CLASSES):
        bpy.utils.unregister_class(cls)
