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

NAVY = "#102B3C"
INK = "#173246"
MUTED = "#5C7080"
TEAL = "#008C88"
PALE_TEAL = "#EAF3F5"
ORANGE = "#E8A656"
PALE_ORANGE = "#E7F4F2"
PAPER = "#F4F8FA"
LINE = "#DCE6EA"
WHITE = "#FFFFFF"
COVER = "#09202E"
COVER_PANEL = "#12384B"
COVER_CARD = "#27596C"
BLUE = "#437999"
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
        f"European Commission (Eurostat), tour_occ_nim; accessed {ACCESS_DATE}. "
        "Unit: number of nights. Selectors: freq=M, c_resid=TOTAL, unit=NR, "
        "nace_r2=I551, geo=HU. Reuse under the European Commission policy; "
        "attribute Eurostat; third-party rights may apply. "
        f"Table: {EUROSTAT_URL}"
    )


def _brief_source() -> str:
    return "Source: Eurostat, tour_occ_nim · Hungary · number of nights"


def _abs_pct(value: float) -> str:
    return f"{abs(value):.1f}"


def _signed_pct(value: float) -> str:
    return f"{value:+.1f}"


def _slides(stats: dict[str, object]) -> list[dict[str, object]]:
    source = _source_note()
    short_source = _brief_source()
    return [
        {
            "title": "Hungary tourism: monthly hotel nights",
            "section": "TOURISM DATA ANALYSIS",
            "layout": "cover",
            "subtitle": "A descriptive study of seasonality, disruption and recovery",
            "story": "Official Eurostat observations · Hungary · hotels and similar accommodation",
            "cards": [
                (f"{stats['start'].year}–{stats['end'].year}", "monthly span"),
                (str(stats["observations"]), "monthly observations"),
                ("HU", "national series"),
            ],
            "source": short_source,
        },
        {
            "title": "Research question",
            "section": "RESEARCH QUESTION",
            "layout": "question",
            "subtitle": "One comparable series; three descriptive comparisons.",
            "story": (
                "How did recorded monthly hotel nights in Hungary vary over time "
                "and across calendar months?"
            ),
            "questions": [
                ("01", "What month-to-month pattern appears in the series?"),
                ("02", "How did complete-year totals change around 2020 and 2025?"),
                ("03", "How do average August and January nights compare?"),
            ],
            "finding": "Observational data · country-level total · no causal claim",
            "source": short_source,
        },
        {
            "title": "One official source, one consistent definition",
            "section": "DATA SOURCES",
            "layout": "sources",
            "subtitle": "The deck analyzes a single Eurostat monthly series.",
            "story": "Monthly nights spent at tourist accommodation establishments.",
            "cards": [
                ("01", "EUROSTAT", "European Commission · dataset tour_occ_nim"),
                ("02", "SELECTED MEASURE", "Hotels and similar accommodation · I551"),
                ("03", "SCOPE", "Hungary (HU) · monthly · nights (NR)"),
            ],
            "finding": (
                "Exact selectors: freq=M · c_resid=TOTAL · unit=NR · "
                "nace_r2=I551 · geo=HU. No KSH values or unlike frequencies are mixed."
            ),
            "source": source,
        },
        {
            "title": "From source response to an analysis-ready series",
            "section": "DATA INTEGRATION",
            "layout": "steps",
            "subtitle": "A reproducible preparation sequence keeps the comparison consistent.",
            "story": "One row per month, with the original observed night count.",
            "steps": [
                ("1", "Acquire", "Retrieve the official Eurostat JSON-stat response."),
                ("2", "Expand", "Parse dimensions, month labels and numeric values."),
                ("3", "Select", "Apply the five documented category codes."),
                ("4", "Validate", "Check month continuity, duplicates and nonnegative counts."),
            ],
            "finding": "Output schema: period + nights · no filling or interpolation",
            "source": short_source,
        },
        {
            "title": "We checked the data before comparing",
            "section": "DATA QUALITY",
            "layout": "quality",
            "subtitle": "The source contains a continuous national monthly series.",
            "story": "Coverage: January 2015 to September 2026.",
            "cards": [
                (str(stats["observations"]), "selected monthly observations"),
                ("0", "duplicate months"),
                ("0", "missing months within coverage"),
            ],
            "finding": (
                "132 months form 11 complete years (2015–2025). The nine observed "
                "months of 2026 are partial and excluded from full-year comparisons."
            ),
            "source": short_source,
        },
        {
            "title": "What does the monthly series look like?",
            "section": "EXPLORATORY ANALYSIS",
            "layout": "trend",
            "subtitle": "Monthly observations show the full seasonal shape; 2026 ends in September.",
            "figure": "trend",
            "story": (
                f"The highest observation was {_millions(stats['peak_value'])} "
                f"in {_format_date(stats['peak_period'])}."
            ),
            "finding": (
                f"The lowest was {_millions(stats['low_value'], 3)} in "
                f"{_format_date(stats['low_period'])}. A recurring summer rise is "
                "visible; the chart does not explain its causes."
            ),
            "source": short_source,
        },
        {
            "title": "Two different patterns in the data",
            "section": "COMPARATIVE ANALYSIS",
            "layout": "paired",
            "subtitle": "Full-year totals and month-of-year averages answer different questions.",
            "story": "The annual series captures disruption and recovery; calendar-month averages reveal seasonality.",
            "figure": "annual",
            "figure2": "seasonality",
            "captions": [
                ("ANNUAL TOTALS", f"2020: −{_abs_pct(stats['drop_2020_pct'])}% vs 2019"),
                ("MONTHLY AVERAGES", f"August / January: {stats['aug_jan_ratio']:.2f}×"),
            ],
            "finding": (
                "Annual totals use complete years only. Month averages use 11 "
                "observations per calendar month, 2015–2025."
            ),
            "source": short_source,
        },
        {
            "title": "How we made fair comparisons",
            "section": "ANALYTICAL APPROACH",
            "layout": "steps",
            "subtitle": "We compared like periods from the same selected series.",
            "story": "No regression or forecasting model was fitted; the question is descriptive.",
            "steps": [
                ("01", "Fix the series", "Keep geography, frequency, unit and accommodation constant."),
                ("02", "Sum full years", "Add January–December values for each complete year."),
                ("03", "Average by month", "Compare each calendar month across 2015–2025."),
                ("04", "Limit interpretation", "Describe observed differences; do not infer causes."),
            ],
            "finding": "The partial 2026 year is not treated as an annual total.",
            "source": short_source,
        },
        {
            "title": "Main results",
            "section": "RESULTS",
            "layout": "results",
            "subtitle": "Every comparison is calculated from the selected Eurostat series.",
            "story": "Nights are shown in millions; the figures use the same national hotel definition.",
            "rows": [
                ("2019 → 2020", "Full-year nights", "25.81m → 11.00m", f"−{_abs_pct(stats['drop_2020_pct'])}%"),
                ("2019 → 2025", "Full-year nights", f"{_millions(stats['annual_2019'])} → {_millions(stats['annual_2025'])}", f"{_signed_pct(stats['change_2025_vs_2019_pct'])}%"),
                ("January → August", "Mean monthly nights", f"{_millions(stats['jan_mean'])} → {_millions(stats['aug_mean'])}", f"{stats['aug_jan_ratio']:.2f}×"),
            ],
            "finding": "Annual totals use full calendar years; monthly means use 11 years of observations.",
            "source": short_source,
        },
        {
            "title": "What can — and cannot — be concluded",
            "section": "INTERPRETATION",
            "layout": "interpretation",
            "subtitle": "The result is useful when its boundaries are clear.",
            "story": "The series supports descriptive comparisons of recorded hotel nights.",
            "left": [
                "A sharp 2020 decline and 2025 total slightly above 2019.",
                "A large average difference between August and January.",
                "A consistent national measure for hotels and similar accommodation.",
            ],
            "right": [
                "Why tourism changed, or what caused the recovery.",
                "Visitor counts, trip purposes, spending or all accommodation.",
                "Regional differences; the selected series is national.",
            ],
            "finding": (
                "2026 is partial through September. Eurostat definitions and values "
                "can be revised; these are not forecasts."
            ),
            "source": short_source,
        },
        {
            "title": "A practical way to explore the data",
            "section": "REPRODUCIBLE WORKFLOW",
            "layout": "explorer",
            "subtitle": "An illustrative static analysis preview — not a live dashboard.",
            "story": "The same series can be regenerated from the course repository.",
            "figure": "trend",
            "cards": [
                ("INPUT", "Official Eurostat response"),
                ("FILTER", "HU · monthly · I551"),
                ("CHECK", "Continuous month index"),
                ("OUTPUT", "Figures · editable deck · PDF"),
            ],
            "finding": (
                "Run `python -m src.run_pipeline`, then "
                "`python -m src.generate_deliverables` from the repository root."
            ),
            "source": short_source,
        },
        {
            "title": "What did we learn?",
            "section": "MAJOR FINDINGS",
            "layout": "conclusion",
            "subtitle": "Three verified findings from one consistent series.",
            "story": "Monthly observations tell a clear descriptive story; they do not establish causes.",
            "findings": [
                (f"2020 full-year hotel nights fell {_abs_pct(stats['drop_2020_pct'])}% vs 2019.", ""),
                (f"2025 finished {_signed_pct(stats['change_2025_vs_2019_pct'])}% above 2019.", ""),
                (f"August averaged {stats['aug_jan_ratio']:.2f}× January nights (2015–2025).", ""),
            ],
            "source": short_source,
        },
    ]


