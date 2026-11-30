# Hungary Tourism Data Science

A beginner-friendly, 14-lecture Jupyter course using official Hungary tourism
statistics. The numbered notebooks are the primary student workflow. They
progress from Python fundamentals to an evidence-based tourism project; where
official data are unavailable, lessons report that clearly rather than
substituting invented observations.

## Start the course

Use Python 3.10 or newer. From the repository root:

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
python -m pip install -r requirements.txt
python -m jupyter notebook
```

In Jupyter, open `notebooks/` and run the numbered lessons in order, from
`01_...` through `14_...`. To restart with a clean state, choose **Kernel →
Restart Kernel and Run All Cells**. Some programming and probability examples
are explicitly simulated teaching exercises; they are not tourism observations.

## Current tourism research presentation

The editable 12-slide PowerPoint is
[`reports/presentation.pptx`](reports/presentation.pptx); the matching PDF,
generated Markdown transcript, and three result figures are in `reports/`.
It follows a research-project presentation arc—question, data, preparation,
analysis, results, interpretation, and conclusion—with the supplied sample's
dark cover/conclusion, evidence cards, chart layouts, and results framing.
Deck content and generation are maintained in
[`src/generate_deliverables.py`](src/generate_deliverables.py). The deck follows
the data → question → analysis → findings story and uses a verified Eurostat
Hungary national monthly series. Its figures show observed hotel nights, not
simulated examples or historical results from the archived project. The
dashboard-style panel is explicitly labeled as an illustrative static preview,
not a live application.

On a fresh checkout, install `requirements.txt`, acquire the official inputs,
then generate the presentation from the repository root:

```bash
python -m src.run_pipeline
python -m src.generate_deliverables
```

The deck uses only Eurostat `tour_occ_nim` observations for
`freq=M`, `c_resid=TOTAL`, `unit=NR`, `nace_r2=I551`, `geo=HU`; it does not
include KSH values or combine incompatible geographies/frequencies. The
included generated charts currently cover January 2015–September 2026. Data
providers can revise observations; regenerate the deck after updating the
processed source data.

## Acquire the official datasets

The repository does not include raw or processed observations. With network
access, download and process the official sources from the repository root:

```bash
python -m src.run_pipeline
```

The pipeline stores original provider responses under `data/raw/`, records
their SHA-256 checksums, and writes normalized tables under `data/processed/`.
To process only files already downloaded:

```bash
python -m src.run_pipeline --skip-download
```

If a request fails, check the provider and network access; do not make up
values. `data/source_inventory.csv` records the tables, query URLs, coverage,
geography, variables, and source-use notes. Attribute Eurostat, World Bank,
KSH, and ECB data as described there. KSH table terms are not explicit on the
linked table page; confirm current reuse conditions before redistributing KSH
data. Provider observations can change as sources are revised.

The monthly Eurostat dataset can contain multiple categories. The
data-dependent course exercises select `freq=M`, `c_resid=TOTAL`, `unit=NR`,
`nace_r2=I551`, and `geo=HU` when those exact codes are available. Inspect the
columns and categories before adapting this selection. The annual World Bank
indicators, ECB daily exchange rates, and KSH county/region tables have
different frequencies or geographic definitions; do not treat them as
interchangeable or merge them just because dates overlap.

## Lecture plan

| Notebook | Lecture |
|---|---|
| [01](notebooks/01_introduction_to_jupyter_notebooks_and_data_science.ipynb) | Introduction to Jupyter Notebooks, data science concepts, motivational examples |
| [02](notebooks/02_programming_concepts_and_python_building_blocks.ipynb) | Programming concepts, simple data types, collections, conversion |
| [03](notebooks/03_streams_control_structures_comprehensions_sorting_and_files.ipynb) | Standard streams, control structures, comprehensions, sorting, file handling |
| [04](notebooks/04_pandas_1_tabular_data_and_first_inspection.ipynb) | Pandas 1 |
| [05](notebooks/05_data_visualization_with_matplotlib.ipynb) | Data visualization: Matplotlib |
| [06](notebooks/06_basics_of_probability.ipynb) | Basics of Probability |
| [07](notebooks/07_random_variables_correlation_and_linear_regression.ipynb) | Random Variables, Correlation and linear regression |
| [08](notebooks/08_pandas_2_grouping_reshaping_and_combining_tables.ipynb) | Pandas 2 |
| [09](notebooks/09_multivariate_linear_regression.ipynb) | Multivariate linear regression |
| [10](notebooks/10_logistic_regression_and_classification.ipynb) | Logistic Regression, classification |
| [11](notebooks/11_data_visualization_with_seaborn.ipynb) | Data visualization: Seaborn |
| [12](notebooks/12_data_visualization_with_plotly.ipynb) | Data visualization: Plotly |
| [13](notebooks/13_example_project_tell_a_sourced_tourism_story.ipynb) | Example project: a sourced tourism question |
| [14](notebooks/14_summary_overview_and_review.ipynb) | Summary, overview, and review |

Each lesson includes explanation, executable examples, and exercises. The
example project uses the documented Eurostat series only if those processed
observations are present; it records source context and limitations rather
than asserting results in advance.

## Project history

The prior six advanced notebooks are preserved under `notebooks/archive/` and
marked as superseded. The Streamlit dashboard and `reports/project_report.md`
remain archived materials from the previous project scope; their historical
model and result values are not current course findings. The current tourism
research presentation is the separate 12-slide `reports/presentation.md` and
generated PDF described above; it is not a lecture-by-lecture course overview.

## Reproducibility and limitations

Notebook outputs are intentionally cleared so learners compute results from
their own downloaded data. Start from lecture 1, use a fresh kernel, and run
cells in order. Data-dependent charts and models remain unavailable until the
official inputs are acquired and successfully processed. Descriptive patterns,
correlation, and fitted regression models do not establish causal effects.
