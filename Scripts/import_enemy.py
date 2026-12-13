"""Called by import_content.py after the creature material masters exist."""
enemy_manifest=json.loads((root/'Exports/mireclaw-manifest.json').read_text())
enemy_mesh=import_fbx('SK_Mireclaw.fbx','/Game/Fenrunner/Enemy','SK_Mireclaw')
enemy_skeleton=enemy_mesh.get_editor_property('skeleton');enemy_clips={}
for clip in ['Idle','Walk','Attack','Death']:
    enemy_clips[clip]=import_fbx(f'A_Mireclaw_{clip}.fbx','/Game/Fenrunner/Enemy',f'A_Mireclaw_{clip}',enemy_skeleton)
for name,color in zip(enemy_manifest['material_slots'],enemy_manifest['colors']):
    path='/Game/Fenrunner/Enemy/MI_Mireclaw_'+name
    material=load(path)
    if material is None:material=tools.create_asset('MI_Mireclaw_'+name,'/Game/Fenrunner/Enemy',unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew())
    unreal.MaterialEditingLibrary.set_material_instance_parent(material,skin if name in ('Shell','Ridge') else base)
    unreal.MaterialEditingLibrary.set_material_instance_vector_parameter_value(material,'Tint',unreal.LinearColor(*color))
    unreal.MaterialEditingLibrary.set_material_instance_vector_parameter_value(material,'VentralTint',unreal.LinearColor(*color))
    unreal.EditorAssetLibrary.save_loaded_asset(material,only_if_is_dirty=False)
(root/'Exports/mireclaw-import.json').write_text(json.dumps({'mesh':enemy_mesh.get_path_name(),'skeleton':enemy_skeleton.get_path_name(),'clips':{n:{'seconds':a.get_play_length(),'asset':a.get_path_name()} for n,a in enemy_clips.items()},'materials':len(enemy_manifest['material_slots'])},indent=2)+'\n')