def _encode_records(records: list[tuple[str, ...]], separator: str = " :: ") -> str:
    return " || ".join(
        separator.join(str(item) for item in record if str(item))
        for record in records
    )


def _draw_markdown(slides: list[dict[str, object]], figures: dict[str, Path]) -> None:
    lines = [
        "# Hungary Tourism Research Presentation",
        "## A 12-slide Eurostat study: question, data, analysis and findings",
        "",
        "This editable presentation follows the visual and storytelling structure "
        "of the supplied research-project example, using tourism content only. "
        "It is based on one official Eurostat series; the figures contain observed "
        "data, not simulations. No KSH values or archived legacy model results are used.",
        "",
    ]
    for index, slide in enumerate(slides, start=1):
        lines.extend(
            [
                f"### Slide {index} — {slide['title']}",
                f"**Section:** {slide['section']}",
                f"**Layout:** {slide['layout']}",
                f"**Subtitle:** {slide['subtitle']}",
                f"**Story:** {slide['story']}",
            ]
        )
        for field in ("cards", "questions", "steps", "captions", "rows", "left", "right", "findings"):
            if slide.get(field):
                lines.append(
                    f"**{field.title()}:** "
                    + _encode_records(
                        [
                            tuple(item) if isinstance(item, (tuple, list)) else (str(item),)
                            for item in slide[field]
                        ]
                    )
                )
        for figure_field in ("figure", "figure2"):
            if slide.get(figure_field):
                figure = str(slide[figure_field])
                label = "Figure" if figure_field == "figure" else "Figure 2"
                lines.append(f"**{label}:** `figures/{figures[figure].name}`")
        if slide.get("finding"):
            lines.append(f"**Finding:** {slide['finding']}")
        lines.extend([f"**Source:** {slide['source']}", ""])
    SOURCE.write_text("\n".join(lines), encoding="utf-8")


