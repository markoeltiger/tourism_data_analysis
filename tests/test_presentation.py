import re
import unittest
from pathlib import Path

from pptx import Presentation


ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "reports"
SOURCE = REPORTS / "presentation.md"
POWERPOINT = REPORTS / "presentation.pptx"


class CoursePresentationTests(unittest.TestCase):
    def test_presentation_follows_the_evidence_story_and_cites_the_series(self):
        markdown = SOURCE.read_text(encoding="utf-8")
        slides = [
            section.strip()
            for section in markdown.split("### Slide ")[1:]
            if section.strip()
        ]
        self.assertEqual(len(slides), 12)

        for number, section in enumerate(slides, start=1):
            with self.subTest(slide=number):
                self.assertRegex(section, rf"^{number} — .+")
                for field in ("Section", "Subtitle", "Story", "Source"):
                    self.assertRegex(section, rf"(?m)^\*\*{field}:\*\* .+")

        titles = [section.splitlines()[0].lower() for section in slides]
        self.assertIn("documented source", titles[1])
        self.assertIn("research question", titles[2])
        self.assertIn("clean first", titles[3])
        self.assertIn("answer", titles[7])
        self.assertIn("source notes", titles[11])
        self.assertIn("european commission (eurostat)", markdown.lower())
        self.assertIn("freq=m", markdown.lower())
        self.assertIn("c_resid=total", markdown.lower())
        self.assertIn("nace_r2=i551", markdown.lower())

    def test_result_figures_and_calculated_findings_are_present(self):
        markdown = SOURCE.read_text(encoding="utf-8")
        figure_paths = re.findall(r"\*\*Figure:\*\* `figures/([^`]+)`", markdown)
        self.assertEqual(len(figure_paths), 3)
        for name in figure_paths:
            with self.subTest(figure=name):
                self.assertTrue((REPORTS / "figures" / name).is_file())

        for result in ("57.4%", "+2.3%", "2.47 times"):
            with self.subTest(result=result):
                self.assertIn(result, markdown)
        self.assertIn("January 2015 to September 2026", markdown)
        self.assertIn("No KSH values", markdown)
        self.assertNotIn("R-squared", markdown)

    def test_editable_powerpoint_contains_all_twelve_slides_and_key_results(self):
        presentation = Presentation(POWERPOINT)
        self.assertEqual(len(presentation.slides), 12)
        text = "\n".join(
            shape.text
            for slide in presentation.slides
            for shape in slide.shapes
            if getattr(shape, "has_text_frame", False)
        )
        self.assertIn("The monthly series has a clear summer crest", text)
        self.assertIn("57.4%", text)
        self.assertIn("August averaged 3.00m", text)
        self.assertEqual(
            sum(shape.shape_type == 13 for slide in presentation.slides for shape in slide.shapes),
            3,
        )


if __name__ == "__main__":
    unittest.main()
