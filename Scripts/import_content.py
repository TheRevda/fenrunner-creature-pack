"""Run in UnrealEditor-Cmd after compiling FenrunnerEditor.

Creates project-owned materials, imports FBX against one shared skeleton, and
creates real Blueprint subclasses plus native typed ability data assets.
"""
import json
from pathlib import Path
import unreal

root=Path(__file__).resolve().parents[1]
manifest=json.loads((root/'Exports'/'asset-manifest.json').read_text())
tools=unreal.AssetToolsHelpers.get_asset_tools()
unreal.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')

def load(path):
    return unreal.EditorAssetLibrary.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None

def import_fbx(filename,destination,name,skeleton=None):
    options=unreal.FbxImportUI()
    options.set_editor_property('automated_import_should_detect_type',False)
    options.set_editor_property('import_materials',False)
    options.set_editor_property('import_textures',False)
    options.set_editor_property('create_physics_asset',skeleton is None)
    options.set_editor_property('import_mesh',skeleton is None)
    options.set_editor_property('import_as_skeletal',True)
    options.set_editor_property('import_animations',skeleton is not None)
    options.set_editor_property('mesh_type_to_import',unreal.FBXImportType.FBXIT_ANIMATION if skeleton else unreal.FBXImportType.FBXIT_SKELETAL_MESH)
    if skeleton:
        options.set_editor_property('skeleton',skeleton)
        options.anim_sequence_import_data.set_editor_property('animation_length',unreal.FBXAnimationLengthImportType.FBXALIT_EXPORTED_TIME)
        options.anim_sequence_import_data.set_editor_property('use_default_sample_rate',False)
        options.anim_sequence_import_data.set_editor_property('custom_sample_rate',24)
    else:
        options.skeletal_mesh_import_data.set_editor_property('import_morph_targets',False)
        options.skeletal_mesh_import_data.set_editor_property('vertex_color_import_option',unreal.VertexColorImportOption.REPLACE)
        options.skeletal_mesh_import_data.set_editor_property('normal_import_method',unreal.FBXNormalImportMethod.FBXNIM_COMPUTE_NORMALS)
    task=unreal.AssetImportTask()
    for key,value in {'filename':str(root/'Exports'/filename),'destination_path':destination,'destination_name':name,'automated':True,'save':True,'replace_existing':True,'options':options}.items():
        task.set_editor_property(key,value)
    tools.import_asset_tasks([task])
    target=load(destination+'/'+name)
    if target is None:
        expected=unreal.AnimSequence if skeleton else unreal.SkeletalMesh
        candidates=[obj for obj in task.get_objects() if isinstance(obj,expected)]
        if len(candidates)!=1: raise RuntimeError(f'Expected one {name}, got {len(candidates)}')
        if not unreal.EditorAssetLibrary.rename_asset(candidates[0].get_path_name(),destination+'/'+name): raise RuntimeError('Could not normalize imported name')
        target=load(destination+'/'+name)
    if target is None: raise RuntimeError('Import produced no asset: '+name)
    return target

mesh=import_fbx('SK_Fenrunner.fbx','/Game/Fenrunner/Meshes','SK_Fenrunner')
skeleton=mesh.get_editor_property('skeleton')
clips={}
for name in ['Idle','Walk','Run','Bite']:
    clips[name]=import_fbx(f'A_Fenrunner_{name}.fbx','/Game/Fenrunner/Animations',f'A_Fenrunner_{name}',skeleton)

base=load('/Game/Fenrunner/Materials/M_FenrunnerTint')
if base is None:
    base=tools.create_asset('M_FenrunnerTint','/Game/Fenrunner/Materials',unreal.Material,unreal.MaterialFactoryNew())
    tint=unreal.MaterialEditingLibrary.create_material_expression(base,unreal.MaterialExpressionVectorParameter,-300,0)
    tint.set_editor_property('parameter_name','Tint'); tint.set_editor_property('default_value',unreal.LinearColor(.1,.3,.3,1))
    unreal.MaterialEditingLibrary.connect_material_property(tint,'',unreal.MaterialProperty.MP_BASE_COLOR)
    rough=unreal.MaterialEditingLibrary.create_material_expression(base,unreal.MaterialExpressionConstant,-300,150)
    rough.set_editor_property('r',.65)
    unreal.MaterialEditingLibrary.connect_material_property(rough,'',unreal.MaterialProperty.MP_ROUGHNESS)