def _parse_slides(markdown: str) -> list[dict[str, str]]:
    sections = [
        section.strip()
        for section in markdown.split("### Slide ")[1:]
        if section.strip()
    ]
    slides = []
    required = ("Section", "Layout", "Subtitle", "Story", "Source")
    for index, section in enumerate(sections, start=1):
        title, _, body = section.partition("\n")
        slide: dict[str, str] = {"title": title.strip()}
        for line in body.splitlines():
            label, separator, value = line.partition(":")
            if separator:
                slide[label.strip().strip("*")] = value.strip().lstrip("* ").rstrip("* ")
        missing = [key for key in required if not slide.get(key)]
        if missing:
            raise ValueError(
                f"Slide {index} is missing required fields: {', '.join(missing)}"
            )
        if not title.strip().startswith(f"{index} — "):
            raise ValueError(f"Slide {index} is not in numbered presentation order")
        slides.append(slide)
    if len(slides) != 12:
        raise ValueError(f"Expected 12 presentation slides, found {len(slides)}")
    return slides


def _records(slide: dict[str, str], field: str, separator: str = " :: ") -> list[list[str]]:
    return [
        [part.strip() for part in item.split(separator)]
        for item in slide.get(field.title(), "").split(" || ")
        if item.strip()
    ]


def _wrap(text: str, width: int) -> str:
    return textwrap.fill(text, width=width, break_long_words=False, break_on_hyphens=False)


