# Hungary Tourism Data Science
## From source data to careful answers

This 14-slide, student-facing presentation follows an evidence-first story:
data and provenance, research question, analysis and cleaning, answers, and
major findings. It uses no invented tourism observations. **The current course
checkout contains no raw or processed source responses, so empirical answers
and tourism plots are not available yet.** The source inventory describes
official inputs and retrieval metadata; it is not an observation dataset.

### Slide 1 — Hungary tourism: what can evidence tell us?
**Story:** We will build a tourism story from traceable observations—not from a chart that looks plausible or a model result copied from another project.
**Evidence:** This checkout contains the 14-lecture course and source metadata, but no raw or processed tourism observations. No empirical result is presented as current.
**Course connection:** Jupyter notebooks · evidence-first workflow · clear communication

### Slide 2 — Start with the data and its sources
**Story:** The course documents official sources: Eurostat monthly and annual tourism tables, KSH county/region tourism tables, World Bank annual indicators, and ECB daily HUF/EUR rates.
**Evidence:** `data/source_inventory.csv` records query URLs, units, geography, frequency, retrieval status, and reuse notes. Its metadata is not the source observations.
**Course connection:** Source inventory · provenance · frequency and geography

### Slide 3 — What is actually in this checkout?
**Story:** A source list tells us where to look; it cannot tell us what the observations say. The raw and processed data folders contain only placeholders here.
**Evidence:** No provider response files or processed tables are present, so there are no verified tourism values, charts, or computed findings to show.
**Course connection:** Pandas table inspection · availability checks · honest reporting

### Slide 4 — The research question
**Story:** How do observed monthly tourism nights vary over time and by calendar month in one documented Hungary national series?
**Evidence:** This is a question, not an answer. We must confirm the source series, selected categories, coverage, units, and missing periods before interpreting any pattern.
**Course connection:** Question framing · measurable variables · scope

### Slide 5 — Choose one comparable series
**Story:** The example project selects Eurostat `tour_occ_nim` for Hungary only when the exact categories are available: `freq=M`, `c_resid=TOTAL`, `unit=NR`, `nace_r2=I551`, `geo=HU`.
**Evidence:** These codes define the intended query; they do not prove that matching observations were downloaded or that any particular trend occurred.
**Course connection:** Coded categories · filters · source attribution

### Slide 6 — Acquire and preserve the inputs
**Story:** The documented pipeline downloads provider responses into `data/raw/`, records SHA-256 checksums, and writes normalized tables into `data/processed/`.
**Evidence:** Run `python -m src.run_pipeline` with network access. The current checkout has not supplied source responses, so this presentation does not claim the pipeline produced tourism results.
**Course connection:** Python pipeline · APIs · raw-data provenance

### Slide 7 — Clean before analyzing
**Story:** The parsers normalize dates and numeric values, trim provider strings, standardize identifier codes, remove invalid required values, and drop exact duplicate rows.
**Evidence:** Conflicting observations for the same key stop processing with an error. The pipeline does not impute or interpolate missing values; it reports when raw inputs are unavailable.
**Course connection:** Pandas · type conversion · missing data · validation

### Slide 8 — Analyze only verified observations
**Story:** Once data are acquired and checked, students can inspect coverage, summarize values, trace changes over time, and compare distributions by calendar month.
**Evidence:** The course notebooks demonstrate Matplotlib, Seaborn, and Plotly methods. No tourism chart is included because there are no source observations in this checkout.
**Course connection:** Descriptive analysis · line charts · monthly distributions

### Slide 9 — Respect differences between sources
**Story:** National monthly Eurostat observations, annual World Bank indicators, daily ECB exchange rates, and KSH county/region tables answer different questions.
**Evidence:** Matching dates do not make different frequencies, geographies, or definitions interchangeable. In particular, do not merge national Eurostat values with KSH county observations as if they were the same unit.
**Course connection:** Grouping and reshaping · valid merge keys · comparability checks

### Slide 10 — What is the answer here?
**Story:** The research question cannot yet be answered empirically from this checkout.
**Evidence:** Without source observations and a completed analysis, we cannot state whether tourism nights rose, fell, or had a particular seasonal pattern. No values are estimated or filled in.
**Course connection:** Evidence limits · uncertainty · reproducible analysis

### Slide 11 — Major findings we can verify
**Story:** The verified finding is about project readiness: documented official sources and a reproducible course workflow exist, but the observation files and computed tourism results are absent here.
**Evidence:** The previous advanced-analytics report is explicitly archived. Its historical metrics are not findings of this 14-lecture course and are not reused in this presentation.
**Course connection:** Separate current evidence from archived analysis · communicate status

### Slide 12 — What a defensible answer must show
**Story:** Report the selected source and category codes, geography, frequency, units, observed coverage, missingness, and the calculations behind each described pattern.
**Evidence:** A computed chart or statistic must be reproducible from the acquired provider response. Partial periods, revisions, and incompatible source definitions must remain visible.
**Course connection:** Data quality · source notes · limitations · review

### Slide 13 — The 14-lecture toolkit behind the story
**Story:** The course moves from Jupyter and Python fundamentals to Pandas, visualization, probability, correlation, regression, classification, a sourced project, and review.
**Evidence:** The numbered notebooks are the learning path; examples marked as simulations teach mechanics and are not tourism observations.
**Course connection:** Lectures 1–14 · Python · Pandas · Matplotlib · Seaborn · Plotly · scikit-learn

### Slide 14 — Next step: reproduce, then report
**Story:** Acquire the documented official inputs, run the notebooks in order, and update the answer only after checking the actual outputs against the research question.
**Evidence:** Start with `python -m src.run_pipeline`, then follow `notebooks/01_...` through `notebooks/14_...`. If acquisition fails, state that the evidence is unavailable rather than inventing a result.
**Course connection:** Reproducibility · cautious conclusions · evidence-led storytelling
