# Data and provenance

`raw/` contains byte-for-byte provider responses and is intentionally not
committed. `processed/` contains generated outputs and is also intentionally
not committed. They may be empty in a fresh checkout. Run
`python -m src.run_pipeline` from the repository root to fetch the official
Eurostat, World Bank, KSH, and ECB inputs, write `raw/SHA256SUMS.txt` with the
SHA-256 digest of every retrieved response, and create processed tables. Failed
HTTP requests or unexpected provider payloads stop acquisition and are
surfaced to the caller.

To process only files already downloaded, run:

```bash
python -m src.run_pipeline --skip-download
```

The provider parsers read the raw files without modifying them.
[`source_inventory.csv`](source_inventory.csv) records the source table and
exact download URL, geography, frequency, variables, observed/requested
coverage, response format, and licensing notes for every input. Its retrieval
and coverage details describe responses observed on 2026-11-23; they are not
files bundled with this course checkout or a guarantee of current provider
availability. KSH terms were not stated on the linked table page; confirm
current reuse conditions before redistributing KSH data.

Cleaning rules are conservative: provider values are parsed to numeric types,
time values to dates, and coded identifiers are trimmed and uppercased where
applicable. Rows with an invalid/missing time or value (or missing World Bank
country code) are excluded; no value is imputed or interpolated. Exact
duplicate observations are removed, while conflicting values for the same
provider observation key stop processing with an error.

Eurostat monthly and annual datasets remain separate. World Bank annual
indicators remain separate from monthly tourism; no monthly economic values
are inferred from annual data. The KSH and Eurostat datasets are not merged
because their geographic levels, coverage, and definitions differ. Notebook
lessons check for processed inputs and report when they are unavailable; they
do not fabricate replacement observations.