class _PptxCanvas:
    def __init__(self, slide):
        self.slide = slide

    def rect(self, x, y, w, h, fill, line=None, rounded=False):
        shape = self.slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE,
            Inches(x), Inches(y), Inches(w), Inches(h),
        )
        shape.fill.solid()
        shape.fill.fore_color.rgb = _rgb(fill)
        if line:
            shape.line.color.rgb = _rgb(line)
            shape.line.width = Pt(0.8)
        else:
            shape.line.fill.background()
        return shape

    def text(self, value, x, y, w, h, size=12, color=INK, bold=False, align="left"):
        box = self.slide.shapes.add_textbox(
            Inches(x), Inches(y), Inches(w), Inches(h)
        )
        frame = box.text_frame
        frame.clear()
        frame.word_wrap = True
        frame.auto_size = MSO_AUTO_SIZE.TEXT_TO_FIT_SHAPE
        frame.margin_left = Inches(0.02)
        frame.margin_right = Inches(0.02)
        frame.margin_top = Inches(0.01)
        frame.margin_bottom = Inches(0.01)
        frame.vertical_anchor = MSO_ANCHOR.TOP
        paragraph = frame.paragraphs[0]
        paragraph.alignment = {
            "left": PP_ALIGN.LEFT,
            "center": PP_ALIGN.CENTER,
            "right": PP_ALIGN.RIGHT,
        }[align]
        paragraph.space_after = Pt(0)
        run = paragraph.add_run()
        run.text = value
        run.font.name = "Aptos"
        run.font.size = Pt(size)
        run.font.bold = bold
        run.font.color.rgb = _rgb(color)
        return box

    def image(self, path, x, y, w, h):
        self.slide.shapes.add_picture(
            str(path), Inches(x), Inches(y), width=Inches(w), height=Inches(h)
        )


class _MatplotlibCanvas:
    def __init__(self, fig):
        self.fig = fig

    def rect(self, x, y, w, h, fill, line=None, rounded=False):
        left, bottom = x / SLIDE_W, 1 - (y + h) / SLIDE_H
        self.fig.patches.append(
            FancyBboxPatch(
                (left, bottom),
                w / SLIDE_W,
                h / SLIDE_H,
                transform=self.fig.transFigure,
                boxstyle="round,pad=0.002,rounding_size=0.012" if rounded else "square,pad=0",
                facecolor=fill,
                edgecolor=line or fill,
                linewidth=0.8 if line else 0,
            )
        )

    def text(self, value, x, y, w, h, size=12, color=INK, bold=False, align="left"):
        chars = max(8, int(w * 72 / (size * 0.53)))
        wrapped = "\n".join(
            _wrap(paragraph, chars) if paragraph else ""
            for paragraph in value.splitlines()
        )
        anchor_x = x if align == "left" else x + w / 2 if align == "center" else x + w
        self.fig.text(
            anchor_x / SLIDE_W,
            1 - y / SLIDE_H,
            wrapped,
            fontsize=size,
            color=color,
            fontname="DejaVu Sans",
            weight="bold" if bold else "normal",
            ha=align,
            va="top",
            linespacing=1.16,
        )

    def image(self, path, x, y, w, h):
        ax = self.fig.add_axes(
            (x / SLIDE_W, 1 - (y + h) / SLIDE_H, w / SLIDE_W, h / SLIDE_H)
        )
        ax.set_zorder(2)
        ax.imshow(plt.imread(path), aspect="auto")
        ax.axis("off")


def _rgb(value: str) -> RGBColor:
    return RGBColor.from_string(value.lstrip("#"))


def _figure_path(slide: dict[str, str], field: str, figures: dict[str, Path]) -> Path:
    figure_id = Path(slide[field].strip("`")).stem
    for path in figures.values():
        if path.stem == figure_id or path.stem == slide[field]:
            return path
    raise ValueError(f"Slide figure {slide[field]!r} is not available")


