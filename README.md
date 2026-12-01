# app-l2-ue-soql-library

A shared, team-maintained library of vetted SOQL queries for Salesforce and Certinia PSA, built by the APP-L2-UE (Digital Support) team. Each query is a Markdown file with standard metadata (the question it answers, org, domain, parameters, cost, status, owner and known traps), so people and AI agents can find the right query, adapt it safely, and report the same numbers every time.

Designed to work with the Lou `soql-library` skill. All queries are read-only (`SELECT` only) and written in English.

## Layout

```
queries/<org>/<domain>/<id>.md    one query per file
_template.md                      copy this to start a new query
INDEX.md                          generated, do not edit by hand
scripts/library.py                lint, index, search and render helper
.github/workflows/lint.yml        checks every pull request
```

- `org` is the Salesforce org the query runs on (for example `glis2e`).
- `domain` is the business area (for example `psa`, `cpq`, `territories`, `crm`).
- The file name must equal the `id` field.

## Using the library with Lou

1. Clone this repository.
2. Set the environment variable `SOQL_LIBRARY_PATH` to the cloned folder (in Lou: `~/.lou/.env`).
3. Ask Lou your question in plain language, for example "how much budget is left on each milestone of this project?". Lou searches the library, fills in the parameters, runs the query and shows the SOQL it used.

## Using the library without Lou

```
python scripts/library.py --path . search remaining budget milestone
python scripts/library.py --path . render milestone-remaining-budget --param project_id=<18 character Id>
python scripts/library.py --path . lint
python scripts/library.py --path . index
```

## Adding a query

1. Copy `_template.md` into the right `queries/<org>/<domain>/` folder and rename it to the query id.
2. Fill in every field. Write everything in English.
3. Keep `status: draft` until someone other than the author has run it and checked the result. Then set `status: validated`, the reviewer as `owner`, and `validated_on`.
4. Run `lint` and `index` (or ask Lou to do it), then open a pull request.

## Rules

- Read-only: every query must be a single `SELECT`.
- No hardcoded record Ids. Use parameters.
- Put known traps and field quirks in `notes`.
- Mark a query `obsolete` instead of deleting it when a field or process changes.
- Never put customer data or credentials in a query file.
