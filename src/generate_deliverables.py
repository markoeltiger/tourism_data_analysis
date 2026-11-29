"""Build the current Hungary tourism presentation from official Eurostat data."""

from __future__ import annotations

import textwrap
from datetime import date
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import FancyBboxPatch
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "reports"
FIGURES = REPORTS / "figures"
SOURCE = REPORTS / "presentation.md"
PROCESSED = ROOT / "data" / "processed" / "tour_occ_nim.csv"
EUROSTAT_URL = (
    "https://ec.europa.eu/eurostat/databrowser/view/tour_occ_nim/default/table?lang=en"
)
ACCESS_DATE = date.today().strftime("%d %B %Y").lstrip("0")
SELECTORS = {
    "freq": "M",
    "c_resid": "TOTAL",
    "unit": "NR",
    "nace_r2": "I551",
    "geo": "HU",
}

NAVY = "#17324D"
INK = "#263B50"
MUTED = "#65788A"
TEAL = "#167D83"
PALE_TEAL = "#E8F3F3"
ORANGE = "#D66B43"
PALE_ORANGE = "#F9EEE8"
PAPER = "#F5F7F9"
LINE = "#E1E7EC"
WHITE = "#FFFFFF"
SLIDE_W = 13.333
SLIDE_H = 7.5


def _load_series() -> pd.DataFrame:
    if not PROCESSED.exists():
        raw = ROOT / "data" / "raw" / "eurostat" / "tour_occ_nim.json"
        if raw.exists():
            from src.data_cleaning import clean_downloads

            clean_downloads()
        else:
            raise FileNotFoundError(
                "The official Eurostat observations are unavailable. From the "
                "repository root, run `python -m src.run_pipeline` to download "
                "and process the documented sources, then regenerate the deck."
            )

    frame = pd.read_csv(PROCESSED, parse_dates=["period"])
    for column, value in SELECTORS.items():
        if column not in frame:
            raise ValueError(f"Eurostat table is missing required category {column!r}")
        frame = frame.loc[frame[column].astype(str).eq(value)]
    series = (
        frame[["period", "value"]]
        .dropna(subset=["period", "value"])
        .sort_values("period")
        .reset_index(drop=True)
    )
    if series.empty:
        raise ValueError(
            "The Eurostat response contains no observations for the selected "
            f"categories: {SELECTORS}"
        )
    if series["period"].duplicated().any():
        raise ValueError("Selected Eurostat series contains duplicate months")
    expected = pd.date_range(series["period"].min(), series["period"].max(), freq="MS")
    observed = pd.DatetimeIndex(series["period"])
    if not observed.equals(expected):
        raise ValueError("Selected Eurostat series has missing or irregular months")
    if (series["value"] < 0).any():
        raise ValueError("Selected Eurostat series contains negative night counts")
    return series


def _summarize(series: pd.DataFrame) -> dict[str, object]:
    completed = series.loc[series["period"].dt.year.le(2025)].copy()
    annual = completed.groupby(completed["period"].dt.year)["value"].sum()
    monthly = (
        completed.assign(month=completed["period"].dt.month)
        .groupby("month")["value"]
        .agg(["mean", "count"])
    )
    if len(annual) != 11 or not (monthly["count"] == 11).all():
        raise ValueError(
            "Expected complete monthly observations for 2015–2025 before "
            "calculating annual totals and calendar-month averages"
        )

    monthly_all = series.set_index("period")["value"]
    values = {
        "observations": len(series),
        "start": series["period"].min(),
        "end": series["period"].max(),
        "monthly": monthly_all,
        "annual": annual,
        "month_means": monthly["mean"],
        "peak_period": series.loc[series["value"].idxmax(), "period"],
        "peak_value": int(series["value"].max()),
        "low_period": series.loc[series["value"].idxmin(), "period"],
        "low_value": int(series["value"].min()),
        "annual_2020": int(annual.loc[2020]),
        "annual_2019": int(annual.loc[2019]),
        "annual_2025": int(annual.loc[2025]),
        "annual_2015": int(annual.loc[2015]),
        "drop_2020_pct": (annual.loc[2020] / annual.loc[2019] - 1) * 100,
        "change_2025_vs_2019_pct": (annual.loc[2025] / annual.loc[2019] - 1) * 100,
        "change_2025_vs_2015_pct": (annual.loc[2025] / annual.loc[2015] - 1) * 100,
        "aug_mean": int(round(monthly.loc[8, "mean"])),
        "jan_mean": int(round(monthly.loc[1, "mean"])),
        "aug_jan_ratio": monthly.loc[8, "mean"] / monthly.loc[1, "mean"],
    }
    return values