def _common_header(canvas, content: dict[str, str], index: int) -> None:
    canvas.rect(0, 0, SLIDE_W, 0.09, TEAL)
    canvas.text(content["Section"].upper(), 0.68, 0.34, 6.0, 0.22, 10, TEAL, True)
    canvas.text(content["title"].split(" — ", 1)[1], 0.66, 0.81, 12.0, 0.52, 28, NAVY, True)
    canvas.text(content["Subtitle"], 0.68, 1.39, 11.95, 0.35, 12, MUTED)
    canvas.text("HUNGARY TOURISM  /  DATA ANALYSIS  /  EUROSTAT", 0.67, 7.18, 8.5, 0.16, 8, MUTED, True)
    canvas.text(f"{index:02d}  /  12", 11.78, 7.16, 0.88, 0.18, 9, MUTED, False, "right")


def _draw_cover(canvas, content: dict[str, str]) -> None:
    canvas.rect(0, 0, SLIDE_W, SLIDE_H, COVER)
    canvas.rect(0, 0, 0.14, SLIDE_H, ORANGE)
    canvas.rect(10.44, 0, SLIDE_W - 10.44, SLIDE_H, COVER_PANEL)
    canvas.rect(0.68, 0.63, 2.7, 0.32, TEAL, rounded=True)
    canvas.text("TOURISM DATA ANALYSIS", 0.84, 0.69, 2.42, 0.2, 10, WHITE, True)
    canvas.text("HUNGARY", 0.83, 1.61, 8.8, 0.63, 36, WHITE, True)
    canvas.text("MONTHLY HOTEL NIGHTS", 0.83, 2.28, 9.4, 0.72, 32, WHITE, True)
    canvas.text(content["Subtitle"], 0.85, 3.11, 9.7, 0.48, 17, "#C5D7E0")
    cards = _records(content, "Cards")
    positions = [(0.84, 2.7), (3.8, 2.8), (6.86, 2.8)]
    for (value, label), (x, w) in zip(cards, positions):
        canvas.rect(x, 3.99, w, 0.48, COVER_CARD, rounded=True)
        canvas.text(f"{value}  ·  {label}", x + 0.12, 4.11, w - 0.24, 0.24, 10, WHITE, True)
    canvas.text(content["Story"], 0.92, 5.28, 9.6, 0.7, 18, "#E3EEF2", True)
    canvas.text(content["Source"], 0.94, 6.52, 9.3, 0.28, 9, "#B7CBD5")


def _draw_conclusion(canvas, content: dict[str, str]) -> None:
    canvas.rect(0, 0, SLIDE_W, SLIDE_H, COVER)
    canvas.rect(0, 0, 0.16, SLIDE_H, TEAL)
    canvas.text(content["title"].split(" — ", 1)[1], 0.9, 1.28, 10.86, 0.64, 34, WHITE, True)
    for index, record in enumerate(_records(content, "Findings")):
        finding = record[0]
        y = 2.42 + index * 0.99
        canvas.rect(0.88, y, 11.53, 0.79, "#173B4C", rounded=True)
        canvas.text(f"{index + 1:02d}", 1.08, y + 0.18, 0.55, 0.35, 17, ORANGE, True)
        canvas.text(finding, 1.82, y + 0.18, 10.17, 0.46, 18, WHITE, True)
    canvas.text("Thank you", 0.91, 6.05, 11.3, 0.56, 30, WHITE, True)
    canvas.text(content["Source"], 0.94, 6.9, 10.6, 0.2, 8, "#B7CBD5")


