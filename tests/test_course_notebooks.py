import ast
import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
NOTEBOOKS = ROOT / "notebooks"


class CourseNotebookTests(unittest.TestCase):
    def test_primary_path_has_fourteen_ordered_lectures(self):
        paths = sorted(NOTEBOOKS.glob("[0-9][0-9]_*.ipynb"))
        self.assertEqual(len(paths), 14)
        self.assertEqual([path.name[:2] for path in paths], [f"{n:02}" for n in range(1, 15)])

    def test_notebooks_are_clean_and_code_cells_are_valid_python(self):
        for path in sorted(NOTEBOOKS.glob("[0-9][0-9]_*.ipynb")):
            with self.subTest(notebook=path.name):
                notebook = json.loads(path.read_text(encoding="utf-8"))
                self.assertEqual(notebook["nbformat"], 4)
                self.assertTrue(notebook["cells"])
                cell_ids = [cell["id"] for cell in notebook["cells"]]
                self.assertEqual(len(cell_ids), len(set(cell_ids)))
                for cell in notebook["cells"]:
                    if cell["cell_type"] == "code":
                        self.assertIsNone(cell["execution_count"])
                        self.assertEqual(cell["outputs"], [])
                        ast.parse("".join(cell["source"]), filename=path.name)

    def test_archived_notebooks_are_marked_as_superseded(self):
        archived = sorted((NOTEBOOKS / "archive").glob("*.ipynb"))
        self.assertEqual(len(archived), 6)
        for path in archived:
            with self.subTest(notebook=path.name):
                notebook = json.loads(path.read_text(encoding="utf-8"))
                self.assertIn("Archived: superseded course scope", "".join(notebook["cells"][0]["source"]))


if __name__ == "__main__":
    unittest.main()
