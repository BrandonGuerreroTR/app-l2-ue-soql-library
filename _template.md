---
id: short-descriptive-slug
title: Short title in English
question: The question this query answers, phrased the way a teammate would ask it?
description: Optional. Extra context, business definitions, or when NOT to use this query.
org: glis2e
domain: psa
tags: [tag-one, tag-two]
objects: [pse__Proj__c]
parameters:
  - name: project_id
    type: id
    description: Id of the project (pse__Proj__c)
    example: a3x000000000000AAA
columns: [Id, Name]
calculation: Optional. Explain any derived value, for example Remaining = Budget - Cost.
cost: low
status: draft
owner: firstname.lastname
validated_on:
notes: Known traps, field quirks, and anything the next person should know.
---

Parameter types: id (15 or 18 character Salesforce Id), string (quotes are escaped
automatically), date (YYYY-MM-DD or a SOQL date literal such as LAST_N_DAYS:30),
datetime (same as date, for DateTime fields such as CreatedDate; a plain date is
converted to midnight UTC), number. A parameter can have an optional default. In
the SQL, put quotes around id and string placeholders ('{{name}}'); date,
datetime placeholders go unquoted.

choice parameters list `options: [a, b, c]`. Put a trailing marker on a SQL line, for
example `AND Field__c = true --@ mode=strict` or `--@ mode=a|b`, to keep that line only
when the parameter has that value. The marker is stripped before the query runs.

Cost: low, medium or high (high = very large tables, always needs a selective filter).
Status: draft (not yet reviewed), validated (run and checked by the owner on
validated_on), obsolete (do not use).

Write everything in English. Keep exactly one sql block.

```sql
SELECT Id, Name
FROM pse__Proj__c
WHERE Id = '{{project_id}}'
```