def _millions(value: int | float, digits: int = 2) -> str:
    return f"{value / 1_000_000:.{digits}f}m"


def _format_date(value: pd.Timestamp) -> str:
    return value.strftime("%B %Y")


def _draw_figures(series: pd.DataFrame, stats: dict[str, object]) -> dict[str, Path]:
    FIGURES.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 10,
            "axes.titlesize": 14,
            "axes.titleweight": "bold",
            "axes.labelcolor": INK,
            "text.color": NAVY,
            "xtick.color": MUTED,
            "ytick.color": MUTED,
            "axes.edgecolor": LINE,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.grid": True,
            "grid.color": "#E8EDF1",
            "grid.linewidth": 0.8,
        }
    )

    outputs = {
        "trend": FIGURES / "hungary_monthly_hotel_nights.png",
        "annual": FIGURES / "hungary_full_year_hotel_nights.png",
        "seasonality": FIGURES / "hungary_average_nights_by_month.png",
    }

    fig, ax = plt.subplots(figsize=(10.2, 5.6), facecolor=WHITE)
    ax.set_facecolor(WHITE)
    ax.plot(
        series["period"],
        series["value"] / 1_000_000,
        color=TEAL,
        linewidth=2,
        marker="o",
        markersize=2.7,
    )
    ax.axvspan(pd.Timestamp("2020-01-01"), pd.Timestamp("2021-12-31"),
               color=PALE_ORANGE, alpha=0.68, zorder=0)
    ax.set_title("Recorded hotel nights by month", loc="left", pad=15)
    ax.set_ylabel("Nights (millions)")
    ax.set_xlabel("")
    ax.xaxis.set_major_locator(mdates.YearLocator(2))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    ax.set_ylim(bottom=0)
    ax.margins(x=0.015)
    ax.annotate(
        f"High: {_millions(stats['peak_value'])}\n{_format_date(stats['peak_period'])}",
        xy=(stats["peak_period"], stats["peak_value"] / 1_000_000),
        xytext=(-72, -45),
        textcoords="offset points",
        fontsize=9,
        color=NAVY,
        bbox={"boxstyle": "round,pad=0.4", "fc": WHITE, "ec": LINE},
        arrowprops={"arrowstyle": "-", "color": TEAL},
    )
    fig.text(
        0.12,
        0.015,
        "Source: Eurostat tour_occ_nim · Hungary · monthly nights · 2015-01 to 2026-09",
        fontsize=8,
        color=MUTED,
    )
    fig.tight_layout(rect=(0.02, 0.06, 0.99, 0.98))
    fig.savefig(outputs["trend"], dpi=180, facecolor=WHITE)
    plt.close(fig)

    annual = stats["annual"]
    years = annual.index.astype(int).tolist()
    vals = (annual.to_numpy() / 1_000_000).tolist()
    colors = [ORANGE if year == 2020 else TEAL if year == 2025 else "#AAC4C8" for year in years]
    fig, ax = plt.subplots(figsize=(10.2, 5.6), facecolor=WHITE)
    ax.set_facecolor(WHITE)
    bars = ax.bar(years, vals, color=colors, width=0.72, zorder=3)
    ax.set_title("Full-year totals show the 2020 break and later recovery", loc="left", pad=15)
    ax.set_ylabel("Nights (millions)")
    ax.set_xlabel("")
    ax.set_xticks(years)
    ax.set_xticklabels([str(year) for year in years], rotation=0)
    ax.set_ylim(0, max(vals) * 1.18)
    ax.grid(axis="x", visible=False)
    for year in (2020, 2025):
        bar = bars[years.index(year)]
        ax.annotate(
            f"{bar.get_height():.1f}m",
            (bar.get_x() + bar.get_width() / 2, bar.get_height()),
            xytext=(0, 5),
            textcoords="offset points",
            ha="center",
            color=NAVY,
            fontsize=9,
            weight="bold",
        )
    fig.text(
        0.12,
        0.015,
        "Complete calendar years only · Eurostat tour_occ_nim · selected Hungary hotel series",
        fontsize=8,
        color=MUTED,
    )
    fig.tight_layout(rect=(0.02, 0.06, 0.99, 0.98))
    fig.savefig(outputs["annual"], dpi=180, facecolor=WHITE)
    plt.close(fig)

    month_means = stats["month_means"] / 1_000_000
    labels = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
              "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    values = month_means.to_numpy()
    colors = [TEAL if month == 8 else ORANGE if month == 1 else "#AAC4C8"
              for month in range(1, 13)]
    fig, ax = plt.subplots(figsize=(10.2, 5.6), facecolor=WHITE)
    ax.set_facecolor(WHITE)
    ax.bar(labels, values, color=colors, width=0.72, zorder=3)
    ax.set_title("Average nights by calendar month, 2015–2025", loc="left", pad=15)
    ax.set_ylabel("Average nights (millions)")
    ax.set_xlabel("")
    ax.set_ylim(0, max(values) * 1.2)
    ax.grid(axis="x", visible=False)
    ax.annotate(
        f"August  {_millions(stats['aug_mean'])}",
        xy=(7, values[7]),
        xytext=(-15, 13),
        textcoords="offset points",
        color=NAVY,
        fontsize=9,
        weight="bold",
        arrowprops={"arrowstyle": "-", "color": TEAL},
    )
    ax.annotate(
        f"January  {_millions(stats['jan_mean'])}",
        xy=(0, values[0]),
        xytext=(-6, 13),
        textcoords="offset points",
        color=NAVY,
        fontsize=9,
        arrowprops={"arrowstyle": "-", "color": ORANGE},
    )
    fig.text(
        0.12,
        0.015,
        "Mean of 11 observations per month · complete years 2015–2025 · Eurostat tour_occ_nim",
        fontsize=8,
        color=MUTED,
    )
    fig.tight_layout(rect=(0.02, 0.06, 0.99, 0.98))
    fig.savefig(outputs["seasonality"], dpi=180, facecolor=WHITE)
    plt.close(fig)
    return outputs


