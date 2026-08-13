bl_info = {
    "name": "Addon Reloader",
    "author": "You",
    "version": (1, 0, 0),
    "blender": (4, 2, 0),
    "location": "Operator Search (F3)",
    "description": "Hot-reload an add-on without restarting Blender",
    "category": "Development",
}

import bpy
import sys
from bpy.props import StringProperty
from bpy.types import Operator


def reload_addon(module_name: str) -> None:
    module_name = module_name.strip()
    if not module_name:
        raise ValueError("Module name is empty")

    try:
        bpy.ops.preferences.addon_disable(module=module_name)
    except Exception:
        pass

    for name in list(sys.modules):
        if name == module_name or name.startswith(module_name + "."):
            del sys.modules[name]

    bpy.ops.preferences.addon_enable(module=module_name)
    print(f"Reloaded: {module_name}")


class ADDON_RELOADER_OT_reload(Operator):
    bl_idname = "addon_reloader.reload"
    bl_label = "Reload Add-on"
    bl_description = "Disable, purge cached modules, and re-enable an add-on"
    bl_options = {"REGISTER"}

    module_name: StringProperty(
        name="Module",
        description="Python module name of the add-on to reload",
        default="color_id",
    )

    def invoke(self, context, event):
        return context.window_manager.invoke_props_dialog(self)

    def execute(self, context):
        try:
            reload_addon(self.module_name)
        except Exception as exc:
            self.report({"ERROR"}, str(exc))
            return {"CANCELLED"}
        self.report({"INFO"}, f"Reloaded {self.module_name}")
        return {"FINISHED"}

def menu_func(self, context):
    self.layout.operator(ADDON_RELOADER_OT_reload.bl_idname)

def register():
    bpy.utils.register_class(ADDON_RELOADER_OT_reload)
    bpy.types.TOPBAR_MT_file_export.append(menu_func)


def unregister():
    bpy.types.TOPBAR_MT_file_export.remove(menu_func)
    bpy.utils.unregister_class(ADDON_RELOADER_OT_reload)
