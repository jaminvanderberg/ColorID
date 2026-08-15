"""Lazy creation and writing of ColorID / DisplayColor face-corner attributes."""

from __future__ import annotations

import bmesh
import bpy

EXPORT_ATTR_NAME = "ColorID"
DISPLAY_ATTR_NAME = "DisplayColor"

# Byte color attributes quantize to 1/255 per channel, and the sRGB round trip
# can amplify that to roughly 0.01 in the float values bmesh reports.
COLOR_MATCH_TOLERANCE = 0.02


def _get_or_create_loop_color_layer(bm: bmesh.types.BMesh, name: str):
    layer = bm.loops.layers.color.get(name)
    if layer is not None:
        return layer
    return bm.loops.layers.color.new(name)


def set_active_export_attribute(mesh: bpy.types.Mesh) -> bool:
    attr = mesh.color_attributes.get(EXPORT_ATTR_NAME)
    if attr is None:
        return False
    mesh.color_attributes.active_color = attr
    return True


def assign_colors_to_selected_faces(
    obj: bpy.types.Object,
    export_color,
    display_color,
) -> int:
    """Write colors to selected faces in Edit Mode. Returns face count painted."""
    if obj is None or obj.type != "MESH":
        raise ValueError("Active object must be a mesh")
    if obj.mode != "EDIT":
        raise ValueError("Object must be in Edit Mode")

    mesh = obj.data
    bm = bmesh.from_edit_mesh(mesh)

    export_layer = _get_or_create_loop_color_layer(bm, EXPORT_ATTR_NAME)
    display_layer = _get_or_create_loop_color_layer(bm, DISPLAY_ATTR_NAME)

    export_rgba = (
        float(export_color[0]),
        float(export_color[1]),
        float(export_color[2]),
        float(export_color[3]),
    )
    display_rgba = (
        float(display_color[0]),
        float(display_color[1]),
        float(display_color[2]),
        float(display_color[3]),
    )

    painted = 0
    for face in bm.faces:
        if not face.select:
            continue
        painted += 1
        for loop in face.loops:
            loop[export_layer] = export_rgba
            loop[display_layer] = display_rgba

    bmesh.update_edit_mesh(mesh, loop_triangles=False, destructive=False)

    export_attr = mesh.color_attributes.get(EXPORT_ATTR_NAME)
    if export_attr is not None:
        mesh.color_attributes.active_color = export_attr

    return painted


def _rgba_matches(value, target) -> bool:
    return all(
        abs(value[i] - target[i]) <= COLOR_MATCH_TOLERANCE for i in range(4)
    )


def select_faces_by_export_color(
    obj: bpy.types.Object,
    export_color,
) -> int:
    """Add faces whose ColorID matches export_color to the selection. Returns match count."""
    if obj is None or obj.type != "MESH":
        raise ValueError("Active object must be a mesh")
    if obj.mode != "EDIT":
        raise ValueError("Object must be in Edit Mode")

    mesh = obj.data
    bm = bmesh.from_edit_mesh(mesh)

    export_layer = bm.loops.layers.color.get(EXPORT_ATTR_NAME)
    if export_layer is None:
        raise ValueError(
            f"'{EXPORT_ATTR_NAME}' attribute does not exist yet — assign a color first"
        )

    target = tuple(float(c) for c in export_color)

    matched = 0
    for face in bm.faces:
        if face.hide:
            continue
        if all(_rgba_matches(loop[export_layer], target) for loop in face.loops):
            matched += 1
            face.select_set(True)

    bm.select_flush_mode()
    bmesh.update_edit_mesh(mesh, loop_triangles=False, destructive=False)

    return matched


def preview_display_in_viewport(context: bpy.types.Context) -> None:
    """Show DisplayColor in Solid shading Attribute mode when possible."""
    mesh = context.object.data if context.object and context.object.type == "MESH" else None
    if mesh is None:
        raise ValueError("Active object must be a mesh")

    display_attr = mesh.color_attributes.get(DISPLAY_ATTR_NAME)
    if display_attr is None:
        raise ValueError(
            f"'{DISPLAY_ATTR_NAME}' attribute does not exist yet — assign a color first"
        )

    mesh.color_attributes.active_color = display_attr

    for area in context.screen.areas:
        if area.type != "VIEW_3D":
            continue
        for space in area.spaces:
            if space.type != "VIEW_3D":
                continue
            shading = space.shading
            shading.type = "SOLID"
            shading.color_type = "ATTRIBUTE"
