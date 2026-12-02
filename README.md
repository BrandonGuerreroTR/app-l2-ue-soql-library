# app-l2-ue-soql-library

A shared, team-maintained library of vetted SOQL queries for Salesforce and Certinia PSA, built by the APP-L2-UE (Digital Support) team. Each query is a Markdown file with standard metadata (the question it answers, org, domain, parameters, cost, status, owner and known traps), so people and AI agents can find the right query, adapt it safely, and report the same numbers every time.

Designed to work with the Lou `app-l2-ue-soql-library` skill. All queries are read-only (`SELECT` only) and written in English.

## Layout

```
queries/<id>.md                  one query per file, all in a single folder
_template.md                     copy this to start a new query
INDEX.md                         generated, do not edit by hand
INSTALL.md                       step-by-step setup guide for Lou
skill/app-l2-ue-soql-library/    the Lou skill that reads this library
```

- `org` (the Salesforce org, for example `glis2e`) and `domain` (the business area, for example `psa`, `cpq`, `territories`, `crm`) are fields inside each file, not folders.
- The file name must equal the `id` field.

## Setting up Lou (once per person)

Follow [INSTALL.md](INSTALL.md). In short: clone this repository, copy `skill/app-l2-ue-soql-library` into your Lou skills folder, set `SOQL_LIBRARY_PATH` to your clone, and make sure the `app-l2-ue-soql-library` and `certinia-psa` skills are on.

## Using the library with Lou

Ask your question in plain language, for example "how many orders are stuck in Pending status today?". Lou searches the library, asks for any missing value (for example digital, non-digital or all orders), fills in the parameters and gives you the ready-to-use SOQL. Lou does not run it: you copy it and run it yourself in Salesforce (for example in Developer Console or Workbench). Lou only executes a query, with your own Salesforce permissions, when you explicitly ask it to.

If nothing in the library fits, Lou drafts the query from scratch and, once you have run it and confirmed it works, offers to save it here.

## Adding a query

1. Copy `_template.md` into `queries/` and rename it to the query id.
2. Fill in every field. Write everything in English.
3. Keep `status: draft` until someone other than the author has run it and checked the result. Then set `status: validated`, the reviewer as `owner`, and `validated_on`.
4. Ask Lou to check the format and refresh `INDEX.md`, then commit and open a pull request.

## Rules

- Read-only: every query must be a single `SELECT`.
- No hardcoded record Ids. Use parameters.
- Put known traps and field quirks in `notes`.
- Mark a query `obsolete` instead of deleting it when a field or process changes.
- Never put customer data or credentials in a query file.
- Keep this repository private. Access is limited to the team.
- Changes to `skill/` should keep a copy of the skill in sync with the one in your own `~/.lou/skills/` folder.
