"""Acquire and normalize official source data for the course notebooks."""

from __future__ import annotations

import argparse

import pandas as pd

from src.data_cleaning import PROCESSED_DIR, RAW_DIR, clean_downloads
from src.data_collection import download_sources


def run(download: bool = True) -> dict[str, str]:
    """Fetch if requested, then normalize cached sources without fitting models."""
    statuses: dict[str, str] = {}
    if download:
        downloaded = download_sources()
        statuses["collection"] = f"Downloaded {len(downloaded)} original source payloads"
    else:
        statuses["collection"] = "Skipped by request; reading existing raw files"

    raw_files = (
        [
            path
            for path in RAW_DIR.rglob("*")
            if path.is_file() and path.suffix.lower() in {".json", ".csv"}
        ]
        if RAW_DIR.exists()
        else []
    )
    if not raw_files:
        statuses["data"] = "UNAVAILABLE: no raw source responses found; no results computed"
        _write_status(statuses)
        return statuses

    frames = clean_downloads()
    statuses["cleaning"] = f"Cleaned and exported {len(frames)} datasets"
    statuses["data"] = (
        "No observations were returned by the configured source responses"
        if not frames
        else "Source tables are ready for analysis in the course notebooks"
    )
    _write_status(statuses)
    return statuses


def _write_status(statuses: dict[str, str]) -> None:
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(
        [{"stage": stage, "status": status} for stage, status in statuses.items()]
    ).to_csv(PROCESSED_DIR / "pipeline_status.csv", index=False)
    for stage, status in statuses.items():
        print(f"{stage}: {status}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--skip-download",
        action="store_true",
        help="Use existing files under data/raw rather than accessing provider APIs.",
    )
    args = parser.parse_args()
    run(download=not args.skip_download)
