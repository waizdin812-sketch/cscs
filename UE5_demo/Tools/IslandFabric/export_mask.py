import unreal as u
from pathlib import Path
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))/"Saved"
ob=u.EditorAssetLibrary.load_asset('/Game/Cape/Tide_R')
task=u.AssetExportTask()
for key,val in dict(object=ob,filename=str(root/'shore132.tga'),automated=True,prompt=False,replace_identical=True,exporter=u.TextureExporterTGA()).items():
 task.set_editor_property(key,val)
assert u.Exporter.run_asset_export_task(task)
u.log('MASK_EXPORTED')
