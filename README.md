# Substance ID Export

Blender add-on that duplicates selected meshes into an export collection with a single material and a **ColorID** attribute derived from each face’s material slot—for Substance Painter’s one-texture-set / Color ID workflow.

## Install

1. Run `build.bat` to create `color_id.zip` (or copy the `color_id` folder into your Blender add-ons directory).
2. In Blender: **Edit → Preferences → Add-ons → Install…** and choose the zip, or enable **Substance ID Export** if you copied the folder.
3. Enable **Substance ID Export**.

Requires **Blender 4.2+**.

## Usage

1. Assign materials on your source meshes as usual (one material per ID region).
2. Select the mesh objects to export.
3. **Object → Generate Substance Export…** (or search with F3).
4. In the dialog:
   - **Collection** — scene-root collection for copies (default `Export`; created if missing)
   - **Remove Suffix** / **Add Suffix** — rename copies (default add `.Export`)
   - **Disable Solidify Modifiers** — mutes Solidify on copies (on by default)
5. Confirm. Existing export copies **in that collection** are replaced. Sources are left untouched.
6. Export the collection (FBX/USD/etc.) with color attributes enabled. In Painter, use the **`ColorID`** attribute.

## Behavior

- Full object + mesh copies (not linked).
- **ColorID** is written from each face’s material; material names map to stable ID colors across re-exports in the same `.blend`.
- One export material per collection (stored on the collection; survives material rename). New materials are set up as **Color Attribute (`ColorID`) → Emission → Material Output** so IDs are visible in Material Preview / Rendered. Point that material at Substance textures later if you want; regenerations keep using it.
- Modifiers are copied; Solidify can be muted via the dialog option.
- Name collisions with objects that are not replaceable twins in the target collection fail visibly for that source (no silent `.001`).

## Substance Painter

- Prefer a single texture set on the export mesh.
- Mask with **Color ID** / color selection from the **`ColorID`** attribute.
