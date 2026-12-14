# Data stage — references and schemas only

Owner role: data engineering.

Rule: this folder holds data *references* and *schemas* only. Raw data
files never live here and are never committed alongside the code.

Why: raw data is large, changes on its own schedule, may carry
restrictions the code does not, and would make every code review a
data review. A reference says where the data lives and which version
was used; a schema says what shape it must have when it arrives.
Together they let a run be rebuilt without copying the data itself.

Allowed here: this README, `references.json`, and files ending in
`.schema.json`. Anything else — a spreadsheet export, a comma
separated dump, a binary snapshot — is caught by the structure check
in the topic root and must be moved out.
