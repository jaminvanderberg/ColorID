"""Duplicate meshes into an export collection with ColorID from source materials."""

from __future__ import annotations

import bpy

from . import attributes
from . import palette_colors

PROP_EXPORT = "color_id_export"
PROP_SOURCE = "color_id_source"


def compute_export_name(source_name: str, remove_suffix: str, add_suffix: str) -> str:
    name = source_name
    if remove_suffix and name.endswith(remove_suffix):
        name = name[: -len(remove_suffix)]
    if add_suffix:
        name = name + add_suffix
    return name


def find_or_create_scene_root_collection(
    scene: bpy.types.Scene, name: str
) -> bpy.types.Collection:
    if not name:
        raise ValueError("Collection name is empty")
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
        scene.collection.children.link(col)
        return col
    if col not in list(scene.collection.children):
        try:
            scene.collection.children.link(col)
        except RuntimeError:
            pass
    return col


def find_twin_in_collection(
    collection: bpy.types.Collection, source_name: str
) -> bpy.types.Object | None:
    for obj in collection.objects:
        if not obj.get(PROP_EXPORT):
            continue
        if obj.get(PROP_SOURCE) == source_name:
            return obj
    return None


def delete_object_and_orphan_mesh(obj: bpy.types.Object) -> None:
    mesh = obj.data if obj.type == "MESH" else None
    bpy.data.objects.remove(obj, do_unlink=True)
    if mesh is not None and mesh.users == 0:
        bpy.data.meshes.remove(mesh)


def setup_colorid_preview_material(material: bpy.types.Material) -> None:
    material.use_nodes = True
    nodes = material.node_tree.nodes
    links = material.node_tree.links
    nodes.clear()

    attr = nodes.new("ShaderNodeVertexColor")
    attr.name = "Color Attribute"
    attr.label = "Color Attribute"
    attr.layer_name = attributes.EXPORT_ATTR_NAME
    attr.location = (-400, 0)

    emission = nodes.new("ShaderNodeEmission")
    emission.location = (-160, 0)

    output = nodes.new("ShaderNodeOutputMaterial")
    output.location = (80, 0)

    links.new(attr.outputs["Color"], emission.inputs["Color"])
    links.new(emission.outputs["Emission"], output.inputs["Surface"])


def _live_material(value) -> bpy.types.Material | None:
    """Return value only if it is still a valid Material datablock."""
    if not isinstance(value, bpy.types.Material):
        return None
    try:
        value.name
    except ReferenceError:
        return None
    return value


def get_or_create_collection_material(
    collection: bpy.types.Collection,
) -> bpy.types.Material:
    mat = _live_material(collection.color_id_material)
    if mat is not None:
        return mat
    collection.color_id_material = None
    mat = bpy.data.materials.new(name=f"{collection.name}")
    setup_colorid_preview_material(mat)
    collection.color_id_material = mat
    return mat


def color_for_material_name(scene: bpy.types.Scene, material_name: str):
    settings = scene.color_id
    item = settings.material_colors.get(material_name)
    if item is not None:
        return (
            float(item.export_color[0]),
            float(item.export_color[1]),
            float(item.export_color[2]),
            float(item.export_color[3]),
        )
    existing = [tuple(entry.export_color) for entry in settings.material_colors]
    color = palette_colors.next_export_color(existing)
    item = settings.material_colors.add()
    item.name = material_name
    item.export_color = color
    return color


def face_colors_from_source(
    scene: bpy.types.Scene, source: bpy.types.Object
) -> list[tuple[float, float, float, float]]:
    mesh = source.data
    slots = source.material_slots
    colors = [None] * len(mesh.polygons)
    for poly in mesh.polygons:
        index = poly.material_index
        if index < 0 or index >= len(slots):
            raise ValueError(
                f"'{source.name}' face has material_index {index} "
                f"but object has {len(slots)} slot(s)"
            )
        mat = slots[index].material
        if mat is None:
            raise ValueError(
                f"'{source.name}' material slot {index} is empty"
            )
        colors[poly.index] = color_for_material_name(scene, mat.name)
    return colors


def mute_solidify_modifiers(obj: bpy.types.Object) -> None:
    for mod in obj.modifiers:
        if mod.type == "SOLIDIFY":
            mod.show_viewport = False
            mod.show_render = False


def assign_single_material(obj: bpy.types.Object, material: bpy.types.Material) -> None:
    mesh = obj.data
    mesh.materials.clear()
    mesh.materials.append(material)
    for poly in mesh.polygons:
        poly.material_index = 0


def link_only_to_collection(
    obj: bpy.types.Object, collection: bpy.types.Collection
) -> None:
    for col in list(obj.users_collection):
        col.objects.unlink(obj)
    collection.objects.link(obj)


def generate_twin(
    context: bpy.types.Context,
    source: bpy.types.Object,
    collection: bpy.types.Collection,
    export_name: str,
    disable_solidify: bool,
) -> bpy.types.Object:
    if source.type != "MESH":
        raise ValueError(f"'{source.name}' is not a mesh")

    twin = find_twin_in_collection(collection, source.name)
    conflicting = bpy.data.objects.get(export_name)
    if conflicting is not None and conflicting != twin:
        raise ValueError(
            f"Name '{export_name}' already used by '{conflicting.name}' "
            f"(not a replaceable twin in '{collection.name}')"
        )

    # Fail before destroying the old twin or creating orphans.
    face_colors = face_colors_from_source(context.scene, source)
    material = get_or_create_collection_material(collection)

    new_mesh = None
    new_obj = None
    try:
        new_mesh = source.data.copy()
        new_obj = source.copy()
        new_obj.data = new_mesh

        new_obj[PROP_EXPORT] = True
        new_obj[PROP_SOURCE] = source.name

        if disable_solidify:
            mute_solidify_modifiers(new_obj)

        attributes.write_face_colors(new_mesh, face_colors)
        assign_single_material(new_obj, material)

        if twin is not None:
            delete_object_and_orphan_mesh(twin)

        new_obj.name = export_name
        new_mesh.name = export_name
        link_only_to_collection(new_obj, collection)
        return new_obj
    except Exception:
        if new_obj is not None:
            try:
                delete_object_and_orphan_mesh(new_obj)
            except Exception:
                pass
        elif new_mesh is not None and new_mesh.users == 0:
            try:
                bpy.data.meshes.remove(new_mesh)
            except Exception:
                pass
        raise


def generate_exports(
    context: bpy.types.Context,
    sources: list[bpy.types.Object],
    collection_name: str,
    remove_suffix: str,
    add_suffix: str,
    disable_solidify: bool,
) -> tuple[list[bpy.types.Object], list[str]]:
    collection = find_or_create_scene_root_collection(context.scene, collection_name)
    created = []
    errors = []

    for source in sources:
        try:
            name = compute_export_name(source.name, remove_suffix, add_suffix)
            twin = generate_twin(
                context, source, collection, name, disable_solidify
            )
            created.append(twin)
        except Exception as exc:
            errors.append(f"{source.name}: {exc}")

    return created, errors
