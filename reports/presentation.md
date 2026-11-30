# Hungary Tourism Research Presentation
## A 12-slide Eurostat study: question, data, analysis and findings

This editable presentation follows the visual and storytelling structure of the supplied research-project example, using tourism content only. It is based on one official Eurostat series; the figures contain observed data, not simulations. No KSH values or archived legacy model results are used.

### Slide 1 — Hungary tourism: monthly hotel nights
**Section:** TOURISM DATA ANALYSIS
**Layout:** cover
**Subtitle:** A descriptive study of seasonality, disruption and recovery
**Story:** Official Eurostat observations · Hungary · hotels and similar accommodation
**Cards:** 2015–2026 :: monthly span || 141 :: monthly observations || HU :: national series
**Source:** Source: Eurostat, tour_occ_nim · Hungary · number of nights

### Slide 2 — Research question
**Section:** RESEARCH QUESTION
**Layout:** question
**Subtitle:** One comparable series; three descriptive comparisons.
**Story:** How did recorded monthly hotel nights in Hungary vary over time and across calendar months?
**Questions:** 01 :: What month-to-month pattern appears in the series? || 02 :: How did complete-year totals change around 2020 and 2025? || 03 :: How do average August and January nights compare?
**Finding:** Observational data · country-level total · no causal claim
**Source:** Source: Eurostat, tour_occ_nim · Hungary · number of nights

### Slide 3 — One official source, one consistent definition
**Section:** DATA SOURCES
**Layout:** sources
**Subtitle:** The deck analyzes a single Eurostat monthly series.
**Story:** Monthly nights spent at tourist accommodation establishments.
**Cards:** 01 :: EUROSTAT :: European Commission · dataset tour_occ_nim || 02 :: SELECTED MEASURE :: Hotels and similar accommodation · I551 || 03 :: SCOPE :: Hungary (HU) · monthly · nights (NR)
**Finding:** Exact selectors: freq=M · c_resid=TOTAL · unit=NR · nace_r2=I551 · geo=HU. No KSH values or unlike frequencies are mixed.
**Source:** European Commission (Eurostat), tour_occ_nim; accessed 30 November 2026. Unit: number of nights. Selectors: freq=M, c_resid=TOTAL, unit=NR, nace_r2=I551, geo=HU. Reuse under the European Commission policy; attribute Eurostat; third-party rights may apply. Table: https://ec.europa.eu/eurostat/databrowser/view/tour_occ_nim/default/table?lang=en

### Slide 4 — From source response to an analysis-ready series
**Section:** DATA INTEGRATION
**Layout:** steps
**Subtitle:** A reproducible preparation sequence keeps the comparison consistent.
**Story:** One row per month, with the original observed night count.
**Steps:** 1 :: Acquire :: Retrieve the official Eurostat JSON-stat response. || 2 :: Expand :: Parse dimensions, month labels and numeric values. || 3 :: Select :: Apply the five documented category codes. || 4 :: Validate :: Check month continuity, duplicates and nonnegative counts.
**Finding:** Output schema: period + nights · no filling or interpolation
**Source:** Source: Eurostat, tour_occ_nim · Hungary · number of nights

### Slide 5 — We checked the data before comparing
**Section:** DATA QUALITY
**Layout:** quality
**Subtitle:** The source contains a continuous national monthly series.
**Story:** Coverage: January 2015 to September 2026.
**Cards:** 141 :: selected monthly observations || 0 :: duplicate months || 0 :: missing months within coverage
**Finding:** 132 months form 11 complete years (2015–2025). The nine observed months of 2026 are partial and excluded from full-year comparisons.
**Source:** Source: Eurostat, tour_occ_nim · Hungary · number of nights

### Slide 6 — What does the monthly series look like?
**Section:** EXPLORATORY ANALYSIS
**Layout:** trend
**Subtitle:** Monthly observations show the full seasonal shape; 2026 ends in September.
**Story:** The highest observation was 3.34m in August 2025.
**Figure:** `figures/hungary_monthly_hotel_nights.png`
**Finding:** The lowest was 0.065m in April 2020. A recurring summer rise is visible; the chart does not explain its causes.
**Source:** Source: Eurostat, tour_occ_nim · Hungary · number of nights

