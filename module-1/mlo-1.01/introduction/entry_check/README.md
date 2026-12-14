# Entry check

Run it against the folder of the served model you bring to the course:

    python3 entry_check.py --project-dir /path/to/your/project

It prints one PASS or GAP line each for your Python version, for Git,
and for the project folder with its evaluation report, then a summary
line. Exit code 0 means no gaps; exit code 1 means at least one gap,
and each GAP line says what to do about it.