def _draw_slide(canvas, content: dict[str, str], index: int, figures: dict[str, Path]) -> None:
    layout = content["Layout"].lower()
    if layout == "cover":
        _draw_cover(canvas, content)
        return
    if layout == "conclusion":
        _draw_conclusion(canvas, content)
        return

    _common_header(canvas, content, index)
    story = content["Story"]
    finding = content.get("Finding", "")

    if layout == "question":
        canvas.rect(0.69, 2.13, 4.1, 3.56, NAVY, rounded=True)
        canvas.text("THE CENTRAL QUESTION", 0.98, 2.46, 3.48, 0.28, 12, ORANGE, True)
        canvas.text(story, 0.98, 2.98, 3.47, 1.92, 23, WHITE, True)
        for i, (number, question) in enumerate(_records(content, "Questions")):
            y = 2.11 + i * 1.2
            canvas.rect(5.15, y, 7.45, 1.04, WHITE, LINE, True)
            canvas.rect(5.42, y + 0.29, 0.63, 0.36, TEAL, rounded=True)
            canvas.text(number, 5.42, y + 0.34, 0.63, 0.22, 10, WHITE, True, "center")
            canvas.text(question, 6.3, y + 0.2, 5.95, 0.65, 17, NAVY, i == 2)
        canvas.rect(5.17, 6.17, 4.7, 0.36, PALE_TEAL, rounded=True)
        canvas.text(finding, 5.33, 6.23, 4.45, 0.23, 10, TEAL, True)

    elif layout == "sources":
        accents = [TEAL, BLUE, ORANGE]
        for i, (number, heading, detail) in enumerate(_records(content, "Cards")):
            x = 0.68 + i * 4.25
            canvas.rect(x, 2.13, 3.88, 3.86, WHITE, LINE, True)
            canvas.rect(x, 2.13, 3.88, 0.14, accents[i])
            canvas.text(number, x + 0.23, 2.5, 3.4, 0.45, 24, accents[i], True)
            canvas.text(heading, x + 0.23, 3.13, 3.4, 0.36, 16, NAVY, True)
            canvas.text(detail, x + 0.23, 3.68, 3.4, 1.1, 14, INK)
        canvas.rect(0.81, 6.3, 11.7, 0.42, NAVY, rounded=True)
        canvas.text(finding, 0.98, 6.37, 11.35, 0.27, 11, WHITE, True)

    elif layout == "steps":
        steps = _records(content, "Steps")
        for i, (number, heading, detail) in enumerate(steps):
            x = 0.72 + i * 3.14
            accent = ORANGE if i == 3 else TEAL
            canvas.rect(x, 2.24, 2.9, 2.52, WHITE, LINE, True)
            canvas.rect(x, 2.24, 2.9, 0.1, accent)
            canvas.text(number, x + 0.21, 2.62, 2.45, 0.5, 24, accent, True)
            canvas.text(heading, x + 0.21, 3.3, 2.47, 0.38, 17, NAVY, True)
            canvas.text(detail, x + 0.21, 3.83, 2.47, 0.72, 12, INK)
            if i < 3:
                canvas.text("›", x + 2.96, 3.13, 0.18, 0.4, 19, MUTED, True, "center")
        canvas.rect(1.33, 5.36, 10.66, 0.86, NAVY, rounded=True)
        canvas.text(story, 1.6, 5.53, 10.1, 0.26, 13, WHITE, True, "center")
        canvas.text(finding, 1.55, 5.88, 10.25, 0.22, 10, "#C5D7E0", False, "center")

    elif layout == "quality":
        cards = _records(content, "Cards")
        for i, (value, label) in enumerate(cards):
            x = 0.71 + i * 4.24
            canvas.rect(x, 2.15, 3.9, 2.27, WHITE, LINE, True)
            canvas.text(value, x + 0.13, 2.41, 3.62, 0.73, 32, NAVY, True)
            canvas.text(label.upper(), x + 0.13, 3.31, 3.62, 0.31, 12, TEAL, True)
            canvas.text("Validated monthly series", x + 0.13, 3.78, 3.62, 0.28, 11, MUTED)
        canvas.rect(0.76, 4.99, 11.84, 1.1, PALE_TEAL, rounded=True)
        canvas.text("COMPLETE YEARS", 1.04, 5.19, 2.35, 0.25, 11, TEAL, True)
        canvas.text(finding, 3.35, 5.16, 8.9, 0.62, 12, INK)

    elif layout == "trend":
        canvas.rect(0.7, 2.2, 8.0, 3.98, WHITE, LINE, True)
        canvas.image(_figure_path(content, "Figure", figures), 1.06, 2.2, 7.28, 4.0)
        canvas.rect(9.0, 2.2, 3.62, 3.98, WHITE, LINE, True)
        canvas.text("WHAT STANDS OUT", 9.25, 2.52, 3.12, 0.3, 12, TEAL, True)
        canvas.text(story, 9.25, 3.03, 3.12, 1.0, 17, NAVY, True)
        canvas.text(finding, 9.25, 4.25, 3.12, 1.27, 12, MUTED)

    elif layout == "paired":
        for i, (figure_field, caption) in enumerate(
            (("Figure", _records(content, "Captions")[0]),
             ("Figure 2", _records(content, "Captions")[1]))
        ):
            x = 0.7 + i * 6.05
            canvas.rect(x, 2.1, 5.8, 3.98, WHITE, LINE, True)
            canvas.image(_figure_path(content, figure_field, figures), x + 0.1, 2.25, 5.6, 3.08)
            canvas.text(caption[0], x + 0.2, 5.47, 5.35, 0.27, 11, NAVY, True)
            canvas.text(caption[1], x + 0.2, 5.76, 5.35, 0.24, 10, TEAL, True)
        canvas.text(finding, 0.82, 6.35, 11.7, 0.35, 10, MUTED)

    elif layout == "results":
        canvas.rect(0.8, 2.05, 11.75, 0.55, NAVY, rounded=True)
        headers = [("COMPARISON", 1.0, 2.0), ("MEASURE", 3.18, 2.0),
                   ("OBSERVED VALUES", 5.45, 3.65), ("CHANGE", 9.55, 2.6)]
        for label, x, w in headers:
            canvas.text(label, x, 2.22, w, 0.2, 10, WHITE, True)
        for i, row in enumerate(_records(content, "Rows")):
            y = 2.68 + i * 0.78
            canvas.rect(0.8, y, 11.75, 0.68, PALE_TEAL if i == 1 else WHITE, LINE)
            positions = [(1.0, 2.0), (3.18, 2.0), (5.45, 3.65), (9.55, 2.6)]
            for cell, (x, w) in zip(row, positions):
                canvas.text(cell, x, y + 0.18, w, 0.34, 13, TEAL if x == 9.55 else NAVY, x in (1.0, 9.55))
        canvas.rect(0.81, 5.78, 11.74, 0.62, PALE_TEAL, rounded=True)
        canvas.text(finding, 1.04, 5.96, 11.2, 0.28, 11, INK, True)

    elif layout == "interpretation":
        canvas.rect(0.72, 2.15, 5.85, 3.9, WHITE, LINE, True)
        canvas.rect(6.78, 2.15, 5.85, 3.9, WHITE, LINE, True)
        canvas.rect(0.72, 2.15, 5.85, 0.58, TEAL, rounded=True)
        canvas.rect(6.78, 2.15, 5.85, 0.58, NAVY, rounded=True)
        canvas.text("WHAT THE SERIES SHOWS", 0.98, 2.34, 5.3, 0.25, 12, WHITE, True)
        canvas.text("WHAT IT CANNOT SHOW", 7.04, 2.34, 5.3, 0.25, 12, WHITE, True)
        for i, record in enumerate(_records(content, "Left")):
            item = record[0]
            y = 3.0 + i * 0.86
            canvas.text(f"0{i + 1}", 0.98, y, 0.42, 0.28, 11, TEAL, True)
            canvas.text(item, 1.52, y, 4.72, 0.62, 12, INK)
        for i, record in enumerate(_records(content, "Right")):
            item = record[0]
            y = 3.0 + i * 0.86
            canvas.text("•", 7.04, y, 0.34, 0.3, 15, ORANGE, True)
            canvas.text(item, 7.48, y, 4.82, 0.62, 12, INK)
        canvas.rect(0.82, 6.26, 11.7, 0.44, PALE_TEAL, rounded=True)
        canvas.text(finding, 1.04, 6.34, 11.3, 0.26, 10, MUTED)

    elif layout == "explorer":
        canvas.rect(0.73, 2.02, 7.64, 4.42, WHITE, LINE, True)
        canvas.rect(0.73, 2.02, 7.64, 0.53, NAVY, rounded=True)
        canvas.text("HUNGARY TOURISM  /  STATIC DATA PREVIEW", 0.94, 2.17, 7.18, 0.22, 10, WHITE, True)
        canvas.rect(0.93, 2.78, 1.84, 3.38, PALE_TEAL, rounded=True)
        for i, (label, value) in enumerate(
            [("COUNTRY", "Hungary"), ("PERIOD", "2015–2026"), ("FREQUENCY", "Monthly")]
        ):
            y = 3.02 + i * 0.87
            canvas.text(label, 1.08, y, 1.5, 0.22, 9, TEAL, True)
            canvas.rect(1.08, y + 0.3, 1.49, 0.39, WHITE, LINE, True)
            canvas.text(value, 1.18, y + 0.38, 1.28, 0.22, 10, INK)
        canvas.image(_figure_path(content, "Figure", figures), 3.0, 2.85, 5.0, 2.75)
        canvas.text("Illustrative layout · not a live dashboard", 3.0, 5.83, 5.0, 0.22, 9, MUTED)
        cards = _records(content, "Cards")
        for i, (label, detail) in enumerate(cards):
            y = 2.05 + i * 0.89
            canvas.rect(8.67, y, 3.9, 0.74, WHITE, LINE, True)
            canvas.rect(8.67, y, 0.05, 0.74, ORANGE if i == 3 else TEAL)
            canvas.text(label, 8.92, y + 0.13, 3.35, 0.2, 9, TEAL, True)
            canvas.text(detail, 8.92, y + 0.35, 3.35, 0.28, 11, NAVY, True)
        canvas.text(finding, 8.75, 5.76, 3.7, 0.66, 9, MUTED)

    else:
        raise ValueError(f"Unsupported slide layout: {layout}")

    if layout not in ("sources", "quality", "steps", "paired", "results", "interpretation", "explorer"):
        canvas.text(content["Source"], 0.8, 6.63, 11.5, 0.24, 8, MUTED)
    elif layout == "steps":
        canvas.text(content["Source"], 0.8, 6.62, 11.5, 0.2, 8, MUTED)
    elif layout == "sources":
        canvas.text(content["Source"], 0.8, 6.75, 11.5, 0.36, 7, MUTED)
    elif layout == "paired":
        canvas.text(content["Source"], 0.8, 6.77, 11.5, 0.18, 7, MUTED)
    elif layout == "results":
        canvas.text(content["Source"], 0.8, 6.77, 11.5, 0.18, 7, MUTED)
    elif layout == "interpretation":
        canvas.text(content["Source"], 0.8, 6.78, 11.5, 0.18, 7, MUTED)
    elif layout == "explorer":
        canvas.text(content["Source"], 0.8, 6.78, 11.5, 0.18, 7, MUTED)


