def _read_addon_prefs(module_name):
    addon = bpy.context.preferences.addons.get(module_name)
    if addon is None or addon.preferences is None:
        return {}
    prefs = addon.preferences
    saved = {}
    for prop in prefs.bl_rna.properties:
        if prop.identifier == "rna_type" or prop.is_readonly:
            continue  # skips collections and pointers
        value = getattr(prefs, prop.identifier)
        if getattr(prop, "is_array", False):
            value = tuple(value)
        saved[prop.identifier] = value
    return saved

def _write_addon_prefs(module_name, saved):
    addon = bpy.context.preferences.addons.get(module_name)
    if addon is None or addon.preferences is None:
        return
    for key, value in saved.items():
        try:
            setattr(addon.preferences, key, value)
        except (AttributeError, TypeError, ValueError):
            pass  # property removed, renamed, or its enum value no longer exists


def reload_addon(module_name: str) -> None:
    module_name = module_name.strip()
    if not module_name:
        raise ValueError("Module name is empty")

    saved_prefs = _read_addon_prefs(module_name)

    try:
        bpy.ops.preferences.addon_disable(module=module_name)
    except Exception:
        pass

    for name in list(sys.modules):
        if name == module_name or name.startswith(module_name + "."):
            del sys.modules[name]

    bpy.ops.preferences.addon_enable(module=module_name)
    _write_addon_prefs(module_name, saved_prefs)
    print(f"Reloaded: {module_name}")
