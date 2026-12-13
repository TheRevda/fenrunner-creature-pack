"""Portable checks for the distributable asset set and import report.

These complement Blender/Unreal validation; they cannot render or evaluate a rig.
"""
import json
import math
import struct
from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[1]

class AssetContract(unittest.TestCase):
    def test_original_pbr_maps_and_habitat(self):
        import hashlib
        hashes=[]
        for name in ['Albedo','Normal','Roughness']:
            data=(ROOT/'SourceAssets/Textures'/f'T_Amphibian_{name}.png').read_bytes()
            self.assertEqual(data[:8],b'\x89PNG\r\n\x1a\n')
            self.assertEqual(struct.unpack('>II',data[16:24]),(2048,2048))
            hashes.append(hashlib.sha256(data).hexdigest())
        self.assertEqual(len(set(hashes)),3)
        for name in ['SM_MarshTerrain','SM_ReedCluster','SM_MarshRock','SM_TrainingSnag','SM_WaterSheet']:
            self.assertTrue((ROOT/'Exports'/f'{name}.fbx').read_bytes().startswith(b'Kaydara FBX Binary'))
            self.assertTrue((ROOT/'Content/Fenrunner/Habitat'/f'{name}.uasset').is_file())

    def test_exports_are_binary_fbx(self):
        for name in ['SK_Fenrunner','A_Fenrunner_Idle','A_Fenrunner_Walk','A_Fenrunner_Run','A_Fenrunner_Bite']:
            with self.subTest(asset=name):
                data=(ROOT/'Exports'/f'{name}.fbx').read_bytes()
                self.assertTrue(data.startswith(b'Kaydara FBX Binary'))
                self.assertGreater(len(data),10000)

    def test_source_and_normalized_weights(self):
        self.assertTrue((ROOT/'SourceAssets'/'Fenrunner.blend').read_bytes().startswith(b'BLENDER'))
        manifest=json.loads((ROOT/'Exports'/'asset-manifest.json').read_text())
        self.assertTrue(25000 <= manifest['triangles'] <= 55000)
        self.assertEqual(manifest['unweighted_or_unnormalized_vertices'],[])
        self.assertEqual(manifest['uv_channels'],1)
        self.assertEqual(len(manifest['bones']),len(set(manifest['bones'])))
        self.assertEqual(manifest['external_assets'],[])

    def test_palettes_cover_every_material_slot(self):
        manifest=json.loads((ROOT/'Exports'/'asset-manifest.json').read_text())
        self.assertEqual(set(manifest['palettes']),{'Marsh','Sunset'})
        for colors in manifest['palettes'].values():
            self.assertEqual(len(colors),len(manifest['material_slots']))
            for color in colors:
                self.assertEqual(len(color),4)
                self.assertTrue(all(math.isfinite(v) and 0<=v<=1 for v in color))

    def test_imported_animation_lengths_match_exports(self):
        source=json.loads((ROOT/'Exports'/'asset-manifest.json').read_text())
        imported=json.loads((ROOT/'Exports'/'unreal-import.json').read_text())
        self.assertEqual(set(imported['clips']),set(source['animations']))
        for name,clip in imported['clips'].items():
            with self.subTest(clip=name): self.assertAlmostEqual(clip['seconds'],source['animations'][name]['seconds'],places=4)

    def test_roundtrip_evidence(self):
        evidence=json.loads((ROOT/'Exports'/'fbx-roundtrip.json').read_text())
        self.assertEqual(evidence['failures'],[])
        self.assertEqual(len(evidence['clips']),4)
        self.assertTrue(all(clip['pose_delta']>1e-4 for clip in evidence['clips'].values()))

    def test_editable_ability_data_has_valid_limits(self):
        imported=json.loads((ROOT/'Exports'/'unreal-import.json').read_text())
        self.assertEqual(set(imported['abilities']),{'Bite','Dash'})
        for ability in imported['abilities'].values():
            self.assertGreater(ability['damage'],0)
            self.assertTrue(0<ability['stamina_cost']<=100)
            self.assertGreater(ability['cooldown'],0)
            self.assertTrue(0<=ability['impact_delay']<ability['cooldown'])

if __name__=='__main__': unittest.main()
