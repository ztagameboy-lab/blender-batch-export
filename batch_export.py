# SPDX-License-Identifier: MIT
"""Batch Export: save each selected mesh to its own file."""

bl_info = {
    "name": "Batch Export",
    "author": "Blender Batch Export contributors",
    "version": (0, 1, 0),
    "blender": (3, 6, 0),
    "location": "File > Export > Selected Meshes to Separate Files",
    "description": "Export each selected mesh to its own GLB or OBJ file",
    "category": "Import-Export",
}

import os
import re

import bpy


def file_names(names):
    """Return a safe, unique file name (without extension) for each name."""
    used = set()
    result = []
    for name in names:
        stem = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", name).strip(" .") or "object"
        candidate, number = stem, 2
        # Windows treats upper and lower case as the same file name.
        while candidate.lower() in used:
            candidate = f"{stem}_{number}"
            number += 1
        used.add(candidate.lower())
        result.append(candidate)
    return result


class EXPORT_OT_batch_meshes(bpy.types.Operator):
    bl_idname = "export_scene.batch_meshes"
    bl_label = "Export Meshes"
    bl_description = "Export each selected mesh to its own file"

    directory: bpy.props.StringProperty(subtype="DIR_PATH")
    file_format: bpy.props.EnumProperty(
        name="Format",
        items=[("GLB", "GLB", "glTF binary"), ("OBJ", "OBJ", "Wavefront OBJ")],
    )
    at_origin: bpy.props.BoolProperty(
        name="Move to origin",
        description="Export each mesh at 0, 0, 0. The scene is not changed",
        default=True,
    )
    overwrite: bpy.props.BoolProperty(name="Overwrite files", default=False)

    @classmethod
    def poll(cls, context):
        return context.mode == "OBJECT" and any(
            o.type == "MESH" for o in context.selected_objects
        )

    def invoke(self, context, event):
        context.window_manager.fileselect_add(self)
        return {"RUNNING_MODAL"}

    def execute(self, context):
        folder = bpy.path.abspath(self.directory)
        if not os.path.isdir(folder):
            self.report({"ERROR"}, "Choose an existing folder")
            return {"CANCELLED"}

        selected = list(context.selected_objects)
        active = context.view_layer.objects.active
        meshes = [o for o in selected if o.type == "MESH"]
        saved = skipped = 0
        try:
            for obj, name in zip(meshes, file_names([o.name for o in meshes])):
                path = os.path.join(folder, f"{name}.{self.file_format.lower()}")
                if os.path.exists(path) and not self.overwrite:
                    skipped += 1
                    continue
                for other in context.selected_objects:
                    other.select_set(False)
                obj.select_set(True)
                context.view_layer.objects.active = obj
                matrix = obj.matrix_world.copy()
                try:
                    if self.at_origin:
                        moved = matrix.copy()
                        moved.translation = (0, 0, 0)
                        obj.matrix_world = moved
                        context.view_layer.update()
                    self.save(path)
                finally:
                    obj.matrix_world = matrix
                saved += 1
        finally:
            for other in context.selected_objects:
                other.select_set(False)
            for obj in selected:
                obj.select_set(True)
            context.view_layer.objects.active = active

        self.report({"INFO"}, f"Exported {saved}, skipped {skipped} existing")
        return {"FINISHED"}

    def save(self, path):
        if self.file_format == "GLB":
            bpy.ops.export_scene.gltf(
                filepath=path,
                export_format="GLB",
                use_selection=True,
                export_apply=True,
            )
        else:
            bpy.ops.wm.obj_export(filepath=path, export_selected_objects=True)


def menu(self, context):
    self.layout.operator(
        EXPORT_OT_batch_meshes.bl_idname, text="Selected Meshes to Separate Files"
    )


def register():
    bpy.utils.register_class(EXPORT_OT_batch_meshes)
    bpy.types.TOPBAR_MT_file_export.append(menu)


def unregister():
    bpy.types.TOPBAR_MT_file_export.remove(menu)
    bpy.utils.unregister_class(EXPORT_OT_batch_meshes)


if __name__ == "__main__":
    register()
