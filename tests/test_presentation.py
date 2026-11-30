import re
import unittest
from pathlib import Path

from pptx import Presentation


ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "reports"
SOURCE = REPORTS / "presentation.md"
POWERPOINT = REPORTS / "presentation.pptx"
PDF = REPORTS / "presentation.pdf"


class TourismPresentationTests(unittest.TestCase):
    def test_slide_story_and_source_match_the_tourism_study(self):
        markdown = SOURCE.read_text(encoding="utf-8")
        slides = [
            section.strip()
            for section in markdown.split("### Slide ")[1:]
            if section.strip()
        ]
        self.assertEqual(len(slides), 12)

        layouts = []
        for number, section in enumerate(slides, start=1):
            with self.subTest(slide=number):
                self.assertRegex(section, rf"^{number} — .+")
                for field in ("Section", "Layout", "Subtitle", "Story", "Source"):
                    self.assertRegex(section, rf"(?m)^\*\*{field}:\*\* .+")
                layouts.append(re.search(r"(?m)^\*\*Layout:\*\* (.+)$", section).group(1))

        self.assertEqual(
            layouts,
            [
                "cover",
                "question",
                "sources",
                "steps",
                "quality",
                "trend",
                "paired",
                "steps",
                "results",
                "interpretation",
                "explorer",
                "conclusion",
            ],
        )
        self.assertIn("freq=M", markdown)
        self.assertIn("c_resid=TOTAL", markdown)
        self.assertIn("unit=NR", markdown)
        self.assertIn("nace_r2=I551", markdown)
        self.assertIn("geo=HU", markdown)
        self.assertIn("No KSH values", markdown)
        self.assertNotIn("child health", markdown.lower())
        self.assertNotIn("R-squared", markdown)
        self.assertNotIn("p < .001", markdown)

    def test_real_figures_and_verified_results_are_present(self):
        markdown = SOURCE.read_text(encoding="utf-8")
        figure_paths = re.findall(r"\*\*Figure(?: 2)?:\*\* `figures/([^`]+)`", markdown)
        self.assertEqual(len(figure_paths), 4)
        self.assertEqual(len(set(figure_paths)), 3)
        for name in set(figure_paths):
            with self.subTest(figure=name):
                self.assertTrue((REPORTS / "figures" / name).is_file())

        for result in ("57.4%", "+2.3%", "2.47×", "141", "January 2015 to September 2026"):
            with self.subTest(result=result):
                self.assertIn(result, markdown)
        self.assertIn("not a live dashboard", markdown)
        self.assertIn("2015–2025", markdown)

    def test_powerpoint_uses_sample_structure_and_keeps_text_editable(self):
        presentation = Presentation(POWERPOINT)
        self.assertEqual(len(presentation.slides), 12)
        all_text = "\n".join(
            shape.text
            for slide in presentation.slides
            for shape in slide.shapes
            if getattr(shape, "has_text_frame", False)
        )
        self.assertIn("MONTHLY HOTEL NIGHTS", all_text)
        self.assertIn("RESEARCH QUESTION", all_text)
        self.assertIn("Main results", all_text)
        self.assertIn("2020 full-year hotel nights fell 57.4%", all_text)
        self.assertIn("2025 finished +2.3%", all_text)
        self.assertIn("not a live dashboard", all_text)
        self.assertNotIn("child health", all_text.lower())

        self.assertEqual(
            sum(shape.shape_type == 13 for slide in presentation.slides for shape in slide.shapes),
            4,
        )
        self.assertEqual(
            sum(shape.shape_type == 13 for shape in presentation.slides[6].shapes),
            2,
        )
        self.assertEqual(
            presentation.slides[0].background.fill.fore_color.rgb,
            presentation.slides[11].background.fill.fore_color.rgb,
        )

    def test_pdf_has_twelve_pages_and_the_result_figures(self):
        pdf = PDF.read_bytes()
        self.assertEqual(len(re.findall(rb"/Type\s*/Page\b", pdf)), 12)
        self.assertGreaterEqual(len(re.findall(rb"/Subtype\s*/Image\b", pdf)), 4)


if __name__ == "__main__":
    unittest.main()
