"""ColorID operators."""

from __future__ import annotations

import bpy
from bpy.types import Operator

from . import attributes
from . import palette_colors


def _settings(context):
    return context.scene.color_id


def _active_item(context):
    settings = _settings(context)
    if not settings.palette:
        return None
    index = settings.active_index
    if index < 0 or index >= len(settings.palette):
        return None
    return settings.palette[index]


class COLORID_OT_palette_add(Operator):
    bl_idname = "color_id.palette_add"
    bl_label = "Add Color"
    bl_description = "Add a palette color with a spaced export ID color"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        settings = _settings(context)
        existing = [tuple(item.export_color) for item in settings.palette]
        item = settings.palette.add()
        index = len(settings.palette) - 1
        item.name = f"Color {index + 1}"
        item.display_color = palette_colors.default_display_color(index)
        item.export_color = palette_colors.next_export_color(existing)
        settings.active_index = index
        return {"FINISHED"}


class COLORID_OT_palette_remove(Operator):
    bl_idname = "color_id.palette_remove"
    bl_label = "Remove Color"
    bl_description = "Remove the active palette color"
    bl_options = {"REGISTER", "UNDO"}

    @classmethod
    def poll(cls, context):
        return bool(_settings(context).palette)

    def execute(self, context):
        settings = _settings(context)
        index = settings.active_index
        if index < 0 or index >= len(settings.palette):
            return {"CANCELLED"}
        settings.palette.remove(index)
        settings.active_index = min(index, max(len(settings.palette) - 1, 0))
        return {"FINISHED"}


class COLORID_OT_palette_select(Operator):
    bl_idname = "color_id.palette_select"
    bl_label = "Select Palette Color"
    bl_description = "Make this palette entry active"
    bl_options = {"REGISTER", "UNDO"}

    index: bpy.props.IntProperty()

    def execute(self, context):
        settings = _settings(context)
        if self.index < 0 or self.index >= len(settings.palette):
            return {"CANCELLED"}
        settings.active_index = self.index
        return {"FINISHED"}


class COLORID_OT_assign_faces(Operator):
    bl_idname = "color_id.assign_faces"
    bl_label = "Assign to Faces"
    bl_description = (
        "Assign the active palette color to selected faces "
        "(writes ColorID + DisplayColor)"
    )
    bl_options = {"REGISTER", "UNDO"}

    @classmethod
    def poll(cls, context):
        obj = context.object
        return (
            obj is not None
            and obj.type == "MESH"
            and context.mode == "EDIT_MESH"
            and bool(_settings(context).palette)
        )

    def execute(self, context):
        item = _active_item(context)
        if item is None:
            self.report({"ERROR"}, "No active palette color")
            return {"CANCELLED"}

        try:
            painted = attributes.assign_colors_to_selected_faces(
                context.object,
                item.export_color,
                item.display_color,
            )
        except Exception as exc:
            self.report({"ERROR"}, str(exc))
            return {"CANCELLED"}

        if painted == 0:
            self.report({"WARNING"}, "No faces selected")
            return {"CANCELLED"}

        self.report({"INFO"}, f"Assigned to {painted} face(s)")
        return {"FINISHED"}


class COLORID_OT_select_faces(Operator):
    bl_idname = "color_id.select_faces"
    bl_label = "Select Faces"
    bl_description = (
        "Add every face whose ColorID matches the active palette color "
        "to the current selection"
    )
    bl_options = {"REGISTER", "UNDO"}

    @classmethod
    def poll(cls, context):
        obj = context.object
        return (
            obj is not None
            and obj.type == "MESH"
            and context.mode == "EDIT_MESH"
            and bool(_settings(context).palette)
        )

    def execute(self, context):
        item = _active_item(context)
        if item is None:
            self.report({"ERROR"}, "No active palette color")
            return {"CANCELLED"}

        context.tool_settings.mesh_select_mode = (False, False, True)

        try:
            matched = attributes.select_faces_by_export_color(
                context.object,
                item.export_color,
            )
        except Exception as exc:
            self.report({"ERROR"}, str(exc))
            return {"CANCELLED"}

        if matched == 0:
            self.report({"WARNING"}, f"No faces assigned to '{item.name}'")
            return {"FINISHED"}

        self.report({"INFO"}, f"Selected {matched} face(s)")
        return {"FINISHED"}


class COLORID_OT_preview_display(Operator):
    bl_idname = "color_id.preview_display"
    bl_label = "Preview Display Colors"
    bl_description = (
        "Solid viewport Attribute shading using DisplayColor "
        "(switch back with Prepare for Export before exporting)"
    )
    bl_options = {"REGISTER", "UNDO"}

    @classmethod
    def poll(cls, context):
        obj = context.object
        return obj is not None and obj.type == "MESH"

    def execute(self, context):
        try:
            attributes.preview_display_in_viewport(context)
        except Exception as exc:
            self.report({"ERROR"}, str(exc))
            return {"CANCELLED"}
        self.report({"INFO"}, "Viewport showing DisplayColor")
        return {"FINISHED"}


class COLORID_OT_prepare_export(Operator):
    bl_idname = "color_id.prepare_export"
    bl_label = "Prepare for Export"
    bl_description = "Set the active color attribute to ColorID for Substance"
    bl_options = {"REGISTER", "UNDO"}

    @classmethod
    def poll(cls, context):
        obj = context.object
        return obj is not None and obj.type == "MESH"

    def execute(self, context):
        mesh = context.object.data
        if not attributes.set_active_export_attribute(mesh):
            self.report({"ERROR"}, f"'{attributes.EXPORT_ATTR_NAME}' attribute not found — assign a color first")
            return {"CANCELLED"}
        self.report({"INFO"}, f"Active color attribute set to {attributes.EXPORT_ATTR_NAME}")
        return {"FINISHED"}


CLASSES = (
    COLORID_OT_palette_add,
    COLORID_OT_palette_remove,
    COLORID_OT_palette_select,
    COLORID_OT_assign_faces,
    COLORID_OT_select_faces,
    COLORID_OT_preview_display,
    COLORID_OT_prepare_export,
)


def register():
    for cls in CLASSES:
        bpy.utils.register_class(cls)


def unregister():
    for cls in reversed(CLASSES):
        bpy.utils.unregister_class(cls)
