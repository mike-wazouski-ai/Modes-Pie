# Modes Pie (Blender Add-on)

A pie menu for switching select modes and object modes with a single key. Hold **Tab** to open the pie. It works in the 3D Viewport and the UV Editor.

- **Category:** Interface
- **Blender:** 4.2.0 or later (as declared in `bl_info`)
- **Keymap:** Tab (press) opens the pie

---

## Installation

1. In Blender, go to **Edit > Preferences > Add-ons**.
2. Click **Install from Disk...** and choose `modes_pie.py`.
3. Enable **Modes Pie** in the add-on list.
4. Optional: open the add-on's preferences and pick a mode (see Settings).

---

## Usage

### 3D Viewport (Pie mode only)

Hold **Tab** with a mesh as the active object. The pie shows:

| Direction | Key | Action |
|---|---|---|
| West | W | Vertex select mode (enters Edit Mode if needed) |
| East | E | Face select mode (enters Edit Mode if needed) |
| South | S | Edge select mode (enters Edit Mode if needed) |
| North | N | Toggle between Object Mode and Edit Mode |

For curves, surfaces, metaballs, lattices, text, and armatures, the pie shows only the North toggle between Object Mode and Edit Mode. Other object types show an empty pie.

### UV Editor (always active)

Hold **Tab** in the UV Editor with a mesh as the active object.

- **If the mesh is not in Edit Mode:** the pie shows a single **Edit Mode** option.
- **If the mesh is in Edit Mode:** the pie shows:

| Direction | Option | Action |
|---|---|---|
| West | Vertex | UV vertex select mode |
| East | Face | UV face select mode |
| South | Edge | UV edge select mode |
| North | Object | Switch to Object Mode |
| North-West | Sync Selection | Toggles UV Sync Selection |
| North-East | Island Selection | Toggles UV Island Selection |

When UV Sync Selection is on, the Vertex, Edge, and Face options set the mesh select mode. When it is off, they set the UV select mode.

---

## Settings

Open the add-on's preferences to find the **Mode** setting:

| Mode | Behavior |
|---|---|
| **Normal** (default) | The Tab pie works only in the UV Editor. The 3D Viewport keeps Blender's default Tab and 1/2/3 keys. |
| **Pie** | The Tab pie works in both the 3D Viewport and the UV Editor. |

Switching the mode takes effect immediately. It changes which keymap items are active and does not require a restart.

---

## How It Works

- Two keymap entries call `wm.call_menu_pie` with the Tab key on press: one in the Object Non-modal keymap for the 3D Viewport, and one in the Image keymap for the UV Editor.
- The 3D Viewport entry is active only in Pie mode. The UV Editor entry is always active.
- The mesh operator (`modes_pie.mesh_mode`) switches the object to Edit Mode if needed, then sets the select mode.
- The UV operator (`modes_pie.uv_mode`) sets either the mesh select mode or the UV select mode, depending on UV Sync Selection.
- If the keymap cannot be registered at startup (for example, the window manager is not ready yet), the add-on retries every 0.5 seconds.

---

## Known Limitations

- In Normal mode, the 3D Viewport keeps Blender's default Tab behavior. The pie does not open there.
- Select mode changes only apply to mesh objects. Other object types get the Object/Edit toggle only.
- The pie does nothing when there is no active object.
- Pie positions and key hints are fixed. They cannot be remapped from the add-on's settings.

---

## Code Structure

| Component | Role |
|---|---|
| `MODESPIE_OT_mesh_mode` | Operator that sets the mesh select mode (Vertex, Edge, Face), entering Edit Mode if needed. |
| `MODESPIE_OT_uv_mode` | Operator that sets the UV or mesh select mode, depending on UV Sync Selection. |
| `MODESPIE_MT_modes` | The pie menu. It builds its items based on the active object and editor type. |
| `MODESPIE_Preferences` | Add-on preferences with the Normal/Pie mode switch. |
| `add_keymaps()` | Registers the Tab keymap entries and applies the active mode. |

---

## Credits

- **License:** Not specified in the source code.