def _render_pdf(
    slides: list[dict[str, str]],
    figures: dict[str, Path],
    preview_dir: Path | None = None,
) -> None:
    if preview_dir:
        preview_dir.mkdir(parents=True, exist_ok=True)
    with PdfPages(REPORTS / "presentation.pdf") as pdf:
        for index, content in enumerate(slides, start=1):
            facecolor = COVER if content["Layout"].lower() in ("cover", "conclusion") else PAPER
            fig = plt.figure(figsize=(SLIDE_W, SLIDE_H), facecolor=facecolor)
            canvas = _MatplotlibCanvas(fig)
            _draw_slide(canvas, content, index, figures)
            pdf.savefig(fig, facecolor=facecolor)
            if preview_dir:
                fig.savefig(preview_dir / f"slide-{index:02}.png", dpi=100, facecolor=facecolor)
            plt.close(fig)


def _render_pptx(slides: list[dict[str, str]], figures: dict[str, Path]) -> None:
    prs = Presentation()
    prs.slide_width = Inches(SLIDE_W)
    prs.slide_height = Inches(SLIDE_H)
    blank = prs.slide_layouts[6]

    for index, content in enumerate(slides, start=1):
        slide = prs.slides.add_slide(blank)
        slide.background.fill.solid()
        slide.background.fill.fore_color.rgb = _rgb(
            COVER if content["Layout"].lower() in ("cover", "conclusion") else PAPER
        )
        _draw_slide(_PptxCanvas(slide), content, index, figures)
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
