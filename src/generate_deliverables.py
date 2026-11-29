"""Render the current course presentation PDF."""

from __future__ import annotations

import textwrap
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import FancyBboxPatch

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "reports"


def _plain_lines(markdown: str, width: int) -> list[str]:
    lines: list[str] = []
    for raw in markdown.splitlines():
        line = raw.strip()
        if not line:
            lines.append("")
        elif line.startswith("#"):
            lines.extend(textwrap.wrap(line.lstrip("# ").upper(), width=width) or [""])
        else:
            lines.extend(textwrap.wrap(line, width=width) or [""])
    return lines


def render_report(source: Path, destination: Path) -> None:
    lines = _plain_lines(source.read_text(encoding="utf-8"), 92)
    with PdfPages(destination) as pdf:
        for start in range(0, len(lines), 48):
            page = lines[start : start + 48]
            fig = plt.figure(figsize=(8.27, 11.69), facecolor="white")
            fig.text(0.08, 0.96, "\n".join(page), va="top", ha="left",
                     family="DejaVu Sans", fontsize=9.5, linespacing=1.35)
            fig.text(0.08, 0.035, "ARCHIVED: previous project scope; see the course README",
                     color="#52616b", fontsize=8)
            pdf.savefig(fig, bbox_inches="tight")
            plt.close(fig)


def render_slides(source: Path, destination: Path) -> None:
    markdown = source.read_text(encoding="utf-8")
    sections = [section.strip() for section in markdown.split("### Slide ")[1:] if section.strip()]
    if len(sections) != 14:
        raise ValueError(f"Expected 14 presentation slides in {source}, found {len(sections)}")

    palette = [
        ("#c44536", "#fbe9e6"),
        ("#286f6c", "#e5f2f0"),
        ("#5c5a9e", "#eeedfa"),
        ("#2878a0", "#e6f2f8"),
        ("#b36b16", "#fbf0df"),
        ("#507a45", "#edf4e9"),
        ("#a24368", "#f8eaf0"),
    ]
    required_fields = ("Story", "Evidence", "Course connection")

    with PdfPages(destination) as pdf:
        for index, section in enumerate(sections, start=1):
            title, _, body = section.partition("\n")
            fields = {}
            for line in body.splitlines():
                label, separator, value = line.partition(":")
                if separator:
                    fields[label.strip().strip("*")] = value.strip().lstrip("* ").rstrip("* ")
            missing = [field for field in required_fields if not fields.get(field)]
            if missing:
                raise ValueError(f"Slide {index} is missing required fields: {', '.join(missing)}")
            if not title.startswith(f"{index} — "):
                raise ValueError(f"Slide {index} must be numbered in presentation order")

            accent, tint = palette[(index - 1) % len(palette)]
            fig = plt.figure(figsize=(13.33, 7.5), facecolor="#f5f7fb")
            fig.text(
                0.07, 0.94, "HUNGARY TOURISM  /  DATA SCIENCE COURSE",
                color="#526579", fontsize=10, weight="bold",
            )
            fig.text(
                0.93, 0.94, f"STORY {index:02d} / 14",
                color=accent, fontsize=10, weight="bold", ha="right",
            )
            fig.text(0.07, 0.82, title.split(" — ", 1)[1], color="#142b43",
                     fontsize=29, weight="bold", va="top")

            cards = [
                (0.07, 0.34, 0.42, 0.37, "THE STORY", fields["Story"], accent, tint),
                (0.51, 0.34, 0.42, 0.37, "EVIDENCE CHECK", fields["Evidence"], "#286f6c", "#e7f2ef"),
            ]
            for x, y, width, height, label, content, color, background in cards:
                fig.patches.append(FancyBboxPatch(
                    (x, y), width, height, transform=fig.transFigure,
                    boxstyle="round,pad=0.012,rounding_size=0.018",
                    facecolor=background, edgecolor="none",
                ))
                fig.patches.append(FancyBboxPatch(
                    (x, y + height - 0.012), width, 0.012, transform=fig.transFigure,
                    boxstyle="round,pad=0,rounding_size=0.008",
                    facecolor=color, edgecolor="none",
                ))
                fig.text(x + 0.025, y + height - 0.065, label,
                         color=color, fontsize=10, weight="bold")
                wrapped = "\n".join(textwrap.wrap(content, width=48))
                fig.text(x + 0.025, y + height - 0.105, wrapped,
                         color="#263b50", fontsize=14, va="top", linespacing=1.45)

            fig.patches.append(FancyBboxPatch(
                (0.07, 0.18), 0.86, 0.105, transform=fig.transFigure,
                boxstyle="round,pad=0.012,rounding_size=0.018",
                facecolor="white", edgecolor="#e4e9f0", linewidth=0.8,
            ))
            fig.text(0.095, 0.242, "COURSE CONNECTION", color="#64748b",
                     fontsize=9, weight="bold")
            connection = "  ·  ".join(textwrap.wrap(fields["Course connection"], width=86))
            fig.text(0.095, 0.205, connection, color="#263b50", fontsize=10.5)

            fig.text(0.07, 0.09, "DATA  →  QUESTION  →  METHOD  →  ANSWER  →  FINDING",
                     color="#526579", fontsize=9, weight="bold")
            fig.text(0.93, 0.09, f"{index:02d}  /  14",
                     color="#526579", fontsize=9, ha="right")
            fig.patches.append(FancyBboxPatch(
                (0.07, 0.055), 0.86, 0.008, transform=fig.transFigure,
                boxstyle="round,pad=0,rounding_size=0.004",
                facecolor="#e4e9f0", edgecolor="none",
            ))
            fig.patches.append(FancyBboxPatch(
                (0.07, 0.055), 0.86 * index / 14, 0.008, transform=fig.transFigure,
                boxstyle="round,pad=0,rounding_size=0.004",
                facecolor=accent, edgecolor="none",
            ))
            pdf.savefig(fig)
            plt.close(fig)


def main() -> None:
    REPORTS.mkdir(parents=True, exist_ok=True)
    render_slides(REPORTS / "presentation.md", REPORTS / "presentation.pdf")
    print("Rendered current 14-slide, evidence-first course presentation.")


if __name__ == "__main__":
    main()