def _source_note() -> str:
    return (
        f"Source: European Commission (Eurostat), dataset tour_occ_nim; "
        f"accessed {ACCESS_DATE}. Unit: number of nights. "
        "Reuse under the European Commission reuse policy; attribution required, "
        "third-party rights may apply."
    )


def _slides(stats: dict[str, object]) -> list[dict[str, object]]:
    source = _source_note()
    return [
        {
            "title": "Hungary tourism, through the data lens",
            "section": "COUNTRY STUDY  /  DATA ANALYSIS",
            "subtitle": "A sourced look at monthly hotel nights — not an invented tourism story",
            "narrative": (
                "What does one consistent official series tell us about the rhythm "
                "of tourism in Hungary?"
            ),
            "metrics": [
                (str(stats["observations"]), "monthly observations"),
                (f"{stats['start'].year}–{stats['end'].year}",
                 f"through {stats['end'].strftime('%B')}"),
                ("1 series", "national hotel nights"),
            ],
            "insight": "A focused, reproducible study built from Eurostat observations.",
            "source": source,
        },
        {
            "title": "Start with one documented source",
            "section": "01  /  DATA SOURCES",
            "subtitle": "The source inventory points us to the data; this deck analyzes one compatible series.",
            "narrative": (
                "Eurostat’s monthly tourism table records nights at tourist "
                "accommodation establishments. We select Hungary’s national "
                "total for hotels and similar accommodation."
            ),
            "metrics": [
                ("EUROSTAT", "provider"),
                ("tour_occ_nim", "dataset"),
                ("Monthly", "frequency"),
                ("Nights", "unit: number"),
            ],
            "insight": (
                "KSH county data and annual economic indicators are not mixed into "
                "this national monthly series. No KSH values are redistributed."
            ),
            "source": source,
        },
        {
            "title": "Research question: one comparable series",
            "section": "02  /  RESEARCH QUESTION",
            "subtitle": "Keep the scope narrow enough that the answer can be checked.",
            "narrative": (
                "How did recorded monthly hotel nights in Hungary vary over time "
                "and across calendar months in the selected Eurostat series?"
            ),
            "metrics": [
                ("TIME", "2015-01 to 2026-09"),
                ("PLACE", "Hungary (HU)"),
                ("CATEGORY", "Hotels and similar accommodation"),
            ],
            "insight": (
                "Exact selectors: freq=M · c_resid=TOTAL · unit=NR · "
                "nace_r2=I551 · geo=HU. This is a question, not a causal claim."
            ),
            "source": source,
        },
        {
            "title": "Clean first; then trust the comparison",
            "section": "03  /  PREPARATION",
            "subtitle": "From provider response to a validated month-by-month series.",
            "narrative": (
                "The pipeline expands the official JSON-stat dimensions, parses "
                "dates and counts, normalizes category codes, then applies the "
                "documented series selectors."
            ),
            "metrics": [
                (str(stats["observations"]), "selected months"),
                ("0", "duplicate months"),
                ("0", "missing months in coverage"),
            ],
            "insight": (
                f"Continuous coverage: {_format_date(stats['start'])} to "
                f"{_format_date(stats['end'])}. No missing observations were "
                "filled or interpolated."
            ),
            "source": source,
        },
        {
            "title": "The monthly series has a clear summer crest",
            "section": "04  /  RESULTS",
            "subtitle": "All selected monthly observations; the final year is partial.",
            "figure": "trend",
            "narrative": (
                "The line shows observed nights for each month. The highest "
                f"observation was {_millions(stats['peak_value'])} in "
                f"{_format_date(stats['peak_period'])}; the lowest was "
                f"{_millions(stats['low_value'], 3)} in {_format_date(stats['low_period'])}."
            ),
            "insight": (
                "The repeated summer rise is visible across the series. "
                "The 2026 line ends in September; it is not a full-year total."
            ),
            "source": source,
        },
        {
            "title": "Annual totals show a sharp 2020 break",
            "section": "04  /  RESULTS",
            "subtitle": "Compare like with like: this chart includes complete calendar years only.",
            "figure": "annual",
            "narrative": (
                f"Total nights fell {_abs_pct(stats['drop_2020_pct'])}% in 2020 "
                f"versus 2019 ({_millions(stats['annual_2019'])} to "
                f"{_millions(stats['annual_2020'])}). By 2025 the total was "
                f"{_millions(stats['annual_2025'])}, "
                f"{_signed_pct(stats['change_2025_vs_2019_pct'])}% versus 2019."
            ),
            "insight": (
                "These are observed changes over time. The chart alone does not "
                "identify why they occurred."
            ),
            "source": source,
        },
        {
            "title": "August is the strongest average month",
            "section": "04  /  RESULTS",
            "subtitle": "Mean by calendar month across 11 complete years, 2015–2025.",
            "figure": "seasonality",
            "narrative": (
                f"August averaged {_millions(stats['aug_mean'])} nights, compared "
                f"with {_millions(stats['jan_mean'])} in January — "
                f"{stats['aug_jan_ratio']:.2f} times as many."
            ),
            "insight": (
                "Each bar averages 11 observations. The period includes the "
                "unusual 2020–2021 years, which also shape the mean."
            ),
            "source": source,
        },
        {
            "title": "What is the answer to our question?",
            "section": "05  /  ANSWERS",
            "subtitle": "Three findings from the same national series.",
            "narrative": (
                "The monthly record shows a recurring summer peak, a large 2020 "
                "decline in the annual total, and a 2025 total above 2019."
            ),
            "metrics": [
                ("AUGUST", f"{_millions(stats['aug_mean'])} average nights"),
                ("2020", f"{_abs_pct(stats['drop_2020_pct'])}% below 2019"),
                ("2025", f"{_signed_pct(stats['change_2025_vs_2019_pct'])}% vs 2019"),
            ],
            "insight": (
                "The 2025 full-year total was also "
                f"{_signed_pct(stats['change_2025_vs_2015_pct'])}% versus 2015. "
                "These are descriptive comparisons, not forecasts."
            ),
            "source": source,
        },
        {
            "title": "The numbers describe a pattern, not its cause",
            "section": "06  /  INTERPRETATION",
            "subtitle": "A useful result stays inside the boundaries of its data.",
            "narrative": (
                "We can describe when recorded nights were higher or lower and "
                "how complete-year totals changed. We cannot infer from this "
                "series what caused those changes."
            ),
            "metrics": [
                ("OBSERVATIONAL", "not a causal design"),
                ("NATIONAL", "no county comparisons"),
                ("HOTELS", "not all accommodation"),
            ],
            "insight": (
                "The count is for hotels and similar accommodation under "
                "Eurostat category I551, not every visitor, trip, or bed-night "
                "in Hungary."
            ),
            "source": source,
        },
        {
            "title": "What the data cannot tell us",
            "section": "06  /  LIMITATIONS",
            "subtitle": "Keep coverage, definitions and uncertainty visible.",
            "narrative": (
                "This single national series does not compare regions, identify "
                "visitor motives, or explain economic and policy effects."
            ),
            "metrics": [
                ("2026", "January–September only"),
                ("DEFINITION", "Eurostat I551 category"),
                ("REVISIONS", "provider data may change"),
            ],
            "insight": (
                "Partial 2026 values are shown month by month but excluded from "
                "full-year totals. No other frequency or geography is merged."
            ),
            "source": source,
        },
        {
            "title": "The 14-lecture toolkit behind the story",
            "section": "07  /  COURSE CONNECTION",
            "subtitle": "From beginner Python to an evidence-led tourism analysis.",
            "narrative": (
                "Students move from notebooks and programming fundamentals to "
                "data cleaning, visual explanation, introductory models, and a "
                "sourced project."
            ),
            "metrics": [
                ("01–04", "Jupyter · Python · Pandas"),
                ("05–08", "Charts · probability · tidy data"),
                ("09–12", "Regression · classification · visuals"),
                ("13–14", "Sourced project · review"),
            ],
            "insight": (
                "Exercises marked as simulations teach methods; they are not "
                "tourism observations and are not used in these results."
            ),
            "source": source,
        },
        {
            "title": "Source notes & reproducibility",
            "section": "08  /  REFERENCE",
            "subtitle": "A result is useful when another learner can trace and reproduce it.",
            "narrative": (
                "Download and process the official sources, then regenerate "
                "the editable deck, figures and PDF from the repository root."
            ),
            "metrics": [
                ("1", "run `python -m src.run_pipeline`"),
                ("2", "run `python -m src.generate_deliverables`"),
                ("3", "open the PPTX or review the PDF"),
            ],
            "insight": (
                "The exact source URL and checksum are logged with the "
                "dataset inventory; selected category codes are "
                "freq=M, c_resid=TOTAL, unit=NR, nace_r2=I551, geo=HU."
            ),
            "source": f"{source} Table: {EUROSTAT_URL}",
        },
    ]


