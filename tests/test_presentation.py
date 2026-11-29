import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "reports" / "presentation.md"


class CoursePresentationTests(unittest.TestCase):
    def test_presentation_has_fourteen_ordered_story_slides(self):
        markdown = SOURCE.read_text(encoding="utf-8")
        slides = [
            section.strip()
            for section in markdown.split("### Slide ")[1:]
            if section.strip()
        ]
        self.assertEqual(len(slides), 14)

        for number, slide in enumerate(slides, start=1):
            with self.subTest(lecture=number):
                self.assertRegex(slide, rf"^{number} — .+")
                for field in ("Story", "Evidence", "Course connection"):
                    self.assertRegex(slide, rf"(?m)^\*\*{re.escape(field)}:\*\* .+")

    def test_presentation_follows_story_order_and_discloses_missing_results(self):
        markdown = SOURCE.read_text(encoding="utf-8").lower()
        titles = [
            line for line in markdown.splitlines() if line.startswith("### slide ")
        ]
        story = "\n".join(titles)
        self.assertLess(story.index("data and its sources"), story.index("research question"))
        self.assertLess(story.index("research question"), story.index("clean before analyzing"))
        self.assertLess(story.index("clean before analyzing"), story.index("what is the answer here"))
        self.assertLess(story.index("what is the answer here"), story.index("major findings"))
        self.assertIn("no raw or processed source responses", markdown)
        self.assertIn("historical metrics", markdown)
        self.assertNotIn("r-squared", markdown)


if __name__ == "__main__":
    unittest.main()
