# Entry check — learner self-check

`entry_check.py` verifies a local environment against the
Introduction's entry contract: Python version, Git present, and a
served-model project folder with an evaluation report file present.
It prints a plain pass-or-gap list.

Run it from this folder:

    python3 entry_check.py /path/to/your/served-model-project

The project folder is expected to contain an evaluation report file
named one of: evaluation_report.md, evaluation_report.txt,
evaluation_report.json, evaluation.md, or report.md. If your report
has a different name, rename or copy it to one of these names before
running the check.

The Introduction video shows the entry-contract checklist as a board,
never a fabricated run; this script's real output is first shown in
MLO 1.01's Coding Session.
