# Hungary Tourism Data Science
## Official Eurostat results: data → question → methods → findings

This generated slide transcript and the editable PowerPoint/PDF use the official Eurostat national monthly series selected below. Deck copy and generation are maintained in `src/generate_deliverables.py`. The charts contain observed data, not simulations. No KSH values or archived legacy model results are used.

### Slide 1 — Hungary tourism, through the data lens
**Section:** COUNTRY STUDY  /  DATA ANALYSIS
**Subtitle:** A sourced look at monthly hotel nights — not an invented tourism story
**Story:** What does one consistent official series tell us about the rhythm of tourism in Hungary?
**Evidence:** A focused, reproducible study built from Eurostat observations.
**Evidence cards:** 141 — monthly observations || 2015–2026 — through September || 1 series — national hotel nights
**Source:** Source: European Commission (Eurostat), dataset tour_occ_nim; accessed 30 November 2026. Unit: number of nights. Reuse under the European Commission reuse policy; attribution required, third-party rights may apply.

### Slide 2 — Start with one documented source
**Section:** 01  /  DATA SOURCES
**Subtitle:** The source inventory points us to the data; this deck analyzes one compatible series.
**Story:** Eurostat’s monthly tourism table records nights at tourist accommodation establishments. We select Hungary’s national total for hotels and similar accommodation.
**Evidence:** KSH county data and annual economic indicators are not mixed into this national monthly series. No KSH values are redistributed.
**Evidence cards:** EUROSTAT — provider || tour_occ_nim — dataset || Monthly — frequency || Nights — unit: number
**Source:** Source: European Commission (Eurostat), dataset tour_occ_nim; accessed 30 November 2026. Unit: number of nights. Reuse under the European Commission reuse policy; attribution required, third-party rights may apply.

### Slide 3 — Research question: one comparable series
**Section:** 02  /  RESEARCH QUESTION
**Subtitle:** Keep the scope narrow enough that the answer can be checked.
**Story:** How did recorded monthly hotel nights in Hungary vary over time and across calendar months in the selected Eurostat series?
**Evidence:** Exact selectors: freq=M · c_resid=TOTAL · unit=NR · nace_r2=I551 · geo=HU. This is a question, not a causal claim.
**Evidence cards:** TIME — 2015-01 to 2026-09 || PLACE — Hungary (HU) || CATEGORY — Hotels and similar accommodation
**Source:** Source: European Commission (Eurostat), dataset tour_occ_nim; accessed 30 November 2026. Unit: number of nights. Reuse under the European Commission reuse policy; attribution required, third-party rights may apply.

### Slide 4 — Clean first; then trust the comparison
**Section:** 03  /  PREPARATION
**Subtitle:** From provider response to a validated month-by-month series.
**Story:** The pipeline expands the official JSON-stat dimensions, parses dates and counts, normalizes category codes, then applies the documented series selectors.
**Evidence:** Continuous coverage: January 2015 to September 2026. No missing observations were filled or interpolated.
**Evidence cards:** 141 — selected months || 0 — duplicate months || 0 — missing months in coverage
**Source:** Source: European Commission (Eurostat), dataset tour_occ_nim; accessed 30 November 2026. Unit: number of nights. Reuse under the European Commission reuse policy; attribution required, third-party rights may apply.

### Slide 5 — The monthly series has a clear summer crest
**Section:** 04  /  RESULTS
**Subtitle:** All selected monthly observations; the final year is partial.
**Story:** The line shows observed nights for each month. The highest observation was 3.34m in August 2025; the lowest was 0.065m in April 2020.
**Figure:** `figures/hungary_monthly_hotel_nights.png`
**Finding:** The repeated summer rise is visible across the series. The 2026 line ends in September; it is not a full-year total.
**Source:** Source: European Commission (Eurostat), dataset tour_occ_nim; accessed 30 November 2026. Unit: number of nights. Reuse under the European Commission reuse policy; attribution required, third-party rights may apply.

### Slide 6 — Annual totals show a sharp 2020 break
**Section:** 04  /  RESULTS
**Subtitle:** Compare like with like: this chart includes complete calendar years only.
**Story:** Total nights fell 57.4% in 2020 versus 2019 (25.81m to 11.00m). By 2025 the total was 26.39m, +2.3% versus 2019.
**Figure:** `figures/hungary_full_year_hotel_nights.png`
**Finding:** These are observed changes over time. The chart alone does not identify why they occurred.
**Source:** Source: European Commission (Eurostat), dataset tour_occ_nim; accessed 30 November 2026. Unit: number of nights. Reuse under the European Commission reuse policy; attribution required, third-party rights may apply.

