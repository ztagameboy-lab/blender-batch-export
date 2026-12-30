# Blender Batch Export

A Blender add-on that saves each selected mesh to its own GLB or OBJ file. Useful for moving a set of models into a game engine.

## Install

1. Download `batch_export.py`.
2. In Blender, open **Edit > Preferences > Add-ons**.
3. Choose **Install from Disk** (called **Install** in older versions), pick the file and enable **Batch Export**.

The add-on is written for Blender 3.6 and later.

## Use

1. In Object Mode, select the meshes.
2. Open **File > Export > Selected Meshes to Separate Files**.
3. Choose a folder and a format, then export.

Files are named after the objects. Existing files are skipped unless you turn on **Overwrite files**. **Move to origin** exports each mesh at 0, 0, 0 without changing your scene.

## Known limitations

- Only mesh objects are exported.
- Objects with animated or constrained positions may not move to the origin.

## License

MIT, see [LICENSE](LICENSE).
