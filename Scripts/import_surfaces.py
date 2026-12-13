"""Run inside import_content.py: original PBR surface, habitat and locomotion."""
unreal.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.PNG 0')
textures={}
for suffix in ['Albedo','Normal','Roughness']:
    task=unreal.AssetImportTask(); task.set_editor_property('factory',unreal.TextureFactory())
    for key,value in {'filename':str(root/'SourceAssets/Textures'/f'T_Amphibian_{suffix}.png'),'destination_path':'/Game/Fenrunner/Textures','automated':True,'save':True,'replace_existing':True}.items(): task.set_editor_property(key,value)
    tools.import_asset_tasks([task]); texture=load('/Game/Fenrunner/Textures/T_Amphibian_'+suffix)
    if suffix!='Albedo': texture.set_editor_property('srgb',False)
    if suffix=='Normal':
        texture.set_editor_property('compression_settings',unreal.TextureCompressionSettings.TC_NORMALMAP)
        texture.set_editor_property('flip_green_channel',True)
    unreal.EditorAssetLibrary.save_loaded_asset(texture,only_if_is_dirty=False);textures[suffix]=texture
skin=load('/Game/Fenrunner/Materials/M_AmphibianSkin')
if skin is None: skin=tools.create_asset('M_AmphibianSkin','/Game/Fenrunner/Materials',unreal.Material,unreal.MaterialFactoryNew())
unreal.MaterialEditingLibrary.delete_all_material_expressions(skin)
coord=unreal.MaterialEditingLibrary.create_material_expression(skin,unreal.MaterialExpressionTextureCoordinate,-850,0)
coord.set_editor_property('u_tiling',3.);coord.set_editor_property('v_tiling',3.)
samples={}
for index,(suffix,texture) in enumerate(textures.items()):
    sample=unreal.MaterialEditingLibrary.create_material_expression(skin,unreal.MaterialExpressionTextureSample,-600,index*230);sample.set_editor_property('texture',texture)
    sample.set_editor_property('sampler_type',unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL if suffix=='Normal' else unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR if suffix=='Roughness' else unreal.MaterialSamplerType.SAMPLERTYPE_COLOR)
    unreal.MaterialEditingLibrary.connect_material_expressions(coord,'',sample,'UVs');samples[suffix]=sample
tint=unreal.MaterialEditingLibrary.create_material_expression(skin,unreal.MaterialExpressionVectorParameter,-600,-250);tint.set_editor_property('parameter_name','Tint')
multiply=unreal.MaterialEditingLibrary.create_material_expression(skin,unreal.MaterialExpressionMultiply,-250,0)
mask=unreal.MaterialEditingLibrary.create_material_expression(skin,unreal.MaterialExpressionVertexColor,-850,-200)
ventral=unreal.MaterialEditingLibrary.create_material_expression(skin,unreal.MaterialExpressionVectorParameter,-600,-400);ventral.set_editor_property('parameter_name','VentralTint')
blend=unreal.MaterialEditingLibrary.create_material_expression(skin,unreal.MaterialExpressionLinearInterpolate,-350,-150)
unreal.MaterialEditingLibrary.connect_material_expressions(tint,'',blend,'A');unreal.MaterialEditingLibrary.connect_material_expressions(ventral,'',blend,'B');unreal.MaterialEditingLibrary.connect_material_expressions(mask,'R',blend,'Alpha')
unreal.MaterialEditingLibrary.connect_material_expressions(samples['Albedo'],'RGB',multiply,'A');unreal.MaterialEditingLibrary.connect_material_expressions(blend,'',multiply,'B')
unreal.MaterialEditingLibrary.connect_material_property(multiply,'',unreal.MaterialProperty.MP_BASE_COLOR)
unreal.MaterialEditingLibrary.connect_material_property(samples['Normal'],'RGB',unreal.MaterialProperty.MP_NORMAL)
unreal.MaterialEditingLibrary.connect_material_property(samples['Roughness'],'R',unreal.MaterialProperty.MP_ROUGHNESS)
skin.set_editor_property('used_with_skeletal_mesh',True);skin.set_editor_property('two_sided',True)
unreal.MaterialEditingLibrary.recompile_material(skin);unreal.EditorAssetLibrary.save_loaded_asset(skin,only_if_is_dirty=False)
base.set_editor_property('two_sided',True);unreal.MaterialEditingLibrary.recompile_material(base);unreal.EditorAssetLibrary.save_loaded_asset(base,only_if_is_dirty=False)
locomotion=load('/Game/Fenrunner/Animations/BS_Locomotion')
if locomotion is None:
    factory=unreal.BlendSpaceFactory1D();factory.set_editor_property('target_skeleton',skeleton)
    locomotion=tools.create_asset('BS_Locomotion','/Game/Fenrunner/Animations',unreal.BlendSpace1D,factory)
unreal.FenrunnerContentLibrary.configure(locomotion,clips['Idle'],clips['Walk'],clips['Run'])
unreal.EditorAssetLibrary.save_loaded_asset(locomotion,only_if_is_dirty=False)
for name in ['SM_MarshTerrain','SM_ReedCluster','SM_MarshRock','SM_TrainingSnag','SM_WaterSheet']:
    options=unreal.FbxImportUI();options.set_editor_property('automated_import_should_detect_type',False)
    options.set_editor_property('mesh_type_to_import',unreal.FBXImportType.FBXIT_STATIC_MESH);options.set_editor_property('import_as_skeletal',False)
    options.set_editor_property('import_materials',False);options.set_editor_property('import_textures',False)
    options.static_mesh_import_data.set_editor_property('combine_meshes',True);options.static_mesh_import_data.set_editor_property('auto_generate_collision',True)
    task=unreal.AssetImportTask()
    for key,value in {'filename':str(root/'Exports'/(name+'.fbx')),'destination_path':'/Game/Fenrunner/Habitat','destination_name':name,'automated':True,'save':True,'replace_existing':True,'options':options}.items():task.set_editor_property(key,value)
    tools.import_asset_tasks([task])
    if not load('/Game/Fenrunner/Habitat/'+name):raise RuntimeError('Missing habitat '+name)
