"""Tests validating OOXML (.docx/.xlsx/.pptx), PNG charts, HTML dashboard, and Colab notebook."""

import json
import unittest
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

from youtube_ip_agent.config import AppConfig
from youtube_ip_agent.pipeline import run_full_pipeline


class TestPitchExports(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cfg = AppConfig(dnn_epochs=10, cnn_epochs=8, knn_k=5)
        cls.result = run_full_pipeline(config=cfg, persona_key="agency", max_rows=320)

    def _assert_valid_ooxml_zip(self, path: Path, required_parts: list[str]) -> None:
        self.assertTrue(path.exists(), f"Missing deliverable: {path}")
        self.assertGreater(path.stat().st_size, 1000)
        with zipfile.ZipFile(path, "r") as zf:
            names = set(zf.namelist())
            for req in required_parts:
                self.assertIn(req, names, f"Missing {req} inside {path.name}")
            # Parse EVERY XML / rels part strictly
            for name in names:
                if name.endswith(".xml") or name.endswith(".rels"):
                    data = zf.read(name)
                    ET.fromstring(data)

    def test_docx_valid_ooxml(self) -> None:
        docx_path = Path(self.result["deliverables"]["docx"])
        self._assert_valid_ooxml_zip(docx_path, ["[Content_Types].xml", "_rels/.rels", "word/document.xml", "word/_rels/document.xml.rels"])

    def test_xlsx_valid_ooxml_and_live_formulas(self) -> None:
        xlsx_path = Path(self.result["deliverables"]["xlsx"])
        self._assert_valid_ooxml_zip(xlsx_path, ["[Content_Types].xml", "xl/workbook.xml", "xl/styles.xml", "xl/worksheets/sheet1.xml"])
        with zipfile.ZipFile(xlsx_path, "r") as zf:
            s1 = zf.read("xl/worksheets/sheet1.xml").decode("utf-8")
            s2 = zf.read("xl/worksheets/sheet2.xml").decode("utf-8")
            self.assertIn("<f>SUM(", s1)
            self.assertIn("<f>ROUND(AVERAGE(", s1)
            self.assertIn("<f>ROUND(", s2)

    def test_pptx_valid_ooxml_10_slides_and_media(self) -> None:
        pptx_path = Path(self.result["deliverables"]["pptx"])
        req = [
            "[Content_Types].xml", "ppt/presentation.xml", "ppt/slideMasters/slideMaster1.xml",
            "ppt/slideLayouts/slideLayout1.xml", "ppt/theme/theme1.xml",
            *[f"ppt/slides/slide{i}.xml" for i in range(1, 11)],
        ]
        self._assert_valid_ooxml_zip(pptx_path, req)
        with zipfile.ZipFile(pptx_path, "r") as zf:
            media = [n for n in zf.namelist() if n.startswith("ppt/media/") and n.endswith(".png")]
            self.assertGreaterEqual(len(media), 4)
            for m in media:
                self.assertEqual(zf.read(m)[:8], b"\x89PNG\r\n\x1a\n")

    def test_html_dashboard_and_colab_notebook(self) -> None:
        self.assertTrue(self.result["hadoop_manifest"]["sql_mapreduce_parity"])
        html_path = Path(self.result["deliverables"]["html"])
        self.assertTrue(html_path.exists())
        text = html_path.read_text(encoding="utf-8")
        self.assertIn("YouTube IP Intelligence", text)
        self.assertIn("const DATA =", text)

        nb_path = AppConfig().project_root / "notebooks" / "YouTube_IP_Intelligence_Colab.ipynb"
        nb = json.loads(nb_path.read_text(encoding="utf-8"))
        self.assertEqual(nb["nbformat"], 4)
        self.assertGreaterEqual(len(nb["cells"]), 6)


if __name__ == "__main__":
    unittest.main()