### Slide 7 — August is the strongest average month
**Section:** 04  /  RESULTS
**Subtitle:** Mean by calendar month across 11 complete years, 2015–2025.
**Story:** August averaged 3.00m nights, compared with 1.21m in January — 2.47 times as many.
**Figure:** `figures/hungary_average_nights_by_month.png`
**Finding:** Each bar averages 11 observations. The period includes the unusual 2020–2021 years, which also shape the mean.
**Source:** Source: European Commission (Eurostat), dataset tour_occ_nim; accessed 30 November 2026. Unit: number of nights. Reuse under the European Commission reuse policy; attribution required, third-party rights may apply.

### Slide 8 — What is the answer to our question?
**Section:** 05  /  ANSWERS
**Subtitle:** Three findings from the same national series.
**Story:** The monthly record shows a recurring summer peak, a large 2020 decline in the annual total, and a 2025 total above 2019.
**Evidence:** The 2025 full-year total was also +26.6% versus 2015. These are descriptive comparisons, not forecasts.
**Evidence cards:** AUGUST — 3.00m average nights || 2020 — 57.4% below 2019 || 2025 — +2.3% vs 2019
**Source:** Source: European Commission (Eurostat), dataset tour_occ_nim; accessed 30 November 2026. Unit: number of nights. Reuse under the European Commission reuse policy; attribution required, third-party rights may apply.

### Slide 9 — The numbers describe a pattern, not its cause
**Section:** 06  /  INTERPRETATION
**Subtitle:** A useful result stays inside the boundaries of its data.
**Story:** We can describe when recorded nights were higher or lower and how complete-year totals changed. We cannot infer from this series what caused those changes.
**Evidence:** The count is for hotels and similar accommodation under Eurostat category I551, not every visitor, trip, or bed-night in Hungary.
**Evidence cards:** OBSERVATIONAL — not a causal design || NATIONAL — no county comparisons || HOTELS — not all accommodation
**Source:** Source: European Commission (Eurostat), dataset tour_occ_nim; accessed 30 November 2026. Unit: number of nights. Reuse under the European Commission reuse policy; attribution required, third-party rights may apply.

### Slide 10 — What the data cannot tell us
**Section:** 06  /  LIMITATIONS
**Subtitle:** Keep coverage, definitions and uncertainty visible.
**Story:** This single national series does not compare regions, identify visitor motives, or explain economic and policy effects.
**Evidence:** Partial 2026 values are shown month by month but excluded from full-year totals. No other frequency or geography is merged.
**Evidence cards:** 2026 — January–September only || DEFINITION — Eurostat I551 category || REVISIONS — provider data may change
**Source:** Source: European Commission (Eurostat), dataset tour_occ_nim; accessed 30 November 2026. Unit: number of nights. Reuse under the European Commission reuse policy; attribution required, third-party rights may apply.

### Slide 11 — The 14-lecture toolkit behind the story
**Section:** 07  /  COURSE CONNECTION
**Subtitle:** From beginner Python to an evidence-led tourism analysis.
**Story:** Students move from notebooks and programming fundamentals to data cleaning, visual explanation, introductory models, and a sourced project.
**Evidence:** Exercises marked as simulations teach methods; they are not tourism observations and are not used in these results.
**Evidence cards:** 01–04 — Jupyter · Python · Pandas || 05–08 — Charts · probability · tidy data || 09–12 — Regression · classification · visuals || 13–14 — Sourced project · review
**Source:** Source: European Commission (Eurostat), dataset tour_occ_nim; accessed 30 November 2026. Unit: number of nights. Reuse under the European Commission reuse policy; attribution required, third-party rights may apply.

### Slide 12 — Source notes & reproducibility
**Section:** 08  /  REFERENCE
**Subtitle:** A result is useful when another learner can trace and reproduce it.
**Story:** Download and process the official sources, then regenerate the editable deck, figures and PDF from the repository root.
**Evidence:** The exact source URL and checksum are logged with the dataset inventory; selected category codes are freq=M, c_resid=TOTAL, unit=NR, nace_r2=I551, geo=HU.
**Evidence cards:** 1 — run `python -m src.run_pipeline` || 2 — run `python -m src.generate_deliverables` || 3 — open the PPTX or review the PDF
**Source:** Source: European Commission (Eurostat), dataset tour_occ_nim; accessed 30 November 2026. Unit: number of nights. Reuse under the European Commission reuse policy; attribution required, third-party rights may apply. Table: https://ec.europa.eu/eurostat/databrowser/view/tour_occ_nim/default/table?lang=en