### Slide 7 — Two different patterns in the data
**Section:** COMPARATIVE ANALYSIS
**Layout:** paired
**Subtitle:** Full-year totals and month-of-year averages answer different questions.
**Story:** The annual series captures disruption and recovery; calendar-month averages reveal seasonality.
**Captions:** ANNUAL TOTALS :: 2020: −57.4% vs 2019 || MONTHLY AVERAGES :: August / January: 2.47×
**Figure:** `figures/hungary_full_year_hotel_nights.png`
**Figure 2:** `figures/hungary_average_nights_by_month.png`
**Finding:** Annual totals use complete years only. Month averages use 11 observations per calendar month, 2015–2025.
**Source:** Source: Eurostat, tour_occ_nim · Hungary · number of nights

### Slide 8 — How we made fair comparisons
**Section:** ANALYTICAL APPROACH
**Layout:** steps
**Subtitle:** We compared like periods from the same selected series.
**Story:** No regression or forecasting model was fitted; the question is descriptive.
**Steps:** 01 :: Fix the series :: Keep geography, frequency, unit and accommodation constant. || 02 :: Sum full years :: Add January–December values for each complete year. || 03 :: Average by month :: Compare each calendar month across 2015–2025. || 04 :: Limit interpretation :: Describe observed differences; do not infer causes.
**Finding:** The partial 2026 year is not treated as an annual total.
**Source:** Source: Eurostat, tour_occ_nim · Hungary · number of nights

### Slide 9 — Main results
**Section:** RESULTS
**Layout:** results
**Subtitle:** Every comparison is calculated from the selected Eurostat series.
**Story:** Nights are shown in millions; the figures use the same national hotel definition.
**Rows:** 2019 → 2020 :: Full-year nights :: 25.81m → 11.00m :: −57.4% || 2019 → 2025 :: Full-year nights :: 25.81m → 26.39m :: +2.3% || January → August :: Mean monthly nights :: 1.21m → 3.00m :: 2.47×
**Finding:** Annual totals use full calendar years; monthly means use 11 years of observations.
**Source:** Source: Eurostat, tour_occ_nim · Hungary · number of nights

### Slide 10 — What can — and cannot — be concluded
**Section:** INTERPRETATION
**Layout:** interpretation
**Subtitle:** The result is useful when its boundaries are clear.
**Story:** The series supports descriptive comparisons of recorded hotel nights.
**Left:** A sharp 2020 decline and 2025 total slightly above 2019. || A large average difference between August and January. || A consistent national measure for hotels and similar accommodation.
**Right:** Why tourism changed, or what caused the recovery. || Visitor counts, trip purposes, spending or all accommodation. || Regional differences; the selected series is national.
**Finding:** 2026 is partial through September. Eurostat definitions and values can be revised; these are not forecasts.
**Source:** Source: Eurostat, tour_occ_nim · Hungary · number of nights

### Slide 11 — A practical way to explore the data
**Section:** REPRODUCIBLE WORKFLOW
**Layout:** explorer
**Subtitle:** An illustrative static analysis preview — not a live dashboard.
**Story:** The same series can be regenerated from the course repository.
**Cards:** INPUT :: Official Eurostat response || FILTER :: HU · monthly · I551 || CHECK :: Continuous month index || OUTPUT :: Figures · editable deck · PDF
**Figure:** `figures/hungary_monthly_hotel_nights.png`
**Finding:** Run `python -m src.run_pipeline`, then `python -m src.generate_deliverables` from the repository root.
**Source:** Source: Eurostat, tour_occ_nim · Hungary · number of nights

### Slide 12 — What did we learn?
**Section:** MAJOR FINDINGS
**Layout:** conclusion
**Subtitle:** Three verified findings from one consistent series.
**Story:** Monthly observations tell a clear descriptive story; they do not establish causes.
**Findings:** 2020 full-year hotel nights fell 57.4% vs 2019. || 2025 finished +2.3% above 2019. || August averaged 2.47× January nights (2015–2025).
**Source:** Source: Eurostat, tour_occ_nim · Hungary · number of nights