def _abs_pct(value: float) -> str:
    return f"{abs(value):.1f}"


def _signed_pct(value: float) -> str:
    return f"{value:+.1f}"


def _draw_markdown(slides: list[dict[str, object]], figures: dict[str, Path]) -> None:
    lines = [
        "# Hungary Tourism Data Science",
        "## Official Eurostat results: data → question → methods → findings",
        "",
        "This generated slide transcript and the editable PowerPoint/PDF use "
        "the official Eurostat national monthly series selected below. Deck "
        "copy and generation are maintained in `src/generate_deliverables.py`. "
        "The charts contain observed data, not simulations. No KSH values or "
        "archived legacy model results are used.",
        "",
    ]
    for index, slide in enumerate(slides, start=1):
        lines.extend(
            [
                f"### Slide {index} — {slide['title']}",
                f"**Section:** {slide['section']}",
                f"**Subtitle:** {slide['subtitle']}",
                f"**Story:** {slide['narrative']}",
            ]
        )
        if slide.get("figure"):
            figure = str(slide["figure"])
            lines.append(f"**Figure:** `figures/{figures[figure].name}`")
            lines.append(f"**Finding:** {slide['insight']}")
        else:
            lines.append(f"**Evidence:** {slide['insight']}")
            if slide.get("metrics"):
                lines.append(
                    "**Evidence cards:** "
                    + " || ".join(f"{value} — {label}" for value, label in slide["metrics"])
                )
        lines.extend([f"**Source:** {slide['source']}", ""])
    SOURCE.write_text("\n".join(lines), encoding="utf-8")


