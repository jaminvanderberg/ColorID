"""ColorID N-panel UI."""

from __future__ import annotations

import bpy
from bpy.types import Panel, UIList


class COLORID_UL_palette(UIList):
    bl_idname = "COLORID_UL_palette"

    def draw_item(self, context, layout, data, item, icon, active_data, active_propname, index):
        row = layout.row(align=True)
        row.prop(item, "name", text="", emboss=False)
        for color_prop in ("display_color", "export_color"):
            swatch = row.row(align=True)
            swatch.ui_units_x = 2.0
            swatch.prop(item, color_prop, text="", emboss=True)


class COLORID_PT_main(Panel):
    bl_label = "ColorID"
    bl_idname = "COLORID_PT_main"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "ColorID"

    def draw(self, context):
        layout = self.layout
        settings = context.scene.color_id

        row = layout.row()
        row.template_list(
            "COLORID_UL_palette",
            "",
            settings,
            "palette",
            settings,
            "active_index",
            rows=4,
        )

        col = row.column(align=True)
        col.operator("color_id.palette_add", icon="ADD", text="")
        col.operator("color_id.palette_remove", icon="REMOVE", text="")

        if settings.palette and 0 <= settings.active_index < len(settings.palette):
            item = settings.palette[settings.active_index]
            box = layout.box()
            box.prop(item, "name")
            split = box.split(factor=0.5)
            split.prop(item, "display_color", text="Display")
            split.prop(item, "export_color", text="Export")

        layout.separator()
        col = layout.column(align=True)
        col.operator("color_id.assign_faces", icon="BRUSH_DATA")
        col.operator("color_id.select_faces", icon="RESTRICT_SELECT_OFF")

        layout.separator()
        col = layout.column(align=True)
        col.operator("color_id.preview_display", icon="HIDE_OFF")
        col.operator("color_id.prepare_export", icon="EXPORT")

        layout.separator()
        col = layout.column()
        col.scale_y = 0.85
        col.label(text="Substance reads ColorID", icon="INFO")
        col.label(text="not DisplayColor")


CLASSES = (
    COLORID_UL_palette,
    COLORID_PT_main,
)


def register():
    for cls in CLASSES:
        bpy.utils.register_class(cls)


def unregister():
    for cls in reversed(CLASSES):
        bpy.utils.unregister_class(cls)
