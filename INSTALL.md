# Installing the APP-L2-UE SOQL Library skill in Lou

Do this once per person. It takes four things: the repository, the skill, one setting, and, only if you want Lou to run queries for you, a sign-in to Salesforce.

## Before you start

- Lou is installed and you are signed in to it.
- You have access to this private repository. If cloning fails, ask the repository owner to add you.
- You are connected to the Thomson Reuters network (Zscaler).
- You can sign in to the Salesforce GLIS2E org with your normal SSO.

## 1. Get the repository

With GitHub Desktop: File, Clone repository, choose this repository, pick a folder.
With git: `git clone https://github.com/BrandonGuerreroTR/app-l2-ue-soql-library.git`

Remember the folder you chose, for example `C:\Projects\app-l2-ue-soql-library` or `~/Projects/app-l2-ue-soql-library`. This guide calls it the library folder.

## 2. Copy the skill into Lou

The skill lives in the repository at `skill/app-l2-ue-soql-library`. Copy that whole folder into Lou's skills folder.

Windows (PowerShell), adjusting the first path to your library folder:

```powershell
Copy-Item -Recurse -Force "C:\Projects\app-l2-ue-soql-library\skill\app-l2-ue-soql-library" "$env:USERPROFILE\.lou\skills\"
```

macOS or Linux:

```bash
cp -R ~/Projects/app-l2-ue-soql-library/skill/app-l2-ue-soql-library ~/.lou/skills/
```

Check the result: the file `SKILL.md` must sit directly inside `.lou/skills/app-l2-ue-soql-library/`, not one folder deeper.

## 3. Tell Lou where the library is

The easiest way is to ask Lou in a chat:

> Set SOQL_LIBRARY_PATH to C:\Projects\app-l2-ue-soql-library

Use your own library folder path. Lou saves it in `~/.lou/.env` (on Windows, `%USERPROFILE%\.lou\.env`). If you prefer to do it by hand, add one line to that file:

```
SOQL_LIBRARY_PATH=C:\Projects\app-l2-ue-soql-library
```

That file also holds other credentials, so do not share it or paste its contents anywhere.

## 4. Check that the skills are on

In Lou, open Settings, then Skills. Make sure both are switched on:

- `app-l2-ue-soql-library` (this skill)
- `certinia-psa` (only needed if you want Lou to run queries for you; it handles the Salesforce sign-in). If you do not see it, ask Lou to find it for you.

## 5. Try it

Start a new message in Lou (a new skill or setting is available from your next message) and ask:

> Search the SOQL library for orders stuck in Pending

Lou should answer with `pending-sap-orders`. Then ask for a real number:

> Give me the query for orders stuck in Pending status today

Lou will ask which channel you want (digital, non-digital or all) and then give you the SOQL to copy and run yourself in Salesforce. Lou does not run it unless you ask it to, for example: "run it for me".

## Optional: letting Lou run a query (Salesforce sign-in)

This only applies when you explicitly ask Lou to run a query. The first time, Lou opens a separate Chrome window. Sign in there with your SSO and tell Lou when you are done. Lou never sees your password, and every query runs with your own Salesforce permissions. If Lou asks permission to install a browser helper called `playwright`, approve it; it is only needed to read that window's session.

## Updating

When new queries are added, pull the repository (in GitHub Desktop: Fetch origin, then Pull). Queries are picked up immediately. When the `skill/` folder changes, repeat step 2 to copy the new version.

## Troubleshooting

| What you see | What to do |
|---|---|
| Lou does not use the library | Check step 4, and start a new message |
| "no library configured" | Do step 3, then start a new message |
| "has no 'queries' folder" | `SOQL_LIBRARY_PATH` must point to the repository's top folder, the one that contains `queries` |
| Lou says the Salesforce session is not active | Sign in again in the Chrome window Lou opens |
| TLS or connection errors | Check that Zscaler is connected and signed in |
| Cannot clone the repository | Ask the owner for access |

## Uninstalling

Delete the folder `.lou/skills/app-l2-ue-soql-library` and remove the `SOQL_LIBRARY_PATH` line from `.lou/.env`.