def _parse_slides(markdown: str) -> list[dict[str, str]]:
    sections = [section.strip() for section in markdown.split("### Slide ")[1:] if section.strip()]
    slides = []
    required = ("Section", "Subtitle", "Story", "Source")
    for index, section in enumerate(sections, start=1):
        title, _, body = section.partition("\n")
        slide: dict[str, str] = {"title": title.strip()}
        for line in body.splitlines():
            label, separator, value = line.partition(":")
            if separator:
                slide[label.strip().strip("*")] = value.strip().lstrip("* ").rstrip("* ")
        missing = [key for key in required if not slide.get(key)]
        if missing:
            raise ValueError(f"Slide {index} is missing required fields: {', '.join(missing)}")
        if not title.strip().startswith(f"{index} — "):
            raise ValueError(f"Slide {index} is not in numbered presentation order")
        slides.append(slide)
    if len(slides) != 12:
        raise ValueError(f"Expected 12 presentation slides, found {len(slides)}")
    return slides


def _wrap(text: str, width: int) -> str:
    return textwrap.fill(text, width=width, break_long_words=False, break_on_hyphens=False)


def _render_pdf(slides: list[dict[str, str]], figures: dict[str, Path]) -> None:
    with PdfPages(REPORTS / "presentation.pdf") as pdf:
        for index, slide in enumerate(slides, start=1):
            fig = plt.figure(figsize=(SLIDE_W, SLIDE_H), facecolor=PAPER)
            fig.text(0.055, 0.94, "HUNGARY TOURISM  /  DATA ANALYSIS",
                     fontsize=9, color=MUTED, weight="bold")
            fig.text(0.945, 0.94, slide["Section"].upper(),
                     fontsize=8.5, color=TEAL, weight="bold", ha="right")
            fig.text(0.055, 0.835, slide["title"].split(" — ", 1)[1],
                     fontsize=25, color=NAVY, weight="bold", va="top")
            fig.text(0.055, 0.755, _wrap(slide["Subtitle"], 110),
                     fontsize=11, color=MUTED, va="top")
            fig.patches.append(FancyBboxPatch(
                (0.055, 0.722), 0.89, 0.003, transform=fig.transFigure,
                boxstyle="round,pad=0", facecolor=LINE, edgecolor="none",
            ))

            figure_name = slide.get("Figure")
            if figure_name:
                figure_id = figure_name.strip("`").split("/")[-1].removesuffix(".png")
                figure_key = next(
                    key for key, path in figures.items() if path.stem == figure_id
                )
                ax = fig.add_axes((0.055, 0.19, 0.63, 0.48))
                ax.imshow(plt.imread(figures[figure_key]))
                ax.axis("off")
                fig.patches.append(FancyBboxPatch(
                    (0.71, 0.25), 0.235, 0.37, transform=fig.transFigure,
                    boxstyle="round,pad=0.018,rounding_size=0.018",
                    facecolor=WHITE, edgecolor=LINE, linewidth=0.7,
                ))
                fig.text(0.735, 0.565, "WHAT STANDS OUT",
                         fontsize=9, color=TEAL, weight="bold")
                fig.text(0.735, 0.52, _wrap(slide["Story"], 35),
                         fontsize=12, color=INK, va="top", linespacing=1.4)
                fig.text(0.735, 0.375, _wrap(slide["Finding"], 35),
                         fontsize=10, color=MUTED, va="top", linespacing=1.4)
            else:
                fig.text(0.07, 0.64, _wrap(slide["Story"], 45),
                         fontsize=16 if index == 1 else 14,
                         color=NAVY, va="top", linespacing=1.5)
                metrics = slide.get("Evidence cards", "")
                cards = [part.strip() for part in metrics.split(" || ") if part.strip()]
                if cards:
                    cols = 2 if len(cards) > 2 else len(cards)
                    x0, width, gap = 0.52, 0.41, 0.018
                    card_w = (width - (cols - 1) * gap) / cols
                    card_h = 0.16
                    y_start = 0.58
                    for j, card in enumerate(cards):
                        col, row = j % cols, j // cols
                        x, y = x0 + col * (card_w + gap), y_start - row * (card_h + 0.035)
                        lead, _, detail = card.partition(" — ")
                        fig.patches.append(FancyBboxPatch(
                            (x, y), card_w, card_h, transform=fig.transFigure,
                            boxstyle="round,pad=0.012,rounding_size=0.014",
                            facecolor=PALE_TEAL if j % 2 == 0 else WHITE,
                            edgecolor=LINE, linewidth=0.7,
                        ))
                        fig.text(x + 0.012, y + card_h - 0.04, lead,
                                 fontsize=10.5, color=TEAL, weight="bold", va="top")
                        fig.text(x + 0.012, y + card_h - 0.078, _wrap(detail, 20),
                                 fontsize=8.5, color=INK, va="top")
                if slide.get("Evidence"):
                    fig.patches.append(FancyBboxPatch(
                        (0.07, 0.18), 0.86, 0.13, transform=fig.transFigure,
                        boxstyle="round,pad=0.012,rounding_size=0.014",
                        facecolor=WHITE, edgecolor=LINE, linewidth=0.7,
                    ))
                    fig.text(0.09, 0.272, "EVIDENCE CHECK",
                             fontsize=8.5, color=TEAL, weight="bold", va="top")
                    fig.text(0.09, 0.235, _wrap(slide["Evidence"], 120),
                             fontsize=8.5, color=MUTED, va="top")

            fig.text(0.055, 0.09, _wrap(slide["Source"], 155),
                     fontsize=6.5, color=MUTED, va="bottom")
            fig.text(0.945, 0.035, f"{index:02d}  /  12",
                     fontsize=8, color=MUTED, ha="right")
            pdf.savefig(fig)
            plt.close(fig)


