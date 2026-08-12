# ColorID

Blender add-on for painting per-face Color ID attributes from a palette, with separate **display** and **export** colors.

## Install

1. Run `build.bat` to create `ColorID.zip` (or copy `color_id` into your Blender add-ons directory).
2. In Blender: **Edit → Preferences → Add-ons → Install…** and choose `ColorID.zip`, or enable **ColorID** if you copied the folder.
3. Enable **ColorID**.

Requires **Blender 4.2+**.

## Usage

1. Open the **3D Viewport** sidebar (`N`) → **ColorID** tab.
2. **Add** palette colors. Each entry has:
   - **Display** — friendly color for viewing in Blender
   - **Export** — spaced ID color written for Substance (auto-picked; editable)
3. Enter **Edit Mode**, select faces, click **Assign to Faces**.
4. On first assign, the add-on creates two face-corner color attributes:
   - `ColorID` — export / Substance source
   - `DisplayColor` — viewport preview colors
5. **Preview Display Colors** — Solid shading with Attribute coloring using `DisplayColor`.
6. **Prepare for Export** — sets the active color attribute back to `ColorID` before export.

## Substance Painter

- Export your mesh with vertex / color attributes enabled (FBX or USD recommended).
- In Painter, use the **`ColorID`** color attribute / vertex color layer — **not** `DisplayColor`.
- Run **Prepare for Export** before exporting so `ColorID` is the active attribute (important for formats that only ship one color set, e.g. some glTF paths).

## Viewport

Solid mode → **Color → Attribute** shows the active color attribute. Use **Preview Display Colors** to view `DisplayColor`, then **Prepare for Export** when you are ready to ship `ColorID`.
