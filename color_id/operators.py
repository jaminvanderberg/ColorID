"""Substance ID Export operators."""

from __future__ import annotations

import bpy
from bpy.props import BoolProperty, StringProperty
from bpy.types import Operator

from . import export_copy


class COLORID_OT_generate_export(Operator):
    bl_idname = "color_id.generate_export"
    bl_label = "Generate Substance Export"
    bl_description = (
        "Duplicate selected meshes into an export collection with ColorID "
        "from material slots. Existing copies in that collection are replaced."
    )
    bl_options = {"REGISTER", "UNDO"}

    collection_name: StringProperty(
        name="Collection",
        description="Scene-root collection for export copies (created if missing)",
        default="Export",
    )
    remove_suffix: StringProperty(
        name="Remove Suffix",
        description="If the object name ends with this string, strip it before renaming",
        default="",
    )
    add_suffix: StringProperty(
        name="Add Suffix",
        description="Appended to the export object name (may be blank)",
        default=".Export",
    )
    disable_solidify: BoolProperty(
        name="Disable Solidify Modifiers",
        description="Mute Solidify modifiers on the copies (viewport and render)",
        default=True,
    )

    @classmethod
    def poll(cls, context):
        return any(obj.type == "MESH" for obj in context.selected_objects)

    def invoke(self, context, event):
        return context.window_manager.invoke_props_dialog(self, width=400)

    def draw(self, context):
        layout = self.layout
        layout.label(
            text="Existing copies in this collection will be replaced.",
            icon="ERROR",
        )
        layout.prop(self, "collection_name")
        layout.prop(self, "remove_suffix")
        layout.prop(self, "add_suffix")
        layout.prop(self, "disable_solidify")

    def execute(self, context):
        sources = [obj for obj in context.selected_objects if obj.type == "MESH"]
        if not sources:
            self.report({"ERROR"}, "No mesh objects selected")
            return {"CANCELLED"}

        if not self.collection_name.strip():
            self.report({"ERROR"}, "Collection name is empty")
            return {"CANCELLED"}

        created, errors = export_copy.generate_exports(
            context,
            sources,
            self.collection_name.strip(),
            self.remove_suffix,
            self.add_suffix,
            self.disable_solidify,
        )

        bpy.ops.object.select_all(action="DESELECT")
        for obj in created:
            obj.select_set(True)
        if created:
            context.view_layer.objects.active = created[-1]

        if errors:
            for message in errors:
                self.report({"WARNING"}, message)

        if created and errors:
            self.report(
                {"WARNING"},
                f"Created {len(created)}, failed {len(errors)}",
            )
            return {"FINISHED"}
        if created:
            self.report({"INFO"}, f"Created {len(created)} export object(s)")
            return {"FINISHED"}

        self.report({"ERROR"}, "Nothing created: " + "; ".join(errors))
        return {"CANCELLED"}


CLASSES = (COLORID_OT_generate_export,)


def menu_object(self, context):
    self.layout.operator(
        COLORID_OT_generate_export.bl_idname,
        text="Generate Substance Export…",
    )


def register():
    for cls in CLASSES:
        bpy.utils.register_class(cls)
    bpy.types.VIEW3D_MT_object.append(menu_object)


def unregister():
    bpy.types.VIEW3D_MT_object.remove(menu_object)
    for cls in reversed(CLASSES):
        bpy.utils.unregister_class(cls)