def _rgb(value: str) -> RGBColor:
    return RGBColor.from_string(value.lstrip("#"))


def _add_text(slide, text: str, x: float, y: float, w: float, h: float,
              size: int = 12, color: str = INK, bold: bool = False,
              align=PP_ALIGN.LEFT):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    frame = box.text_frame
    frame.clear()
    frame.word_wrap = True
    frame.auto_size = MSO_AUTO_SIZE.TEXT_TO_FIT_SHAPE
    frame.margin_left = Inches(0)
    frame.margin_right = Inches(0)
    frame.margin_top = Inches(0)
    frame.margin_bottom = Inches(0)
    frame.vertical_anchor = MSO_ANCHOR.TOP
    paragraph = frame.paragraphs[0]
    paragraph.alignment = align
    paragraph.space_after = Pt(0)
    run = paragraph.add_run()
    run.text = text
    run.font.name = "Arial"
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = _rgb(color)
    return box


def _add_card(slide, value: str, label: str, x: float, y: float, w: float, h: float, order: int):
    shape = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h)
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = _rgb(PALE_TEAL if order % 2 == 0 else WHITE)
    shape.line.color.rgb = _rgb(LINE)
    shape.line.width = Pt(0.8)
    _add_text(slide, value, x + 0.18, y + 0.14, w - 0.36, 0.35,
              size=18, color=TEAL, bold=True)
    _add_text(slide, label, x + 0.18, y + 0.54, w - 0.36, h - 0.64,
              size=10, color=INK)


