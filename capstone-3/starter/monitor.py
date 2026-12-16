"""Starter monitoring — PLANTED FAULT: the drift page line is
set at 0.30, above any drift this service will ever show, so the
month's real drift (TVD 0.15) never fires an alert."""
PAGE_LINE_TVD = 0.30


def check_drift(tvd):
    if tvd >= PAGE_LINE_TVD:
        return {"alert": True, "severity": "page", "tvd": tvd}
    return {"alert": False, "tvd": tvd}