base.set_editor_property('used_with_skeletal_mesh',True)
unreal.MaterialEditingLibrary.recompile_material(base)
unreal.EditorAssetLibrary.save_loaded_asset(base,only_if_is_dirty=False)
exec(compile((root/'Scripts/import_surfaces.py').read_text(),str(root/'Scripts/import_surfaces.py'),'exec'))
for palette,colors in manifest['palettes'].items():
    for slot,color in zip(manifest['material_slots'],colors):
        name=f'MI_{palette}_{slot}'
        instance=load('/Game/Fenrunner/Materials/'+name)
        if instance is None: instance=tools.create_asset(name,'/Game/Fenrunner/Materials',unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew())
        unreal.MaterialEditingLibrary.set_material_instance_parent(instance,base if slot in ('Eye','Pupil','Claw') else skin)
        unreal.MaterialEditingLibrary.set_material_instance_vector_parameter_value(instance,'Tint',unreal.LinearColor(*color))
        unreal.MaterialEditingLibrary.set_material_instance_vector_parameter_value(instance,'VentralTint',unreal.LinearColor(*manifest['palettes'][palette][1]))
        unreal.EditorAssetLibrary.save_loaded_asset(instance,only_if_is_dirty=False)

ability_class=unreal.load_class(None,'/Script/Fenrunner.FenrunnerAbility')
abilities={}
definitions={
    'Bite':{'display_name':'Reed Bite','damage':24.,'stamina_cost':15.,'cooldown':1.,'reach':300.,'impact_delay':.25,'launch':False},
    'Dash':{'display_name':'Rush Bite','damage':38.,'stamina_cost':28.,'cooldown':4.,'reach':340.,'impact_delay':.32,'launch':True},
}
for name,definition in definitions.items():
    asset=load('/Game/Fenrunner/Abilities/DA_'+name)
    if asset is None:
        factory=unreal.DataAssetFactory(); factory.set_editor_property('data_asset_class',ability_class)
        asset=tools.create_asset('DA_'+name,'/Game/Fenrunner/Abilities',ability_class,factory)
    for key,value in definition.items(): asset.set_editor_property(key,value)
    unreal.EditorAssetLibrary.save_loaded_asset(asset,only_if_is_dirty=False)
    abilities[name]=asset

parent=unreal.load_class(None,'/Script/Fenrunner.FenrunnerCharacter')
for name,sunset in [('BP_Fenrunner',False),('BP_Fenrunner_Sunset',True)]:
    blueprint=load('/Game/Fenrunner/Blueprints/'+name)
    if blueprint is None:
        factory=unreal.BlueprintFactory(); factory.set_editor_property('parent_class',parent)
        blueprint=tools.create_asset(name,'/Game/Fenrunner/Blueprints',unreal.Blueprint,factory)
    unreal.BlueprintEditorLibrary.compile_blueprint(blueprint)
    default=unreal.get_default_object(blueprint.generated_class())
    for key,value in {'creature_mesh':mesh,'idle_animation':clips['Idle'],'walk_animation':clips['Walk'],'run_animation':clips['Run'],'bite_animation':clips['Bite'],'bite_ability':abilities['Bite'],'dash_ability':abilities['Dash'],'sunset':sunset}.items():
        default.set_editor_property(key,value)
    default.set_editor_property('locomotion',locomotion)
    unreal.BlueprintEditorLibrary.compile_blueprint(blueprint)
    unreal.EditorAssetLibrary.save_loaded_asset(blueprint,only_if_is_dirty=False)

if not unreal.EditorAssetLibrary.does_asset_exist('/Game/Fenrunner/Maps/Showcase'):
    levels=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    if not levels.new_level('/Game/Fenrunner/Maps/Showcase'): raise RuntimeError('Could not create showcase map')
    unreal.get_editor_subsystem(unreal.EditorActorSubsystem).spawn_actor_from_class(unreal.PlayerStart,unreal.Vector(0,0,100),unreal.Rotator())
    levels.save_current_level()
exec(compile((root/'Scripts/import_enemy.py').read_text(),str(root/'Scripts/import_enemy.py'),'exec'))
unreal.EditorAssetLibrary.save_directory('/Game/Fenrunner',only_if_is_dirty=False,recursive=True)
report={'mesh':mesh.get_path_name(),'skeleton':skeleton.get_path_name(),'material_slots':len(mesh.get_editor_property('materials')),
    'clips':{name:{'asset':clip.get_path_name(),'seconds':clip.get_play_length()} for name,clip in clips.items()},'abilities':definitions,
    'blueprints':['BP_Fenrunner','BP_Fenrunner_Sunset'],'engine':'5.7.4'}
(root/'Exports'/'unreal-import.json').write_text(json.dumps(report,indent=2)+'\n')
unreal.log('FENRUNNER_CONTENT_READY')

exec(compile((root/'Scripts/import_customization.py').read_text(),str(root/'Scripts/import_customization.py'),'exec'))
