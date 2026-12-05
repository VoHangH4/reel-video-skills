import json
import sys
import unittest
from pathlib import Path

STUDIO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(STUDIO_ROOT / "scripts"))


class TestTask1BrandAndCatalog(unittest.TestCase):
    def test_brand_kit_colors_and_no_emdash(self):
        bk_path = STUDIO_ROOT / "resources" / "brand_kit.json"
        self.assertTrue(bk_path.exists(), "brand_kit.json must exist")
        raw = bk_path.read_text(encoding="utf-8")
        self.assertNotIn("\u2014", raw)
        bk = json.loads(raw)
        self.assertEqual(bk["colors"]["linen"], "#F5F0E6")
        self.assertEqual(bk["colors"]["card"], "#FCFBF7")
        self.assertEqual(bk["colors"]["forest"], "#1B4332")
        self.assertEqual(bk["colors"]["sun"], "#FDE047")

    def test_lut_cube_valid_header_and_grid(self):
        lut_path = STUDIO_ROOT / "resources" / "filters" / "Warm_Morning_Linen.cube"
        self.assertTrue(lut_path.exists(), "Warm_Morning_Linen.cube must exist")
        lines = [
            ln.strip()
            for ln in lut_path.read_text(encoding="utf-8").splitlines()
            if ln.strip() and not ln.startswith("#")
        ]
        self.assertIn("LUT_3D_SIZE 17", lines)
        rgb_lines = [ln for ln in lines if ln[0].isdigit()]
        self.assertEqual(len(rgb_lines), 17 * 17 * 17)

    def test_query_catalog_filters_and_limits(self):
        import query_catalog

        sample = [
            {"id": "id1", "category": "Nhạc nền", "group": "20 Chuyên gia - piano tối giản", "name": "Piano mộc nhẹ.mp3", "duration_sec": 120.0},
            {"id": "id2", "category": "Âm thanh", "group": "03 Pop, click cho nhãn chữ", "name": "Pop nhẹ explainer.mp3", "duration_sec": 0.3},
            {"id": "id3", "category": "Source B roll", "group": "22 Luật, kế toán, tư vấn", "name": "Bàn làm việc sổ sách.mp4", "duration_sec": 8.5},
        ]
        res = query_catalog.search_entries(sample, category="nhạc", query="piano", limit=2)
        self.assertEqual(len(res), 1)
        self.assertEqual(res[0]["id"], "id1")


if __name__ == "__main__":
    unittest.main()
