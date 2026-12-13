"""Portable checks for the distributable asset set and import report.

These complement Blender/Unreal validation; they cannot render or evaluate a rig.
"""

import json
import math
import struct
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class AssetContract(unittest.TestCase):
    def test_imported_stance_contacts(self):
        report = json.loads((ROOT / "Exports/fbx-roundtrip.json").read_text())
        gait = json.loads((ROOT / "Exports/gait-contact.json").read_text())
        self.assertGreater(gait["stance_samples"], 40)
        self.assertLess(gait["max_target_error"], 0.01)
        for clip in ["Walk", "Run"]:
            self.assertLess(report["clips"][clip]["stance_height_error"], 0.01)

    def test_enemy_has_independent_rig_and_valid_exports(self):
        enemy = json.loads((ROOT / "Exports/mireclaw-manifest.json").read_text())
        creature = json.loads((ROOT / "Exports/asset-manifest.json").read_text())
        self.assertNotEqual(enemy["bones"], len(creature["bones"]))
        self.assertGreater(enemy["triangles"], 20000)
        self.assertEqual(enemy["invalid_weights"], [])
        self.assertEqual(
            json.loads((ROOT / "Exports/mireclaw-roundtrip.json").read_text())[
                "failures"
            ],
            [],
        )
        for name in [
            "SK_Mireclaw",
            "A_Mireclaw_Idle",
            "A_Mireclaw_Walk",
            "A_Mireclaw_Attack",
            "A_Mireclaw_Death",
        ]:
            self.assertTrue(
                (ROOT / "Exports" / f"{name}.fbx")
                .read_bytes()
                .startswith(b"Kaydara FBX Binary")
            )
        self.assertTrue(
            (ROOT / "SourceAssets/Mireclaw.blend").read_bytes().startswith(b"BLENDER")
        )

    def test_enemy_import_uses_its_own_clip_contract(self):
        source = json.loads((ROOT / "Exports/mireclaw-manifest.json").read_text())
        imported = json.loads((ROOT / "Exports/mireclaw-import.json").read_text())
        self.assertEqual(set(source["animations"]), set(imported["clips"]))
        for name, clip in imported["clips"].items():
            self.assertAlmostEqual(
                clip["seconds"], source["animations"][name]["seconds"], places=4
            )

    def test_original_pbr_maps_and_habitat(self):
        import hashlib

        hashes = []
        for name in ["Albedo", "Normal", "Roughness"]:
            data = (
                ROOT / "SourceAssets/Textures" / f"T_Amphibian_{name}.png"
            ).read_bytes()
            self.assertEqual(data[:8], b"\x89PNG\r\n\x1a\n")
            self.assertEqual(struct.unpack(">II", data[16:24]), (2048, 2048))
            hashes.append(hashlib.sha256(data).hexdigest())
        self.assertEqual(len(set(hashes)), 3)
        for name in [
            "SM_MarshTerrain",
            "SM_ReedCluster",
            "SM_MarshRock",
            "SM_TrainingSnag",
            "SM_WaterSheet",
        ]:
            self.assertTrue(
                (ROOT / "Exports" / f"{name}.fbx")
                .read_bytes()
                .startswith(b"Kaydara FBX Binary")
            )
            self.assertTrue(
                (ROOT / "Content/Fenrunner/Habitat" / f"{name}.uasset").is_file()
            )

    def test_exports_are_binary_fbx(self):
        for name in [
            "SK_Fenrunner",
            "A_Fenrunner_Idle",
            "A_Fenrunner_Walk",
            "A_Fenrunner_Run",
            "A_Fenrunner_Bite",
        ]:
            with self.subTest(asset=name):
                data = (ROOT / "Exports" / f"{name}.fbx").read_bytes()
                self.assertTrue(data.startswith(b"Kaydara FBX Binary"))
                self.assertGreater(len(data), 10000)

    def test_source_and_normalized_weights(self):
        self.assertTrue(
            (ROOT / "SourceAssets" / "Fenrunner.blend")
            .read_bytes()
            .startswith(b"BLENDER")
        )
        manifest = json.loads((ROOT / "Exports" / "asset-manifest.json").read_text())
        self.assertTrue(25000 <= manifest["triangles"] <= 55000)
        self.assertEqual(manifest["unweighted_or_unnormalized_vertices"], [])
        self.assertEqual(manifest["uv_channels"], 1)
        self.assertEqual(len(manifest["bones"]), len(set(manifest["bones"])))
        self.assertEqual(manifest["external_assets"], [])

    def test_palettes_cover_every_material_slot(self):
        manifest = json.loads((ROOT / "Exports" / "asset-manifest.json").read_text())
        self.assertEqual(set(manifest["palettes"]), {"Marsh", "Sunset"})
        for colors in manifest["palettes"].values():
            self.assertEqual(len(colors), len(manifest["material_slots"]))
            for color in colors:
                self.assertEqual(len(color), 4)
                self.assertTrue(all(math.isfinite(v) and 0 <= v <= 1 for v in color))

    def test_imported_animation_lengths_match_exports(self):
        source = json.loads((ROOT / "Exports" / "asset-manifest.json").read_text())
        imported = json.loads((ROOT / "Exports" / "unreal-import.json").read_text())
        self.assertEqual(set(imported["clips"]), set(source["animations"]))
        for name, clip in imported["clips"].items():
            with self.subTest(clip=name):
                self.assertAlmostEqual(
                    clip["seconds"], source["animations"][name]["seconds"], places=4
                )

    def test_roundtrip_evidence(self):
        evidence = json.loads((ROOT / "Exports" / "fbx-roundtrip.json").read_text())
        self.assertEqual(evidence["failures"], [])
        self.assertEqual(len(evidence["clips"]), 4)
        self.assertTrue(
            all(clip["pose_delta"] > 1e-4 for clip in evidence["clips"].values())
        )

    def test_editable_ability_data_has_valid_limits(self):
        imported = json.loads((ROOT / "Exports" / "unreal-import.json").read_text())
        self.assertEqual(set(imported["abilities"]), {"Bite", "Crush", "Dash", "Guard"})
        for ability in imported["abilities"].values():
            self.assertGreaterEqual(ability["damage"], 0)
            self.assertEqual(ability["damage"] == 0, ability["guard"])
            self.assertTrue(0 < ability["stamina_cost"] <= 100)
            self.assertGreater(ability["cooldown"], 0)
            self.assertTrue(0 <= ability["impact_delay"] < ability["cooldown"])

    def test_ability_illustration_sources_and_cooked_textures(self):
        import hashlib

        record = json.loads((ROOT / "SourceAssets/UI/provenance.json").read_text())
        self.assertEqual(len(record["assets"]), 4)
        checksums = set()
        for name, entry in record["assets"].items():
            data = (ROOT / "SourceAssets/UI" / name).read_bytes()
            self.assertEqual(data[:8], b"\x89PNG\r\n\x1a\n")
            width, height = struct.unpack(">II", data[16:24])
            self.assertEqual(width, height)
            self.assertGreaterEqual(width, 512)
            checksum = hashlib.sha256(data).hexdigest()
            self.assertEqual(checksum, entry["sha256"])
            checksums.add(checksum)
            self.assertTrue(
                (
                    ROOT / "Content/Fenrunner/UI" / (Path(name).stem + ".uasset")
                ).is_file()
            )
        self.assertEqual(len(checksums), 4)

    def test_customization_catalog_and_cooked_assets(self):
        catalog = json.loads((ROOT / "Config/creature-customization.json").read_text())
        imported = json.loads((ROOT / "Exports/unreal-import.json").read_text())
        self.assertEqual(imported["customization"], catalog)
        used = [name for choices in catalog["slots"].values() for name in choices]
        self.assertEqual(set(used), set(catalog["abilities"]))
        self.assertEqual(len(used), len(set(used)))
        for name in used:
            self.assertTrue(
                (ROOT / "Content/Fenrunner/Abilities" / f"DA_{name}.uasset").is_file()
            )
        for slot in ["Body", "Belly", "Markings", "Fins", "Eye", "Pupil", "Claw"]:
            self.assertTrue(
                (
                    ROOT / "Content/Fenrunner/Materials" / f"MI_Slate_{slot}.uasset"
                ).is_file()
            )


if __name__ == "__main__":
    unittest.main()
