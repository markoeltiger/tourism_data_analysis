import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import pandas as pd

from src import run_pipeline


class CoursePipelineTests(unittest.TestCase):
    def test_skip_download_cleans_data_without_running_legacy_analysis(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            raw_dir = root / "raw"
            processed_dir = root / "processed"
            raw_dir.mkdir()
            (raw_dir / "source.json").write_text("{}", encoding="utf-8")

            with (
                patch.object(run_pipeline, "RAW_DIR", raw_dir),
                patch.object(run_pipeline, "PROCESSED_DIR", processed_dir),
                patch.object(run_pipeline, "clean_downloads", return_value={"source": pd.DataFrame()}),
            ):
                statuses = run_pipeline.run(download=False)

            self.assertIn("cleaning", statuses)
            self.assertIn("course notebooks", statuses["data"])
            self.assertNotIn("models", statuses)
            self.assertNotIn("eda", statuses)
            self.assertTrue((processed_dir / "pipeline_status.csv").exists())

    def test_missing_raw_data_is_reported_without_cleaning(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            with (
                patch.object(run_pipeline, "RAW_DIR", root / "raw"),
                patch.object(run_pipeline, "PROCESSED_DIR", root / "processed"),
                patch.object(run_pipeline, "clean_downloads") as clean_downloads,
            ):
                statuses = run_pipeline.run(download=False)

            self.assertIn("UNAVAILABLE", statuses["data"])
            clean_downloads.assert_not_called()


if __name__ == "__main__":
    unittest.main()