def _render_pptx(slides: list[dict[str, str]], figures: dict[str, Path]) -> None:
    prs = Presentation()
    prs.slide_width = Inches(SLIDE_W)
    prs.slide_height = Inches(SLIDE_H)
    blank = prs.slide_layouts[6]

    for index, content in enumerate(slides, start=1):
        slide = prs.slides.add_slide(blank)
        slide.background.fill.solid()
        slide.background.fill.fore_color.rgb = _rgb(PAPER)
        _add_text(slide, "HUNGARY TOURISM  /  DATA ANALYSIS",
                  0.62, 0.32, 6.7, 0.25, size=9, color=MUTED, bold=True)
        _add_text(slide, content["Section"].upper(),
                  7.3, 0.32, 5.4, 0.25, size=8.5, color=TEAL,
                  bold=True, align=PP_ALIGN.RIGHT)
        _add_text(slide, content["title"].split(" — ", 1)[1],
                  0.62, 0.78, 12.1, 0.58, size=27, color=NAVY, bold=True)
        _add_text(slide, content["Subtitle"],
                  0.62, 1.42, 12.1, 0.38, size=11, color=MUTED)
        rule = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE, Inches(0.62), Inches(1.88),
            Inches(12.1), Inches(0.018)
        )
        rule.fill.solid()
        rule.fill.fore_color.rgb = _rgb(LINE)
        rule.line.fill.background()

        figure_name = content.get("Figure")
        if figure_name:
            figure_id = figure_name.strip("`").split("/")[-1].removesuffix(".png")
            figure_key = next(key for key, path in figures.items() if path.stem == figure_id)
            slide.shapes.add_picture(
                str(figures[figure_key]), Inches(0.55), Inches(2.1),
                width=Inches(8.55), height=Inches(4.5),
            )
            card = slide.shapes.add_shape(
                MSO_SHAPE.ROUNDED_RECTANGLE, Inches(9.32), Inches(2.25),
                Inches(3.35), Inches(4.05),
            )
            card.fill.solid()
            card.fill.fore_color.rgb = _rgb(WHITE)
            card.line.color.rgb = _rgb(LINE)
            _add_text(slide, "WHAT STANDS OUT", 9.58, 2.55, 2.85, 0.3,
                      size=10, color=TEAL, bold=True)
            _add_text(slide, content["Story"], 9.58, 2.98, 2.82, 1.62,
                      size=14, color=NAVY, bold=True)
            _add_text(slide, content["Finding"], 9.58, 4.82, 2.82, 1.15,
                      size=10, color=MUTED)
        else:
            _add_text(slide, content["Story"], 0.75, 2.28, 5.65, 1.58,
                      size=18 if index == 1 else 16, color=NAVY, bold=index == 1)
            metrics_string = content.get("Evidence cards", "")
            cards = [part.strip() for part in metrics_string.split(" || ") if part.strip()]
            if cards:
                cols = 2 if len(cards) > 2 else len(cards)
                rows = int(np.ceil(len(cards) / cols))
                x0, xwidth, gap = 6.85, 5.85, 0.18
                card_w = (xwidth - (cols - 1) * gap) / cols
                card_h = 1.1 if rows == 1 else 1.2
                y0 = 2.28
                for j, card_text in enumerate(cards):
                    col, row = j % cols, j // cols
                    value, _, label = card_text.partition(" — ")
                    _add_card(
                        slide, value, label,
                        x0 + col * (card_w + gap),
                        y0 + row * (card_h + 0.18),
                        card_w, card_h, j,
                    )
            if content.get("Evidence"):
                _add_text(slide, content["Evidence"], 0.75, 5.35, 11.8, 0.9,
                          size=11, color=MUTED)

        source_text = content["Source"]
        _add_text(slide, source_text, 0.62, 6.86, 11.4, 0.45,
                  size=6.5, color=MUTED)
        _add_text(slide, f"{index:02d}  /  12", 11.95, 7.13, 0.75, 0.18,
                  size=8, color=MUTED, align=PP_ALIGN.RIGHT)

    prs.save(REPORTS / "presentation.pptx")


def main() -> None:
    REPORTS.mkdir(parents=True, exist_ok=True)
    series = _load_series()
    stats = _summarize(series)
    figures = _draw_figures(series, stats)
    slides = _slides(stats)
    _draw_markdown(slides, figures)
    parsed = _parse_slides(SOURCE.read_text(encoding="utf-8"))
    _render_pdf(parsed, figures)
    _render_pptx(parsed, figures)
    print(
        f"Rendered 12-slide PowerPoint/PDF from {stats['observations']} "
        f"verified Eurostat months ({_format_date(stats['start'])}–"
        f"{_format_date(stats['end'])})."
    )
    print(
        f"2020 full-year change vs 2019: {_signed_pct(stats['drop_2020_pct'])}%; "
        f"2025 vs 2019: {_signed_pct(stats['change_2025_vs_2019_pct'])}%; "
        f"August/January mean ratio: {stats['aug_jan_ratio']:.2f}."
    )


if __name__ == "__main__":
    main()
