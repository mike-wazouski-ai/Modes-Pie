bl_info = {
    "name": "Modes Pie",
    "description": "Hold Tab for a pie with Vertex/Edge/Face/Object modes (and UV Sync in the UV editor)",
    "blender": (4, 2, 0),
    "category": "Interface",
}

import bpy
from bpy.props import EnumProperty
from bpy.types import Menu, Operator


class MODESPIE_OT_mesh_mode(Operator):
    bl_idname = "modes_pie.mesh_mode"
    bl_label = "Mesh Select Mode"
    bl_options = {'REGISTER', 'UNDO'}

    mode: EnumProperty(items=[('VERT', "Vertex", ""), ('EDGE', "Edge", ""), ('FACE', "Face", "")])

    def execute(self, context):
        ob = context.active_object
        if ob is None or ob.type != 'MESH':
            return {'CANCELLED'}
        if ob.mode != 'EDIT':
            bpy.ops.object.mode_set(mode='EDIT')
        bpy.ops.mesh.select_mode(type=self.mode)
        return {'FINISHED'}


class MODESPIE_OT_uv_mode(Operator):
    bl_idname = "modes_pie.uv_mode"
    bl_label = "UV Select Mode"
    bl_options = {'REGISTER', 'UNDO'}

    mode: EnumProperty(items=[('VERTEX', "Vertex", ""), ('EDGE', "Edge", ""), ('FACE', "Face", "")])

    def execute(self, context):
        ts = context.tool_settings
        if ts.use_uv_select_sync:
            ts.mesh_select_mode = {'VERTEX': (True, False, False),
                                   'EDGE': (False, True, False),
                                   'FACE': (False, False, True)}[self.mode]
        else:
            ts.uv_select_mode = self.mode
        return {'FINISHED'}


class MODESPIE_MT_modes(Menu):
    bl_idname = "MODESPIE_MT_modes"
    bl_label = "Modes"

    def draw(self, context):
        layout = self.layout
        pie = layout.menu_pie()
        ob = context.active_object

        if ob is None:
            pie.separator()
            return

        is_edit = ob.mode == 'EDIT'
        toggle_text, toggle_icon = (("Object", 'OBJECT_DATAMODE') if is_edit
                                    else ("Edit", 'EDITMODE_HLT'))

        if context.area.type == 'IMAGE_EDITOR' and ob.type == 'MESH':
            if not is_edit:
                pie.operator("object.mode_set", text="Edit Mode", icon='EDITMODE_HLT').mode = 'EDIT'
                return
            ts = context.tool_settings
            pie.operator("modes_pie.uv_mode", text="Vertex", icon='VERTEXSEL').mode = 'VERTEX'  # W
            pie.operator("modes_pie.uv_mode", text="Face", icon='FACESEL').mode = 'FACE'  # E
            pie.operator("modes_pie.uv_mode", text="Edge", icon='EDGESEL').mode = 'EDGE'  # S
            pie.operator("object.mode_set", text="Object", icon='OBJECT_DATAMODE').mode = 'OBJECT'  # N
            pie.prop(ts, "use_uv_select_sync", text="Sync Selection", icon='UV_SYNC_SELECT')  # NW
            pie.prop(ts, "use_uv_select_island", text="Island Selection", icon='UV_ISLANDSEL')  # NE
            return

        if ob.type == 'MESH':
            pie.operator("modes_pie.mesh_mode", text="Vertex", icon='VERTEXSEL').mode = 'VERT'  # W
            pie.operator("modes_pie.mesh_mode", text="Face", icon='FACESEL').mode = 'FACE'  # E
            pie.operator("modes_pie.mesh_mode", text="Edge", icon='EDGESEL').mode = 'EDGE'  # S
            pie.operator("object.mode_set", text=toggle_text,
                         icon=toggle_icon).mode = 'OBJECT' if is_edit else 'EDIT'  # N
        elif ob.type in {'CURVE', 'SURFACE', 'META', 'LATTICE', 'FONT', 'ARMATURE'}:
            pie.separator()
            pie.separator()
            pie.separator()
            pie.operator("object.mode_set", text=toggle_text,
                         icon=toggle_icon).mode = 'OBJECT' if is_edit else 'EDIT'
        else:
            pie.separator()


def _apply_mode(mode):
    for km, kmi, is_3d in addon_keymaps:
        kmi.active = (mode == 'PIE') if is_3d else True


def _update_mode(self, context):
    _apply_mode(self.mode)


class MODESPIE_Preferences(bpy.types.AddonPreferences):
    bl_idname = __name__

    mode: EnumProperty(
        name="Mode",
        items=[
            ('NORMAL', "Normal", "The Tab pie only exists in the UV editor. The 3D Viewport "
                                 "keeps the default Tab and 1/2/3 keys"),
            ('PIE', "Pie", "Hold Tab for the pie in both the 3D Viewport and the UV editor"),
        ],
        default='NORMAL',
        update=_update_mode,
    )

    def draw(self, context):
        layout = self.layout
        layout.prop(self, "mode", expand=True)
        layout.label(text="Normal: pie in the UV editor only. Pie: pie in the 3D Viewport too.")


classes = (MODESPIE_OT_mesh_mode, MODESPIE_OT_uv_mode, MODESPIE_MT_modes, MODESPIE_Preferences)
addon_keymaps = []


def add_keymaps():
    if addon_keymaps:
        return True
    wm = bpy.context.window_manager
    kc = wm.keyconfigs.addon if wm else None
    if kc is None:
        return False
    for name, space, is_3d in (("Object Non-modal", 'EMPTY', True), ("Image", 'IMAGE_EDITOR', False)):
        km = kc.keymaps.new(name=name, space_type=space)
        kmi = km.keymap_items.new("wm.call_menu_pie", 'TAB', 'PRESS')
        kmi.properties.name = MODESPIE_MT_modes.bl_idname
        addon_keymaps.append((km, kmi, is_3d))
    try:
        _apply_mode(bpy.context.preferences.addons[__name__].preferences.mode)
    except KeyError:
        _apply_mode('NORMAL')
    return True


def _retry_add_keymaps():
    return None if add_keymaps() else 0.5


def register():
    for cls in classes:
        bpy.utils.register_class(cls)
    if not add_keymaps():
        bpy.app.timers.register(_retry_add_keymaps, first_interval=0.5)


def unregister():
    for km, kmi, _ in addon_keymaps:
        km.keymap_items.remove(kmi)
    addon_keymaps.clear()
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)
