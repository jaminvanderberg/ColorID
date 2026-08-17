"""Write ColorID face-corner attributes from per-face colors."""

from __future__ import annotations

import bmesh
import bpy

EXPORT_ATTR_NAME = "ColorID"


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


def write_face_colors(mesh: bpy.types.Mesh, face_colors) -> None:
    """Write RGBA per face index onto ColorID loops. face_colors[i] is face i's color."""
    bm = bmesh.new()
    bm.from_mesh(mesh)
    layer = _get_or_create_loop_color_layer(bm, EXPORT_ATTR_NAME)

    if len(face_colors) != len(bm.faces):
        bm.free()
        raise ValueError(
            f"face_colors length {len(face_colors)} != face count {len(bm.faces)}"
        )

    for face in bm.faces:
        rgba = face_colors[face.index]
        color = (
            float(rgba[0]),
            float(rgba[1]),
            float(rgba[2]),
            float(rgba[3]),
        )
        for loop in face.loops:
            loop[layer] = color

    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    set_active_export_attribute(mesh)
