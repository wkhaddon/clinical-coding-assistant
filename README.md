# Clinical Coding Assistant — ICD-10 MVP

A local-first Python prototype for lexical search in the Norwegian ICD-10 diagnosis list, initially aimed at orthopedic workflows. It ranks up to five matching codes and shows which words matched. It does not diagnose, determine the correct code, or replace the national coding guidance. This project is still under development.

## Safety and data handling

- Use synthetic descriptions only. Never paste real patient or staff information into this prototype.
- Search runs in the local Python process. There are no model/API calls, analytics, accounts, or application logging of queries.
- Streamlit's local development server is intended for a single trusted computer. Do not expose it to a network or use it for clinical care without institutional review and validation.
- Suggestions are decision support only. A clinician must verify code specificity, documentation, and applicable coding guidance.

## Setup

Python 3.10+ is recommended.

```sh
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
python -m pip install -r requirements.txt
```

## Import the official Norwegian code list

Helsedirektoratet publishes the Norwegian ICD-10 code list as an XLSX workbook. The 2026 list is the current list on this project's reference date (12 December 2026); the 2027 list is published but should not be used before 1 January 2027. Get the current file from the [Helsedirektoratet ICD-10 page](https://www.helsedirektoratet.no/digitalisering-og-e-helse/helsefaglige-kodeverk/icd) ("Kodeliste ICD-10 2026 XLSX").

Save the workbook locally, then run:

```sh
python -m app.import_codes path/to/Kodeliste-ICD-10-2026.xlsx
```

The importer reads the first worksheet using Python's standard library and writes a normalized local file to `data/processed/icd10.csv`. It selects the full Norwegian description and keeps the short text variant when that differs. If it cannot identify those columns, it reports the workbook headers; inspect the workbook and update the matching rules in `app/import_codes.py`. The source workbook and normalized file are excluded from version control by default. Record the source filename, publication year, download date, and any import adjustments in a local note before using the dataset.

## Run

```sh
streamlit run app/main.py
```

Open the local address Streamlit prints. Enter synthetic search text; results are lexical matches, not probabilities or clinical confidence scores. The ranker is deliberately simple and explainable. It does not yet handle negation, laterality, injury context, or coding rules.

## Next steps

1. Confirm the XLSX column mapping and verify imported rows against the official workbook.
2. Ask orthopedic clinicians to define synthetic test scenarios and judge top-5 relevance; do not collect patient records for this stage.
3. Improve ranking (Norwegian spelling variants, synonyms, phrase weighting) and compare against this baseline.
4. Add version metadata and a repeatable update process for each annual code list.
5. Before any real clinical use, involve the hospital's clinical governance, privacy, security, and procurement teams; validate performance and intended use.
